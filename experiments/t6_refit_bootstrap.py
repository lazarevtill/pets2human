"""Do fixed-prediction dog-bootstrap intervals understate uncertainty on T-6's data?
Plan: research/runs/2026-12-22-t6-refit-bootstrap.md

    python -m experiments.t6_refit_bootstrap DIR   # DIR: T-6's local S01 folder, outside Git

Sample, features, folds and classifier come unchanged from experiments/dogspeak_split_audit.py.
Printed output is aggregate only; no dog or file name.
"""

import argparse
import json
import time
from functools import partial
from multiprocessing import Pool
from pathlib import Path

from experiments.dogspeak_split_audit import (CLIPS, SEED, admit, arms, dog_folds, features,
                                              held_out_counts, macro_f1, np, random_folds)

FIXED_RESAMPLES, REFIT_RESAMPLES, WORKERS = 2000, 500, 2
REFIT_SEEDS = (SEED, SEED + 1, SEED + 2)


def summary(values):
    low, high = np.percentile(values, [2.5, 97.5])
    return {"mean": float(values.mean()), "median": float(np.median(values)), "ci95": [float(low), float(high)],
            "width": float(high - low), "sd": float(values.std(ddof=1))}


def fixed(counts, label, resamples=FIXED_RESAMPLES, seed=SEED):
    """Held-out macro-F1 and gap over dogs resampled within breed, stored counts (split, dog, truth, guess)."""
    rng = np.random.default_rng(seed)
    times = np.zeros((resamples, len(label)), int)  # as in T-6's compare
    for c in np.unique(label):
        dogs = np.flatnonzero(label == c)
        times[:, dogs] = rng.multinomial(len(dogs), np.full(len(dogs), 1 / len(dogs)), resamples)
    f1 = macro_f1(np.einsum("bd,sdtg->bstg", times, counts, optimize=True))
    return f1[:, 1], f1[:, 0] - f1[:, 1]


def draw(label, other, rng):
    """Dogs drawn within breed; copies of one dog share its held-out fold and its random dealing."""
    pick = np.concatenate([rng.choice(np.flatnonzero(label == c), (label == c).sum())
                           for c in np.unique(label)])
    dogs, copy = np.unique(pick, return_inverse=True)
    held = dog_folds(label[dogs] * (other.max() + 1) + other[dogs], rng)[copy]
    dealt = random_folds(len(dogs), rng).reshape(-1, CLIPS)[copy]
    return pick, held, dealt


def refit(x, label, other, seed):
    """Held-out macro-F1 and gap after refitting both arms on one resample."""
    pick, held, dealt = draw(label, other, np.random.default_rng(seed))
    rows = (pick[:, None] * CLIPS + np.arange(CLIPS)).ravel()
    y = np.repeat(label[pick], CLIPS)
    out, rand = (macro_f1(held_out_counts(x[rows], y, fold).sum(0))
                 for fold in (np.repeat(held, CLIPS), dealt.ravel()))
    return out, rand - out


def verdict(ratios):
    """ratios: one list per quantity, one ratio per refit seed."""
    if all(r <= 1.25 for rs in ratios for r in rs):
        return "standard adequate"
    if any(sum(r >= 1.5 for r in rs) >= 2 for rs in ratios):
        return "understates"
    return "inconclusive"


def report(x, breed, sex, workers=WORKERS, fixed_resamples=FIXED_RESAMPLES, refit_resamples=REFIT_RESAMPLES):
    fixed_arms = {}
    for seed in REFIT_SEEDS:  # only the first is the plan's fixed arm; the others are check 3
        counts = arms(x, breed, sex, [seed])[0]
        f1 = macro_f1(counts.sum(1))
        held, gap = fixed(counts, breed, fixed_resamples)
        fixed_arms[seed] = {"held_out_macro_f1": float(f1[1]), "random_macro_f1": float(f1[0]),
                            "gap": float(f1[0] - f1[1]), "held_out": summary(held), "gap_resampled": summary(gap)}
    base = fixed_arms[SEED]
    tasks = [s for seed in REFIT_SEEDS for s in np.random.SeedSequence(seed).spawn(refit_resamples)]
    with Pool(workers) as pool:
        found = np.array(pool.map(partial(refit, x, breed, sex), tasks, 10)).reshape(len(REFIT_SEEDS), -1, 2)
    refits, ratios = {}, [[], []]
    for seed, values in zip(REFIT_SEEDS, found):
        held, gap = summary(values[:, 0]), summary(values[:, 1])
        own = fixed_arms[seed]
        for i, (now, key) in enumerate(((held, "held_out"), (gap, "gap_resampled"))):
            ratios[i].append(now["width"] / base[key]["width"])
            now.update(width_ratio=ratios[i][-1], sd_ratio=now["sd"] / base[key]["sd"],
                       width_ratio_vs_same_seed_fold_draw=now["width"] / own[key]["width"])
        refits[seed] = {"held_out": held, "gap": gap}
    return {"dogs": len(breed), "clips": len(x), "workers": workers, "fixed_resamples": fixed_resamples,
            "refit_resamples": refit_resamples, "verdict": verdict(ratios),
            "width_ratios": {"held_out": ratios[0], "gap": ratios[1]},
            "fixed_seed_20261221": base, "fixed_other_fold_draws_check": {
                str(s): fixed_arms[s] for s in REFIT_SEEDS[1:]},
            "refit": {str(s): v for s, v in refits.items()}}


def rounded(value):
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, list):
        return [rounded(v) for v in value]
    return round(value, 4) if isinstance(value, float) else value


def score(folder):
    start = time.perf_counter()
    rows, _ = admit(folder)
    x = np.array([features(np.frombuffer(r[4], "<i2").astype(float)) for r in rows])
    names = [sorted({r[column] for r in rows}) for column in (0, 1)]
    breed, sex = (np.array([n.index(r[c]) for r in rows[::CLIPS]]) for c, n in enumerate(names))
    found = report(x, breed, sex)
    found["breed_order"], found["seconds"] = names[0], time.perf_counter() - start
    return rounded(found)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/dogspeak_requirements.txt first\n")
    print(json.dumps(score(args.folder), indent=1))
