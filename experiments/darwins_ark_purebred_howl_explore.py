"""T-53 exploratory, chosen after scoring: where does the near-purebred spitz lead sit, by owner naming and ancestry?

    python -I experiments/darwins_ark_purebred_howl_explore.py DarwinsArk.zip > EXPLORE.json

Same kept dogs as darwins_ark_purebred_howl.py. Each kept dog falls in a cell of (owner names the set's breeds: yes/no)
x (summed ancestry of the set: below 0.05, 0.05 to below 0.45, 0.45 or more). Per cell: dogs, mean Q17 code, and the
share of the cell's dogs reported to howl more than baseline dogs (+ half ties), with a per-group bootstrap. Baseline:
dogs that carry neither set (both sums below 0.05) and whose owners name neither. Spitz named: an owner breed field
contains "husky" or "malamute". Hound named: one contains "hound", "beagle" or "basset". Owner text is reduced to these
flags in memory. Aggregates only; cells under 5 dogs give counts only.
"""

import json
import sys
import zipfile
from pathlib import Path

import numpy as np

if not __package__:  # run as a script under -I, which keeps the repository off sys.path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import darwins_ark_purebred_howl as h

NAMES = {"spitz": ("husky", "malamute"), "hound": ("hound", "beagle", "basset")}
MIN_CELL = 5


def table(q, x, named, base):
    out = {}
    for nm in (True, False):
        for band, lo, hi in (("below_0.05", 0, h.CARRY), ("0.05_to_0.45", h.CARRY, h.CUT), ("0.45_or_more", h.CUT, 2)):
            m = (named == nm) & (x >= lo) & (x < hi)
            cell = {"dogs": int(m.sum())}
            if m.sum() >= MIN_CELL:  # smaller cells give counts only, so no near per-dog answer is shown
                cell["mean_q17"] = float(q[m].mean())
                r = h.head_to_head(q[m], q[base])
                cell.update(share_vs_baseline=r["share"], ci=r["ci"])
            out[f"{'named' if nm else 'not_named'}, {band}"] = cell
    return out


def main(path):
    calls, ans, pairs, in_kin, sex, labelled, _ = h.load(path)
    kept = h.select(calls, ans["17"], pairs)["kept"]
    flags = {k: {} for k in NAMES}
    with zipfile.ZipFile(path) as z:
        for r in h._member(z, "dogs.csv"):
            if r["id"] in kept:
                text = " | ".join((r.get(f) or "").lower() for f in h.LABEL_FIELDS)
                for k, terms in NAMES.items():
                    flags[k][r["id"]] = any(t in text for t in terms)
    q = np.array([ans["17"][d][0] for d in kept], float)
    S, H = h.ancestry(calls, kept, h.SPITZ), h.ancestry(calls, kept, h.HOUND)
    ns, nh = (np.array([flags[k].get(d, False) for d in kept]) for k in ("spitz", "hound"))
    base = (S < h.CARRY) & (H < h.CARRY) & ~ns & ~nh
    res = {"label": "exploratory, chosen after scoring",
           "baseline": {"dogs": int(base.sum()), "mean_q17": float(q[base].mean())},
           "spitz": table(q, S, ns, base), "hound": table(q, H, nh, base),
           "setup": {"seed": h.SEED, "boot": h.BOOT, "min_cell_for_share": MIN_CELL}}
    json.dump(res, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main(sys.argv[1])
