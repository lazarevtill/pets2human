"""Exploratory checks after the single T-59 distance scoring run; none changes the verdict.
Plan and results: research/runs/2026-12-23-t59-distance-novelty.md

    python -I experiments/t59_distance_novelty_explore.py DIR > research/runs/2026-12-23-t59-distance-novelty-exploratory.json

1. Second route: the primary and per-round AUROCs recounted with scipy's cdist and Mann-Whitney U,
   not the harness's distance or pair code.
2. Why the dog interval is narrow: bootstrap correlation between rounds, and the pooled AUROC
   with each round left out (breeds, not dogs, as the unit).
3. Where the left-out breed sits: distance of its centroid to the nearest trained centroid and to
   the reference mean, against the same for the trained centroids.
4. Rival (e): the primary without the log-duration feature (40 of 41 features).
5. Dog profile: distance from the dog's mean z-vector, not the mean of its clip distances, to the
   nearest trained centroid. Clip noise does not average out of a mean of distances.
(6 in the record uses published round values only.) Added after the independent check of PR #95:
7. Breed kept in the reference: the same pairs, but each novel dog is scored, with the known
   dogs, against the cell's reference plus every other dog of its breed. No breed is novel, so
   the AUROC shows how far distance alone ranks breeds; left out minus kept is what novelty adds.
8. Rounds as the unit: the pooled AUROC over all 5^5 equally likely draws of whole rounds.
Aggregate only, as the main harness.
"""

import argparse
import itertools
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # -I leaves the repo root off the path

from experiments.dogspeak_split_audit import CLIPS, admit, features, rounded  # noqa: E402
from experiments.h3_unseen_breed import clips_of, dog_weights, np, pairs, pooled_auc  # noqa: E402
from experiments.t59_distance_novelty import EXPECTED, cells, clip_distances, counts  # noqa: E402
from scipy.spatial.distance import cdist  # noqa: E402
from scipy.stats import mannwhitneyu  # noqa: E402


def second_route(x, breed, grid, names):
    """Per round and pooled: sum of U over cells / sum of pairs, distances from cdist."""
    u, n = np.zeros(len(names)), np.zeros(len(names))
    for r, novel, train, held, _ in grid:
        ref = x[clips_of(train)]
        mu, sd = ref.mean(0), ref.std(0)
        z = (ref - mu) / sd
        dog_of = np.repeat(train, CLIPS)
        centres = np.array([z[breed[dog_of] == b].mean(0) for b in np.unique(breed[train])])
        dog_score = {}
        for d in np.r_[novel, held]:
            dog_score[d] = cdist((x[d * CLIPS:(d + 1) * CLIPS] - mu) / sd, centres).min(1).mean()
        a, b = [dog_score[d] for d in novel], [dog_score[d] for d in held]
        u[r] += mannwhitneyu(a, b).statistic
        n[r] += len(a) * len(b)
    return {"pooled": round(float(u.sum() / n.sum()), 4),
            "per_round": {name: round(float(u[i] / n[i]), 4) for i, name in enumerate(names)}}


def rounds_and_jackknife(x, breed, grid, names, w):
    groups = []
    for r, novel, train, held, _ in grid:
        s = clip_distances(x, breed, train, np.r_[novel, held]).mean(1)
        groups.append((r, pairs(novel, held, s[:len(novel)], s[len(novel):])))
    boot = np.array([pooled_auc([g for i, g in groups if i == r], w) for r in range(len(names))])
    one = np.ones((1, len(breed)))
    left_out = {name: round(float(pooled_auc([g for i, g in groups if i != r], one)[0]), 4)
                for r, name in enumerate(names)}
    return {"bootstrap_correlation_between_rounds": np.corrcoef(boot).round(3).tolist(),
            "bootstrap_sd_per_round": rounded(boot.std(1)),
            "bootstrap_sd_pooled": round(float(pooled_auc([g for _, g in groups], w).std()), 4),
            "pooled_with_one_round_left_out": left_out}


def rounds_as_unit(wins, n):
    """Exact bootstrap over rounds: every ordered draw of len(n) whole rounds, all equally likely."""
    draw = np.array(list(itertools.product(range(len(n)), repeat=len(n))))
    pooled = wins[draw].sum(1) / n[draw].sum(1)
    return {"draws": len(draw), "ci95": rounded(np.percentile(pooled, [2.5, 97.5])),
            "share_at_or_above_0_6": round(float((pooled >= 0.6).mean()), 4)}


def after_check(x, breed, grid, names, w):
    """Checks 7 and 8; no seed beyond the dog resamples. Pairs as in the primary; in check 7 only
    the reference changes, one per novel dog, and it never holds the dog it scores."""
    left, kept, rounds = [], [], []
    for r, novel, train, held, _ in grid:
        s = clip_distances(x, breed, train, np.r_[novel, held]).mean(1)
        left.append(pairs(novel, held, s[:len(novel)], s[len(novel):]))
        rows = []
        for d in novel:
            s = clip_distances(x, breed, np.r_[train, novel[novel != d]], np.r_[d, held]).mean(1)
            rows.append(pairs(novel[:1], held, s[:1], s[1:])[2][0])
        kept.append((novel, held, np.array(rows)))
        rounds.append(r)
    one = np.ones((1, len(breed)))

    def summary(idx):
        lo, kp = [left[i] for i in idx], [kept[i] for i in idx]
        return {"breed_kept_auroc": round(float(pooled_auc(kp, one)[0]), 4),
                "breed_kept_ci95": rounded(np.percentile(pooled_auc(kp, w), [2.5, 97.5])),
                "left_out_auroc": round(float(pooled_auc(lo, one)[0]), 4),
                "left_out_minus_kept": round(float(pooled_auc(lo, one)[0] - pooled_auc(kp, one)[0]), 4),
                "left_out_minus_kept_ci95": rounded(np.percentile(pooled_auc(lo, w) - pooled_auc(kp, w),
                                                                  [2.5, 97.5]))}
    by_round = [[i for i, q in enumerate(rounds) if q == r] for r in range(len(names))]
    return {"breed_kept_in_reference": {"pooled": summary(range(len(grid))),
                                        "per_round": {n: summary(by_round[r]) for r, n in enumerate(names)}},
            "rounds_resampled_as_the_unit": rounds_as_unit(
                np.array([sum(left[i][2].sum() for i in idx) for idx in by_round]),
                np.array([sum(left[i][2].size for i in idx) for idx in by_round]))}


def placement(x, breed, grid, names):
    """Mean over a round's cells, in reference z-units."""
    out = {name: {"novel_to_nearest_trained_centroid": [], "trained_to_nearest_other_trained_centroid": [],
                  "novel_centroid_to_reference_mean": [], "trained_centroids_to_reference_mean": []}
           for name in names}
    for r, novel, train, _, _ in grid:
        ref = x[clips_of(train)]
        mu, sd = ref.mean(0), ref.std(0)
        profile = ((x - mu) / sd).reshape(len(breed), CLIPS, -1).mean(1)
        trained = np.array([profile[train][breed[train] == b].mean(0) for b in np.unique(breed[train])])
        new = profile[novel].mean(0)
        between = cdist(trained, trained)
        np.fill_diagonal(between, np.inf)
        o = out[names[r]]
        o["novel_to_nearest_trained_centroid"].append(cdist(new[None], trained).min())
        o["trained_to_nearest_other_trained_centroid"].append(between.min(1).mean())
        o["novel_centroid_to_reference_mean"].append(np.linalg.norm(new))
        o["trained_centroids_to_reference_mean"].append(np.linalg.norm(trained, axis=1).mean())
    return {name: {k: round(float(np.mean(v)), 3) for k, v in o.items()} for name, o in out.items()}


def profile_distances(x, breed, reference, dogs):
    ref = x[clips_of(reference)]
    mu, sd = ref.mean(0), ref.std(0)
    profile = ((x - mu) / sd).reshape(len(breed), CLIPS, -1).mean(1)
    centres = np.array([profile[reference][breed[reference] == b].mean(0) for b in np.unique(breed[reference])])
    return cdist(profile[dogs], centres).min(1)


def no_duration(x, breed, reference, dogs):
    return clip_distances(x[:, :40], breed, reference, dogs).mean(1)


def variant(x, breed, grid, names, w, score):
    groups, fakes, rounds = [], [], []
    for r, novel, train, held, fake in grid:
        s = score(x, breed, train, np.r_[novel, held])
        groups.append(pairs(novel, held, s[:len(novel)], s[len(novel):]))
        fakes.append(pairs(held[fake], held[~fake], s[len(novel):][fake], s[len(novel):][~fake]))
        rounds.append(r)
    one = np.ones((1, len(breed)))

    def summary(g):
        return {"auroc": round(float(pooled_auc(g, one)[0]), 4),
                "ci95": rounded(np.percentile(pooled_auc(g, w), [2.5, 97.5]))}
    return {"primary": summary(groups), "pseudo_novel_control": summary(fakes),
            "per_round": {name: summary([g for g, i in zip(groups, rounds) if i == r])["auroc"]
                          for r, name in enumerate(names)}}


def main(folder):
    rows, _ = admit(folder)
    names = [sorted({r[column] for r in rows}) for column in (0, 1)]
    breed, sex = (np.array([n.index(r[c]) for r in rows[::CLIPS]]) for c, n in enumerate(names))
    grid = cells(breed, sex)
    if counts(grid, breed, names[0]) != EXPECTED:
        sys.exit("stop: rounds differ from #59's counts")
    x = np.array([features(np.frombuffer(r[4], "<i2").astype(float)) for r in rows])
    w = dog_weights(breed, 10000)
    return {"label": "exploratory, decided after the scored run; no verdict changes",
            "second_route_primary": second_route(x, breed, grid, names[0]),
            "interval_and_breeds": rounds_and_jackknife(x, breed, grid, names[0], w),
            "placement_of_breed_centroids": placement(x, breed, grid, names[0]),
            "without_log_duration": variant(x, breed, grid, names[0], w, no_duration),
            "dog_profile_distance": variant(x, breed, grid, names[0], w, profile_distances),
            "after_independent_check": {
                "label": "exploratory, decided after the independent check; no verdict changes",
                **after_check(x, breed, grid, names[0], w)}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    print(json.dumps(main(parser.parse_args().folder), indent=1))
