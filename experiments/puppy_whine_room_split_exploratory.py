"""Exploratory checks for the room-split run, chosen AFTER the primary result was seen. They cannot change the
verdict. Plan and results: research/runs/2026-12-23-t50-whine-room-split.md

    python -m experiments.puppy_whine_room_split_exploratory DATABASE_XLSX

E1  each acoustic feature alone, plus mean intensity (left out of the primary arm): acc(A), acc(B), delta
E2  leave one litter out: delta and acc(A) without each litter
Aggregate output only.
"""

import json
import sys

from experiments import puppy_whine_identity as study
from experiments import puppy_whine_room_split as split

np = study.np


def strata_acc(x, puppy, day, cond, n):
    sc = {pr: split.pair_score(x, puppy, day, cond, *pr, n) for prs in split.STRATA.values() for pr in prs}
    return {name: split.pooled(sc, prs) for name, prs in split.STRATA.items()}


def main(path, boot=split.BOOT_DRAWS):
    d = study.load(path)
    puppy, day, cond, litter = d["puppy"], d["day"], d["condition"], d["litter"]
    n = puppy.max() + 1
    rng = np.random.default_rng([split.SEED, 2])
    names = study.ACOUSTIC + [study.INTENSITY]
    x = study.by_cell(np.column_stack([d["acoustic"], d["intensity"]]), day, cond)
    out = {"note": "exploratory, chosen after the primary result; cannot change the verdict", "E1_single_feature": {}}
    results = {}
    for k, name in enumerate(names):
        st = strata_acc(x[:, [k]], puppy, day, cond, n)
        results |= {f"{name}:A": st["A_room_differs"], f"{name}:B": st["B_harness_differs"]}
    draws = split.cluster_bootstrap(results, np.arange(n), boot, rng)
    for name in names:
        a, b = split.acc(results[f"{name}:A"]), split.acc(results[f"{name}:B"])
        out["E1_single_feature"][name] = {"acc_A": split.r4(a), "acc_B": split.r4(b), "delta": split.r4(b - a),
                                          "delta_ci95": study.ci(draws[f"{name}:B"] - draws[f"{name}:A"])}

    acoustic = study.by_cell(d["acoustic"], day, cond)
    lit = np.array([litter[puppy == p][0] for p in range(n)])
    st, loo = strata_acc(acoustic, puppy, day, cond, n), []
    for k in range(lit.max() + 1):
        keep_p = np.flatnonzero(lit != k)
        mask = np.zeros((n, n), bool)
        mask[np.ix_(keep_p, keep_p)] = True
        a = split.acc((st["A_room_differs"][0] * mask, st["A_room_differs"][1] * mask))
        b = split.acc((st["B_harness_differs"][0] * mask, st["B_harness_differs"][1] * mask))
        loo.append({"litter_size": int((lit == k).sum()), "acc_A": split.r4(a),
                    "delta": split.r4(b - a)})
    out["E2_leave_one_litter_out"] = {
        "per_litter": loo, "delta_range": [min(r["delta"] for r in loo), max(r["delta"] for r in loo)],
        "acc_A_range": [min(r["acc_A"] for r in loo), max(r["acc_A"] for r in loo)],
        "note": "normalisation kept from all rows; only the scored puppy pairs change"}
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(json.dumps(main(sys.argv[1]), indent=1))
