"""T-6: does a random event split overstate S02 play-sound classification on held-out dates?
Frozen plan: research/runs/2026-12-22-s02-event-split-inflation.md

    python -I experiments/s02_split_inflation.py DATA_DIR

DATA_DIR holds Zenodo 23806945 files 03, 04 and 05 under those short names. Prints aggregate
JSON only: dates are numbered by event count, and no audio, feature, prediction, file name, dog
code, name or date leaves DATA_DIR.
"""

import csv
import io
import json
import sys
from pathlib import Path
from zipfile import ZipFile

if not __package__:  # run as a script under -I, which leaves the repository off sys.path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.c01_handle_control import macro_f1, summary  # also pins BLAS to one thread
from experiments.s02_event_counts import CLASSES, check_digests, members

import numpy as np

SEED, SEEDS, BOOT, PRIOR_DRAWS = 20261221, range(20261221, 20261231), 10000, 1000
RATE, WINDOW, NEAR = 16000, 4800, 5.0  # 0.3 s at 16 kHz; leakage radius in s


def events(root):
    """Eligible reviewed calls as (class index, session, date, onset s), sessions in name order."""
    with (root / "05").open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file, delimiter=";"))
    meta = {Path(r["Audio_file"]).stem: r for r in rows}
    out = []
    with ZipFile(root / "04") as archive:
        tables = members(archive, ".Table")  # reviewed (second-layer) tables
        if len(meta) != len(rows) or set(meta) != set(tables):
            raise ValueError("Metadata rows and reviewed tables do not match")
        for stem in sorted(tables):
            text = archive.read(tables[stem]).decode("utf-8-sig")
            for e in csv.DictReader(io.StringIO(text), delimiter="\t"):
                label = e["text"].strip()
                if e["tier"] == "calls" and label in CLASSES:
                    out.append((CLASSES.index(label), stem, meta[stem]["Recording_date"], float(e["tmin"])))
    return out


def to_16k(rate, x):
    """Channels averaged, put on the 16-bit integer scale, 48 -> 16 kHz."""
    from scipy.signal import resample_poly
    if rate != 48000:
        raise ValueError("expected 48 kHz audio")
    if x.dtype == np.int16:
        scale = 1.0
    elif x.dtype == np.int32:
        scale = 1 / 65536
    elif x.dtype.kind == "f":
        scale = 32768.0
    else:
        raise ValueError("unexpected sample format")
    return resample_poly(x.reshape(len(x), -1).mean(1) * scale, 1, 3)


def features(root, found):
    """26-number C01 summary of [onset, onset + 0.3 s]; windows past the end are dropped."""
    from scipy.io import wavfile
    x, keep = np.empty((len(found), 26)), np.zeros(len(found), bool)
    with ZipFile(root / "03") as archive:
        wavs = members(archive, ".wav")
        for stem in sorted({e[1] for e in found}):
            audio = to_16k(*wavfile.read(io.BytesIO(archive.read(wavs[stem]))))
            for i, e in enumerate(found):
                start = round(e[3] * RATE)
                if e[1] == stem and start + WINDOW <= len(audio):
                    x[i], keep[i] = summary(audio[start:start + WINDOW]), True
    return x, keep


def oof(x, y, splits):
    """Out-of-fold predictions and fold numbers; the same unfitted classifier in every fold."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    guess, fold = np.full(len(y), -1), np.full(len(y), -1)
    for k, (train, test) in enumerate(splits):
        model = make_pipeline(StandardScaler(),
                              LogisticRegression(C=1, max_iter=5000, class_weight="balanced"))
        guess[test], fold[test] = model.fit(x[train], y[train]).predict(x[test]), k
    if (fold < 0).any():
        raise ValueError("an event was never predicted")
    return guess, fold


def tables(y, guess, date, dates):
    t = np.zeros((dates, len(CLASSES), len(CLASSES)), int)
    np.add.at(t, (date, y, guess), 1)
    return t


def score(t):
    """Pooled macro-F1, averaged over seeds; t is (seeds, dates, 4, 4) or a resampled stack."""
    return np.mean([macro_f1(s.sum(-3)) for s in t], 0)


def verdict(gap, lo, hi):
    if lo > 0 and gap >= 0.05:
        return "H2 supported here"
    if lo <= 0 and hi < 0.05:  # includes 0 with upper end below 0.05, or wholly below 0
        return "counterexample to H2 for event types"
    return "inconclusive"


def leakage(y, session, onset, folds):
    """Share of test events with a same-session training event within NEAR s, per seed."""
    near = (session[:, None] == session) & (np.abs(onset[:, None] - onset) <= NEAR)
    out = {}
    for name, mask in (("any_class", near), ("same_class", near & (y[:, None] == y))):
        shares = [float((mask & (f[:, None] != f)).any(1).mean()) for f in folds]
        out[name] = {"mean": round(float(np.mean(shares)), 4),
                     "min": round(min(shares), 4), "max": round(max(shares), 4)}
    return out


def label_prior(y, date, dates):
    """Guess in proportion to each held-out date's training class counts."""
    share = np.empty((len(y), len(CLASSES)))
    for d in range(dates):
        count = np.bincount(y[date != d], minlength=len(CLASSES))
        share[date == d] = count / count.sum()
    rng, cum = np.random.default_rng(SEED), share.cumsum(1)[:, :-1]
    return float(np.mean([macro_f1(tables(y, (rng.random((len(y), 1)) > cum).sum(1), date, dates).sum(0))
                          for _ in range(PRIOR_DRAWS)]))


def analyse(x, y, session, date, onset):
    """Score every arm once; date is numbered 0.. by descending event count."""
    from sklearn.model_selection import GroupKFold, LeaveOneGroupOut, StratifiedKFold
    dates = int(date.max()) + 1
    runs = {"R": [oof(x, y, StratifiedKFold(5, shuffle=True, random_state=s).split(x, y)) for s in SEEDS],
            "S": [oof(x, y, GroupKFold(5).split(x, y, session))],
            "G": [oof(x, y, LeaveOneGroupOut().split(x, y, date))],
            "G5_exploratory": [oof(x, y, GroupKFold(5).split(x, y, date))]}
    t = {arm: np.array([tables(y, g, date, dates) for g, _ in r]) for arm, r in runs.items()}
    draw = np.random.default_rng(SEED).integers(0, dates, (BOOT, dates))
    boot = {arm: score(v[:, draw]) for arm, v in t.items()}
    point = {arm: float(score(v)) for arm, v in t.items()}

    def ci(values):
        return np.percentile(values, [2.5, 97.5])

    def diff(a, b):
        lo, hi = ci(boot[a] - boot[b])
        return {"difference": round(point[a] - point[b], 4), "ci95": [round(lo, 4), round(hi, 4)]}

    def arm(name):
        v, r = t[name], runs[name]
        pooled = v.sum(1)
        hit, total = np.diagonal(pooled, axis1=1, axis2=2), pooled.sum(1) + pooled.sum(2)
        seeds = [float(macro_f1(s)) for s in pooled]
        return {"macro_f1": round(point[name], 4), "ci95": [round(c, 4) for c in ci(boot[name])],
                "seed_min": round(min(seeds), 4), "seed_max": round(max(seeds), 4),
                "per_class_f1": dict(zip(CLASSES, np.round((2 * hit / total).mean(0), 4).tolist())),
                "confusion_actual_rows_predicted_columns": pooled.sum(0).tolist(),
                "mean_training_share": round(float(np.mean(
                    [np.mean([(f != k).mean() for k in np.unique(f)]) for _, f in r])), 4)}

    lo, hi = ci(boot["R"] - boot["G"])
    return {
        "events": len(y), "class_support": dict(zip(CLASSES, np.bincount(y, minlength=4).tolist())),
        "sessions": len(np.unique(session)), "dates": dates,
        "primary": {"R_minus_G": round(point["R"] - point["G"], 4), "ci95": [round(lo, 4), round(hi, 4)],
                    "verdict": verdict(point["R"] - point["G"], lo, hi)},
        "arms": {name: arm(name) for name in t},
        "R_minus_S": diff("R", "S"), "S_minus_G": diff("S", "G"),
        "R_minus_G5_exploratory": diff("R", "G5_exploratory"),
        "G5_minus_G_exploratory": diff("G5_exploratory", "G"),
        "R_leakage_within_5s": leakage(y, session, onset, [f for _, f in runs["R"]]),
        "G_label_prior_macro_f1": round(label_prior(y, date, dates), 4),
        "per_date": [{"date": d + 1, "support": int((date == d).sum()),
                      "G_correct": int(np.trace(t["G"][0, d])),
                      "R_mean_correct": round(float(np.trace(t["R"][:, d], axis1=1, axis2=2).mean()), 1)}
                     for d in range(dates)]}


def run(root):
    check_digests(root)
    found = events(root)
    x, keep = features(root, found)
    kept = [e for e, k in zip(found, keep) if k]
    count = {}
    for e in kept:
        count[e[2]] = count.get(e[2], 0) + 1
    order = sorted(count, key=lambda d: (-count[d], d))  # dates numbered by event count
    _, session = np.unique([e[1] for e in kept], return_inverse=True)
    out = analyse(x[keep], np.array([e[0] for e in kept]), session,
                  np.array([order.index(e[2]) for e in kept]), np.array([e[3] for e in kept]))
    return {"plan": "research/runs/2026-12-22-s02-event-split-inflation.md",
            "eligible": len(found), "windows_past_end_dropped": int((~keep).sum()), **out}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    print(json.dumps(run(Path(sys.argv[1])), indent=1))
