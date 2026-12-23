"""S180 same-dog growl pairs: do listeners call the lower-dF growl the 'larger dog', with dogs as units? (T-99)

    python -I experiments/s180_formant_choice.py 265_2024_3452_MOESM1_ESM.xlsx --out OUT.json

Pongrácz, Dobos, Zsilák, Faragó and Ferdinandy (2024), Behav Ecol Sociobiol 78:37, ESM 1, CC BY 4.0.
Plan: research/runs/2026-12-23-s180-formant-choice-within-dog.md. No model is fitted.
Prints and writes aggregates only: never dog names, listener numbers or sound file names.
"""

import argparse
import json
import platform
import sys
from pathlib import Path

import numpy as np
import scipy
from scipy.stats import binomtest, rankdata

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # so `python -I` finds the package
from experiments.growl_sex_label_audit import check_digest, read_workbook  # noqa: E402

SEED = 20261223
DRAWS = 10_000
FLIPS = 100_000
MARGIN = 0.034  # #99's margin: the published woman-growl effect, 1.148 / 2.148 - 0.5
EXPECT = {"answers": 6802, "dogs": 56, "listeners": 283, "b_answers": 3400, "b_dogs": 56,
          "mixed_dogs": 23, "same_sex_dogs": 33, "both_test_dogs": 18}
PUBLISHED = {  # ESM 2, intercept-only models with a listener random intercept
    "lower_dF_within_dog": {"odds_ratio": 0.888, "ci": [0.847, 0.930], "answers": 7442, "table": "S9"},
    "lower_pitch_within_dog": {"odds_ratio": 1.407, "ci": [1.331, 1.489], "answers": 7282, "table": "S7"},
    "longer_within_dog": {"odds_ratio": 1.115, "ci": [1.066, 1.167], "answers": 7442, "table": "S8"},
    "lower_dF_between_dogs": {"odds_ratio": 1.336, "ci": [1.252, 1.426], "answers": 3724, "table": "S4"},
    "heavier_dog": {"odds_ratio": 1.496, "ci": [1.397, 1.602], "answers": 3724, "table": "S1"},
}


def records(rows):
    head, *body = rows
    return [dict(zip(head, r + [None] * (len(head) - len(r)))) for r in body if r]


def chosen(r):
    """1 or 2: the chosen growl. sound1 is played first, on start_side (plan, design facts)."""
    return 1 if r["chosen_side"] == r["start_side"] else 2


def lower(r, c):
    """1 or 2: the growl with the lower value of measure c (dF, pitchm or cl)."""
    return 1 if r[f"{c}_1"] < r[f"{c}_2"] else 2


def design_audit(t, b, acoust):
    """Mismatch counts of the design columns against `acoust`; all must be 0."""
    out = {f"acoust_{c}": sum(abs(acoust[r[f"sound{k}"]][c] - r[f"{c}_{k}"]) > 1e-6 for r in t + b for k in "12")
           for c in ("dF", "pitchm", "cl")}
    out["acoust_trial"] = sum(acoust[r[f"sound{k}"]]["t"] != r[f"trial{k}"] for r in t for k in "12")
    out["t_two_dogs"] = sum(acoust[r["sound1"]]["dog"] != acoust[r["sound2"]]["dog"] or r["name1"] != r["name2"]
                            for r in t)
    unequal = [r for r in b if acoust[r["sound1"]]["w"] != acoust[r["sound2"]]["w"]]
    out["blt_vs_acoust_weight"] = sum((r["blt"] == r["start_side"]) != (acoust[r["sound1"]]["w"] > acoust[r["sound2"]]["w"])
                                      for r in unequal)
    out["dF_tie_or_missing"] = sum(r["dF_1"] is None or r["dF_1"] == r["dF_2"] for r in t + b)
    return out


def choice_audit(t, b):
    """Disagreements of the derived choice with the authors' columns, where filled; must all be 0."""
    out = {}
    for col, c in (("f_pref", "dF"), ("p_pref", "pitchm")):
        filled = [r for r in t + b if r[col] is not None]
        out[f"{col}_empty"] = len(t + b) - len(filled)
        out[f"{col}_disagree"] = sum((r[col] == "lo") != (chosen(r) == lower(r, c)) or r[col] not in ("lo", "hi")
                                     for r in filled)
    out["t_ch_empty"] = sum(r["t_ch"] is None for r in t)
    out["t_ch_disagree"] = sum(r["t_ch"] != r[f"trial{chosen(r)}"] for r in t if r["t_ch"] is not None)
    out["correct_empty"] = sum(r["correct"] is None for r in b)
    out["correct_disagree"] = sum(r["correct"] != float(r["chosen_side"] == r["blt"]) for r in b if r["correct"] is not None)
    return out


# ---------- dog-level estimator ----------

def build(dog, lis, y, masks):
    """Listener x dog answer and outcome counts per mask, over dogs present in every mask."""
    keep = np.array(sorted(set.intersection(*(set(dog[m].tolist()) for m in masks))))
    sel = np.isin(dog, keep) & np.any(masks, axis=0)
    listeners = np.unique(lis[sel])
    di, li = np.searchsorted(keep, dog), np.searchsorted(listeners, lis)
    mats = []
    for m in masks:
        m = m & sel
        N = np.zeros((len(listeners), len(keep)))
        Y = np.zeros_like(N)
        np.add.at(N, (li[m], di[m]), 1)
        np.add.at(Y, (li[m], di[m]), y[m])
        mats.append((N, Y))
    return mats


def share(lw, N, Y):
    n, y = lw @ N, lw @ Y
    return np.where(n > 0, y / np.where(n > 0, n, 1), np.nan)


def values(lw, mats, op):
    """Per-dog values: a share, or for two masks their difference ('diff') or average ('mean')."""
    v = share(lw, *mats[0])
    if op == "share":
        return v
    w = share(lw, *mats[1])
    return v - w if op == "diff" else (v + w) / 2


def level(lw, dw, mats, op):
    """Dog-weighted mean of per-dog values per draw; dogs with no value in a draw are dropped."""
    v = values(lw, mats, op)
    ok = ~np.isnan(v)
    with np.errstate(invalid="ignore"):
        return (np.where(ok, v, 0) * dw).sum(1) / (dw * ok).sum(1)


def interval(x):
    x = x[np.isfinite(x)]
    lo, hi = np.percentile(x, [2.5, 97.5])
    return [round(float(lo), 4), round(float(hi), 4)]


def bootstrap(mats, op, mode="both", draws=DRAWS, seed=SEED):
    """Listeners then dogs, each resampled with replacement; one new generator per call."""
    rng = np.random.default_rng(seed)
    L, D = mats[0][0].shape
    lw = rng.multinomial(L, np.full(L, 1 / L), size=draws).astype(float)
    dw = rng.multinomial(D, np.full(D, 1 / D), size=draws).astype(float)
    if mode == "dogs":
        lw = np.ones_like(lw)
    if mode == "listeners":
        dw = np.ones_like(dw)
    x = level(lw, dw, mats, op)
    return interval(x), int((~np.isfinite(x)).sum())


def sign_flip(v, centre, draws=FLIPS, seed=SEED):
    """Two-sided Monte Carlo sign-flip p of mean(v - centre): (1 + hits) / (1 + draws)."""
    rng = np.random.default_rng(seed)
    x = np.asarray(v, float) - centre
    t, hits = abs(x.mean()), 0
    for start in range(0, draws, 10_000):
        s = rng.choice([-1.0, 1.0], size=(min(10_000, draws - start), len(x)))
        hits += int((np.abs(s @ x) / len(x) >= t - 1e-12).sum())
    return (1 + hits) / (1 + draws)


def spearman_perm(a, b, draws=FLIPS, seed=SEED):
    """Spearman rho of a and b, and a two-sided Monte Carlo permutation p (b shuffled)."""
    ra, rb = rankdata(a), rankdata(b)
    ra, rb = (ra - ra.mean()) / np.linalg.norm(ra - ra.mean()), (rb - rb.mean()) / np.linalg.norm(rb - rb.mean())
    rho = float(ra @ rb)
    rng, hits = np.random.default_rng(seed), 0
    for start in range(0, draws, 10_000):
        idx = rng.permuted(np.tile(np.arange(len(rb)), (min(10_000, draws - start), 1)), axis=1)
        hits += int((np.abs(rb[idx] @ ra) >= abs(rho) - 1e-12).sum())
    return rho, (1 + hits) / (1 + draws)


def holm(ps):
    """Holm step-down adjusted p-values, in input order."""
    order = np.argsort(ps)
    adj, run = np.empty(len(ps)), 0.0
    for i, j in enumerate(order):
        run = max(run, min(1.0, (len(ps) - i) * ps[j]))
        adj[j] = run
    return [round(float(a), 5) for a in adj]


def dog_level(dog, lis, y, masks, op="share", centre=0.5, draws=DRAWS, flips=FLIPS):
    """Point, two-way interval and sign-flip p for one dog-level share or difference."""
    mats = build(dog, lis, y, [np.asarray(m) for m in masks])
    v = values(np.ones((1, mats[0][0].shape[0])), mats, op)[0]
    ci, lost = bootstrap(mats, op, draws=draws)
    out = {"answers": int(sum(m[0].sum() for m in mats)), "dogs": int((~np.isnan(v)).sum()),
           "listeners": mats[0][0].shape[0], "value": round(float(np.nanmean(v)), 4), "ci": ci,
           "p": round(sign_flip(v[~np.isnan(v)], centre, draws=flips), 5)}
    if lost:
        out["draws_without_dogs"] = lost
    return out, v, mats


def verdict(ci, p):
    lo, hi = ci
    if lo > 0.5 and p < 0.05:
        return "supported"
    why = []
    if lo >= 0.5 - MARGIN and hi <= 0.5 + MARGIN:
        why.append("interval inside 0.466 to 0.534")
    if hi < 0.5 and p < 0.05:
        why.append("reverse: the higher-dF growl is preferred across dogs")
    return "contradicted (" + "; ".join(why) + ")" if why else "inconclusive"


def between_dogs(b, y, draws=DRAWS, seed=SEED):
    """Pooled share on two-dog rows; interval with each trial weighted by both dogs' and its listener's weights."""
    dogs = sorted({r["name1"] for r in b} | {r["name2"] for r in b})
    listeners = sorted({r["ID"] for r in b}, key=str)
    di, li = {d: i for i, d in enumerate(dogs)}, {x: i for i, x in enumerate(listeners)}
    d1, d2 = np.array([di[r["name1"]] for r in b]), np.array([di[r["name2"]] for r in b])
    ls = np.array([li[r["ID"]] for r in b])
    rng = np.random.default_rng(seed)
    lw = rng.multinomial(len(listeners), np.full(len(listeners), 1 / len(listeners)), size=draws).astype(float)
    dw = rng.multinomial(len(dogs), np.full(len(dogs), 1 / len(dogs)), size=draws).astype(float)
    x = np.empty(draws)
    for s in range(0, draws, 1000):
        w = lw[s:s + 1000, ls] * dw[s:s + 1000, d1] * dw[s:s + 1000, d2]
        with np.errstate(invalid="ignore"):
            x[s:s + 1000] = (w @ y) / w.sum(1)
    ci = interval(x)
    return {"answers": len(b), "dogs": len(dogs), "listeners": len(listeners), "value": round(float(y.mean()), 4),
            "ci": ci, "passes": ci[0] > 0.5, "draws_without_pairs": int((~np.isfinite(x)).sum())}


def analyse(sheets, expect=EXPECT, draws=DRAWS, flips=FLIPS):
    rows = records(sheets["data"])
    acoust = {r["sound"]: r for r in records(sheets["acoust"]) if r["sound"] is not None}
    t = [r for r in rows if r["test"] == "t" and r["name1"] == r["name2"]
         and r["dF_1"] is not None and r["dF_2"] is not None and r["dF_1"] != r["dF_2"]]
    b = [r for r in rows if r["test"] == "b"]
    dogs = sorted({r["name1"] for r in t})
    dog = np.array([dogs.index(r["name1"]) for r in t])
    listeners = sorted({r["ID"] for r in t}, key=str)
    lis = np.array([listeners.index(r["ID"]) for r in t])
    lo = np.array([lower(r, "dF") for r in t])
    mixed = {r["name1"] for r in t if r["s_gender1"] != r["s_gender2"]}
    test1 = np.array([r[f"trial{k}"] == 1 for r, k in zip(t, lo)])
    both = {d for i, d in enumerate(dogs) if len(set(test1[dog == i])) == 2}
    counts = {"answers": len(t), "dogs": len(dogs), "listeners": len(listeners), "b_answers": len(b),
              "b_dogs": len({r["name1"] for r in b} | {r["name2"] for r in b}),
              "mixed_dogs": len(mixed), "same_sex_dogs": len(set(dogs) - mixed), "both_test_dogs": len(both)}
    audit = design_audit(t, b, acoust)
    if expect is not None and counts != expect:
        raise SystemExit(json.dumps({"stop": "counts differ from the plan", "counts": counts, "expected": expect}))
    if any(audit.values()):
        raise SystemExit(json.dumps({"stop": "design audit failed", "audit": audit}))
    audit.update(choice_audit(t, b))
    audit["chosen_side_invalid"] = sum(r["chosen_side"] not in ("left", "right") for r in t + b)
    if audit["chosen_side_invalid"] or any(v for k, v in audit.items() if k.endswith("_disagree")):
        raise SystemExit(json.dumps({"stop": "choice mapping disagrees; amend before reading shares", "audit": audit}))

    # ---- only now are choices scored ----
    ch = np.array([chosen(r) for r in t])
    y = (ch == lo).astype(float)
    ones = np.ones(len(t), bool)
    primary, p_d, mats = dog_level(dog, lis, y, [ones], draws=draws, flips=flips)
    primary["ci_dogs_only"] = bootstrap(mats, "share", "dogs", draws)[0]
    primary["ci_listeners_only"] = bootstrap(mats, "share", "listeners", draws)[0]
    primary["verdict"] = verdict(primary["ci"], primary["p"])
    n_d = mats[0][0].sum(0)
    P = primary["value"]
    k = int(y.sum())
    ans = binomtest(k, len(y))
    loo = (p_d.sum() - p_d) / (len(p_d) - 1)

    pitch_lo = np.array([lower(r, "pitchm") for r in t])
    long_ = np.array([3 - lower(r, "cl") for r in t])
    conflict = pitch_lo != lo
    first = lo == 1  # sound1 is played first
    gap = np.array([abs(r["dF_1"] - r["dF_2"]) for r in t])
    mean_gap = np.array([gap[dog == d].mean() for d in range(len(dogs))])
    rho, rho_p = spearman_perm(mean_gap, p_d, draws=flips)
    thirds = np.array_split(np.argsort(mean_gap, kind="stable"), 3)
    sec = {
        "a_lower_pitch": dog_level(dog, lis, (ch == pitch_lo).astype(float), [ones], draws=draws, flips=flips)[0],
        "b_longer": dog_level(dog, lis, (ch == long_).astype(float), [ones], draws=draws, flips=flips)[0],
        "c1_conflict": dog_level(dog, lis, y, [conflict], draws=draws, flips=flips)[0],
        "c2_agreement": dog_level(dog, lis, y, [~conflict], draws=draws, flips=flips)[0],
        "d_gap_dose": {"dogs": len(dogs), "spearman_rho": round(rho, 4), "p": round(rho_p, 5),
                       "mean_gap_hz_by_third": [round(float(mean_gap[i].mean()), 1) for i in thirds],
                       "share_by_third": [round(float(p_d[i].mean()), 4) for i in thirds]},
        "e1_recording_order": dog_level(dog, lis, y, [test1, ~test1], "diff", 0.0, draws, flips)[0],
        "e2_playback_order": dog_level(dog, lis, y, [~first, first], "diff", 0.0, draws, flips)[0],
        "f1_mixed_dogs": dog_level(dog, lis, y, [np.isin(dog, [dogs.index(d) for d in mixed])], draws=draws, flips=flips)[0],
        "f2_same_sex_dogs": dog_level(dog, lis, y, [~np.isin(dog, [dogs.index(d) for d in mixed])], draws=draws, flips=flips)[0],
    }
    for name, m in (("lower_dF_from_test1", test1), ("lower_dF_from_test2", ~test1),
                    ("lower_dF_played_first", first), ("lower_dF_played_second", ~first)):
        sec["e_strata_" + name] = {k2: v for k2, v in dog_level(dog, lis, y, [m], draws=draws, flips=flips)[0].items()
                                   if k2 != "p"}
    keys = [k2 for k2 in sec if not k2.startswith("e_strata")]
    for k2, adj in zip(keys, holm([sec[k2]["p"] for k2 in keys])):
        sec[k2]["p_holm"] = adj

    yb_heavy = np.array([float(r["chosen_side"] == r["blt"]) for r in b])
    yb_df = np.array([float(chosen(r) == lower(r, "dF")) for r in b])
    bal, _, _ = dog_level(dog, lis, y, [first, ~first], "mean", draws=draws, flips=flips)
    return {
        "plan": "research/runs/2026-12-23-s180-formant-choice-within-dog.md",
        "counts": counts, "audit": audit,
        "primary_lower_dF_within_dog": primary,
        "per_dog": {"sorted_shares": sorted(round(float(v), 3) for v in p_d),
                    "above_half": int((p_d > 0.5).sum()), "below_half": int((p_d < 0.5).sum()),
                    "sd": round(float(p_d.std(ddof=1)), 4),
                    "sd_expected_from_answer_noise": round(float(np.sqrt(np.mean(P * (1 - P) / n_d))), 4),
                    "answers_min_max": [int(n_d.min()), int(n_d.max())]},
        "checks": {
            "control_a_heavier_dog": between_dogs(b, yb_heavy, draws),
            "control_b_lower_dF_between_dogs": between_dogs(b, yb_df, draws),
            "answer_level": {"chose_lower_dF": k, "answers": len(y), "share": round(k / len(y), 4),
                             "ci_exact": [round(ans.proportion_ci().low, 4), round(ans.proportion_ci().high, 4)],
                             "binomial_p": float(f"{ans.pvalue:.3g}")},
            "leave_one_dog_out": [round(float(loo.min()), 4), round(float(loo.max()), 4)],
            "playback_balanced": {k2: v for k2, v in bal.items() if k2 != "p"},
        },
        "secondaries": sec,
        "published": PUBLISHED,
        "settings": {"seed": SEED, "draws": draws, "flips": flips, "margin": MARGIN},
        "environment": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("workbook")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    check_digest(a.workbook)
    text = json.dumps(analyse(read_workbook(a.workbook)), indent=1, ensure_ascii=False) + "\n"
    if a.out:
        Path(a.out).write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
