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


def pairs(kind, keep=None, near=1, far=6):
    """Per dog and way of filming: pairs of its videos on days `near` to `far` apart, how many agree, how many of their
    members are whining (as pairs), and the dog's share of whining videos (nan without any)."""
    v = kind if keep is None else np.where(keep, kind, np.nan)
    n = len(v)
    out = {"pairs": np.zeros((n, 2)), "agree": np.zeros((n, 2)), "whining": np.zeros((n, 2)), "share": np.full((n, 2), np.nan)}
    for w, way in enumerate((PERSON, ~PERSON)):
        x, day = v[:, way], DAY[way]
        for i in range(n):
            k = np.flatnonzero(np.isfinite(x[i]))
            if not len(k):
                continue
            out["share"][i, w] = x[i, k].mean()
            a, b = np.triu_indices(len(k), 1)
            gap = np.abs(day[k[a]] - day[k[b]])
            a, b = (x[i, k[m][(gap >= near) & (gap <= far)]] for m in (a, b))
            out["pairs"][i, w], out["agree"][i, w], out["whining"][i, w] = len(a), (a == b).sum(), (a + b).sum() / 2
    return out


def rows(q, group=None, drawn=None):
    """For every row of `drawn` (how often each dog is drawn; default: each once), per dog: agreement of its pairs, the
    agreement if one of the two came from another drawn dog of the same `group` (every one counted as often as drawn,
    copies of the dog itself never), and the number of pairs. nan if there is nobody to compare with."""
    n = len(q["pairs"])
    drawn = np.ones((1, n)) if drawn is None else drawn
    other = np.ones((n, n), bool) if group is None else group[:, None] == group[None, :]
    other = other & ~np.eye(n, dtype=bool)
    agree = chance = count = 0
    for w in (0, 1):
        s, known = np.nan_to_num(q["share"][:, w]), np.isfinite(q["share"][:, w])
        size = drawn @ (other & known).T
        p = np.divide(drawn @ (other * (known * s)).T, size, out=np.zeros(size.shape), where=size > 0)
        use = (size > 0) * q["pairs"][:, w]
        count = count + use
        agree = agree + (size > 0) * q["agree"][:, w]
        chance = chance + (size > 0) * (q["whining"][:, w] * p + (q["pairs"][:, w] - q["whining"][:, w]) * (1 - p))
    safe = np.where(count > 0, count, np.nan)
    return agree / safe, chance / safe, count


def habit(q, group=None, drawn=None):
    """(agreement - chance) / (1 - chance), each averaged over drawn dogs. nan if undefined: no dog to use, or chance
    agreement is already complete because every label is the same."""
    a, c, _ = rows(q, group, drawn)
    k = np.where(np.isfinite(a), 1.0 if drawn is None else drawn, 0)
    total = np.where(k.sum(1) > 0, k.sum(1), np.nan)
    a, c = (k * np.nan_to_num(a)).sum(1) / total, (k * np.nan_to_num(c)).sum(1) / total
    room = np.where(1 - c > 1e-9, 1 - c, np.nan)
    return (a - c) / room


def summary(q, group=None):
    """0: a dog's days agree no more than days of different dogs; 1: a dog always makes the same choice. The other dogs
    are taken from the same resample, and from the dogs that are left when one is left out."""
    a, c, n = (x[0] for x in rows(q, group))
    used, value = int(np.isfinite(a).sum()), float(habit(q, group)[0])
    if used < 5 or not np.isfinite(value):
        return {"dogs": used, "habit": None, "ci": None}
    size = len(a)
    boot = habit(q, group, np.random.default_rng(SEED).multinomial(size, np.full(size, 1 / size), DRAWS).astype(float))
    loo = habit(q, group, 1 - np.eye(size)[np.isfinite(a)])
    return {"dogs": used, "pairs": int(n.sum()), "agreement": float(np.nanmean(a)), "agreement_between_dogs": float(np.nanmean(c)),
            "habit": value, "ci": [float(x) for x in np.nanquantile(boot, [.025, .975])],
            "resamples_without_a_value": int(np.isnan(boot).sum()), "leave_one_dog_out": [float(np.nanmin(loo)), float(np.nanmax(loo))]}


def verdict(s):
    """For the primary only, whose chance comes from dogs of the same housing group."""
    if s["habit"] is None:
        return "insufficient"
    lo, hi = s["ci"]
    if lo > 0:
        return "dogs differ consistently within the week, beyond their housing group (dog, kennel, neighbours or coder)"
    return "not repeated: half of T-131's number is excluded" if hi < FOUND / 2 else "inconclusive"


def housing(d):
    """Stand-in for the kind of housing, only for dogs with nearness and touch coded in every filmed video: 1 if the dog
    was near or touched another dog in at least one video, 0 if never. -1 for all other dogs."""
    known, filmed = np.isfinite(d["near"]) & np.isfinite(d["touch"]), np.isfinite(d["bark"])
    near = (np.where(known, np.nan_to_num(d["near"]) + np.nan_to_num(d["touch"]), 0) > 0).any(1)
    return np.where((known | ~filmed).all(1) & filmed.any(1), near.astype(int), -1)


def views(d):
    """The primary set and the planned subsets, as arguments for `pairs`. Dogs of unknown housing are left out."""
    group = housing(d)
    n, whole = len(group), lambda m: np.repeat(m[:, None], VIDEOS, 1)
    known, person = whole(group >= 0), np.tile(PERSON, (n, 1))
    return group, {"primary": {"keep": known}, "filmed_by_a_person": {"keep": known & person}, "filmed_by_webcam": {"keep": known & ~person},
                   "dogs_without_recorded_proximity": {"keep": whole(group == 0)}, "dogs_near_another_dog": {"keep": whole(group == 1)},
                   "days_1_or_2_apart": {"keep": known, "far": 2}, "days_4_to_6_apart": {"keep": known, "near": 4}}


def inspect(path):
    d, rng, null = load(path), np.random.default_rng(SEED), []
    kind = label(d["bark"], d["whine"])
    group, sets = views(d)
    for _ in range(200):  # kinds dealt out again among all videos filmed the same way in the same housing group
        mixed = kind.copy()
        for way in (PERSON, ~PERSON):
            for g in np.unique(group):
                m = np.isfinite(kind) & way & (group == g)[:, None]
                mixed[m] = rng.permutation(kind[m])
        null.append(habit(pairs(mixed, **sets["primary"]), group)[0])
    count = lambda q: {"dogs": int(np.isfinite(rows(q, group)[0][0]).sum()), "pairs": int(rows(q, group)[2][0].sum())}
    return {"dogs": len(kind), "housing_unknown": int((group < 0).sum()), "mostly_whining": int((kind == 1).sum()),
            "mostly_barking": int((kind == 0).sum()), "sets": {k: count(pairs(kind, **v)) for k, v in sets.items()},
            "dealt_again_mean": float(np.mean(null)), "dealt_again_sd": float(np.std(null))}


def score(path):
    d = load(path)
    kind = label(d["bark"], d["whine"])
    group, sets = views(d)
    out = {k: summary(pairs(kind, **v), group) for k, v in sets.items()}
    out["chance_from_all_dogs_as_in_t131"] = summary(pairs(kind))
    return {"verdict": verdict(out["primary"]), **out}


if __name__ == "__main__":
    print(json.dumps({"inspect": inspect, "score": score}[sys.argv[1]](sys.argv[2]), indent=1))
