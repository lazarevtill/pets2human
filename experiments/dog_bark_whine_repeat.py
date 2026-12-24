"""Does the same dog wag its tail less when it mostly whines than when it mostly barks? T-129 on 61 other dogs (S432)

    python -m experiments.dog_bark_whine_repeat inspect TABLE.xlsx   # counts and a shuffled spread only
    python -m experiments.dog_bark_whine_repeat score TABLE.xlsx     # once, after the plan is pushed

TABLE.xlsx is the raw data file of the Virginia Tech record (needs numpy and openpyxl). One sheet per dog; the sheet
titles are dogs' names and are never kept or printed. Output holds totals only.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

MD5 = "a62f38e41831b11deb32e03d65da104d"
SEED, DRAWS, FOUND = 20261224, 10000, -0.211  # FOUND: T-129's difference in tail wagging
ROWS = {"front": (4, "Front of kennel"), "lying": (6, "Lying down"), "sitting": (7, "Sitting"), "standing": (8, "Standing"),
        "wagging": (25, "Wagging tail"), "bark": (36, "Barking"), "whine": (38, "Whining"),
        "touch": (63, "Physical Contact"), "near": (64, "Proximity")}
VIDEOS = 28  # seven days with four videos: first one filmed by a person at the kennel, then three by webcam


def intervals(cells):
    """Numbers of 5-second intervals out of 12; a blank or a value outside 0 to 12 is unknown."""
    return np.array([float(v) if isinstance(v, (int, float)) and 0 <= v <= 12 else np.nan for v in cells])


def read_dog(sheet):
    """The rows in ROWS of a dog's sheet, each only if its label is the expected one. Any other sheet is left after its
    first cell."""
    row = lambda n, width: next(iter(sheet.iter_rows(min_row=n, max_row=n, min_col=1, max_col=width, values_only=True)))
    if not str(row(1, 1)[0]).strip().startswith("DOG NAME"):
        return None
    out = {}
    for k, (n, name) in ROWS.items():
        cells = row(n, 1 + VIDEOS)
        if not str(cells[0]).strip().startswith(name):
            raise SystemExit(f"row {n} is not {name}")
        out[k] = intervals(cells[1:])
    return out


def load(path):
    """{row: dogs x 28 videos}."""
    from openpyxl import load_workbook
    if hashlib.md5(Path(path).read_bytes()).hexdigest() != MD5:
        raise SystemExit("not the pinned file")
    dogs = [d for s in load_workbook(path, read_only=True).worksheets if (d := read_dog(s)) is not None]
    return {k: np.array([d[k] for d in dogs]) for k in ROWS}


def label(bark, whine):
    """T-129's label: 1 for more whining than barking, 0 for more barking, nan for a tie, silence or an unknown value."""
    gap = whine - bark
    return np.where(gap > 0, 1.0, np.where(gap < 0, 0.0, np.nan))


def no_recorded_proximity(d):
    """Dogs with a value for nearness and touch in every video that has calls coded, and never above zero."""
    known = np.isfinite(d["near"]) & np.isfinite(d["touch"])
    filmed = np.isfinite(d["bark"])
    near = np.where(known, np.nan_to_num(d["near"]) + np.nan_to_num(d["touch"]), 0)
    return (known | ~filmed).all(1) & filmed.any(1) & (near == 0).all(1)


def contributions(kind, value, keep, same_day=False):
    """Per dog, T-129's sums: (kind - its mean in the stratum) * value and (kind - mean)^2, where a stratum is one dog
    with one way of filming, or, with `same_day`, one dog on one day with one way of filming. Dogs that never change
    inside a stratum are left out."""
    person, day = np.arange(VIDEOS) % 4 == 0, np.arange(VIDEOS) // 4
    top, bottom = np.zeros(len(kind)), np.zeros(len(kind))
    ways = [w & (day == k) for w in (person, ~person) for k in range(7)] if same_day else [person, ~person]
    for way in ways:
        ok = np.isfinite(kind) & np.isfinite(value) & keep & way
        n = ok.sum(1, keepdims=True)
        x = np.where(ok, kind, 0)
        c = np.where(ok, x - np.divide(x.sum(1, keepdims=True), n, out=np.zeros((len(kind), 1)), where=n > 0), 0)
        top += (c * np.where(ok, value, 0)).sum(1)
        bottom += (c ** 2).sum(1)
    return top[bottom > 1e-12], bottom[bottom > 1e-12]


def summary(top, bottom):
    """Weighted mean difference, whining minus barking, as a share of the minute. Interval from resampled dogs, two-sided
    p from flipping the sign of whole dogs."""
    n = len(top)
    if n < 5:
        return {"dogs": n, "difference": None, "ci": None, "p": None}
    rng, real = np.random.default_rng(SEED), top.sum() / bottom.sum()
    pick = rng.integers(0, n, (DRAWS, n))
    boot = top[pick].sum(1) / bottom[pick].sum(1)
    flips = rng.choice([-1.0, 1.0], (DRAWS, n)) @ top
    loo = (top.sum() - top) / (bottom.sum() - bottom)
    return {"dogs": n, "difference": float(real), "ci": [float(q) for q in np.quantile(boot, [.025, .975])],
            "p": float((1 + (np.abs(flips) >= abs(top.sum()) - 1e-12).sum()) / (1 + DRAWS)),
            "leave_one_dog_out": [float(loo.min()), float(loo.max())]}


def compare(d, what="wagging", keep=None, kind=None, same_day=False):
    keep = np.ones(d["bark"].shape, bool) if keep is None else keep
    return summary(*contributions(label(d["bark"], d["whine"]) if kind is None else kind, d[what] / 12, keep, same_day))


def verdict(r):
    if r["difference"] is None:
        return "insufficient"
    lo, hi = r["ci"]
    if r["p"] < 0.05 and hi < 0:
        return "repeated in other dogs"
    return "not repeated: half of T-129's difference is excluded" if lo > FOUND / 2 else "inconclusive"


def inspect(path):
    d, rng, spread = load(path), np.random.default_rng(SEED), []
    kind = label(d["bark"], d["whine"])
    person = np.arange(VIDEOS) % 4 == 0
    for _ in range(1000):  # labels shuffled inside dog and way of filming
        mixed = kind.copy()
        for i in range(len(kind)):
            for way in (person, ~person):
                m = np.flatnonzero(way & np.isfinite(kind[i]))
                mixed[i, m] = rng.permutation(kind[i, m])
        top, bottom = contributions(mixed, d["wagging"] / 12, np.ones(kind.shape, bool))
        spread.append(top.sum() / bottom.sum())
    one = np.ones(kind.shape)
    count = lambda keep: {"dogs": len(contributions(kind, one, keep)[0])}
    alone = no_recorded_proximity(d)
    return {"dogs": len(kind), "videos": int(np.isfinite(d["bark"]).sum()), "mostly_whining": int((kind == 1).sum()),
            "mostly_barking": int((kind == 0).sum()), "usable": count(one > 0), "person_only": count((one > 0) & person),
            "webcam_only": count((one > 0) & ~person), "no_recorded_proximity": count((one > 0) & alone[:, None]),
            "same_day": {"dogs": len(contributions(kind, one, one > 0, True)[0])}, "at_the_front": count(d["front"] == 12), "shuffled_sd": float(np.std(spread))}


def score(path):
    d = load(path)
    person = np.tile(np.arange(VIDEOS) % 4 == 0, (len(d["bark"]), 1))
    alone = no_recorded_proximity(d)
    bark, whine = d["bark"] > 0, d["whine"] > 0
    pure = np.where(whine & ~bark, 1.0, np.where(bark & ~whine, 0.0, np.nan))
    pure[~(np.isfinite(d["bark"]) & np.isfinite(d["whine"]))] = np.nan
    out = {"primary": compare(d)}
    out["verdict"] = verdict(out["primary"])
    out["filmed_by_a_person"] = compare(d, keep=person)
    out["filmed_by_webcam"] = compare(d, keep=~person)
    out["same_dog_same_day"] = compare(d, same_day=True)
    out["dogs_without_recorded_proximity"] = compare(d, keep=np.repeat(alone[:, None], VIDEOS, 1))
    out["only_whining_against_only_barking"] = compare(d, kind=pure)
    out["when_standing_all_minute"] = compare(d, keep=d["standing"] == 12)
    out["posture"] = {k: compare(d, k) for k in ("lying", "sitting", "standing")}
    return out


if __name__ == "__main__":
    print(json.dumps({"inspect": inspect, "score": score}[sys.argv[1]](sys.argv[2]), indent=1))
