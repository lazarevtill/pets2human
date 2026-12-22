"""Does an abstention threshold picked on a random clip split overpromise on unheard dogs?
Plan: research/runs/2026-12-22-h3-dogspeak-threshold-promise.md

    python -I experiments/h3_threshold_promise.py audit DIR   # split design counts only; no model
    python -I experiments/h3_threshold_promise.py score DIR   # the frozen comparison, T-6's classifier

DIR as for dogspeak_split_audit. Output is aggregate only.
"""

import json
import sys
from pathlib import Path

if not __package__:  # run as a file under python -I, which leaves the repository off the path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import dogspeak_split_audit as t6  # noqa: E402

np = t6.np
SEED, DRAWS, CLIPS, FOLDS = t6.SEED, t6.DRAWS, t6.CLIPS, t6.FOLDS
SHARE, BOOT = 0.2, 10000
ARMS = ("random_clips", "whole_dogs")


def validation(train, breed, rng):
    """Clip masks: R holds out 4 random clips of each training dog, D 20% of each breed's training dogs."""
    r = np.zeros((len(breed), CLIPS), bool)
    for dog in np.flatnonzero(train):
        r[dog] = rng.permutation(CLIPS) < round(SHARE * CLIPS)
    d = np.zeros(len(breed), bool)
    for b in np.unique(breed):
        dogs = np.flatnonzero(train & (breed == b))
        d[rng.permutation(dogs)[:round(SHARE * len(dogs))]] = True
    return r.ravel(), np.repeat(d, CLIPS)


def designs(breed, sex, draws=DRAWS):
    """Outer dog folds, then both validation arms for folds 0-4, in the frozen order of draws."""
    for k in range(draws):
        rng = np.random.default_rng(SEED + k)
        fold = t6.dog_folds(breed * 2 + sex, rng)
        for f in range(FOLDS):
            yield k, f, fold, validation(fold != f, breed, rng)


def answer(val_conf, val_right, test_conf):
    """Threshold = median validation confidence; clips at or above it are answered."""
    cut = np.median(val_conf)
    return cut, val_right[val_conf >= cut].mean(), val_right.mean(), test_conf >= cut


def dog_weights(breed, times, seed=SEED):
    """How often each dog is drawn in each resample, within its breed (as in T-6)."""
    rng, out = np.random.default_rng(seed), np.zeros((times, len(breed)))
    for c in np.unique(breed):
        dogs = np.flatnonzero(breed == c)
        out[:, dogs] = rng.multinomial(len(dogs), np.full(len(dogs), 1 / len(dogs)), times)
    return out


def fold_metrics(weights, counts, folds):
    """Coverage, selective and forced accuracy per resample, draw, fold and arm.
    counts: draw, arm, dog, (answered, answered right, right); folds: draw, dog."""
    onehot = (folds[..., None] == np.arange(FOLDS)).astype(float)       # draw, dog, fold
    per = np.einsum("sdf,sadk->sfakd", onehot, counts).reshape(-1, counts.shape[2])
    sums = (weights @ per.T).reshape(len(weights), len(folds), FOLDS, counts.shape[1], 3)
    clips = CLIPS * (weights @ onehot.transpose(0, 2, 1).reshape(-1, folds.shape[1]).T)
    clips = clips.reshape(len(weights), len(folds), FOLDS, 1)
    with np.errstate(invalid="ignore", divide="ignore"):  # a fold that answers nothing has no selective accuracy
        return sums[..., 0] / clips, sums[..., 1] / sums[..., 0], sums[..., 2] / clips


def logistic(x, y, fit, val, test):
    """T-6's classifier fitted on the arm's fitting clips. Confidence = largest class
    probability; a clip is right when the class with that probability is its breed."""
    model = t6.make_pipeline(t6.StandardScaler(), t6.LogisticRegression(class_weight="balanced", max_iter=5000))
    model.fit(x[fit], y[fit])
    out = []
    for part in (val, test):
        prob = model.predict_proba(x[part])
        out += [prob.max(1), model.classes_[prob.argmax(1)] == y[part]]
    return out


def verdict(delta, interval):
    if delta >= 0.05 and interval[0] > 0:
        return "supported within scope"
    if interval[1] < 0.03:
        return "contradicted"
    return "inconclusive"


def rounded(values):
    return [round(float(v), 4) for v in values]


def summary(point, boot=None):
    """Mean over draws and folds, range of per-draw means, and the dog interval if resampled."""
    per_draw = np.nanmean(point, 1)
    out = {"mean": round(float(np.nanmean(point)), 4), "draw_min_max": rounded((per_draw.min(), per_draw.max()))}
    if boot is not None:
        out["ci95"] = rounded(np.percentile(np.nanmean(boot, (1, 2)), [2.5, 97.5]))
    return out


def run(x, breed, sex, score_arm, draws=DRAWS, boot=BOOT):
    """The frozen comparison. score_arm(x, y, fit, val, test) returns validation confidences,
    validation correctness, test confidences and test correctness (clips stored dog by dog)."""
    dogs, y = len(breed), np.repeat(breed, CLIPS)
    folds = np.empty((draws, dogs), int)
    counts = np.zeros((draws, len(ARMS), dogs, 3), int)
    fixed = np.zeros((draws, FOLDS, len(ARMS), 5))   # threshold, promise, validation forced, fit, validation clips
    direct = np.zeros((draws, FOLDS, len(ARMS), 3))  # coverage, selective, forced, for the self-check
    for k, f, fold, masks in designs(breed, sex, draws):
        folds[k], held = fold, fold == f
        test = np.repeat(held, CLIPS)
        for a, val in enumerate(masks):
            fit = ~test & ~val
            val_conf, val_right, test_conf, right = score_arm(x, y, fit, val, test)
            cut, promise, val_forced, keep = answer(val_conf, val_right, test_conf)
            fixed[k, f, a] = cut, promise, val_forced, fit.sum(), val.sum()
            direct[k, f, a] = keep.mean(), right[keep].mean() if keep.any() else np.nan, right.mean()
            counts[k, a, held] = np.stack([keep, keep & right, right], 1).reshape(-1, CLIPS, 3).sum(1)
    unit = [m[0] for m in fold_metrics(np.ones((1, dogs)), counts, folds)]
    assert np.allclose(np.stack(unit, -1), direct, equal_nan=True), "self-check failed"
    cov_b, sel_b, forced_b = fold_metrics(dog_weights(breed, boot), counts, folds)
    cov, sel, forced = unit
    promise = fixed[..., 1]
    gap, gap_b = promise - sel, promise - sel_b
    # frozen definition: mean gap(R) - mean gap(D), each arm leaving out its own empty folds
    point = round(float(np.nanmean(gap[..., 0]) - np.nanmean(gap[..., 1])), 4)
    interval = rounded(np.percentile(np.nanmean(gap_b[..., 0], (1, 2)) - np.nanmean(gap_b[..., 1], (1, 2)),
                                     [2.5, 97.5]))
    per_draw = np.nanmean(gap[..., 0], 1) - np.nanmean(gap[..., 1], 1)

    def arm(a):
        return {"threshold": summary(fixed[..., a, 0]), "promise": summary(promise[..., a]),
                "validation_forced_accuracy": summary(fixed[..., a, 2]),
                "fitting_clips_mean": round(float(fixed[..., a, 3].mean()), 1),
                "validation_clips_mean": round(float(fixed[..., a, 4].mean()), 1),
                "realized_selective_accuracy": summary(sel[..., a], sel_b[..., a]),
                "promise_gap": summary(gap[..., a], gap_b[..., a]),
                "realized_coverage": summary(cov[..., a], cov_b[..., a]),
                "coverage_error": summary(abs(cov[..., a] - 0.5), abs(cov_b[..., a] - 0.5)),
                "forced_accuracy": summary(forced[..., a], forced_b[..., a]),
                "selective_minus_forced": summary(sel[..., a] - forced[..., a], sel_b[..., a] - forced_b[..., a]),
                "folds_answering_no_test_clip": int(np.isnan(sel[..., a]).sum())}
    return {"draws": draws, "folds": FOLDS, "fits": draws * FOLDS * len(ARMS), "resamples": boot,
            "verdict": verdict(point, interval),
            "primary_gap_random_minus_whole_dogs": {
                "mean": point, "ci95": interval, "draw_min_max": rounded((per_draw.min(), per_draw.max())),
                "draws_above_0": int((per_draw > 0).sum())},
            "arms": {name: arm(a) for a, name in enumerate(ARMS)},
            "self_check": "unit-weight resampling route reproduced every directly computed fold metric"}


def labels(rows):
    names = [sorted({r[column] for r in rows}) for column in (0, 1)]
    breed, sex = (np.array([n.index(r[c]) for r in rows[::CLIPS]]) for c, n in enumerate(names))
    return names[0], breed, sex


def audit(folder):
    """Split design counts on the admitted clips. Reads no outcome and fits nothing."""
    rows, _ = t6.admit(folder)
    order, breed, sex = labels(rows)
    fit_clips, val_clips, val_dogs, test_dogs = [], [], [], []
    for _, f, fold, (r, d) in designs(breed, sex):
        test = np.repeat(fold == f, CLIPS)
        assert not (test & (r | d)).any() and not r.reshape(-1, CLIPS).all(1).any()
        fit_clips.append([(~test & ~m).sum() for m in (r, d)])
        val_clips.append([r.sum(), d.sum()])
        val_dogs.append(np.bincount(breed[d[::CLIPS]], minlength=len(order)))
        test_dogs.append((fold == f).sum())
    return {"dogs": len(breed), "clips": len(rows), "breed_order": order,
            "dogs_per_breed": np.bincount(breed).tolist(), "draws": DRAWS, "folds": FOLDS,
            "test_dogs_per_fold_min_max": [int(min(test_dogs)), int(max(test_dogs))],
            "fitting_clips_mean": dict(zip(ARMS, np.mean(fit_clips, 0).round(1).tolist())),
            "validation_clips_mean": dict(zip(ARMS, np.mean(val_clips, 0).round(1).tolist())),
            "whole_dog_validation_dogs_per_breed_mean": np.mean(val_dogs, 0).round(2).tolist(),
            "checks": "no validation clip from a test dog; arm R never holds out a whole dog"}


def score(folder):
    """The frozen comparison with T-6's features and classifier. Prints aggregates only."""
    rows, _ = t6.admit(folder)
    order, breed, sex = labels(rows)
    x = np.array([t6.features(np.frombuffer(r[4], "<i2").astype(float)) for r in rows])
    return {"dogs": len(breed), "clips": len(rows), "breed_order": order, **run(x, breed, sex, logistic)}


if __name__ == "__main__":
    if np is None:
        sys.exit("error: install experiments/dogspeak_requirements.txt first")
    if len(sys.argv) != 3 or sys.argv[1] not in ("audit", "score"):
        sys.exit(f"usage: python -I {sys.argv[0]} audit|score DIR")
    print(json.dumps({"audit": audit, "score": score}[sys.argv[1]](Path(sys.argv[2])), indent=1))
