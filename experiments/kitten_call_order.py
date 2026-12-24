"""Do a kitten's separation calls get longer as they add up in one recording? T-8's test on kittens (S428)

    python -m experiments.kitten_call_order inspect TABLE.xlsx   # counts and shuffled spreads only
    python -m experiments.kitten_call_order score TABLE.xlsx     # once, after the plan is pushed

TABLE.xlsx is LoV_database.xlsx of the figshare record (needs numpy, pandas and openpyxl). Output holds totals only.
The statistic is T-8's, imported from cat_call_order; a litter takes the place of a home.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from experiments.cat_call_order import MARGIN, MIN_CALLS, log_slope, tau, trend, unit_values

MD5 = "93681d09959098d91616459f8f24f9d7"
SEED, DRAWS = 20261224, 10000
MEASURES = {"length": "call_length", "pitch": "f0mean", "pitch_range": "f0range", "loudness": "intmean",
            "tonality": "harmmean", "jitter": "ppj"}


def load(path):
    """One entry per kitten and age, calls in the order of their numbers. `clean`: no number occurs twice."""
    import pandas as pd
    if hashlib.md5(Path(path).read_bytes()).hexdigest() != MD5:
        raise SystemExit("not the pinned file")
    d = pd.read_excel(path, sheet_name="vocalizations").sort_values("callnumber", kind="stable")
    out = []
    for (kitten, age), g in d.groupby(["id", "age"], sort=True):
        out.append({"home": g["mother"].iloc[0], "cat": kitten, "age": int(age),
                    "clean": not g["callnumber"].duplicated().any(),
                    **measures({name: g[column].to_numpy(float) for name, column in MEASURES.items()})})
    return out


def measures(columns):
    """Each measure without its missing calls, order kept; a length must be above zero. Length at equal loudness uses
    only calls that have both."""
    fine = {name: np.isfinite(x) & (x > 0 if name == "length" else True) for name, x in columns.items()}
    both = fine["length"] & fine["loudness"]
    return {**{name: x[fine[name]] for name, x in columns.items()},
            "length_at_equal_loudness": without(np.log(columns["length"][both]), columns["loudness"][both])}


def without(y, x):
    """y with its straight-line share of x inside this recording taken away."""
    c = x - x.mean()
    return y - y.mean() - (c @ y) / (c @ c) * c if c @ c > 0 else y - y.mean()


def verdict(r):
    lo, hi = r["ci95"]
    if lo > 0 or hi < 0:
        size = "beyond" if lo > MARGIN or hi < -MARGIN else "inside" if max(abs(lo), abs(hi)) < MARGIN else "across"
        return f"supported: calls get {'longer' if lo > 0 else 'shorter'}, interval {size} T-8's margin"
    return "no shared change as large as T-8's margin" if max(abs(lo), abs(hi)) < MARGIN else "inconclusive"


def own_course(sessions, key="length"):
    """Does a kitten that lengthens its calls at three weeks do so at six? Correlation of its two taus after taking off
    the litter's mean at each age; p from dealing the later ones out again inside litters. None if nothing is left to
    compare: no littermates, or no difference between them."""
    t = {(s["cat"], s["age"]): (s["home"], tau(s[key])) for s in sessions if len(s[key]) >= MIN_CALLS}
    both = sorted(c for c, a in t if a == 3 and (c, 6) in t)
    litter = np.array([t[c, 3][0] for c in both])
    a, b = (np.array([t[c, w][1] for c in both]) for w in (3, 6))
    centre = lambda x: x - np.array([x[litter == g].mean() for g in litter])
    a, b = centre(a), centre(b)
    out = {"kittens": len(both), "with_a_littermate": int(sum((litter == g).sum() > 1 for g in litter))}
    if out["with_a_littermate"] < 4 or min(a @ a, b @ b) < 1e-12:
        return {**out, "correlation": None, "p": None}
    r = lambda b: float(a @ b / np.sqrt((a @ a) * (b @ b)))
    rng, null = np.random.default_rng(SEED), []
    for _ in range(DRAWS):
        order = np.arange(len(both))
        for g in np.unique(litter):
            m = np.flatnonzero(litter == g)
            order[m] = rng.permutation(m)
        null.append(r(b[order]))
    return {**out, "correlation": r(b), "p": float((1 + (np.abs(null) >= abs(r(b)) - 1e-12).sum()) / (1 + DRAWS))}


def percent(sessions, key):
    """Usual change from the first to the last call, for description."""
    v = unit_values(sessions, key, statistic=log_slope).values()
    w = np.sqrt([n for _, n in v])
    return float(100 * (np.exp(np.average([x for x, _ in v], weights=w)) - 1))


def inspect(path):
    everything = load(path)
    clean = [s for s in everything if s["clean"] and len(s["length"]) >= MIN_CALLS]
    rng = np.random.default_rng(SEED)
    null = [trend([{"home": s["home"], "length": rng.permutation(s["length"])} for s in clean], "length")["estimate"] for _ in range(200)]
    return {"recordings": len(everything), "with_repeated_numbers": sum(not s["clean"] for s in everything),
            "calls_without_length_or_loudness": sum(len(s["length"]) - len(s["length_at_equal_loudness"]) for s in clean),
            "used": len(clean), "calls": sum(len(s["length"]) for s in clean), "kittens": len({s["cat"] for s in clean}),
            "litters": len({s["home"] for s in clean}), "by_age": {a: sum(s["age"] == a for s in clean) for a in (3, 6)},
            "spread_with_shuffled_order": float(np.std(null))}


def score(path):
    clean = [s for s in load(path) if s["clean"]]
    out = {"primary_length": trend(clean, "length")}
    out["verdict"] = verdict(out["primary_length"])
    out["length_percent_first_to_last"] = percent(clean, "length")
    for a in (3, 6):
        out[f"length_week_{a}"] = trend([s for s in clean if s["age"] == a], "length")
    out["length_at_equal_loudness"] = trend(clean, "length_at_equal_loudness")
    out["length_first_20_calls"] = trend([{**s, "length": s["length"][:20]} for s in clean], "length")
    out["other_measures"] = {m: trend(clean, m) for m in MEASURES if m != "length"}
    out["same_kitten_at_both_ages"] = own_course(clean)
    return out


if __name__ == "__main__":
    print(json.dumps({"inspect": inspect, "score": score}[sys.argv[1]](sys.argv[2]), indent=1))
