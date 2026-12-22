"""C01 time-forward: fit once on every home's sessions 1-2, score once on sessions 3-4.
Frozen plan: research/runs/2026-12-22-c01-time-forward-split.md

    python -m experiments.c01_time_forward WAV_DIR

WAV_DIR holds the CatMeows dataset.zip clips, kept outside Git. The printed JSON is
aggregate only: test homes are numbered by test clip count and no source identifier appears.
"""

import hashlib
import json
import sys
import wave
from collections import Counter
from pathlib import Path

from experiments.c01_handle_control import (EDGE, LABELS, SEED, admit, confusion, detail, interval,
                                            macro_f1, np, read)

if np is not None:
    from sklearn.linear_model import LogisticRegression

DRAWS = 10000


def verdict(meow_ci, delta_ci, prior):
    """The frozen rule on the (b) arms; only the difference interval can contradict."""
    if meow_ci[0] > prior and delta_ci[0] > 0:
        return "supported within scope"
    if delta_ci[1] < 0:
        return "contradicted"
    return "inconclusive"


def remove_train_cat_means(x, cat, train):
    """Subtract each cat's mean over its own session 1-2 clips; cats without any stay NaN."""
    out = np.full_like(x, np.nan)
    for c in np.unique(cat[train]):
        out[cat == c] = x[cat == c] - x[(cat == c) & train].mean(0)
    return out


def fit_once(x, y, train):
    """C01's classifier, scaled and fitted on the training clips only, applied once to the rest."""
    mean, sd = x[train].mean(0), x[train].std(0)
    sd[sd == 0] = 1
    model = LogisticRegression(C=1.0, class_weight="balanced", tol=1e-8, max_iter=20000)
    model.fit((x[train] - mean) / sd, y[train])
    return model.predict((x[~train] - mean) / sd)


def priors(y_train, y_test, rng):
    """Majority and proportional guessing from the training labels, scored on the test labels."""
    count = np.bincount(y_train, minlength=3)
    one = np.zeros(len(y_test), int)
    majority = float(macro_f1(confusion(y_test, np.full(len(y_test), count.argmax()), one)[0]))
    guess = np.mean([macro_f1(confusion(y_test, rng.choice(3, len(y_test), p=count / count.sum()), one)[0])
                     for _ in range(2000)])
    return {"majority_macro_f1": round(majority, 4), "proportional_guess_macro_f1": round(float(guess), 4),
            "reference": round(max(majority, float(guess)), 4)}


def paired(meow, handles):
    """Pooled macro-F1 of two arms' per-home tables, with one shared bootstrap over test homes."""
    homes = len(meow)
    draw = np.random.default_rng(SEED).integers(0, homes, (DRAWS, homes))
    m, h = (macro_f1(t[draw].sum(1)) for t in (meow, handles))
    point = [float(macro_f1(t.sum(0))) for t in (meow, handles)]
    return {"clips": int(meow.sum()), "homes": homes,
            "meow_macro_f1": round(point[0], 4), "meow_ci95": interval(m),
            "handles_macro_f1": round(point[1], 4), "handles_ci95": interval(h),
            "delta": round(point[0] - point[1], 4), "delta_ci95": interval(m - h)}


def fingerprints(path):
    """Hashes of the whole waveform and of each outer 0.4 s handle."""
    with wave.open(str(path)) as audio:
        raw = audio.readframes(audio.getnframes())
    edge = 2 * EDGE  # bytes of 16-bit samples
    return [hashlib.sha256(b).hexdigest() for b in (raw, raw[:edge], raw[-edge:])]


def overlap(folder, rows, train):
    prints = [fingerprints(Path(folder) / r[0]) for r in rows]
    whole = {p[0] for p, t in zip(prints, train) if t}
    edges = {e for p, t in zip(prints, train) if t for e in p[1:]}
    test = [p for p, t in zip(prints, train) if not t]
    return {"test_clips_whole_waveform_identical_to_a_training_clip": sum(p[0] in whole for p in test),
            "test_clips_with_a_handle_identical_to_a_training_handle": sum(bool(edges & set(p[1:])) for p in test)}


def mix(rows, keep):
    part = [r for r, k in zip(rows, keep) if k]
    return {"clips": len(part), "cats": len({r[3][0] for r in part}), "homes": len({r[2] for r in part}),
            "situations": {c: sum(r[1] == c for r in part) for c in LABELS}}


def run(folder):
    rows, dropped = admit(folder)
    return {"dropped_miscoded_duplicates": dropped, **_evaluate(folder, rows)}


def _evaluate(folder, rows):
    session = np.array([r[3][2] for r in rows])
    if not set(session) <= set("1234"):
        raise ValueError("unexpected session digit")
    train = np.isin(session, ["1", "2"])
    y = np.array([LABELS.index(r[1]) for r in rows])
    cat = np.array([r[3][0] for r in rows])
    owner = np.array([r[2] for r in rows])

    # Recount the split before any feature is read or model fitted.
    size = Counter(owner[~train])
    order = sorted(size, key=lambda o: (-size[o], *(-np.sum((owner == o) & ~train & (y == k)) for k in range(3)), o))
    home = np.array([order.index(o) if o in size else -1 for o in owner])
    known = np.isin(cat, cat[train])
    split = {"train": mix(rows, train), "test": mix(rows, ~train),
             "by_session_digit": {d: {c: int(np.sum((session == d) & (y == k))) for k, c in enumerate(LABELS)}
                                  for d in "1234"},
             "test_clips_per_home": [size[o] for o in order],
             "test_cats_without_session_1_2_clips": len(set(cat[~train & ~known])),
             "test_clips_dropped_from_b_arms": int(np.sum(~train & ~known))}
    audit = overlap(folder, rows, train)

    clips = [read(Path(folder) / r[0]) for r in rows]
    raw = {"meow": np.array([c["vocal"] for c in clips]), "handles": np.array([c["handles"] for c in clips])}
    arms = {f"{k}_a": (v, np.ones(len(y), bool)) for k, v in raw.items()}
    arms.update({f"{k}_b": (remove_train_cat_means(v, cat, train), known) for k, v in raw.items()})

    tables = {}
    for name, (x, keep) in arms.items():
        guess = fit_once(x[keep], y[keep], train[keep])
        test = ~train[keep]
        tables[name] = confusion(y[keep][test], guess, home[keep][test])

    def scored(version, drop_largest=False):
        start = 1 if drop_largest else 0
        meow, handles = tables[f"meow_{version}"][start:], tables[f"handles_{version}"][start:]
        test = ~train & (known if version == "b" else True) & (home >= start)
        out = paired(meow, handles)
        out["prior"] = priors(y[train], y[test], np.random.default_rng(SEED))
        return out

    primary = scored("b")
    return {
        "label_order": LABELS, "split": split, "overlap_audit": audit,
        "verdict": verdict(primary["meow_ci95"], primary["delta_ci95"], primary["prior"]["reference"]),
        "primary_cat_mean_removed": primary,
        "secondary_raw": scored("a"),
        "without_largest_test_home": {"cat_mean_removed": scored("b", True), "raw": scored("a", True)},
        "arms": {name: detail(t) for name, t in tables.items()},
        "test_homes": [{"id": f"T{i + 1:02d}", "support": dict(zip(LABELS, map(int, tables["meow_a"][i].sum(1)))),
                        **{f"{name}_correct": int(np.trace(t[i])) for name, t in tables.items()}}
                       for i in range(len(order))]}


if __name__ == "__main__":
    if np is None:
        sys.exit("error: install experiments/c01_requirements.txt first")
    print(json.dumps(run(sys.argv[1]), indent=1))
