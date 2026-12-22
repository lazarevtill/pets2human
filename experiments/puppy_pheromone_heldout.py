"""T-54: puppy-level checks of the pheromone and harness whine effects (no fitted model).

    python -B -m experiments.puppy_pheromone_heldout DATABASE_XLSX [--out RESULT_JSON]

Reads the per-session table of Zenodo 19050512 (Philippe, Massenet and Reby, CC BY 4.0) and
prints aggregate numbers only. Names, file names and dates in the table never leave memory.
The primary leave-one-litter-out model is frozen in the run record and is not run here.
"""

import argparse
import hashlib
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from itertools import product

import numpy as np

SHA256 = "2efd361b49f942568cc4bc3acd7904f3865ebc45cd17a03b098e8e52fe011d5f"
SEED = 20261222
FLIPS = 20_000
BOOT = 2_000
PHEROMONE = {"PHEROMONE", "BOTH"}
HARNESS = {"HARNESS", "BOTH"}
FEATURES = {"hnr": "mean_harmonics_to_noise", "jitter": "jitter_local", "shimmer": "shimmer_local",
            "f0_mean": "mean_pitch_vr", "f0_sd": "std_deviation_vr", "entropy": "entropy_mean"}
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def read_xlsx(path):
    """Rows of the first sheet as dicts keyed by the header row (stdlib only; cell text as str)."""
    z = zipfile.ZipFile(path)
    names = set(z.namelist())
    shared = []
    if "xl/sharedStrings.xml" in names:
        shared = ["".join(t.text or "" for t in si.iter(NS + "t"))
                  for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(NS + "si")]
    rows = []
    for row in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(NS + "row"):
        cells = {}
        for c in row.findall(NS + "c"):
            v = c.find(NS + "v")
            if v is not None:
                col = re.match(r"[A-Z]+", c.get("r")).group()
                cells[col] = shared[int(v.text)] if c.get("t") == "s" else v.text
        rows.append(cells)
    header = rows[0]
    return [{header[k]: v for k, v in r.items() if k in header} for r in rows[1:] if r]


def sessions(rows):
    """One record per session: puppy, litter index, condition, day and the six features."""
    need = {"identity", "mother_name", "condition", "day", *FEATURES.values()}
    missing = need - set().union(*rows)
    if missing:
        raise SystemExit(f"stop: columns missing {sorted(missing)}")
    litters = {m: i for i, m in enumerate(sorted({r["mother_name"] for r in rows}))}
    out = []
    for r in rows:
        feats = {k: float(r[c]) if r.get(c) not in (None, "") else None for k, c in FEATURES.items()}
        out.append({"puppy": r["identity"], "litter": litters[r["mother_name"]], "condition": r["condition"],
                    "day": int(float(r["day"])), **feats})
    return out


def within_auc(pos, neg):
    """Share of pos x neg pairs where pos scores higher; ties count half."""
    pos, neg = np.asarray(pos, float)[:, None], np.asarray(neg, float)[None, :]
    return float(((pos > neg) + 0.5 * (pos == neg)).mean())


def sign_flip(values, rng, draws=FLIPS):
    """Mean and two-sided random sign-flip p, (1 + extreme) / (1 + draws)."""
    v = np.asarray(values, float)
    flipped = (rng.choice([-1.0, 1.0], size=(draws, v.size)) @ v) / v.size
    extreme = int((np.abs(flipped) >= abs(v.mean()) - 1e-12).sum())
    return {"n": int(v.size), "mean": float(v.mean()), "p": (1 + extreme) / (1 + draws),
            "n_negative": int((v < 0).sum())}


def exact_sign_flip(values):
    """Mean and exact two-sided sign-flip p over all 2^k sign patterns."""
    v = np.asarray(values, float)
    signs = np.array(list(product([-1.0, 1.0], repeat=v.size)))
    means = signs @ v / v.size
    return {"n": int(v.size), "mean": float(v.mean()),
            "p": float((np.abs(means) >= abs(v.mean()) - 1e-12).mean()), "n_negative": int((v < 0).sum())}


def boot_ci(values, rng, draws=BOOT):
    """Percentile 95% interval of the mean, resampling the given units."""
    v = np.asarray(values, float)
    means = v[rng.integers(0, v.size, size=(draws, v.size))].mean(1)
    return [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]


def by_puppy(rows, feature):
    """Sessions with the feature present, grouped by puppy."""
    groups = {}
    for r in rows:
        if r[feature] is not None:
            groups.setdefault(r["puppy"], []).append(r)
    return groups


def contrast(rows, feature, group):
    """Per puppy: mean feature in `group` conditions minus mean in the others; litter of each puppy."""
    diffs, litters = [], []
    for ss in by_puppy(rows, feature).values():
        a = [s[feature] for s in ss if s["condition"] in group]
        b = [s[feature] for s in ss if s["condition"] not in group]
        if a and b:
            diffs.append(np.mean(a) - np.mean(b))
            litters.append(ss[0]["litter"])
    return np.array(diffs), np.array(litters)


def pairwise(rows, feature, first, second):
    """Per puppy: feature in condition `first` minus condition `second`, where both are present."""
    out = []
    for ss in by_puppy(rows, feature).values():
        c = {s["condition"]: s[feature] for s in ss}
        if first in c and second in c:
            out.append(c[first] - c[second])
    return np.array(out)


def puppy_aucs(rows, feature, score):
    """Within-puppy AUC of `score` for pheromone against non-pheromone sessions."""
    aucs = []
    for ss in by_puppy(rows, feature).values():
        pos = [score(s) for s in ss if s["condition"] in PHEROMONE]
        neg = [score(s) for s in ss if s["condition"] not in PHEROMONE]
        if pos and neg:
            aucs.append(within_auc(pos, neg))
    return np.array(aucs)


def rng():
    return np.random.default_rng(SEED)  # a fresh stream per analysis keeps each one reproducible alone


def analyze(rows):
    shim = [r for r in rows if r["shimmer"] is not None]
    d, d_litter = contrast(rows, "shimmer", PHEROMONE)
    h, _ = contrast(rows, "f0_mean", HARNESS)

    day_mean = {k: np.mean([r["shimmer"] for r in shim if r["day"] == k]) for k in sorted({r["day"] for r in shim})}
    centred = [{**r, "shimmer": r["shimmer"] - day_mean[r["day"]]} for r in shim]
    d_day, _ = contrast(centred, "shimmer", PHEROMONE)

    litters = sorted(set(d_litter.tolist()))
    litter_means = [float(d[d_litter == k].mean()) for k in litters]
    loo = [float(d[d_litter != k].mean()) for k in litters]

    read = puppy_aucs(rows, "shimmer", lambda s: -s["shimmer"])
    day_auc = puppy_aucs(rows, "shimmer", lambda s: s["day"])

    cond_means = {c: {f: float(np.mean([r[f] for r in rows if r["condition"] == c and r[f] is not None]))
                      for f in ("shimmer", "f0_mean")} for c in ("CONTROL", "HARNESS", "PHEROMONE", "BOTH")}
    complete = [r for r in rows if all(r[f] is not None for f in FEATURES)]
    return {
        "counts": {"sessions": len(rows), "sessions_all_six_features": len(complete),
                   "puppies": len({r["puppy"] for r in rows}), "litters": len({r["litter"] for r in rows}),
                   "puppies_per_litter": sorted((int((d_litter == k).sum()) for k in litters), reverse=True)},
        "condition_means": cond_means,
        "test1_shimmer_pheromone_minus_other": {**sign_flip(d, rng()), "ci95_puppy_bootstrap": boot_ci(d, rng())},
        "test2_f0_harness_minus_other": {**sign_flip(h, rng()), "ci95_puppy_bootstrap": boot_ci(h, rng())},
        "test3_pairwise": {
            "shimmer_pheromone_minus_control": sign_flip(pairwise(rows, "shimmer", "PHEROMONE", "CONTROL"), rng()),
            "f0_harness_minus_control": sign_flip(pairwise(rows, "f0_mean", "HARNESS", "CONTROL"), rng())},
        "test4_shimmer_readability_in_sample": {"n": int(read.size), "mean_within_puppy_auc": float(read.mean()),
                                                "ci95_puppy_bootstrap": boot_ci(read, rng()),
                                                "puppies_auc_1": int((read == 1).sum()),
                                                "puppies_auc_le_0_5": int((read <= 0.5).sum())},
        "control5a_day_order_auc": {"n": int(day_auc.size), "mean_within_puppy_auc": float(day_auc.mean()),
                                    "ci95_puppy_bootstrap": boot_ci(day_auc, rng())},
        "control5b_shimmer_day_centred": sign_flip(d_day, rng()),
        "control6_litter": {**exact_sign_flip(litter_means),
                            "leave_one_litter_out_mean_range": [min(loo), max(loo)]},
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("database")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    digest = hashlib.sha256(open(a.database, "rb").read()).hexdigest()
    if digest != SHA256:
        raise SystemExit(f"stop: SHA-256 {digest} does not match the frozen table")
    result = {"input_sha256": digest, "seed": SEED, "sign_flips": FLIPS, "bootstrap_draws": BOOT,
              **analyze(sessions(read_xlsx(a.database)))}
    text = json.dumps(result, indent=2)
    if a.out:
        with open(a.out, "w") as f:
            f.write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
