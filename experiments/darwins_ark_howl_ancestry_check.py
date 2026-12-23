"""T-53 self-check: a second route to the primary numbers of darwins_ark_howl_ancestry.py.

    python -I experiments/darwins_ark_howl_ancestry_check.py DarwinsArk.zip RESULT.json

Shares no code with the harness: pandas reading, scipy.stats.spearmanr, its own relatives step, bootstrap and
permutation loops with another seed. Prints aggregates and PASS or FAIL only.
"""

import json
import sys
import zipfile

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

SEED, OTHER = 20261223, 7
ANC = ["akita", "alaskan malamute", "basenji", "chow chow", "shar pei", "shiba inu", "siberian husky", "samoyed",
       "afghan hound", "saluki"]
HND = ["beagle", "bloodhound", "basset hound"]
P = "DarwinsArk/DarwinsArk_20191115_"


def main(zpath, rpath):
    ref = json.load(open(rpath))
    with zipfile.ZipFile(zpath) as z:
        bc = pd.read_csv(z.open(P + "breedcalls.csv"), dtype={"dog": str})
        wide = bc.pivot_table(index="dog", columns="breed", values="pct", aggfunc="sum", fill_value=0.0)
        wide = wide[bc.groupby("dog")["pct"].max().reindex(wide.index) < 0.45]
        ans = pd.read_csv(z.open(P + "answers.csv"), usecols=["dog", "question", "answer", "time"],
                          dtype={"dog": str, "question": str, "answer": str})
        ans = ans[(ans.question == "17") & (ans.answer != "NA") & ans.answer.notna()]
        ans = ans.sort_values("time", kind="stable").drop_duplicates("dog")
        q17 = ans.set_index("dog").answer.astype(int)
        elig = sorted(set(wide.index) & set(q17.index))
        kin = pd.read_csv(z.open(P + "kinship.csv"), dtype={"dog1": str, "dog2": str})
    if not np.isfinite(kin.kinship.to_numpy(dtype=float)).all():
        raise ValueError("Non-finite kinship in the release")
    es = set(elig)
    kin = kin[(kin.kinship >= 0.177) & kin.dog1.isin(es) & kin.dog2.isin(es) & (kin.dog1 != kin.dog2)]
    rel = {}
    for a, b in zip(kin.dog1, kin.dog2):
        rel.setdefault(a, set()).add(b), rel.setdefault(b, set()).add(a)
    kept = []
    for d in np.random.default_rng(SEED).permutation(elig):
        if not rel.get(d, set()) & set(kept):
            kept.append(d)
    q = q17.loc[kept].to_numpy(float)
    a, h = wide.loc[kept, ANC].sum(axis=1).to_numpy(), wide.loc[kept, HND].sum(axis=1).to_numpy()
    ra, rh = spearmanr(q, a)[0], spearmanr(q, h)[0]
    rng, bs = np.random.default_rng(OTHER), []
    for _ in range(2000):
        i = rng.integers(0, len(q), len(q))
        x, y = spearmanr(q[i], a[i])[0], spearmanr(q[i], h[i])[0]
        bs.append((x, y, x - y))
    bs = np.percentile(np.array(bs), [2.5, 97.5], axis=0)
    rng, hits = np.random.default_rng(OTHER), np.zeros(2)
    for _ in range(5000):
        s = rng.permutation(q)
        hits += [abs(spearmanr(s, a)[0]) >= abs(ra) - 1e-12, abs(spearmanr(s, h)[0]) >= abs(rh) - 1e-12]
    out = {"admixed": len(wide), "eligible_q17": len(elig), "related_pairs": len({frozenset(p) for p in zip(kin.dog1, kin.dog2)}),
           "kept": len(kept), "rho_A": ra, "rho_H": rh, "D": ra - rh,
           "ci_A": bs[:, 0].tolist(), "ci_H": bs[:, 1].tolist(), "ci_D": bs[:, 2].tolist(),
           "p_A": (1 + hits[0]) / 5001, "p_H": (1 + hits[1]) / 5001}
    p, c = ref["primary"], ref["counts"]
    same = all(out[k] == c[k] for k in ("admixed", "eligible_q17", "related_pairs", "kept")) and \
        all(abs(out[k] - p[k]) < 1e-9 for k in ("rho_A", "rho_H", "D")) and \
        all(abs(out[k][j] - p[k][j]) < 0.02 for k in ("ci_A", "ci_H", "ci_D") for j in (0, 1))
    out["result"] = "PASS" if same else "FAIL"
    json.dump(out, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main(*sys.argv[1:3])
