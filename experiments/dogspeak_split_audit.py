"""Does a random clip split overstate breed recognition on unheard dogs in DogSpeak?
Plan: research/runs/2026-12-21-dogspeak-split-inflation.md

    python -m experiments.dogspeak_split_audit copies DIR   # byte-identical files, no audio needed
    python -m experiments.dogspeak_split_audit fetch DIR    # sampled clips; see the source gap first
    python -m experiments.dogspeak_split_audit audit DIR    # counts only, no model
    python -m experiments.dogspeak_split_audit score DIR    # the frozen comparison

DIR stays outside Git. Printed output is aggregate only; no dog or file name appears.
"""

import argparse
import csv
import hashlib
import json
import os
import random
import re
import wave
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from pathlib import Path
from statistics import median
from urllib.error import HTTPError
from urllib.request import urlopen

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")
try:
    import numpy as np
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.svm import SVC
except ImportError:  # the other steps and the offline CI need no third-party packages
    np = None

REVISION = "34c9047dcff6744700ce772d6acb313884ba8b14"
METADATA_SHA256 = "558bcba08d3fd4f21a89a1e7e8be2937637a5826cf59b37886c914453bb6ef05"
# Derived from the pinned release tree. The sample includes spares before exclusions.
LISTING_SHA256 = "1de2d72c123ce5d7a1efcead60b476b6f40243d601a1caf47834518d7876595e"
CANDIDATES_SHA256 = "860cd77f6f842e2e0ede1deba76dc686275b5789a63a1b14fde9bd66c0602b11"
SOURCE = f"https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset/resolve/{REVISION}/"
TREE = ("https://huggingface.co/api/datasets/ArlingtonCL2/DogSpeak_Dataset/tree/"
        f"{REVISION}/dogspeak_released")
SEED, CLIPS, SPARE, FOLDS, DRAWS = 20261221, 20, 6, 5, 20
RATE, MIN_SECONDS = 16000, 0.2
NAME = re.compile(r"(\d+)_[a-z_ ]+_[MF]_(dog_\d+)\.wav")


def sample(rows):
    """Up to CLIPS + SPARE randomly ordered clips for every dog with at least CLIPS."""
    dogs = defaultdict(list)
    for row in rows:
        dogs[row["dog_id"]].append(row)
    rng, chosen = random.Random(SEED), {}
    for dog in sorted(dogs):
        clips = sorted(dogs[dog], key=lambda r: r["filename"])
        rng.shuffle(clips)
        if len(clips) >= CLIPS:
            chosen[dog] = clips[:CLIPS + SPARE]
    return chosen


def metadata(folder):
    folder.mkdir(parents=True, exist_ok=True)
    download("metadata.csv", folder / "metadata.csv")
    raw = (folder / "metadata.csv").read_bytes()
    if hashlib.sha256(raw).hexdigest() != METADATA_SHA256:
        raise ValueError("metadata.csv is not the pinned version")
    return list(csv.DictReader(raw.decode().splitlines()))


def download(remote, target):
    if not target.exists():
        with urlopen(SOURCE + remote, timeout=60) as reply:
            data = reply.read()
        partial = target.with_suffix(".part")
        partial.write_bytes(data)
        partial.rename(target)


def download_clip(name, folder):
    """dog_7 is stored in two folders, and neither metadata nor file name says which."""
    dog = NAME.fullmatch(name)[2]
    for parent in ("dog_7a", "dog_7b") if dog == "dog_7" else (dog,):
        try:
            return download(f"dogspeak_released/{parent}/{name}", folder / "clips" / name)
        except HTTPError as error:
            if error.code != 404 or parent != "dog_7a":
                raise


def fetch(folder):
    (folder / "clips").mkdir(parents=True, exist_ok=True)
    names = [r["filename"] for clips in sample(metadata(folder)).values() for r in clips]
    with ThreadPoolExecutor(24) as pool:
        list(pool.map(lambda n: download_clip(n, folder), names))
    return {"clips_present": len(names)}


def require_digest(rows, expected):
    """Hash sorted, tab-separated rows with LF endings, without printing identifiers."""
    digest = hashlib.sha256()
    for row in sorted(rows):
        digest.update(("\t".join(map(str, row)) + "\n").encode())
    if digest.hexdigest() != expected:
        raise ValueError("file listing or sampled clips differ from the pinned release")


def listing(folder):
    """Published SHA-256 and size of every clip, read from the file listing, not the audio."""
    saved = folder / "files.csv"
    if not saved.exists():
        def pages(parent):
            url, found = f"{TREE}/{parent}?limit=1000", []
            while url:
                with urlopen(url, timeout=60) as reply:
                    found += json.load(reply)
                    after = re.search(r'<([^>]+)>; rel="next"', reply.headers.get("Link") or "")
                url = after and after[1]
            # the release holds an empty file, which has only a Git object ID
            return [(f["path"].split("/")[-1], f.get("lfs", f)["oid"], f["size"]) for f in found]
        dogs = {r["dog_id"] for r in metadata(folder)} - {"dog_7"} | {"dog_7a", "dog_7b"}
        with ThreadPoolExecutor(8) as pool:
            files = sorted(f for page in pool.map(pages, sorted(dogs)) for f in page)
        with saved.open("w", newline="") as stream:
            csv.writer(stream).writerows(files)
    with saved.open(newline="") as stream:
        files = [(name, digest, int(size)) for name, digest, size in csv.reader(stream)]
    require_digest(files, LISTING_SHA256)
    return files


def copies(rows, files):
    """Count byte-identical clips of at least MIN_SECONDS and the labels they disagree on."""
    about = {r["filename"]: r for r in rows}
    if about.keys() != {f[0] for f in files} or len(files) != len(rows):
        raise ValueError("file listing and metadata disagree")
    clips, groups = Counter(r["dog_id"] for r in rows), defaultdict(list)
    for name, digest, size in files:
        if size - 44 >= 2 * MIN_SECONDS * RATE:
            groups[digest].append(about[name])
    groups = [g for g in groups.values() if len(g) > 1]
    across = [g for g in groups if len({r["dog_id"] for r in g}) > 1]

    def differ(key):
        return sum(len({r[key] for r in g}) > 1 for g in across)
    return {"clips": len(files), "copied_sounds": len(groups), "clips_in_them": sum(map(len, groups)),
            "copied_sounds_across_dogs": len(across), "clips_across_dogs": sum(map(len, across)),
            "dogs_sharing_a_sound": len({r["dog_id"] for g in across for r in g}),
            "most_dogs_on_one_sound": max((len({r["dog_id"] for r in g}) for g in across), default=0),
            "across_dogs_with_different_breeds": differ("breed"),
            "across_dogs_with_different_sexes": differ("sex"),
            "across_dogs_joining_under_100_and_100_plus_clip_dogs":
                sum(len({clips[r["dog_id"]] < 100 for r in g}) > 1 for g in across)}


def read(path):
    with wave.open(str(path)) as audio:
        if audio.getparams()[:3] != (1, 2, RATE):
            raise ValueError("expected mono 16-bit 16 kHz audio")
        return audio.readframes(audio.getnframes())


def admit(folder):
    """First CLIPS usable clips per dog: long enough, not silent, PCM unique in the sample."""
    chosen = sample(metadata(folder))
    names = [r["filename"] for clips in chosen.values() for r in clips]
    clips_dir = folder / "clips"
    require_digest(((n, hashlib.sha256((clips_dir / n).read_bytes()).hexdigest()) for n in names),
                   CANDIDATES_SHA256)
    pcm = {n: read(clips_dir / n) for n in names}
    copies, dropped, rows = Counter(pcm.values()), Counter(), []
    for dog, clips in chosen.items():
        good = []
        for r in clips:
            x = pcm[r["filename"]]
            reason = ("too_short" if len(x) < 2 * MIN_SECONDS * RATE else "silent" if not any(x)
                      else "repeated_pcm" if copies[x] > 1 else None)
            if reason:
                dropped[reason] += 1
            else:
                good.append((r["breed"], r["sex"], dog, int(NAME.fullmatch(r["filename"])[1]), x))
        if len(good) < CLIPS:
            dropped["dogs_left_short"] += 1
        else:
            rows += good[:CLIPS]
    return rows, dict(dropped)


def audit(folder):
    rows, dropped = admit(folder)
    seconds = [len(r[4]) / 2 / RATE for r in rows]
    return {"dogs": len(rows) // CLIPS, "clips": len(rows), "dropped": dropped,
            "dogs_by_breed_and_sex": {" / ".join(k): v // CLIPS for k, v in
                                      sorted(Counter(r[:2] for r in rows).items())},
            "seconds_min_median_max": [round(f(seconds), 2) for f in (min, median, max)]}


def features(x):
    """Mean and SD of 20 mel cepstra (40 bands, 100-7600 Hz, 25/10 ms) and log duration."""
    frames = (x - x.mean())[np.arange(0, len(x) - 399, 160)[:, None] + np.arange(400)]
    power = np.abs(np.fft.rfft(frames * np.hanning(400), 512)) ** 2
    mel = np.linspace(*(2595 * np.log10(1 + np.array([100, 7600]) / 700)), 42)
    edge = 700 * (10 ** (mel / 2595) - 1)
    freq = np.arange(257)[:, None] * RATE / 512
    bank = np.clip(np.minimum((freq - edge[:-2]) / np.diff(edge)[:-1],
                              (edge[2:] - freq) / np.diff(edge)[1:]), 0, None)
    dct = np.cos(np.pi * np.arange(20)[:, None] * (2 * np.arange(40) + 1) / 80)
    c = np.log(power @ bank + 1) @ dct.T
    return np.r_[c.mean(0), c.std(0), np.log(len(x) / RATE)]


def dog_folds(cells, rng):
    """One fold per dog, balanced over the breed and sex cells."""
    order = np.concatenate([rng.permutation(np.flatnonzero(cells == c)) for c in np.unique(cells)])
    fold = np.empty(len(cells), int)
    fold[order] = np.arange(len(cells)) % FOLDS
    return fold


def random_folds(dogs, rng):
    """Clips dealt at random within each dog, so every dog is in training and test."""
    return np.concatenate([rng.permutation(np.arange(CLIPS) % FOLDS) for _ in range(dogs)])


def held_out_counts(x, y, fold, svm=False):
    """Per-dog confusion counts from five-fold prediction; clips are stored dog by dog."""
    guess = np.empty(len(y), int)
    for f in range(FOLDS):
        model = make_pipeline(StandardScaler(), SVC(class_weight="balanced") if svm else
                              LogisticRegression(class_weight="balanced", max_iter=5000))
        guess[fold == f] = model.fit(x[fold != f], y[fold != f]).predict(x[fold == f])
    counts = np.zeros((len(y) // CLIPS, y.max() + 1, y.max() + 1), int)
    np.add.at(counts, (np.arange(len(y)) // CLIPS, y, guess), 1)
    return counts


def arms(x, label, other, seeds, svm=False):
    """Counts for one dog-level labelling: fold draw, split (random, held out), dog, truth, guess."""
    y, out = np.repeat(label, CLIPS), []
    for seed in seeds:
        rng = np.random.default_rng(seed)
        held = np.repeat(dog_folds(label * (other.max() + 1) + other, rng), CLIPS)
        out.append([held_out_counts(x, y, fold, svm)
                    for fold in (random_folds(len(label), rng), held)])
    return np.array(out)


def macro_f1(counts):
    hit = np.diagonal(counts, axis1=-2, axis2=-1)
    return (2 * hit / np.maximum(counts.sum(-1) + counts.sum(-2), 1)).mean(-1)


def shuffled(label, other, rng):
    """Reassign labels between whole dogs that share the other label."""
    out = label.copy()
    for o in np.unique(other):
        out[other == o] = rng.permutation(label[other == o])
    return out


def _null(task):
    x, label, other, seed, draws, svm = task
    first, *rest = seed.spawn(1 + draws)
    fake = shuffled(label, other, np.random.default_rng(first))
    return macro_f1(arms(x, fake, other, rest, svm).sum(2)).mean(0)


def verdict(interval, gaps):
    if interval[1] < 0.05:
        return "contradicted"
    if interval[0] > 0 and min(gaps) > 0 and sum(gaps) / len(gaps) >= 0.05:
        return "supported within scope"
    return "inconclusive"


def rounded(values):
    return [round(float(v), 4) for v in values]


def compare(pool, x, label, other, *, permutations=200, svm=False):
    seeds = range(SEED, SEED + DRAWS)
    counts = np.concatenate(pool.starmap(arms, [(x, label, other, [s], svm) for s in seeds], 1))
    scores = macro_f1(counts.sum(2))
    gaps = scores[:, 0] - scores[:, 1]
    rng = np.random.default_rng(SEED)
    times = np.zeros((10000, len(label)), int)  # how often each dog is drawn, within its class
    for c in np.unique(label):
        dogs = np.flatnonzero(label == c)
        times[:, dogs] = rng.multinomial(len(dogs), np.full(len(dogs), 1 / len(dogs)), 10000)
    boot = macro_f1(np.einsum("bd,fsdtg->bfstg", times, counts, optimize=True)).mean(1)
    tasks = [(x, label, other, s, 1 if svm else DRAWS, svm)
             for s in np.random.SeedSequence(SEED).spawn(permutations)]
    null = np.array(pool.map(_null, tasks, 1))
    chance, mean = null[:, 1].mean(), scores.mean(0)

    def arm(i):
        found = {"macro_f1": round(float(mean[i]), 4), "ci95": rounded(np.percentile(boot[:, i], [2.5, 97.5])),
                 "fold_draw_min_max": rounded((scores[:, i].min(), scores[:, i].max())),
                 "shuffled_label_mean": round(float(null[:, i].mean()), 4),
                 "shuffled_label_range95": rounded(np.percentile(null[:, i], [2.5, 97.5]))}
        if not svm:
            found["p"] = round(float((1 + (null[:, i] >= mean[i]).sum()) / (1 + permutations)), 4)
        return found
    interval = np.percentile(boot[:, 0] - boot[:, 1], [2.5, 97.5])
    return {"random_split": arm(0), "dog_held_out": arm(1), "gap": round(float(gaps.mean()), 4),
            "gap_ci95": rounded(interval), "gap_fold_draw_min_max": rounded((gaps.min(), gaps.max())),
            "verdict_rule": verdict(interval, gaps),
            "share_of_random_skill_with_meaningless_labels":
                round(float((null[:, 0].mean() - chance) / (mean[0] - chance)), 4),
            "mean_confusion_actual_rows_predicted_columns": {
                name: counts[:, i].sum(1).mean(0).round(1).tolist()
                for i, name in enumerate(("random_split", "dog_held_out"))}}


def score(folder):
    rows, _ = admit(folder)
    x = np.array([features(np.frombuffer(r[4], "<i2").astype(float)) for r in rows])
    names = [sorted({r[column] for r in rows}) for column in (0, 1)]
    breed, sex = (np.array([n.index(r[c]) for r in rows[::CLIPS]]) for c, n in enumerate(names))
    number = np.array([r[3] for r in rows]).reshape(-1, CLIPS)
    block = (number.argsort(1).argsort(1) * FOLDS // CLIPS).ravel()
    with Pool(min(8, os.cpu_count() or 1)) as pool:
        primary = compare(pool, x, breed, sex)
        return {"dogs": len(breed), "clips": len(rows), "breed_order": names[0], "sex_order": names[1],
                "verdict": primary.pop("verdict_rule"), "breed_primary": primary,
                "sex_secondary": compare(pool, x, sex, breed),
                "breed_svm_sensitivity": compare(pool, x, breed, sex, svm=True),
                "breed_consecutive_file_numbers_held_out_exploratory": round(float(macro_f1(
                    held_out_counts(x, np.repeat(breed, CLIPS), block).sum(0))), 4)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=("fetch", "audit", "copies", "score"))
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.step == "score" and np is None:
        parser.exit(2, "error: install experiments/dogspeak_requirements.txt first\n")
    steps = {"fetch": fetch, "audit": audit, "score": score,
             "copies": lambda d: copies(metadata(d), listing(d))}
    print(json.dumps(steps[args.step](args.folder), indent=1))
