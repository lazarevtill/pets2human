"""Does a trained spectral frame classifier find pant time better than D01's energy rule?
Frozen plan: research/runs/2026-12-22-d01-learned-frame-detector.md

    python -I experiments/d01_learned_frames.py DATA_DIR > result.json

DATA_DIR holds the Zenodo 23806945 files 03, 04, 05 and 07. Features, probabilities and models stay
in memory. The printed JSON is aggregate: no dog code, date, session or file name appears.
"""

import argparse
import json
import sys
import time
import warnings
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

if not __package__:  # run as a script under -I, which keeps the repository off sys.path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

from experiments.d01.inputs import FRAME, RATE, SEED, audit, decode
from experiments.d01.score import STEP, counts, intervals, masks
from experiments.pant_boundary_agreement import above_shift, dog_f1, shifted_f1

MEL = 40
CONTEXT = 5
RULES = ("broadband", "learned_top20", "learned_p50")
MARGIN = 0.15


def mel_filters():
    """40 unnormalized HTK-mel triangles over the 481 rfft bins (50 Hz apart)."""
    hz = np.fft.rfftfreq(FRAME, 1 / RATE)
    top = 2595 * np.log10(1 + RATE / 2 / 700)
    edges = 700 * (10 ** (np.linspace(0, top, MEL + 2) / 2595) - 1)
    lo, mid, hi = edges[:-2, None], edges[1:-1, None], edges[2:, None]
    weights = np.maximum(0, np.minimum((hz - lo) / (mid - lo), (hi - hz) / (hi - mid)))
    if not (weights > 0).any(axis=1).all():
        raise ValueError("A mel filter has no weight on any bin")
    return weights


def spectra(samples):
    """Power per 20 ms frame, computed as in D01's masks()."""
    frames = samples[:len(samples) // FRAME * FRAME].reshape(-1, FRAME)
    window = np.hanning(FRAME)
    power = np.empty((len(frames), FRAME // 2 + 1))
    for start in range(0, len(frames), 512):
        batch = frames[start:start + 512]
        centered = batch - batch.mean(axis=1, keepdims=True)
        power[start:start + len(batch)] = np.abs(np.fft.rfft(centered * window)) ** 2
    return power


def features(power, filters):
    """40 log-mel values plus their mean over frames t-5..t+5, truncated at the session edges."""
    logmel = np.log(power @ filters.T + 1e-12)
    total = np.vstack([np.zeros((1, MEL)), np.cumsum(logmel, axis=0)])
    t = np.arange(len(logmel))
    lo, hi = np.maximum(t - CONTEXT, 0), np.minimum(t + CONTEXT + 1, len(logmel))
    return np.hstack([logmel, (total[hi] - total[lo]) / (hi - lo)[:, None]])


def labels(pants, n):
    """True where the frame midpoint lies in a reviewed pant [start, end)."""
    middle = np.arange(n) * STEP + STEP // 2
    starts, ends = np.array(pants, dtype=np.int64).T
    i = np.searchsorted(starts, middle, side="right") - 1
    return (i >= 0) & (middle < ends[np.maximum(i, 0)])


def top_fifth(values):
    """D01's frame budget: (n + 4) // 5 frames, stable order, earlier frame first on ties."""
    selected = np.zeros(len(values), dtype=bool)
    selected[np.argsort(-values, kind="stable")[:(len(values) + 4) // 5]] = True
    return selected


def frames(samples, day, dog, pants, filters):
    power = spectra(samples)
    x = features(power, filters)
    return {"day": day, "dog": dog, "pants": pants, "x": x, "y": labels(pants, len(x)),
            "energy": power.sum(axis=1), "broadband": next(masks(samples)),
            "length": len(samples) * 1_000_000 // RATE}


def prepare(root, sessions):
    filters = mel_filters()
    with ZipFile(root / "03") as audio:
        return [frames(decode(audio, s.wav), s.day, s.dog, s.pants, filters) for s in sessions]


def fit(train):
    x = np.vstack([t["x"] for t in train])
    y = np.concatenate([t["y"] for t in train])
    scaler = StandardScaler().fit(x)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        model = LogisticRegression(C=1.0, class_weight="balanced", max_iter=2000)
        model.fit(scaler.transform(x), y)
    log = {"training_frames": len(y), "positive_share": float(y.mean()),
           "lbfgs_iterations": int(model.n_iter_[0]),
           "convergence_warnings": sum(issubclass(w.category, ConvergenceWarning) for w in caught)}
    return lambda rows: model.predict_proba(scaler.transform(rows))[:, 1], log


def proposals(session, probability):
    return {"broadband": intervals(session["broadband"]),
            "learned_top20": intervals(top_fifth(probability)),
            "learned_p50": intervals(probability >= 0.5)}


def date_summary(values, days):
    """Mean over dogs; 95% percentile interval from 10,000 whole-date resamples, as in D01."""
    values, days = np.asarray(values, dtype=float), np.asarray(days)
    groups = np.unique(days)[:, None] == days
    draw = np.random.default_rng(SEED).integers(len(groups), size=(10_000, len(groups)))
    means = (groups @ values)[draw].sum(axis=1) / groups.sum(axis=1)[draw].sum(axis=1)
    left = [float(values[~g].mean()) for g in groups]
    return {"mean": float(values.mean()), "ci95": np.percentile(means, [2.5, 97.5]).tolist(),
            "one_date_out": [min(left), max(left)]}


def verdict(row):
    lo, hi = row["ci95"]
    if lo > 0 and row["mean"] >= MARGIN:
        return "supported"
    if (lo <= 0 <= hi and hi < MARGIN) or hi < 0:
        return "contradicted"
    return "inconclusive"


def dog_scores(sessions):
    """Per dog and rule: shared pant time above the shifted copy, its F1 parts, 100 ms boundary F1."""
    dogs = defaultdict(list)
    for s in sessions:
        dogs[s["day"], s["dog"]].append(s)
    days, rows = [], []
    for (day, _), group in dogs.items():
        days.append(day)
        row = {}
        for rule in RULES:
            pooled = [{"reviewed": [(a, b, "Pant") for a, b in s["pants"]],
                       "first": [(a, b, "Pant") for a, b in s["proposals"][rule]],
                       "length": s["length"]} for s in group]
            tp, fp, fn = np.sum([counts(s["pants"], s["proposals"][rule]) for s in group], axis=0)
            row[rule] = {"score": above_shift(pooled), "f1": dog_f1(pooled, "shared_time"),
                         "f1_shift": shifted_f1(pooled, "shared_time"),
                         "boundary_f1": 2 * tp / max(1, 2 * tp + fp + fn)}
        y = np.concatenate([s["y"] for s in group])
        row["auc"] = {"learned": roc_auc_score(y, np.concatenate([s["probability"] for s in group])),
                      "broadband_energy": roc_auc_score(y, np.concatenate([s["energy"] for s in group]))}
        rows.append(row)
    return days, rows


def report(days, rows, sessions, folds):
    def values(rule, key):
        return np.array([r[rule][key] for r in rows])

    paired = values("learned_top20", "score") - values("broadband", "score")
    primary = date_summary(paired, days)
    out = {"dogs": len(rows), "dates": len(set(days)), "sessions": len(sessions),
           "primary": {**primary, "verdict": verdict(primary), "margin": MARGIN,
                       "upper_bound_below_margin": primary["ci95"][1] < MARGIN,
                       "dogs_learned_higher": int(np.sum(paired > 0)), "dogs_tied": int(np.sum(paired == 0)),
                       "per_dog_sorted": sorted(paired.tolist())},
           "secondary_p50_minus_broadband": date_summary(
               values("learned_p50", "score") - values("broadband", "score"), days),
           "rules": {rule: {key: date_summary(values(rule, key), days)
                            for key in ("score", "f1", "f1_shift", "boundary_f1")} for rule in RULES},
           "boundary_f1_minus_broadband": {rule: date_summary(
               values(rule, "boundary_f1") - values("broadband", "boundary_f1"), days)
               for rule in RULES[1:]},
           "frame_auc_mean_over_dogs": {k: float(np.mean([r["auc"][k] for r in rows]))
                                        for k in ("learned", "broadband_energy")},
           "reviewed": {"pants": sum(len(s["pants"]) for s in sessions),
                        "seconds": sum(b - a for s in sessions for a, b in s["pants"]) / 1e6},
           "proposals": {rule: {"count": sum(len(s["proposals"][rule]) for s in sessions),
                                "seconds": sum(b - a for s in sessions
                                               for a, b in s["proposals"][rule]) / 1e6}
                         for rule in RULES},
           "folds": folds}
    out["folds_total"] = {"training_frames": sum(f["training_frames"] for f in folds),
                          "convergence_warnings": sum(f["convergence_warnings"] for f in folds)}
    return out


def run(root):
    splits, admission = audit(root)
    print("Admission passed", file=sys.stderr)
    everything = prepare(root, [s for group in splits.values() for s in group])
    reserved = sorted({s.day for s in splits["test"]})
    scored, folds = [], []
    for day in reserved:
        predict, log = fit([s for s in everything if s["day"] != day])
        folds.append(log)
        for s in (s for s in everything if s["day"] == day):
            s["probability"] = predict(s["x"])
            s["proposals"] = proposals(s, s["probability"])
            scored.append(s)
        print(f"fold {len(folds)} of {len(reserved)} done", file=sys.stderr)
    days, rows = dog_scores(scored)
    counts_by_split = {name: {"dates": len({s.day for s in g}), "dogs": len({s.dog for s in g}),
                              "sessions": len(g), "pants": sum(len(s.pants) for s in g)}
                       for name, g in splits.items()}
    return {"admission": {**admission, "splits": counts_by_split},
            "result": report(days, rows, scored, folds)}


def rounded(value):
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, list):
        return [rounded(v) for v in value]
    if isinstance(value, (float, np.floating)):
        return round(float(value), 6)
    if isinstance(value, np.integer):
        return int(value)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("data", type=Path, help="directory with files 03, 04, 05, 07")
    args = parser.parse_args()
    began = time.time()
    out = run(args.data)
    out["runtime_s"] = round(time.time() - began)
    print(json.dumps(rounded(out), indent=1, allow_nan=False))


if __name__ == "__main__":
    main()
