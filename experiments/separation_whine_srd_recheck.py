"""T-60 second route: recompute the primary and checks 4 to 7 without the harness (a self-check).

Shares no code with separation_whine_srd.py. Reads the sheet with openpyxl, applies the frozen eligibility row by
row, fits each fold by plain Newton steps, ranks for the AUC and draws its own bootstrap (another seed). Only the
fold generator is the same scikit-learn call, so the point estimates can be compared. It also repeats the primary on
20 splits made by hand from another seed. Aggregates only.

Usage: python experiments/separation_whine_srd_recheck.py MOESM2_PATH --out OUT.json
"""
import argparse
import hashlib
import json
import math

import numpy as np
from openpyxl import load_workbook
from scipy.stats import rankdata
from sklearn.model_selection import RepeatedStratifiedKFold

SHA256 = "f8e9fc16afda883f11975e49fef26c5eaf162b324369ca671975abaead57188a"
BEHAVIOUR = ["PC1: chair/move", "PC2: escape", "PC3: chair proximity", "PC4: tail-wagging/other vocalisations",
             "PC5: sitting"]


def number(v):
    return float(v) if isinstance(v, (int, float)) and not math.isnan(v) else None


def read(path):
    """One dict per dog with an owner answer and a complete baseline."""
    rows = load_workbook(path, read_only=True, data_only=True)["Dataset"].iter_rows(values_only=True)
    head, dogs = next(rows), []
    for row in rows:
        r = dict(zip(head, row))
        base = [number(r["age"]), {"Male": 1.0, "Female": 0.0}.get(r["sex"]), {"Yes": 1.0, "No": 0.0}.get(r["neut"])]
        base += [number(r[c]) for c in BEHAVIOUR]
        if r["SRD"] not in ("Yes", "No") or None in base:
            continue
        count = number(r["number of f0 whines"])
        dogs.append({"y": int(r["SRD"] == "Yes"), "base": base, "f0": number(r["f0 whines"]) == 1,
                     "whining": {"yes": 1.0, "no": 0.0}.get(r["whining"]), "nlp": number(r["NLP occurrence"]),
                     "hnr": number(r["HNR"]), "five": [None if count is None else math.log(1 + count)] +
                     [number(r[c]) for c in ("NLP occurrence", "NLP ratio", "jitter", "entropy")]})
    return dogs


def newton(x, y):
    """L2 logistic regression, C = 1, free intercept, on standardised inputs. Returns a scoring function."""
    m, sd = x.mean(axis=0), x.std(axis=0)
    z = np.c_[np.ones(len(x)), (x - m) / sd]
    beta, penalty = np.zeros(z.shape[1]), np.r_[0.0, np.ones(x.shape[1])]
    for _ in range(50):
        p = 1 / (1 + np.exp(-z @ beta))
        step = np.linalg.solve((z.T * (p * (1 - p))) @ z + np.diag(penalty), z.T @ (p - y) + penalty * beta)
        beta = beta - step
        if abs(step).max() < 1e-10:
            return lambda v: np.c_[np.ones(len(v)), (v - m) / sd] @ beta
    raise RuntimeError("no convergence")


def auc(score, y):
    n1 = y.sum()
    return (rankdata(score)[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(y) - n1))


def same_folds(y):
    split = list(RepeatedStratifiedKFold(n_splits=5, n_repeats=20, random_state=20261222).split(y, y))
    return [[held for _, held in split[i:i + 5]] for i in range(0, 100, 5)]


def other_folds(y, seed=1):
    """Shuffle each class and deal the dogs into five folds."""
    rng, out = np.random.default_rng(seed), []
    for _ in range(20):
        order = np.concatenate([rng.permutation(np.flatnonzero(y == k)) for k in (0, 1)])
        out.append([order[i::5] for i in range(5)])
    return out


def held_out(x, y, repeats):
    """Held-out probabilities, one row per repeat: folds are pooled, so the scale must be the probability."""
    p = np.zeros((len(repeats), len(y)))
    for r, folds in enumerate(repeats):
        for held in folds:
            train = np.setdiff1d(np.arange(len(y)), held)
            p[r, held] = 1 / (1 + np.exp(-newton(x[train], y[train])(x[held])))
    return p


def compare(dogs, extra, folds=same_folds, draws=0):
    y = np.array([d["y"] for d in dogs])
    base = np.array([d["base"] for d in dogs])
    full = np.c_[base, np.array([extra(d) for d in dogs])]
    repeats = folds(y)
    pb, pf = held_out(base, y, repeats), held_out(full, y, repeats)

    def gain(i):
        return np.mean([auc(f[i], y[i]) - auc(b[i], y[i]) for b, f in zip(pb, pf)])
    every = np.arange(len(y))
    out = {"dogs": len(y), "srd_yes": int(y.sum()), "auc_baseline": np.mean([auc(b, y) for b in pb]),
           "auc_full": np.mean([auc(f, y) for f in pf]), "delta": gain(every)}
    if draws:
        rng = np.random.default_rng(7)
        yes, no = np.flatnonzero(y == 1), np.flatnonzero(y == 0)
        boot = [gain(np.r_[rng.choice(yes, len(yes)), rng.choice(no, len(no))]) for _ in range(draws)]
        out["delta_interval_95"] = [float(v) for v in np.percentile(boot, [2.5, 97.5])]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("moesm2")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with open(a.moesm2, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != SHA256:
            raise SystemExit("input SHA-256 does not match the pinned file")
    dogs = read(a.moesm2)
    five = [d for d in dogs if d["f0"] and None not in d["five"]]
    six = [d for d in five if d["hnr"] is not None]
    y = np.array([d["y"] for d in six])
    whines = np.array([d["five"] + [d["hnr"]] for d in six])
    out = {"input_sha256": SHA256, "scope": "second route by the same agent, a self-check, not a replication",
           "primary": compare(six, lambda d: d["five"] + [d["hnr"]], draws=2000),
           "primary_other_folds": compare(six, lambda d: d["five"] + [d["hnr"]], folds=other_folds),
           "check4_nlp_occurrence_only": compare(six, lambda d: [d["nlp"]]),
           "check5_whines_alone_auc": np.mean([auc(p, y) for p in held_out(whines, y, same_folds(y))]),
           "check6_whining_at_all": compare([d for d in dogs if d["whining"] is not None], lambda d: [d["whining"]]),
           "check7_without_hnr": compare(five, lambda d: d["five"])}
    out = json.loads(json.dumps(out, default=float), parse_float=lambda v: round(float(v), 4))
    with open(a.out, "w") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
