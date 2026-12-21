"""B01: after a human vocalization ends, does a silent dog start a sound sooner or later than at
nearby moments of the same play session? Plan:
research/runs/2026-12-21-b01-vocal-contingency.md

    python -m experiments.b01_vocal_contingency DATA_DIR --part explored|reserved [--support]

DATA_DIR holds the published metadata table and annotation tables, kept outside Git. --support
counts usable human sounds and stops before any response is looked up. The printed JSON is
aggregate only: dogs are numbered by event count and no source name appears.
"""

import argparse
import csv
import hashlib
import json
import os
import random
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_name, "1")
try:
    import numpy as np
except ImportError:  # the offline CI has no third-party packages; allocation and merging still run
    np = None

SEED = 20261221
GAP = 0.5  # s: one partner's sounds closer than this are one bout
QUIET = 1.0  # s: the dog must be silent from this long before the voice starts
DEAD, END = 0.2, 2.0  # s after the voice ends: a response starts in (DEAD, END]
NEAR, FAR, STEP = 4.0, 10.0, 0.25  # s: the human track is shifted by +-NEAR..FAR


def allocate(dates):
    """Recording dates shared with D01: two development, two validation, the rest reserved."""
    order = sorted(set(dates))
    random.Random(SEED).shuffle(order)
    return {d: "explored" if i < 4 else "reserved" for i, d in enumerate(order)}


def bouts(events):
    """Merge (start, end) events less than GAP apart."""
    out = []
    for start, end in sorted(events):
        if out and start - out[-1][1] < GAP:
            out[-1][1] = max(out[-1][1], end)
        else:
            out.append([start, end])
    return out


def verdict(adjusted_p, interval):
    """adjusted_p is the Holm-adjusted p over the program's five primary tests."""
    if adjusted_p < 0.05:
        low, high = interval
        if low is not None and low > 1:
            return "supported within scope: dog starts sooner"
        if high is not None and high < 1:
            return "supported within scope: dog starts later"
        return "inconclusive"
    if None not in interval and interval[0] > 0.8 and interval[1] < 1.25:
        return "contradicted: interval inside the 0.8 to 1.25 margin"
    return "inconclusive"


RELEASE = {"meta": "20cab75f0109f846555cb395f4b485fba70c33d3c006b492fc3dbdea8888546e",
           "FirstLayer": "a089d62fe7b4a8b0a4cd5081f0e1fd8172acc4ebd631152ec3c9ae8b96a95410",
           "SecondLayer": "36aca25b583850191b4a995bd16ba988e1b52f4124b09e1c0fdc126159cc1113"}


def require_release(folder):
    """Refuse anything but the metadata and 2 x 30 tables of the pinned Zenodo release."""
    folder = Path(folder)
    metas = list(folder.rglob("meta.csv"))
    found = {"meta": hashlib.sha256(metas[0].read_bytes()).hexdigest() if len(metas) == 1 else None}
    for layer in ("FirstLayer", "SecondLayer"):
        digest = hashlib.sha256()
        for path in sorted(p for p in folder.rglob("*") if p.is_file() and p.parent.name == layer):
            digest.update(path.name.encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest())
        found[layer] = digest.hexdigest()
    if found != RELEASE:
        raise ValueError("metadata or annotations differ from Zenodo 10.5281/zenodo.23806945")


def load(folder, part, layer="SecondLayer"):
    """Return {dog: [(human bouts, dog bouts, seconds)]} for one part of the allocation."""
    folder, dogs = Path(folder), {}
    with open(next(folder.rglob("meta.csv")), encoding="utf-8-sig", newline="") as stream:
        meta = list(csv.DictReader(stream, delimiter=";"))
    parts = allocate(m["Recording_date"] for m in meta)
    files = {p.name.split(".")[0]: p for p in folder.rglob(f"{layer}/*") if p.is_file()}
    for m in meta:
        if parts[m["Recording_date"]] != part:
            continue
        with open(files[m["Audio_file"][:-4]], encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream, delimiter="\t"))
        if layer == "SecondLayer":
            rows = [("human" if r["text"].strip() == "Human" else
                     "other" if r["text"].strip() in ("Sneeze", "Shake") else r["tier"],
                     (float(r["tmin"]), float(r["tmax"]))) for r in rows]
        else:
            rows = [({"L": "human", "J": "other", "K": "other"}.get(r["Annotation"].strip(), "calls"),
                     (float(r["Begin Time (s)"]), float(r["End Time (s)"]))) for r in rows]
        human, dog = [bouts(span for who, span in rows if who == w) for w in ("human", "calls")]
        dogs.setdefault(m["ID_dog"], []).append((human, dog, float(m["Total_duration-s"])))
    return dogs


def eligible_cues(human, dog, seconds, shift, quiet=QUIET):
    """Select cue offsets using only session limits and silence through the dead time.

    Inputs are two-column bout arrays. The second result counts dog starts through
    each cutoff, so scoring can find the next onset without repeating this search.
    """
    start, end = [(human[:, i, None] + shift).ravel() for i in (0, 1)]
    done = np.searchsorted(dog[:, 0], end + DEAD, side="right")
    last_end = np.r_[-np.inf, dog[:, 1]][done]
    ok = (start >= quiet) & (end + END <= seconds) & (last_end <= start - quiet)
    return end[ok], done[ok]


def cue_count(human, dog, seconds):
    """Count unshifted cues without looking up responses or building a baseline."""
    human, dog = [np.asarray(b, float).reshape(-1, 2) for b in (human, dog)]
    return len(eligible_cues(human, dog, seconds, 0.0)[0])


def look(human, dog, seconds, shift, quiet=QUIET, voice_free=True):
    """Dog onsets and dog-silent seconds after each human bout moved by each shift.

    A moved bout counts only if the dog was silent from `quiet` before it to DEAD after it, by the
    same rule for shift 0. Time under a real voice (and DEAD after it) adds no onset and no
    exposure, because a voice can hide a dog sound.
    """
    human, dog = [np.array(b, float).reshape(-1, 2) for b in (human, dog)]
    end, done = eligible_cues(human, dog, seconds, shift, quiet)
    onset, voice = np.r_[dog[:, 0], np.inf][done], human + [0, DEAD]
    knots = np.r_[0, voice.ravel(), 1e6]
    free = np.diff(knots) * (np.arange(len(knots) - 1) % 2 == 0) if voice_free else np.diff(knots)
    clock = lambda t: np.interp(t, knots, np.r_[0, np.cumsum(free)])
    audible = onset >= np.r_[-np.inf, voice[:, 1]][np.searchsorted(voice[:, 0], onset, side="right")]
    hit = (onset <= end + END) & (audible | (not voice_free))
    return hit.sum(), (clock(np.minimum(onset, end + END)) - clock(end + DEAD)).sum(), len(end)


def table(dogs, **options):
    """Per dog, summed over sessions: onsets and seconds at the cues and at the shifts, cues."""
    move, rows = np.arange(NEAR, FAR + STEP / 2, STEP), []
    for sessions in dogs:
        real = sum(np.array(look(*s, np.zeros(1), **options), float) for s in sessions)
        near = sum(np.array(look(*s, np.r_[-move, move], **options), float) for s in sessions)
        rows.append([*real[:2], *near[:2], real[2]])
    return np.array(rows)


def flip_test(rows, limit=16):
    """Mantel-Haenszel rate ratio; sign flips of each dog's term; interval by test inversion."""
    onsets, time, near_onsets, near_time = rows[rows[:, 3] > 0][:, :4].T
    whole = near_time + time
    o, e = onsets * near_time / whole, near_onsets * time / whole
    keep = (o != 0) | (e != 0)
    o, e = o[keep], e[keep]
    if len(o) < 2 or e.sum() <= 0:
        return {"dogs": len(o), "ratio": None, "ci95": [None, None], "p": 1.0}
    if len(o) <= limit:  # every assignment; the last sign is fixed because the test is symmetric
        signs = 1 - 2 * (np.arange(2 ** (len(o) - 1))[:, None] >> np.arange(len(o)) & 1)
    else:
        signs = np.random.default_rng(SEED).choice([-1, 1], (4000, len(o)))
        signs[0] = 1
    p = lambda k: (np.abs((signs @ o)[:, None] - (signs @ e)[:, None] * k)
                   >= np.abs(o.sum() - k * e.sum()) - 1e-9).mean(0)
    ratio = o.sum() / e.sum()
    grid = np.sort(np.r_[np.geomspace(0.05, 20, 800), ratio])
    inside = p(grid) > 0.05  # an interval that reaches the end of the grid is reported as open
    ends = [None if inside[i] else round(float(grid[inside][i]), 3) for i in (0, -1)]
    return {"dogs": len(o), "ratio": round(float(ratio), 3), "ci95": ends,
            "p": round(float(p(np.ones(1))[0]), 5)}


def report(rows):
    return {**flip_test(rows), "cues": int(rows[:, 4].sum()), "onsets": int(rows[:, 0].sum())}


def run(folder, part, support=False):
    dogs = load(folder, part)
    order = sorted(dogs, key=lambda k: -sum(len(h) + len(d) for h, d, _ in dogs[k]))
    data = [dogs[k] for k in order]
    cues = np.array([sum(cue_count(*session) for session in sessions) for sessions in data])
    out = {"part": part, "dogs": len(data), "sessions": sum(map(len, data)),
           "human_bouts": sum(len(h) for d in data for h, _, _ in d), "usable_cues": int(cues.sum()),
           "usable_cues_per_dog": {f"D{i + 1:02d}": int(c) for i, c in enumerate(cues)}}
    if support:
        return out
    primary = table(data)
    first = load(folder, part, "FirstLayer")
    return {**out, "primary": report(primary),
            "per_dog_onsets_and_expected": {
                f"D{i + 1:02d}": [int(r[0]), round(float(r[2] * r[1] / r[3]), 2) if r[3] else None]
                for i, r in enumerate(primary)},
            "secondary": {"without_dog_with_most_cues": report(np.delete(primary, cues.argmax(), 0)),
                          "half_second_of_prior_silence": report(table(data, quiet=0.5)),
                          "time_under_voice_counted": report(table(data, voice_free=False)),
                          "first_layer_labels": report(table([first[k] for k in order]))}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--part", choices=("explored", "reserved"), required=True)
    parser.add_argument("--support", action="store_true", help="count usable cues, no outcomes")
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/b01_vocal_contingency_requirements.txt first\n")
    require_release(args.folder)
    print(json.dumps(run(args.folder, args.part, args.support), indent=1))
