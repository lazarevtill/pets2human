"""Label-only pairing for the D01 relabel test: which reviewed dog sounds were relabelled?
Frozen plan: research/runs/2026-12-22-d01-relabel-intermediate.md

    python -I experiments/d01_relabel_pairs.py METADATA.csv ANNOTATIONS

Reads the two annotation layers only, never audio. Prints aggregate counts: no file name,
date, dog code or name appears.
"""

import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.play_pant_rhythm import require_release  # noqa: E402

FIRST = {"E": "Pant", "A": "Growl", "H": "Grunt"}  # every other non-L letter, blank included, is Other
REVIEWED = ("Pant", "Growl", "Grunt")
FLOOR = 0.05  # overlaps under 50 ms count as none


def pairs(reviewed, first):
    """One-to-one pairs (i, j) of reviewed and first-layer events maximizing total overlap."""
    if not reviewed or not first:
        return []
    r, f = np.array([e[:2] for e in reviewed]), np.array([e[:2] for e in first])
    overlap = np.minimum(r[:, 1:], f[:, 1]) - np.maximum(r[:, :1], f[:, 0])
    overlap[overlap < FLOOR] = 0
    rows, cols = linear_sum_assignment(overlap, maximize=True)
    return [(i, j) for i, j in zip(rows, cols) if overlap[i, j] > 0]


def table(folder, stem, layer):
    path, = (p for p in Path(folder).rglob(f"{stem}.*") if p.parent.name == layer)  # exactly one
    with open(path, encoding="utf-8-sig", newline="") as stream:
        return [{k: v.strip() for k, v in t.items()} for t in csv.DictReader(stream, delimiter="\t")]


def counts(meta, folder):
    with open(meta, encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter=";"))
    by_class, per_dog, day = Counter(), Counter(), {}
    n_reviewed = n_first = n_pairs = short = 0
    for row in rows:
        stem = Path(row["Audio_file"]).stem
        reviewed = [(float(t["tmin"]), float(t["tmax"]), t["text"] if t["text"] in REVIEWED else "Other")
                    for t in table(folder, stem, "SecondLayer") if t["text"] != "Human"]
        first = [(float(t["Begin Time (s)"]), float(t["End Time (s)"]), FIRST.get(t["Annotation"], "Other"))
                 for t in table(folder, stem, "FirstLayer") if t["Annotation"] != "L"]
        if day.setdefault(row["ID_dog"], row["Recording_date"]) != row["Recording_date"]:
            raise ValueError("a dog was recorded on two dates, so dates no longer group dogs")
        n_reviewed, n_first = n_reviewed + len(reviewed), n_first + len(first)
        for i, j in pairs(reviewed, first):
            kind = "relabelled" if reviewed[i][2] != first[j][2] else "agreed"
            by_class[reviewed[i][2], kind] += 1
            per_dog[row["ID_dog"]] += kind == "relabelled"
            n_pairs += 1
            short += reviewed[i][1] - reviewed[i][0] < 0.1
    qualifying = [d for d in day if per_dog[d] >= 5]
    return {"sessions": len(rows), "dogs": len(day), "dates": len(set(day.values())),
            "reviewed_dog_events": n_reviewed, "first_layer_dog_events": n_first, "pairs": n_pairs,
            "agreed_relabelled": {c: [by_class[c, "agreed"], by_class[c, "relabelled"]]
                                  for c in ("Pant", "Other", "Grunt", "Growl")},
            "relabelled_per_dog_sorted": sorted((per_dog[d] for d in day), reverse=True),
            "qualifying_dogs": len(qualifying), "qualifying_dates": len({day[d] for d in qualifying}),
            "paired_events_under_0.1_s": short}


if __name__ == "__main__":
    meta, folder = sys.argv[1:3]
    require_release(meta, folder)
    print(json.dumps(counts(meta, folder), indent=1))
