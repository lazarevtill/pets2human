"""Do three vets who watch the same cat at the same moment note the same vocal behaviour? (S423)

    python -m experiments.cat_vocal_rater_agreement inspect TABLE.xlsx   # totals per rater only, raters never compared
    python -m experiments.cat_vocal_rater_agreement score TABLE.xlsx     # once, after the plan is pushed

TABLE.xlsx is supplement S1 of the article (needs numpy, pandas and openpyxl). Output holds totals only.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

MD5 = "cdc47bdc3505a4f1cb52fb4623fe99e4"
VOCAL = "UFEPS.Vocalization"
OTHERS = ["UFEPS.Posture", "UFEPS.Confort", "UFEPS.Activity", "UFEPS.Attitude", "UFEPS.Miscellaneous.Behaviors",
          "UFEPS.Palpation.Sirgical.Wound", "UFEPS-SF.Palpation.Abdomen/flank"]
SOUND = {0: 0, 1: 1, 2: 2, 3: 2}  # quiet or meowing at the observer; purring unprompted; growl, howl or hiss
BAR, SEED, DRAWS = 0.60, 20261224, 10000


def load(path):
    """Cat of each time point, and {item: time points x 3 raters}, nan where not scored."""
    import pandas as pd
    if hashlib.md5(Path(path).read_bytes()).hexdigest() != MD5:
        raise SystemExit("not the pinned file")
    d = pd.read_excel(path, sheet_name="DATA")
    wide = lambda c: d.assign(v=pd.to_numeric(d[c], errors="coerce")).pivot(
        index=["Cat", "Moment.in.Minutes"], columns="Observer", values="v")
    return wide(VOCAL).index.get_level_values(0).to_numpy(), {c: wide(c).to_numpy(float) for c in [VOCAL] + OTHERS}


def table(ratings, classes):
    """Time points x classes: how many of the raters chose each class. Rows without every rating become zero."""
    full = np.isfinite(ratings).all(1)
    return np.stack([(ratings == c).sum(1) for c in classes], 1) * full[:, None]


def kappa(n):
    """Fleiss' kappa of counts (..., time points, classes); zero rows carry no weight."""
    raters = n.sum(-1).max()
    points = (n.sum(-1) > 0).sum(-1)
    agree = (n * (n - 1)).sum((-1, -2)) / (raters * (raters - 1) * points)
    chance = ((n.sum(-2) / (raters * points)[..., None]) ** 2).sum(-1)
    return (agree - chance) / (1 - chance)


def again(n, c):
    """When one rater notes class c, how often another rater notes it at the same moment."""
    raters = n.sum(-1).max()
    return (n[..., c] * (n[..., c] - 1)).sum(-1) / ((raters - 1) * n[..., c].sum(-1))


def resample(cats):
    """Rows of the time points in each of DRAWS samples of cats, as weights per time point."""
    names, of = np.unique(cats, return_inverse=True)
    rng = np.random.default_rng(SEED)
    picks = rng.integers(0, len(names), (DRAWS, len(names)))
    return np.apply_along_axis(np.bincount, 1, picks, minlength=len(names))[:, of]


def weighted(stat, n, w, *a):
    """`stat` after repeating every time point w times, without building the repeated table."""
    raters = n.sum(-1).max()
    pairs, picked, points = w @ (n * (n - 1)), w @ n, w @ (n.sum(-1) > 0)
    if stat is again:
        with np.errstate(invalid="ignore", divide="ignore"):
            return pairs[:, a[0]] / ((raters - 1) * picked[:, a[0]])
    agree = pairs.sum(1) / (raters * (raters - 1) * points)
    chance = ((picked / (raters * points)[:, None]) ** 2).sum(1)
    return (agree - chance) / (1 - chance)


def interval(x):
    return [float(q) for q in np.nanquantile(x, [.025, .975])]


def verdict(lo, hi):
    return "supported: at least 0.60" if lo >= BAR else "contradicted: below 0.60" if hi < BAR else "inconclusive"


def merge(ratings):
    out = np.full(ratings.shape, np.nan)
    for old, new in SOUND.items():
        out[ratings == old] = new
    return out


def score(path):
    cats, items = load(path)
    w = resample(cats)
    sound, four = table(merge(items[VOCAL]), range(3)), table(items[VOCAL], range(4))
    boot = weighted(kappa, sound, w)
    out = {"time_points": int((sound.sum(1) > 0).sum()), "cats": len(set(cats)),
           "kappa_sound": float(kappa(sound)), "ci": interval(boot)}
    out["verdict"] = verdict(*out["ci"])
    out["all_three_agree"] = float((sound.max(1) == 3).sum() / out["time_points"])
    for c, name in ((1, "purring"), (2, "growl_howl_hiss")):
        yes = np.stack([sound[:, c], sound.sum(1) - sound[:, c]], 1)
        out[name] = {"notes": int(sound[:, c].sum()), "moments_with_any": int((sound[:, c] > 0).sum()),
                     "cats_with_any": len(set(cats[sound[:, c] > 0])),
                     "noted_again_by_another": float(again(sound, c)), "ci": interval(weighted(again, sound, w, c)),
                     "kappa": float(kappa(yes)), "kappa_ci": interval(weighted(kappa, yes, w))}
    out["kappa_four_scores"] = {"value": float(kappa(four)), "ci": interval(weighted(kappa, four, w))}
    rest = {c: table(items[c], range(4)) for c in OTHERS}
    out["other_items"] = {c: float(kappa(n)) for c, n in rest.items()}
    gap = weighted(kappa, four, w) - np.mean([weighted(kappa, n, w) for n in rest.values()], 0)
    out["vocal_minus_mean_of_other_items"] = {
        "value": float(kappa(four) - np.mean(list(out["other_items"].values()))), "ci": interval(gap)}
    return out


def inspect(path):
    cats, items = load(path)
    v = merge(items[VOCAL])
    return {"cats": len(set(cats)), "time_points": len(cats), "complete": int(np.isfinite(v).all(1).sum()),
            "notes_per_class": [int((v == c).sum()) for c in range(3)],
            "complete_other_items": {c: int(np.isfinite(items[c]).all(1).sum()) for c in OTHERS}}


if __name__ == "__main__":
    print(json.dumps({"inspect": inspect, "score": score}[sys.argv[1]](sys.argv[2]), indent=1))
