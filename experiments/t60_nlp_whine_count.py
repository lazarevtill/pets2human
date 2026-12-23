"""T-60: does the NLP-occurrence link to owner-reported separation problems survive whine-count strata?

Applies the frozen plan in research/runs/2026-12-23-t60-nlp-whine-count.md to the public per-dog table
of Marx et al. 2021 (Sci Rep 11:4468, CC BY 4.0). Mantel-Haenszel odds ratio of NLP occurrence by the
owner's yes/no report within quantile strata of the number of f0 whines, a within-stratum permutation
test, a within-stratum dog bootstrap and an exact conditional p as a second route. No model is fitted.
Only aggregate counts are written; no dog IDs, breeds or per-dog rows.

Usage: python -I experiments/t60_nlp_whine_count.py MOESM2_PATH --out OUT.json
"""
import argparse
import hashlib
import json
import platform
import sys

import numpy as np
import pandas as pd
import scipy
from scipy import stats

SHA256 = "f8e9fc16afda883f11975e49fef26c5eaf162b324369ca671975abaead57188a"
SEED, N_PERM, N_BOOT, MAX_UNDEFINED = 20261223, 10_000, 2_000, 50
MIN_DOGS, MIN_CLASS, MIN_NO_NLP = 60, 10, 10
QUINTILES, TERTILES, DECILES = [0.2, 0.4, 0.6, 0.8], [1 / 3, 2 / 3], [k / 10 for k in range(1, 10)]
YES_NO = {"Yes": 1, "No": 0}


def code(series, levels):
    """Map a categorical column to 0/1 (NaN if blank); an unknown level is an error."""
    bad = set(series.dropna()) - set(levels)
    if bad:
        raise ValueError(f"unexpected levels in {series.name}: {sorted(map(str, bad))}")
    return series.map(levels).astype(float)


def eligible(df):
    """Frozen eligibility. Returns (eligible dogs, exclusions counted under the first failing rule)."""
    if df["Dog ID"].duplicated().any():
        raise ValueError("Dog ID repeats: one row per dog is required")
    srd = code(df["SRD"], YES_NO)
    count = pd.to_numeric(df["number of f0 whines"])
    nlp = pd.to_numeric(df["NLP occurrence"])
    rules = [("SRD not Yes or No", srd.isna()),
             ("f0 whines not 1", pd.to_numeric(df["f0 whines"]) != 1),
             ("number of f0 whines missing or below 1", ~(count >= 1)),
             ("NLP occurrence not 0 or 1", ~nlp.isin([0, 1]))]
    keep, excluded = pd.Series(True, index=df.index), {}
    for name, bad in rules:
        excluded[name] = int((keep & bad).sum())
        keep &= ~bad
    d = pd.DataFrame({"srd": srd, "count": count, "nlp": nlp, "neut": code(df["neut"], YES_NO),
                      "ratio": pd.to_numeric(df["NLP ratio"])})[keep]
    return d.reset_index(drop=True), excluded


def strata(counts, probs):
    """Label-free quantile strata: a dog's stratum is the number of distinct edges strictly below its count."""
    edges = np.unique(np.quantile(counts, probs))
    return np.searchsorted(edges, counts, side="left"), edges


def tables(y, x, s):
    """Per-stratum 2x2 counts (a, b, c, d) = (yes NLP, yes no NLP, no NLP, no no NLP)."""
    return {int(k): [int(np.sum(y[m] & x[m])), int(np.sum(y[m] & ~x[m])),
                     int(np.sum(~y[m] & x[m])), int(np.sum(~y[m] & ~x[m]))]
            for k in np.unique(s) for m in [s == k]}


def mh_or(y, x, s):
    """Mantel-Haenszel OR; strata missing a level carry no information; 0.5 added to an informative
    stratum with a zero cell. Returns (OR or NaN, number of informative strata)."""
    num = den = 0.0
    informative = 0
    for a, b, c, d in tables(y, x, s).values():
        if min(a + b, c + d, a + c, b + d) == 0:
            continue
        informative += 1
        if min(a, b, c, d) == 0:
            a, b, c, d = a + 0.5, b + 0.5, c + 0.5, d + 0.5
        n = a + b + c + d
        num, den = num + a * d / n, den + b * c / n
    return (num / den if informative else float("nan")), informative


def permutation_p(y, x, s):
    """One-sided p of T = sum(a) with the report shuffled within strata."""
    rng = np.random.default_rng(SEED)
    t_obs = int(np.sum(y & x))
    groups = [np.flatnonzero(s == k) for k in np.unique(s)]
    t = np.zeros(N_PERM, dtype=int)
    for g in groups:
        yg, xg = y[g], x[g]
        for i in range(N_PERM):
            t[i] += int(np.sum(rng.permutation(yg) & xg))
    return (1 + int(np.sum(t >= t_obs))) / (N_PERM + 1)


def exact_p(y, x, s):
    """Second route: exact conditional one-sided p, convolving each stratum's hypergeometric law of a."""
    dist = np.array([1.0])
    for a, b, c, d in tables(y, x, s).values():
        n, yes, pos = a + b + c + d, a + b, a + c
        support = np.arange(max(0, yes + pos - n), min(yes, pos) + 1)
        pmf = np.zeros(support[-1] + 1)
        pmf[support] = stats.hypergeom(n, yes, pos).pmf(support)
        dist = np.convolve(dist, pmf)
    return float(dist[int(np.sum(y & x)):].sum())


def bootstrap(y, x, s):
    """Percentile 95% interval of the MH OR over dogs resampled within strata; undefined draws left out."""
    rng = np.random.default_rng(SEED)
    groups = [np.flatnonzero(s == k) for k in np.unique(s)]
    draws = np.empty(N_BOOT)
    for i in range(N_BOOT):
        idx = np.concatenate([rng.choice(g, size=len(g), replace=True) for g in groups])
        draws[i] = mh_or(y[idx], x[idx], s[idx])[0]
    ok = draws[np.isfinite(draws)]
    undefined = N_BOOT - len(ok)
    lo, hi = np.percentile(ok, [2.5, 97.5]) if len(ok) else (float("nan"), float("nan"))
    return float(lo), float(hi), undefined


def stratified(y, x, s):
    est, informative = mh_or(y, x, s)
    lo, hi, undefined = bootstrap(y, x, s)
    return {"mh_or": est, "interval": [lo, hi], "undefined_draws": undefined,
            "interval_flagged": undefined > MAX_UNDEFINED, "informative_strata": informative,
            "p_permutation": permutation_p(y, x, s), "p_exact": exact_p(y, x, s),
            "strata": len(np.unique(s)), "tables_abcd": tables(y, x, s)}


def auc(v, y):
    """P(value of a yes-dog > value of a no-dog), ties 0.5."""
    r = stats.rankdata(v)
    n1, n0 = int(y.sum()), int((~y).sum())
    return (r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def auc_test(v, y, two_sided):
    rng = np.random.default_rng(SEED)
    obs = auc(v, y)
    null = np.array([auc(v, rng.permutation(y)) for _ in range(N_PERM)])
    hits = np.abs(null - 0.5) >= abs(obs - 0.5) - 1e-12 if two_sided else null >= obs - 1e-12
    return {"dogs_yes": int(y.sum()), "dogs_no": int((~y).sum()), "auc": float(obs),
            "median_yes": float(np.median(v[y])), "median_no": float(np.median(v[~y])),
            "p_permutation": (1 + int(hits.sum())) / (N_PERM + 1), "two_sided": two_sided}


def crude(y, x):
    a, b, c, d = tables(y, x, np.zeros(len(y), dtype=int))[0]
    lo, hi, undefined = bootstrap(y, x, np.zeros(len(y), dtype=int))
    return {"table_abcd": [a, b, c, d], "or": mh_or(y, x, np.zeros(len(y), dtype=int))[0],
            "interval": [lo, hi], "undefined_draws": undefined,
            "fisher_p_greater": float(stats.fisher_exact([[a, b], [c, d]], alternative="greater")[1]),
            "fisher_p_two_sided": float(stats.fisher_exact([[a, b], [c, d]])[1])}


def verdict(fisher_p, primary, crude_or):
    """Frozen decision rule, applied in order."""
    mh, (lo, hi) = primary["mh_or"], primary["interval"]
    if fisher_p > 0.05:
        return "not reproduced here"
    if primary["informative_strata"] < 2 or primary["interval_flagged"] or not np.isfinite(mh):
        return "inconclusive"
    if primary["p_permutation"] <= 0.05 and lo > 1:
        return "link survives the count"
    if lo <= 1 <= hi and np.log(mh) <= 0.5 * np.log(crude_or):
        return "count explains the link"
    return "inconclusive"


def run(df):
    d, excluded = eligible(df)
    y, x = d["srd"].to_numpy() == 1, d["nlp"].to_numpy() == 1
    out = {"rows": len(df), "exact_duplicate_rows": int(df.duplicated().sum()), "excluded": excluded,
           "eligible": len(d), "srd_yes": int(y.sum()), "srd_no": int((~y).sum()),
           "nlp_yes": int(x.sum()), "nlp_no": int((~x).sum()),
           "nlp_flag_agrees_with_ratio_above_0": int(np.sum(x == (d["ratio"].to_numpy() > 0))),
           "ratio_missing": int(d["ratio"].isna().sum())}
    if len(d) < MIN_DOGS or min(y.sum(), (~y).sum()) < MIN_CLASS or (~x).sum() < MIN_NO_NLP:
        out["verdict"] = "inconclusive (stop rule: counts only)"
        return out
    counts = d["count"].to_numpy()
    out["crude"] = crude(y, x)
    for name, probs in [("quintiles", QUINTILES), ("tertiles", TERTILES), ("deciles", DECILES)]:
        s, edges = strata(counts, probs)
        out[name] = {"edges": edges.tolist(), "sizes": np.bincount(s).tolist(), **stratified(y, x, s)}
    out["verdict"] = verdict(out["crude"]["fisher_p_greater"], out["quintiles"], out["crude"]["or"])
    q, _ = strata(counts, QUINTILES)
    known = d["neut"].notna().to_numpy()
    sn = q[known] * 2 + d["neut"].to_numpy()[known].astype(int)
    out["quintile_x_neuter"] = {"dogs": int(known.sum()), "crude_same_dogs": crude(y[known], x[known]),
                                **stratified(y[known], x[known], sn)}
    out["count_by_srd"] = auc_test(counts, y, two_sided=True)
    ratio = d["ratio"].to_numpy()
    many = (counts >= 10) & ~np.isnan(ratio)
    out["nlp_ratio_by_srd_10plus"] = {"ratio_missing": int(np.sum((counts >= 10) & np.isnan(ratio))),
                                      **auc_test(ratio[many], y[many], two_sided=False)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("moesm2")
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    raw = open(a.moesm2, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        sys.exit("input SHA-256 does not match the frozen plan")
    out = {"input_sha256": SHA256, "sheet": "Dataset", "seed": SEED, "n_perm": N_PERM, "n_boot": N_BOOT,
           "python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
           "scipy": scipy.__version__, **run(pd.read_excel(a.moesm2, sheet_name="Dataset"))}
    with open(a.out, "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(json.dumps({k: out[k] for k in ["eligible", "srd_yes", "srd_no", "verdict"]}))


if __name__ == "__main__":
    main()
