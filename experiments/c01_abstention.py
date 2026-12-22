"""C01 H3 pilot: does abstaining on low-confidence meows raise accuracy in unseen homes?
Frozen plan: research/runs/2026-12-22-c01-abstention-pilot.md

    python -m experiments.c01_abstention WAV_DIR

WAV_DIR holds the CatMeows dataset.zip clips, kept outside Git. The printed JSON is aggregate only:
homes are numbered as in C01, and no clip, cat, owner or session code, feature or prediction appears.
"""

import json
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression

from experiments.c01_cat_mean_removed import remove_cat_means
from experiments.c01_handle_control import LABELS, SEED, admit, confusion, macro_f1, read
from experiments.c01_homes_needed import C01

TARGETS, PRIMARY, DRAWS = (0.5, 0.7), 0.5, 10000
CENTRED_F1 = 0.455  # #24's pooled macro-F1 of the meow with each cat's mean removed


def interval(values):
    """95% percentile interval, unrounded so the decision rule sees the exact ends."""
    return np.percentile(values, [2.5, 97.5]).tolist()


def proba(x, y, train, test):
    """C01's classifier: scaling, class weights and fit see the training rows only."""
    mean, sd = x[train].mean(0), x[train].std(0)
    sd[sd == 0] = 1
    model = LogisticRegression(C=1.0, class_weight="balanced", tol=1e-8, max_iter=20000)
    model.fit((x[train] - mean) / sd, y[train])
    if len(model.classes_) != len(LABELS):
        raise ValueError("a situation is missing from a training fold")
    return model.predict_proba((x[test] - mean) / sd)


def held_out(x, y, home):
    """Each clip's class probabilities from the model fitted without its home."""
    p = np.empty((len(y), len(LABELS)))
    for h in np.unique(home):
        p[home == h] = proba(x, y, home != h, home == h)
    return p


def thresholds(x, y, home, targets=TARGETS):
    """Per outer fold, the (1 - target) quantile of inner one-home-out confidences of the training homes."""
    cut = {t: np.empty(home.max() + 1) for t in targets}
    for h in np.unique(home):
        rest = home != h
        inner = held_out(x[rest], y[rest], home[rest]).max(1)
        for t in targets:
            cut[t][h] = np.quantile(inner, 1 - t)
    return cut


def summarize(y, p, cut, home, draw):
    """Selective versus forced accuracy per held-out home; a home with no kept clip has gain 0."""
    guess, keep = p.argmax(1), p.max(1) >= cut[home]
    right = guess == y
    n, kept = np.bincount(home), np.bincount(home, keep).astype(int)
    forced, kept_right = np.bincount(home, right).astype(int), np.bincount(home, right & keep).astype(int)
    gain = np.where(kept > 0, kept_right / np.maximum(kept, 1) - forced / n, 0.0)
    recall = {c: right[keep & (y == i)].mean() for i, c in enumerate(LABELS) if (keep & (y == i)).any()}
    return gain, {
        "mean_gain": gain.mean(), "gain_ci95": interval(gain[draw].mean(1)),
        "mean_coverage": (kept / n).mean(), "pooled_coverage": keep.mean(),
        "homes_without_kept_clips": [f"H{h + 1:02d}" for h in np.flatnonzero(kept == 0)],
        "pooled_forced_accuracy": right.mean(),
        "pooled_selective_accuracy": right[keep].mean() if keep.any() else None,
        "coverage_by_situation": {c: keep[y == i].mean() for i, c in enumerate(LABELS)},
        "forced_balanced_accuracy": np.mean([right[y == i].mean() for i in range(len(LABELS))]),
        "selective_balanced_accuracy": np.mean(list(recall.values())) if recall else None,
        "situations_without_kept_clip": [c for c in LABELS if c not in recall],
        "threshold_range": [cut.min(), cut.max()],
        "households": [{"id": f"H{h + 1:02d}", "clips": int(n[h]), "kept": int(kept[h]),
                        "forced_correct": int(forced[h]), "kept_correct": int(kept_right[h]),
                        "gain": gain[h]} for h in range(len(n))]}


def verdict(gain_ci, difference_ci, coverage):
    if gain_ci[0] > 0 and difference_ci[0] > 0 and 0.40 <= coverage <= 0.60:
        return "supported in the pilot"
    if gain_ci[1] <= 0 or difference_ci[1] < 0:
        return "contradicted for this pipeline"
    return "inconclusive"


def check(probs, y, home, published):
    """Stop before any confidence statistic unless C01's and #24's forced predictions reproduce."""
    for arm, key in (("meow", "vocal_correct"), ("handles", "handles_correct")):
        right = probs[arm].argmax(1) == y
        if [int(np.sum(right[home == h])) for h in range(len(published))] != [h[key] for h in published]:
            raise ValueError(f"C01's published per-home counts do not reproduce ({arm})")
    centred = float(macro_f1(confusion(y, probs["centred_meow"].argmax(1), home).sum(0)))
    if round(centred, 3) != CENTRED_F1:
        raise ValueError("#24's centred meow macro-F1 does not reproduce")
    return centred


def score(arms, y, home, published):
    probs = {arm: held_out(x, y, home) for arm, x in arms.items()}
    centred = check(probs, y, home, published)
    draw = np.random.default_rng(SEED).integers(0, home.max() + 1, (DRAWS, home.max() + 1))
    cuts = {arm: thresholds(x, y, home) for arm, x in arms.items()}
    by_target, gains = {}, {}
    for t in TARGETS:
        by_target[str(t)] = {}
        for arm in arms:
            gains[arm, t], by_target[str(t)][arm] = summarize(y, probs[arm], cuts[arm][t], home, draw)
        for arm in ("meow", "centred_meow"):
            d = gains[arm, t] - gains["handles", t]
            by_target[str(t)][f"{arm}_minus_handles"] = {"mean": d.mean(), "ci95": interval(d[draw].mean(1))}
    primary = by_target[str(PRIMARY)]
    single = [h for h in range(home.max() + 1) if len(np.unique(y[home == h])) == 1]
    return {
        "integrity": {"c01_per_home_correct_counts_reproduced": True, "centred_meow_macro_f1": centred},
        "verdict": verdict(primary["meow"]["gain_ci95"], primary["meow_minus_handles"]["ci95"],
                           primary["meow"]["mean_coverage"]),
        "by_target_coverage": by_target,
        "one_situation_homes": {f"H{h + 1:02d}": {str(t): {arm: gains[arm, t][h] for arm in arms}
                                                  for t in TARGETS} for h in single}}


def run(folder):
    rows, dropped = admit(folder)
    y = np.array([LABELS.index(r[1]) for r in rows])
    cat, owner = (np.array(x) for x in zip(*((r[3][0], r[2]) for r in rows)))
    names, clips = np.unique(owner, return_counts=True)
    # C01 numbers homes by size, ties by the number of clips per situation.
    order = sorted(names, key=lambda o: (-clips[names == o][0], *(-np.sum(y[owner == o] == k) for k in range(3))))
    home = np.array([order.index(o) for o in owner])
    sound = [read(Path(folder) / r[0]) for r in rows]
    meow, handles = (np.array([s[k] for s in sound]) for k in ("vocal", "handles"))
    arms = {"meow": meow, "handles": handles, "centred_meow": remove_cat_means(meow, cat)}
    return {"admitted": len(rows), "dropped_miscoded_duplicates": dropped, "cats": len(set(cat)),
            "homes": len(names), "class_support": dict(zip(LABELS, map(int, np.bincount(y)))),
            "seed": SEED, "bootstrap_draws": DRAWS, "primary_target": PRIMARY,
            **score(arms, y, home, json.loads(C01.read_text())["households"])}


if __name__ == "__main__":
    out = run(sys.argv[1])
    print(json.dumps(json.loads(json.dumps(out, default=float), parse_float=lambda x: round(float(x), 4)),
                     indent=1))
