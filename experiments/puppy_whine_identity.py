"""Do Beagle puppies keep a recognizable whine profile across four days? Plan:
research/runs/2026-12-22-ext-puppy-whine-identity.md (frozen in 19b16fb).

    python -m experiments.puppy_whine_identity DATABASE_XLSX

DATABASE_XLSX is database.xlsx of Philippe, Massenet and Reby, Zenodo 10.5281/zenodo.19050512
(CC BY 4.0), kept outside Git. The printed JSON is aggregate only: no puppy code, mother name,
file name or date appears. Litters are numbered by size.
"""

import hashlib
import json
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
try:
    import numpy as np
except ImportError:  # the offline CI has no third-party packages; the tests skip
    np = None

SEED, NULL_DRAWS, BOOT_DRAWS = 20261222, 1000, 2000
SHA256 = "2efd361b49f942568cc4bc3acd7904f3865ebc45cd17a03b098e8e52fe011d5f"
ACOUSTIC = ["average_dur_wh", "mean_pitch_vr", "std_deviation_vr", "jitter_local", "shimmer_local",
            "mean_harmonics_to_noise", "entropy_mean", "prop_wh_nlp"]
BEHAVIOUR = ["nbr_wh", "dur_wh", "lat_first_wh"]
INTENSITY = "mean_intensity_dB"


def load(path, extra=()):
    """Eligible rows as (puppy, day, condition, litter, acoustic, behaviour, intensity) arrays.
    `extra` names more columns to return as floats (nan if empty); used by the exploratory checks."""
    with open(path, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != SHA256:
            raise ValueError("database.xlsx does not match the frozen SHA-256")
    import openpyxl
    rows = list(openpyxl.load_workbook(path, read_only=True, data_only=True).worksheets[0].iter_rows(values_only=True))
    head, body = list(rows[0]), [r for r in rows[1:] if any(v is not None for v in r)]
    needed = ACOUSTIC + BEHAVIOUR + [INTENSITY]
    keep = [k for k, r in enumerate(body)
            if r[head.index("nbr_wh")] and all(r[head.index(n)] is not None for n in needed)]
    pick = lambda name: [body[k][head.index(name)] for k in keep]
    puppies, mothers = sorted(set(pick("identity"))), pick("mother_name")
    size = {m: len({p for p, q in zip(pick("identity"), mothers) if q == m}) for m in set(mothers)}
    litters = sorted(size, key=lambda m: (-size[m], sorted(p for p, q in zip(pick("identity"), mothers) if q == m)))
    num = lambda names: np.array([[float(v) for v in vals] for vals in zip(*(pick(n) for n in names))])
    return dict(
        puppy=np.array([puppies.index(p) for p in pick("identity")]),
        day=np.array([int(d) for d in pick("day")]),
        condition=np.array(pick("condition")),
        litter=np.array([litters.index(m) for m in mothers]),
        acoustic=num(ACOUSTIC), behaviour=num(BEHAVIOUR), intensity=num([INTENSITY]),
        extra=np.array([[np.nan if v is None else float(v) for v in vals] for vals in zip(*(pick(n) for n in extra))])
        if extra else None, rows_total=len(body))


def scale(x, clip=3.0):
    x = x / x.std(axis=0)
    return np.clip(x, -clip, clip) if clip else x


def by_cell(x, day, condition):
    """Subtract each day x condition cell mean, divide by the SD of all centred values, clip to +-3."""
    x = x.copy()
    for cell in set(zip(day, condition)):
        rows = (day == cell[0]) & (condition == cell[1])
        x[rows] -= x[rows].mean(axis=0)
    return scale(x)


def residual(x, design):
    beta, *_ = np.linalg.lstsq(design, x, rcond=None)
    return x - design @ beta


def additive(x, day, condition):
    """R2: day and condition main effects removed by least squares, then scaled and clipped."""
    dummies = [day == d for d in sorted(set(day))[1:]] + [condition == c for c in sorted(set(condition))[1:]]
    return scale(residual(x, np.column_stack([np.ones(len(x))] + dummies).astype(float)))


def after_behaviour(x, b):
    """C2: residual of each normalized acoustic feature on [1, normalized behaviour], unit SD."""
    return scale(residual(x, np.column_stack([np.ones(len(x)), b])), clip=None)


def score(x, puppy, day, n, folds=None):
    """Leave one day out. Returns pair sums and counts (n x n, upper triangle) and top-1 hits and trials."""
    pair_sum, pair_n, hits, trials = np.zeros((n, n)), np.zeros((n, n)), 0.0, 0
    for d in folds or sorted(set(day)):
        test = {p: x[k] for k, p in enumerate(puppy) if day[k] == d}
        train = {p: x[(puppy == p) & (day != d)] for p in test}
        ids = sorted(p for p in test if len(train[p]))
        t = np.array([test[p] for p in ids])
        c = np.array([train[p].mean(axis=0) for p in ids])
        dist = ((t[:, None, :] - c[None, :, :]) ** 2).sum(axis=2)
        true = np.diag(dist)[:, None] + np.diag(dist)[None, :]
        swap = dist + dist.T
        outcome = (true < swap) + 0.5 * (true == swap)
        a, b = np.triu_indices(len(ids), 1)
        np.add.at(pair_sum, (np.array(ids)[a], np.array(ids)[b]), outcome[a, b])
        np.add.at(pair_n, (np.array(ids)[a], np.array(ids)[b]), 1)
        hits += (dist.argmin(axis=1) == np.arange(len(ids))).sum()
        trials += len(ids)
    return pair_sum, pair_n, hits, trials


def accuracy(pair_sum, pair_n, mask=None):
    mask = np.ones_like(pair_n, bool) if mask is None else mask
    return pair_sum[mask].sum() / pair_n[mask].sum()


def shuffles(puppy, strata, draws, rng):
    """Puppy labels permuted among the rows of each stratum (a day, or a litter-day)."""
    out = []
    for _ in range(draws):
        p = puppy.copy()
        for s in set(strata):
            rows = np.flatnonzero(strata == s)
            p[rows] = rng.permutation(puppy[rows])
        out.append(p)
    return out


def bootstrap(results, masks, n, draws, rng):
    """Puppy-cluster bootstrap. results: {name: (pair_sum, pair_n)}; masks: {name: mask}.
    Each draw resamples puppies; a pair of distinct draws counts once per copy."""
    sym = {k: (s + s.T, c + c.T) for k, (s, c) in results.items()}
    out = {k: [] for k in results}
    for _ in range(draws):
        w = np.bincount(rng.integers(0, n, n), minlength=n).astype(float)
        for k, (s, c) in sym.items():
            m = masks.get(k)
            s, c = (s, c) if m is None else (s * (m | m.T), c * (m | m.T))
            out[k].append((w @ s @ w) / (w @ c @ w) if w @ c @ w else np.nan)
    return {k: np.array(v) for k, v in out.items()}


def ci(values):
    lo, hi = np.nanpercentile(values, [2.5, 97.5])
    return [round(float(lo), 4), round(float(hi), 4)]


def pvalue(observed, null):
    return (1 + sum(v >= observed - 1e-12 for v in null)) / (1 + len(null))


def run(data, null_draws=NULL_DRAWS, boot_draws=BOOT_DRAWS, seed=SEED):
    rng = np.random.default_rng(seed)
    puppy, day, cond, litter = data["puppy"], data["day"], data["condition"], data["litter"]
    n = puppy.max() + 1
    acoustic = by_cell(data["acoustic"], day, cond)
    behaviour = by_cell(data["behaviour"], day, cond)
    arms = {
        "primary_acoustic": acoustic,
        "C1_behaviour": behaviour,
        "C2_acoustic_after_behaviour": after_behaviour(acoustic, behaviour),
        "R1_with_intensity": by_cell(np.column_stack([data["acoustic"], data["intensity"]]), day, cond),
        "R2_additive_removal": additive(data["acoustic"], day, cond),
    }
    lit = np.array([litter[puppy == p][0] for p in range(n)])
    within = (lit[:, None] == lit[None, :]) & np.triu(np.ones((n, n), bool), 1)
    between = (lit[:, None] != lit[None, :]) & np.triu(np.ones((n, n), bool), 1)

    observed = {k: score(x, puppy, day, n) for k, x in arms.items()}
    day_null = shuffles(puppy, day, null_draws, rng)
    litter_null = shuffles(puppy, litter * 10 + day, null_draws, rng)
    null = {k: [score(x, p, day, n) for p in day_null] for k, x in arms.items()}
    null_within = [accuracy(*score(acoustic, p, day, n)[:2], within) for p in litter_null]

    boot = bootstrap({k: v[:2] for k, v in observed.items()} | {
        "S2_within_litter": observed["primary_acoustic"][:2], "S3_between_litter": observed["primary_acoustic"][:2]},
        {"S2_within_litter": within, "S3_between_litter": between}, n, boot_draws, rng)

    out = {"rows_in_table": data["rows_total"], "rows_eligible": int(len(puppy)), "puppies": int(n),
           "litter_sizes": [int((lit == k).sum()) for k in range(lit.max() + 1)],
           "features": {"acoustic": ACOUSTIC, "behaviour": BEHAVIOUR, "R1_added": [INTENSITY]},
           "seed": seed, "null_draws": null_draws, "bootstrap_draws": boot_draws, "arms": {}}
    for k, (s, c, hits, trials) in observed.items():
        acc = accuracy(s, c)
        out["arms"][k] = {
            "pairwise_accuracy": round(float(acc), 4), "comparisons": int(c.sum()),
            "ci95": ci(boot[k]), "p": round(pvalue(acc, [accuracy(*r[:2]) for r in null[k]]), 4),
            "null_mean": round(float(np.mean([accuracy(*r[:2]) for r in null[k]])), 4),
            "top1": round(float(hits / trials), 4), "top1_trials": int(trials),
            "top1_chance": round(float(np.mean([1 / len(set(puppy[day == d])) for d in sorted(set(day))])), 4),
            "top1_p": round(pvalue(hits / trials, [r[2] / r[3] for r in null[k]]), 4),
        }
    primary = observed["primary_acoustic"]
    w_acc = accuracy(*primary[:2], within)
    out["S2_within_litter"] = {"pairwise_accuracy": round(float(w_acc), 4), "pairs": int(within[primary[1] > 0].sum()),
                               "comparisons": int(primary[1][within].sum()), "ci95": ci(boot["S2_within_litter"]),
                               "p_litter_day_shuffle": round(pvalue(w_acc, null_within), 4),
                               "null_mean": round(float(np.mean(null_within)), 4)}
    b_acc = accuracy(*primary[:2], between)
    out["S3_between_litter"] = {"pairwise_accuracy": round(float(b_acc), 4), "comparisons": int(primary[1][between].sum()),
                                "ci95": ci(boot["S3_between_litter"])}
    diff = boot["primary_acoustic"] - boot["C1_behaviour"]
    out["C1_acoustic_minus_behaviour"] = {
        "difference": round(float(accuracy(*primary[:2]) - accuracy(*observed["C1_behaviour"][:2])), 4), "ci95": ci(diff)}
    out["per_fold_primary"] = {f"day_{d}": round(float(accuracy(*score(acoustic, puppy, day, n, [d])[:2])), 4)
                               for d in sorted(set(day))}
    a = out["arms"]["primary_acoustic"]
    supported = a["p"] < 0.05 and a["ci95"][0] > 0.5
    out["verdict"] = ("supported within scope" if supported else
                      "contradicted" if a["ci95"][1] < 0.6 else "inconclusive")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(json.dumps(run(load(sys.argv[1])), indent=1))
