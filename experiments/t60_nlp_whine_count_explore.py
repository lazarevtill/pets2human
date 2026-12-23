"""T-60 exploratory checks, decided after the frozen score (not verdict-changing).

E1: Mantel-Haenszel OR of NLP occurrence by the owner's report within neuter strata only, the
non-model analogue of the paper's NLP ~ SRP + neutered estimate. E2: the frozen count-explains rule
read against that neuter-adjusted baseline instead of the crude one. E3: second route for the crude
one-sided Fisher p (hypergeometric tail). E4: E1 and the count x neuter MH on the paper's likely model
sample, eligible dogs with sex, neuter, age and trauma all known (quintile edges recomputed on it). That
label was wrong: E4 leaves out the dogs that whined without f0 whines, which the paper's model apparently
kept. E5, added after the independent check: the wider sample of all dogs with an owner answer and a
coded NLP flag, including those with no f0 whine (count 0, flag 0 by construction).
No model is fitted; aggregates only.

Usage: python -I experiments/t60_nlp_whine_count_explore.py MOESM2_PATH --out OUT.json
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))  # own folder; -I drops it
import t60_nlp_whine_count as t  # noqa: E402


def wider(raw, eligible_counts):
    """E5: every dog with an owner answer and a coded NLP flag, so whiners with no f0 whine enter at count 0."""
    srd, nlp = t.code(raw["SRD"], t.YES_NO), pd.to_numeric(raw["NLP occurrence"])
    w = raw[srd.notna() & nlp.isin([0, 1])]
    y, x = (srd[w.index] == 1).to_numpy(), (nlp[w.index] == 1).to_numpy()
    count, f0 = pd.to_numeric(w["number of f0 whines"]).to_numpy(), (pd.to_numeric(w["f0 whines"]) == 1).to_numpy()
    if np.isnan(count).any() or not np.array_equal(count == 0, ~f0):
        raise ValueError("expected count 0 exactly for the dogs without f0 whines")
    zero = count == 0
    edges = t.strata(eligible_counts, t.QUINTILES)[1]  # the frozen edges of the 117 dogs
    s = np.where(zero, 0, 1 + np.searchsorted(edges, count, side="left"))
    neut = t.code(w["neut"], t.YES_NO).to_numpy()
    k = ~np.isnan(neut)
    full = w[["sex", "neut", "age", "trauma"]].notna().all(axis=1).to_numpy()

    def drop(r):
        return {key: v for key, v in r.items() if key != "tables_abcd"}

    any_f0 = t.tables(y, ~zero, np.zeros(len(y), dtype=int))[0]
    return {
        "dogs": len(w), "srd_yes": int(y.sum()), "nlp_no": int((~x).sum()),
        "zero_f0_dogs": {"dogs": int(zero.sum()), "srd_yes": int((y & zero).sum()), "nlp_yes": int((x & zero).sum()),
                         "whining_yes": int((w["whining"].to_numpy()[zero] == "yes").sum()),
                         "g0_whines_1": int((pd.to_numeric(w["g0 whines"]).to_numpy()[zero] == 1).sum())},
        "crude": t.crude(y, x),
        "neuter_only": {"dogs": int(k.sum()), **drop(t.stratified(y[k], x[k], neut[k].astype(int)))},
        "report_by_any_f0_whine": {"table_abcd": any_f0, "or": t.mh_or(y, ~zero, np.zeros(len(y), dtype=int))[0],
                                   "fisher_p_greater": float(stats.fisher_exact(
                                       [any_f0[:2], any_f0[2:]], alternative="greater")[1])},
        "zero_plus_frozen_quintiles": {"dogs": len(w), **drop(t.stratified(y, x, s))},
        "zero_plus_quintiles_x_neuter": {"dogs": int(k.sum()),
                                         **drop(t.stratified(y[k], x[k], s[k] * 2 + neut[k].astype(int)))},
        "complete_demographics": {"dogs": int(full.sum()), "zero_f0_dogs": int((full & zero).sum()),
                                  "crude": t.crude(y[full], x[full]),
                                  "neuter_only": drop(t.stratified(y[full], x[full], neut[full].astype(int)))}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("moesm2")
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    if hashlib.sha256(open(a.moesm2, "rb").read()).hexdigest() != t.SHA256:
        sys.exit("input SHA-256 does not match the frozen plan")
    raw = pd.read_excel(a.moesm2, sheet_name="Dataset")
    d, _ = t.eligible(raw)
    y, x = d["srd"].to_numpy() == 1, d["nlp"].to_numpy() == 1
    known = d["neut"].notna().to_numpy()
    yk, xk, nk = y[known], x[known], d["neut"].to_numpy()[known].astype(int)
    q, _ = t.strata(d["count"].to_numpy(), t.QUINTILES)
    e1 = t.stratified(yk, xk, nk)
    e1.pop("tables_abcd")
    both = t.mh_or(yk, xk, q[known] * 2 + nk)[0]
    lo, hi, _ = t.bootstrap(yk, xk, q[known] * 2 + nk)
    a_, b_, c_, d_ = t.tables(y, x, np.zeros(len(y), dtype=int))[0]
    out = {"label": "exploratory, decided after the frozen score",
           "E1_neuter_only": {"dogs": int(known.sum()), **e1},
           "E2_count_explains_vs_neuter_baseline": {
               "baseline_p_permutation": e1["p_permutation"], "baseline_mh_or": e1["mh_or"],
               "count_x_neuter_mh_or": both, "count_x_neuter_interval": [lo, hi],
               "log_ratio_kept": float(np.log(both) / np.log(e1["mh_or"])),
               "rule_met": bool(e1["p_permutation"] <= 0.05 and lo <= 1 <= hi
                                and np.log(both) <= 0.5 * np.log(e1["mh_or"]))},
           "E3_crude_fisher_greater_by_hypergeometric_tail": float(
               stats.hypergeom(a_ + b_ + c_ + d_, a_ + b_, a_ + c_).sf(a_ - 1))}
    c, _ = t.eligible(raw[raw[["sex", "neut", "age", "trauma"]].notna().all(axis=1)])
    yc, xc, nc = c["srd"].to_numpy() == 1, c["nlp"].to_numpy() == 1, c["neut"].to_numpy().astype(int)
    qc, edges = t.strata(c["count"].to_numpy(), t.QUINTILES)
    neut_only, count_neut = t.stratified(yc, xc, nc), t.stratified(yc, xc, qc * 2 + nc)
    out["E4_complete_demographics"] = {
        "dogs": len(c), "srd_yes": int(yc.sum()), "nlp_no": int((~xc).sum()), "quintile_edges": edges.tolist(),
        "crude": t.crude(yc, xc), "neuter_only": {k: v for k, v in neut_only.items() if k != "tables_abcd"},
        "quintile_x_neuter": {k: v for k, v in count_neut.items() if k != "tables_abcd"}}
    out["E5_with_zero_f0_dogs"] = wider(raw, d["count"].to_numpy())
    with open(a.out, "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(json.dumps(out["E2_count_explains_vs_neuter_baseline"]))


if __name__ == "__main__":
    main()
