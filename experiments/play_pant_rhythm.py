"""In dog play, does speeding up or slowing down over the last three sounds tell whether
the same dog's next sound is of another type? Frozen plan:
research/runs/2026-12-21-play-pant-rhythm.md

    python -m experiments.play_pant_rhythm METADATA.csv ANNOTATIONS --audit
    python -m experiments.play_pant_rhythm METADATA.csv ANNOTATIONS --score

Standard library only. The printed JSON is aggregate: dogs are numbered by event count and
no file name, date or source identifier appears. --audit reads development and validation
dogs and prints counts only. --score reads the reserved dogs, once. Simulated error rates and
power: python -m tests.test_play_pant_rhythm --simulate
"""

import argparse
import csv
import hashlib
import json
import random
from bisect import bisect_left, bisect_right
from pathlib import Path

SEED, LONG_GAP, MIN_INFO = 20261221, 10.0, 2.0
TYPES = ("Pant", "Growl", "Grunt")  # every other dog sound is one fourth type
LETTER = {"E": "Pant", "A": "Growl", "H": "Grunt", "L": "Human"}  # first annotation layer


def points(events, session, block=None, human=()):
    """Decision points (stratum, next sound differs?, rhythm ratio) of one session.

    Sounds a, b, c, d are consecutive dog sounds. The ratio is I1/(I1+I2) with I1 = onset b -
    onset a and I2 = onset c - onset b, so above 1/2 means speeding up. It is complete before
    d starts. The stratum is session and types of a, b, c (and a time block if asked).
    A run of c's type that began exactly at b is skipped: there the ratio is tied to the time
    the run has lasted. Elsewhere swapping I1 and I2 leaves that time unchanged.
    """
    out = []
    for a, b, c, d in zip(events, events[1:], events[2:], events[3:]):
        if any(y[0] - x[1] > LONG_GAP or y[0] <= x[0] for x, y in ((a, b), (b, c), (c, d))):
            continue
        if a[2] != b[2] == c[2]:
            continue
        if any(s < d[0] and e > a[0] for s, e in human):
            continue
        key = (session, a[2], b[2], c[2], int(c[0] // block) if block else 0)
        out.append((key, d[2] != c[2], (b[0] - a[0]) / (c[0] - a[0])))
    return out


def concordance(rows):
    """Stratified (van Elteren) chance that a switch has the larger ratio than a repeat, minus 1/2.

    Returns (value, information). Zero on average if timing says nothing within a stratum.
    """
    strata = {}
    for key, switch, ratio in rows:
        strata.setdefault(key, ([], []))[switch].append(ratio)
    total = info = 0.0
    for repeats, switches in strata.values():
        if repeats and switches:
            repeats.sort()
            wins = sum(bisect_left(repeats, r) + bisect_right(repeats, r) for r in switches) / 2
            size = len(repeats) + len(switches) + 1
            total, info = total + wins / size, info + len(repeats) * len(switches) / size
    return (total / info - 0.5 if info else 0.0), info


def group_test(values):
    """Exact two-sided sign-flip test over dogs, weighted by information, and its inverted 95% CI."""
    subsets = [(0.0, 0.0)]
    for v, w in values:
        subsets += [(s + v * w, k + w) for s, k in subsets]
    total, weight = subsets[-1]
    p = sum(abs(total - 2 * s) >= abs(total) - 1e-9 for s, _ in subsets) / len(subsets)
    means = sorted(s / k for s, k in subsets[1:])
    k = max(int(0.025 * len(subsets)), 1)
    return {"dogs": len(values), "auc": round(0.5 + total / weight, 4),
            "ci95": [round(0.5 + means[k - 1], 4), round(0.5 + means[-k], 4)],
            "p": round(p, 5), "information": round(weight, 1)}


def merged(events, gap=1.0):
    """Join consecutive same-type sounds separated by less than `gap` seconds of silence."""
    out = []
    for s, e, kind in events:
        if out and out[-1][2] == kind and s - out[-1][1] < gap:
            first = out.pop()
            s, e = first[0], max(e, first[1])
        out.append((s, e, kind))
    return out


def compare(dogs, change=list, block=None, no_human=False):
    """Per-dog (value, information), dropping dogs with almost no information, and the test."""
    kept = {}
    for i, sessions in enumerate(dogs, 1):
        rows = [r for j, (events, human) in enumerate(sessions)
                for r in points(change(events), j, block, human if no_human else ())]
        value = concordance(rows)
        if value[1] >= MIN_INFO:
            kept[f"D{i:02d}"] = value
    return kept, group_test(list(kept.values())) if kept else None


def checks(dogs):
    return {"S1_same_two_minutes": compare(dogs, block=120)[1],
            "S2_no_human_sound_nearby": compare(dogs, no_human=True)[1],
            "S3_same_type_silences_below_1s_merged": compare(dogs, merged)[1]}


def verdict(primary, others):
    """Before the Holm correction, which the coordinator applies across the five tests.

    `others` holds S1-S3: the controls for slow drift, human sound and cut-up bouts.
    """
    if primary["p"] > 0.05:
        return "inconclusive"
    side = primary["auc"] > 0.5
    same = all(o and (o["auc"] > 0.5) == side for o in others)
    return "candidate support" if same else "not separated from a rival"


RELEASE = {"meta": "20cab75f0109f846555cb395f4b485fba70c33d3c006b492fc3dbdea8888546e",
           "FirstLayer": "a089d62fe7b4a8b0a4cd5081f0e1fd8172acc4ebd631152ec3c9ae8b96a95410",
           "SecondLayer": "36aca25b583850191b4a995bd16ba988e1b52f4124b09e1c0fdc126159cc1113"}


def require_release(meta, folder):
    """Refuse anything but the metadata and 2 x 30 tables of the pinned Zenodo release."""
    found = {"meta": hashlib.sha256(Path(meta).read_bytes()).hexdigest()}
    for layer in ("FirstLayer", "SecondLayer"):
        digest = hashlib.sha256()
        for path in sorted(p for p in Path(folder).rglob("*") if p.is_file() and p.parent.name == layer):
            digest.update(path.name.encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest())
        found[layer] = digest.hexdigest()
    if found != RELEASE:
        raise ValueError("metadata or annotations differ from Zenodo 10.5281/zenodo.23806945")


def load(meta, folder, wanted, layer="SecondLayer"):
    """Per dog, sessions of (dog sounds, human intervals) for the wanted recording dates."""
    with open(meta, encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter=";"))
    dates = sorted({r["Recording_date"] for r in rows})
    random.Random(SEED).shuffle(dates)
    dates = dates[:4] if wanted == "explore" else dates[4:]
    dogs = {}
    for r in (r for r in rows if r["Recording_date"] in dates):
        stem = Path(r["Audio_file"]).stem
        path, = (p for p in Path(folder).rglob(f"{stem}.*") if p.parent.name == layer)
        with open(path, encoding="utf-8-sig", newline="") as stream:
            table = [{k: v.strip() for k, v in t.items()}
                     for t in csv.DictReader(stream, delimiter="\t")]
        if layer == "SecondLayer":
            sounds = [(float(t["tmin"]), float(t["tmax"]), t["text"]) for t in table]
        else:
            sounds = [(float(t["Begin Time (s)"]), float(t["End Time (s)"]),
                       LETTER.get(t["Annotation"], "other")) for t in table]
        dogs.setdefault(r["ID_dog"], []).append((
            sorted((s, e, k if k in TYPES else "other") for s, e, k in sounds if k != "Human"),
            [(s, e) for s, e, k in sounds if k == "Human"]))
    return sorted(dogs.values(), key=lambda d: -sum(len(events) for events, _ in d))


def audit(dogs):
    """Counts only: no ratio is related to any next sound here."""
    rows = [[p for j, (events, _) in enumerate(d) for p in points(events, j)] for d in dogs]
    return [{"id": f"X{i}", "sessions": len(d), "dog_sounds": sum(len(e) for e, _ in d),
             "decision_points": len(r), "switches": sum(s for _, s, _ in r),
             "information": round(concordance(r)[1], 1)} for i, (d, r) in enumerate(zip(dogs, rows), 1)]


def score(meta, folder):
    dogs = load(meta, folder, "reserved")
    each, primary = compare(dogs)
    others = checks(dogs)
    return {"verdict_before_holm": verdict(primary, others.values()), "primary": primary,
            "per_dog": {k: {"auc": round(0.5 + v, 3), "information": round(n, 1)}
                        for k, (v, n) in each.items()},
            "dogs_without_enough_information": len(dogs) - len(each),
            "secondary": {**others, "S4_first_annotation_layer":
                          compare(load(meta, folder, "reserved", "FirstLayer"))[1]}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("meta")
    parser.add_argument("annotations")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--audit", action="store_true")
    mode.add_argument("--score", action="store_true")
    args = parser.parse_args()
    require_release(args.meta, args.annotations)
    print(json.dumps(score(args.meta, args.annotations) if args.score
                     else audit(load(args.meta, args.annotations, "explore")), indent=1))
