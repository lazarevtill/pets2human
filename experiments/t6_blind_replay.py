"""T-6 blind replay: rebuild DogSpeak's split inflation from T-6's frozen plan alone.

Written from the plan and Amendment 1 of research/runs/2026-12-21-dogspeak-split-inflation.md
only; it does not import or read the T-6 harness. Every rule here is frozen in
research/runs/2026-12-22-t6-blind-replay.md. Reads private clips; writes counts only.

Scoring (model fitting, both arms over 20 draws, dog resamples and the shuffled-label
control) was added on 2026-12-22 after a local training guard had refused the first gate
record; it is committed before it runs. Two worker processes; set OMP_NUM_THREADS=1.

    python -I experiments/t6_blind_replay.py DOGSPEAK_DIR OUT.json               # full scoring
    python -I experiments/t6_blind_replay.py --eligibility-only DOGSPEAK_DIR OUT.json
"""

import argparse
import csv
import hashlib
import io
import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy import fft, signal
from scipy.io import wavfile
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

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


def eligibility(root, admitted=None):
    """Plan steps 1 and 2 only: checksums, usable clips and the draw. Counts, no model."""
    clips, dog, breed, sex, breeds, counts = admitted or admit(root)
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


def fit_predict(X, y, fold):
    """Scaler and logistic regression fitted on the other four folds; each clip predicted once."""
    pred, capped = np.empty(len(y), int), 0
    for f in range(FOLDS):
        train = fold != f
        model = make_pipeline(StandardScaler(),
                              LogisticRegression(C=1, class_weight="balanced", max_iter=5000))
        model.fit(X[train], y[train])
        pred[~train] = model.predict(X[~train])
        capped += int(model[-1].n_iter_.max() >= 5000)
    return pred, capped


def arm_counts(X, dog, breed, fold, k=5):
    """Per-dog prediction counts (dogs, k) for one arm and draw, plus fits that hit max_iter."""
    pred, capped = fit_predict(X, breed[dog], fold)
    counts = np.zeros((len(breed), k))
    np.add.at(counts, (dog, pred), 1)
    return counts, capped


def both_arms(X, dog, breed, sex, rng_random, rng_held):
    """One draw: random split (clips of a dog dealt over folds) and dog held out (cells dealt over folds)."""
    r, cr = arm_counts(X, dog, breed, random_folds(dog, rng_random))
    h, ch = arm_counts(X, dog, breed, held_out_folds(breed, sex, rng_held)[dog])
    return r, h, cr + ch


_DATA = None


def _init(*data):
    global _DATA
    _DATA = data


def _task(job):
    """('real', s): draw s of the plan. ('perm', k): permutation k, breed permuted within sex, 20 redraws."""
    X, dog, breed, sex = _DATA
    t0 = time.process_time()
    kind, n = job
    if kind == "real":
        r, h, capped = both_arms(X, dog, breed, sex, np.random.default_rng([n, 0]), np.random.default_rng([n, 1]))
        return r, h, capped, time.process_time() - t0
    rng = np.random.default_rng([SEED, n])
    fake = permute_within_sex(breed, sex, rng)
    scores, capped = [], 0
    for _ in DRAWS:
        r, h, c = both_arms(X, dog, fake, sex, rng, rng)
        scores.append([macro_f1(confusion(r, fake)), macro_f1(confusion(h, fake))])
        capped += c
    return np.mean(scores, 0), fake, capped, time.process_time() - t0


def summarize(real_r, real_h, perm, breed, breeds):
    """Scores, dog-resample intervals, control and decision rules. real_*: (draws, dogs, k); perm: (n, 2)."""
    f_r, f_h = macro_f1(confusion(real_r, breed)), macro_f1(confusion(real_h, breed))
    w = dog_resamples(breed, np.random.default_rng(SEED))
    b_r, b_h = macro_f1(confusion(real_r, breed, w)), macro_f1(confusion(real_h, breed, w))
    ci = lambda v: [float(q) for q in np.percentile(v, [2.5, 97.5])]
    draw_gaps = f_r - f_h
    gap, interval = float(draw_gaps.mean()), ci((b_r - b_h).mean(1))
    chance = float(perm[:, 1].mean())
    p = (1 + int(np.sum(perm[:, 1] >= f_h.mean()))) / (1 + len(perm))
    kept = (float(perm[:, 0].mean()) - chance) / (float(f_r.mean()) - chance)
    verdict = t6_verdict(gap, interval, draw_gaps)
    spread = lambda v: {"mean": float(v.mean()), "sd": float(v.std(ddof=1)), "min": float(v.min()),
                        "max": float(v.max())}

    def per_class(counts):
        conf = confusion(counts, breed).sum(0)
        f1 = 2 * np.diag(conf) / (conf.sum(0) + conf.sum(1))
        return {"f1": dict(zip(breeds, f1.round(4).tolist())),
                "support_clips_per_draw": dict(zip(breeds, (conf.sum(1) / len(counts)).astype(int).tolist())),
                "confusion_rows_true_cols_predicted_summed_over_draws": conf.astype(int).tolist()}

    return {
        "random_split": {**spread(f_r), "interval": ci(b_r.mean(1)), "per_class": per_class(real_r)},
        "dog_held_out": {**spread(f_h), "interval": ci(b_h.mean(1)), "per_class": per_class(real_h)},
        "gap": {**spread(draw_gaps), "interval": interval, "draws_above_0": int(np.sum(draw_gaps > 0))},
        "shuffled_label_control": {
            "permutations": len(perm), "chance_mean_shuffled_held_out": chance,
            "mean_shuffled_random": float(perm[:, 0].mean()),
            "shuffled_held_out_range": [float(perm[:, 1].min()), float(perm[:, 1].max())],
            "held_out_p": p, "kept_share": kept, "kept_share_at_least_half": bool(kept >= 0.5)},
        "t6_rule_verdict": verdict,
        "transfers_to_unheard_dogs_p_below_0_05": bool(p < 0.05),
        "agreement_with_t6": agreement(verdict, float(f_r.mean()), float(f_h.mean()), gap, interval, draw_gaps, p),
        "t6_published": PUBLISHED,
    }


def score(root, processes=2):
    """The frozen plan, once: features, 20 draws x 2 arms, 10,000 dog resamples, 100 permutations."""
    admitted = admit(root)
    clips, dog, breed, sex, breeds, counts = admitted
    report = eligibility(root, admitted)
    X = np.array([features(x) for x in clips])
    jobs = [("real", s) for s in DRAWS] + [("perm", k) for k in range(1, PERMUTATIONS + 1)]
    t0 = time.time()
    with Pool(processes, _init, (X, dog, breed, sex)) as pool:
        out = pool.map(_task, jobs, chunksize=1)
    real, perms = out[:len(DRAWS)], out[len(DRAWS):]
    perm = np.array([o[0] for o in perms])
    report["run"] = "T-6 blind replay, frozen plan scored once"
    report["scores"] = summarize(np.array([o[0] for o in real]), np.array([o[1] for o in real]),
                                 perm, breed, breeds)
    report["fits"] = {"total": len(real) * 10 + len(perms) * 200, "hit_max_iter": sum(o[2] for o in out),
                      "permutations_moving_some_dog": int(sum(np.any(o[1] != breed) for o in perms)),
                      "cpu_seconds": round(sum(o[3] for o in out), 1), "wall_seconds": round(time.time() - t0, 1),
                      "processes": processes}
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--eligibility-only", action="store_true", help="checksums, eligibility and draw; no model")
    ap.add_argument("dogspeak", help="folder with metadata.csv, files.csv and clips/")
    ap.add_argument("out", help="aggregate JSON output")
    a = ap.parse_args()
    result = eligibility(a.dogspeak) if a.eligibility_only else score(a.dogspeak)
    Path(a.out).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
