"""Does quiet residual audio inside denoised DogSpeak clips predict breed on unheard dogs?
Plan: research/runs/2026-12-22-t6-residual-frames.md

    python -m experiments.t6_residual_frames DIR   # frozen frame rule and eligibility counts, no model

DIR is T-6's DogSpeak folder (metadata.csv and clips/), outside Git. Output is aggregate only.
The scoring step is not written: the training guard refused it (see the run record's blocker).
"""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from experiments import dogspeak_split_audit as t6

np = t6.np  # None without experiments/dogspeak_requirements.txt
GAP, NEAR, LOUD = 5, 20, 10  # frame steps from the near-peak frames; dB below the peak
MIN_QUIET, MIN_CLIPS, MAX_CLIPS, MIN_DOGS, MIN_PER_BREED = 10, 8, 12, 60, 8
GATES = {"primary_gate_30_db": 30, "sensitivity_gate_40_db": 40}


def frame_levels(x):
    """dB RMS of T-6's 25 ms frames every 10 ms, unwindowed, after removing the clip mean."""
    frames = (x - x.mean())[np.arange(0, len(x) - 399, 160)[:, None] + np.arange(400)]
    with np.errstate(divide="ignore"):
        return 10 * np.log10((frames ** 2).mean(1))


def masks(level, gate):
    """Quiet: gate dB below the peak and GAP frames from any frame within NEAR dB of it. Loud: within LOUD."""
    peak = level.max()
    near = np.flatnonzero(level >= peak - NEAR)
    gap = np.abs(np.arange(len(level))[:, None] - near).min(1)
    return (level <= peak - gate) & (gap >= GAP), level >= peak - LOUD


def candidates(folder):
    """T-6's digest-checked sample, usable clips only, in its seeded order: (breed, sex, dog, samples)."""
    chosen = t6.sample(t6.metadata(folder))
    names = [r["filename"] for rows in chosen.values() for r in rows]
    clips = folder / "clips"
    t6.require_digest(((n, hashlib.sha256((clips / n).read_bytes()).hexdigest()) for n in names),
                      t6.CANDIDATES_SHA256)
    pcm = {n: t6.read(clips / n) for n in names}
    repeats = Counter(pcm.values())
    return [(r["breed"], r["sex"], dog, np.frombuffer(x, "<i2").astype(float))
            for dog, rows in chosen.items() for r in rows
            if len(x := pcm[r["filename"]]) >= 2 * t6.MIN_SECONDS * t6.RATE and any(x) and repeats[x] == 1]


def eligible(rows, gate):
    """First MAX_CLIPS clips with MIN_QUIET quiet frames, for dogs with at least MIN_CLIPS such clips.
    Returns (breed, sex, dog, quiet frames, loud frames, median quiet dB below peak) per kept clip."""
    by_dog = defaultdict(list)
    for breed, sex, dog, x in rows:
        level = frame_levels(x)
        quiet, loud = masks(level, gate)
        if quiet.sum() >= MIN_QUIET:
            by_dog[dog].append((breed, sex, dog, int(quiet.sum()), int(loud.sum()),
                                float(level.max() - np.median(level[quiet]))))
    return [c for clips in by_dog.values() if len(clips) >= MIN_CLIPS for c in clips[:MAX_CLIPS]]


def describe(kept, breeds):
    """Counts and the plan's stop rule: at least MIN_DOGS dogs and MIN_PER_BREED dogs in every breed."""
    dogs = {c[2]: c[:2] for c in kept}
    per_breed, cells = Counter(b for b, _ in dogs.values()), Counter(dogs.values())
    median = (lambda i: round(float(np.median([c[i] for c in kept])), 1)) if kept else (lambda i: None)
    return {"dogs": len(dogs), "clips": len(kept),
            "stop_rule_passed": len(dogs) >= MIN_DOGS and min(per_breed[b] for b in breeds) >= MIN_PER_BREED,
            "dogs_female_male_by_breed": {b: [cells[b, "female"], cells[b, "male"]] for b in breeds},
            "median_quiet_frames_per_clip": median(3), "median_loud_frames_per_clip": median(4),
            "median_quiet_db_below_peak": median(5)}


def run(folder):
    rows = candidates(folder)
    breeds = sorted({r[0] for r in rows})
    return {"candidates_usable": len(rows), "candidate_dogs": len({r[2] for r in rows}),
            **{key: describe(eligible(rows, gate), breeds) for key, gate in GATES.items()}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/dogspeak_requirements.txt first\n")
    print(json.dumps(run(args.folder), indent=1))
