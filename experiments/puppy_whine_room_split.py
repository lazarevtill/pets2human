"""Does a puppy's whine profile match across the two recording rooms as well as within one room?
Plan: research/runs/2026-12-23-t50-whine-room-split.md (frozen in 1f3d29f).

    python -m experiments.puppy_whine_room_split DATABASE_XLSX

DATABASE_XLSX is database.xlsx of Philippe, Massenet and Reby, Zenodo 10.5281/zenodo.19050512 (CC BY 4.0),
kept outside Git. T-50's loader checks its SHA-256. The printed JSON is aggregate only: no puppy code, mother
name, file name, date or per-row value. PHEROMONE and BOTH were recorded in one room, CONTROL and HARNESS in
another, so every room contrast is a room-or-pheromone contrast.
"""

import json
import sys
from itertools import combinations

from experiments import puppy_whine_identity as study

np = study.np

SEED, NULL_DRAWS, BOOT_DRAWS = 20261223, 1000, 2000
CONDITIONS = ["CONTROL", "HARNESS", "PHEROMONE", "BOTH"]
STRATA = {"A_room_differs": [("CONTROL", "PHEROMONE"), ("HARNESS", "BOTH")],
          "B_harness_differs": [("CONTROL", "HARNESS"), ("PHEROMONE", "BOTH")],
          "D_both_differ": [("CONTROL", "BOTH"), ("HARNESS", "PHEROMONE")]}
GAP_CLASSES = [1.0, 1.5, 2.0, 2.5, 3.0]


def pair_score(x, puppy, day, cond, first, second, n):
    """T-50's swap rule on single rows of one condition pair. Returns n x n upper-triangle outcome sums,
    counts, and each puppy pair's gap class (mean of the two puppies' |day difference|)."""
    row = {c: {p: k for k, (p, cc) in enumerate(zip(puppy, cond)) if cc == c} for c in (first, second)}
    ids = np.array(sorted(set(row[first]) & set(row[second])))
    ka, kb = [row[first][p] for p in ids], [row[second][p] for p in ids]
    dist = ((x[ka][:, None, :] - x[kb][None, :, :]) ** 2).sum(axis=2)
    true = np.diag(dist)[:, None] + np.diag(dist)[None, :]
    swap = dist + dist.T
    outcome = (true < swap) + 0.5 * (true == swap)
    i, j = np.triu_indices(len(ids), 1)
    s, c, g = np.zeros((n, n)), np.zeros((n, n)), np.zeros((n, n))
    s[ids[i], ids[j]], c[ids[i], ids[j]] = outcome[i, j], 1
    gap = np.abs(day[ka] - day[kb])
    g[ids[i], ids[j]] = (gap[i] + gap[j]) / 2
    return s, c, g


def pooled(scores, pairs, gap=None):
    """Sum outcome and count matrices over condition pairs, optionally only puppy pairs of one gap class."""
    keep = [(s, c) if gap is None else (s * (g == gap), c * (g == gap)) for s, c, g in (scores[p] for p in pairs)]
    return sum(k[0] for k in keep), sum(k[1] for k in keep)


def acc(sc):
    return sc[0].sum() / sc[1].sum() if sc[1].sum() else np.nan


def cluster_bootstrap(results, cluster, draws, rng):
    """Resample clusters (puppies, or litters); every pair of distinct puppy copies counts once per copy.
    With cluster = range(n) this is T-50's puppy bootstrap. Same draws for every key."""
    sym = {k: (s + s.T, c + c.T) for k, (s, c) in results.items()}
    m = cluster.max() + 1
    out = {k: [] for k in results}
    for _ in range(draws):
        w = np.bincount(rng.integers(0, m, m), minlength=m)[cluster].astype(float)
        for k, (s, c) in sym.items():
            den = w @ c @ w
            out[k].append((w @ s @ w) / den if den else np.nan)
    return {k: np.array(v) for k, v in out.items()}


def standardised_delta(acc_a, acc_b, weights):
    ok = ~np.isnan(acc_a) & ~np.isnan(acc_b) & (weights > 0)
    return float((weights[ok] * (acc_b[ok] - acc_a[ok])).sum() / weights[ok].sum())


def puppy_gaps(puppy, day, cond, first, second):
    """Number of puppies by |day difference| between their two rows of one condition pair."""
    d1 = {p: int(d) for p, d, c in zip(puppy, day, cond) if c == first}
    d2 = {p: int(d) for p, d, c in zip(puppy, day, cond) if c == second}
    gaps = [abs(d1[p] - d2[p]) for p in d1 if p in d2]
    return {str(g): gaps.count(g) for g in sorted(set(gaps))}


def decide(p, acc_lo, delta_lo, delta_hi):
    """Frozen rule, checked in order."""
    if delta_lo > 0:
        return "falsifier met"
    if p < 0.05 and acc_lo > 0.5 and delta_hi < 0.05:
        return "supported within scope"
    return "inconclusive"


r4 = lambda v: None if np.isnan(v) else round(float(v), 4)


def run(data, null_draws=NULL_DRAWS, boot_draws=BOOT_DRAWS, seed=SEED):
    rng = np.random.default_rng(seed)
    puppy, day, cond, litter = data["puppy"], data["day"], data["condition"], data["litter"]
    n = puppy.max() + 1
    if len(set(zip(puppy.tolist(), cond.tolist()))) != len(puppy):
        raise ValueError("a puppy has two rows of one condition")
    arms = {"acoustic": study.by_cell(data["acoustic"], day, cond),
            "behaviour": study.by_cell(data["behaviour"], day, cond)}
    pairs = list(combinations(CONDITIONS, 2))
    score_all = lambda x, p: {pr: pair_score(x, p, day, cond, *pr, n) for pr in pairs}
    observed = {arm: score_all(x, puppy) for arm, x in arms.items()}
    strata = {arm: {name: pooled(observed[arm], prs) for name, prs in STRATA.items()} for arm in arms}

    # Null: labels permuted within day x condition cells (integer codes keep the draw order fixed).
    cells = day * 10 + np.array([CONDITIONS.index(c) for c in cond])
    null = {arm: {name: [] for name in STRATA} for arm in arms}
    for p in study.shuffles(puppy, cells, null_draws, rng):
        for arm, x in arms.items():
            sc = score_all(x, p)
            for name, prs in STRATA.items():
                null[arm][name].append(acc(pooled(sc, prs)))

    gaps = {name: {g: pooled(observed["acoustic"], prs, g) for g in GAP_CLASSES}
            for name, prs in STRATA.items() if name != "D_both_differ"}
    results = {f"{arm}:{name}": sc for arm in arms for name, sc in strata[arm].items()}
    results |= {f"pair:{a}-{b}": observed["acoustic"][(a, b)][:2] for a, b in pairs}
    results |= {f"gap:{name}:{g}": sc for name, by in gaps.items() for g, sc in by.items()}
    boot = cluster_bootstrap(results, np.arange(n), boot_draws, rng)
    lit = np.array([litter[puppy == p][0] for p in range(n)])
    lboot = cluster_bootstrap({k: results[k] for k in ("acoustic:A_room_differs", "acoustic:B_harness_differs")},
                              lit, boot_draws, rng)

    a, b, dd = (acc(strata["acoustic"][k]) for k in STRATA)
    delta_boot = boot["acoustic:B_harness_differs"] - boot["acoustic:A_room_differs"]
    p_a = study.pvalue(a, null["acoustic"]["A_room_differs"])
    out = {"rows_eligible": int(len(puppy)), "puppies": int(n),
           "litter_sizes": [int((lit == k).sum()) for k in range(lit.max() + 1)],
           "seed": seed, "null": "puppy labels shuffled within day x condition cells", "null_draws": null_draws,
           "bootstrap_draws": boot_draws, "features": {"acoustic": study.ACOUSTIC, "behaviour": study.BEHAVIOUR},
           "strata": {k: [list(p) for p in v] for k, v in STRATA.items()}}
    out["primary"] = {
        "acc_A_room_differs": r4(a), "acc_A_ci95": study.ci(boot["acoustic:A_room_differs"]), "acc_A_p": r4(p_a),
        "acc_A_null_mean": r4(np.mean(null["acoustic"]["A_room_differs"])),
        "acc_B_harness_differs": r4(b), "acc_B_ci95": study.ci(boot["acoustic:B_harness_differs"]),
        "acc_B_p": r4(study.pvalue(b, null["acoustic"]["B_harness_differs"])),
        "delta_B_minus_A": r4(b - a), "delta_ci95": study.ci(delta_boot),
        "comparisons_A": int(strata["acoustic"]["A_room_differs"][1].sum()),
        "comparisons_B": int(strata["acoustic"]["B_harness_differs"][1].sum())}
    pr = out["primary"]
    out["verdict"] = decide(p_a, pr["acc_A_ci95"][0], *pr["delta_ci95"])

    ba, bb = acc(strata["behaviour"]["A_room_differs"]), acc(strata["behaviour"]["B_harness_differs"])
    out["baseline_behaviour"] = {
        "acc_A": r4(ba), "acc_A_ci95": study.ci(boot["behaviour:A_room_differs"]),
        "acc_A_p": r4(study.pvalue(ba, null["behaviour"]["A_room_differs"])),
        "acc_B": r4(bb), "acc_B_ci95": study.ci(boot["behaviour:B_harness_differs"]),
        "delta_B_minus_A": r4(bb - ba),
        "delta_ci95": study.ci(boot["behaviour:B_harness_differs"] - boot["behaviour:A_room_differs"])}

    by_class, weights = {}, []
    for g in GAP_CLASSES:
        ca, cb = gaps["A_room_differs"][g], gaps["B_harness_differs"][g]
        by_class[str(g)] = {"acc_A": r4(acc(ca)), "comparisons_A": int(ca[1].sum()),
                            "acc_B": r4(acc(cb)), "comparisons_B": int(cb[1].sum())}
        weights.append(ca[1].sum() + cb[1].sum() if ca[1].sum() and cb[1].sum() else 0)
    weights = np.array(weights, float)
    obs_cls = {name: np.array([acc(gaps[name][g]) for g in GAP_CLASSES]) for name in gaps}
    boot_cls = {name: np.column_stack([boot[f"gap:{name}:{g}"] for g in GAP_CLASSES]) for name in gaps}
    std_boot = [standardised_delta(x, y, weights)
                for x, y in zip(boot_cls["A_room_differs"], boot_cls["B_harness_differs"])]
    out["C1_day_gap"] = {
        "puppies_by_gap": {f"{x}-{y}": puppy_gaps(puppy, day, cond, x, y) for x, y in pairs},
        "accuracy_by_pair_gap_class": by_class,
        "gap_standardised_delta": r4(standardised_delta(obs_cls["A_room_differs"], obs_cls["B_harness_differs"],
                                                        weights)),
        "gap_standardised_delta_ci95": study.ci(np.array(std_boot))}

    lit_delta = lboot["acoustic:B_harness_differs"] - lboot["acoustic:A_room_differs"]
    out["R1_litter_bootstrap"] = {
        "acc_A_ci95": study.ci(lboot["acoustic:A_room_differs"]), "delta_ci95": study.ci(lit_delta),
        "verdict_with_litter_intervals": decide(p_a, study.ci(lboot["acoustic:A_room_differs"])[0],
                                                *study.ci(lit_delta))}
    stratum_of = {p: name for name, prs in STRATA.items() for p in prs}
    out["S1_condition_pairs"] = {
        f"{x}-{y}": {"stratum": stratum_of[(x, y)], "acc": r4(acc(observed["acoustic"][(x, y)])),
                     "ci95": study.ci(boot[f"pair:{x}-{y}"]),
                     "comparisons": int(observed["acoustic"][(x, y)][1].sum())} for x, y in pairs}
    bd = boot["acoustic:D_both_differ"]
    out["S2_both_differ"] = {
        "acc_D": r4(dd), "acc_D_ci95": study.ci(bd), "acc_D_p": r4(study.pvalue(dd, null["acoustic"]["D_both_differ"])),
        "B_minus_D": r4(b - dd), "B_minus_D_ci95": study.ci(boot["acoustic:B_harness_differs"] - bd),
        "A_minus_D": r4(a - dd), "A_minus_D_ci95": study.ci(boot["acoustic:A_room_differs"] - bd)}
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(json.dumps(run(study.load(sys.argv[1])), indent=1))
