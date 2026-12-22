"""Do recording descriptors alone recover breed on unheard DogSpeak dogs?
Plan: research/runs/2026-12-22-t6-recording-descriptors.md

    python -m experiments.t6_recording_descriptors DIR

DIR is T-6's folder (metadata.csv and clips/), kept outside Git. Clips, folds and classifier are
T-6's, called unchanged from experiments/dogspeak_split_audit.py. Output is aggregate only.
"""

import argparse
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

from experiments import dogspeak_split_audit as t6  # first: it limits BLAS threads before numpy loads

np = t6.np
FULL = 32768  # 16-bit full scale
FLOOR = 1 / FULL  # one quantization step keeps digital silence finite
SHUFFLES, NULL_DRAWS, RESAMPLES = 200, 5, 10000
T6_PUBLISHED = {"random_split": 0.499, "dog_held_out": 0.431}  # arm B must reproduce these
ARMS = ("A_descriptors", "B_cepstra", "C_descriptors_and_log_duration")


def descriptors(x):
    """RMS dBFS, peak dBFS, crest dB, share |x| >= 0.999, DC offset, peak minus 10th-percentile frame dB."""
    x = x / FULL
    frames = x[np.arange(0, len(x) - 399, 160)[:, None] + np.arange(400)]

    def db(power):
        return 10 * np.log10(np.maximum(power, FLOOR ** 2))
    rms, peak = db(np.mean(x ** 2)), db(np.abs(x).max() ** 2)
    quiet = np.percentile(db((frames ** 2).mean(1)), 10)
    return np.array([rms, peak, peak - rms, np.mean(np.abs(x) >= 0.999), x.mean(), peak - quiet])


def held_out(xs, label, other, seeds):
    """T-6's dog-held-out counts for each feature set: (set, draw, dog, truth, guess).

    T-6's arms() draws the dog folds first from each seed, so these are its held-out folds."""
    y, out = np.repeat(label, t6.CLIPS), []
    for seed in seeds:
        fold = np.repeat(t6.dog_folds(label * (other.max() + 1) + other, np.random.default_rng(seed)),
                         t6.CLIPS)
        out.append([t6.held_out_counts(x, y, fold) for x in xs])
    return np.array(out).swapaxes(0, 1)


def _null(task):
    """Held-out macro-F1 of each feature set for one whole-dog shuffle, averaged over its fold draws."""
    xs, label, other, seed = task
    first, *rest = seed.spawn(1 + NULL_DRAWS)  # T-6's scheme: the first draws of its own shuffles
    fake = t6.shuffled(label, other, np.random.default_rng(first))
    return t6.macro_f1(held_out(xs, fake, other, rest).sum(2)).mean(1)


def verdict(p, share_ci):
    if p < 0.05 and share_ci[0] >= 0.25:
        return "carries breed"
    if p >= 0.05 or share_ci[1] < 0.25:
        return "not shown"
    return "inconclusive"


def reproduces_t6(scores):
    """scores: (draw, split) macro-F1 of arm B, split 0 random and 1 dog held out."""
    found = dict(zip(T6_PUBLISHED, np.round(scores.mean(0), 3).tolist()))
    return found == T6_PUBLISHED, found


def resample_weights(label):
    """How often each dog is drawn in each resample, within its breed (T-6's scheme)."""
    rng, times = np.random.default_rng(t6.SEED), np.zeros((RESAMPLES, len(label)), int)
    for c in np.unique(label):
        dogs = np.flatnonzero(label == c)
        times[:, dogs] = rng.multinomial(len(dogs), np.full(len(dogs), 1 / len(dogs)), RESAMPLES)
    return times


def per_class_f1(counts):
    return 2 * np.diagonal(counts) / np.maximum(counts.sum(0) + counts.sum(1), 1)


def rounded(values):
    return [round(float(v), 4) for v in values]


def interval(values):
    return rounded(np.percentile(values, [2.5, 97.5]))


def score(folder):
    started = time.time()
    rows, dropped = t6.admit(folder)
    pcm = [np.frombuffer(r[4], "<i2").astype(float) for r in rows]
    cepstra = np.array([t6.features(x) for x in pcm])
    level = np.array([descriptors(x) for x in pcm])
    xs = {"A_descriptors": level, "B_cepstra": cepstra,
          "C_descriptors_and_log_duration": np.c_[level, cepstra[:, -1]]}
    names = [sorted({r[column] for r in rows}) for column in (0, 1)]
    breed, sex = (np.array([n.index(r[c]) for r in rows[::t6.CLIPS]]) for c, n in enumerate(names))
    seeds = range(t6.SEED, t6.SEED + t6.DRAWS)
    counts, scores = {}, {}
    with Pool(2) as pool:
        # B first, so a failed replay stops before any descriptor model is fitted
        for arm in ("B_cepstra", "A_descriptors", "C_descriptors_and_log_duration"):
            counts[arm] = np.concatenate(pool.starmap(t6.arms, [(xs[arm], breed, sex, [s]) for s in seeds], 1))
            scores[arm] = t6.macro_f1(counts[arm].sum(2))  # (draw, split)
            if arm == "B_cepstra":
                same, found = reproduces_t6(scores[arm])
                if not same:
                    raise ValueError(f"arm B does not reproduce T-6: {found}")
        tasks = [((xs["A_descriptors"], xs["C_descriptors_and_log_duration"]), breed, sex, s)
                 for s in np.random.SeedSequence(t6.SEED).spawn(SHUFFLES)]
        null = np.array(pool.map(_null, tasks, 1))  # (shuffle, [A, C])
    chance = float(null[:, 0].mean())
    times = resample_weights(breed)
    boot = {arm: t6.macro_f1(np.einsum("bd,fsdtg->bfstg", times, c, optimize=True)).mean(1)
            for arm, c in counts.items()}  # (resample, split)
    mean = {arm: s.mean(0) for arm, s in scores.items()}

    def share(arm):
        return {"value": round(float((mean[arm][1] - chance) / (mean["B_cepstra"][1] - chance)), 4),
                "ci95": interval((boot[arm][:, 1] - chance) / (boot["B_cepstra"][:, 1] - chance))}

    def p(column, arm):
        return round(float((1 + (null[:, column] >= mean[arm][1]).sum()) / (1 + SHUFFLES)), 4)

    out = {"dogs": len(breed), "clips": len(rows), "dropped_candidates": dropped, "breed_order": names[0],
           "arms": {}, "chance_mean_shuffled_A": round(chance, 4),
           "chance_range95_shuffled_A": interval(null[:, 0]),
           "chance_mean_shuffled_C": round(float(null[:, 1].mean()), 4),
           "chance_B_published_by_T6": 0.200}
    for arm in ARMS:
        held = np.sum(counts[arm][:, 1], (0, 1))  # summed over draws and dogs
        out["arms"][arm] = {
            "columns": xs[arm].shape[1],
            **{split: {"macro_f1": round(float(mean[arm][i]), 4), "ci95": interval(boot[arm][:, i]),
                       "fold_draw_min_max": rounded((scores[arm][:, i].min(), scores[arm][:, i].max()))}
               for i, split in enumerate(("random_split", "dog_held_out"))},
            "random_minus_held_out": round(float(mean[arm][0] - mean[arm][1]), 4),
            "dog_held_out_per_breed_f1": dict(zip(names[0], rounded(per_class_f1(held)))),
            "dog_held_out_mean_confusion_actual_rows_predicted_columns":
                (held / t6.DRAWS).round(1).tolist()}
    out["arms"]["A_descriptors"]["p"] = p(0, "A_descriptors")
    out["arms"]["C_descriptors_and_log_duration"]["p"] = p(1, "C_descriptors_and_log_duration")
    out["share_A"] = share("A_descriptors")
    out["share_C"] = share("C_descriptors_and_log_duration")
    out["B_minus_A"] = {"value": round(float(mean["B_cepstra"][1] - mean["A_descriptors"][1]), 4),
                        "ci95": interval(boot["B_cepstra"][:, 1] - boot["A_descriptors"][:, 1])}
    out["replay_B_equals_T6_published"] = True
    out["verdict"] = verdict(out["arms"]["A_descriptors"]["p"], out["share_A"]["ci95"])
    print(f"wall time {time.time() - started:.0f} s", file=sys.stderr)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/dogspeak_requirements.txt first\n")
    print(json.dumps(score(args.folder), indent=1))


if __name__ == "__main__":
    main()
