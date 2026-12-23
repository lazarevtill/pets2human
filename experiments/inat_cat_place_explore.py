"""Exploratory checks of the place split (PR #88), not in the frozen plan. They cannot change the verdict.

    python -m experiments.inat_cat_place_explore CACHE_DIR OUT_DIR

OUT_DIR is the private folder written by experiments.inat_cat_place. Prints aggregates only.

- X1: far and near on the same observers: only observers that have both a far and a near date pair.
- X2: leave one observer out: range of the far and near estimates.
- X3: how many far and near date pairs keep one file format (codec and rate) in both blocks. Counts only.
- Self-check: the far and near estimates recounted with plain loops, a separately written whitener and
  separately written place rules.
"""

import json
import math
import sys
from statistics import median
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

from experiments import inat_background_recorder as harness
from experiments import inat_background_recorder_explore as explore
from experiments import inat_cat_place as place


def load(cache, out):
    rows, _ = harness.admit(cache)
    where = place.places(cache, rows)
    level = {int(r["sound_id"]): m.get("level") for r, m in zip(rows, json.loads((out / "level.json").read_text()))}
    records, metric, copies = explore.load(cache, out)
    for r in records + metric:
        r["level"] = None if level.get(r["id"]) is None else np.array([level[r["id"]]])
    return [r for r in records if r["id"] not in copies], metric, where


def setup(records, metric, where):
    rng = np.random.default_rng(harness.SEED)
    W = place.whitener(np.array([m["background"] for m in metric if m["background"] is not None]),
                       np.zeros(sum(m["background"] is not None for m in metric)))
    keys, vectors = harness.blocks(records, "background", W)
    order = harness.shuffles(len(keys), rng)
    rows = harness.matchings(keys)
    cls = place.pair_class(place.block_places(records, keys, where))
    ci, cj = cls[rows[:, 2], rows[:, 3]], cls[rows[:, 4], rows[:, 5]]
    return keys, vectors, order, rows, (ci == 2) & (cj == 2), (ci == 1) & (cj == 1), rng


def by_loops(records, metric, where):
    """Far and near estimates without the harness's scoring code or the place module's rules."""
    M = np.array([m["background"] for m in metric if m["background"] is not None])
    C = np.cov(M.T)
    sd = np.sqrt(np.diag(C))
    val, vec = np.linalg.eigh(.5 * C / np.outer(sd, sd) + .5 * np.eye(len(sd)))
    W = np.diag(1 / sd) @ vec @ np.diag(val ** -.5) @ vec.T
    vecs, pts = defaultdict(list), defaultdict(list)
    for r in records:
        if r["background"] is not None:
            vecs[r["observer"], r["day"]].append(r["background"] @ W)
            pts[r["observer"], r["day"]].append(where.get(r["id"]))
    days = defaultdict(list)
    for o, d in sorted(vecs):
        days[o].append(d)
    days = {o: d for o, d in days.items() if len(d) >= 2}
    v = {(o, d): np.mean(vecs[o, d], 0) for o in days for d in days[o]}
    centre = np.mean(list(v.values()), 0)

    def dist(p, q):  # equirectangular is enough to sort pairs at 0.2 and 1 km (not the haversine of the module)
        x = math.radians(q[1] - p[1]) * math.cos(math.radians((p[0] + q[0]) / 2))
        return 6371.0088 * math.hypot(x, math.radians(q[0] - p[0]))

    spot = {}
    for k in v:
        p = pts[k]
        if None not in p and max([dist(a, b) for a, b in combinations(p, 2)] or [0]) <= .2:
            spot[k] = (median(a for a, _ in p), median(b for _, b in p))
    out = {}
    for arm, test in (("far", lambda d: d > 1), ("near", lambda d: d <= .2)):
        pairs = {o: [(a, b) for a, b in combinations(d, 2) if (o, a) in spot and (o, b) in spot
                     and test(dist(spot[o, a], spot[o, b]))] for o, d in days.items()}
        pairs = {o: p for o, p in pairs.items() if p}
        acc = []
        for i, j in combinations(sorted(pairs), 2):
            hits = []
            for d1, d2 in pairs[i]:
                for e1, e2 in pairs[j]:
                    ai, bi, aj, bj = (v[k] - centre for k in ((i, d1), (i, d2), (j, e1), (j, e2)))
                    g = ai @ bi + aj @ bj - ai @ bj - aj @ bi
                    hits.append(.5 if abs(g) < 1e-9 else float(g > 0))
            acc.append(np.mean(hits))
        out[arm] = {"observers": len(pairs), "observer_pairs": len(acc), "estimate": float(np.mean(acc)) if acc else None}
    return out


def main(cache, out):
    cache, out = Path(cache), Path(out)
    records, metric, where = load(cache, out)
    keys, vectors, order, rows, far, near, rng = setup(records, metric, where)
    has = {arm: set(rows[mask][:, :2].ravel()) for arm, mask in (("far", far), ("near", near))}
    both = np.isin(rows[:, :2], sorted(has["far"] & has["near"])).all(1)
    result = {"X1_same_observers": {"observers": len(has["far"] & has["near"]),
                                    "far": harness.public(harness.swap_test(vectors, rows[far & both], order, rng)),
                                    "near": harness.public(harness.swap_test(vectors, rows[near & both], order, rng))}}
    result["X1_same_observers"]["near_minus_far"] = place.difference(vectors, rows[near & both], rows[far & both],
                                                                     order, rng)
    loo = {}
    for arm, mask in (("far", far), ("near", near)):
        est = []
        for o in sorted(has[arm]):
            keep = mask & (rows[:, 0] != o) & (rows[:, 1] != o)
            hit = harness.correct(vectors, order[:1], rows[keep])[0]
            acc, defined = harness.pair_matrix(hit, rows[keep])
            est.append(acc[np.triu_indices(len(acc), 1)][defined[np.triu_indices(len(acc), 1)]].mean())
        loo[arm] = {"observers_left_out": len(est), "min": min(est), "max": max(est)}
    result["X2_leave_one_observer_out"] = loo
    fmt = defaultdict(set)
    for r in records:
        if r["background"] is not None:
            fmt[r["observer"], r["day"]].add(r["fmt"])
    cls = place.pair_class(place.block_places(records, keys, where))
    same = defaultdict(lambda: [0, 0])
    for a, b in combinations(range(len(keys)), 2):
        if keys[a][0] == keys[b][0] and cls[a, b]:
            c = same["far" if cls[a, b] == 2 else "near"]
            c[0] += len(fmt[keys[a]]) == 1 and fmt[keys[a]] == fmt[keys[b]]
            c[1] += 1
    result["X3_date_pairs_one_format"] = {arm: {"one_format": n, "date_pairs": t} for arm, (n, t) in same.items()}
    result["self_check_by_loops"] = by_loops(records, metric, where)
    print(json.dumps(harness.tidy(result), indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3])
