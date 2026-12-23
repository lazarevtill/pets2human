"""Self-check and exploratory checks for T-99 (S180 listener choices, dogs as units).

    python -I experiments/s180_listener_choice_check.py 265_2024_3452_MOESM1_ESM.xlsx --out OUT.json

Self-check: a second route to the decisive numbers. Its own streaming sheet reader, the authors' g_ch
as the outcome (not the side mapping), pandas grouping and a brute-force sign enumeration.
Exploratory (decided after scoring): recording-order split across dogs, a rough dog count for a
decisive test, and a post hoc direction count of dogs. Aggregates only.
"""

import argparse
import hashlib
import json
import re
import sys
import zipfile
from itertools import combinations, islice
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
import pandas as pd
from scipy.stats import binomtest

SHA256 = "6c270d82459b2aa935a740821af03dc10fde0ed2c48e4087251c124ddf914585"
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
PKG = "{http://schemas.openxmlformats.org/package/2006/relationships}Relationship"
COLS = ["ID", "name1", "test", "s_gender1", "s_gender2", "trial1", "trial2", "g_ch", "correct"]


def stream_sheet(path, name, keep):
    """Rows of one sheet as a DataFrame of the `keep` columns, read with iterparse."""
    with zipfile.ZipFile(path) as z:
        book = ET.fromstring(z.read("xl/workbook.xml"))
        rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels")).iter(PKG)}
        shared = ["".join(t.text or "" for t in si.iter(M + "t"))
                  for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(M + "si")]
        part = rels[next(s for s in book.iter(M + "sheet") if s.get("name") == name).get(REL)].lstrip("/")
        part = part if part.startswith("xl/") else "xl/" + part
        header, out = None, []
        with z.open(part) as f:
            for _, el in ET.iterparse(f):
                if el.tag != M + "row":
                    continue
                cells = {}
                for c in el.iter(M + "c"):
                    v = c.find(M + "v")
                    if v is not None:
                        cells[re.match(r"[A-Z]+", c.get("r")).group()] = shared[int(v.text)] if c.get("t") == "s" else v.text
                el.clear()
                if header is None:
                    header = {k: v for k, v in cells.items() if v in keep}
                else:
                    out.append({header[k]: cells.get(k) for k in header})
    return pd.DataFrame(out)


def brute_sign_flip(x):
    """Two-sided p over all 2^n sign patterns, enumerated directly in chunks."""
    n, t, hits = len(x), abs(x.sum()) - 1e-12, 0
    for start in range(0, 2 ** n, 2 ** 20):
        idx = np.arange(start, min(start + 2 ** 20, 2 ** n))
        signs = 1 - 2 * ((idx[:, None] >> np.arange(n)) & 1).astype(np.int8)
        hits += int((np.abs(signs @ x) >= t).sum())
    return hits / 2 ** n


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("xlsx")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    if hashlib.sha256(Path(a.xlsx).read_bytes()).hexdigest() != SHA256:
        sys.exit("stop: workbook digest differs from the plan")
    df = stream_sheet(a.xlsx, "data", set(COLS))
    for c in COLS:
        if c not in ("ID", "name1", "test"):
            df[c] = pd.to_numeric(df[c])
    mix = df[(df.test == "t") & (df.s_gender1 != df.s_gender2)].copy()
    mix["woman"] = (mix.g_ch == 2).astype(float)
    mix["woman_first"] = np.where(mix.s_gender1 == 2, mix.trial1, mix.trial2) == 1
    dogs = mix.groupby("name1").agg(p=("woman", "mean"), n=("woman", "size"), first=("woman_first", "max"),
                                    first_min=("woman_first", "min"))
    assert (dogs["first"] == dogs.first_min).all(), "a dog in both strata"
    strata = dogs.groupby("first").p.mean()
    P = strata.mean()
    k = dogs.groupby("first").size()
    terms = ((dogs.p - 0.5) / 2 / dogs["first"].map(k)).to_numpy()

    # second bootstrap implementation, different seed: intervals should agree to about 0.005
    rng = np.random.default_rng(20261224)
    lis = {x: i for i, x in enumerate(sorted(mix.ID.unique()))}
    dix = {d: i for i, d in enumerate(dogs.index)}
    L, D = len(lis), len(dix)
    N, Y = np.zeros((L, D)), np.zeros((L, D))
    np.add.at(N, (mix.ID.map(lis).to_numpy(), mix.name1.map(dix).to_numpy()), 1)
    np.add.at(Y, (mix.ID.map(lis).to_numpy(), mix.name1.map(dix).to_numpy()), mix.woman.to_numpy())
    first = dogs["first"].to_numpy()
    draws = []
    for _ in range(10_000):
        lw = np.bincount(rng.integers(0, L, L), minlength=L)
        n, y = lw @ N, lw @ Y
        vals = []
        for s in (True, False):
            pool = np.flatnonzero(first == s)
            pick = rng.choice(pool, len(pool))
            pick = pick[n[pick] > 0]
            vals.append(np.mean(y[pick] / n[pick]))
        draws.append(np.mean(vals))

    b = df[df.test == "b"]
    sd = float(dogs.p.std(ddof=1))
    binom_part = float(np.sqrt((dogs.p * (1 - dogs.p) / dogs.n).mean()))
    effect = P - 0.5
    n_dogs = {f"{power}": int(np.ceil(((1.96 + z) * sd / effect) ** 2)) for power, z in (("50%", 0.0), ("80%", 0.8416))}

    # exploratory: woman-first minus man-first dog means, exact over all splits of the 23 dogs
    p = dogs.p.to_numpy()
    obs = p[first].mean() - p[~first].mean()
    total, n1, hits, count = p.sum(), int(first.sum()), 0, 0
    combos = combinations(range(D), n1)
    while (chunk := np.array(list(islice(combos, 200_000)))).size:
        s1 = p[chunk].sum(1)
        diff = s1 / n1 - (total - s1) / (D - n1)
        hits += int((np.abs(diff) >= abs(obs) - 1e-12).sum())
        count += len(chunk)

    out = {
        "self_check": {
            "route": "iterparse reader, outcome from g_ch, pandas groupby, brute-force sign enumeration, "
                     "second bootstrap code with seed 20261224",
            "answers": int(len(mix)), "dogs": D, "listeners": L,
            "P": round(float(P), 4), "P_by_stratum": {"woman first": round(float(strata[True]), 4),
                                                       "man first": round(float(strata[False]), 4)},
            "answer_level_share": round(float(mix.woman.mean()), 4),
            "p_sign_flip_brute_force": brute_sign_flip(terms),
            "ci_two_way_other_seed": [round(float(v), 4) for v in np.percentile(draws, [2.5, 97.5])],
            "heavier_dog_share": round(float(b.correct.mean()), 4), "heavier_dog_answers": int(b.correct.notna().sum()),
        },
        "exploratory": {
            "per_dog_share_sd": round(sd, 4), "per_dog_binomial_sd": round(binom_part, 4),
            "dogs_needed_for_lower_bound_above_half_at_observed_P": n_dogs,
            "recording_order_split": {"woman_first_minus_man_first": round(float(obs), 4),
                                      "p_exact_over_splits": round(hits / count, 4), "splits": count},
            # post hoc, after seeing 17 of 23 per-dog shares above 0.5: direction count, not size
            "dogs_above_half": {"woman first": int((p[first] > 0.5).sum()), "man first": int((p[~first] > 0.5).sum()),
                                "of": {"woman first": n1, "man first": D - n1}},
            "sign_test_two_sided_p": round(float(binomtest(int((p > 0.5).sum()), int((p != 0.5).sum())).pvalue), 4),
            "median_dog_share": {"all": round(float(np.median(p)), 4), "woman first": round(float(np.median(p[first])), 4),
                                 "man first": round(float(np.median(p[~first])), 4)},
        },
    }
    text = json.dumps(out, indent=1)
    if a.out:
        Path(a.out).write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
