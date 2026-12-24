"""Do cats that are petted longer purr longer? A between-cat test related to #125 (S430, side check S431)

    python -m experiments.cat_purr_petting_repeat inspect PEERJ.xlsx SPRINGER.xlsx   # counts only
    python -m experiments.cat_purr_petting_repeat score PEERJ.xlsx SPRINGER.xlsx     # once, after the plan is pushed

PEERJ.xlsx is peerj-09-12393-s001.xlsx, SPRINGER.xlsx is 41598_2024_59161_MOESM1_ESM.xlsx (needs numpy and openpyxl).
PEERJ.xlsx also holds personal details of the cats' owners. Only the four columns in HOME are taken from it, one at a
time; no other column is returned, kept or printed. Output holds totals only.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

MD5 = {"home": "2cddd2c9001174660f180ac78e40a277", "visit": "37528c7fb1c1d394662aaae134ff7c09"}
SEED, DRAWS, LEAST, LENGTH = 20261224, 10000, 10, 32 * 60  # the visits were filmed for 32 minutes
HOME = {"purr": (46, "CAT_PURRED_S"), "petting": (35, "GENTLE_PETTING_S"), "baby_voice": (37, "GENTLE_BABY_VOIC"),
        "play": (41, "HUMAN_CAT_PLAY_T")}  # column number and the start of its name, in row 2
VISIT = {"cat": (1, "ID"), "visit": (2, "Trial"), "person": (5, "Participant"), "touch": (7, "Duration of touch"),
         "calls": (8, "Number of talk")}


def pinned(path, name):
    if hashlib.md5(Path(path).read_bytes()).hexdigest() != MD5[name]:
        raise SystemExit(f"not the pinned file: {name}")
    return path


def column(sheet, number, name):
    """One column below its header in row 2. A header that does not match stops the run before any value is used."""
    cells = [row[0] for row in sheet.iter_rows(min_row=2, min_col=number, max_col=number, values_only=True)]
    if not str(cells[0]).strip().startswith(name):
        raise SystemExit(f"column {number} is not {name}")
    return cells[1:]


def numbers(cells):
    try:
        x = np.array([float(v) for v in cells])
    except (TypeError, ValueError):
        raise SystemExit("a value is missing or not a number") from None
    if not np.isfinite(x).all() or (x < 0).any():
        raise SystemExit("a value is missing or below zero")
    return x


def cells4(cat, visit, person, value):
    """Cats x 4 (two visits, owner and stranger). Every cat needs each of the four cells once."""
    kinds = sorted(set(zip(visit, person)))
    where = {(c, v, p): x for c, v, p, x in zip(cat, visit, person, value)}
    cats = sorted(set(cat))
    if len(kinds) != 4 or len(where) != len(value) or len(value) != 4 * len(cats):
        raise SystemExit("the four cells of a cat are not complete")
    return np.array([[where[(c, *k)] for k in kinds] for c in cats])


def load(home, visit):
    from openpyxl import load_workbook
    a = load_workbook(pinned(home, "home"), read_only=True).worksheets[0]
    d = {k: numbers(column(a, *where)) for k, where in HOME.items()}
    b = load_workbook(pinned(visit, "visit"), read_only=True)["Table S2"]
    v = {k: column(b, *where) for k, where in VISIT.items()}
    table = lambda k: cells4(v["cat"], v["visit"], v["person"], numbers(v[k]))
    return d, table("calls"), table("touch") / LENGTH


def ranks(x):
    """Average ranks for ties."""
    _, where, n = np.unique(x, return_inverse=True, return_counts=True)
    return (np.cumsum(n) - (n - 1) / 2)[where]


def correlation(x, y):
    a, b = x - x.mean(), y - y.mean()
    size = np.sqrt((a @ a) * (b @ b))
    return float(a @ b / size) if size > 0 else np.nan


def spearman(x, y):
    """Rank correlation, 95% interval from resampled cats, two-sided p from shuffled cats. No result for fewer than
    LEAST cats or if one of the two never differs."""
    n = len(x)
    if n < LEAST or np.ptp(x) == 0 or np.ptp(y) == 0:
        return {"cats": n, "rho": None, "ci": None, "p": None}
    rng, rx, ry = np.random.default_rng(SEED), ranks(x), ranks(y)
    real = correlation(rx, ry)
    null = np.array([correlation(rx, ry[rng.permutation(n)]) for _ in range(DRAWS)])
    boot = np.array([correlation(ranks(x[p]), ranks(y[p])) for p in rng.integers(0, n, (DRAWS, n))])
    loo = [correlation(ranks(np.delete(x, i)), ranks(np.delete(y, i))) for i in range(n)]
    return {"cats": n, "rho": real, "ci": [float(q) for q in np.nanquantile(boot, [.025, .975])],
            "p": float((1 + (np.abs(null) >= abs(real) - 1e-12).sum()) / (1 + DRAWS)),
            "resamples_without_a_value": int(np.isnan(boot).sum()), "leave_one_cat_out": [float(np.nanmin(loo)), float(np.nanmax(loo))]}


def without(x, *others):
    """Ranks of x with their straight-line share of the ranks of `others` taken away."""
    a = np.stack([np.ones(len(x))] + [ranks(o) for o in others], 1)
    r = ranks(x)
    return r - a @ np.linalg.lstsq(a, r, rcond=None)[0]


def centred(m, k):
    """As in #135: for every row of k (how often each cat is drawn), the mean own value minus the mean over the other
    drawn cats. Copies of a cat are not other cats."""
    own, n = np.diag(m), k.sum(1, keepdims=True)
    rest = n - k
    with np.errstate(divide="ignore", invalid="ignore"):
        gap = own - (k @ m.T - k * own) / rest
    return np.where((rest > 0).all(1), (k * np.where(k > 0, gap, 0)).sum(1) / n[:, 0], np.nan)


def within(calls, touch):
    """T-125's number among cats that called and whose touch differs: touch in the cells where a cat's calls fall minus
    its own mean touch, minus the same for the other cats' touch. Interval: other cats from the same resample. p: every
    cat gets the touch of a random cat."""
    use = (calls.sum(1) > 0) & (np.ptp(touch, axis=1) > 0)
    n = int(use.sum())
    if n < LEAST:
        return {"cats": n, "mean": None, "ci": None, "p": None}
    c, x = calls[use], touch[use] - touch[use].mean(1, keepdims=True)
    m = c / c.sum(1, keepdims=True) @ x.T
    rng, rows = np.random.default_rng(SEED), np.arange(n)
    boot = centred(m, rng.multinomial(n, np.full(n, 1 / n), DRAWS).astype(float))
    null = np.array([m[rows, rng.permutation(n)].mean() for _ in range(DRAWS)])
    away = abs(np.diag(m).mean() - null.mean())
    return {"cats": n, "mean": float(centred(m, np.ones((1, n)))[0]), "ci": [float(q) for q in np.nanquantile(boot, [.025, .975])],
            "p": float((1 + (np.abs(null - null.mean()) >= away - 1e-12).sum()) / (1 + DRAWS))}


def verdict(r):
    if r["rho"] is None:
        return "insufficient"
    if r["p"] < 0.05 and r["ci"][0] > 0:
        return "between-cat link found: cats petted longer purr longer"
    return "no between-cat link of 0.3 or more" if r["ci"][1] < 0.3 else "inconclusive"


def inspect(home, visit):
    d, calls, touch = load(home, visit)
    return {"cats_home": len(d["purr"]), "purred": int((d["purr"] > 0).sum()), "petted": int((d["petting"] > 0).sum()), "cats_visit": len(calls),
            "usable_visit": int(((calls.sum(1) > 0) & (np.ptp(touch, axis=1) > 0)).sum())}


def score(home, visit):
    d, calls, touch = load(home, visit)
    out = {"primary": spearman(d["purr"], d["petting"])}
    out["verdict"] = verdict(out["primary"])
    out["purring_cats_only"] = spearman(*(x[d["purr"] > 0] for x in (d["purr"], d["petting"])))
    out["baby_voice_instead"] = spearman(d["purr"], d["baby_voice"])
    out["play_instead"] = spearman(d["purr"], d["play"])
    out["petting_with_baby_voice_and_play_taken_away"] = correlation(without(d["purr"], d["baby_voice"], d["play"]),
                                                                     without(d["petting"], d["baby_voice"], d["play"]))
    out["visits_calls_and_touch_within_cats"] = within(calls, touch)
    return out


if __name__ == "__main__":
    print(json.dumps({"inspect": inspect, "score": score}[sys.argv[1]](*sys.argv[2:4]), indent=1))
