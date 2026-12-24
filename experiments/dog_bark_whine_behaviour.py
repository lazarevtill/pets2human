"""Does the same shelter dog behave differently in minutes in which it mostly barks and in which it mostly whines? (S425)

    python -m experiments.dog_bark_whine_behaviour inspect TABLE.xlsx   # counts only, calls never joined to behaviour
    python -m experiments.dog_bark_whine_behaviour score TABLE.xlsx     # once, after the plan is pushed

TABLE.xlsx is InKennelBxPredictsStay.xlsx of the Dryad record (needs numpy, pandas and openpyxl). Totals only.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

MD5 = "cfe4b9995cb7c66874862d14b69e614a"
SEED, DRAWS = 20261224, 10000
BEHAVIOURS = ["Pawing_at_door", "Jumping_on_cage", "Gazing", "Facing_away", "Wagging_tail", "Standing", "Sitting",
              "Lying_down", "Sniffing", "Panting"]


def load(path):
    """One row per one-minute video; shares of the twelve 5-second intervals."""
    import pandas as pd
    if hashlib.md5(Path(path).read_bytes()).hexdigest() != MD5:
        raise SystemExit("not the pinned file")
    d = pd.read_excel(path)
    return {"dog": d["id"].to_numpy(), "stratum": d.groupby(["id", "two"]).ngroup().to_numpy(),
            "date": d["date"].to_numpy(), "front": d["Front_of_kennel"].to_numpy() > 0.99,
            "bark": d["Barking"].to_numpy(float), "whine": d["Whining"].to_numpy(float),
            "y": d[BEHAVIOURS].to_numpy(float)}


def label(bark, whine):
    """1 for more whining than barking, 0 for more barking, nan for a tie (silence included)."""
    gap = np.round((whine - bark) * 12)
    return np.where(gap > 0, 1.0, np.where(gap < 0, 0.0, np.nan))


def contributions(dog, stratum, x, y):
    """Per dog: sum of (x - stratum mean of x) * y and of (x - stratum mean of x)^2. Their totals give the weighted mean
    difference in y between x = 1 and x = 0 inside a stratum. Dogs whose x never varies inside a stratum are left out."""
    ok = np.isfinite(x)
    dog, stratum, x, y = dog[ok], np.unique(stratum[ok], return_inverse=True)[1], x[ok], y[ok]
    centred = x - (np.bincount(stratum, x) / np.bincount(stratum))[stratum]
    dogs, index = np.unique(dog, return_inverse=True)
    top, bottom = np.zeros((len(dogs), y.shape[1])), np.bincount(index, centred ** 2)
    np.add.at(top, index, centred[:, None] * y)
    return top[bottom > 0], bottom[bottom > 0]


def test(top, bottom):
    """Differences with dog-resampled 95% intervals, each alone and all ten together, and p-values adjusted for all
    behaviours: the largest |t| after flipping the sign of whole dogs."""
    rng = np.random.default_rng(SEED)
    scale = np.sqrt((top ** 2).sum(0))
    scale[scale == 0] = np.inf
    t = top.sum(0) / scale
    signs = rng.choice([-1.0, 1.0], (DRAWS, len(top)))
    null = np.abs(signs @ top / scale)
    pick = rng.integers(0, len(top), (DRAWS, len(top)))
    boot = top[pick].sum(1) / bottom[pick].sum(1)[:, None]
    lo, hi = np.quantile(boot, [.025, .975], axis=0)
    est, se = top.sum(0) / bottom.sum(), np.maximum(boot.std(0), 1e-12)
    reach = np.quantile((np.abs(boot - est) / se).max(1), .95) * se  # wide enough for all behaviours at once
    exceed = lambda null, t: float((1 + (null >= abs(t) - 1e-12).sum()) / (1 + DRAWS))
    loo = (top.sum(0) - top) / (bottom.sum() - bottom)[:, None]
    return {b: {"difference": float(est[i]), "ci": [float(lo[i]), float(hi[i])],
                "ci_all_together": [float(est[i] - reach[i]), float(est[i] + reach[i])],
                "p_adjusted": exceed(null.max(1), t[i]), "p_single": exceed(null[:, i], t[i]),
                "leave_one_dog_out": [float(loo[:, i].min()), float(loo[:, i].max())]}
            for i, b in enumerate(BEHAVIOURS)}


def compare(d, keep, x, y=None):
    y = d["y"] if y is None else y
    keep = keep & np.isfinite(y).all(1)
    top, bottom = contributions(d["dog"][keep], d["stratum"][keep], x[keep], y[keep])
    return {"dogs": len(top), **test(top, bottom)}


def same_day(d):
    """Each behaviour minus its mean over the other dogs filmed on that day; nan if there was no other dog."""
    day = np.unique(d["date"], return_inverse=True)[1]
    total, n = np.zeros((day.max() + 1, d["y"].shape[1])), np.bincount(day)[day][:, None]
    np.add.at(total, day, d["y"])
    others = np.divide(total[day] - d["y"], n - 1, out=np.full_like(d["y"], np.nan), where=n > 1)
    return d["y"] - others


def verdict(r):
    hits = [b for b in BEHAVIOURS if r[b]["p_adjusted"] < 0.05]
    return "supported: " + ", ".join(hits) if hits else "not shown"


def inspect(path):
    d, rng = load(path), np.random.default_rng(SEED)
    x, out = label(d["bark"], d["whine"]), {}
    for name, keep in (("front", d["front"]), ("all", np.full(len(x), True))):
        k = keep & np.isfinite(x)
        s, v = d["stratum"][k], x[k]
        mean = (np.bincount(s, v) / np.maximum(np.bincount(s), 1))[s]
        used = (mean > 0) & (mean < 1)
        diffs = []
        for _ in range(500):  # labels shuffled inside dog and observer type
            order, base, mixed = np.lexsort((rng.random(len(s)), s)), np.argsort(s, kind="stable"), np.empty_like(v)
            mixed[order] = v[base]
            top, bottom = contributions(d["dog"][k], s, mixed, d["y"][k])
            diffs.append(top.sum(0) / bottom.sum())
        out[name] = {"dogs": len(np.unique(d["dog"][k][used])), "videos": int(used.sum()),
                     "mostly_whining": int(v[used].sum()),
                     "videos_with": {b: int((d["y"][k][used][:, i] > 0).sum()) for i, b in enumerate(BEHAVIOURS)},
                     "shuffled_sd": {b: float(z) for b, z in zip(BEHAVIOURS, np.std(diffs, 0))}}
    return out


def score(path):
    d = load(path)
    bark, whine, front = d["bark"] > 0, d["whine"] > 0, d["front"]
    x, everywhere = label(d["bark"], d["whine"]), np.full(len(front), True)
    against_silence = lambda this, other: np.where(this & ~other, 1.0, np.where(~this & ~other, 0.0, np.nan))
    out = {"primary": compare(d, front, x)}
    out["verdict"] = verdict(out["primary"])
    out["minus_other_dogs_that_day"] = compare(d, front, x, same_day(d))
    out["wherever_the_dog_stood"] = compare(d, everywhere, x)
    out["only_whining_against_only_barking"] = compare(d, front, np.where(bark & whine, np.nan, x))
    out["only_whining_against_silence"] = compare(d, front, against_silence(whine, bark))
    out["only_barking_against_silence"] = compare(d, front, against_silence(bark, whine))
    return out


if __name__ == "__main__":
    print(json.dumps({"inspect": inspect, "score": score}[sys.argv[1]](sys.argv[2]), indent=1))
