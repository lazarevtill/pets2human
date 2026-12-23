"""Does a no-fit feature distance flag DogSpeak dogs of a breed left out of the reference set?
Plan: research/runs/2026-12-23-t59-distance-novelty.md

    python -I experiments/t59_distance_novelty.py DIR > research/runs/2026-12-23-t59-distance-novelty.json

DIR is T-6's DogSpeak folder (metadata.csv and clips/), kept outside Git. Nothing is fitted: only
numpy means, SDs and distances. Output is aggregate only: no dog, file name, feature or distance
leaves the process.
"""

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # -I leaves the repo root off the path

from experiments.dogspeak_split_audit import CLIPS, FOLDS, SEED, admit, dog_folds, features, rounded  # noqa: E402
from experiments.h3_unseen_breed import BOOT, clips_of, dog_weights, np, pairs, pooled_auc, verdict  # noqa: E402

try:
    from scipy.stats import mannwhitneyu
except ImportError:
    np = None

# #59's published per-round (novel, known) dog counts; the run stops if the draws differ
EXPECTED = {"chihuahua": (20, 106), "german shepherd": (26, 100), "husky": (24, 102),
            "pitbull": (25, 101), "shiba inu": (31, 95)}
REFERENCE_59 = {"auroc": 0.5608, "ci95": [0.5193, 0.6018], "paired": False}


def cells(breed, sex):
    """#59's rounds, dog folds and pseudo-novel halves, drawn in #59's order (h3_unseen_breed.run)."""
    def by_breed(dogs):
        return [dogs[breed[dogs] == b] for b in np.unique(breed[dogs])]
    out = []
    for r in np.unique(breed):
        rng = np.random.default_rng(SEED + r)
        trained, novel = np.flatnonzero(breed != r), np.flatnonzero(breed == r)
        fold = dog_folds(breed[trained] * (sex.max() + 1) + sex[trained], rng)
        train = [trained[fold != k] for k in range(FOLDS)]
        held = [trained[fold == k] for k in range(FOLDS)]
        for t in train:  # #59's threshold-validation draws, unused here but keep the generator in step
            for d in by_breed(t):
                rng.permutation(d)
        pseudo = [np.concatenate([rng.permutation(d)[:len(d) // 2] for d in by_breed(h)]) for h in held]
        out += [(int(r), novel, train[k], held[k], np.isin(held[k], pseudo[k])) for k in range(FOLDS)]
    return out


def counts(grid, breed, names):
    """Per round: (novel dogs, known dogs). Also checks every dog is novel in 5 cells, known in 4."""
    novel_times, known_times = np.zeros(len(breed), int), np.zeros(len(breed), int)
    for _, novel, train, held, _ in grid:
        assert not np.isin(np.r_[novel, held], train).any(), "a reference set holds a dog it scores"
        novel_times[novel] += 1
        known_times[held] += 1
    assert (novel_times == FOLDS).all() and (known_times == len(names) - 1).all()
    return {names[r]: (int((breed == r).sum()), sum(len(g[3]) for g in grid if g[0] == r))
            for r in range(len(names))}


def clip_distances(x, breed, reference, dogs, to_dogs=False):
    """Distance of each clip of `dogs` to the nearest reference breed centroid (or reference dog),
    after z-scoring every feature with the reference clips' mean and SD. Shape: dogs x CLIPS."""
    ref = x[clips_of(reference)]
    mu, sd = ref.mean(0), ref.std(0)
    profile = ((ref - mu) / sd).reshape(len(reference), CLIPS, -1).mean(1)
    centres = profile if to_dogs else np.array([profile[breed[reference] == b].mean(0)
                                                for b in np.unique(breed[reference])])
    z = (x[clips_of(dogs)] - mu) / sd
    return np.sqrt(((z[:, None] - centres[None]) ** 2).sum(-1)).min(1).reshape(len(dogs), CLIPS)


def clip_pairs(a, b, ca, cb):
    """Dog pairs weighted by the share of their clip pairs the novel clip wins (ties 0.5)."""
    return a, b, ((np.sign(ca[:, :, None, None] - cb[None, None]) + 1) / 2).mean((1, 3))


def run(x, breed, sex, names, boot=BOOT, expected=None):
    grid = cells(breed, sex)
    found = counts(grid, breed, names)
    if expected is not None and found != expected:
        raise SystemExit(f"stop: rounds differ from #59's counts: {found}")
    n, w, one = len(breed), dog_weights(breed, boot), np.ones((1, len(breed)))
    arms = {"centroid": False, "dog": True}
    primary, control = {a: [] for a in arms}, {a: [] for a in arms}
    clips, clip_control, rounds = [], [], []
    total, scored = np.zeros((2, n)), np.zeros((2, n))  # row 0: as novel, row 1: as known
    for r, novel, train, held, fake in grid:
        rounds.append(r)
        nv = len(novel)
        for arm, to_dogs in arms.items():
            c = clip_distances(x, breed, train, np.r_[novel, held], to_dogs)
            s = c.mean(1)
            primary[arm].append(pairs(novel, held, s[:nv], s[nv:]))
            control[arm].append(pairs(held[fake], held[~fake], s[nv:][fake], s[nv:][~fake]))
            if arm == "centroid":
                clips.append(clip_pairs(novel, held, c[:nv], c[nv:]))
                clip_control.append(clip_pairs(held[fake], held[~fake], c[nv:][fake], c[nv:][~fake]))
                total[0, novel] += s[:nv]
                total[1, held] += s[nv:]
                scored[0, novel] += 1
                scored[1, held] += 1

    def summary(groups):
        return {"auroc": round(float(pooled_auc(groups, one)[0]), 4),
                "ci95": rounded(np.percentile(pooled_auc(groups, w), [2.5, 97.5]))}

    def with_control(groups, fakes):
        first, second = summary(groups), summary(fakes)
        return first, {**second, "contains_0_5": second["ci95"][0] <= 0.5 <= second["ci95"][1]}

    def per_round(groups):
        return {name: summary([g for g, i in zip(groups, rounds) if i == r]) for r, name in enumerate(names)}

    u = sum(mannwhitneyu(sa, sb).statistic for *_, sa, sb in primary["centroid"])
    pairs_total = sum(len(a) * len(b) for a, b, *_ in primary["centroid"])
    assert abs(u / pairs_total - pooled_auc(primary["centroid"], one)[0]) < 1e-9, "pooled AUROC disagrees with U"

    first, second = with_control(primary["centroid"], control["centroid"])
    rounds_out = per_round(primary["centroid"])
    for r, name in enumerate(names):
        rounds_out[name] = {"novel_dogs": found[name][0], "known_dogs": found[name][1],
                            "mean_distance_novel": round(float((total[0, breed == r] / FOLDS).mean()), 4),
                            "mean_distance_known": round(float(np.concatenate(
                                [g[4] for g, i in zip(primary["centroid"], rounds) if i == r]).mean()), 4),
                            **rounds_out[name]}
    dog_first, dog_second = with_control(primary["dog"], control["dog"])
    clip_first, clip_second = with_control(clips, clip_control)
    shift = total[0] / scored[0] - total[1] / scored[1]
    return {"verdict": verdict(first["ci95"], second["ci95"]), "cells": len(grid), "dog_resamples": boot,
            "rounds_match_59_counts": expected is not None,
            "primary_distance_auroc": first, "pseudo_novel_control": second,
            "reference_59_confidence_auroc_unpaired": REFERENCE_59,
            "per_round": rounds_out,
            "nearest_reference_dog": {"auroc": dog_first, "pseudo_novel_control": dog_second,
                                      "per_round": per_round(primary["dog"])},
            "breed_shift_left_out_minus_known": {
                "mean": round(float(shift.mean()), 4),
                "ci95": rounded(np.percentile(w @ shift / w.sum(1), [2.5, 97.5])),
                "per_breed": {name: round(float(shift[breed == r].mean()), 4) for r, name in enumerate(names)}},
            "single_clips": {"auroc": clip_first, "pseudo_novel_control": clip_second},
            "self_check_pooled_auroc_matches_mann_whitney": True}


def score(folder):
    start = time.time()
    rows, _ = admit(folder)
    names = [sorted({r[column] for r in rows}) for column in (0, 1)]
    breed, sex = (np.array([n.index(r[c]) for r in rows[::CLIPS]]) for c, n in enumerate(names))
    if counts(cells(breed, sex), breed, names[0]) != EXPECTED:  # checked before any feature or distance
        sys.exit("stop: rounds differ from #59's counts")
    x = np.array([features(np.frombuffer(r[4], "<i2").astype(float)) for r in rows])
    found = run(x, breed, sex, names[0], expected=EXPECTED)
    return {"dogs": len(breed), "clips": len(rows), "breed_order": names[0], **found,
            "seconds": round(time.time() - start)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/dogspeak_requirements.txt first\n")
    print(json.dumps(score(args.folder), indent=1))
