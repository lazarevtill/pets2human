"""T-6 blind replay: rebuild DogSpeak's split inflation from T-6's frozen plan alone.

Written from the plan and Amendment 1 of research/runs/2026-12-21-dogspeak-split-inflation.md
only; it does not import or read the T-6 harness. Every rule here is frozen in
research/runs/2026-12-22-t6-blind-replay.md. Reads private clips; writes counts only.

Scoring (model fitting, the two arms and the shuffled-label control) is not in this file:
the project's training guard refused it on 2026-12-22, and it is added only after that is
cleared. What runs now are the plan's steps without a model: checksums, eligibility and the
clip draw, plus the synthetic-tested pieces the scoring will use (features, folds, macro-F1,
dog resamples, permutation, decision rules).

    python -I experiments/t6_blind_replay.py DOGSPEAK_DIR OUT.json
"""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

import numpy as np
from scipy import fft, signal
from scipy.io import wavfile

SEED = 20261221
DRAWS = tuple(range(SEED, SEED + 20))
FOLDS, PER_DOG, RESAMPLES = 5, 20, 10_000
PERMUTATIONS = 100  # cut from 200 before running: projected CPU above 15 min (run record, Budget)
SR, FRAME, HOP, NFFT, BANDS, COEFS = 16000, 400, 160, 512, 40, 20
METADATA_SHA256 = "558bcba08d3fd4f21a89a1e7e8be2937637a5826cf59b37886c914453bb6ef05"
# Eligibility as stated in T-6's frozen plan: (female, male) dogs per breed.
PLAN_CELLS = {"chihuahua": (9, 11), "german shepherd": (9, 17), "husky": (16, 8),
              "pitbull": (13, 12), "shiba inu": (14, 17)}
# T-6's published headline, given in the task text; used only after scoring.
PUBLISHED = {"verdict": "supported", "random": 0.499, "held_out": 0.431, "gap": 0.068,
             "gap_interval": [0.056, 0.082], "held_out_p": 0.005, "kept": 0.33}


def mel_filterbank():
    mel = lambda f: 2595 * np.log10(1 + f / 700)
    edges = 700 * (10 ** (np.linspace(mel(100), mel(7600), BANDS + 2) / 2595) - 1)
    f = np.arange(NFFT // 2 + 1) * SR / NFFT
    lo, mid, hi = edges[:-2, None], edges[1:-1, None], edges[2:, None]
    return np.clip(np.minimum((f - lo) / (mid - lo), (hi - f) / (hi - mid)), 0, None)


MEL = mel_filterbank()
WINDOW = signal.windows.hann(FRAME, sym=False)


def features(x):
    """41 values: mean and SD over frames of 20 log-mel cepstra, plus log duration."""
    x = np.asarray(x, float)
    x = x - x.mean()
    n = 1 + (len(x) - FRAME) // HOP
    frames = x[np.arange(FRAME)[None, :] + HOP * np.arange(n)[:, None]] * WINDOW
    power = np.abs(np.fft.rfft(frames, NFFT)) ** 2
    cep = fft.dct(np.log(power @ MEL.T + 1), type=2, norm="ortho")[:, :COEFS]
    return np.concatenate([cep.mean(0), cep.std(0), [np.log(len(x) / SR)]])


def admit(root):
    """Verify checksums, apply the usable-clip rules and draw 20 clips per eligible dog.

    Returns the drawn sample arrays, dog index per clip, breed index and sex per dog,
    the sorted breed names and counts. Nothing identifying leaves this function.
    """
    root = Path(root)
    if hashlib.sha256((root / "metadata.csv").read_bytes()).hexdigest() != METADATA_SHA256:
        raise ValueError("metadata.csv is not the pinned revision")
    with open(root / "metadata.csv", newline="") as fh:
        meta = {r["filename"]: r for r in csv.DictReader(fh)}
    with open(root / "files.csv", newline="") as fh:
        published = {row[0]: row[1] for row in csv.reader(fh)}
    names = sorted(p.name for p in (root / "clips").iterdir() if p.suffix == ".wav")
    reads, digest_count = {}, {}
    for name in names:
        raw = (root / "clips" / name).read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if published.get(name) != digest:
            raise ValueError("a clip does not match the release's SHA-256 list")
        rate, x = wavfile.read(io.BytesIO(raw))
        if rate != SR or x.ndim != 1:
            raise ValueError("expected 16 kHz mono clips")
        reads[name] = (digest, x)
        digest_count[digest] = digest_count.get(digest, 0) + 1
    excluded = {"short": 0, "silent": 0, "byte_identical": 0}
    usable = {}
    for name in names:
        digest, x = reads[name]
        reason = ("short" if len(x) < 0.2 * SR else "silent" if np.all(x == x[0])
                  else "byte_identical" if digest_count[digest] > 1 else None)
        if reason:
            excluded[reason] += 1
        else:
            usable.setdefault(meta[name]["dog_id"], []).append(name)
    first = {meta[n]["dog_id"]: meta[n] for n in names}
    dogs = [d for d in sorted(first) if len(usable.get(d, [])) >= PER_DOG]
    breeds = sorted({first[d]["breed"] for d in first})
    rng = np.random.default_rng(SEED)
    clips, dog = [], []
    for i, d in enumerate(dogs):
        pool = sorted(usable[d])
        for j in rng.choice(len(pool), PER_DOG, replace=False):
            clips.append(reads[pool[j]][1])
            dog.append(i)
    counts = {"candidates": len(names), "checksums_verified": len(names), "candidate_dogs": len(first),
              "excluded_clips": excluded, "dogs": len(dogs), "clips": len(clips)}
    return (clips, np.array(dog), np.array([breeds.index(first[d]["breed"]) for d in dogs]),
            np.array([first[d]["sex"] for d in dogs]), breeds, counts)


def random_folds(dog, rng):
    """Each dog's clips dealt in random order, equally over the folds."""
    fold = np.empty(len(dog), int)
    for d in np.unique(dog):
        idx = np.flatnonzero(dog == d)
        fold[idx[rng.permutation(len(idx))]] = np.arange(len(idx)) % FOLDS
    return fold


def held_out_folds(breed, sex, rng):
    """Fold per dog: shuffle within sorted breed x sex cells, deal round-robin across cells."""
    fold, c = np.empty(len(breed), int), 0
    for cell in sorted(set(zip(breed.tolist(), sex.tolist()))):
        for d in rng.permutation(np.flatnonzero((breed == cell[0]) & (sex == cell[1]))):
            fold[d], c = c % FOLDS, c + 1
    return fold


def confusion(counts, breed, weights=None, k=5):
    """Confusion matrices from per-dog prediction counts (..., dogs, k), optionally dog weights (r, dogs)."""
    if weights is None:
        return np.stack([counts[..., breed == c, :].sum(-2) for c in range(k)], -2)
    return np.stack([np.einsum("rd,...dj->r...j", weights[:, breed == c], counts[..., breed == c, :])
                     for c in range(k)], -2)


def macro_f1(conf):
    tp = np.diagonal(conf, axis1=-2, axis2=-1)
    denom = conf.sum(-1) + conf.sum(-2)
    return np.divide(2 * tp, denom, out=np.zeros_like(tp, dtype=float), where=denom > 0).mean(-1)


def dog_resamples(breed, rng, n=RESAMPLES):
    """Dog weights (n, dogs): dogs drawn with replacement within breed."""
    w = np.zeros((n, len(breed)))
    for c in np.unique(breed):
        idx = np.flatnonzero(breed == c)
        w[:, idx] = rng.multinomial(len(idx), np.full(len(idx), 1 / len(idx)), size=n)
    return w


def permute_within_sex(breed, sex, rng):
    out = breed.copy()
    for s in sorted(set(sex.tolist())):
        idx = np.flatnonzero(sex == s)
        out[idx] = breed[rng.permutation(idx)]
    return out


def t6_verdict(gap, interval, draw_gaps):
    """T-6's Amendment 1 rule."""
    if interval[0] > 0 and gap >= 0.05 and min(draw_gaps) > 0:
        return "supported"
    return "contradicted" if interval[1] < 0.05 else "inconclusive"


def agreement(verdict, random, held, gap, interval, draw_gaps, p, published=PUBLISHED):
    """This run's frozen agreement rule."""
    if gap < 0.05 or interval[0] <= 0 or min(draw_gaps) <= 0 or p >= 0.05:
        return "not reproduced"
    if (verdict == published["verdict"] and abs(random - published["random"]) <= 0.02
            and abs(held - published["held_out"]) <= 0.02 and abs(gap - published["gap"]) <= 0.015):
        return "reproduced"
    return "verdict reproduced, numerical discrepancy"


def eligibility(root):
    """Plan steps 1 and 2 only: checksums, usable clips and the draw. Counts, no model."""
    clips, dog, breed, sex, breeds, counts = admit(root)
    cells = {b: [int(np.sum((breed == i) & (sex == s))) for s in ("female", "male")] for i, b in enumerate(breeds)}
    return {
        "run": "T-6 blind replay, eligibility only; scoring blocked by the training guard, nothing fitted or scored",
        "source": "S01 DogSpeak, revision 34c9047dcff6744700ce772d6acb313884ba8b14, CC BY-NC-SA 4.0",
        "counts": counts,
        "dogs_by_breed_female_male": cells,
        "plan_dogs_by_breed_female_male": {b: list(v) for b, v in PLAN_CELLS.items()},
        "matches_plan": counts["dogs"] == 126 and counts["clips"] == 2520
                        and all(cells.get(b) == list(v) for b, v in PLAN_CELLS.items()),
        "features_per_clip": len(features(clips[0])) if clips else 0,
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("dogspeak", help="folder with metadata.csv, files.csv and clips/")
    ap.add_argument("out", help="aggregate JSON output")
    a = ap.parse_args()
    result = eligibility(a.dogspeak)
    Path(a.out).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
