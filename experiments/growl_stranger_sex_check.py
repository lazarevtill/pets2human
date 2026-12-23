"""Self-check for T-97 by a second route (pandas group-bys, per-dog man − woman differences, own enumeration).

    python -I experiments/growl_stranger_sex_check.py WORKBOOK RESULT.json

Shares only the workbook reader with the harness. Prints matching aggregates; exits 1 on a mismatch.
"""

import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.growl_sex_label_audit import check_digest, read_workbook


def main(argv):
    check_digest(argv[1])
    want = json.load(open(argv[2]))
    rows = read_workbook(argv[1])["acoust"]
    names = ["sound", "pitchm", "dF", "cl", "dog", "w", "pairing", "t", "s", "sex", "id"]
    df = pd.DataFrame([r[:11] + [None] * (11 - len(r)) for r in rows[1:]], columns=names).dropna(subset=["dog"]).query("dog != ''")
    got, ok = {}, True
    m = df.groupby(["dog", "pairing", "t", "sex", "s"], as_index=False)[["dF", "pitchm", "cl"]].mean()
    mixed = m[m.pairing == "g"]
    for k in ("dF", "pitchm", "cl"):
        man = mixed[mixed.sex == 1].set_index("dog")
        woman = mixed[mixed.sex == 2].set_index("dog")
        d = (man[k] - woman[k]).to_numpy()
        man_first = (man["t"] == 1).reindex(man.index).to_numpy()
        est = 0.5 * (d[man_first].mean() + d[~man_first].mean())
        got[k] = est
        ok &= abs(est - want["primary_and_secondary"][k]["estimate"]) < 1e-3
        if k == "dF":  # own enumeration: relabel which dogs saw the man first; d flips sign with the label
            e = np.where(man_first, -d, d)  # test 2 − test 1
            n, hits, total = len(e), 0, 0
            for s in combinations(range(n), int(man_first.sum())):
                lab = np.zeros(n, bool)
                lab[list(s)] = True
                dd = np.where(lab, -e, e)
                hits += abs(0.5 * (dd[lab].mean() + dd[~lab].mean())) >= abs(est) - 1e-9
                total += 1
            got["p_exact_dF"] = hits / total
            ok &= abs(hits / total - want["primary_and_secondary"]["dF"]["p_exact"]) < 1e-4
            loo = [0.5 * (np.delete(d, i)[np.delete(man_first, i)].mean() + np.delete(d, i)[~np.delete(man_first, i)].mean())
                   for i in range(n)]
            got["loo_dF"] = [min(loo), max(loo)]
            ok &= np.allclose(got["loo_dF"], want["controls"]["dF"]["3_leave_one_dog_out"], atol=1e-3)
    same = m[m.pairing != "g"].pivot(index="dog", columns="t", values=["dF", "s"])
    e = (same["dF"][2.0] - same["dF"][1.0]).to_numpy()
    large_first = (same["s"][1.0] == 1).to_numpy()
    got["order_same_sex_dF"] = e.mean()
    got["stature_dF"] = 0.5 * (e[~large_first].mean() - e[large_first].mean())
    ok &= abs(got["order_same_sex_dF"] - want["controls"]["dF"]["1_order_same_sex"]["mean_test2_minus_test1"]) < 1e-3
    ok &= abs(got["stature_dF"] - want["controls"]["dF"]["2_stature_large_minus_small_same_sex"]["estimate"]) < 1e-3
    print(json.dumps({k: np.round(v, 4).tolist() for k, v in got.items()}, indent=1))
    print("MATCH" if ok else "MISMATCH")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
