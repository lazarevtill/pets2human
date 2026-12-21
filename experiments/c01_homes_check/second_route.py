"""Second route for Amendment 1 of research/runs/2026-12-21-c01-homes-needed.md, written by the same agent.

    python experiments/c01_homes_check/second_route.py WAV_DIR

Uses the C01 checker's features and Newton solver (../c01_check/core.py), its own counts, jackknife and a
simulated t test. Prints aggregates only.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "c01_check"))
import core

R, _ = core.drop_minority_owner(core.load(sys.argv[1]))
y = np.array([r["y"] for r in R]); own = np.array([r["own"] for r in R]); cat = np.array([r["cat"] for r in R])
XV = np.stack([core.f_vocal(r["x"]) for r in R]); XH = np.stack([core.f_handles(r["x"]) for r in R])
def cen(X):
    return np.stack([X[i] - np.mean([X[j] for j in np.where(cat == cat[i])[0]], axis=0) for i in range(len(X))])
def ds(V, H, keep):
    pv, ph = core.cv(V[keep], y[keep], own[keep])[0], core.cv(H[keep], y[keep], own[keep])[0]
    o, t = own[keep], y[keep]
    return {h: np.mean(pv[o == h] == t[o == h]) - np.mean(ph[o == h] == t[o == h]) for h in np.unique(o)}
size = {h: int((own == h).sum()) for h in np.unique(own)}
rng = np.random.default_rng(5)
from scipy.stats import t as T
def simpower(n, s, reps=200000):
    m, v = rng.normal(.1, s / n ** .5, reps), s * np.sqrt(rng.chisquare(n - 1, reps) / (n - 1))
    return np.mean(m / v * n ** .5 > T.ppf(.975, n - 1))
def need(s):
    n = 4
    while simpower(n, s, 40000) < .78: n = int(n * 1.05) + 1
    while simpower(n, s) < .8: n += 1
    return n
D = {}
for name, V, H in (("frozen", XV, XH), ("centred", cen(XV), cen(XH))):
    d = ds(V, H, np.ones(len(y), bool)); D[name] = d
    v = np.array(list(d.values())); n = len(v)
    w = {h: np.mean(list(ds(V, H, own != h).values())) for h in d}
    a = np.array(list(w.values())); pseudo = n * v.mean() - (n - 1) * a
    print(name, "mean", v.mean().round(4), "sd", v.std(ddof=1).round(4), "refitted sd", pseudo.std(ddof=1).round(4),
          "homes", need(v.std(ddof=1)), need(pseudo.std(ddof=1)))
    share = (a - a.mean()) ** 2 / ((a - a.mean()) ** 2).sum()
    print("  by size of the home left out: clips, mean advantage of the rest, share of jackknife variance")
    print("  ", [(size[h], round(w[h], 3), round(s, 2)) for h, s in sorted(zip(d, share), key=lambda q: -size[q[0]])])
    big = max(size, key=size.get); k = np.array([h != big for h in d])
    print("   pseudo-value sd without the largest home's value", pseudo[k].std(ddof=1).round(4))
a, b = (np.array(list(D[k].values())) for k in ("frozen", "centred"))
r = np.corrcoef(a + b, a - b)[0, 1]; tt = r * np.sqrt(9 / (1 - r * r)); print("Pitman-Morgan p", 2 * T.sf(abs(tt), 9))
