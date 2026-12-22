"""B01: does a person speak higher just after a dog's play sound?

    python -m experiments.b01_human_pitch DIR        # from the repository root
    python -I -c "import sys; sys.path.insert(0, '.'); from pathlib import Path; \
        from experiments.b01_human_pitch import main; main(Path(sys.argv[1]))" DIR   # isolated

DIR holds release files 03 (audio zip), 04 (annotations zip) and 05 (metadata csv) of Zenodo
23806945. Definitions are frozen in research/runs/2026-12-22-b01-human-pitch-after-dog.md. Prints
aggregates only: no audio, pitch track, per-utterance value, dog code or date leaves this process.
"""
import csv
import hashlib
import io
import json
import sys
import zipfile
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments.b01_human_response import interval, mean

PINS = {"03": "339465a8754e5ad85356e1221a244135b54d7ada19acf5b7ba908c5aa4c61389",
        "04": "01ba1940480263c3ebf11c692e59e68cbfa63c7b0f5469a0e616e51b7067cdb5",
        "05": "20cab75f0109f846555cb395f4b485fba70c33d3c006b492fc3dbdea8888546e"}
SR, FRAME, HOP, LOW, HIGH = 48000, 1920, 480, 80, 640  # 40 ms frames, 10 ms hop, 600 to 75 Hz
VOICED, NEAR, MIN_FRAMES, HIGHPASS = 0.45, 0.9, 5, 60.0
WINDOW, MIN_UNITS, BLOCK, PAIR, MIN_PAIRS = 2.0, 5, 30.0, 0.3, 3
SEED, DRAWS, MARGIN = 20261221, 10_000, 1.0
FROZEN = {"dogs": 10, "dates": 7, "AFTER": 121, "OTHER": 200}  # counted from annotations, plan commit


def units(dog, human):
    """(start, end, class) for each human interval that overlaps no dog sound; None if excluded."""
    out = []
    for a, b in human:
        if any(s < b and e > a for s, e in dog):
            out.append(None)
            continue
        ends = [e for s, e in dog if e <= a]
        out.append((a, b, "AFTER") if ends and a - max(ends) < WINDOW else
                   (a, b, "OTHER") if a >= WINDOW else None)
    return out


def f0(x):
    """F0 in Hz of each voiced 40 ms frame of x, and the number of frames."""
    n = (len(x) - FRAME) // HOP + 1
    if n < 1:
        return np.empty(0), 0
    frames = np.lib.stride_tricks.sliding_window_view(x, FRAME)[::HOP][:n]
    frames = frames - frames.mean(1, keepdims=True)
    spec = np.fft.rfft(frames, 4096)  # 4096 >= FRAME + HIGH + 1: no wrap-around
    lags = np.arange(LOW - 1, HIGH + 2)
    r = np.fft.irfft(spec * spec.conj(), 4096)[:, lags]
    energy = np.cumsum(frames ** 2, 1)
    head = energy[:, FRAME - 1 - lags]  # sum of x[t]^2 for t < FRAME - lag
    tail = energy[:, -1:] - energy[:, lags - 1]  # sum of x[t]^2 for t >= lag
    r = r / np.sqrt(np.maximum(head * tail, 1e-30))
    mid = r[:, 1:-1]
    peaks = np.where((mid > r[:, :-2]) & (mid >= r[:, 2:]), mid, -np.inf)  # interior local maxima
    best = peaks.max(1)
    first = (peaks >= NEAR * best[:, None]).argmax(1)  # shortest period within 90% of the best peak
    voiced = best >= VOICED
    return SR / (LOW + first[voiced]), n


def highpass(x):
    from scipy.signal import butter, sosfiltfilt
    return sosfiltfilt(butter(4, HIGHPASS, "highpass", fs=SR, output="sos"), x)


def measure(x, a, b):
    """Median F0 (Hz), level (dB), voiced frames and frames of the samples from a to b seconds."""
    seg = x[round(a * SR):round(b * SR)]
    hz, n = f0(seg)
    level = 10 * np.log10(max(float(np.mean(seg ** 2)), 1e-20)) if len(seg) else -200.0
    return (float(np.median(hz)) if len(hz) else None), level, len(hz), n


def read(archive, stem):
    from scipy.io import wavfile
    name, = [n for n in archive.namelist() if n.endswith(f"/{stem}.wav") and "__MACOSX" not in n]
    rate, x = wavfile.read(io.BytesIO(archive.read(name)))
    assert rate == SR, rate
    x = x.astype(np.float64) / (1 if x.dtype.kind == "f" else -float(np.iinfo(x.dtype).min))
    return highpass(x.reshape(len(x), -1).mean(1))


def session(job):
    folder, stem, rows = job
    with zipfile.ZipFile(folder / "03") as audio:
        x = read(audio, stem)
    return [{**row, **dict(zip(("hz", "db", "voiced", "frames"), measure(x, row["start"], row["end"])))}
            for row in rows]


def annotations(folder):
    """Units of every session, and the eligibility counts of the plan."""
    for name, digest in PINS.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"file {name} is not the pinned release")
    meta = list(csv.DictReader(io.StringIO((folder / "05").read_text("utf-8-sig")), delimiter=";"))
    rows, excluded = [], defaultdict(int)
    with zipfile.ZipFile(folder / "04") as tables:
        for order, m in enumerate(meta):
            stem = Path(m["Audio_file"]).stem
            name, = [n for n in tables.namelist() if f"/SecondLayer/{stem}." in n
                     and n.endswith(".Table") and "__MACOSX" not in n]
            table = list(csv.DictReader(io.StringIO(tables.read(name).decode("utf-8-sig")), delimiter="\t"))
            dog = [(float(r["tmin"]), float(r["tmax"])) for r in table if r["tier"] == "calls"]
            human = [(float(r["tmin"]), float(r["tmax"])) for r in table if r["tier"] == "noise"]
            if len(dog) + len(human) != len(table) or any(r["text"].strip() != "Human" for r in table
                                                          if r["tier"] == "noise"):
                raise ValueError("unexpected tier or label")
            excluded["human_intervals"] += len(human)
            for u in units(dog, human):
                if u is None:
                    excluded["excluded_overlap_or_session_start"] += 1
                else:
                    rows.append({"stem": stem, "order": order, "day": m["Recording_date"],
                                 "dog": m["ID_dog"], "start": u[0], "end": u[1], "cls": u[2]})
    count = defaultdict(lambda: defaultdict(int))
    for r in rows:
        count[r["dog"]][r["cls"]] += 1
        excluded[f"{r['cls']}_all_dogs"] += 1
    eligible = {d for d, c in count.items() if min(c["AFTER"], c["OTHER"]) >= MIN_UNITS}
    rows = [r for r in rows if r["dog"] in eligible]
    found = {"dogs": len(eligible), "dates": len({r["day"] for r in rows}),
             "AFTER": sum(r["cls"] == "AFTER" for r in rows), "OTHER": sum(r["cls"] == "OTHER" for r in rows)}
    if found != FROZEN:
        raise ValueError(f"eligibility differs from the frozen plan: {found}")
    return rows, {**excluded, "dogs_with_units": len(count), **found}


def normalize(rows):
    """Kept units with semitone and level values relative to their own session's medians."""
    kept = [r for r in rows if r["voiced"] >= MIN_FRAMES]
    by = defaultdict(list)
    for r in kept:
        by[r["stem"]].append(r)
    for group in by.values():
        hz, db = np.median([r["hz"] for r in group]), np.median([r["db"] for r in group])
        for r in group:
            r["st"], r["rel_db"] = 12 * np.log2(r["hz"] / hz), r["db"] - db
    return kept


def split(units, key="st"):
    """Median AFTER value minus median OTHER value, or None if a class is empty."""
    a = [u[key] for u in units if u["cls"] == "AFTER"]
    o = [u[key] for u in units if u["cls"] == "OTHER"]
    return float(np.median(a) - np.median(o)) if a and o else None


def per_dog(kept, key="st"):
    dogs = defaultdict(list)
    for r in kept:
        dogs[r["day"], r["dog"]].append(r)
    return {k: v for k, v in ((k, split(u, key)) for k, u in dogs.items()) if v is not None}


def permutation_p(kept, observed, key="st"):
    """Two-sided p from shuffling AFTER and OTHER within each dog, counts kept."""
    rng, dogs = np.random.default_rng(SEED), defaultdict(lambda: ([], []))
    for r in kept:
        dogs[r["dog"]][0].append(r[key])
        dogs[r["dog"]][1].append(r["cls"] == "AFTER")
    dogs = [(np.array(v), np.array(a)) for v, a in dogs.values() if 0 < sum(a) < len(a)]
    hits = 0
    for _ in range(DRAWS):
        diffs = []
        for v, a in dogs:
            a = rng.permutation(a)
            diffs.append(np.median(v[a]) - np.median(v[~a]))
        hits += abs(np.mean(diffs)) >= abs(observed) - 1e-12
    return (1 + hits) / (1 + DRAWS)


def matched(kept):
    """Per dog: duration pairs within PAIR seconds, closest first, each unit used once."""
    dogs = defaultdict(list)
    for r in kept:
        dogs[r["day"], r["dog"]].append(r)
    out = {}
    for k, us in dogs.items():
        place = lambda u: (u["order"], u["start"])
        a = sorted((u for u in us if u["cls"] == "AFTER"), key=place)
        o = sorted((u for u in us if u["cls"] == "OTHER"), key=place)
        pairs = sorted((abs((x["end"] - x["start"]) - (y["end"] - y["start"])), i, j)
                       for i, x in enumerate(a) for j, y in enumerate(o))
        used_a, used_o, chosen = set(), set(), []
        for d, i, j in pairs:
            if d <= PAIR + 1e-9 and i not in used_a and j not in used_o:
                used_a.add(i)
                used_o.add(j)
                chosen += [a[i], o[j]]
        if len(chosen) >= 2 * MIN_PAIRS:
            out[k] = split(chosen)
    return out


def blocks(kept):
    """Per dog: mean over 30 s blocks holding both classes of median AFTER minus median OTHER."""
    cells = defaultdict(list)
    for r in kept:
        cells[r["day"], r["dog"], r["stem"], int(r["start"] // BLOCK)].append(r)
    dogs = defaultdict(list)
    for (day, dog, _, _), us in cells.items():
        if (d := split(us)) is not None:
            dogs[day, dog].append(d)
    return {k: mean(v) for k, v in dogs.items()}


def describe(values):
    return {"dogs": len(values), "dates": len({day for day, _ in values}),
            "mean": mean(values.values()), "interval": interval(values, DRAWS)} if values else None


def verdict(low, high):
    if low > MARGIN or high < -MARGIN:
        return "supported within scope"
    if -MARGIN <= low and high <= MARGIN:
        return "contradicted"
    return "inconclusive"


def score(rows):
    kept = normalize(rows)
    primary = per_dog(kept)
    report = {"primary": describe(primary)}
    if len(primary) < MIN_UNITS:
        return {**report, "verdict": "no primary test: fewer than 5 dogs"}
    report["primary"]["permutation_p"] = permutation_p(kept, report["primary"]["mean"])
    report["primary"]["per_dog_sorted"] = sorted(primary.values())
    report["verdict"] = verdict(*report["primary"]["interval"])
    report["duration_matched"] = describe(matched(kept))
    report["within_30_s_blocks"] = describe(blocks(kept))
    report["level_db"] = describe(per_dog(kept, "rel_db"))
    report["counts"] = {cls: {"units": sum(r["cls"] == cls for r in rows),
                              "kept": sum(r["cls"] == cls for r in kept),
                              "dropped_under_5_voiced_frames": sum(r["cls"] == cls for r in rows) - sum(r["cls"] == cls for r in kept),
                              "voiced_frame_share": sum(r["voiced"] for r in rows if r["cls"] == cls)
                              / max(1, sum(r["frames"] for r in rows if r["cls"] == cls))}
                        for cls in ("AFTER", "OTHER")}
    report["counts"]["dogs_without_both_classes_after_drop"] = FROZEN["dogs"] - len(primary)
    return report


def main(folder):
    rows, eligibility = annotations(folder)
    jobs = defaultdict(list)
    for r in rows:
        jobs[r["stem"]].append(r)
    with Pool(2) as pool:
        rows = [r for done in pool.map(session, [(folder, s, rs) for s, rs in jobs.items()]) for r in done]
    report = {"eligibility": eligibility, "sessions_read": len(jobs), **score(rows)}
    print(json.dumps(json.loads(json.dumps(report), parse_float=lambda x: round(float(x), 4)), indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
