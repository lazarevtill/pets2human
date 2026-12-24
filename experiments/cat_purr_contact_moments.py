"""Do purrs fall in the same 5-second samples as body contact with the owner? (S422; follows #125)

    python -m experiments.cat_purr_contact_moments inspect TABLE.xlsx   # counts only, calls never joined to contact
    python -m experiments.cat_purr_contact_moments score TABLE.xlsx     # once, after the plan is pushed

TABLE.xlsx is figshare file 9348292 (needs numpy, pandas and openpyxl). Output holds totals only.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

MD5 = "e7c207aeb94562cd48a6cf75ca58164d"
HOME = (1, 5)  # phases with the owner present: 5 minutes before leaving, 5 minutes after the return
SEED, SHIFTS = 20261224, 10000


def load(path):
    """{(cat, treatment, phase): (contact, purr, meow)}, one value per 5 s in time order; contact is nan when unseen."""
    import pandas as pd
    if hashlib.md5(Path(path).read_bytes()).hexdigest() != MD5:
        raise SystemExit("not the pinned file")
    d = pd.read_excel(path)
    num = lambda c: pd.to_numeric(d[c], errors="coerce")  # "." marks a sample that could not be seen
    d["contact"] = np.fmax(num("Phys_cont_O"), num("Phys_cont_ini_O"))  # started by the cat or by the owner
    d["purr"], d["meow"] = num("Voc_purr"), num("Voc_meow")
    return {k: tuple(g.sort_values("Obs", kind="stable")[c].to_numpy(float) for c in ("contact", "purr", "meow"))
            for k, g in d[d["Phase"].isin(HOME)].groupby(["Code", "Trt", "Phase"])}


def expected(blocks):
    """Contact in each sample minus the block's own mean, then minus the same quantity averaged over the other cats at
    the same time since the block began. A shared course, such as a greeting right after the return, drops out."""
    dev = {k: c - np.nanmean(c) if np.isfinite(c).any() else c for k, (c, *_) in blocks.items()}
    out = {}
    for k, x in dev.items():
        other = np.full((len(dev), len(x)), np.nan)
        for i, (j, y) in enumerate(dev.items()):
            if j[0] != k[0] and j[2] == k[2]:
                n = min(len(x), len(y))
                other[i, :n] = y[:n]
        seen = np.isfinite(other)
        mean = np.where(seen.any(0), np.nansum(other, 0) / np.maximum(seen.sum(0), 1), 0)
        out[k] = x - mean
    return out


def pooled(blocks, dev, which, rng=None):
    """Mean of `dev` over the samples with a call; with `rng`, after a random circular shift of every block's calls."""
    total, n = 0.0, 0.0
    for k, b in blocks.items():
        calls = np.nan_to_num(b[which])
        if calls.any():
            if rng is not None:
                calls = np.roll(calls, rng.integers(len(calls)))
            seen = np.isfinite(dev[k])
            total, n = total + (calls * dev[k])[seen].sum(), n + calls[seen].sum()
    return total / n if n else np.nan


def test(blocks, which):
    dev, rng = expected(blocks), np.random.default_rng(SEED)
    real = pooled(blocks, dev, which)
    null = np.array([pooled(blocks, dev, which, rng) for _ in range(SHIFTS)])
    null = null[np.isfinite(null)]
    calls = [(k[0], int(np.nansum(b[which][np.isfinite(b[0])])), int(np.nansum((b[which] * b[0])[np.isfinite(b[0])])),
              int(np.isfinite(b[0]).sum()), int(np.nansum(b[0]))) for k, b in blocks.items()]
    cats = {c for c, n, *_ in calls if n}
    total = [sum(x[i] for x in calls if x[0] in cats) for i in range(1, 5)]
    return {"cats_calling": len(cats), "call_samples": total[0], "calls_in_contact": total[1],
            "contact_share_of_these_cats": total[4 - 1] / total[3 - 1], "excess": float(real),
            "null_mean": float(null.mean()), "null_sd": float(null.std()),
            "p": float((1 + (np.abs(null - null.mean()) >= abs(real - null.mean()) - 1e-12).sum()) / (1 + len(null)))}


def without(blocks, cat):
    return {k: b for k, b in blocks.items() if k[0] != cat}


def verdict(t):
    if t["p"] >= 0.05:
        return "inconclusive"
    return "supported in these cats" if t["excess"] > t["null_mean"] else "contradicted in these cats"


def inspect(path):
    blocks = load(path)
    dev, rng = expected(blocks), np.random.default_rng(SEED)
    out = {"blocks": len(blocks), "cats": len({k[0] for k in blocks})}
    for name, which in (("purr", 1), ("meow", 2)):
        n = {}
        for k, b in blocks.items():
            n[k[0]] = n.get(k[0], 0) + int(np.nansum(b[which][np.isfinite(b[0])]))
        out[name] = {"samples_per_cat": sorted((v for v in n.values() if v), reverse=True),
                     "shifted_sd": float(np.nanstd([pooled(blocks, dev, which, rng) for _ in range(2000)]))}
    return out


def score(path):
    blocks = load(path)
    out = {"purr": test(blocks, 1)}
    out["verdict"] = verdict(out["purr"])
    cats = sorted({k[0] for k, b in blocks.items() if np.nansum(b[1][np.isfinite(b[0])])})
    out["purr_leave_one_cat_out"] = sorted(([round(t["excess"], 4), round(t["p"], 4)]
                                            for t in (test(without(blocks, c), 1) for c in cats)))
    for phase, name in ((1, "before_leaving"), (5, "after_return")):
        out[f"purr_{name}"] = test({k: b for k, b in blocks.items() if k[2] == phase}, 1)
    out["meow"] = test(blocks, 2)
    return out


if __name__ == "__main__":
    print(json.dumps({"inspect": inspect, "score": score}[sys.argv[1]](sys.argv[2]), indent=1))
