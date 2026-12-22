"""Second route for research/runs/2026-12-22-c01-archive-batch-confound.md, written by the same agent.

    python -I experiments/c01_batch_check/second_route.py DATASET_ZIP WAV_DIR

Rebuilds the batches with its own date merge and chunk reader, then the primary CMI and V with scikit-learn
and SciPy, and both block permutations with its own code and seed 7 (2,000 draws). Prints aggregates only.
"""
import collections
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
from sklearn.metrics import mutual_info_score
from scipy.stats.contingency import association
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments import c01_handle_control as c01
zp, folder = sys.argv[1], Path(sys.argv[2])
rows, _ = c01.admit(folder)
z = {Path(i.filename).name: i for i in zipfile.ZipFile(zp).infolist()}
day = [z[r[0]].date_time[:3] for r in rows]
def chunks(b):
    out, o = [], 12
    while o < len(b):
        n = int.from_bytes(b[o+4:o+8], "little"); out.append(b[o:o+4]); o += 8 + n + n % 2
    return b"/".join(out)
lay = [chunks((folder / r[0]).read_bytes()) for r in rows]
# date clusters: brute force, merging smallest (<5) into nearest by days
import datetime as dt
cnt = collections.Counter(day)
def size(s): return sum(cnt[d] for d in s)
groups = [frozenset([d]) for d in sorted(cnt)]
while len(groups) > 1 and min(size(g) for g in groups) < 5:
    g = sorted(groups, key=lambda g: (size(g), min(g)))[0]
    dist = lambda h: min(abs((dt.date(*a) - dt.date(*b)).days) for a in g for b in h)
    h = sorted([h for h in groups if h != g], key=lambda h: (dist(h), -size(h), min(h)))[0]
    groups = [x for x in groups if x not in (g, h)] + [g | h]
gid = {d: min(g) for g in groups for d in g}
batch = np.unique([f"{gid[d]}{l}" for d, l in zip(day, lay)], return_inverse=True)[1]
y = np.array(["BFI".index(r[1]) for r in rows])
owner = np.unique([r[2] for r in rows], return_inverse=True)[1]
sess = np.array([int(r[3][2]) for r in rows])
blk = np.unique([str(r[3]) for r in rows], return_inverse=True)[1]
def cmi(b, y, s):
    return sum((s == k).mean() * mutual_info_score(b[s == k], y[s == k]) for k in np.unique(s)) / np.log(2)
def V(b, y, s):
    vals, w = [], []
    for k in np.unique(s):
        m = s == k
        if len(set(y[m])) < 2: continue
        t = collections.Counter(zip(b[m], y[m]))
        rs, cs = sorted(set(b[m])), sorted(set(y[m]))
        tab = np.array([[t[(r, c)] for c in cs] for r in rs])
        vals.append(association(tab, method="cramer") if len(rs) > 1 else 0.0); w.append(m.sum())
    return np.average(vals, weights=w)
blab = np.array([y[blk == b][0] for b in range(blk.max() + 1)])
bstr = np.array([owner[blk == b][0] for b in range(blk.max() + 1)])
bss = np.array([owner[blk == b][0] * 10 + sess[blk == b][0] for b in range(blk.max() + 1)])
rng = np.random.default_rng(7)
def perm(strata):
    lab = blab.copy()
    for k in np.unique(strata):
        i = np.flatnonzero(strata == k); lab[i] = rng.permutation(blab[i])
    return lab[blk]
obs, obs_a = cmi(batch, y, owner), cmi(batch, y, owner * 10 + sess)
null = np.array([cmi(batch, perm(bstr), owner) for _ in range(2000)])
null_a = np.array([cmi(batch, perm(bss), owner * 10 + sess) for _ in range(2000)])
print(json.dumps({"batches": int(batch.max() + 1), "batch_sizes": sorted(np.bincount(batch).tolist()),
  "cmi": round(obs, 4), "p_2000_seed7": round((1 + (null >= obs - 1e-12).sum()) / 2001, 4),
  "V": round(V(batch, y, owner), 4), "cmi_a": round(obs_a, 4),
  "p_a_2000_seed7": round((1 + (null_a >= obs_a - 1e-12).sum()) / 2001, 4)}))
