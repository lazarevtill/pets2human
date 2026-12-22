"""T-60: eligibility and label audit for the separation whine test (no model is fitted).

Applies the frozen eligibility rules of research/runs/2026-12-22-ext-separation-whine-srd.md to the
public table of Marx et al. 2021 (Sci Rep 11:4468, CC BY 4.0) and reports counts only: exclusions by
reason, class counts, label prior, duplicate audit, the plan's stop rule and a label-free summary of
the dogs the HNR rule drops. No dog IDs, breeds or per-dog rows are written. The frozen scoring harness
is not written yet: this run was not allowed to fit models.

Usage: python experiments/separation_whine_srd.py MOESM2_PATH --out OUT.json
"""
import argparse
import hashlib
import json
import platform
import sys

import numpy as np
import pandas as pd

SHA256 = "f8e9fc16afda883f11975e49fef26c5eaf162b324369ca671975abaead57188a"
MIN_DOGS, MIN_CLASS = 60, 10
PCS = ["PC1: chair/move", "PC2: escape", "PC3: chair proximity",
       "PC4: tail-wagging/other vocalisations", "PC5: sitting"]
BASE = ["age", "male", "neutered"] + PCS
WHINE = ["number of f0 whines", "NLP occurrence", "NLP ratio", "HNR", "jitter", "entropy"]
YES_NO = {"Yes": 1, "No": 0}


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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("moesm2")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    with open(a.moesm2, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    if digest != SHA256:
        sys.exit(f"input SHA-256 {digest} does not match the pinned {SHA256}")
    out = {"input_sha256": digest, "scope": "eligibility and label audit only; no model fitted",
           "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
           **audit(pd.read_excel(a.moesm2, sheet_name="Dataset"))}
    with open(a.out, "w") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
