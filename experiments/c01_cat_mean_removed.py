"""Is C01 easier to repeat when each cat's mean is removed from the features?
Frozen plan: Amendment 1 of research/runs/2026-12-21-c01-homes-needed.md

    python -m experiments.c01_cat_mean_removed WAV_DIR

WAV_DIR holds the CatMeows dataset.zip clips, kept outside Git. The output is aggregate only.
"""

import json
import sys
from math import sqrt
from pathlib import Path

import numpy as np
from scipy.stats import pearsonr, t

from experiments.c01_handle_control import LABELS, admit, compare, read
from experiments.c01_homes_needed import C01, TARGET, homes_needed, report, verdict

CANDIDATE = 34  # homes in the audit's best candidate collection
KNOWN = {"vocal_macro_f1": 0.455, "handles_macro_f1": 0.407}  # C01's record, this version


def remove_cat_means(x, cat):
    out = x.copy()
    for c in np.unique(cat):
        out[cat == c] -= x[cat == c].mean(0)
    return out


def per_home(vocal, handles, y, home):
    """C01's one-home-out comparison, with its published per-home counts."""
    summary, tables, _ = compare(vocal, handles, y, home)
    return summary, [{"support": dict(zip(LABELS, map(int, v.sum(1)))), "vocal_correct": int(np.trace(v)),
                      "handles_correct": int(np.trace(h))} for v, h in zip(*tables)]


def advantage(homes):
    return np.array([(h["vocal_correct"] - h["handles_correct"]) / sum(h["support"].values()) for h in homes])


def jackknife_spread(means):
    """Spread between homes implied by the means with one home left out; the plain one if nothing is refitted."""
    return (len(means) - 1) * float(np.std(means, ddof=1))


def same_spread(a, b):
    """Pitman-Morgan: paired values have equal variances if their sum and difference are uncorrelated."""
    return {"spread_ratio": float(b.std(ddof=1) / a.std(ddof=1)), "p": float(pearsonr(a + b, a - b)[1])}


def version(vocal, handles, y, home, comparison):
    """Run the follow-up analyses with an already checked full-cohort comparison."""
    summary, homes = comparison
    d = advantage(homes)
    without = [advantage(per_home(vocal[k], handles[k], y[k], home[k])[1]).mean()
               for k in (home != h for h in np.unique(home))]
    refitted = jackknife_spread(without)
    half = t.ppf(0.975, len(d) - 1) * d.std(ddof=1) / sqrt(len(d))
    figures = report(homes)
    del figures["pooled_macro_f1"]  # constants of the first plan, not computed from these counts
    return d, {"pooled": summary, "households": homes, "mean_advantage_ci95": [d.mean() - half, d.mean() + half],
               "verdict_34_homes_are_enough": verdict(figures["primary"]["homes_needed_ci95"], CANDIDATE),
               "spread_with_refitting": refitted, "homes_needed_with_refitting": homes_needed(TARGET, refitted),
               **figures}


def run(folder):
    rows, _ = admit(folder)
    y = np.array([LABELS.index(r[1]) for r in rows])
    cat, owner = (np.array(x) for x in zip(*((r[3][0], r[2]) for r in rows)))
    published = json.loads(C01.read_text())
    names, clips = np.unique(owner, return_counts=True)
    # C01 numbers homes by size, ties by the number of clips per situation.
    order = sorted(names, key=lambda o: (-clips[names == o][0], *(-np.sum(y[owner == o] == k) for k in range(3))))
    home = np.array([order.index(o) for o in owner])
    sound = [read(Path(folder) / r[0]) for r in rows]
    arms = [np.array([s[k] for s in sound]) for k in ("vocal", "handles")]
    # Check both published comparisons before any leave-one-home-out refits or planning statistics.
    original = per_home(*arms, y, home)
    if original[0] != published["primary"] or original[1] != [
            {k: v for k, v in h.items() if k != "id"} for h in published["households"]]:
        raise ValueError("C01's published result does not reproduce")
    centered = [remove_cat_means(x, cat) for x in arms]
    adjusted = per_home(*centered, y, home)
    if any(round(adjusted[0][k], 3) != v for k, v in KNOWN.items()):
        raise ValueError("C01's published scores for this version do not reproduce")
    frozen, before = version(*arms, y, home, original)
    removed, after = version(*centered, y, home, adjusted)
    return {"each_cats_mean_removed": after, "frozen_pipeline": before,
            "removed_versus_frozen": same_spread(frozen, removed)}


if __name__ == "__main__":
    print(json.dumps(json.loads(json.dumps(run(sys.argv[1])), parse_float=lambda x: round(float(x), 4)), indent=1))
