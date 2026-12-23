"""Self-check for T-97 avoid–dF by a second route: pandas long-format join, scipy's spearmanr, own permutation and
bootstrap loops with another seed.

    python -I experiments/s180_growl_avoidance_check.py WORKBOOK RESULT.json

Shares only the workbook reader with the harness. Prints aggregates; exits 1 on a mismatch.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.growl_sex_label_audit import check_digest, read_workbook

BEH = ["avoid", "stand_wag", "stress", "ocont"]
SEED, DRAWS, BOOT = 7, 20_000, 4_000


def frames(path):
    sheets = read_workbook(path)
    rows = sheets["acoust"]
    names = ["sound", "pitchm", "dF", "cl", "dog", "w", "pairing", "t", "s", "sex", "id"]
    ac = pd.DataFrame([r[:11] + [None] * (11 - len(r)) for r in rows[1:]], columns=names).dropna(subset=["dog"])
    ac = ac[ac.dog != ""]
    head, *body = sheets["data"]
    data = pd.DataFrame([(r + [None] * len(head))[:len(head)] for r in body], columns=[h or f"_{i}" for i, h in enumerate(head)])
    long = pd.concat([data[[f"sound{k}", f"name{k}", f"trial{k}", f"s_gender{k}"] + [f"{b}_{k}" for b in BEH]]
                      .set_axis(["sound", "name", "trial", "s_gender"] + BEH, axis=1) for k in "12"]).drop_duplicates()
    long = long[long.sound.isin(ac.sound)]
    assert long.sound.is_unique and len(long) == len(ac) == 215, "join is not one row per growl"
    g = ac.merge(long, on="sound", validate="one_to_one")
    assert (g.trial == g.t).all() and (g.s_gender == g.sex).all(), "trial or stranger sex mismatch"
    assert g.groupby("dog").name.nunique().eq(1).all() and g.groupby("name").dog.nunique().eq(1).all()
    assert g.groupby(["dog", "t"])[BEH + ["sex"]].nunique().eq(1).all().all(), "score varies in an encounter"
    enc = g.groupby(["dog", "pairing", "t"]).agg(**{k: (k, "mean") for k in ["dF", "pitchm", "cl"]},
                                                  **{b: (b, "first") for b in BEH}, sex=("sex", "first"),
                                                  n=("dF", "size")).reset_index()
    wide = enc.pivot(index=["dog", "pairing"], columns="t")
    diff = (wide.xs(2.0, axis=1, level="t") - wide.xs(1.0, axis=1, level="t")).reset_index()
    diff["woman_second"] = wide.xs(2.0, axis=1, level="t")["sex"].values == 2.0
    diff["two_two"] = (wide.xs(1.0, axis=1, level="t")["n"].values == 2) & (wide.xs(2.0, axis=1, level="t")["n"].values == 2)
    return g, enc, diff


def perm_boot(x, y, grp):
    rng = np.random.default_rng(SEED)
    obs = spearmanr(x, y).statistic
    cells = [np.flatnonzero(grp == c) for c in np.unique(grp)]
    hits = 0
    for _ in range(DRAWS):
        yp = y.copy()
        for c in cells:
            yp[c] = y[rng.permutation(c)]
        hits += abs(spearmanr(x, yp).statistic) >= abs(obs) - 1e-12
    bs = []
    for _ in range(BOOT):
        i = np.concatenate([rng.choice(c, len(c)) for c in cells])
        bs.append(spearmanr(x[i], y[i]).statistic)
    return obs, (1 + hits) / (1 + DRAWS), np.percentile(bs, [2.5, 97.5])


def main(argv):
    check_digest(argv[1])
    want = json.load(open(argv[2]))
    g, enc, d = frames(argv[1])
    grp = d.pairing.to_numpy()
    ok = True

    def same(label, got, ref, tol):
        nonlocal ok
        good = abs(got - ref) <= tol
        ok &= good
        print(f"{'ok ' if good else 'BAD'} {label}: {got:.4f} vs {ref:.4f}")

    a, f = d.avoid.to_numpy(float), d.dF.to_numpy(float)
    r, p, ci = perm_boot(a, f, grp)
    pr = want["primary"]
    se = np.sqrt(pr["p_perm"] * (1 - pr["p_perm"]) / DRAWS)
    same("primary rho", r, pr["rho"], 1e-4)
    same("primary p (MC)", p, pr["p_perm"], 4 * se + 0.005)
    same("primary ci low (MC)", ci[0], pr["ci95"][0], 0.03)
    same("primary ci high (MC)", ci[1], pr["ci95"][1], 0.03)
    sec = want["secondaries"]
    for key, (xb, yk) in {"1_pitch_vs_avoid": ("avoid", "pitchm"), "2_length_vs_avoid": ("avoid", "cl"),
                          "3_dF_vs_stress": ("stress", "dF"), "4_dF_vs_stand_wag": ("stand_wag", "dF"),
                          "5_dF_vs_ocont": ("ocont", "dF")}.items():
        same(key, spearmanr(d[xb], d[yk]).statistic, sec[key]["rho"], 1e-4)
    m = d[d.pairing == "g"]
    s = np.where(m.woman_second, 1.0, -1.0)
    same("6 mixed rho", spearmanr(s * m.avoid, s * m.dF).statistic, sec["6_mixed_dogs_woman_minus_man"]["rho"], 1e-4)
    same("6 mixed mean dF", float(np.mean(s * m.dF)), sec["6_mixed_dogs_woman_minus_man"]["mean_woman_minus_man"]["dF"], 1e-3)
    c = want["controls"]
    tt = d[d.two_two]
    same("control 4 rho", spearmanr(tt.avoid, tt.dF).statistic, c["4_two_growls_both_encounters"]["rho"], 1e-4)
    w = sum(spearmanr(d.avoid[grp == k], d.dF[grp == k]).statistic * (grp == k).sum() for k in "mfg") / len(d)
    same("control 6 within-group rho", w, c["6_within_group_rho"]["rho"], 1e-4)
    loo = [spearmanr(np.delete(a, i), np.delete(f, i)).statistic for i in range(len(a))]
    same("control 3 loo min", min(loo), c["3_leave_one_dog_out"]["rho_min"], 1e-4)
    same("control 3 loo max", max(loo), c["3_leave_one_dog_out"]["rho_max"], 1e-4)
    for k in ("avoid", "dF"):
        same(f"control 5 mean {k}", d[k].mean(), c["5_order"][k]["all"]["mean_2_minus_1"], 1e-3)
    two = g.groupby(["dog", "t"]).filter(lambda x: len(x) == 2)
    two = two[two.dog.isin(d.dog[d.two_two])]
    s2 = two.groupby(["dog", "t"]).dF.agg(lambda v: (v.iloc[0] - v.iloc[1]) ** 2).mean() / 2
    same("control 1 dF ratio", float((tt.dF ** 2).mean() / s2), c["1_encounter_signal"]["dF"]["ratio"], 1e-3)
    same("audit avoid mean", enc.avoid.mean(), want["column_audit"]["mean"]["avoid"], 1e-4)
    print("counts:", len(d), "dogs,", len(g), "growls,", dict(d.pairing.value_counts()), "2+2 dogs:", int(d.two_two.sum()))
    print("self-check", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main(sys.argv)
