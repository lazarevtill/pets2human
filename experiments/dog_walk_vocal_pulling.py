"""Does the same shelter dog pull more on walks on which it vocalises? (S424)

    python -m experiments.dog_walk_vocal_pulling inspect TABLE.xlsx   # counts only, vocalising never joined to pulling
    python -m experiments.dog_walk_vocal_pulling score TABLE.xlsx     # once, after the plan is pushed

TABLE.xlsx is supplement Table S2 of the article (needs numpy, pandas and openpyxl). Output holds totals only.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

MD5 = "2c8c5a69c65301ae7bc294ecc305407c"
SEED, DRAWS = 20261224, 10000
COLUMNS = {"Vocalizes during walk (0=no; 1=yes)": "vocal", "Total pulls during walk": "pulls",
           "Jumps on during walk (0=no; 1=yes)": "jumps_walk", "Jumps on during harnessing (0=no;1=yes)": "jumps_before"}


def load(path):
    """{(dog, walker): {column: values in walk order}}."""
    import pandas as pd
    if hashlib.md5(Path(path).read_bytes()).hexdigest() != MD5:
        raise SystemExit("not the pinned file")
    d = pd.read_excel(path).rename(columns=COLUMNS).sort_values("Walk", kind="stable")
    return {k: {c: g[c].to_numpy(float) for c in COLUMNS.values()} for k, g in d.groupby(["Dog ID", "Walker name"])}


def wins(high, low):
    """Pairs in which the first is larger, ties as half; and the number of pairs."""
    gap = np.subtract.outer(high, low)
    return (gap > 0).sum() + 0.5 * (gap == 0).sum(), gap.size


def per_dog(strata, what):
    """For each dog, the chance that a vocal walk has more of `what` than a quiet walk with the same walker, minus 1/2.
    Dogs without both kinds of walk with one walker, or whose value never differs there, are left out."""
    total = {}
    for (dog, _), s in strata.items():
        v = s["vocal"] == 1
        if v.any() and not v.all() and np.ptp(s[what]) > 0:
            won, pairs = wins(s[what][v], s[what][~v])
            a, b = total.get(dog, (0, 0))
            total[dog] = a + won, b + pairs
    return np.array([a / b - 0.5 for a, b in total.values()])


def neighbours(strata, what):
    """For each dog, `what` on a vocal walk minus the mean of the nearest quiet walk before and after it with the same
    walker, averaged over vocal walks that have both. A slow drift over a dog's stay drops out."""
    total = {}
    for (dog, _), s in strata.items():
        quiet = np.flatnonzero(s["vocal"] == 0)
        for i in np.flatnonzero(s["vocal"] == 1):
            before, after = quiet[quiet < i], quiet[quiet > i]
            if len(before) and len(after):
                total.setdefault(dog, []).append(s[what][i] - (s[what][before[-1]] + s[what][after[0]]) / 2)
    return np.array([np.mean(x) for x in total.values()])


def summary(x):
    rng = np.random.default_rng(SEED)
    boot = x[rng.integers(0, len(x), (DRAWS, len(x)))].mean(1)
    flips = (rng.choice([-1, 1], (DRAWS, len(x))) * x).mean(1)
    return {"dogs": len(x), "mean": float(x.mean()), "ci": [float(q) for q in np.quantile(boot, [.025, .975])],
            "above_zero": int((x > 1e-9).sum()), "below_zero": int((x < -1e-9).sum()),
            "p": float((1 + (np.abs(flips) >= abs(x.mean()) - 1e-12).sum()) / (1 + DRAWS))}


def verdict(s):
    lo, hi = s["ci"]
    return ("supported: more pulling on vocal walks" if lo > 0
            else "contradicted: less pulling on vocal walks" if hi < 0 else "inconclusive")


def inspect(path):
    strata, rng = load(path), np.random.default_rng(SEED)
    null = []
    for _ in range(500):
        null.append(per_dog({k: {**s, "vocal": rng.permutation(s["vocal"])} for k, s in strata.items()}, "pulls").mean())
    both = {k: s for k, s in strata.items() if 0 < s["vocal"].sum() < len(s["vocal"])}
    return {"dogs": len({k[0] for k in strata}), "dogs_with_both_kinds": len({k[0] for k in both}),
            "their_walks": sum(len(s["vocal"]) for s in both.values()),
            "their_vocal_walks": int(sum(s["vocal"].sum() for s in both.values())),
            "used": {w: len(per_dog(strata, w)) for w in ("pulls", "jumps_walk", "jumps_before")},
            "with_neighbours": len(neighbours(strata, "pulls")), "shuffled_sd": float(np.std(null))}


def score(path):
    strata = load(path)
    pulls = per_dog(strata, "pulls")
    out = {"pulls": summary(pulls)}
    out["verdict"] = verdict(out["pulls"])
    loo = [np.delete(pulls, i).mean() for i in range(len(pulls))]
    out["pulls"]["leave_one_dog_out"] = [float(min(loo)), float(max(loo))]
    out["pulls_against_neighbouring_quiet_walks"] = summary(neighbours(strata, "pulls"))
    out["jumping_on_the_walk"] = summary(per_dog(strata, "jumps_walk"))
    out["jumping_before_the_walk"] = summary(per_dog(strata, "jumps_before"))
    return out


if __name__ == "__main__":
    print(json.dumps({"inspect": inspect, "score": score}[sys.argv[1]](sys.argv[2]), indent=1))
