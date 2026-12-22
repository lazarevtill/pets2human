"""T-60: eligibility and label audit for the separation whine test (no model is fitted).

Applies the frozen eligibility rules of research/runs/2026-12-22-ext-separation-whine-srd.md to the
public table of Marx et al. 2021 (Sci Rep 11:4468, CC BY 4.0) and reports counts only: exclusions by
reason, class counts, label prior, duplicate audit and the plan's stop rule. No dog IDs, breeds or
per-dog rows are written. Scoring waits for the ml-pipeline gate approvals.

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


def prepare(df):
    """Frozen eligibility. Returns (primary dogs, all dogs with whining known, exclusions by first failing reason)."""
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
    reasons = [("SRD missing", d["srd"].isna()),
               ("age, sex, neuter or behaviour score missing", d[BASE].isna().any(axis=1)),
               ("no f0 whines", d["f0"] != 1),
               ("a whine measure missing", d[WHINE].isna().any(axis=1))]
    keep, excluded = pd.Series(True, index=d.index), {}
    for name, bad in reasons:
        if name == "a whine measure missing":
            excluded["of which missing, per measure"] = {c: int((keep & d[c].isna()).sum()) for c in WHINE}
        excluded[name] = int((keep & bad).sum())
        keep &= ~bad
    every = d["srd"].notna() & d[BASE].notna().all(axis=1) & d["whining"].notna()
    return d[keep], d[every], excluded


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
