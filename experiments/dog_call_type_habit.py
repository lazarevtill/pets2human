"""Is "bark or whine" a habit of the dog, or does it change from day to day? (S425; same table as #129)

    python -m experiments.dog_call_type_habit inspect TABLE.xlsx   # counts only, days of one dog never compared
    python -m experiments.dog_call_type_habit score TABLE.xlsx     # once, after the plan is pushed

TABLE.xlsx is InKennelBxPredictsStay.xlsx of the Dryad record (needs numpy, pandas and openpyxl). Totals only.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

MD5 = "cfe4b9995cb7c66874862d14b69e614a"
SEED, DRAWS = 20261224, 10000
NEAR, FAR = 7, 14  # days between two videos


def load(path):
    """One row per one-minute video, at most one a day per dog. `kind`: 1 more whining than barking, 0 more barking,
    nan for a tie or silence. `two`: a second person crouched down and spoke to the dog."""
    import pandas as pd
    if hashlib.md5(Path(path).read_bytes()).hexdigest() != MD5:
        raise SystemExit("not the pinned file")
    d = pd.read_excel(path)
    bark, whine = d["Barking"].to_numpy(float), d["Whining"].to_numpy(float)
    gap = np.round((whine - bark) * 12)
    return {"dog": d["id"].to_numpy(), "two": d["two"].to_numpy(), "day": d["day"].to_numpy(),
            "group": d["dogtype"].to_numpy(), "front": d["Front_of_kennel"].to_numpy() > 0.99,
            "called": (bark + whine > 0).astype(float), "kind": np.where(gap > 0, 1.0, np.where(gap < 0, 0.0, np.nan))}


def pairs(d, value, keep=None, near=0, far=np.inf, same_group=False):
    """Per dog: how often two of its videos with the same observer type agree in `value`, and how often they would if
    one of the two came from another dog (every other dog counted once; `same_group`: of the same breed group)."""
    ok = np.isfinite(value) if keep is None else np.isfinite(value) & keep
    dog, two, day, group, v = (x[ok] for x in (d["dog"], d["two"], d["day"], d["group"], value))
    share = {}  # share of value 1 per dog and observer type
    for k, t in {(a, b) for a, b in zip(dog, two)}:
        m = (dog == k) & (two == t)
        share[k, t] = v[m].mean(), group[m][0]
    out = []
    for k in np.unique(dog):
        agree, chance = [], []
        for t in (0, 1):
            m = (dog == k) & (two == t)
            if m.sum() < 2:
                continue
            others = [p for (j, u), (p, g) in share.items() if j != k and u == t
                      and (not same_group or g == share[k, t][1])]
            i, j = np.triu_indices(m.sum(), 1)
            gap = np.abs(day[m][i] - day[m][j])
            use = (gap >= near) & (gap <= far)
            if not others or not use.any():
                continue
            p, x = np.mean(others), v[m]
            by_chance = np.where(x == 1, p, 1 - p)
            agree.extend((x[i] == x[j])[use])
            chance.extend(((by_chance[i] + by_chance[j]) / 2)[use])
        if agree:
            out.append((np.mean(agree), np.mean(chance), len(agree), k))
    return np.array(out).reshape(-1, 4)


def kappa(a):
    return (a[..., 0].mean(-1) - a[..., 1].mean(-1)) / (1 - a[..., 1].mean(-1))


def summary(a):
    """0: a dog's days agree no more than days of different dogs; 1: a dog always makes the same choice."""
    rng = np.random.default_rng(SEED)
    boot = kappa(a[rng.integers(0, len(a), (DRAWS, len(a)))])
    return {"dogs": len(a), "pairs": int(a[:, 2].sum()), "agreement": float(a[:, 0].mean()),
            "agreement_between_dogs": float(a[:, 1].mean()), "habit": float(kappa(a)),
            "ci": [float(q) for q in np.quantile(boot, [.025, .975])]}


def close_against_far(d):
    """Agreement of days at most NEAR apart minus days at least FAR apart, in dogs that have both."""
    near, far = ({a[3]: a[0] for a in pairs(d, d["kind"], near=lo, far=hi)} for lo, hi in ((0, NEAR), (FAR, np.inf)))
    x, rng = np.array([near[k] - far[k] for k in near if k in far]), np.random.default_rng(SEED)
    boot = x[rng.integers(0, len(x), (DRAWS, len(x)))].mean(1)
    return {"dogs": len(x), "difference": float(x.mean()), "ci": [float(q) for q in np.quantile(boot, [.025, .975])]}


def verdict(s):
    lo, hi = s["ci"]
    if lo <= 0:
        return "not shown that the dog matters"
    return "the dog matters, " + ("more than the day" if lo > 0.5 else "less than the day" if hi < 0.5 else "share open")


def inspect(path):
    """Counts, and the spread of the primary number after the kinds are dealt out again among all videos."""
    d, rng, null = load(path), np.random.default_rng(SEED), []
    for _ in range(100):
        kind = d["kind"].copy()
        for t in (0, 1):
            m = np.flatnonzero((d["two"] == t) & np.isfinite(kind))
            kind[m] = rng.permutation(kind[m])
        null.append(kappa(pairs(d, kind)))
    count = lambda *a, **k: (lambda r: {"dogs": len(r), "pairs": int(r[:, 2].sum())})(pairs(d, *a, **k))
    return {"videos": len(d["dog"]), "calling_videos": int(np.isfinite(d["kind"]).sum()),
            "mostly_whining": int(np.nansum(d["kind"])), "primary": count(d["kind"]),
            "same_breed_group": count(d["kind"], same_group=True), "at_the_front": count(d["kind"], d["front"]),
            "far_apart": count(d["kind"], near=FAR), "calling_at_all": count(d["called"]),
            "dealt_again": {"mean": float(np.mean(null)), "sd": float(np.std(null))}}


def score(path):
    d = load(path)
    out = {"primary": summary(pairs(d, d["kind"]))}
    out["verdict"] = verdict(out["primary"])
    out["videos"] = {"all": len(d["dog"]), "no_bark_or_whine": int((d["called"] == 0).sum()),
                     "as_much_of_both": int(((d["called"] == 1) & np.isnan(d["kind"])).sum()),
                     "mostly_barking": int((d["kind"] == 0).sum()), "mostly_whining": int((d["kind"] == 1).sum()),
                     "dogs": len(np.unique(d["dog"])), "dogs_that_called": len(np.unique(d["dog"][d["called"] == 1]))}
    out["against_dogs_of_the_same_breed_group"] = summary(pairs(d, d["kind"], same_group=True))
    out["dog_at_the_front_all_minute"] = summary(pairs(d, d["kind"], d["front"]))
    out["days_at_least_14_apart"] = summary(pairs(d, d["kind"], near=FAR))
    out["close_days_minus_far_days"] = close_against_far(d)
    out["calling_at_all"] = summary(pairs(d, d["called"]))
    return out


if __name__ == "__main__":
    print(json.dumps({"inspect": inspect, "score": score}[sys.argv[1]](sys.argv[2]), indent=1))
