"""T-53 self-check: a second route to the primary numbers of darwins_ark_purebred_howl.py.

    python -I experiments/darwins_ark_purebred_howl_check.py DarwinsArk.zip RESULT.json

Shares no code with the harness: pandas reading, scipy.stats.spearmanr, its own selection and relatives steps, its own
owner-label match, bootstrap and permutation loops with another seed. Prints aggregates and PASS or FAIL only.
"""

import json
import sys
import zipfile

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

SEED, SEED_115, OTHER = 20261224, 20261223, 7
SPZ, HND = ["siberian husky", "alaskan malamute"], ["beagle", "bloodhound", "basset hound"]
ANC = ["akita", "alaskan malamute", "basenji", "chow chow", "shar pei", "shiba inu", "siberian husky", "samoyed",
       "afghan hound", "saluki"]
TERMS = ANC + HND + ["hound", "beagle", "basset", "husky", "malamute"]
P = "DarwinsArk/DarwinsArk_20191115_"


def greedy(dogs, kin, seed):
    rel = {}
    for a, b in zip(kin.dog1, kin.dog2):
        if a in dogs and b in dogs and a != b:
            rel.setdefault(a, set()).add(b), rel.setdefault(b, set()).add(a)
    kept = set()
    for d in np.random.default_rng(seed).permutation(sorted(dogs)):
        if not rel.get(d, set()) & kept:
            kept.add(d)
    return kept


def main(zpath, rpath):
    ref = json.load(open(rpath))
    with zipfile.ZipFile(zpath) as z:
        bc = pd.read_csv(z.open(P + "breedcalls.csv"), dtype={"dog": str})
        wide = bc.pivot_table(index="dog", columns="breed", values="pct", aggfunc="sum", fill_value=0.0)
        top = bc.groupby("dog")["pct"].max().reindex(wide.index)
        ans = pd.read_csv(z.open(P + "answers.csv"), usecols=["dog", "question", "answer", "time"],
                          dtype={"dog": str, "question": str, "answer": str})
        dogs = pd.read_csv(z.open(P + "dogs.csv"), usecols=["id", "breed1", "breed2", "owner_breed"],
                           dtype=str, keep_default_na=False)
        kin = pd.read_csv(z.open(P + "kinship.csv"), dtype={"dog1": str, "dog2": str})
    first = {}
    for q in ("17", "64"):
        a = ans[(ans.question == q) & ans.answer.notna()].sort_values("time", kind="stable").drop_duplicates("dog")
        first[q] = a.set_index("dog").answer.astype(int)
    adm, pure = set(wide.index[top < 0.45]), set(wide.index[top >= 0.45])
    kin = kin[kin.kinship >= 0.177]
    k115 = greedy(adm & set(first["17"].index), kin, SEED_115)
    elig = pure & set(first["17"].index)
    rel = {a for a, b in zip(kin.dog1, kin.dog2) if a in elig and b in k115} | \
          {b for a, b in zip(kin.dog1, kin.dog2) if b in elig and a in k115}
    base = elig - rel
    kept = sorted(greedy(base, kin, SEED))
    q = first["17"].loc[kept].to_numpy(float)
    s, h = wide.loc[kept, SPZ].sum(axis=1).to_numpy(), wide.loc[kept, HND].sum(axis=1).to_numpy()
    rs, rh = spearmanr(q, s)[0], spearmanr(q, h)[0]
    rng, bs = np.random.default_rng(OTHER), []
    for _ in range(2000):
        i = rng.integers(0, len(q), len(q))
        x, y = spearmanr(q[i], s[i])[0], spearmanr(q[i], h[i])[0]
        bs.append((x, y, x - y))
    bs = np.nanpercentile(np.array(bs), [2.5, 97.5], axis=0)
    rng, hits = np.random.default_rng(OTHER), np.zeros(2)
    for _ in range(5000):
        p = rng.permutation(q)
        hits += [abs(spearmanr(p, s)[0]) >= abs(rs) - 1e-12, abs(spearmanr(p, h)[0]) >= abs(rh) - 1e-12]
    text = dogs.set_index("id")[["breed1", "breed2", "owner_breed"]].apply(lambda c: c.str.lower()).agg(" | ".join, axis=1)
    named = text.apply(lambda t: any(w in t for w in TERMS))
    lab = named.reindex(kept, fill_value=False).to_numpy()
    so, ho = (s >= 0.05) & (h < 0.05), (h >= 0.05) & (s < 0.05)
    xs, ys = q[so], q[ho]
    share = ((xs[:, None] > ys[None, :]) + 0.5 * (xs[:, None] == ys[None, :])).mean()
    out = {"eligible_q17": len(elig), "related_to_115": len(rel), "kept": len(kept),
           "rho_S": rs, "rho_H": rh, "D": rs - rh, "ci_S": bs[:, 0].tolist(), "ci_H": bs[:, 1].tolist(),
           "ci_D": bs[:, 2].tolist(), "p_S": (1 + hits[0]) / 5001, "p_H": (1 + hits[1]) / 5001,
           "owner_label": {"owner_named": int(lab.sum()), "S_carriers": int(((s >= 0.05) & ~lab).sum()),
                           "H_carriers": int(((h >= 0.05) & ~lab).sum())},
           "S_vs_H_share": float(share)}
    p, c, ol = ref["primary"], ref["counts"], ref["controls"]["owner_label"]
    same = all(out[k] == c[k] for k in ("eligible_q17", "related_to_115", "kept")) and \
        all(abs(out[k] - p[k]) < 1e-9 for k in ("rho_S", "rho_H", "D")) and \
        all(abs(out[k][j] - p[k][j]) < 0.02 for k in ("ci_S", "ci_H", "ci_D") for j in (0, 1)) and \
        all(out["owner_label"][k] == ol[k] for k in ("owner_named", "S_carriers", "H_carriers")) and \
        abs(out["S_vs_H_share"] - ref["secondaries"]["carriers_head_to_head"]["S_vs_H"]["share"]) < 1e-9
    out["result"] = "PASS" if same else "FAIL"
    json.dump(out, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main(*sys.argv[1:3])
