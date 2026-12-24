"""Do dogs differ consistently in their kind of call, bark or whine, from day to day? T-131's number on 61 other dogs (S432)

    python -m experiments.dog_call_habit_repeat inspect TABLE.xlsx   # counts only, days of one dog never compared
    python -m experiments.dog_call_habit_repeat score TABLE.xlsx     # once, after the plan is pushed

TABLE.xlsx is the raw data file of the Virginia Tech record (needs numpy and openpyxl). One sheet per dog; the sheet
titles are dogs' names and are never kept or printed. Output holds totals only.
"""
# shortcut: read_dog and label repeat experiments/dog_bark_whine_repeat.py of #138; import them once #138 is merged
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

MD5 = "a62f38e41831b11deb32e03d65da104d"
SEED, DRAWS, FOUND = 20261224, 10000, 0.44  # FOUND: T-131's habit
ROWS = {"bark": (36, "Barking"), "whine": (38, "Whining"), "touch": (63, "Physical Contact"), "near": (64, "Proximity")}
VIDEOS = 28
DAY, PERSON = np.arange(VIDEOS) // 4, np.arange(VIDEOS) % 4 == 0  # first video of a day: by a person at the kennel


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
    """T-131's label: 1 for more whining than barking, 0 for more barking, nan for a tie, silence or an unknown value."""
    gap = whine - bark
    return np.where(gap > 0, 1.0, np.where(gap < 0, 0.0, np.nan))


def pairs(kind, keep=None, near=1, far=6, group=None):
    """T-131's table, one row per dog: how often two of its videos agree, how often they would if one came from another
    dog (every other dog counted once; with `group`, only dogs of the same group), and the number of pairs. Only videos
    filmed the same way, on days `near` to `far` apart."""
    v = kind if keep is None else np.where(keep, kind, np.nan)
    agree, chance = [[] for _ in v], [[] for _ in v]
    for way in (PERSON, ~PERSON):
        x, day = v[:, way], DAY[way]
        ok = np.isfinite(x)
        n = ok.sum(1)
        share = np.divide(np.where(ok, x, 0).sum(1), n, out=np.full(len(x), np.nan), where=n > 0)
        for i in np.flatnonzero(n >= 2):
            others = np.delete(share if group is None else np.where(group == group[i], share, np.nan), i)
            if np.isnan(others).all():
                continue
            p, k = np.nanmean(others), np.flatnonzero(ok[i])
            a, b = np.triu_indices(len(k), 1)
            gap = np.abs(day[k[a]] - day[k[b]])
            use = (gap >= near) & (gap <= far)
            c = np.where(x[i, k] == 1, p, 1 - p)
            agree[i].extend((x[i, k[a]] == x[i, k[b]])[use])
            chance[i].extend(((c[a] + c[b]) / 2)[use])
    return np.array([(np.mean(a), np.mean(c), len(a)) for a, c in zip(agree, chance) if a]).reshape(-1, 3)


def habit(a):
    return (a[..., 0].mean(-1) - a[..., 1].mean(-1)) / (1 - a[..., 1].mean(-1))


def summary(a):
    """0: a dog's days agree no more than days of different dogs; 1: a dog always makes the same choice."""
    if len(a) < 5:
        return {"dogs": len(a), "habit": None, "ci": None}
    boot = habit(a[np.random.default_rng(SEED).integers(0, len(a), (DRAWS, len(a)))])
    loo = [float(habit(np.delete(a, i, 0))) for i in range(len(a))]
    return {"dogs": len(a), "pairs": int(a[:, 2].sum()), "agreement": float(a[:, 0].mean()),
            "agreement_between_dogs": float(a[:, 1].mean()), "habit": float(habit(a)),
            "ci": [float(q) for q in np.quantile(boot, [.025, .975])], "leave_one_dog_out": [min(loo), max(loo)]}


def verdict(s):
    """For the primary only, whose chance comes from dogs of the same housing group."""
    lo, hi = s["ci"]
    if lo > 0:
        return "dogs differ consistently within the week, beyond their housing group (dog, kennel, neighbours or coder)"
    return "not repeated: half of T-131's number is excluded" if hi < FOUND / 2 else "inconclusive"


def housed_with_a_dog(d):
    """Stand-in for pair-housing: the dog was near or touched another dog in at least one video."""
    return (np.nansum(d["near"], 1) + np.nansum(d["touch"], 1) > 0).astype(int)


def views(d):
    """The primary set and the planned subsets, as arguments for `pairs`."""
    group = housed_with_a_dog(d)
    n, whole = len(group), lambda m: np.repeat(m[:, None], VIDEOS, 1)
    sets = {"primary": {}, "filmed_by_a_person": {"keep": np.tile(PERSON, (n, 1))},
            "filmed_by_webcam": {"keep": np.tile(~PERSON, (n, 1))}, "dogs_never_near_another_dog": {"keep": whole(group == 0)},
            "dogs_near_another_dog": {"keep": whole(group == 1)}, "days_1_or_2_apart": {"far": 2}, "days_4_to_6_apart": {"near": 4}}
    return {**{k: {**v, "group": group} for k, v in sets.items()}, "chance_from_all_dogs_as_in_t131": {}}


def inspect(path):
    d, rng, null = load(path), np.random.default_rng(SEED), []
    kind = label(d["bark"], d["whine"])
    for _ in range(200):  # kinds dealt out again among all videos filmed the same way
        mixed = kind.copy()
        for way in (PERSON, ~PERSON):
            part = mixed[:, way]
            m = np.isfinite(part)
            part[m] = rng.permutation(part[m])
            mixed[:, way] = part
        null.append(habit(pairs(mixed)))
    count = lambda a: {"dogs": len(a), "pairs": int(a[:, 2].sum())}
    return {"dogs": len(kind), "mostly_whining": int((kind == 1).sum()), "mostly_barking": int((kind == 0).sum()),
            "sets": {k: count(pairs(kind, **v)) for k, v in views(d).items()}, "dealt_again_sd": float(np.std(null))}


def score(path):
    d = load(path)
    kind = label(d["bark"], d["whine"])
    out = {k: summary(pairs(kind, **v)) for k, v in views(d).items()}
    return {"verdict": verdict(out["primary"]), **out}


if __name__ == "__main__":
    print(json.dumps({"inspect": inspect, "score": score}[sys.argv[1]](sys.argv[2]), indent=1))
