"""Self-check by a second route (pandas, own bootstrap loop), same agent as the analyst; plus one
exploratory order check decided after the scored run. Prints aggregates only.

    python experiments/cat_call_gaze_null_check/selfcheck.py DATA_DIR
"""
import sys

import numpy as np
import pandas as pd

d = sys.argv[1]
use = ["Subject", "Household", "Stim_category", "Stim_version", "Stim_order", "Test_day", "Time_att"]
read = lambda f: pd.read_csv(f"{d}/{f}", sep=";", encoding="utf-8-sig", usecols=use)
a = read("data_auditory.csv")
a["cat"] = a.Stim_category.str.lower()
a["y"] = a.Time_att.astype(float)
w = a.pivot_table(index=["Subject", "Household"], columns="cat", values="y", aggfunc="mean").reset_index()
w["r"] = np.log((w[["hiss", "yowl"]].mean(axis=1) + 1) / (w[["trill", "purr"]].mean(axis=1) + 1))
g = w.groupby("Household").r.agg(["sum", "count"])
rng = np.random.default_rng(1)  # a different seed on purpose
boot = []
for _ in range(10000):
    pick = g.iloc[rng.integers(0, len(g), len(g))]
    boot.append(pick["sum"].sum() / pick["count"].sum())
print("primary", round(float(np.exp(w.r.mean())), 4), np.round(np.exp(np.percentile(boot, [2.5, 97.5])), 4))
for n, p in (("yowl", "trill"), ("hiss", "purr")):
    print(n, p, round(float(np.exp(np.log((w[n] + 1) / (w[p] + 1)).mean())), 4))
v = read("data_visual.csv")
v["cat"] = v.Stim_category.str.lower()
vw = v.pivot_table(index="Subject", columns="cat", values="Time_att", aggfunc="mean")
print("visual arch/approach", round(float(np.exp(np.log((vw.arch + 1) / (vw.approach + 1)).mean())), 4))
# Exploratory (decided after scoring): were negative calls balanced over the first and second sound of a day?
a["neg"] = a.cat.isin(["hiss", "yowl"])
a["first"] = a.groupby(["Subject", "Test_day"]).Stim_order.rank() == 1
print("negative share among first sounds of a day", round(float(a[a["first"]].neg.mean()), 3),
      "n", int(a["first"].sum()))
a["ly"] = np.log(a.y + 1)
a["lc"] = a.ly - a.groupby("Subject").ly.transform("mean")
print("first minus later sounds, cat-centred ln(gaze+1)", round(float(a[a["first"]].lc.mean() - a[~a["first"]].lc.mean()), 3))
