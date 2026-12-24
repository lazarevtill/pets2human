"""Do cats that are petted longer purr longer? A between-cat test related to #125 (S430, side check S431)

    python -m experiments.cat_purr_petting_repeat inspect PEERJ.xlsx SPRINGER.xlsx   # counts only
    python -m experiments.cat_purr_petting_repeat score PEERJ.xlsx SPRINGER.xlsx     # once, after the plan is pushed

PEERJ.xlsx is peerj-09-12393-s001.xlsx, SPRINGER.xlsx is 41598_2024_59161_MOESM1_ESM.xlsx (needs numpy, pandas and
openpyxl). Output holds totals only.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

MD5 = {"home": "2cddd2c9001174660f180ac78e40a277", "visit": "37528c7fb1c1d394662aaae134ff7c09"}
SEED, DRAWS, LENGTH = 20261224, 10000, 32 * 60  # the visits were filmed for 32 minutes
HOME = {"purr": "CAT_PURRED_S", "petting": "GENTLE_PETTING_S", "skin": "GENTLE_SKIN_CONT", "baby_voice": "GENTLE_BABY_VOIC",
        "play": "HUMAN_CAT_PLAY_T", "affiliative": "CAT_AFFILIATIVE_"}


def pinned(path, name):
    if hashlib.md5(Path(path).read_bytes()).hexdigest() != MD5[name]:
        raise SystemExit(f"not the pinned file: {name}")
    return path


def numbers(column):
    x = np.array([float(v) for v in column])
    if not np.isfinite(x).all() or (x < 0).any():
        raise SystemExit("a value is missing or below zero")
    return x


def load(home, visit):
    """`home`: {measure: seconds, one per cat}. `visit`: cats x 4 (two visits, owner and stranger) of calls and touch."""
    import pandas as pd
    d = pd.read_excel(pinned(home, "home"), header=None)
    top = next(i for i in range(5) if any(str(v).startswith("CAT_PURRED") for v in d.iloc[i]))
    names = [str(v).strip() for v in d.iloc[top]]
    column = lambda stem: next(i for i, n in enumerate(names) if n.startswith(stem))
    out = {k: numbers(d.iloc[top + 1:, column(stem)]) for k, stem in HOME.items()}
    v = pd.read_excel(pinned(visit, "visit"), sheet_name="Table S2", header=None)
    top = next(i for i in range(5) if str(v.iloc[i, 0]).strip() == "ID")
    v = v.iloc[top + 1:, [0, 1, 4, 6, 7]].set_axis(["cat", "visit", "person", "touch", "calls"], axis=1)
    wide = lambda c: v.astype({c: float}).pivot(index="cat", columns=["visit", "person"], values=c).sort_index(axis=1).to_numpy(float)
    return out, wide("calls"), wide("touch") / LENGTH


def ranks(x):
    """Average ranks for ties."""
    _, where, n = np.unique(x, return_inverse=True, return_counts=True)
    return (np.cumsum(n) - (n - 1) / 2)[where]


def correlation(x, y):
    a, b = x - x.mean(), y - y.mean()
    size = np.sqrt((a @ a) * (b @ b))
    return float(a @ b / size) if size > 0 else np.nan


def spearman(x, y):
    """Rank correlation, 95% interval from resampled cats, two-sided p from shuffled cats."""
    rng, n = np.random.default_rng(SEED), len(x)
    rx, ry = ranks(x), ranks(y)
    real = correlation(rx, ry)
    null = np.array([correlation(rx, ry[rng.permutation(n)]) for _ in range(DRAWS)])
    pick = rng.integers(0, n, (DRAWS, n))
    boot = np.array([correlation(ranks(x[p]), ranks(y[p])) for p in pick])
    loo = [correlation(ranks(np.delete(x, i)), ranks(np.delete(y, i))) for i in range(n)]
    return {"cats": n, "rho": real, "ci": [float(q) for q in np.nanquantile(boot, [.025, .975])],
            "p": float((1 + (np.abs(null) >= abs(real) - 1e-12).sum()) / (1 + DRAWS)),
            "leave_one_cat_out": [float(min(loo)), float(max(loo))]}


def without(x, *others):
    """Ranks of x with their straight-line share of the ranks of `others` taken away."""
    a = np.stack([np.ones(len(x))] + [ranks(o) for o in others], 1)
    r = ranks(x)
    return r - a @ np.linalg.lstsq(a, r, rcond=None)[0]


def within(calls, touch):
    """#125's number: touch in the cells where a cat's calls fall minus the cat's own mean touch, minus the same for the
    other cats' touch. Cats without a call, or whose touch never differs, are left out."""
    x = touch - touch.mean(1, keepdims=True)
    total = calls.sum(1, keepdims=True)
    w = np.divide(calls, total, out=np.zeros_like(calls), where=total > 0)
    s = w @ x.T
    own, n = np.diag(s), len(x)
    use = (total[:, 0] > 0) & (np.ptp(touch, axis=1) > 0)
    v = (own - (s.sum(1) - own) / (n - 1))[use]
    rng = np.random.default_rng(SEED)
    boot = v[rng.integers(0, len(v), (DRAWS, len(v)))].mean(1)
    flips = (rng.choice([-1, 1], (DRAWS, len(v))) * v).mean(1)
    return {"cats": len(v), "mean": float(v.mean()), "ci": [float(q) for q in np.quantile(boot, [.025, .975])],
            "above_zero": int((v > 1e-9).sum()), "below_zero": int((v < -1e-9).sum()),
            "p": float((1 + (np.abs(flips) >= abs(v.mean()) - 1e-12).sum()) / (1 + DRAWS))}


def verdict(r):
    if r["p"] < 0.05 and r["ci"][0] > 0:
        return "between-cat link found: cats petted longer purr longer"
    return "no between-cat link of 0.3 or more" if r["ci"][1] < 0.3 else "inconclusive"


def inspect(home, visit):
    d, calls, touch = load(home, visit)
    return {"cats_home": len(d["purr"]), "purred": int((d["purr"] > 0).sum()), "petted": int((d["petting"] + d["skin"] > 0).sum()),
            "longest_seconds": {k: float(v.max()) for k, v in d.items()}, "cats_visit": len(calls),
            "usable_visit": int(((calls.sum(1) > 0) & (np.ptp(touch, axis=1) > 0)).sum())}


def score(home, visit):
    d, calls, touch = load(home, visit)
    contact = d["petting"] + d["skin"]
    out = {"primary": spearman(d["purr"], contact)}
    out["verdict"] = verdict(out["primary"])
    out["petting_only"] = spearman(d["purr"], d["petting"])
    out["purring_cats_only"] = spearman(*(x[d["purr"] > 0] for x in (d["purr"], contact)))
    out["baby_voice_instead"] = spearman(d["purr"], d["baby_voice"])
    out["play_instead"] = spearman(d["purr"], d["play"])
    out["contact_with_baby_voice_and_play_taken_away"] = correlation(without(d["purr"], d["baby_voice"], d["play"]),
                                                                     without(contact, d["baby_voice"], d["play"]))
    out["visits_calls_and_touch_within_cats"] = within(calls, touch)
    return out


if __name__ == "__main__":
    print(json.dumps({"inspect": inspect, "score": score}[sys.argv[1]](*sys.argv[2:4]), indent=1))
