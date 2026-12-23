"""S180 two-dog growl pairs: when dF and pitch point to different growls, which one do listeners call the 'larger dog'? (T-99)

    python -I experiments/s180_cue_conflict.py 265_2024_3452_MOESM1_ESM.xlsx --out OUT.json

Pongrácz, Dobos, Zsilák, Faragó and Ferdinandy (2024), Behav Ecol Sociobiol 78:37, ESM 1, CC BY 4.0.
Plan: research/runs/2026-12-23-s180-cue-conflict-between-dogs.md. No model is fitted.
The choice mapping and the authors'-column audits follow PR #101, reimplemented here.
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

SEED = 20261224
DRAWS = 10_000
CHUNK = 500
EXPECT = {"answers": 3400, "pairs": 507, "dogs": 56, "listeners": 269,
          "conflict_answers": 1332, "conflict_pairs": 343, "conflict_dogs": 56, "conflict_listeners": 253,
          "both_with_weight": 1593, "both_against_weight": 422, "A_heavier_lower_dF": 715,
          "B_heavier_lower_pitch": 581, "tie_conflict": 36, "tie_agree": 53}
POOLED = {"heavier_blt": 0.597, "lower_dF": 0.574}  # #99 and #101, all 3,400 answers
PUBLISHED = {  # ESM 2, intercept-only models with a listener random intercept, control (two-dog) pairs
    "heavier_dog": {"odds_ratio": 1.496, "ci": [1.397, 1.602], "answers": 3724, "table": "S1"},
    "lower_pitch": {"odds_ratio": 1.943, "ci": [1.797, 2.101], "answers": 3672, "table": "S3"},
    "lower_dF": {"odds_ratio": 1.336, "ci": [1.252, 1.426], "answers": 3724, "table": "S4"},
    "longer": {"odds_ratio": 1.339, "ci": [1.251, 1.433], "answers": 3724, "table": "S5"},
}


def records(rows):
    head, *body = rows
    return [dict(zip(head, r + [None] * (len(head) - len(r)))) for r in body if r]


def chosen(r):
    """1 or 2: the chosen growl. sound1 is played first, on start_side (#101's mapping)."""
    return 1 if r["chosen_side"] == r["start_side"] else 2


def lower(r, c):
    """1 or 2: the growl with the lower value of measure c (dF, pitchm or cl)."""
    return 1 if r[f"{c}_1"] < r[f"{c}_2"] else 2


def heavier(r, acoust):
    """1 or 2: the growl of the heavier dog; 0 if the weights tie."""
    w1, w2 = acoust[r["sound1"]]["w"], acoust[r["sound2"]]["w"]
    return 0 if w1 == w2 else (1 if w1 > w2 else 2)


def design_audit(b, acoust):
    """Mismatch counts of the design columns; all must be 0. Reads no choice column."""
    out = {f"acoust_{c}": sum(abs(acoust[r[f"sound{k}"]][c] - r[f"{c}_{k}"]) > 1e-6 for r in b for k in "12")
           for c in ("dF", "pitchm", "cl")}
    out["size_vs_acoust_w"] = sum(r[f"size{k}"] != acoust[r[f"sound{k}"]]["w"] for r in b for k in "12")
    out["same_dog_rows"] = sum(r["name1"] == r["name2"] for r in b)
    out["tie_or_missing_cue"] = sum(r[f"{c}_1"] is None or r[f"{c}_2"] is None or r[f"{c}_1"] == r[f"{c}_2"]
                                    for r in b for c in ("dF", "pitchm", "cl"))
    names = {}
    for r in b:
        for k in "12":
            names.setdefault(r[f"name{k}"], set()).add(acoust[r[f"sound{k}"]]["dog"])
    dogs = [d for s in names.values() for d in s]
    out["name_not_one_acoust_dog"] = sum(len(s) != 1 for s in names.values()) + len(dogs) - len(set(dogs))
    out["blt_vs_weight"] = sum((r["blt"] == r["start_side"]) != (heavier(r, acoust) == 1)
                               for r in b if heavier(r, acoust))
    return out


def choice_audit(b):
    """Disagreements of the derived choice with the authors' columns, where filled; must all be 0."""
    out = {"chosen_side_invalid": sum(r["chosen_side"] not in ("left", "right") for r in b)}
    for col, c in (("f_pref", "dF"), ("p_pref", "pitchm")):
        filled = [r for r in b if r[col] is not None]
        out[f"{col}_empty"] = len(b) - len(filled)
        out[f"{col}_disagree"] = sum(r[col] not in ("lo", "hi") or (r[col] == "lo") != (chosen(r) == lower(r, c))
                                     for r in filled)
    out["correct_empty"] = sum(r["correct"] is None for r in b)
    out["correct_disagree"] = sum(r["correct"] != float(r["chosen_side"] == r["blt"]) for r in b
                                  if r["correct"] is not None)
    return out


# ---------- pair-equal estimator with a multiway (dogs x listeners) bootstrap ----------

class Design:
    """Index arrays for the two-dog rows: dogs, unordered dog pairs, listeners."""

    def __init__(self, name1, name2, listener):
        dogs = sorted(set(name1) | set(name2))
        d1, d2 = np.searchsorted(dogs, name1), np.searchsorted(dogs, name2)
        lo, hi = np.minimum(d1, d2), np.maximum(d1, d2)
        keys, self.pair = np.unique(lo * len(dogs) + hi, return_inverse=True)
        self.pair_dogs = np.stack([keys // len(dogs), keys % len(dogs)], 1)
        listeners = sorted(set(listener), key=str)
        self.lis = np.array([listeners.index(x) for x in listener])
        self.n_dogs, self.n_lis = len(dogs), len(listeners)
        self.d1, self.d2 = d1, d2

    def weights(self, draws=DRAWS, seed=SEED):
        """Multinomial listener and dog weights, one shared set for every estimate."""
        rng = np.random.default_rng(seed)
        lw = rng.multinomial(self.n_lis, np.full(self.n_lis, 1 / self.n_lis), size=draws).astype(float)
        dw = rng.multinomial(self.n_dogs, np.full(self.n_dogs, 1 / self.n_dogs), size=draws).astype(float)
        return lw, dw

    def table(self, y, mask):
        """Listener x pair answer and outcome counts over the masked rows, and the pairs present."""
        pk, pi = np.unique(self.pair[mask], return_inverse=True)
        N = np.zeros((self.n_lis, len(pk)))
        Y = np.zeros_like(N)
        np.add.at(N, (self.lis[mask], pi), 1)
        np.add.at(Y, (self.lis[mask], pi), y[mask])
        return pk, pi, N, Y

    def draws(self, pk, N, Y, lw, dw):
        """Per draw: listener-weighted pair shares and pair weights (product of the two dogs' weights)."""
        a, b = self.pair_dogs[pk, 0], self.pair_dogs[pk, 1]
        for s in range(0, len(lw), CHUNK):
            n, yy = lw[s:s + CHUNK] @ N, lw[s:s + CHUNK] @ Y
            w = dw[s:s + CHUNK, a] * dw[s:s + CHUNK, b] * (n > 0)
            yield np.divide(yy, n, out=np.zeros_like(n), where=n > 0), w

    def estimate(self, y, mask, lw, dw):
        """Pair-equal mean share: point, per-pair shares, pairs present, and one value per draw."""
        mask = np.asarray(mask, bool)
        pk, _, N, Y = self.table(y, mask)
        p = Y.sum(0) / N.sum(0)
        x = []
        for sh, w in self.draws(pk, N, Y, lw, dw):
            with np.errstate(invalid="ignore", divide="ignore"):
                x.append((w * sh).sum(1) / w.sum(1))
        return float(p.mean()), p, pk, np.concatenate(x)

    def spearman(self, y, mask, z_rows, lw, dw):
        """Spearman rho over pairs of the pair share and the pair mean of z; per draw on pairs repeated by weight."""
        mask = np.asarray(mask, bool)
        pk, pi, N, Y = self.table(y, mask)
        z = np.bincount(pi, weights=z_rows[mask]) / np.bincount(pi)
        rho = _rho(Y.sum(0) / N.sum(0), z)
        x = []
        for sh, w in self.draws(pk, N, Y, lw, dw):
            for srow, wrow in zip(sh, w):
                k = wrow.astype(int)  # integer by construction: products of multinomial counts
                x.append(_rho(np.repeat(srow, k), np.repeat(z, k)))
        return rho, len(pk), np.array(x)

    def summary(self, mask, value, x, centre=None):
        mask = np.asarray(mask, bool)
        out = {"answers": int(mask.sum()), "pairs": len(np.unique(self.pair[mask])),
               "dogs": len(set(self.d1[mask]) | set(self.d2[mask])), "listeners": len(np.unique(self.lis[mask])),
               "value": round(value, 4), "ci": interval(x)}
        if centre is not None:
            out["p"] = boot_p(x, centre)
        if (~np.isfinite(x)).any():
            out["draws_without_value"] = int((~np.isfinite(x)).sum())
        return out


def _rho(a, b):
    ra, rb = rankdata(a), rankdata(b)
    ra, rb = ra - ra.mean(), rb - rb.mean()
    den = np.sqrt((ra @ ra) * (rb @ rb))
    return float(ra @ rb / den) if den > 0 else float("nan")


def interval(x):
    x = x[np.isfinite(x)]
    lo, hi = np.percentile(x, [2.5, 97.5])
    return [round(float(lo), 4), round(float(hi), 4)]


def boot_p(x, c):
    """Two-sided bootstrap p of the null value c (plan, Metrics)."""
    x = x[np.isfinite(x)]
    lo, hi = (1 + (x <= c).sum()) / (1 + len(x)), (1 + (x >= c).sum()) / (1 + len(x))
    return round(float(min(1.0, 2 * min(lo, hi))), 5)


def holm(ps):
    """Holm step-down adjusted p-values, in input order."""
    order = np.argsort(ps)
    adj, run = np.empty(len(ps)), 0.0
    for i, j in enumerate(order):
        run = max(run, min(1.0, (len(ps) - i) * ps[j]))
        adj[j] = run
    return [round(float(a), 5) for a in adj]


def verdict(ci):
    """The frozen decision rule, applied in order."""
    lo, hi = ci
    if lo > 0.5:
        return "dF outweighs pitch"
    if hi < 0.5:
        return "pitch outweighs dF"
    if lo >= 0.45 and hi <= 0.55:
        return "neither outweighs the other"
    return "inconclusive"


def analyse(sheets, expect=EXPECT, pooled=POOLED, draws=DRAWS):
    acoust = {r["sound"]: r for r in records(sheets["acoust"]) if r["sound"] is not None}
    b = [r for r in records(sheets["data"]) if r["test"] == "b"]
    audit = design_audit(b, acoust)
    if any(audit.values()):
        raise SystemExit(json.dumps({"stop": "design audit failed", "audit": audit}))
    D = Design([r["name1"] for r in b], [r["name2"] for r in b], [r["ID"] for r in b])
    lo_df = np.array([lower(r, "dF") for r in b])
    lo_f0 = np.array([lower(r, "pitchm") for r in b])
    longer = np.array([3 - lower(r, "cl") for r in b])
    heavy = np.array([heavier(r, acoust) for r in b])
    conflict = lo_df != lo_f0
    known = heavy > 0
    cells = {"both_with_weight": known & (lo_df == heavy) & (lo_f0 == heavy),
             "both_against_weight": known & (lo_df != heavy) & (lo_f0 != heavy),
             "A_heavier_lower_dF": known & (lo_df == heavy) & conflict,
             "B_heavier_lower_pitch": known & (lo_f0 == heavy) & conflict}
    counts = {"answers": len(b), "pairs": len(D.pair_dogs), "dogs": D.n_dogs, "listeners": D.n_lis,
              "conflict_answers": int(conflict.sum()), "conflict_pairs": len(np.unique(D.pair[conflict])),
              "conflict_dogs": len(set(D.d1[conflict]) | set(D.d2[conflict])),
              "conflict_listeners": len(np.unique(D.lis[conflict])),
              **{k: int(m.sum()) for k, m in cells.items()},
              "tie_conflict": int((~known & conflict).sum()), "tie_agree": int((~known & ~conflict).sum())}
    if expect is not None and counts != expect:
        raise SystemExit(json.dumps({"stop": "counts differ from the plan", "counts": counts, "expected": expect}))
    audit.update(choice_audit(b))
    if any(v for k, v in audit.items() if not k.endswith("_empty")):
        raise SystemExit(json.dumps({"stop": "choice mapping disagrees; amend before reading shares", "audit": audit}))

    # ---- only now are choices scored ----
    ch = np.array([chosen(r) for r in b])
    y = (ch == lo_df).astype(float)
    y_heavy = (ch == heavy).astype(float)
    lw, dw = D.weights(draws)
    every = np.ones(len(b), bool)

    def est(yv, m, centre=None, lw=lw, dw=dw):
        v, p, pk, x = D.estimate(yv, m, lw, dw)
        return D.summary(m, v, x, centre), x, p, pk

    blt = np.array([float(r["chosen_side"] == r["blt"]) for r in b])
    pooled_now = {"heavier_blt": round(float(blt.mean()), 4), "lower_dF": round(float(y.mean()), 4)}
    controls = {"a_heavier_dog": est(y_heavy, known)[0], "b_lower_dF": est(y, every)[0]}
    for c in controls.values():
        c["passes"] = c["ci"][0] > 0.5
    if (min(c["value"] for c in controls.values()) <= 0.5
            or (pooled is not None and any(round(pooled_now[k], 3) != v for k, v in pooled.items()))):
        raise SystemExit(json.dumps({"stop": "positive control failed: suspected coding error",
                                     "controls": controls, "pooled": pooled_now}))

    primary, x_p, p_k, pk = est(y, conflict, 0.5)
    primary["ci_dogs_only"] = interval(D.estimate(y, conflict, np.ones_like(lw), dw)[3])
    primary["ci_listeners_only"] = interval(D.estimate(y, conflict, lw, np.ones_like(dw))[3])
    primary["verdict"] = verdict(primary["ci"])
    n_k = np.bincount(np.unique(D.pair[conflict], return_inverse=True)[1])
    P = primary["value"]
    k = int(y[conflict].sum())
    ans = binomtest(k, int(conflict.sum()))
    loo = [float(p_k[(D.pair_dogs[pk] != d).all(1)].mean()) for d in range(D.n_dogs)]

    def combo(parts, op, centre=None):
        """Mean or difference of two or more estimates over the same draws."""
        raw = [D.estimate(y_, m, lw, dw) for y_, m in parts]
        v = np.mean([r[0] for r in raw]) if op == "mean" else raw[0][0] - raw[1][0]
        x = np.mean([r[3] for r in raw], 0) if op == "mean" else raw[0][3] - raw[1][3]
        out = {"value": round(float(v), 4), "ci": interval(x),
               "parts": [D.summary(m, r[0], r[3]) for (_, m), r in zip(parts, raw)]}
        if centre is not None:
            out["p"] = boot_p(x, centre)
        return out

    lo_long = longer == lo_df
    first = lo_df == 1  # sound1 is played first
    z = np.log(np.abs(np.log(np.array([r["dF_1"] / r["dF_2"] for r in b])))
               / np.abs(np.log(np.array([r["pitchm_1"] / r["pitchm_2"] for r in b]))))
    rho, rho_pairs, x_rho = D.spearman(y, conflict, z, lw, dw)
    sec = {
        "s1_heavier_when_its_pitch_higher": est(y_heavy, known & (lo_f0 != heavy), 0.5)[0],
        "s2_heavier_when_its_dF_higher": est(y_heavy, known & (lo_df != heavy), 0.5)[0],
        "s3_lower_dF_longer_minus_shorter": combo([(y, conflict & lo_long), (y, conflict & ~lo_long)], "diff", 0.0),
        "s4_dose_spearman": {"pairs": rho_pairs, "rho": round(rho, 4), "ci": interval(x_rho), "p": boot_p(x_rho, 0.0),
                             "draws_without_value": int((~np.isfinite(x_rho)).sum())},
        "s5_cue_balanced_lower_dF": combo([(y, m) for m in cells.values()], "mean", 0.5),
    }
    for key, adj in zip(sec, holm([s["p"] for s in sec.values()])):
        sec[key]["p_holm"] = adj

    def share(m, yv=y):
        return round(float(yv[m].mean()), 4)

    return {
        "plan": "research/runs/2026-12-23-s180-cue-conflict-between-dogs.md",
        "counts": counts, "audit": audit,
        "positive_controls": controls, "pooled_answer_shares": pooled_now,
        "primary_lower_dF_in_conflict": primary,
        "per_pair": {"answers_min_max": [int(n_k.min()), int(n_k.max())], "sd": round(float(p_k.std(ddof=1)), 4),
                     "sd_expected_from_answer_noise": round(float(np.sqrt(np.mean(P * (1 - P) / n_k))), 4),
                     "above_half": int((p_k > 0.5).sum()), "below_half": int((p_k < 0.5).sum()),
                     "at_half": int((p_k == 0.5).sum())},
        "checks": {
            "answer_level": {"conflict_chose_lower_dF": k, "conflict_answers": int(conflict.sum()),
                             "share": round(k / int(conflict.sum()), 4),
                             "ci_exact": [round(ans.proportion_ci().low, 4), round(ans.proportion_ci().high, 4)],
                             "binomial_p": float(f"{ans.pvalue:.3g}"),
                             "all_b": {"lower_pitch": share(every, (ch == lo_f0).astype(float)),
                                       "lower_dF": share(every), "longer": share(every, (ch == longer).astype(float)),
                                       "heavier_unequal_weight": share(known, y_heavy)},
                             "conflict_by_weight_cell": {"A_heavier_lower_dF": share(cells["A_heavier_lower_dF"]),
                                                         "B_heavier_lower_pitch": share(cells["B_heavier_lower_pitch"]),
                                                         "tied_weight": share(~known & conflict)}},
            "leave_one_dog_out": [round(min(loo), 4), round(max(loo), 4)],
            "playback_balanced": combo([(y, conflict & first), (y, conflict & ~first)], "mean"),
            "weight_balanced": combo([(y, cells["A_heavier_lower_dF"]), (y, cells["B_heavier_lower_pitch"])], "mean"),
        },
        "secondaries": sec,
        "published": PUBLISHED,
        "settings": {"seed": SEED, "draws": draws},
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
