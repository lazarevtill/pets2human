"""Does quiet residual audio inside denoised DogSpeak clips predict breed on unheard dogs?
Plan: research/runs/2026-12-22-t6-residual-frames.md

    python -m experiments.t6_residual_frames DIR           # frozen frame rule and eligibility counts, no model
    python -m experiments.t6_residual_frames --score DIR   # the frozen comparison, run once

DIR is T-6's DogSpeak folder (metadata.csv and clips/), outside Git. Output is aggregate only.
"""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from multiprocessing import Pool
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


def eligible(rows, gate, cap=MAX_CLIPS):
    """First cap clips with MIN_QUIET quiet frames, for dogs with at least MIN_CLIPS such clips. Returns
    (breed, sex, dog, quiet frames, loud frames, median quiet dB below peak, samples, quiet, loud) per clip."""
    by_dog = defaultdict(list)
    for breed, sex, dog, x in rows:
        level = frame_levels(x)
        quiet, loud = masks(level, gate)
        if quiet.sum() >= MIN_QUIET:
            by_dog[dog].append((breed, sex, dog, int(quiet.sum()), int(loud.sum()),
                                float(level.max() - np.median(level[quiet])), x, quiet, loud))
    return [c for clips in by_dog.values() if len(clips) >= MIN_CLIPS for c in clips[:cap]]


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


def cepstra(x):
    """T-6's per-frame 20 mel cepstra: its features() before the mean and SD, copied to leave T-6 unchanged."""
    frames = (x - x.mean())[np.arange(0, len(x) - 399, 160)[:, None] + np.arange(400)]
    power = np.abs(np.fft.rfft(frames * np.hanning(400), 512)) ** 2
    mel = np.linspace(*(2595 * np.log10(1 + np.array([100, 7600]) / 700)), 42)
    edge = 700 * (10 ** (mel / 2595) - 1)
    freq = np.arange(257)[:, None] * t6.RATE / 512
    bank = np.clip(np.minimum((freq - edge[:-2]) / np.diff(edge)[:-1],
                              (edge[2:] - freq) / np.diff(edge)[1:]), 0, None)
    dct = np.cos(np.pi * np.arange(20)[:, None] * (2 * np.arange(40) + 1) / 80)
    return np.log(power @ bank + 1) @ dct.T


def arm_features(kept):
    """Clip x arm x 40: mean and SD of the cepstra over the quiet frames (Q) and the loud frames (L)."""
    return np.array([[np.r_[c[m].mean(0), c[m].std(0)] for m in frames]
                     for c, frames in ((cepstra(k[6]), k[7:9]) for k in kept)])


def held_out(x, y, dog, fold, dogs, classes):
    """Per-dog confusion counts (dog, truth, guess) from five dog-held-out folds, as in T-6."""
    guess = np.empty(len(y), int)
    for f in range(t6.FOLDS):
        model = t6.make_pipeline(t6.StandardScaler(),
                                 t6.LogisticRegression(class_weight="balanced", max_iter=5000))
        guess[fold == f] = model.fit(x[fold != f], y[fold != f]).predict(x[fold == f])
    counts = np.zeros((dogs, classes, classes), int)
    np.add.at(counts, (dog, y, guess), 1)
    return counts


def draws(feats, label, sex, dog, seeds, classes):
    """Counts for both arms on the same T-6 dog folds: draw, arm, dog, truth, guess."""
    return np.array([[held_out(feats[:, a], label[dog], dog, fold, len(label), classes) for a in range(2)]
                     for fold in (t6.dog_folds(label * (sex.max() + 1) + sex, np.random.default_rng(s))[dog]
                                  for s in seeds)])


def _null(task):
    """Breed shuffled between whole dogs of the same sex, then folds redrawn and both arms refitted."""
    feats, label, sex, dog, seed, classes = task
    first, *rest = seed.spawn(1 + t6.DRAWS)
    fake = t6.shuffled(label, sex, np.random.default_rng(first))
    return t6.macro_f1(draws(feats, fake, sex, dog, rest, classes).sum(2)).mean(0)


def verdict(q_p, l_p, share, interval):
    """The frozen rule, with the guard that a share means nothing unless L beats its shuffles."""
    if l_p >= 0.05:
        return "inconclusive"
    if q_p >= 0.05 and interval[1] < 0.25:
        return "contradicted"
    if q_p < 0.05 and share >= 0.5 and interval[0] > 0.25:
        return "supported within scope"
    return "inconclusive"


def compare(pool, kept, breeds, permutations=200):
    dogs = list(dict.fromkeys(c[2] for c in kept))
    first = {c[2]: c for c in kept}
    label = np.array([breeds.index(first[d][0]) for d in dogs])
    sex = np.array([("female", "male").index(first[d][1]) for d in dogs])
    dog = np.array([dogs.index(c[2]) for c in kept])
    feats, classes = arm_features(kept), len(breeds)
    seeds = range(t6.SEED, t6.SEED + t6.DRAWS)
    counts = np.concatenate(pool.starmap(draws, [(feats, label, sex, dog, [s], classes) for s in seeds], 1))
    scores = t6.macro_f1(counts.sum(2))  # draw, arm
    rng = np.random.default_rng(t6.SEED)
    times = np.zeros((10000, len(label)), int)  # how often each dog is drawn, within its breed
    for c in np.unique(label):
        members = np.flatnonzero(label == c)
        times[:, members] = rng.multinomial(len(members), np.full(len(members), 1 / len(members)), 10000)
    boot = t6.macro_f1(np.einsum("bd,sadtg->bsatg", times, counts, optimize=True)).mean(1)  # resample, arm
    tasks = [(feats, label, sex, dog, s, classes) for s in np.random.SeedSequence(t6.SEED).spawn(permutations)]
    null = np.array(pool.map(_null, tasks, 1))  # shuffle, arm
    chance, mean = null.mean(0), scores.mean(0)
    p = (1 + (null >= mean).sum(0)) / (1 + permutations)
    share = (mean[0] - chance[0]) / (mean[1] - chance[1])
    interval = np.percentile((boot[:, 0] - chance[0]) / (boot[:, 1] - chance[1]), [2.5, 97.5])
    pooled = counts.sum(2)  # draw, arm, truth, guess

    def arm(i):
        hit = np.diagonal(pooled[:, i], axis1=-2, axis2=-1)
        f1 = (2 * hit / np.maximum(pooled[:, i].sum(-1) + pooled[:, i].sum(-2), 1)).mean(0)
        return {"macro_f1": round(float(mean[i]), 4), "ci95": t6.rounded(np.percentile(boot[:, i], [2.5, 97.5])),
                "fold_draw_min_max": t6.rounded((scores[:, i].min(), scores[:, i].max())),
                "shuffled_label_mean": round(float(chance[i]), 4),
                "shuffled_label_range95": t6.rounded(np.percentile(null[:, i], [2.5, 97.5])),
                "p": round(float(p[i]), 4), "per_class_f1": dict(zip(breeds, t6.rounded(f1))),
                "mean_confusion_actual_rows_predicted_columns": pooled[:, i].mean(0).round(1).tolist()}
    return {"dogs": len(dogs), "clips": len(kept), "quiet_Q": arm(0), "loud_L": arm(1),
            "quiet_share": round(float(share), 4), "quiet_share_ci95": t6.rounded(interval),
            "rule_if_applied": verdict(p[0], p[1], share, interval)}


def run(folder, score=False):
    rows = candidates(folder)
    breeds = sorted({r[0] for r in rows})
    out = {"candidates_usable": len(rows), "candidate_dogs": len({r[2] for r in rows})}
    for key, gate in GATES.items():
        out[key] = {**describe(eligible(rows, gate), breeds),
                    "eligible_clips_before_cap": len(eligible(rows, gate, None))}
    if score and out["primary_gate_30_db"]["stop_rule_passed"]:
        with Pool(2) as pool:  # the plan allows at most 2 worker processes
            for key, gate in GATES.items():  # the -40 dB arm fails the stop rule: exploratory, no rule
                out[key]["scores"] = compare(pool, eligible(rows, gate), breeds)
        out["verdict"] = out["primary_gate_30_db"]["scores"]["rule_if_applied"]
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--score", action="store_true", help="fit and score the frozen comparison once")
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/dogspeak_requirements.txt first\n")
    print(json.dumps(run(args.folder, args.score), indent=1))


if __name__ == "__main__":
    main()
