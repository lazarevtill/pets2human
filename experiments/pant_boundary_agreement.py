"""Do the two annotation layers of the S02 play sessions agree on where a pant starts and ends?
Frozen plan: research/runs/2026-12-21-d01-annotation-agreement.md

    python -m experiments.pant_boundary_agreement METADATA.csv ANNOTATIONS --explore
    python -m experiments.pant_boundary_agreement METADATA.csv ANNOTATIONS --score

Standard library only. Times are integer microseconds. The printed JSON is aggregate: dogs are
listed by score, and no dog code, date, file name or annotator appears.
"""

import argparse
import csv
import json
import random
from collections import Counter
from pathlib import Path
from statistics import mean, quantiles

from experiments.play_pant_rhythm import LETTER, SEED, merged, require_release

MS = 1000


def both(limit):
    return lambda a, b: abs(a[0] - b[0]) <= limit * MS and abs(a[1] - b[1]) <= limit * MS


def start(limit):
    return lambda a, b: abs(a[0] - b[0]) <= limit * MS


def half_overlap(a, b):
    return 2 * (min(a[1], b[1]) - max(a[0], b[0])) >= max(a[1], b[1]) - min(a[0], b[0])


# From most to least demanding about time. None is shared pant time, which has no events to pair.
RULES = {"both_100ms": both(100), "start_100ms": start(100), "both_200ms": both(200),
         "start_200ms": start(200), "both_500ms": both(500), "start_500ms": start(500),
         "both_1s": both(1000), "half_overlap": half_overlap, "shared_time": None}


def overlaps(a, b):
    return a[0] < b[1] and b[0] < a[1]


def pairs(reviewed, first, rule):
    """Largest one-to-one matching, by augmenting paths. Returns {reviewed index: first index}."""
    options = [[j for j, b in enumerate(first) if rule(a, b)] for a in reviewed]
    owner = {}

    def place(i, tried):
        for j in options[i]:
            if j not in tried:
                tried.add(j)
                if j not in owner or place(owner[j], tried):
                    owner[j] = i
                    return True
        return False

    for i in range(len(reviewed)):
        place(i, set())
    return {i: j for j, i in owner.items()}


def union(events):
    out = []
    for a, b in sorted(e[:2] for e in events):
        if out and a <= out[-1][1]:
            out[-1][1] = max(b, out[-1][1])
        else:
            out.append([a, b])
    return out


def tally(reviewed, first, name):
    """(agreed, reviewed size, first size), in events or in microseconds of pant."""
    if RULES[name]:
        return len(pairs(reviewed, first, RULES[name])), len(reviewed), len(first)
    a, b = union(reviewed), union(first)
    shared = sum(max(0, min(x[1], y[1]) - max(x[0], y[0])) for x in a for y in b)
    return shared, sum(e - s for s, e in a), sum(e - s for s, e in b)


def pants(events):
    return [e for e in events if e[2] == "Pant"]


def move(events, by, wrap=None):
    """Later by `by`. With `wrap`, starts run around the session and lengths are kept."""
    return [((s + by) % wrap if wrap else s + by, ((s + by) % wrap if wrap else s + by) + e - s, k)
            for s, e, k in events]


def joined(events):
    return merged(events, 1000 * MS)


def best_clock(session):
    """First-layer pants moved by the one offset within 1 s that most helps the 100 ms rule."""
    reviewed, first = pants(session["reviewed"]), pants(session["first"])
    offsets = sorted(range(-1000, 1001, 20), key=abs)
    return move(first, max(offsets, key=lambda ms: tally(
        reviewed, move(first, ms * MS), "both_100ms")[0]) * MS)


def dog_f1(sessions, name, change=lambda s: (pants(s["reviewed"]), pants(s["first"]))):
    agreed, a, b = map(sum, zip(*(tally(*change(s), name) for s in sessions)))
    return 2 * agreed / (a + b)


def shifted_f1(sessions, name):
    def change(s, k):
        first = move(pants(s["first"]), s["length"] * k // 20, s["length"])
        if not RULES[name]:  # time beyond the end of the session continues at its start
            first = [(b, min(e, s["length"]), x) for b, e, x in first] + [
                (0, e - s["length"], x) for _, e, x in first if e > s["length"]]
        return pants(s["reviewed"]), first
    return mean(dog_f1(sessions, name, lambda s: change(s, k)) for k in range(1, 20))


def above_shift(sessions):
    """Shared pant time, rescaled so the shifted control scores 0 and full agreement 1 (Amendment 1)."""
    shifted = shifted_f1(sessions, "shared_time")
    return (dog_f1(sessions, "shared_time") - shifted) / (1 - shifted)


def summary(values, days):
    """Mean over dogs, 95% interval over whole dates, and the range when one date is left out."""
    groups = {}
    for v, d in zip(values, days):
        groups.setdefault(d, []).append(v)
    groups = [groups[d] for d in sorted(groups)]
    rng = random.Random(SEED)
    draws = sorted(mean(v for g in rng.choices(groups, k=len(groups)) for v in g)
                   for _ in range(10_000))
    cut = quantiles(draws, n=40, method="inclusive")
    left = [mean(v for h in groups if h is not g for v in h) for g in groups]
    return {"mean": mean(values), "ci95": [cut[0], cut[-1]], "one_date_out": [min(left), max(left)]}


def kinds(events, other, matched):
    """What became of each pant in `events`, seen from the other layer. First label that applies."""
    mine, theirs = pants(events), pants(other)
    out = []
    for i, a in enumerate(mine):
        near = [b for b in theirs if overlaps(a, b)]
        if i in matched:
            out.append("same")
        elif len(near) == 1 and sum(overlaps(near[0], m) for m in mine) == 1:
            out.append("moved_edge")
        elif near:
            out.append("cut_or_joined")
        else:
            out.append("relabelled" if any(overlaps(a, b) for b in other) else "only_here")
    return out


def changes(sessions):
    here, there, starts, ends, untouched = Counter(), Counter(), [], [], 0
    for s in sessions:
        reviewed, first = pants(s["reviewed"]), pants(s["first"])
        match = pairs(reviewed, first, RULES["both_100ms"])
        labels = kinds(s["reviewed"], s["first"], match)
        here.update(labels)
        there.update(kinds(s["first"], s["reviewed"], set(match.values())))
        untouched += len(pairs(reviewed, first, both(1)))
        for i, label in enumerate(labels):
            if label in ("same", "moved_edge"):
                b = first[match[i]] if i in match else next(
                    b for b in first if overlaps(reviewed[i], b))
                starts.append((reviewed[i][0] - b[0]) / 1e6)
                ends.append((reviewed[i][1] - b[1]) / 1e6)
    return {"reviewed_pants": dict(here), "first_pass_pants": dict(there), "untouched_within_1ms": untouched,
            "one_to_one_pairs": len(starts),
            "start_shift_s_quartiles": quantiles(starts, n=4), "end_shift_s_quartiles": quantiles(ends, n=4),
            "starts_within_100ms": mean(abs(x) <= 0.1 for x in starts),
            "ends_within_100ms": mean(abs(x) <= 0.1 for x in ends)}


def load(meta, folder, wanted):
    """Per dog: recording date and its sessions, each with both layers and the session length."""
    with open(meta, encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter=";"))
    dates = sorted({r["Recording_date"] for r in rows})
    random.Random(SEED).shuffle(dates)
    dates = dates[:4] if wanted == "explore" else dates[4:]
    dogs = {}
    for r in rows:
        if r["Recording_date"] not in dates:
            continue
        session = {"length": round(float(r["Total_duration-s"].replace(",", ".")) * 1e6)}
        for key, layer in (("first", "FirstLayer"), ("reviewed", "SecondLayer")):
            path, = (p for p in Path(folder).rglob(f"{Path(r['Audio_file']).stem}.*")
                     if p.parent.name == layer)
            with open(path, encoding="utf-8-sig", newline="") as stream:
                table = [{k: v.strip() for k, v in t.items()}
                         for t in csv.DictReader(stream, delimiter="\t")]
            sounds = ([(t["tmin"], t["tmax"], t["text"]) for t in table] if key == "reviewed" else
                      [(t["Begin Time (s)"], t["End Time (s)"], LETTER.get(t["Annotation"], "other"))
                       for t in table])
            session[key] = sorted((round(float(s) * 1e6), round(float(e) * 1e6), k)
                                  for s, e, k in sounds if k != "Human")
        day, sessions = dogs.setdefault(r["ID_dog"], (r["Recording_date"], []))
        if day != r["Recording_date"]:
            raise ValueError("a dog was recorded on two dates, so dates no longer group dogs")
        sessions.append(session)
    return list(dogs.values())


def usable(row):
    return row["mean"] >= 2 / 3 and row["shifted"] <= 1 / 3


def every_rule(dogs):
    days = [d for d, _ in dogs]
    out = {}
    for name in RULES:
        row = summary([dog_f1(s, name) for _, s in dogs], days)
        row["shifted"] = mean(shifted_f1(s, name) for _, s in dogs)
        out[name] = {**row, "usable": usable(row)}
    return out


def verdict(primary):
    if primary["ci95"][1] < 0.5 and primary["one_date_out"][1] < 0.5:
        return "contradicted: these annotators do not meet the 100 ms rule"
    if primary["ci95"][0] >= 0.5 and primary["one_date_out"][0] >= 0.5:
        return "not ruled out"
    return "inconclusive"


def report(dogs):
    days = [d for d, _ in dogs]
    rules = every_rule(dogs)
    above = summary([above_shift(s) for _, s in dogs], days)
    above["usable"] = above["mean"] >= 2 / 3
    above["confirmed"] = above["one_date_out"][0] >= 2 / 3
    return {"dogs": len(dogs), "sessions": sum(len(s) for _, s in dogs), "dates": len(set(days)),
            "verdict": verdict(rules["both_100ms"]), "rules": rules,
            "first_usable_rule": next((n for n, r in rules.items() if r["usable"]), None),
            "shared_time_above_shift": above,
            "dog_f1_both_100ms": sorted(round(dog_f1(s, "both_100ms"), 3) for _, s in dogs),
            "clock_control": summary([dog_f1(s, "both_100ms", lambda x: (
                pants(x["reviewed"]), best_clock(x))) for _, s in dogs], days),
            "bout_control": {n: summary([dog_f1(s, n, lambda x: (
                pants(joined(x["reviewed"])), pants(joined(x["first"])))) for _, s in dogs], days)
                for n in RULES},
            "changes": changes([s for _, sessions in dogs for s in sessions])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("meta")
    parser.add_argument("annotations")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--explore", action="store_true")
    mode.add_argument("--score", action="store_true")
    args = parser.parse_args()
    require_release(args.meta, args.annotations)
    result = report(load(args.meta, args.annotations, "reserved" if args.score else "explore"))
    print(json.dumps(json.loads(json.dumps(result), parse_float=lambda x: round(float(x), 4)), indent=1))
