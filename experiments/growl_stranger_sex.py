"""T-97: within the same dog, does growl dF differ between a threatening man and a threatening woman?

    python -I experiments/growl_stranger_sex.py 265_2024_3452_MOESM1_ESM.xlsx > OUT.json
    python -I experiments/growl_stranger_sex.py 265_2024_3452_MOESM1_ESM.xlsx --explore > EXPLORE.json
    python -I experiments/growl_stranger_sex.py 265_2024_3452_MOESM1_ESM.xlsx --after-check > AFTER_CHECK.json

S180 workbook, sheet `acoust` only. Dogs are the units; nothing is fitted or tuned. Prints aggregate
numbers only: never a dog code, file name or per-dog value. Plan: research/runs/2026-12-23-growl-stranger-sex-within-dog.md
"""

import json
import sys
from functools import lru_cache
from itertools import chain, combinations
from pathlib import Path

import numpy as np

if not __package__:  # run as a script under -I, which keeps the repository off sys.path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.growl_sex_label_audit import HEADER, check_digest, read_workbook

SEED = 20261223
BOOT, DRAWS = 10_000, 100_000
OUTCOMES = {"dF": 2, "pitchm": 1, "cl": 3}  # column index in `acoust`
DOG, GROUP, TEST, SIZE, SEX = 4, 6, 7, 8, 9  # SEX is the second column named g
MAN, LARGE = 1.0, 1.0  # second g: 1 man, 2 woman; s: 1 large, 2 small (checked in the plan)
PRINTED = {"dF": 1113.50, "pitchm": 122.26, "cl": 1.45}  # growl-level means printed in the 2024 paper


def load(rows, growls=215, dogs=56):
    """Validate `acoust` and return {dog: {"group", 1: test, 2: test}} with stranger codes and values per test."""
    if rows[0] != HEADER:
        raise ValueError("acoust header differs from the pinned layout")
    body = [r + [None] * (len(HEADER) - len(r)) for r in rows[1:] if len(r) > DOG and r[DOG] not in (None, "")]
    raw = {}
    for r in body:
        if not all(isinstance(r[i], float) for i in (*OUTCOMES.values(), TEST, SIZE, SEX)):
            raise ValueError("a used value is missing or not numeric")
        d = raw.setdefault(r[DOG], {"group": r[GROUP], 1.0: [], 2.0: []})
        if d["group"] != r[GROUP]:
            raise ValueError("stranger pairing varies within a dog")
        d[r[TEST]].append(r)  # KeyError on a test code other than 1 or 2
    if len(body) != growls or len(raw) != dogs:
        raise ValueError(f"expected {growls} growls and {dogs} dogs, got {len(body)} and {len(raw)}")
    out = {}
    for dog, d in raw.items():
        entry = {"group": d["group"]}
        for t in (1, 2):
            rs = d[float(t)]
            sex, size = {r[SEX] for r in rs}, {r[SIZE] for r in rs}
            if not rs or len(sex) != 1 or len(size) != 1:
                raise ValueError("a test has no growl, or its stranger varies")
            entry[t] = {"sex": sex.pop(), "size": size.pop(), **{k: [r[i] for r in rs] for k, i in OUTCOMES.items()}}
        if (d["group"] == "g") == (entry[1]["sex"] == entry[2]["sex"]):
            raise ValueError("stranger sexes do not match the pairing code")
        out[dog] = entry
    return out


def period_diff(dogs, outcome, one=False):
    """e = test 2 − test 1 per dog, from the mean of each test's growls (or its first-listed growl)."""
    pick = (lambda v: v[0]) if one else np.mean
    return np.array([pick(d[2][outcome]) - pick(d[1][outcome]) for d in dogs])


def crossover(e, a_first):
    """A − B within dog from e = test 2 − test 1: ½(mean e of B-first − mean e of A-first). Additive order cancels."""
    return 0.5 * (e[~a_first].mean() - e[a_first].mean())


@lru_cache(maxsize=None)
def _splits(n, k):
    return np.fromiter(chain.from_iterable(combinations(range(n), k)), dtype=np.int16).reshape(-1, k)


def exact_p(e, a_first):
    """Two-sided exact p over every assignment of the A-first label with the observed group sizes."""
    n, k = len(e), int(a_first.sum())
    s = e[_splits(n, k)].sum(axis=1)
    stats = 0.5 * ((e.sum() - s) / (n - k) - s / k)
    return float(np.mean(np.abs(stats) >= abs(crossover(e, a_first)) - 1e-9)), len(stats)


def perm_p(e, a_first, groups, seed=SEED, draws=DRAWS):
    """Monte Carlo two-sided p, A-first labels permuted within each group."""
    rng = np.random.default_rng(seed)
    lab = np.empty((draws, len(e)), bool)
    for g in np.unique(groups):
        j = np.flatnonzero(groups == g)
        lab[:, j] = rng.permuted(np.tile(a_first[j], (draws, 1)), axis=1)
    k = int(a_first.sum())
    s = lab @ e
    stats = 0.5 * ((e.sum() - s) / (len(e) - k) - s / k)
    return float((1 + np.sum(np.abs(stats) >= abs(crossover(e, a_first)) - 1e-9)) / (1 + draws))


def strata_mean(x, strata):
    return float(np.mean([x[strata == s].mean() for s in np.unique(strata)]))


def signflip_p(x, strata, seed=SEED, draws=DRAWS):
    """Monte Carlo two-sided p for the equal-weight mean of stratum means, signs flipped at random (assumes symmetry about 0)."""
    rng = np.random.default_rng(seed)
    flips = rng.choice([-1.0, 1.0], size=(draws, len(x))) * x
    stats = np.mean([flips[:, strata == s].mean(axis=1) for s in np.unique(strata)], axis=0)
    return float((1 + np.sum(np.abs(stats) >= abs(strata_mean(x, strata)) - 1e-9)) / (1 + draws))


def bootstrap(stat, strata, seed=SEED, draws=BOOT):
    """95% percentile interval of stat(indices), resampling units with replacement within each stratum."""
    rng = np.random.default_rng(seed)
    cells = [np.flatnonzero(strata == s) for s in np.unique(strata)]
    vals = [stat(np.concatenate([rng.choice(c, len(c)) for c in cells])) for _ in range(draws)]
    return [float(v) for v in np.percentile(vals, [2.5, 97.5])]


def holm(ps):
    order = sorted(range(len(ps)), key=ps.__getitem__)
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


def verdict(p, ci, margin):
    if p < 0.05 and (ci[0] > 0 or ci[1] < 0):
        return "supported"
    if -margin < ci[0] and ci[1] < margin:
        return "contradicted"
    return "inconclusive"


def arm(e, a_first):
    """Crossover estimate (A − B), exact p and interval stratified by order."""
    est = crossover(e, a_first)
    p, splits = exact_p(e, a_first)
    ci = bootstrap(lambda i: crossover(e[i], a_first[i]), a_first)
    d = np.where(a_first, -e, e)  # A − B per dog
    return {"estimate": est, "ci95": ci, "p_exact": p, "splits": splits, "dogs": len(e),
            "a_first": int(a_first.sum()), "mean_diff_a_first": float(d[a_first].mean()),
            "mean_diff_b_first": float(d[~a_first].mean()), "dogs_negative": int(np.sum(d < 0))}


def analyse(dogs):
    allds = list(dogs.values())
    mixed = [d for d in allds if d["group"] == "g"]
    same = [d for d in allds if d["group"] != "g"]
    man_first = np.array([d[1]["sex"] == MAN for d in mixed])
    shared = np.array([d[1]["size"] == d[2]["size"] for d in mixed])
    large_first = np.array([d[1]["size"] == LARGE for d in same])
    same_group = np.array([d["group"] for d in same])
    res = {"counts": {"dogs": len(allds), "growls": sum(len(d[t]["dF"]) for d in allds for t in (1, 2)),
                      "mixed": len(mixed), "man_first": int(man_first.sum()), "same_sex": len(same),
                      "same_sex_large_first": int(large_first.sum()), "mixed_same_size_class": int(shared.sum())},
           "printed_means_check": {}, "margin": {}, "primary_and_secondary": {}, "controls": {}}
    for k in OUTCOMES:
        growl_vals = [v for d in allds for t in (1, 2) for v in d[t][k]]
        res["printed_means_check"][k] = {"sheet": float(np.mean(growl_vals)), "paper": PRINTED[k]}
        res["margin"][k] = 0.2 * float(np.std([np.mean(d[1][k] + d[2][k]) for d in allds], ddof=1))
        e = period_diff(mixed, k)
        a = arm(e, man_first)
        a["p_signflip_within_order"] = signflip_p(np.where(man_first, -e, e), man_first)
        a["verdict_rule"] = verdict(a["p_exact"], a["ci95"], res["margin"][k])
        a["ci_inside_margin"] = -res["margin"][k] < a["ci95"][0] and a["ci95"][1] < res["margin"][k]
        res["primary_and_secondary"][k] = a
        loo = [crossover(np.delete(e, i), np.delete(man_first, i)) for i in range(len(e))]
        es = period_diff(same, k)
        res["controls"][k] = {
            "1_order_same_sex": {"mean_test2_minus_test1": float(es.mean()),
                                 "ci95": bootstrap(lambda i: es[i].mean(), np.zeros(len(es))),
                                 "p_signflip": signflip_p(es, np.zeros(len(es)))},
            "1_order_mixed": {"estimate": strata_mean(e, man_first),
                              "ci95": bootstrap(lambda i: strata_mean(e[i], man_first[i]), man_first)},
            "2_stature_large_minus_small_same_sex": {
                "estimate": crossover(es, large_first),
                "ci95": bootstrap(lambda i: crossover(es[i], large_first[i]),
                                  np.char.add(same_group, large_first.astype(str))),
                "p_perm_within_group": perm_p(es, large_first, same_group)},
            "3_leave_one_dog_out": [float(min(loo)), float(max(loo))],
            "4_one_growl_per_test": arm(period_diff(mixed, k, one=True), man_first),
            "5_same_size_class": arm(e[shared], man_first[shared]),
        }
    keys = list(OUTCOMES)
    for k, adj in zip(keys, holm([res["primary_and_secondary"][k]["p_exact"] for k in keys])):
        res["primary_and_secondary"][k]["p_holm_over_3"] = adj
    res["verdict"] = res["primary_and_secondary"]["dF"]["verdict_rule"]
    return res


def explore(dogs):
    """Exploratory, chosen after scoring: order shift (test 2 − test 1) per pairing group, balanced over the
    other factor (stranger sex in the mixed group, size class in the same-sex groups), and mixed minus same-sex."""
    out, parts = {}, {}
    for name, members in (("m", "m"), ("f", "f"), ("mixed", "g"), ("same_sex", "mf")):
        ds = [d for d in dogs.values() if d["group"] in members]
        if not ds:
            continue
        e = period_diff(ds, "dF")
        other = np.array([d[1]["sex"] == MAN for d in ds] if members == "g" else [d[1]["size"] == LARGE for d in ds])
        cells = np.char.add(np.array([d["group"] for d in ds]), other.astype(str))
        parts[name] = (e, other, cells)
        out[name] = {"dogs": len(ds), "order_shift_dF": strata_mean(e, other),
                     "ci95": bootstrap(lambda i: strata_mean(e[i], other[i]), cells)}
    (e1, o1, c1), (e2, o2, c2) = parts["mixed"], parts["same_sex"]
    e, o, c = np.concatenate([e1, e2]), np.concatenate([o1, o2]), np.concatenate([c1, c2])
    n1 = len(e1)

    def diff(i):
        a, b = i[i < n1], i[i >= n1]
        return strata_mean(e[a], o[a]) - strata_mean(e[b], o[b])
    out["mixed_minus_same_sex"] = {"estimate": diff(np.arange(len(e))), "ci95": bootstrap(diff, c)}
    return out


def after_check(dogs):
    """Exploratory, added after the independent check (needs scipy): per outcome, the robust location of the
    man − woman shift, whether the falsifier could be met at this n, and whether the order groups differ as dogs
    (dog mean over both tests; in a 2×2 crossover this is the carry-over test)."""
    from scipy import stats
    mixed = [d for d in dogs.values() if d["group"] == "g"]
    mf = np.array([d[1]["sex"] == MAN for d in mixed])
    out = {}
    for k in OUTCOMES:
        e = period_diff(mixed, k)
        d = np.where(mf, -e, e)  # man − woman per dog
        nz = d[d != 0]
        se = 0.5 * float(np.sqrt(e[mf].var(ddof=1) / mf.sum() + e[~mf].var(ddof=1) / (~mf).sum()))
        margin = 0.2 * float(np.std([np.mean(x[1][k] + x[2][k]) for x in dogs.values()], ddof=1))  # as in analyse
        level = np.array([0.5 * (np.mean(x[1][k]) + np.mean(x[2][k])) for x in mixed])
        out[k] = {
            "robust_location": {"strata_median": 0.5 * float(np.median(d[mf]) + np.median(d[~mf])),
                                "trimmed_mean_10pct": float(stats.trim_mean(d, 0.1)),
                                "dogs_positive": int(np.sum(nz > 0)), "dogs_nonzero": len(nz),
                                "p_sign_test": float(stats.binomtest(int(np.sum(nz > 0)), len(nz)).pvalue) if len(nz) else 1.0},
            "falsifier_reach": {"se": se, "half_width_at_zero": 1.96 * se, "margin": margin,
                                "contradicted_reachable": bool(1.96 * se < margin),
                                "dogs_factor_needed": (1.96 * se / margin) ** 2 if margin else None},
            "order_groups_as_dogs": {
                "man_first_mean": float(level[mf].mean()), "woman_first_mean": float(level[~mf].mean()),
                "p_welch": float(stats.ttest_ind(level[mf], level[~mf], equal_var=False).pvalue),
                "p_mann_whitney_exact": float(stats.mannwhitneyu(level[mf], level[~mf], method="exact").pvalue)},
        }
    return out


def _round(x):
    if isinstance(x, float):
        return round(x, 4)
    if isinstance(x, dict):
        return {k: _round(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_round(v) for v in x]
    return x


def main(argv):
    check_digest(argv[1])
    dogs = load(read_workbook(argv[1])["acoust"])
    if "--explore" in argv:
        json.dump({"exploratory": "chosen after scoring", "seed": SEED, **_round(explore(dogs))}, sys.stdout, indent=1)
        print()
        return
    if "--after-check" in argv:
        json.dump({"exploratory": "added after the independent check", **_round(after_check(dogs))}, sys.stdout, indent=1)
        print()
        return
    res = analyse(dogs)
    res = {"source": "S180 ESM 1, sheet acoust", "seed": SEED, "estimand": "man minus woman (A minus B), Hz or s",
           **_round(res)}
    json.dump(res, sys.stdout, indent=1, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main(sys.argv)
