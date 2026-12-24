"""Does a kitten's voice at three weeks still pick it out from its littermates at six weeks? (S428)

    python -m experiments.kitten_voice_across_ages inspect TABLE.xlsx   # counts and a shuffled spread only
    python -m experiments.kitten_voice_across_ages score TABLE.xlsx     # once, after the plan is pushed

TABLE.xlsx is LoV_database.xlsx of the figshare record (needs numpy, pandas and openpyxl). Output holds totals only.
Nothing is trained: six measures per call, medians per kitten and age, plain distances.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

MD5 = "93681d09959098d91616459f8f24f9d7"
SEED, DRAWS, CALLS = 20261224, 10000, 5
# one measure per aspect; loudness is left out because it also depends on where the kitten sat
MEASURES = {"pitch": "f0mean", "pitch range": "f0range", "place of the pitch peak": "f0mxpozr", "length": "call_length",
            "tonality": "harmmean", "jitter": "ppj"}
LOGS = ("f0mean", "f0range", "call_length", "ppj")


def load(path):
    """{(kitten, age): (litter, sex, calls x measures in the table's order, call numbers repeat)} for kittens with CALLS
    calls at both ages. Repeated numbers mark two recordings put together."""
    import pandas as pd
    if hashlib.md5(Path(path).read_bytes()).hexdigest() != MD5:
        raise SystemExit("not the pinned file")
    d = pd.read_excel(path, sheet_name="vocalizations")
    for c in LOGS:
        d[c] = np.log(d[c].where(d[c] > 0))
    out = {k: (g["mother"].iloc[0], g["sex"].iloc[0], g[list(MEASURES.values())].to_numpy(float),
               bool(g["callnumber"].duplicated().any()))
           for k, g in d.groupby(["id", "age"], sort=True)}
    enough = {k for k, a in out if all((k, w) in out and len(out[k, w][2]) >= CALLS for w in (3, 6))}
    return {k: v for k, v in out.items() if k[0] in enough}


def ranks(x):
    return np.argsort(np.argsort(x, 0), 0).astype(float)


def table(data, pick3=slice(None), pick6=slice(None), age3=3, age6=6, scaling="each age"):
    """Kittens, litters, sexes and two matrices kittens x measures: medians per kitten, put on one scale inside each age
    (mean 0, spread 1 over kittens), so that growing up drops out. Two other scalings check that choice."""
    kittens = sorted({k for k, _ in data})
    a, b = (np.array([np.nanmedian(data[k, w][2][pick], 0) for k in kittens]) for w, pick in ((age3, pick3), (age6, pick6)))
    if scaling == "one spread":  # each age loses its mean, both ages share the spread
        a, b = a - a.mean(0), b - b.mean(0)
        spread = np.sqrt((a.var(0) + b.var(0)) / 2)
        a, b = a / spread, b / spread
    else:
        scale = lambda x: (x - x.mean(0)) / x.std(0)
        a, b = (scale(ranks(x) if scaling == "ranks" else x) for x in (a, b))
    return kittens, np.array([data[k, 3][0] for k in kittens]), np.array([data[k, 3][1] for k in kittens]), a, b


def distances(a, b, columns=slice(None)):
    return np.sqrt(((a[:, None, columns] - b[None, :, columns]) ** 2).mean(2))


def wins(own, other):
    return (own < other) + 0.5 * (own == other)


def picked(dist, rivals):
    """Per kitten: how often its own early-late distance is smaller than the one to a rival's late calls and than the one
    from a rival's early calls. 1/2 is chance; nan without rivals."""
    own = np.diag(dist)
    late, early = wins(own[:, None], dist), wins(own[None, :], dist).T
    both, n = np.where(rivals, (late + early) / 2, 0).sum(1), rivals.sum(1)
    return np.divide(both, n, out=np.full(len(own), np.nan), where=n > 0)


def shuffle(rng, groups):
    order = np.arange(len(groups))
    for g in np.unique(groups):
        m = np.flatnonzero(groups == g)
        order[m] = rng.permutation(m)
    return order


def test(dist, rivals, groups):
    """Mean over kittens; p from dealing the late recordings out again inside `groups`; interval from whole litters."""
    x = picked(dist, rivals)
    rng, real = np.random.default_rng(SEED), np.nanmean(x)
    null = np.array([np.nanmean(picked(dist[:, shuffle(rng, groups)], rivals)) for _ in range(DRAWS)])
    return {"kittens": int(np.isfinite(x).sum()), "share": float(real), "p": float((1 + (null >= real - 1e-12).sum()) / (1 + DRAWS)),
            "chance_spread": float(null.std())}


def interval(dist, rivals, litters):
    x, rng, names = picked(dist, rivals), np.random.default_rng(SEED), np.unique(litters)
    parts = [x[(litters == g) & np.isfinite(x)] for g in names]
    parts = [p for p in parts if len(p)]
    boot = [np.concatenate([parts[i] for i in rng.integers(0, len(parts), len(parts))]).mean() for _ in range(DRAWS)]
    return {"litters": len(parts), "ci": [float(q) for q in np.quantile(boot, [.025, .975])]}


def compare(a, b, litters, rivals, groups, columns=slice(None)):
    d = distances(a, b, columns)
    return {**test(d, rivals, groups), **interval(d, rivals, litters)}


def verdict(r):
    lo, hi = r["ci"]
    if r["p"] < 0.05 and lo > 0.5:
        return "supported: the voice carries over"
    return "not shown, and at most weak" if hi < 0.65 else "inconclusive"


def inspect(path):
    data = load(path)
    kittens, litters, sexes, a, b = table(data)
    same = (litters[:, None] == litters[None, :]) & ~np.eye(len(kittens), dtype=bool)
    rng, d = np.random.default_rng(SEED), distances(a, b)
    null = [np.nanmean(picked(d[:, shuffle(rng, litters)], same)) for _ in range(2000)]
    calls = {w: sorted(len(data[k, w][2]) for k in kittens) for w in (3, 6)}
    return {"kittens": len(kittens), "with_a_littermate": int(same.any(1).sum()),
            "litters_of_two_or_more": len({g for g, m in zip(litters, same.any(1)) if m}),
            "with_a_littermate_of_the_same_sex": int((same & (sexes[:, None] == sexes)).any(1).sum()),
            "median_calls": {w: float(np.median(c)) for w, c in calls.items()},
            "fewest_calls": {w: c[0] for w, c in calls.items()}, "shuffled_spread": float(np.std(null)),
            "calls_without_a_value": {m: int(sum(np.isnan(v[2][:, i]).sum() for v in data.values()))
                                      for i, m in enumerate(MEASURES)},
            "calls": int(sum(len(v[2]) for v in data.values())),
            "kittens_with_two_recordings_put_together": len({k for (k, _), v in data.items() if v[3]})}


def score(path):
    data = load(path)
    kittens, litters, sexes, a, b = table(data)
    n = len(kittens)
    same, off = litters[:, None] == litters[None, :], ~np.eye(n, dtype=bool)
    rivals, everyone = same & off, np.zeros(n, int)
    out = {"primary": compare(a, b, litters, rivals, litters)}
    out["verdict"] = verdict(out["primary"])
    alike = np.unique([f"{l}|{s}" for l, s in zip(litters, sexes)], return_inverse=True)[1]
    out["only_littermates_of_the_same_sex"] = compare(a, b, litters, rivals & (sexes[:, None] == sexes), alike)
    out["against_kittens_of_other_litters"] = compare(a, b, litters, ~same, everyone)
    names = list(MEASURES)
    out["one_measure"] = {m: compare(a, b, litters, rivals, litters, [i]) for i, m in enumerate(names)}
    for how in ("one spread", "ranks"):
        _, _, _, x, y = table(data, scaling=how)
        out[f"scaling_{how.replace(' ', '_')}"] = compare(x, y, litters, rivals, litters)
    merged = {k for (k, _), v in data.items() if v[3]}
    single = {k: v for k, v in data.items() if k[0] not in merged}
    _, l, _, x, y = table(single)
    out["without_kittens_with_two_recordings"] = compare(x, y, l, (l[:, None] == l) & ~np.eye(len(l), dtype=bool), l)
    out["without_pitch"] = compare(a, b, litters, rivals, litters, [i for i, m in enumerate(names) if m != "pitch"])
    odd, even = slice(0, None, 2), slice(1, None, 2)
    for w in (3, 6):  # what the same measures reach inside one recording
        _, _, _, x, y = table(data, odd, even, w, w)
        out[f"odd_against_even_calls_week_{w}"] = compare(x, y, litters, rivals, litters)
    mean = distances(a, b)
    brother = np.array([mean[i][rivals[i]].mean() - mean[i][~same[i]].mean() if rivals[i].any() else np.nan for i in range(n)])
    out["littermate_minus_stranger_distance"] = float(np.nanmean(brother))
    return out


if __name__ == "__main__":
    print(json.dumps({"inspect": inspect, "score": score}[sys.argv[1]](sys.argv[2]), indent=1))
