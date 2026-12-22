"""Is DogSpeak dog identity mostly recording locality? Random clips versus distant file blocks.
Plan: research/runs/2026-12-22-dogspeak-identity-file-blocks.md

    python -m experiments.dogspeak_identity_blocks DIR   # DIR holds T-6's metadata.csv and clips/

DIR stays outside Git. Printed output is aggregate only; no dog ID, file name or file number appears.
"""

import argparse
import json
from multiprocessing import Pool
from pathlib import Path

from experiments import dogspeak_split_audit as t6  # first: it pins BLAS to one thread

try:
    import numpy as np
    from scipy.stats import spearmanr
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
except ImportError:  # the offline CI runs the tests without third-party packages
    np = None

SEED, DRAWS, HALF, RESAMPLES, BIG, PROCESSES = 20261221, 20, 10, 10000, 500, 2


def random_split(dogs, seed):
    """Training mask over clips stored dog by dog: one shuffle per dog, HALF of its clips train."""
    rng = np.random.default_rng(seed)
    return np.concatenate([rng.permutation(t6.CLIPS) < HALF for _ in range(dogs)])


def block_split(numbers, low_trains):
    """Training mask: each dog's HALF lowest file numbers train (or, reversed, its highest)."""
    rank = numbers.argsort(1).argsort(1)
    return ((rank < HALF) == low_trains).ravel()


def fit(task):
    """Per-dog top-1 and top-5 hits on the test clips, and the solver's iteration count."""
    x, y, train = task
    model = make_pipeline(StandardScaler(), LogisticRegression(
        C=1.0, class_weight="balanced", max_iter=5000)).fit(x[train], y[train])
    truth = y[~train]
    top = np.argsort(-model.predict_proba(x[~train]), 1, kind="stable")[:, :5]  # classes are 0..n-1
    dogs = y.max() + 1
    return (np.bincount(truth, top[:, 0] == truth, dogs),
            np.bincount(truth, (top == truth[:, None]).any(1), dogs), int(model[-1].n_iter_.max()))


def resample(dogs, seed=SEED):
    """How often each dog is drawn in each of RESAMPLES draws of the dogs with replacement."""
    return np.random.default_rng(seed).multinomial(dogs, np.full(dogs, 1 / dogs), RESAMPLES)


def ci(values):
    return [round(float(v), 4) for v in np.percentile(values, [2.5, 97.5])]


def summary(hits_r, hits_b, chance):
    """R (mean over draws), B (mean of both directions) and their ratio above chance, with dog
    resampling intervals; hits are (fits, dogs) counts out of HALF test clips per dog."""
    times = resample(hits_r.shape[1])
    point = (hits_r / HALF).mean(1).mean(), (hits_b / HALF).mean(1).mean()
    boot = [(times @ h.T / HALF / h.shape[1]).mean(1) for h in (hits_r, hits_b)]

    def ratio(r, b):
        return (b - chance) / (r - chance)
    per_draw = (hits_r / HALF).mean(1)
    return {"chance": round(chance, 4), "dogs": hits_r.shape[1],
            "random_R": round(float(point[0]), 4), "random_R_ci95": ci(boot[0]),
            "random_R_draw_min_max": [round(float(per_draw.min()), 4), round(float(per_draw.max()), 4)],
            "blocks_B": round(float(point[1]), 4), "blocks_B_ci95": ci(boot[1]),
            "blocks_low_trains": round(float((hits_b[0] / HALF).mean()), 4),
            "blocks_high_trains": round(float((hits_b[1] / HALF).mean()), 4),
            "ratio": round(float(ratio(*point)), 4), "ratio_ci95": ci(ratio(*boot))}


def verdict(top1):
    if top1["random_R_ci95"][0] <= top1["chance"]:
        return "inconclusive: R not above chance"
    if top1["ratio_ci95"][1] < 0.5:
        return "recording locality explains much of identity (supported within scope)"
    if top1["ratio_ci95"][0] >= 0.8:
        return "identity transfers across distant parts of the file order"
    return "inconclusive"


def order_check(x, numbers):
    """Per dog, Spearman correlation over its clip pairs between file-number distance and the
    Euclidean distance of features standardized over all clips."""
    z = ((x - x.mean(0)) / x.std(0)).reshape(len(numbers), t6.CLIPS, -1)
    i, j = np.triu_indices(t6.CLIPS, 1)
    return np.array([spearmanr(np.abs(n[i] - n[j]), np.linalg.norm(d[i] - d[j], axis=1))[0]
                     for d, n in zip(z, numbers)])


def distances(numbers, release):
    """Per dog, counted in that dog's release files: share of its range the clips cover, files
    strictly between the blocks at the boundary, and the step between the block medians."""
    out = []
    for n, rel in zip(numbers, release):
        if not np.isin(n, rel).all():
            raise ValueError("a sampled clip is missing from its dog's release files")
        p = np.searchsorted(rel, np.sort(n))
        out.append(((p[-1] - p[0]) / (len(rel) - 1), p[HALF] - p[HALF - 1] - 1,
                    np.median(p[HALF:]) - np.median(p[:HALF])))
    return np.array(out)


def describe(values):
    return {k: round(float(f(values)), 4) for k, f in (("min", np.min), ("median", np.median),
                                                        ("max", np.max))}


def score(folder):
    rows, dropped = t6.admit(folder)
    dogs = list(dict.fromkeys(r[2] for r in rows))
    if [r[2] for r in rows] != list(np.repeat(dogs, t6.CLIPS)):
        raise ValueError("clips are not stored dog by dog")
    release = {}
    for r in t6.metadata(folder):
        release.setdefault(r["dog_id"], []).append(int(r["filename"].split("_")[0]))
    release = [np.sort(release[d]) for d in dogs]
    big = np.array([len(rel) >= BIG for rel in release])
    x = np.array([t6.features(np.frombuffer(r[4], "<i2").astype(float)) for r in rows])
    y = np.repeat(np.arange(len(dogs)), t6.CLIPS)
    numbers = np.array([r[3] for r in rows]).reshape(len(dogs), t6.CLIPS)
    masks = [random_split(len(dogs), s) for s in range(SEED, SEED + DRAWS)]
    masks += [block_split(numbers, True), block_split(numbers, False)]
    with Pool(PROCESSES) as pool:
        fits = pool.map(fit, [(x, y, m) for m in masks], 1)
    hit1, hit5 = (np.array([f[k] for f in fits]) for k in (0, 1))
    top1 = summary(hit1[:DRAWS], hit1[DRAWS:], 1 / len(dogs))
    rho = order_check(x, numbers)
    gaps = distances(numbers, release)
    found = verdict(top1)
    order_ci = ci(resample(len(dogs)) @ rho / len(dogs))
    if found.startswith("identity transfers"):
        found += (": across distant parts of a channel" if order_ci[0] > 0
                  else ": file order shows no locality, so it says only that file order does not matter")
    names = ("share_of_release_range_covered", "release_files_strictly_between_blocks_at_boundary",
             "release_files_between_block_medians")
    return {"dogs": len(dogs), "clips": len(rows), "dropped": dropped, "fits": len(fits),
            "max_solver_iterations": max(f[2] for f in fits), "verdict": found, "top1": top1,
            "order_check_spearman_mean": round(float(rho.mean()), 4), "order_check_ci95": order_ci,
            "order_check_dogs_above_zero": int((rho > 0).sum()),
            "subset_500_plus_release_clips_top1": summary(hit1[:DRAWS, big], hit1[DRAWS:, big],
                                                          1 / len(dogs)),
            "top5": summary(hit5[:DRAWS], hit5[DRAWS:], 5 / len(dogs)),
            "block_distance_all": {k: describe(gaps[:, i]) for i, k in enumerate(names)},
            "block_distance_subset": {k: describe(gaps[big, i]) for i, k in enumerate(names)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/dogspeak_requirements.txt first\n")
    print(json.dumps(score(args.folder), indent=1))


if __name__ == "__main__":
    main()
