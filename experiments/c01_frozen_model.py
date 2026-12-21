"""C01 on new homes: train once on CatMeows, freeze, score each new home once.
Frozen plan: research/runs/2026-12-22-c01-frozen-model.md

    python -m experiments.c01_frozen_model CATMEOWS_WAV_DIR NEW_WAV_DIR MANIFEST.csv

MANIFEST.csv has the columns clip, home, cat and situation (B, F or I). Clips are cut like CatMeows:
one vocalization with 0.5 s before and after, mono 16-bit PCM WAV at 8 kHz. Run it where the new
recordings are kept. Use globally unique cat codes and relative clip paths. Check independent
provenance and permission before running, and review the aggregate output before sharing.
"""

import csv
import hashlib
import json
import sys
import wave
from collections import Counter
from math import sqrt
from pathlib import Path

import numpy as np
from scipy.stats import t
from sklearn.linear_model import LogisticRegression

from experiments.c01_handle_control import LABELS, SEED, admit, confusion, interval, macro_f1, read

MIN_CLIPS, MIN_HOMES = 10, 16
COLUMNS = ["clip", "home", "cat", "situation"]


def frozen(x, y):
    """C01's classifier, standardized and fitted once on the training clips."""
    mean, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1
    model = LogisticRegression(C=1.0, class_weight="balanced", tol=1e-8, max_iter=20000)
    model.fit((x - mean) / sd, y)
    return lambda new: model.predict((new - mean) / sd)


def remove_cat_means(x, cat):
    out = x.copy()
    for c in np.unique(cat):
        out[cat == c] -= x[cat == c].mean(0)
    return out


def manifest(path):
    """Rows of homes with enough clips, and the number of homes dropped."""
    with open(path, newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != COLUMNS:
            raise ValueError(f"manifest columns must be {COLUMNS}")
        rows = list(reader)
    seen, cat_home = set(), {}
    for row in rows:
        if None in row or any(not v or not v.strip() or v != v.strip() for v in row.values()):
            raise ValueError("expected complete fields without surrounding whitespace")
        clip = Path(row["clip"])
        if clip.is_absolute() or ".." in clip.parts or not clip.name:
            raise ValueError("clip must be a relative path inside the new collection")
        if clip in seen:
            raise ValueError("duplicate clip in manifest")
        seen.add(clip)
        if cat_home.setdefault(row["cat"], row["home"]) != row["home"]:
            raise ValueError("each cat code must belong to exactly one home")
    if any(r["situation"] not in LABELS for r in rows):
        raise ValueError("situation must be B, F or I")
    clips = Counter(r["home"] for r in rows)
    kept = [r for r in rows if clips[r["home"]] >= MIN_CLIPS]
    homes = len({r["home"] for r in kept})
    if homes < MIN_HOMES:
        raise ValueError(f"{homes} homes have {MIN_CLIPS} or more clips; the plan needs {MIN_HOMES}")
    return kept, len(clips) - homes


def check_recordings(catmeows, folder, rows):
    """Reject identical PCM samples, including renamed copies with different WAV metadata."""
    def fingerprint(path):
        with wave.open(str(path), "rb") as audio:
            return hashlib.sha256(audio.readframes(audio.getnframes())).digest()

    seen = {fingerprint(path) for path in Path(catmeows).glob("*.wav")}
    root = Path(folder).resolve()
    for row in rows:
        path = (root / row["clip"]).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError("expected an existing clip inside the new collection")
        digest = fingerprint(path)
        if digest in seen:
            raise ValueError("repeated audio or overlap with CatMeows")
        seen.add(digest)


def home_order(rows):
    """Keep C01's support ordering. Break ties deterministically before bootstrap draws."""
    counts = {}
    for r in rows:
        counts.setdefault(r["home"], Counter())[r["situation"]] += 1
    return sorted(counts, key=lambda h: (-counts[h].total(), *(-counts[h][c] for c in LABELS), h))


def evaluate(vocal, background, y, home):
    """Per-home advantage with its t interval and verdict; pooled macro-F1 with a home bootstrap."""
    tables = [confusion(y, guess, home) for guess in (vocal, background)]
    correct = [np.trace(table, axis1=1, axis2=2) for table in tables]
    clips = tables[0].sum((1, 2))
    d = (correct[0] - correct[1]) / clips
    half = t.ppf(0.975, len(d) - 1) * d.std(ddof=1) / sqrt(len(d))
    low, high = d.mean() - half, d.mean() + half
    draw = np.random.default_rng(SEED).integers(0, len(d), (10000, len(d)))
    return {
        "verdict": "supported within scope" if low > 0 else "contradicted" if high < 0 else "inconclusive",
        "mean_advantage": round(float(d.mean()), 4), "mean_advantage_ci95": [round(float(low), 4), round(float(high), 4)],
        "spread_between_homes": round(float(d.std(ddof=1)), 4),
        "pooled_macro_f1": {arm: {"value": round(float(macro_f1(table.sum(0))), 4), "ci95": interval(macro_f1(table[draw].sum(1)))}
                            for arm, table in zip(("vocal", "background"), tables)},
        "households": [{"id": f"H{i + 1:02d}", "support": dict(zip(LABELS, map(int, table.sum(1)))),
                        "vocal_correct": int(v), "background_correct": int(b)}
                       for i, (table, v, b) in enumerate(zip(tables[0], *correct))]}


def features(folder, names):
    sound = [read(Path(folder) / name) for name in names]
    return [np.array([s[arm] for s in sound]) for arm in ("vocal", "handles")]


def run(catmeows, folder, path):
    new, dropped = manifest(path)
    rows, _ = admit(catmeows)
    check_recordings(catmeows, folder, new)
    train_y, train_cat = np.array([LABELS.index(r[1]) for r in rows]), np.array([r[3][0] for r in rows])
    train = features(catmeows, [r[0] for r in rows])
    y, cat = np.array([LABELS.index(r["situation"]) for r in new]), np.array([r["cat"] for r in new])
    order = home_order(new)
    home = np.array([order.index(r["home"]) for r in new])
    test = features(folder, [r["clip"] for r in new])
    out = {"homes": len(order), "clips": len(new), "homes_dropped_under_10_clips": dropped,
           "clips_per_situation": dict(zip(LABELS, map(int, np.bincount(y, minlength=3))))}
    for name, prepare in (("frozen_pipeline", lambda x, _: x), ("each_cats_mean_removed", remove_cat_means)):
        guesses = [frozen(prepare(a, train_cat), train_y)(prepare(b, cat)) for a, b in zip(train, test)]
        out[name] = evaluate(*guesses, y, home)
    return out


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    print(json.dumps(run(*sys.argv[1:]), indent=1))
