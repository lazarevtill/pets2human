"""Self-check of s180_formant_choice.py by a second route, plus two exploratory checks (T-99).

    python -I experiments/s180_formant_choice_check.py 265_2024_3452_MOESM1_ESM.xlsx --out OUT.json

Outcomes come from the authors' columns (`f_pref`, `p_pref`, `correct`), not the side mapping.
Per-dog shares by pandas; bootstrap by resampling listener and dog indices; another seed.
Aggregates only. Same data and same agent: a replay, not an independent check.
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # so `python -I` finds the package
from experiments.growl_sex_label_audit import check_digest, read_workbook  # noqa: E402

SEED = 20261224
COLS = ["ID", "test", "name1", "name2", "f_pref", "p_pref", "correct", "pitchm_1", "pitchm_2", "dF_1", "dF_2",
        "s_gender1", "s_gender2", "cl_1", "cl_2"]


def frame(path):
    head, *rows = read_workbook(path)["data"]
    idx = [head.index(c) for c in COLS]
    return pd.DataFrame([[r[i] if i < len(r) else None for i in idx] for r in rows if r], columns=COLS)


def dog_mean(df, y):
    return df.assign(y=y).groupby("name1")["y"].mean()


def boot(df, y, draws=10_000, seed=SEED):
    """P* with listeners and dogs resampled by index; dogs without answers in a draw are dropped."""
    rng = np.random.default_rng(seed)
    dog = pd.factorize(df["name1"])[0]
    lis = pd.factorize(df["ID"])[0]
    D, L, y = dog.max() + 1, lis.max() + 1, np.asarray(y, float)
    out = np.empty(draws)
    for i in range(draws):
        w = np.bincount(rng.integers(0, L, L), minlength=L)[lis]
        n = np.bincount(dog, w, D)
        p = np.divide(np.bincount(dog, w * y, D), n, out=np.zeros(D), where=n > 0)
        dw = np.bincount(rng.integers(0, D, D), minlength=D) * (n > 0)
        out[i] = (dw * p).sum() / dw.sum()
    return [round(float(v), 4) for v in np.percentile(out, [2.5, 97.5])]


def flip_p(v, centre=0.5, draws=100_000, seed=SEED):
    x = np.asarray(v) - centre
    s = np.random.default_rng(seed).choice([-1.0, 1.0], size=(draws, len(x)))
    return round((1 + int((np.abs(s @ x) >= abs(x.sum()) - 1e-12).sum())) / (1 + draws), 5)


def summary(df, y, draws):
    p = dog_mean(df, y)
    return {"answers": len(df), "dogs": len(p), "value": round(float(p.mean()), 4), "ci": boot(df, y, draws),
            "p": flip_p(p.values)}


def cue_cells(t, y, draws):
    """Exploratory: dog-level lower-dF share split by whether the lower-dF growl also has the lower pitch
    and whether it is the longer growl (pitch and length are assumed unequal, as audited)."""
    low = t["dF_1"] < t["dF_2"]
    lower_pitch = (t["pitchm_1"] < t["pitchm_2"]) == low
    longer = (t["cl_1"] > t["cl_2"]) == low
    return {f"{'lower' if p else 'higher'}_pitch_{'longer' if g else 'shorter'}":
            summary(t[m], y[m], draws) for p in (True, False) for g in (True, False)
            for m in [(lower_pitch == p) & (longer == g)]}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("workbook")
    ap.add_argument("--out")
    ap.add_argument("--draws", type=int, default=10_000)
    a = ap.parse_args(argv)
    check_digest(a.workbook)
    d = frame(a.workbook)
    t = d[d["test"] == "t"].reset_index(drop=True)
    b = d[d["test"] == "b"]
    assert len(t) == 6802 and t["name1"].nunique() == 56 and (t["name1"] == t["name2"]).all()
    y = (t["f_pref"] == "lo").astype(float)
    p_d = dog_mean(t, y)
    low_df_is_low_pitch = (t["dF_1"] < t["dF_2"]) == (t["pitchm_1"] < t["pitchm_2"])
    mixed = t["s_gender1"] != t["s_gender2"]
    out = {
        "route": "authors' f_pref/p_pref/correct columns, pandas groupby, index bootstrap, seed 20261224",
        "primary": summary(t, y, a.draws),
        "answer_share": round(float(y.mean()), 4),
        "per_dog_sd": round(float(p_d.std()), 4),
        "dogs_above_below_half": [int((p_d > 0.5).sum()), int((p_d < 0.5).sum())],
        "control_a_heavier_dog_pooled": round(float((b["correct"] == 1).mean()), 4),
        "control_b_lower_dF_between_pooled": round(float((b["f_pref"] == "lo").mean()), 4),
        "a_lower_pitch": summary(t, (t["p_pref"] == "lo").astype(float), a.draws),
        "c1_conflict": summary(t[~low_df_is_low_pitch], y[~low_df_is_low_pitch], a.draws),
        "c2_agreement": summary(t[low_df_is_low_pitch], y[low_df_is_low_pitch], a.draws),
        "f1_mixed": summary(t[mixed], y[mixed], a.draws),
        "f2_same_sex": summary(t[~mixed], y[~mixed], a.draws),
    }
    # Exploratory, decided after scoring: per dog, average the lower-dF share over the two pitch cells
    # (lower-dF growl has the lower pitch, or the higher), on dogs with answers in both cells.
    cell = t.assign(y=y, agree=low_df_is_low_pitch).groupby(["name1", "agree"])["y"].mean().unstack().dropna()
    bal = cell.mean(axis=1)
    out["exploratory_pitch_balanced_lower_dF"] = {
        "dogs": len(bal), "value": round(float(bal.mean()), 4), "p": flip_p(bal.values),
        "dog_mean_difference_agree_minus_conflict": round(float((cell[True] - cell[False]).mean()), 4)}
    # Exploratory, added after the independent check (2026-12-23), which found length also lines up
    # against dF: the same lower-dF share in the four pitch-by-length cells of the lower-dF growl.
    out["exploratory_pitch_and_length_cells"] = cue_cells(t, y, a.draws)
    text = json.dumps(out, indent=1) + "\n"
    if a.out:
        Path(a.out).write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
