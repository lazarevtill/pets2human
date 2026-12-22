"""Does classifier confidence flag DogSpeak dogs of a breed left out of training?
Plan: research/runs/2026-12-22-h3-dogspeak-unseen-breed.md

    python -I experiments/h3_unseen_breed.py DIR > research/runs/2026-12-22-h3-dogspeak-unseen-breed.json

DIR is T-6's DogSpeak folder (metadata.csv and clips/), kept outside Git. Output is aggregate only:
no dog, file name, feature, probability or model leaves the process.
"""

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # -I leaves the repo root off the path

from experiments.dogspeak_split_audit import CLIPS, FOLDS, SEED, admit, dog_folds, features, rounded  # noqa: E402

try:
    import numpy as np
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
except ImportError:
    np = None

BOOT = 10000


def clips_of(dogs):
    """Clips are stored dog by dog, CLIPS per dog."""
    return (np.asarray(dogs)[:, None] * CLIPS + np.arange(CLIPS)).ravel()


def fit(x, y, dogs):
    """T-6's classifier, unchanged."""
    model = make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=5000))
    return model.fit(x[clips_of(dogs)], y[clips_of(dogs)])


def dog_scores(p):
    """Per-dog mean of 1 - largest probability, and of entropy (natural log)."""
    entropy = -(p * np.log(np.where(p > 0, p, 1))).sum(1)
    return (1 - p.max(1)).reshape(-1, CLIPS).mean(1), entropy.reshape(-1, CLIPS).mean(1)


def pairs(a, b, sa, sb):
    """Dogs a against dogs b, scored by one model: 1 if a is higher, 0.5 if tied, 0 if lower."""
    return a, b, (np.sign(sa[:, None] - sb[None, :]) + 1) / 2, sa, sb


def pooled_auc(groups, w):
    """AUROC pooled over models, pairs only within a model; w holds one weight per dog per resample."""
    num = sum(((w[:, a] @ h) * w[:, b]).sum(1) for a, b, h, *_ in groups)
    return num / sum(w[:, a].sum(1) * w[:, b].sum(1) for a, b, *_ in groups)


def dog_weights(breed, boot):
    """Resample dogs within breed, as in T-6; row b gives how often each dog is drawn."""
    rng, w = np.random.default_rng(SEED), np.zeros((boot, len(breed)))
    for b in np.unique(breed):
        dogs = np.flatnonzero(breed == b)
        w[:, dogs] = rng.multinomial(len(dogs), np.full(len(dogs), 1 / len(dogs)), boot)
    return w


def verdict(primary, control):
    if not control[0] <= 0.5 <= control[1]:
        return "invalid"
    if primary[0] >= 0.6:
        return "supported within scope"
    return "contradicted" if primary[1] < 0.6 else "inconclusive"


def run(x, breed, sex, names, boot=BOOT):
    y, n = np.repeat(breed, CLIPS), len(breed)

    def by_breed(dogs):
        return [dogs[breed[dogs] == b] for b in np.unique(breed[dogs])]
    primary, entropy, control, rounds = [], [], [], []
    novelty, scored = np.zeros((2, n)), np.zeros((2, n))  # row 0: as novel, row 1: as known
    rejected, coverage, thresholds, per_round = np.zeros((2, n)), [], [], {}
    for r in np.unique(breed):
        rng = np.random.default_rng(SEED + r)
        trained, novel = np.flatnonzero(breed != r), np.flatnonzero(breed == r)
        fold = dog_folds(breed[trained] * (sex.max() + 1) + sex[trained], rng)
        train = [trained[fold != k] for k in range(FOLDS)]
        held = [trained[fold == k] for k in range(FOLDS)]
        val = [np.concatenate([rng.permutation(d)[:round(0.2 * len(d))] for d in by_breed(t)]) for t in train]
        pseudo = [np.concatenate([rng.permutation(d)[:len(d) // 2] for d in by_breed(h)]) for h in held]
        known_scores, hits = [], 0
        for k in range(FOLDS):
            dogs, nv = np.r_[novel, held[k]], len(novel)
            main = fit(x, y, train[k])
            p = main.predict_proba(x[clips_of(dogs)])
            conf, ent = dog_scores(p)
            primary.append(pairs(novel, held[k], conf[:nv], conf[nv:]))
            entropy.append(pairs(novel, held[k], ent[:nv], ent[nv:]))
            fake = np.isin(held[k], pseudo[k])
            control.append(pairs(held[k][fake], held[k][~fake], conf[nv:][fake], conf[nv:][~fake]))
            rounds.append(r)
            novelty[0, novel] += conf[:nv]
            novelty[1, held[k]] += conf[nv:]
            scored[0, novel] += 1
            scored[1, held[k]] += 1
            known_scores.append(conf[nv:])
            hits += (main.classes_[p[nv * CLIPS:].argmax(1)] == y[clips_of(held[k])]).sum()

            threshold_model = fit(x, y, np.setdiff1d(train[k], val[k]))
            top = threshold_model.predict_proba(x[clips_of(val[k])]).max(1)
            cut = np.median(top)  # answers half of the validation clips
            coverage.append((top >= cut).mean())
            thresholds.append(cut)
            low = (threshold_model.predict_proba(x[clips_of(dogs)]).max(1) < cut).reshape(-1, CLIPS).sum(1)
            rejected[0, novel] += low[:nv]
            rejected[1, held[k]] += low[nv:]
        per_round[names[r]] = {"novel_dogs": len(novel), "known_dogs": len(trained),
                               "mean_novelty_novel": round(float(novelty[0, novel].mean() / FOLDS), 4),
                               "mean_novelty_known": round(float(np.concatenate(known_scores).mean()), 4),
                               "known_accuracy_4class": round(float(hits / (len(trained) * CLIPS)), 4)}

    # Every dog is novel in one round (5 models) and known once in each of the other 4 rounds.
    assert (scored[0] == FOLDS).all() and (scored[1] == len(np.unique(breed)) - 1).all()
    w, one = dog_weights(breed, boot), np.ones((1, n))

    def summary(groups):
        return {"auroc": round(float(pooled_auc(groups, one)[0]), 4),
                "ci95": rounded(np.percentile(pooled_auc(groups, w), [2.5, 97.5]))}

    def share(row):
        return {"share": round(float(rejected[row].sum() / (scored[row].sum() * CLIPS)), 4),
                "ci95": rounded(np.percentile(w @ rejected[row] / (w @ (scored[row] * CLIPS)), [2.5, 97.5]))}

    sklearn_auc = sum(roc_auc_score(np.r_[np.ones(len(sa)), np.zeros(len(sb))], np.r_[sa, sb]) * len(sa) * len(sb)
                      for *_, sa, sb in primary) / sum(len(a) * len(b) for a, b, *_ in primary)
    assert abs(sklearn_auc - pooled_auc(primary, one)[0]) < 1e-9, "pooled AUROC disagrees with sklearn"
    for r, name in enumerate(names):
        per_round[name].update(summary([g for g, i in zip(primary, rounds) if i == r]))
    difference = novelty[0] / scored[0] - novelty[1] / scored[1]
    first, second = summary(primary), summary(control)
    return {"verdict": verdict(first["ci95"], second["ci95"]),
            "models": len(primary), "fits": 2 * len(primary), "dog_resamples": boot,
            "primary_novelty_auroc": first,
            "pseudo_novel_control": {**second, "contains_0_5": second["ci95"][0] <= 0.5 <= second["ci95"][1]},
            "entropy_auroc": summary(entropy),
            "rejection_at_50pct_validation_coverage": {
                "novel_clips_rejected": share(0), "known_clips_rejected": share(1),
                "validation_coverage_mean": round(float(np.mean(coverage)), 4),
                "threshold_mean_min_max": rounded((np.mean(thresholds), min(thresholds), max(thresholds)))},
            "per_round": per_round,
            "breed_difficulty_novel_minus_trained": {
                "mean": round(float(difference.mean()), 4),
                "ci95": rounded(np.percentile(w @ difference / w.sum(1), [2.5, 97.5])),
                "per_breed": {name: round(float(difference[breed == r].mean()), 4) for r, name in enumerate(names)}},
            "self_check_pooled_auroc_matches_sklearn": True}


def score(folder):
    start = time.time()
    rows, _ = admit(folder)
    x = np.array([features(np.frombuffer(r[4], "<i2").astype(float)) for r in rows])
    names = [sorted({r[column] for r in rows}) for column in (0, 1)]
    breed, sex = (np.array([n.index(r[c]) for r in rows[::CLIPS]]) for c, n in enumerate(names))
    found = run(x, breed, sex, names[0])
    return {"dogs": len(breed), "clips": len(rows), "breed_order": names[0], **found,
            "seconds": round(time.time() - start)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/dogspeak_requirements.txt first\n")
    print(json.dumps(score(args.folder), indent=1))
