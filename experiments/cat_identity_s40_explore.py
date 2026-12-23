"""EXPLORATORY, written after the frozen S40 scores were seen. Does the authors' filter-setting field
alone match cats across recordings? Record: research/runs/2026-12-22-t9-s40-identity-dates.md

    python -I experiments/cat_identity_s40_explore.py XLSX

The field after `_BP_` in a file name is probably a band-pass setting. It is treated as a plain label,
so no reading of its digits is assumed. No measurement enters the first test. The second asks how the
measurements do on the matches where the label gives no help. Output is aggregate JSON.
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import cat_identity_s40 as study  # noqa: E402
from experiments.cat_identity_one_household import compare, correct, matchings  # noqa: E402

np = study.np


def labels(rows):
    """The filter label of every eligible call, in the order `study.admit` keeps them."""
    return [re.search(r"_BP_([\d,]+)\.wav$", name)[1] for name, _, _ in rows
            if "wahrscheinlich" not in study.NAME.fullmatch(name)[1]]


def measured(calls, slots, block, rows):
    """The frozen rule for each match in the true order: 1 if the measurements pair the cats rightly."""
    x, cat = calls["x"] / calls["x"].std(0), calls["cat"]
    mean = np.array([x[block == b].mean(0) for b in range(len(slots))])
    within = [(x[cat == c] - x[cat == c].mean(0)) for c in range(cat.max() + 1)]
    scatter, out = [w.T @ w for w in within], []
    for i, j, ip, iq, jp, jq in rows:
        metric = sum(s for c, s in enumerate(scatter) if c not in (i, j))
        out.append((mean[ip] - mean[jp]) @ np.linalg.solve(metric, mean[iq] - mean[jq]) > 0)
    return np.array(out, float)


def explore(calls, label, session, orders=study.ORDERS):
    slots, block = study.blocks(calls, session)
    values, code = np.unique(label, return_inverse=True)
    share = np.array([np.bincount(code[block == b], minlength=len(values)) / (block == b).sum()
                      for b in range(len(slots))])  # how often each label occurs in a block
    rows = matchings([(c, "", r) for c, r in slots])
    order = study.shuffles(slots, orders, np.random.default_rng(study.SEED))
    alone, hit = compare(share, share, order, rows), measured(calls, slots, block, rows)
    helped = correct(share, order[:1], rows)[0]
    out = {"labels": len(values), "matches": len(rows), **alone["vocal"]}
    for name, keep in (("right", helped == 1), ("tied", helped == .5), ("wrong", helped == 0), ("tied_or_wrong", helped < 1)):
        pair = [tuple(r[:2]) for r, k in zip(rows, keep) if k]
        weight = np.array([1 / pair.count(p) for p in pair])
        out[f"measurements_where_label_is_{name}"] = {
            "matches": len(pair), "pairs": len(set(pair)),
            "accuracy": float(np.average(hit[keep], weights=weight)) if pair else None}
    return out


if __name__ == "__main__":
    calls, _ = study.load(sys.argv[1])
    label = labels(study.read(Path(sys.argv[1])))
    report = {"exploratory": True, **{s: explore(calls, label, s) for s in ("recording", "token")}}
    print(json.dumps(json.loads(json.dumps(report, default=float), parse_float=lambda v: round(float(v), 5)), indent=1))
