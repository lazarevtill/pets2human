"""T-53 exploratory checks, chosen after scoring: per-breed links, item specificity, and the authors' LMER signs.

    python -I experiments/darwins_ark_howl_ancestry_explore.py DarwinsArk.zip > EXPLORE.json

Uses the frozen harness's loader and kept dogs. Nothing here can change the frozen verdict. Aggregates only.
"""

import csv
import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np

if not __package__:  # run as a script under -I, which keeps the repository off sys.path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import darwins_ark_howl_ancestry as h


def paired_item_diff(qa, qb, x, seed=h.SEED, boot=h.BOOT):
    """rho(Q_a, x) - rho(Q_b, x) on the same dogs, with a dog-bootstrap interval."""
    d = h.spearman(qa, x) - h.spearman(qb, x)
    rng, bs = np.random.default_rng(seed), []
    for _ in range(boot):
        i = rng.integers(0, len(x), len(x))
        bs.append(h.spearman(qa[i], x[i]) - h.spearman(qb[i], x[i]))
    return {"dogs": len(x), "diff": d, "ci": h.ci(np.array(bs))}


def main(path):
    calls, ans, pairs, _, _ = h.load(path)
    q17 = ans["17"]
    kept = h.prune(set(calls) & set(q17), pairs, h.SEED)
    q = np.array([q17[d][0] for d in kept], float)
    out = {"label": "exploratory, chosen after scoring", "per_breed": {}}
    for b in h.ANCIENT + h.HOUND:
        x = h.ancestry(calls, kept, (b,))
        r = h.compare(q, x, x, boot=h.BOOT, perm=0)
        out["per_breed"][b] = {"carriers_5pct": int((x >= h.CARRY).sum()), "rho": r["rho_A"], "ci": r["ci_A"]}
    A, H = h.ancestry(calls, kept, h.ANCIENT), h.ancestry(calls, kept, h.HOUND)
    both = [i for i, d in enumerate(kept) if d in ans["64"]]
    qb = np.array([ans["64"][kept[i]][0] for i in both], float)
    out["howl_minus_circling"] = {"ancient": paired_item_diff(q[both], qb, A[both]),
                                  "hound": paired_item_diff(q[both], qb, H[both])}
    with zipfile.ZipFile(path) as z, z.open(h.P + "LMER_models.csv") as f:
        rows = [r for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8", newline=""))
                if r["type"] == "behavioral question" and r["id"] == "17"]
    lmer = {r["breed"].replace("_", " "): r for r in rows}
    agree, flagged, missing = 0, [], []
    for b, v in out["per_breed"].items():
        r = lmer.get(b)
        if r is None:
            missing.append(b)
            continue
        agree += np.sign(float(r["REML.effect"])) == np.sign(v["rho"])
        if float(r["ML.anova.p.adj_benjhoch_FDR"]) < 0.05:
            flagged.append(b)
    out["authors_lmer_q17"] = {"breeds_in_table": len(lmer), "frozen_breeds_found": 13 - len(missing),
                               "missing": missing, "sign_agrees_with_rank_rho": int(agree),
                               "fdr_below_0_05_among_frozen": flagged}
    json.dump(out, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main(sys.argv[1])
