"""Self-check of s180_cue_conflict.py by a second route, plus one exploratory table (T-99).

    python -I experiments/s180_cue_conflict_check.py 265_2024_3452_MOESM1_ESM.xlsx --out OUT.json

Outcomes come from the authors' columns (`f_pref`, `p_pref`, `correct`), not the side mapping, and
weights from `size1`/`size2`, not `acoust`. Pair shares by pandas; bootstrap by resampling dog and
listener indices in a loop; another seed. Aggregates only. Same data and same agent: a replay, not an
independent check.
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # so `python -I` finds the package
from experiments.growl_sex_label_audit import check_digest, read_workbook  # noqa: E402

SEED = 20261225
COLS = ["ID", "test", "name1", "name2", "size1", "size2", "f_pref", "p_pref", "correct",
        "dF_1", "dF_2", "pitchm_1", "pitchm_2", "cl_1", "cl_2"]


def frame(sheets):
    head, *rows = sheets["data"]
    idx = [head.index(c) for c in COLS]
    df = pd.DataFrame([[r[i] if i < len(r) else None for i in idx] for r in rows if r], columns=COLS)
    df = df[df["test"] == "b"].reset_index(drop=True)
    names = pd.Index(sorted(set(df["name1"]) | set(df["name2"])))
    df["dog_a"] = names.get_indexer(df[["name1", "name2"]].min(axis=1))
    df["dog_b"] = names.get_indexer(df[["name1", "name2"]].max(axis=1))
    df["pair"] = pd.factorize(df["dog_a"].astype(str) + "|" + df["dog_b"].astype(str))[0]
    df["lis"] = pd.factorize(df["ID"].astype(str))[0]
    df["y_df"] = (df["f_pref"] == "lo").astype(float)
    df["y_f0"] = (df["p_pref"] == "lo").astype(float)
    df["y_heavy"] = df["correct"].astype(float)
    df["df_lo1"] = df["dF_1"] < df["dF_2"]
    df["f0_lo1"] = df["pitchm_1"] < df["pitchm_2"]
    df["heavy1"] = np.sign(df["size1"] - df["size2"])  # 1: sound1's dog heavier, -1: sound2's, 0: tie
    df["conflict"] = df["df_lo1"] != df["f0_lo1"]
    df["dF_with_w"] = np.where(df["df_lo1"], 1, -1) == df["heavy1"]
    df["f0_with_w"] = np.where(df["f0_lo1"], 1, -1) == df["heavy1"]
    df["lo_df_longer"] = np.where(df["df_lo1"], df["cl_1"] > df["cl_2"], df["cl_2"] > df["cl_1"])
    df["z"] = np.log(np.abs(np.log(df["dF_1"] / df["dF_2"])) / np.abs(np.log(df["pitchm_1"] / df["pitchm_2"])))
    return df


class Boot:
    def __init__(self, df, draws, seed=SEED):
        rng = np.random.default_rng(seed)
        D, L = int(max(df["dog_a"].max(), df["dog_b"].max())) + 1, int(df["lis"].max()) + 1
        self.dw = np.stack([np.bincount(rng.integers(0, D, D), minlength=D) for _ in range(draws)]).astype(float)
        self.lw = np.stack([np.bincount(rng.integers(0, L, L), minlength=L) for _ in range(draws)]).astype(float)

    def run(self, sub, y):
        pair = pd.factorize(sub["pair"])[0]
        P = pair.max() + 1
        first = pd.Series(np.arange(len(sub))).groupby(pair).first().to_numpy()
        a, b = sub["dog_a"].to_numpy()[first], sub["dog_b"].to_numpy()[first]
        lis, y = sub["lis"].to_numpy(), sub[y].to_numpy()
        out = np.empty(len(self.dw))
        for i, (dw, lw) in enumerate(zip(self.dw, self.lw)):
            w = lw[lis]
            n = np.bincount(pair, w, P)
            p = np.divide(np.bincount(pair, w * y, P), n, out=np.zeros(P), where=n > 0)
            pw = dw[a] * dw[b] * (n > 0)
            out[i] = (pw * p).sum() / pw.sum() if pw.sum() > 0 else np.nan
        return out


def ci(x):
    x = x[np.isfinite(x)]
    return [round(float(v), 4) for v in np.percentile(x, [2.5, 97.5])]


def share(sub, y):
    return sub.groupby("pair")[y].mean()


def analyse(sheets, draws=10_000):
    df = frame(sheets)
    bt = Boot(df, draws)
    known = df["heavy1"] != 0
    c = df[df["conflict"]]

    def est(sub, y):
        x = bt.run(sub, y)
        return {"answers": len(sub), "pairs": int(sub["pair"].nunique()),
                "value": round(float(share(sub, y).mean()), 4), "ci": ci(x)}, x

    cells = [df[known & df["dF_with_w"] & df["f0_with_w"]], df[known & ~df["dF_with_w"] & ~df["f0_with_w"]],
             df[known & df["dF_with_w"] & ~df["f0_with_w"]], df[known & ~df["dF_with_w"] & df["f0_with_w"]]]
    s5 = [est(s, "y_df") for s in cells]
    p_k = share(c, "y_df")
    dogs_of = c.groupby("pair")[["dog_a", "dog_b"]].first()
    loo = [p_k[(dogs_of != d).all(axis=1)].mean() for d in range(int(max(df["dog_a"].max(), df["dog_b"].max())) + 1)]
    z_k = c.groupby("pair")["z"].mean()
    third = pd.qcut(z_k.rank(method="first"), 3, labels=False)
    explore = []
    for t in range(3):
        sub = c[c["pair"].isin(third.index[third == t])]
        e = est(sub, "y_df")[0]
        e["mean_ln_ratio"] = round(float(z_k[third == t].mean()), 3)
        explore.append(e)
    return {
        "route": "authors' f_pref, p_pref and correct columns; size1/size2 weights; pandas; index bootstrap",
        "counts": {"answers": len(df), "pairs": int(df["pair"].nunique()), "conflict_answers": len(c),
                   "conflict_pairs": int(c["pair"].nunique()), "unequal_weight": int(known.sum())},
        "primary": est(c, "y_df")[0],
        "answer_level_conflict_share": round(float(c["y_df"].mean()), 4),
        "control_a_heavier": est(df[known], "y_heavy")[0],
        "control_b_lower_dF": est(df, "y_df")[0],
        "s1_heavier_when_its_pitch_higher": est(df[known & ~df["f0_with_w"]], "y_heavy")[0],
        "s2_heavier_when_its_dF_higher": est(df[known & ~df["dF_with_w"]], "y_heavy")[0],
        "s3_parts_longer_shorter": [est(c[c["lo_df_longer"]], "y_df")[0], est(c[~c["lo_df_longer"]], "y_df")[0]],
        "s4_rho": round(float(spearmanr(p_k, z_k).statistic), 4),
        "s5_cue_balanced": {"value": round(float(np.mean([s[0]["value"] for s in s5])), 4),
                            "ci": ci(np.mean([s[1] for s in s5], 0)), "cells": [s[0] for s in s5]},
        "leave_one_dog_out": [round(float(min(loo)), 4), round(float(max(loo)), 4)],
        "exploratory_primary_by_ratio_third": explore,
        "settings": {"seed": SEED, "draws": draws},
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("workbook")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    check_digest(a.workbook)
    text = json.dumps(analyse(read_workbook(a.workbook)), indent=1) + "\n"
    if a.out:
        Path(a.out).write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
