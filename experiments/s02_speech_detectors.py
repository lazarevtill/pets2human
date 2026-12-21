"""Can an open speech detector find the human voices annotated in S02 play sessions?

    python -m experiments.s02_speech_detectors DATA_DIR

Explored dogs only (first four shuffled recording dates, as in D01, T-11 and B01). Reserved dogs are
never read. Prints aggregate shares; no audio, dog code or date leaves DATA_DIR. The B01 outcome (a
human sound after a dog call) is not computed. DATA_DIR holds the files named in PINS.
"""
import csv
import hashlib
import io
import json
import random
import sys
import zipfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np

PINS = {"03": "339465a8754e5ad85356e1221a244135b54d7ada19acf5b7ba908c5aa4c61389",
        "04": "01ba1940480263c3ebf11c692e59e68cbfa63c7b0f5469a0e616e51b7067cdb5",
        "05": "20cab75f0109f846555cb395f4b485fba70c33d3c006b492fc3dbdea8888546e",
        "silero_vad-6.3-py3-none-any.whl": "4ac390372ab796e13051684f3f61bb87e2ee49ed947626285f4d55a19e6a3b90",
        "yamnet.tflite": "4d8b4a53282dc83ef04e3e7dbc4fbc98082e34e44ed798e16c3a0cdd4c584faf"}
SR, HOP, GRID = 16000, 512, 100  # samples per s, Silero frame, label grid per s
DOG = {"Pant", "Growl", "Grunt", "Bark/yelp", "Moan", "Whine", "Cough/woof", "Other"}
VOICE = [*range(19), 24]  # YAMNet classes for speech, shouting, whispering, laughter and singing
FIRST_HUMAN, SEED, PLANTS, CONTEXT = "L", 20261221, 6, 3


def explored(rows):
    days = sorted({r["Recording_date"] for r in rows})
    random.Random(SEED).shuffle(days)
    return [(Path(r["Audio_file"]).stem, r["ID_dog"]) for r in rows if r["Recording_date"] in days[:4]]


def labels(archive, stem):
    """Reviewed and first-pass events as (start, end, kind); first-pass kinds are only Human or Dog."""
    out = []
    for folder, ending in (("SecondLayer", ".Table"), ("FirstLayer", ".txt")):
        name, = [n for n in archive.namelist() if f"/{folder}/{stem}." in n and n.endswith(ending) and "__MACOSX" not in n]
        rows = csv.DictReader(io.StringIO(archive.read(name).decode("utf-8-sig")), delimiter="\t")
        out.append([(float(r["tmin"]), float(r["tmax"]), r["text"].strip()) for r in rows] if folder == "SecondLayer" else
                   [(float(r["Begin Time (s)"]), float(r["End Time (s)"]),
                     "Human" if (r["Annotation"] or "").strip() == FIRST_HUMAN else "Dog") for r in rows])
    return out


def mask(events, n, keep, pad=0.0):
    grid = np.zeros(n, bool)
    for start, end, kind in events:
        if keep(kind):
            grid[max(0, round((start - pad) * GRID)):max(0, round((end + pad) * GRID))] = True
    return grid


def strata(reviewed, first, n):
    """Seconds where both layers agree that nothing else is close by."""
    both, human = reviewed + first, lambda k: k == "Human"
    return {"human, no dog sound": mask(reviewed, n, human) & ~mask(both, n, lambda k: k != "Human", .2),
            "dog sound, no human": mask(reviewed, n, DOG.__contains__) & ~mask(both, n, human, .5),
            "human during a dog sound": mask(reviewed, n, human) & mask(reviewed, n, DOG.__contains__),
            "silence": ~mask(both, n, lambda k: True, .5)}


def found_at(human, other, rate):
    """Share of human time found once the threshold lets through `rate` of the time without a human."""
    return float((human > np.quantile(other, 1 - rate, method="higher")).mean())


def runs(grid):
    step = np.diff(np.r_[0, grid.astype(int), 0])
    return list(zip(np.flatnonzero(step == 1), np.flatnonzero(step == -1)))


def recording(archive, stem):
    from scipy.io import wavfile
    from scipy.signal import resample_poly
    name, = [n for n in archive.namelist() if n.endswith(f"/{stem}.wav") and "__MACOSX" not in n]
    rate, x = wavfile.read(io.BytesIO(archive.read(name)))
    assert rate == 48000, rate
    x = x.astype(np.float32) / (1 if x.dtype.kind == "f" else np.iinfo(x.dtype).max)
    x = resample_poly(x.reshape(len(x), -1), 1, 3, axis=0)
    x = x - x.mean(0)
    x = x[:, (x ** 2).mean(0).argmax()].astype(np.float32)
    return np.clip(x * .9 / np.quantile(np.abs(x), .9999), -1, 1)  # detectors expect speech near full scale


class Detectors:
    def __init__(self, folder):
        import onnxruntime
        from ai_edge_litert.interpreter import Interpreter
        onnxruntime.set_default_logger_severity(3)
        with zipfile.ZipFile(folder / "silero_vad-6.3-py3-none-any.whl") as wheel:
            weights = wheel.read("silero_vad/data/silero_vad.onnx")
        one = onnxruntime.SessionOptions()
        one.intra_op_num_threads = one.inter_op_num_threads = 1  # the pool already uses the cores
        self.vad = onnxruntime.InferenceSession(weights, one, providers=["CPUExecutionProvider"])
        self.yam = Interpreter(str(folder / "yamnet.tflite"), num_threads=1)
        self.yam.allocate_tensors()

    def silero(self, batch):
        """Speech probability for each 32 ms frame of every row."""
        state, last = np.zeros((2, len(batch), 128), np.float32), np.zeros((len(batch), 64), np.float32)
        out = []
        for i in range(0, batch.shape[1] - HOP + 1, HOP):
            frame = batch[:, i:i + HOP].astype(np.float32)
            p, state = self.vad.run(None, {"input": np.hstack([last, frame]), "state": state, "sr": np.array(SR, np.int64)})
            out.append(p[:, 0])
            last = frame[:, -64:]
        return np.array(out).T

    def yamnet(self, x):
        """Highest voice score of the 0.975 s window centred on each 0.1 s."""
        i, o = self.yam.get_input_details()[0], self.yam.get_output_details()[0]
        x = np.pad(x, 7800)
        out = []
        for start in range(0, len(x) - 15600, SR // 10):
            self.yam.set_tensor(i["index"], x[start:start + 15600].astype(np.float32).reshape(i["shape"]))
            self.yam.invoke()
            out.append(self.yam.get_tensor(o["index"])[0][VOICE].max())
        return np.array(out)


def changes(before, after):
    """Shares of paired moments flagged without the added voice, newly flagged with it, and no longer flagged with it."""
    return [before.mean(), (after & ~before).mean(), (before & ~after).mean()]


def plants(x, reviewed, first, n, silero, rng):
    """Add each clean human bout at its own level to other moments; return one row of `changes` per bout."""
    s = strata(reviewed, first, n)
    clean = mask(reviewed, n, lambda k: k == "Human") & ~mask(reviewed + first, n, lambda k: k != "Human", .1)
    out = {"dog sound, no human": [], "silence": []}
    for a, b in runs(clean):
        b = min(b, a + 150)
        if b - a < 30:
            continue
        clip = x[a * SR // GRID:b * SR // GRID] * np.minimum(1, np.minimum(np.arange(c := (b - a) * SR // GRID), np.arange(c)[::-1]) / 320)
        for where in out:
            hosts = [(i, j) for i, j in runs(s[where]) if j - i >= b - a and i >= CONTEXT * GRID and j <= n - 5 * GRID]
            pairs = []
            for _ in range(PLANTS if hosts else 0):
                i, j = hosts[rng.integers(len(hosts))]
                t = rng.integers(i, j - (b - a) + 1) * SR // GRID - CONTEXT * SR
                quiet = x[t:t + 8 * SR].copy()
                loud = quiet.copy()
                loud[CONTEXT * SR:CONTEXT * SR + c] += clip
                pairs += [quiet, np.clip(loud, -1, 1)]
            if pairs:
                p = silero(np.array(pairs))[:, CONTEXT * SR // HOP:-(-(CONTEXT * SR + c) // HOP)].max(1) >= .5
                out[where].append(changes(p[::2], p[1::2]))
    return out


def session(job):
    folder, number, stem, dog = job
    detectors = Detectors(folder)
    with zipfile.ZipFile(folder / "03") as audio, zipfile.ZipFile(folder / "04") as tables:
        x, (reviewed, first) = recording(audio, stem), labels(tables, stem)
    n = len(x) * GRID // SR
    at = (np.arange(n) + .5) / GRID
    score = {"Silero": detectors.silero(x[None])[0][np.minimum((at * SR / HOP).astype(int), len(x) // HOP - 1)],
             "YAMNet": np.interp(at, np.arange(len(y := detectors.yamnet(x))) / 10, y)}
    scores = {(place, d): p[grid] for place, grid in strata(reviewed, first, n).items() for d, p in score.items()}
    return dog, scores, plants(x, reviewed, first, n, detectors.silero, np.random.default_rng([SEED, number]))


def main(folder):
    for name, digest in PINS.items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest, name
    rows = list(csv.DictReader(io.StringIO((folder / "05").read_text("utf-8-sig")), delimiter=";"))
    with Pool(4) as pool:
        done = pool.map(session, [(folder, i, *r) for i, r in enumerate(explored(rows))], chunksize=1)
    dogs = sorted({dog for dog, _, _ in done})
    places = "human, no dog sound", "human during a dog sound", "dog sound, no human", "silence"
    join = lambda place, detector, who: np.concatenate([s[place, detector] for d, s, _ in done if d in who])
    show = lambda a: round(float(a.mean()), 3) if len(a) else None
    result = {"dogs": len(dogs), "sessions": len(done), "seconds": {}, "share_flagged": {}, "found_when_threshold_lets_through": {},
              "planted_silero": {}}
    for detector in ("Silero", "YAMNet"):
        for place in places:
            by_dog = [join(place, detector, {d}) for d in dogs]
            result["seconds"][place] = [round(len(a) / GRID, 1) for a in by_dog]
            by_dog = [a >= .5 for a in by_dog]
            result["share_flagged"][f"{detector}: {place}"] = {"pooled": show(np.concatenate(by_dog)), "by_dog": list(map(show, by_dog))}
        other = np.concatenate([join(p, detector, dogs) for p in places[2:]])
        for place in places[:2]:
            result["found_when_threshold_lets_through"][f"{detector}: {place}"] = {
                f"{rate:.0%}": round(found_at(join(place, detector, dogs), other, rate), 3) for rate in (.01, .05)}
    for place in places[2:]:
        by_dog = [np.array([q for d, _, p in done if d == dog for q in p[place]]).reshape(-1, 3) for dog in dogs]
        every = np.concatenate(by_dog)
        result["planted_silero"][place] = {"bouts_by_dog": list(map(len, by_dog)), "flagged_without_voice": show(every[:, 0])}
        for column, change in ((1, "newly_flagged"), (2, "no_longer_flagged")):
            result["planted_silero"][place][change] = {"pooled": show(every[:, column]), "by_dog": [show(a[:, column]) for a in by_dog]}
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
