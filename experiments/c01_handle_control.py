"""C01: do cat meows predict recording context on unseen households better than
the non-vocal handles of the same clips? Frozen plan:
research/runs/2026-12-21-c01-household-handle-control.md

    python -m experiments.c01_handle_control WAV_DIR [--predictions PRIVATE.csv]

WAV_DIR holds the CatMeows dataset.zip clips, kept outside Git. The printed JSON is
aggregate only: households are numbered by size and no source identifier appears.
"""

import argparse
import csv
import hashlib
import json
import os
import re
import wave
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_name, "1")
try:
    import numpy as np
    from sklearn.linear_model import LogisticRegression
except ImportError:  # the offline CI has no third-party packages; naming and verdict still run
    np = None

RATE, LABELS, SEED = 8000, ("B", "F", "I"), 20261221
HANDLE, EDGE = 4000, 3200  # 0.5 s documented handle; outer 0.4 s kept as background
NAME = re.compile(r"([BFI])_(\w{5})_(?:EU|MC)_(?:FI|FN|MI|MN)_(\w{5})_(\d)\d\d\.wav")


def _parse(names):
    """Group by the majority code. Only the pinned release justifies an exclusion."""
    parsed = []
    for name in sorted(names):
        match = NAME.fullmatch(name)
        if not match:
            raise ValueError("unexpected clip name")
        parsed.append((name, *match.groups()))
    codes = {}
    for _, _, cat, owner, _ in parsed:
        codes.setdefault(cat, Counter())[owner] += 1
    home = {cat: count.most_common(1)[0][0] for cat, count in codes.items()}
    rows = [(name, label, owner, (cat, label, session))
            for name, label, cat, owner, session in parsed if owner == home[cat]]
    return rows, len(parsed) - len(rows)


def admit(folder):
    """Refuse changes to CatMeows 1.0.2, including the one verified duplicate."""
    files = sorted(Path(folder).glob("*.wav"))
    if len(files) != 440:
        raise ValueError("expected 440 CatMeows clips")
    rows, dropped = _parse(p.name for p in files)
    if dropped != 1 or len(rows) != 439:
        raise ValueError("expected exactly one owner mismatch")
    if len({r[3][0] for r in rows}) != 21 or len({r[2] for r in rows}) != 11:
        raise ValueError("expected 21 cats in 11 households")
    digest = hashlib.sha256()
    for path in files:
        digest.update(path.name.encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest())
    if digest.hexdigest() != "ed7ba34838b9972f28cc029eecf16042f42f5671d8582677dbfd4f15fa3b3256":
        raise ValueError("WAV names or contents differ from CatMeows 1.0.2")
    return rows, dropped


def verdict(vocal_ci, delta_ci, prior):
    if vocal_ci[0] > prior and delta_ci[0] > 0:
        return "supported within scope"
    if vocal_ci[1] < prior or delta_ci[1] < 0:
        return "contradicted"
    return "inconclusive"


def framed(segment):
    """25 ms frames every 10 ms; an incomplete last frame is dropped."""
    return segment[np.arange(0, len(segment) - 199, 80)[:, None] + np.arange(200)]


def cepstra(segment):
    """20 HTK-mel bands over 100-3800 Hz, log, then 13 orthonormal DCT-II coefficients."""
    power = np.abs(np.fft.rfft(framed(segment) * np.hanning(200), 256)) ** 2
    mel = np.linspace(*(2595 * np.log10(1 + np.array([100, 3800]) / 700)), 22)
    edge = 700 * (10 ** (mel / 2595) - 1)
    freq = np.arange(129)[:, None] * RATE / 256
    bank = np.clip(np.minimum((freq - edge[:-2]) / np.diff(edge)[:-1],
                              (edge[2:] - freq) / np.diff(edge)[1:]), 0, None)
    k, n = np.arange(13)[:, None], np.arange(20)
    dct = np.sqrt(2 / 20) * np.cos(np.pi * k * (2 * n + 1) / 40)
    dct[0] /= np.sqrt(2)
    return np.log(power @ bank + 1) @ dct.T


def summary(*segments):
    c = np.concatenate([cepstra(s - s.mean()) for s in segments])
    return np.r_[c.mean(0), c.std(0)]


def peak_db(*segments):
    return 10 * np.log10(max((framed(s) ** 2).mean(1).max() for s in segments) + 1e-9)


def read(path):
    with wave.open(str(path)) as audio:
        if audio.getparams()[:3] != (1, 2, RATE):
            raise ValueError("expected mono 16-bit 8 kHz audio")
        x = np.frombuffer(audio.readframes(audio.getnframes()), "<i2").astype(float)
    core = x[HANDLE:-HANDLE]
    if len(core) < 200:
        raise ValueError("no vocal core between the handles")
    outer = x[:EDGE], x[-EDGE:]
    return {"vocal": np.r_[summary(core), np.log(len(core) / RATE)], "handles": summary(*outer),
            "handles_outer_250ms": summary(x[:2000], x[-2000:]),
            "gap_db": peak_db(core) - peak_db(*outer)}


def held_out(x, y, home):
    """Leave one household out; scaling, class weights and fit see training homes only.

    A missing (NaN) value takes its column's median over the training homes; no-op without NaN.
    """
    out = np.empty(len(y), int)
    for h in np.unique(home):
        train = home != h
        z = np.where(np.isnan(x), np.nanmedian(x[train], 0), x) if np.isnan(x).any() else x
        mean, sd = z[train].mean(0), z[train].std(0)
        sd[sd == 0] = 1
        model = LogisticRegression(C=1.0, class_weight="balanced", tol=1e-8, max_iter=20000)
        model.fit((z[train] - mean) / sd, y[train])
        out[~train] = model.predict((z[~train] - mean) / sd)
    return out


def confusion(y, guess, home):
    table = np.zeros((home.max() + 1, 3, 3), int)
    np.add.at(table, (home, y, guess), 1)
    return table


def macro_f1(table):
    hit = np.diagonal(table, axis1=-2, axis2=-1)
    total = table.sum(-1) + table.sum(-2)
    return np.where(total > 0, 2 * hit / np.maximum(total, 1), 0.0).mean(-1)


def priors(y, home, rng):
    """Majority and prior-proportional guessing, both from training homes only."""
    majority, share = np.empty(len(y), int), np.empty((len(y), 3))
    for h in np.unique(home):
        count = np.bincount(y[home != h], minlength=3)
        majority[home == h], share[home == h] = count.argmax(), count / count.sum()
    guesses = [macro_f1(confusion(y, (rng.random((len(y), 1)) > share.cumsum(1)[:, :2]).sum(1),
                                  home).sum(0)) for _ in range(2000)]
    return float(macro_f1(confusion(y, majority, home).sum(0))), float(np.mean(guesses))


def shuffled_blocks(y, home, block, rng):
    """Permute labels between whole cat-context-session blocks inside each household."""
    out = y.copy()
    for h in np.unique(home):
        ids = np.unique(block[home == h])
        labels = [y[block == b][0] for b in ids]
        for b, new in zip(ids, rng.permutation(labels)):
            out[block == b] = new
    return out


def _null(task):
    x, y, home, block, seed = task
    fake = shuffled_blocks(y, home, block, np.random.default_rng(seed))
    return float(macro_f1(confusion(fake, held_out(x, fake, home), home).sum(0)))


def interval(values):
    return [round(float(v), 4) for v in np.percentile(values, [2.5, 97.5])]


def compare(vocal, handles, y, home):
    """Paired macro-F1 with a household bootstrap of the fixed held-out predictions."""
    _, home = np.unique(home, return_inverse=True)
    guesses = [held_out(x, y, home) for x in (vocal, handles)]
    tables = [confusion(y, g, home) for g in guesses]
    homes = home.max() + 1
    draw = np.random.default_rng(SEED).integers(0, homes, (10000, homes))
    v, h = (macro_f1(t[draw].sum(1)) for t in tables)
    point = [float(macro_f1(t.sum(0))) for t in tables]
    return {"clips": len(y), "households": int(homes),
            "vocal_macro_f1": round(point[0], 4), "vocal_ci95": interval(v),
            "handles_macro_f1": round(point[1], 4), "handles_ci95": interval(h),
            "delta": round(point[0] - point[1], 4), "delta_ci95": interval(v - h)}, tables, guesses


def detail(table):
    t = table.sum(0)
    total = t.sum(0) + t.sum(1)
    return {"accuracy": round(float(np.trace(t) / t.sum()), 4),
            "per_class_f1": {c: round(float(2 * t[i, i] / total[i]), 4) for i, c in enumerate(LABELS)},
            "confusion_actual_rows_predicted_columns": t.tolist()}


def run(folder, *, permutations=1000, predictions=None):
    return _evaluate(folder, *admit(folder), permutations, predictions)


def _evaluate(folder, rows, dropped, permutations, predictions=None):
    y = np.array([LABELS.index(r[1]) for r in rows])
    homes = {}
    for _, label, owner, _ in rows:
        homes.setdefault(owner, Counter())[label] += 1
    order = sorted(homes, key=lambda o: (-homes[o].total(), *(-homes[o][c] for c in LABELS)))
    home = np.array([order.index(r[2]) for r in rows])
    blocks = sorted({r[3] for r in rows})
    block = np.array([blocks.index(r[3]) for r in rows])
    clips = [read(Path(folder) / r[0]) for r in rows]
    arm = {k: np.array([c[k] for c in clips]) for k in clips[0]}

    primary, tables, guesses = compare(arm["vocal"], arm["handles"], y, home)
    if predictions:
        with open(predictions, "w", newline="") as stream:
            csv.writer(stream).writerows(zip([r[0] for r in rows], y, *guesses))
    majority, guess = priors(y, home, np.random.default_rng(SEED))
    prior = max(majority, guess)
    seeds = np.random.SeedSequence(SEED).spawn(permutations)
    null = {}
    with Pool(min(8, os.cpu_count() or 1)) as pool:
        for name, table in zip(("vocal", "handles"), tables):
            scores = np.array(pool.map(_null, [(arm[name], y, home, block, s) for s in seeds], 8))
            hits = np.sum(scores >= macro_f1(table.sum(0)))
            null[name] = {"null_mean": round(float(scores.mean()), 4),
                          "p": round(float((1 + hits) / (1 + permutations)), 4)}

    def subset(keep, vocal=arm["vocal"], handles=arm["handles"]):
        if len(set(home[keep])) < 2:
            return None  # nothing left to hold out
        return compare(vocal[keep], handles[keep], y[keep], home[keep])[0]

    every = np.ones(len(y), bool)
    return {
        "admitted": len(rows), "dropped_miscoded_duplicates": dropped, "label_order": LABELS,
        "class_support": dict(sorted(Counter(r[1] for r in rows).items())), "blocks": len(blocks),
        "verdict": verdict(primary["vocal_ci95"], primary["delta_ci95"], prior),
        "prior": {"majority_macro_f1": round(majority, 4),
                  "proportional_guess_macro_f1": round(guess, 4), "reference": round(prior, 4)},
        "primary": primary, "block_permutation": null,
        "vocal": detail(tables[0]), "handles": detail(tables[1]),
        "households": [
            {"id": f"H{i + 1:02d}", "support": dict(zip(LABELS, map(int, v.sum(1)))),
             "vocal_correct": int(np.trace(v)), "handles_correct": int(np.trace(h))}
            for i, (v, h) in enumerate(zip(*tables))],
        "sensitivity_exploratory": {
            "handles_outer_250ms_only": subset(every, handles=arm["handles_outer_250ms"]),
            "clips_with_20db_core_to_handle_gap": subset(arm["gap_db"] >= 20),
            "without_largest_household": subset(home != 0),
            "vocal_without_duration": subset(every, vocal=arm["vocal"][:, :-1])}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--predictions", type=Path, help="private per-clip output; never commit it")
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/c01_requirements.txt first\n")
    print(json.dumps(run(args.folder, predictions=args.predictions), indent=1))
