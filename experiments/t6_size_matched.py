"""Can husky and pitbull, two breeds of similar size, be told apart on unheard DogSpeak dogs?
Frozen plan: research/runs/2026-12-22-t6-size-matched-breeds.md

    python -I experiments/t6_size_matched.py DOGSPEAK_DIR OUT.json

DOGSPEAK_DIR is the folder T-6's fetch step filled, kept outside Git. OUT.json is aggregate only:
counts, AUCs and intervals; no dog ID, file name, feature, prediction or model.
"""

import json
import platform
import sys
from multiprocessing import Pool
from pathlib import Path

if not __package__:  # python -I leaves the repository off sys.path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# imported first: it caps BLAS threads before numpy loads, and np is None without numpy
from experiments import dogspeak_split_audit as d
from experiments.dogspeak_split_audit import CLIPS, DRAWS, FOLDS, SEED, admit, dog_folds, features, np, shuffled

BREEDS = ("chihuahua", "german shepherd", "husky", "pitbull")
PAIRS = {"matched": ("husky", "pitbull"), "mismatched": ("chihuahua", "german shepherd")}
PER_BREED, PER_SEX, RESAMPLES, SHUFFLES, PROCESSES = 20, 10, 10000, 1000, 2


def subsample(breed, sex, rng):
    """Indices of PER_BREED dogs per breed: PER_SEX per sex, or all of a short sex and the rest from the other."""
    keep = []
    for b in sorted(set(breed)):
        cells = [np.flatnonzero((breed == b) & (sex == s)) for s in sorted(set(sex))]
        take = [min(PER_SEX, len(c)) for c in cells]
        for i, c in enumerate(cells):
            take[i] = min(len(c), PER_BREED - sum(take) + take[i])
        if sum(take) != PER_BREED:
            raise ValueError("too few dogs in a breed")
        keep += [i for c, k in zip(cells, take) for i in rng.choice(c, k, replace=False)]
    return np.sort(keep)


def held_out(x, label, sex, seed):
    """Held-out probability of the second breed for every clip; whole dogs per fold."""
    fold = np.repeat(dog_folds(label * (sex.max() + 1) + sex, np.random.default_rng(seed)), CLIPS)
    y, p = np.repeat(label, CLIPS), np.empty(len(x))
    for f in range(FOLDS):
        model = d.make_pipeline(d.StandardScaler(), d.LogisticRegression(class_weight="balanced", max_iter=5000))
        p[fold == f] = model.fit(x[fold != f], y[fold != f]).predict_proba(x[fold == f])[:, 1]
    return p


def wins(score, label):
    """Second-breed x first-breed matrix: 1 if the second-breed dog scores higher, 0.5 for a tie."""
    a, b = score[label == 1][:, None], score[label == 0][None, :]
    return (a > b) + 0.5 * (a == b)


def resampled(label, mean_wins, rng):
    """Dog AUC with dogs resampled within breed; the same dogs in every fold draw."""
    pos, neg = (rng.multinomial(n, np.full(n, 1 / n), RESAMPLES) for n in mean_wins.shape)
    return np.einsum("bi,ij,bj->b", pos, mean_wins, neg, optimize=True) / mean_wins.size


def _null(task):
    x, label, sex, seed = task
    first, second = seed.spawn(2)
    fake = shuffled(label, sex, np.random.default_rng(first))
    return wins(held_out(x, fake, sex, second).reshape(-1, CLIPS).mean(1), fake).mean()


def rounded(values):
    return [round(float(v), 4) for v in values]


def pair(pool, x, label, sex, rng, shuffles):
    probs = np.array(pool.starmap(held_out, [(x, label, sex, s) for s in range(SEED, SEED + DRAWS)]))
    table = np.array([wins(p.reshape(-1, CLIPS).mean(1), label) for p in probs])
    dog, boot = table.mean((1, 2)), resampled(label, table.mean(0), rng)
    y = np.repeat(label, CLIPS)
    clip = np.array([wins(p, y).mean() for p in probs])
    found = {"dogs": [int((label == 0).sum()), int((label == 1).sum())],
             "dogs_by_sex": [[int(((label == c) & (sex == s)).sum()) for s in (0, 1)] for c in (0, 1)],
             "dog_auc": round(float(dog.mean()), 4), "ci95": rounded(np.percentile(boot, [2.5, 97.5])),
             "dog_auc_fold_draw_min_max": rounded((dog.min(), dog.max())),
             "clip_auc": round(float(clip.mean()), 4),
             "clip_auc_fold_draw_min_max": rounded((clip.min(), clip.max()))}
    if shuffles:
        seeds = np.random.SeedSequence(SEED).spawn(shuffles)
        null = np.array(pool.map(_null, [(x, label, sex, s) for s in seeds], 25))
        found |= {"p": round(float((1 + (null >= dog.mean()).sum()) / (1 + shuffles)), 4),
                  "shuffled_mean": round(float(null.mean()), 4),
                  "shuffled_range95": rounded(np.percentile(null, [2.5, 97.5]))}
    return found, boot


def verdict(matched, p, mismatched):
    """Frozen rule; the second branch was renamed by Amendment 1, thresholds unchanged."""
    if matched[0] > 0.55 and p < 0.05:
        return "size-only contradicted"
    if matched[0] <= 0.5 <= matched[1] < 0.6 and mismatched[0] > 0.6:
        return "consistent with size-only"
    return "inconclusive"


def score(folder, shuffles=SHUFFLES, processes=PROCESSES):
    rows = [r for r in admit(folder)[0] if r[0] in BREEDS]
    breed = np.array([r[0] for r in rows[::CLIPS]])
    sex_names = sorted({r[1] for r in rows})
    sex = np.array([sex_names.index(r[1]) for r in rows[::CLIPS]])
    x = np.array([features(np.frombuffer(r[4], "<i2").astype(float)) for r in rows])
    x = x.reshape(len(breed), CLIPS, -1)
    keep = subsample(breed, sex, np.random.default_rng(SEED))
    rng, out, boots = np.random.default_rng(SEED), {}, {}
    with Pool(processes) as pool:
        for scope, dogs in (("subsample", keep), ("all_eligible_no_null", np.arange(len(breed)))):
            for name, (first, second) in PAIRS.items():
                d = dogs[np.isin(breed[dogs], (first, second))]
                out[f"{name}_{scope}"], boots[name, scope] = pair(
                    pool, x[d].reshape(-1, x.shape[2]), (breed[d] == second).astype(int), sex[d], rng,
                    shuffles if scope == "subsample" else 0)
    matched, mismatched = out["matched_subsample"], out["mismatched_subsample"]
    gap = boots["mismatched", "subsample"] - boots["matched", "subsample"]
    return {"pairs_first_vs_second_breed": PAIRS, "sex_order": sex_names,
            "eligible_dogs": len(breed), "eligible_clips": len(rows), "clips_per_dog": CLIPS,
            "verdict": verdict(matched["ci95"], matched["p"], mismatched["ci95"]),
            **out, "mismatched_minus_matched_dog_auc": round(mismatched["dog_auc"] - matched["dog_auc"], 4),
            "mismatched_minus_matched_ci95": rounded(np.percentile(gap, [2.5, 97.5])),
            "settings": {"seed": SEED, "fold_draws": DRAWS, "folds": FOLDS, "dog_resamples": RESAMPLES,
                         "shuffles": shuffles, "processes": processes, "python": platform.python_version(),
                         "numpy": np.__version__, "scikit_learn": sys.modules["sklearn"].__version__}}


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    if np is None:
        sys.exit("error: install experiments/dogspeak_requirements.txt first")
    result = score(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({k: result[k] for k in ("verdict", "matched_subsample", "mismatched_subsample")}, indent=1))
