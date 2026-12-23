"""Exploratory, chosen after the T-65 band scores were seen: does identity fall off between clips of
the same reference band (median about 40 release files apart) and the near band?
Plan and results: research/runs/2026-12-23-t65-file-band-distance.md

    python -m experiments.dogspeak_file_bands_explore DIR   # DIR as for dogspeak_file_bands score

Each reference clip is matched against its own band's centroid with that clip left out. The same
scores are also given over same-breed dog pairs only, since a pair of different breeds may be told
apart by breed alone. Output is aggregate only.
"""

import argparse
import json
from itertools import combinations
from pathlib import Path

from experiments import dogspeak_file_bands as fb

np = fb.np


def leave_one_out(band):
    """Dogs x dogs share correct when band clips are matched to their own band's centroids, each
    tested clip left out: (t_a - t_b).(R_i without a - R_j without b) > 0, ties 0.5."""
    dogs, clips = band.shape[:2]
    loo = (band.sum(1, keepdims=True) - band) / (clips - 1)  # dogs x clips x features
    a = np.zeros((dogs, dogs))
    for i, j in combinations(range(dogs), 2):
        gain = (np.einsum("af,af->a", band[i], loo[i])[:, None] - band[i] @ loo[j].T
                - (band[j] @ loo[i].T).T + np.einsum("bf,bf->b", band[j], loo[j])[None, :])
        a[i, j] = a[j, i] = ((gain > 0) + 0.5 * (gain == 0)).mean()
    return a


def explore(folder):
    kept, _, _ = fb.admit(folder)
    x = np.array([[[fb.t6.features(np.frombuffer(c, "<i2").astype(float)) for c, _ in band]
                   for band in kept[d]] for d in kept])
    z = ((x - x.mean((0, 1, 2))) / np.where(x.std((0, 1, 2)) > 0, x.std((0, 1, 2)), 1))[..., 1:]
    ranks = np.array([[[k for _, k in band] for band in kept[d]] for d in kept])
    weight = np.random.default_rng(fb.SEED).multinomial(len(kept), np.full(len(kept), 1 / len(kept)),
                                                       fb.RESAMPLES)
    ref = z[:, 0].mean(1)
    acc = {"R_leave_one_out": leave_one_out(z[:, 0]),
           "N": fb.observed(fb.table(ref, z[:, 1])), "F": fb.observed(fb.table(ref, z[:, 2]))}
    point = {k: fb.pair_mean(a, np.ones((1, len(kept))))[0] for k, a in acc.items()}
    boot = {k: fb.pair_mean(a, weight) for k, a in acc.items()}
    i, j = np.triu_indices(fb.CLIPS, 1)
    spread = np.median(np.abs(ranks[:, 0, i] - ranks[:, 0, j]), 1)
    out = {"dogs": len(kept), "release_files_between_R_clips_median_per_dog": fb.describe(spread)}
    for k in acc:
        out[f"acc_{k}"] = round(float(point[k]), 4)
        out[f"acc_{k}_ci95"] = fb.ci(boot[k])
    for k in ("N", "F"):
        out[f"ratio_{k}_over_R"] = round(float((point[k] - .5) / (point["R_leave_one_out"] - .5)), 4)
        out[f"ratio_{k}_over_R_ci95"] = fb.ci((boot[k] - .5) / (boot["R_leave_one_out"] - .5))
    breed = {r["dog_id"]: r["breed"] for r in fb.t6.metadata(folder)}
    breed = np.array([breed[d] for d in kept])
    same = (breed[:, None] == breed[None, :]) & ~np.eye(len(kept), dtype=bool)
    point = {k: masked_mean(a, np.ones((1, len(kept))), same)[0] for k, a in acc.items()}
    boot = {k: masked_mean(a, weight, same) for k, a in acc.items()}
    out["same_breed_pairs"] = {"pairs": int(same.sum() // 2), **{
        f"acc_{k}": [round(float(point[k]), 4), fb.ci(boot[k])] for k in acc},
        "ratio_F_over_N": [round(float((point["F"] - .5) / (point["N"] - .5)), 4),
                           fb.ci((boot["F"] - .5) / (boot["N"] - .5))]}
    return out


def masked_mean(a, weight, mask):
    """pair_mean restricted to the dog pairs where mask is true (mask has a false diagonal)."""
    return (np.einsum("bi,ij,bj->b", weight, a * mask, weight)
            / np.einsum("bi,ij,bj->b", weight, mask.astype(float), weight))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/dogspeak_requirements.txt first\n")
    print(json.dumps(explore(args.folder), indent=1))


if __name__ == "__main__":
    main()
