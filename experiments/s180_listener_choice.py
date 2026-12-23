"""S180 listener choices with dogs, not answers, as the units (T-99).

    python -I experiments/s180_listener_choice.py 265_2024_3452_MOESM1_ESM.xlsx --out OUT.json

Pongrácz, Dobos, Zsilák, Faragó and Ferdinandy (2024), Behav Ecol Sociobiol 78:37, ESM 1, CC BY 4.0.
Plan: research/runs/2026-12-23-s180-listener-choice-dog-units.md. No model is fitted.
Prints and writes aggregates only: never dog names, listener numbers or sound file names.
"""

import argparse
import json
import platform
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import scipy
from scipy.stats import binomtest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # so `python -I` finds the package
from experiments.growl_sex_label_audit import check_digest, read_workbook  # noqa: E402

SEED = 20261223
DRAWS = 10_000
MAN, WOMAN = 1.0, 2.0  # s_gender codes: the two-men group has only 1, the two-women group only 2
LARGER = 1.0  # s_size code with the higher stranger body weight and height within each sex
PUBLISHED = {  # ESM 2 tables, listener random intercept only
    "woman_growl": {"odds_ratio": 1.148, "ci": [1.069, 1.232], "answers": 3041, "listeners": 299, "table": "S12"},
    "larger_stranger_growl": {"odds_ratio": 0.948, "ci": [0.894, 1.006], "answers": 4401, "listeners": 305, "table": "S10"},
    "heavier_dog": {"odds_ratio": 1.496, "ci": [1.397, 1.602], "answers": 3724, "listeners": 296, "table": "S1"},
    "all": {"answers": 11166, "listeners": 311}, "test": {"answers": 7442, "listeners": 310},
}
EXPECT = {"rows": 2787, "dogs": 23, "listeners": 274, "woman_first": 12, "man_first": 11}
MARGIN = 0.034  # published effect: 1.148 / 2.148 - 0.5, rounded as in the plan


def records(sheets, name):
    head, *rows = sheets[name]
    return [dict(zip(head, r + [None] * (len(head) - len(r)))) for r in rows if r]


def chosen(r):
    """1 or 2: the chosen growl. sound1 is the growl played first, on start_side (plan, design facts)."""
    return 1 if r["chosen_side"] == r["start_side"] else 2


def audit_mapping(rows, weight):
    """Mismatch counts of the derived choice against the authors' columns; all must be 0 before scoring."""
    t = [r for r in rows if r["test"] == "t"]
    b = [r for r in rows if r["test"] == "b"]
    unequal = [r for r in b if weight[r["sound1"]] != weight[r["sound2"]]]
    mixed = [r["s_gender1"] != r["s_gender2"] for r in t]
    # Amendment 1: the authors fill g_ch only on mixed rows and s_ch only on same-sex rows
    return {
        "g_ch": sum(r["g_ch"] is not None and r["g_ch"] != r[f"s_gender{chosen(r)}"] for r in t),
        "g_ch_empty_on_mixed": sum(r["g_ch"] is None for r, m in zip(t, mixed) if m),
        "t_ch": sum(r["t_ch"] != r[f"trial{chosen(r)}"] for r in t),
        "s_ch": sum(r["s_ch"] is not None and r["s_ch"] != r[f"s_size{chosen(r)}"] for r in t),
        "s_ch_empty_on_same_sex": sum(r["s_ch"] is None for r, m in zip(t, mixed) if not m),
        "correct": sum(r["correct"] != float(r["chosen_side"] == r["blt"]) for r in b if r["correct"] is not None),
        "blt_vs_acoust_weight": sum((r["blt"] == r["start_side"]) != (weight[r["sound1"]] > weight[r["sound2"]])
                                    for r in unequal),
        "b_rows_unequal_weight": len(unequal),
        "b_rows_without_correct": sum(r["correct"] is None for r in b),
    }


def stratified(rows, outcome, first):
    """Count matrices and strata for a same-dog comparison.

    outcome(r) -> 0/1 for one answer; first(r, i) -> True if growl i is the stratum-defining growl
    and came from test 1. Returns listener x dog answer and outcome counts, the stratum per dog
    (1 = defining growl recorded first) and the index maps.
    """
    dogs = sorted({r["name1"] for r in rows})
    listeners = sorted({r["ID"] for r in rows})
    di, li = {d: i for i, d in enumerate(dogs)}, {x: i for i, x in enumerate(listeners)}
    strata = {}
    for r in rows:
        strata.setdefault(r["name1"], set()).add(first(r))
    if any(len(s) != 1 for s in strata.values()):
        raise ValueError("a dog falls in both strata")
    N = np.zeros((len(listeners), len(dogs)))
    Y = np.zeros_like(N)
    for r in rows:
        N[li[r["ID"]], di[r["name1"]]] += 1
        Y[li[r["ID"]], di[r["name1"]]] += outcome(r)
    stratum = np.array([int(next(iter(strata[d]))) for d in dogs])
    return N, Y, stratum, listeners


def dog_level(N, Y, stratum, lw, dw):
    """P per draw: equal-weight mean over strata of the dog-weighted mean of per-dog shares.

    lw: (B, listeners) listener weights; dw: (B, dogs) dog weights. A dog with no answers left in a
    draw is dropped from its stratum mean for that draw.
    """
    n, y = lw @ N, lw @ Y
    ok = n > 0
    p = np.where(ok, y / np.where(ok, n, 1), 0.0)
    w = dw * ok
    levels = np.unique(stratum)
    return sum((w[:, stratum == s] * p[:, stratum == s]).sum(1) / w[:, stratum == s].sum(1) for s in levels) / len(levels)


def multinomial(rng, draws, n, pool=None):
    """Resampling counts: len(pool) units drawn with replacement from `pool` (default all n)."""
    pool = np.arange(n) if pool is None else np.asarray(pool)
    out = np.zeros((draws, n))
    out[:, pool] = rng.multinomial(len(pool), np.full(len(pool), 1 / len(pool)), size=draws)
    return out


def interval(x):
    if not np.all(np.isfinite(x)):
        raise ValueError("non-finite bootstrap draw")
    lo, hi = np.percentile(x, [2.5, 97.5])
    return [round(float(lo), 4), round(float(hi), 4)]


def bootstrap(N, Y, stratum, mode="both", draws=DRAWS, seed=SEED):
    """Two-way bootstrap: listeners over all, then dogs within each stratum (sorted). One generator per call."""
    rng = np.random.default_rng(seed)
    L, D = N.shape
    lw = multinomial(rng, draws, L) if mode in ("both", "listeners") else np.ones((draws, L))
    dw = (sum(multinomial(rng, draws, D, np.flatnonzero(stratum == s)) for s in np.unique(stratum))
          if mode in ("both", "dogs") else np.ones((draws, D)))
    return interval(dog_level(N, Y, stratum, lw, dw))


def point(N, Y, stratum, drop=None):
    dw = np.ones((1, N.shape[1]))
    if drop is not None:
        dw[0, drop] = 0
    return float(dog_level(N, Y, stratum, np.ones((1, N.shape[0])), dw)[0])


def sign_flip_p(x):
    """Exact two-sided p of |sum(x)| over all 2^n sign patterns (meet in the middle)."""
    x = np.asarray(x, float)
    t = abs(x.sum()) - 1e-12
    if t <= 0:
        return 1.0

    def sums(v):
        s = np.zeros(1)
        for a in v:
            s = np.concatenate([s + a, s - a])
        return s

    a, b = sums(x[: len(x) // 2]), np.sort(sums(x[len(x) // 2:]))
    hits = (len(b) - np.searchsorted(b, t - a, side="left")) + np.searchsorted(b, -t - a, side="right")
    return float(hits.sum() / (len(a) * len(b)))


def flip_terms(N, Y, stratum):
    """c_d (p_d - 0.5) with c_d = 1/2 / (dogs in the stratum), so the terms sum to P - 0.5."""
    p = Y.sum(0) / N.sum(0)
    size = {s: (stratum == s).sum() for s in np.unique(stratum)}
    return np.array([(p[d] - 0.5) / len(size) / size[stratum[d]] for d in range(len(p))])


def decide(p, ci, published=0.5 + MARGIN):
    if p < 0.05 and ci[0] > 0.5:
        return "supported" + (", smaller than the published effect" if ci[1] < published else "")
    if p < 0.05 and ci[1] < 0.5:
        return "contradicted (reverse direction)"
    if 0.5 - MARGIN <= ci[0] and ci[1] <= 0.5 + MARGIN:
        return "contradicted"
    return "inconclusive"


def summary(N, Y, stratum, exact=True):
    p_d = Y.sum(0) / N.sum(0)
    P = point(N, Y, stratum)
    k, n = int(Y.sum()), int(N.sum())
    out = {
        "answers": n, "dogs": int(N.shape[1]), "listeners": int((N.sum(1) > 0).sum()),
        "dogs_per_stratum": {"defining growl recorded first": int((stratum == 1).sum()),
                             "defining growl recorded second": int((stratum == 0).sum())},
        "P": round(P, 4),
        "P_by_stratum": {"recorded first": round(float(p_d[stratum == 1].mean()), 4),
                         "recorded second": round(float(p_d[stratum == 0].mean()), 4)},
        "ci_two_way": bootstrap(N, Y, stratum),
        "ci_dogs_only": bootstrap(N, Y, stratum, "dogs"),
        "ci_listeners_only": bootstrap(N, Y, stratum, "listeners"),
        "answer_level": {"share": round(k / n, 4), "chosen": k,
                         "ci_exact_binomial": [round(v, 4) for v in binomtest(k, n).proportion_ci()],
                         "p_binomial": float(binomtest(k, n).pvalue)},
        "dogs_above_half": int((p_d > 0.5).sum()), "dogs_below_half": int((p_d < 0.5).sum()),
        "per_dog_shares_sorted": sorted(round(float(v), 4) for v in p_d),
        "per_dog_answers_range": [int(N.sum(0).min()), int(N.sum(0).max())],
    }
    if exact:
        out["p_sign_flip_exact"] = sign_flip_p(flip_terms(N, Y, stratum))
    loo = [point(N, Y, stratum, drop=d) for d in range(N.shape[1])]
    out["leave_one_dog_out_range"] = [round(min(loo), 4), round(max(loo), 4)]
    return out


def positive_control(rows, draws=DRAWS, seed=SEED):
    """Share choosing the heavier dog in two-dog pairs; multiway bootstrap over dogs, crossed with listeners."""
    rows = [r for r in rows if r["correct"] is not None]
    dogs = sorted({r["name1"] for r in rows} | {r["name2"] for r in rows})
    listeners = sorted({r["ID"] for r in rows})
    di, li = {d: i for i, d in enumerate(dogs)}, {x: i for i, x in enumerate(listeners)}
    d1, d2 = (np.array([di[r[k]] for r in rows]) for k in ("name1", "name2"))
    li_ = np.array([li[r["ID"]] for r in rows])
    y = np.array([r["correct"] for r in rows], float)
    rng = np.random.default_rng(seed)
    lw = multinomial(rng, draws, len(listeners))
    dw = multinomial(rng, draws, len(dogs))
    with np.errstate(invalid="ignore"):
        est = np.concatenate([(w * y).sum(1) / w.sum(1) for w in
                              (lw[c][:, li_] * dw[c][:, d1] * dw[c][:, d2] for c in np.array_split(np.arange(draws), 20))])
    k, n = int(y.sum()), len(y)
    empty = ~np.isfinite(est)  # a draw can miss every sampled pair; only possible with few dogs
    ci = interval(est[~empty])
    return {"answers": n, "dogs": len(dogs), "listeners": len(listeners), "share": round(k / n, 4),
            "ci_multiway": ci, "passes": ci[0] > 0.5, "draws_without_pairs": int(empty.sum()),
            "ci_exact_binomial_answer_level": [round(v, 4) for v in binomtest(k, n).proportion_ci()]}


def gap(rows):
    """Released rows and listeners against the paper's counts, per published subset."""
    t = [r for r in rows if r["test"] == "t"]
    subsets = {
        "all": rows, "control (b)": [r for r in rows if r["test"] == "b" and r["correct"] is not None],
        "test (t)": t, "same-sex (t)": [r for r in t if r["s_gender1"] == r["s_gender2"]],
        "mixed-sex (t)": [r for r in t if r["s_gender1"] != r["s_gender2"]],
    }
    paper = {"all": PUBLISHED["all"], "control (b)": PUBLISHED["heavier_dog"], "test (t)": PUBLISHED["test"],
             "same-sex (t)": PUBLISHED["larger_stranger_growl"], "mixed-sex (t)": PUBLISHED["woman_growl"]}
    return {k: {"released_answers": len(v), "released_listeners": len({r["ID"] for r in v}),
                "paper_answers": paper[k]["answers"], "paper_listeners": paper[k]["listeners"]}
            for k, v in subsets.items()}


def balance(rows):
    """Playback order and side of the woman growl, and choices of the second-played growl and the right side."""
    n = len(rows)
    share = lambda f: round(sum(map(f, rows)) / n, 4)  # noqa: E731
    return {
        "woman_growl_played_first": share(lambda r: r["s_gender1"] == WOMAN),
        "woman_growl_on_left": share(lambda r: (r["s_gender1"] == WOMAN) == (r["start_side"] == "left")),
        "chose_second_played": share(lambda r: chosen(r) == 2),
        "chose_right_side": share(lambda r: r["chosen_side"] == "right"),
    }


def analyse(sheets, expect=EXPECT):
    rows = records(sheets, "data")
    weight = {r["sound"]: r["w"] for r in records(sheets, "acoust") if r["sound"] is not None}
    t = [r for r in rows if r["test"] == "t"]
    if any(r["name1"] != r["name2"] for r in t):
        raise ValueError("a same-dog row has two dogs")
    mapping = audit_mapping(rows, weight)
    if any(mapping[k] for k in ("g_ch", "g_ch_empty_on_mixed", "t_ch", "s_ch", "s_ch_empty_on_same_sex",
                                 "correct", "blt_vs_acoust_weight")):
        raise ValueError(f"choice mapping fails the frozen checks: {mapping}")

    mixed = [r for r in t if r["s_gender1"] != r["s_gender2"]]
    woman = lambda r: float(r[f"s_gender{chosen(r)}"] == WOMAN)  # noqa: E731
    woman_first = lambda r: r["trial1" if r["s_gender1"] == WOMAN else "trial2"] == 1  # noqa: E731
    N, Y, stratum, listeners = stratified(mixed, woman, woman_first)
    got = {"rows": len(mixed), "dogs": N.shape[1], "listeners": len(listeners),
           "woman_first": int((stratum == 1).sum()), "man_first": int((stratum == 0).sum())}
    if got != expect:
        raise ValueError(f"eligible set {got} is not the frozen {expect}")
    primary = summary(N, Y, stratum)
    primary["verdict"] = decide(primary["p_sign_flip_exact"], primary["ci_two_way"])

    same = [r for r in t if r["s_gender1"] == r["s_gender2"]]
    larger = lambda r: float(r[f"s_size{chosen(r)}"] == LARGER)  # noqa: E731
    larger_first = lambda r: r["trial1" if r["s_size1"] == LARGER else "trial2"] == 1  # noqa: E731
    secondary = summary(*stratified(same, larger, larger_first)[:3])

    by_order = {}
    for label, keep in (("woman_played_first", True), ("woman_played_second", False)):
        sub = [r for r in mixed if (r["s_gender1"] == WOMAN) == keep]
        Ns, Ys, ss, _ = stratified(sub, woman, woman_first)
        by_order[label] = {"answers": len(sub), "P": round(point(Ns, Ys, ss), 4), "ci_two_way": bootstrap(Ns, Ys, ss)}

    final = {r["#"] for r in records(sheets, "subject final") if r.get("#") is not None}
    sub = [r for r in mixed if r["ID"] in final]
    Nf, Yf, sf, lf = stratified(sub, woman, woman_first)
    listener_set = {"answers": len(sub), "listeners": len(lf), "dogs": Nf.shape[1],
                    "P": round(point(Nf, Yf, sf), 4), "ci_two_way": bootstrap(Nf, Yf, sf)}

    return {
        "plan": "research/runs/2026-12-23-s180-listener-choice-dog-units.md",
        "seed": SEED, "draws": DRAWS,
        "runtime": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
        "published": PUBLISHED,
        "gap_to_paper": gap(rows),
        "mapping_checks_mismatches": mapping,
        "primary_woman_growl": primary,
        "control1_heavier_dog": positive_control([r for r in rows if r["test"] == "b"]),
        "control2_larger_stranger_growl": secondary,
        "control5_balance": balance(mixed),
        "control5_by_playback_order": by_order,
        "control6_subject_final_listeners": listener_set,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("xlsx")
    ap.add_argument("--out")
    ap.add_argument("--no-digest", action="store_true", help="tests only")
    a = ap.parse_args(argv)
    if not a.no_digest:
        check_digest(a.xlsx)
    result = analyse(read_workbook(a.xlsx))
    text = json.dumps(result, indent=1, ensure_ascii=False)
    if a.out:
        Path(a.out).write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
