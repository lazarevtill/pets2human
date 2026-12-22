"""C01: with households held out, does a pitch-only meow arm beat the handles of the same clips?
Frozen plan: research/runs/2026-12-22-c01-pitch-only-arm.md

    python -m experiments.c01_pitch_arm WAV_DIR

WAV_DIR holds the CatMeows dataset.zip clips, kept outside Git. The printed JSON is aggregate only:
households are numbered by size as in C01 and no source identifier appears.
"""

import json
import sys
import wave
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

from experiments import c01_handle_control as c01
from experiments.cat_identity_one_household import track

np = c01.np
RUNS = Path(__file__).resolve().parents[1] / "research" / "runs"
PROCESSES = 2


def features(core):
    """Median and IQR of log2 F0 over voiced frames, mean of the last third minus the first third,
    log core duration and an unvoiced flag. Pitch is NaN when fewer than 3 frames are voiced."""
    f0, voiced = track(core)
    f0, duration = f0[voiced], np.log(len(core) / c01.RATE)
    if len(f0) < 3:
        return np.r_[np.nan, np.nan, np.nan, duration, 1.0], voiced.mean()
    third = max(len(f0) // 3, 1)
    low, mid, high = np.percentile(f0, [25, 50, 75])
    return np.r_[mid, high - low, f0[-third:].mean() - f0[:third].mean(), duration, 0.0], voiced.mean()


def read(path):
    """C01's handles features (its own reader and checks), then the pitch arm of C01's core."""
    handles = c01.read(path)["handles"]
    with wave.open(str(path)) as audio:
        x = np.frombuffer(audio.readframes(audio.getnframes()), "<i2").astype(float)
    return handles, *features(x[c01.HANDLE:-c01.HANDLE])


def remove_cat_means(x, cat):
    """Subtract each cat's mean; a missing value is left out of the mean and stays missing."""
    out = x.copy()
    for c in np.unique(cat):
        out[cat == c] -= np.nanmean(x[cat == c], 0)
    return out


def households(rows):
    """C01's numbering: by clip count, ties by brushing, food and isolation counts."""
    homes = {}
    for _, label, owner, _ in rows:
        homes.setdefault(owner, Counter())[label] += 1
    order = sorted(homes, key=lambda o: (-homes[o].total(), *(-homes[o][c] for c in c01.LABELS)))
    return np.array([order.index(r[2]) for r in rows])


def expected():
    """C01's published handles score, prior and per-cat-mean handles score."""
    first = json.loads((RUNS / "2026-12-21-c01-household-handle-control.json").read_text())
    centred = json.loads((RUNS / "2026-12-21-c01-cat-mean-removed.json").read_text())
    return {"handles": {k: first["primary"][k] for k in ("handles_macro_f1", "handles_ci95")},
            "prior": first["prior"]["reference"],
            "centred_handles": centred["each_cats_mean_removed"]["pooled"]["handles_macro_f1"]}


def pitch_named(summary):
    return {k.replace("vocal", "pitch"): v for k, v in summary.items()}


def run(folder, *, permutations=1000):
    rows, dropped = c01.admit(folder)
    return evaluate(folder, rows, dropped, permutations=permutations, check=expected())


def evaluate(folder, rows, dropped, *, permutations, check=None):
    y = np.array([c01.LABELS.index(r[1]) for r in rows])
    home, cat = households(rows), np.array([r[3][0] for r in rows])
    blocks = sorted({r[3] for r in rows})
    block = np.array([blocks.index(r[3]) for r in rows])
    handles, pitch, share = (np.array(v) for v in zip(*(read(Path(folder) / r[0]) for r in rows)))

    primary, tables, _ = c01.compare(pitch, handles, y, home)
    majority, guess = c01.priors(y, home, np.random.default_rng(c01.SEED))
    prior = max(majority, guess)
    centred = c01.compare(*(remove_cat_means(x, cat) for x in (pitch, handles)), y, home)[0]
    found = {"handles": {k: primary[k] for k in ("handles_macro_f1", "handles_ci95")},
             "prior": round(prior, 4), "centred_handles": centred["handles_macro_f1"]}
    if check is not None and found != check:
        raise ValueError(f"C01's published handles results do not reproduce: {found}")

    seeds = np.random.SeedSequence(c01.SEED).spawn(permutations)
    with Pool(PROCESSES) as pool:
        null = np.array(pool.map(c01._null, [(pitch, y, home, block, s) for s in seeds], 8))
    observed = c01.macro_f1(tables[0].sum(0))

    def versus_handles(arm):
        return pitch_named(c01.compare(arm, handles, y, home)[0])

    return {
        "admitted": len(rows), "dropped_miscoded_duplicates": dropped, "label_order": c01.LABELS,
        "class_support": dict(sorted(Counter(r[1] for r in rows).items())), "blocks": len(blocks),
        "unvoiced_clips": int(pitch[:, 4].sum()),
        "verdict": c01.verdict(primary["vocal_ci95"], primary["delta_ci95"], prior),
        "prior": {"majority_macro_f1": round(majority, 4), "proportional_guess_macro_f1": round(guess, 4),
                  "reference": round(prior, 4)},
        "primary": pitch_named(primary),
        "pitch": c01.detail(tables[0]), "handles": c01.detail(tables[1]),
        "households": [
            {"id": f"H{i + 1:02d}", "support": dict(zip(c01.LABELS, map(int, p.sum(1)))),
             "pitch_correct": int(np.trace(p)), "handles_correct": int(np.trace(h))}
            for i, (p, h) in enumerate(zip(*tables))],
        "secondary": {
            "block_permutation_pitch": {"permutations": permutations, "null_mean": round(float(null.mean()), 4),
                                        "p": round(float((1 + np.sum(null >= observed)) / (1 + permutations)), 4)},
            "each_cats_mean_removed": pitch_named(centred),
            "voicing_by_situation": {
                c: {"clips": int(np.sum(y == i)), "unvoiced_clips": int(pitch[y == i, 4].sum()),
                    "mean_voiced_frame_share": round(float(share[y == i].mean()), 4)}
                for i, c in enumerate(c01.LABELS)},
            "pitch_without_duration": versus_handles(pitch[:, [0, 1, 2, 4]]),
            "duration_only": versus_handles(pitch[:, [3]])}}


if __name__ == "__main__":
    if np is None:
        sys.exit("error: install experiments/c01_requirements.txt first")
    print(json.dumps(run(sys.argv[1]), indent=1))
