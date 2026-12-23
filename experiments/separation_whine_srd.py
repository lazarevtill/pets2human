"""T-60: do whine measures add held-out discrimination of owner-reported separation problems?

Frozen plan: research/runs/2026-12-22-ext-separation-whine-srd.md, with its amendments. The input is the
public table of Marx et al. 2021 (Sci Rep 11:4468, CC BY 4.0). Three modes:

  audit  eligibility and label counts only, no model (the default)
  power  added before scoring: how large a gain could this sample detect? Uses the inputs and the class
         sizes; the owners' real answers are never paired with the inputs
  score  the frozen comparison and checks 1 to 7

Only aggregates are written: no dog IDs, breeds, per-dog rows, predictions or fitted models.

Usage: python experiments/separation_whine_srd.py MOESM2_PATH --out OUT.json [--mode audit|power|score]
"""
import argparse
import hashlib
import json
import platform
import sys

import numpy as np
import pandas as pd
import scipy.special
import sklearn
from joblib import Parallel, delayed
from scipy.optimize import brentq
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SHA256 = "f8e9fc16afda883f11975e49fef26c5eaf162b324369ca671975abaead57188a"
MIN_DOGS, MIN_CLASS = 60, 10
PCS = ["PC1: chair/move", "PC2: escape", "PC3: chair proximity",
       "PC4: tail-wagging/other vocalisations", "PC5: sitting"]
BASE = ["age", "male", "neutered"] + PCS
WHINE = ["number of f0 whines", "NLP occurrence", "NLP ratio", "HNR", "jitter", "entropy"]
YES_NO = {"Yes": 1, "No": 0}
SEED, FOLDS, REPEATS, DRAWS, SHUFFLES, REFITS = 20261222, 5, 20, 2000, 200, 500
USEFUL = 0.05  # the plan's smallest useful AUC gain
SIMS, BASE_AUCS, GAINS = 100, (0.60, 0.75), (0.0, 0.05, 0.10, 0.15, 0.20)  # power only
JOBS = 2


def code(series, levels):
    """Map a categorical column to 0/1 (or NaN); an unknown non-missing level is an error."""
    bad = set(series.dropna()) - set(levels)
    if bad:
        raise ValueError(f"unexpected levels in {series.name}: {sorted(map(str, bad))}")
    return series.map(levels).astype(float)


def columns(df):
    """Coded columns, one row per dog."""
    d = pd.DataFrame({
        "srd": code(df["SRD"], YES_NO), "male": code(df["sex"], {"Male": 1, "Female": 0}),
        "neutered": code(df["neut"], YES_NO), "age": pd.to_numeric(df["age"]),
        "f0": pd.to_numeric(df["f0 whines"]),
        "whining": code(df["whining"], {"yes": 1, "no": 0, "wav missing": np.nan}),
    })
    for c in PCS + WHINE:
        d[c] = pd.to_numeric(df[c])
    if set(d["NLP occurrence"].dropna()) - {0, 1}:
        raise ValueError("NLP occurrence is not 0/1")
    return d


def prepare(df):
    """Frozen eligibility. Returns (primary dogs, all dogs with whining known, exclusions by first failing reason)."""
    d = columns(df)
    reasons = [("SRD missing", d["srd"].isna()),
               ("age, sex, neuter or behaviour score missing", d[BASE].isna().any(axis=1)),
               ("f0 whines not 1", d["f0"] != 1),
               ("a whine measure missing", d[WHINE].isna().any(axis=1))]
    keep, excluded = pd.Series(True, index=d.index), {}
    for name, bad in reasons:
        if name == "f0 whines not 1":
            excluded["of which f0 cell blank"] = int((keep & d["f0"].isna()).sum())
        if name == "a whine measure missing":
            excluded["of which missing, per measure"] = {c: int((keep & d[c].isna()).sum()) for c in WHINE}
        excluded[name] = int((keep & bad).sum())
        keep &= ~bad
    every = d["srd"].notna() & d[BASE].notna().all(axis=1) & d["whining"].notna()
    return d[keep], d[every], excluded


def hnr_exclusion(d):
    """Label-free description of the dogs the HNR rule drops (SRD is used only through its missingness)."""
    passed = d[d["srd"].notna() & d[BASE].notna().all(axis=1) & (d["f0"] == 1)]
    gap = passed["HNR"].isna()
    others = [c for c in WHINE if c != "HNR"]

    def side(x):
        return {"dogs": int(len(x)), "median_f0_whines": float(x["number of f0 whines"].median()),
                "nlp_yes": int((x["NLP occurrence"] == 1).sum())}
    return {"dogs_with_f0_whines": int((d["f0"] == 1).sum()),
            "of_which_hnr_missing": int(((d["f0"] == 1) & d["HNR"].isna()).sum()),
            "passing_first_three_rules": int(len(passed)),
            "hnr_missing_only": int((gap & passed[others].notna().all(axis=1)).sum()),
            "hnr_missing": side(passed[gap]), "hnr_present": side(passed[~gap]),
            "eligible_without_nlp": int((passed[WHINE].notna().all(axis=1) & (passed["NLP occurrence"] == 0)).sum()),
            "check7_dogs": int(passed[others].notna().all(axis=1).sum())}


def counts(y):
    y = np.asarray(y, int)
    return {"dogs": int(len(y)), "srd_yes": int(y.sum()), "srd_no": int(len(y) - y.sum()),
            "prior_yes": round(float(y.mean()), 4) if len(y) else None}


def audit(df):
    primary, every, excluded = prepare(df)
    y = primary["srd"]
    passes = len(y) >= MIN_DOGS and min(y.sum(), len(y) - y.sum()) >= MIN_CLASS
    return {"rows": int(len(df)), "unique_dog_ids": int(df["Dog ID"].nunique()),
            "missing_dog_ids": int(df["Dog ID"].isna().sum()),
            "exact_duplicate_rows_without_id": int(df.drop(columns=["Dog ID"]).duplicated().sum()),
            "excluded_by_first_reason": excluded, "eligible": counts(y),
            "check6_all_dogs_with_whining_known": counts(every["srd"]) | {"whining_yes": int(every["whining"].sum())},
            "label_free_hnr_exclusion": hnr_exclusion(columns(df)),
            "stop_rule_passes": bool(passes)}


def inputs(d, cols):
    """Model inputs; the whine count enters as log(1 + count)."""
    x = d[cols].astype(float).copy()
    if "number of f0 whines" in cols:
        x["number of f0 whines"] = np.log1p(x["number of f0 whines"])
    return x.to_numpy()


def fit(x, y, c):
    return make_pipeline(StandardScaler(), LogisticRegression(C=c, solver="lbfgs", max_iter=5000)).fit(x, y)


def folds(y):
    """The same y gives the same folds, whatever the model."""
    return RepeatedStratifiedKFold(n_splits=FOLDS, n_repeats=REPEATS, random_state=SEED).split(y, y)


def out_of_fold(x, y, c=1.0):
    """Held-out probability of a reported problem, one row per repeat."""
    p = np.full((REPEATS, len(y)), np.nan)
    for i, (train, held) in enumerate(folds(y)):
        p[i // FOLDS, held] = fit(x[train], y[train], c).predict_proba(x[held])[:, 1]
    return p


def wins(p, y):
    """Repeats x yes-dogs x no-dogs: 1 if the yes-dog ranks higher, 0.5 for a tie. The mean is the AUC."""
    yes, no = p[:, y == 1][:, :, None], p[:, y == 0][:, None, :]
    return (yes > no) + 0.5 * (yes == no)


def interval(w):
    """Amendment 2: resample dogs once per draw within each class, use them in all repeats, average."""
    rng, (a, b), w = np.random.default_rng(SEED), w.shape[1:], w.mean(axis=0)
    yes = rng.multinomial(a, np.full(a, 1 / a), DRAWS)
    no = rng.multinomial(b, np.full(b, 1 / b), DRAWS)
    return np.percentile(((yes @ w) * no).sum(axis=1) / (a * b), [2.5, 97.5])


def estimate(w):
    return {"mean": round(float(w.mean()), 4), "interval_95": [round(float(v), 4) for v in interval(w)]}


def compare(d, base, full, c=1.0):
    y = d["srd"].to_numpy(int)
    wb, wf = (wins(out_of_fold(inputs(d, cols), y, c), y) for cols in (base, full))
    per_repeat = (wf - wb).mean(axis=(1, 2))
    return {**counts(y), "auc_baseline": estimate(wb), "auc_full": estimate(wf), "delta": estimate(wf - wb),
            "delta_over_repeats_min_max": [round(float(v), 4) for v in (per_repeat.min(), per_repeat.max())]}


def delta(xb, xf, y):
    return float(wins(out_of_fold(xf, y), y).mean() - wins(out_of_fold(xb, y), y).mean())


def verdict(value, low, high):
    """The frozen table, read from the top."""
    if value >= USEFUL and low > 0:
        return "Supported"
    return "Contradicted" if high < USEFUL else "Inconclusive"


def shuffle_check(xb, xf, y, observed):
    """Check 1: the whole primary pipeline, folds included, on shuffled answers."""
    rng = np.random.default_rng(SEED)
    null = np.array(Parallel(JOBS)(delayed(delta)(xb, xf, rng.permutation(y)) for _ in range(SHUFFLES)))
    return {"shuffles": SHUFFLES, "at_least_observed": int((null >= observed).sum()),
            "p_one_sided": round((1 + int((null >= observed).sum())) / (SHUFFLES + 1), 4),
            "null_mean": round(float(null.mean()), 4),
            "null_2.5_97.5": [round(float(v), 4) for v in np.percentile(null, [2.5, 97.5])]}


def refit_check(xb, xf, y):
    """Check 2: fit both models on a stratified bootstrap sample, score the dogs left out."""
    rng, values = np.random.default_rng(SEED), []
    for _ in range(REFITS):
        take = np.concatenate([rng.choice(np.flatnonzero(y == k), (y == k).sum()) for k in (1, 0)])
        out = np.setdiff1d(np.arange(len(y)), take)
        wb, wf = (wins(fit(x[take], y[take], 1.0).predict_proba(x[out])[None, :, 1], y[out]) for x in (xb, xf))
        values.append((wf - wb).mean())
    return {"refits": REFITS, "delta_mean": round(float(np.mean(values)), 4),
            "delta_2.5_97.5": [round(float(v), 4) for v in np.percentile(values, [2.5, 97.5])]}


def score(df):
    if not audit(df)["stop_rule_passes"]:
        return {"verdict": "Inconclusive", "reason": "stop rule: too few eligible dogs, no model fitted"}
    d, every, _ = prepare(df)
    full, y = BASE + WHINE, d["srd"].to_numpy(int)
    xb, xf = inputs(d, BASE), inputs(d, full)
    no_hnr = [c for c in WHINE if c != "HNR"]
    coded = columns(df)
    wider = coded[coded["srd"].notna() & (coded["f0"] == 1) & coded[BASE + no_hnr].notna().all(axis=1)]
    primary, observed = compare(d, BASE, full), delta(xb, xf, y)
    low, high = primary["delta"]["interval_95"]
    ww = wins(out_of_fold(inputs(d, WHINE), y), y)
    return {"verdict": verdict(primary["delta"]["mean"], low, high),
            "falsifier_met": bool(low <= 0 <= high or primary["delta"]["mean"] < USEFUL),
            "primary": primary,
            "check1_label_shuffle": shuffle_check(xb, xf, y, observed),
            "check2_out_of_bag_refit": refit_check(xb, xf, y),
            "check3_regularisation": {f"C={c}": compare(d, BASE, full, c) for c in (0.1, 10)},
            "check4_nlp_occurrence_only": compare(d, BASE, BASE + ["NLP occurrence"]),
            "check5_whines_alone": {**counts(y), "auc": estimate(ww)},
            "check6_whining_at_all": compare(every, BASE, BASE + ["whining"]),
            "check7_without_hnr": compare(wider, BASE, BASE + no_hnr)}


def expected_auc(s, p):
    """AUC of ranking s when dog i is a yes with probability p[i]: every pair of dogs weighted by its chance."""
    pair = np.outer(p, 1 - p)
    np.fill_diagonal(pair, 0)
    return float((pair * ((s[:, None] > s) + 0.5 * (s[:, None] == s))).sum() / pair.sum())


def planted(xb, xf, prior, base_auc, gain, rng):
    """Answers for the real dogs' inputs from a logistic model with a chosen true gain (power mode).

    The true gain is the AUC of the model's own score minus that of its baseline part. The baseline part and
    the whine part are random directions; the whine part is made linearly independent of the baseline inputs.
    """
    zb = (xb - xb.mean(0)) / xb.std(0)
    zw = xf[:, xb.shape[1]:]
    zw = (zw - zw.mean(0)) / zw.std(0) @ rng.standard_normal(zw.shape[1])
    b = zb @ rng.standard_normal(zb.shape[1])
    ones = np.c_[np.ones(len(zb)), zb]
    w = zw - ones @ np.linalg.lstsq(ones, zw, rcond=None)[0]
    b, w = b / b.std(), w / w.std()

    def chance(eta):
        return scipy.special.expit(eta + brentq(lambda a: scipy.special.expit(eta + a).mean() - prior, -80, 80))
    kb = brentq(lambda k: expected_auc(b, chance(k * b)) - base_auc, 0, 20)

    def excess(k):
        p = chance(kb * b + k * w)
        return expected_auc(kb * b + k * w, p) - expected_auc(b, p) - gain
    p = chance(kb * b + (brentq(excess, 0, 40, xtol=1e-4) if gain else 0) * w)
    yes = round(prior * len(p))
    while True:
        y = (rng.random(len(p)) < p).astype(int)
        if y.sum() == yes:
            return y


def newton_out_of_fold(x, y):
    """out_of_fold at C = 1 with all folds solved together by Newton steps. Power mode only, for speed."""
    train = np.ones((FOLDS * REPEATS, len(y)))
    for i, (_, held) in enumerate(folds(y)):
        train[i, held] = 0
    n = train.sum(axis=1, keepdims=True)
    mean = train @ x / n
    sd = np.sqrt(train @ x**2 / n - mean**2)
    z = np.concatenate([np.ones((*train.shape, 1)), (x - mean[:, None]) / sd[:, None]], axis=2)
    ridge = np.eye(z.shape[2])
    ridge[0, 0] = 0  # the intercept is not penalised
    beta = np.zeros((len(z), z.shape[2], 1))
    for _ in range(30):
        p = scipy.special.expit(z @ beta)
        grad = z.transpose(0, 2, 1) @ (train[..., None] * (p - y[:, None])) + ridge @ beta
        step = np.linalg.solve(z.transpose(0, 2, 1) @ (z * train[..., None] * p * (1 - p)) + ridge, grad)
        beta -= step
        if np.abs(step).max() < 1e-8:
            break
    else:
        raise RuntimeError("Newton steps did not converge")
    p = np.where(train == 0, scipy.special.expit(z @ beta)[..., 0], 0)
    return p.reshape(REPEATS, FOLDS, -1).sum(axis=1)


def simulate(xb, xf, prior, base_auc, gain, seed):
    y = planted(xb, xf, prior, base_auc, gain, np.random.default_rng(seed))
    w = wins(newton_out_of_fold(xf, y), y) - wins(newton_out_of_fold(xb, y), y)
    low, high = interval(w)
    return w.mean(), low, high


def power(df):
    d, _, _ = prepare(df)
    xb, xf, prior = inputs(d, BASE), inputs(d, BASE + WHINE), float(d["srd"].mean())
    rows = []
    for i, base_auc in enumerate(BASE_AUCS):
        for j, gain in enumerate(GAINS):
            r = np.array(Parallel(JOBS)(delayed(simulate)(xb, xf, prior, base_auc, gain, [SEED, i, j, k])
                                        for k in range(SIMS)))
            v = [verdict(*x) for x in r]
            rows.append({"true_baseline_auc_without_whines": base_auc, "true_gain": gain,
                         **{k.lower(): round(v.count(k) / SIMS, 3) for k in ("Supported", "Contradicted", "Inconclusive")},
                         "mean_measured_delta": round(float(r[:, 0].mean()), 4),
                         "median_interval_width": round(float(np.median(r[:, 2] - r[:, 1])), 4)})
            print(rows[-1], file=sys.stderr, flush=True)
    return {"dogs": len(d), "simulations_per_row": SIMS, "rows": rows}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("moesm2")
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", choices=("audit", "power", "score"), default="audit")
    a = ap.parse_args(argv)
    with open(a.moesm2, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    if digest != SHA256:
        sys.exit(f"input SHA-256 {digest} does not match the pinned {SHA256}")
    versions = {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__}
    if a.mode != "audit":
        versions |= {"scipy": scipy.__version__, "scikit-learn": sklearn.__version__}
    scope, run = {"audit": ("eligibility and label audit only; no model fitted", audit),
                  "power": ("added before scoring: simulated answers only, the owners' answers are not used beyond "
                            "eligibility and class sizes", power),
                  "score": ("the frozen primary comparison and checks 1 to 7", score)}[a.mode]
    out = {"input_sha256": digest, "scope": scope, "versions": versions,
           **run(pd.read_excel(a.moesm2, sheet_name="Dataset"))}
    with open(a.out, "w") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
