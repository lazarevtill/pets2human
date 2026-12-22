"""Exploratory checks chosen after scoring (PR #77). They cannot change the verdict.

    python -m experiments.inat_background_recorder_explore CACHE_DIR OUT_DIR

OUT_DIR is the private folder written by experiments.inat_background_recorder (features.json and
near_copies.json). Prints aggregates only.

- E1: no near-copy drop at all.
- E2: only matches where both observers' two dates are at least 30 (or 180) days apart.
- E3: naming one of many: is the nearest block on another date the same observer's?
- Self-check: the primary estimate recounted with plain loops and a separately written whitener.
"""

import json
import sys
from collections import defaultdict
from datetime import date
from itertools import combinations
from pathlib import Path

import numpy as np

from experiments import inat_background_recorder as study


def load(cache, out):
    rows, _ = study.admit(cache)
    dates = defaultdict(set)
    for r in rows:
        if r["observed_on"]:
            dates[r["observer_login"]].add(r["observed_on"])
    measured = json.loads((out / "features.json").read_text())
    observer = {o: k for k, o in enumerate(sorted({r["observer_login"] for r in rows}))}
    records, metric = [], []
    for r, m in zip(rows, measured):
        if "error" in m:
            continue
        rec = {"id": int(r["sound_id"]), "observer": observer[r["observer_login"]],
               "day": date.fromisoformat(r["observed_on"]).toordinal() if r["observed_on"] else None,
               "fmt": (m["codec"], m["rate"]), **{a: None if m[a] is None else np.array(m[a]) for a in study.NEED}}
        (records if rec["day"] and len(dates[r["observer_login"]]) >= 2 else metric).append(rec)
    return records, metric, set(json.loads((out / "near_copies.json").read_text()))


def primary_by_loops(records, metric):
    M = np.array([m["background"] for m in metric if m["background"] is not None])
    C = np.cov(M.T)
    sd = np.sqrt(np.diag(C))
    val, vec = np.linalg.eigh(.5 * C / np.outer(sd, sd) + .5 * np.eye(len(sd)))
    W = np.diag(1 / sd) @ vec @ np.diag(val ** -.5) @ vec.T
    groups = defaultdict(list)
    for r in records:
        if r["background"] is not None:
            groups[r["observer"], r["day"]].append(r["background"] @ W)
    per = defaultdict(list)
    for o, d in sorted(groups):
        per[o].append(d)
    per = {o: d for o, d in per.items() if len(d) >= 2}
    v = {(o, d): np.mean(groups[o, d], 0) for o in per for d in per[o]}
    centre = np.mean(list(v.values()), 0)
    acc = []
    for i, j in combinations(sorted(per), 2):
        hits = []
        for d1, d2 in combinations(per[i], 2):
            for e1, e2 in combinations(per[j], 2):
                ai, bi, aj, bj = (v[k] - centre for k in ((i, d1), (i, d2), (j, e1), (j, e2)))
                g = ai @ bi + aj @ bj - ai @ bj - aj @ bi
                hits.append(.5 if abs(g) < 1e-9 else float(g > 0))
        acc.append(np.mean(hits))
    return {"observers": len(per), "observer_pairs": len(acc), "estimate": float(np.mean(acc))}


def main(cache, out):
    records, metric, copies = load(Path(cache), Path(out))
    kept = [r for r in records if r["id"] not in copies]
    result = {"E1_no_near_copy_drop": {k: study.score(records, metric)[k] for k in ("background_arm", "primary_background")}}
    W = study.whitener(np.array([m["background"] for m in metric if m["background"] is not None]),
                       np.zeros(sum(m["background"] is not None for m in metric)))
    keys, v = study.blocks(kept, "background", W)
    rows = study.matchings(keys)
    rng = np.random.default_rng(study.SEED)
    order = study.shuffles(len(keys), rng)
    day = np.array([d for _, d in keys])
    for gap in (30, 180):
        keep = (day[rows[:, 3]] - day[rows[:, 2]] >= gap) & (day[rows[:, 5]] - day[rows[:, 4]] >= gap)
        result[f"E2_both_gaps_at_least_{gap}_days"] = study.public(study.swap_test(v, rows[keep], order, rng))
    c = v - v.mean(0)
    c /= np.linalg.norm(c, axis=1, keepdims=True)
    cos, owner = c @ c.T, np.array([o for o, _ in keys])
    hit, chance = np.zeros(len(keys)), np.zeros(len(keys))
    for k in range(len(keys)):
        cand = np.flatnonzero(((day != day[k]) | (owner != owner[k])) & (np.arange(len(keys)) != k))
        hit[k] = owner[cand[cos[k, cand].argmax()]] == owner[k]
        chance[k] = np.mean(owner[cand] == owner[k])
    per = np.array([(hit[owner == o].mean(), chance[owner == o].mean()) for o in np.unique(owner)])
    draws = per[rng.integers(0, len(per), (study.DRAWS, len(per)))].mean(1)[:, 0]
    result["E3_nearest_block_same_observer"] = {"observers": len(per), "estimate": per[:, 0].mean(),
                                                "chance": per[:, 1].mean(),
                                                "ci95": np.percentile(draws, [2.5, 97.5]).tolist()}
    result["self_check_primary_by_loops"] = primary_by_loops(kept, metric)
    print(json.dumps(study.tidy(result), indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3])
