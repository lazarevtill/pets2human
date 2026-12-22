"""T-75 self-check: a second implementation of the decisive Experiment 1 numbers by the same
agent (not an independent check). Own XLSX parsing of the printed averages, brute-force
enumeration of all sign patterns, and a vectorised plateau null with another generator.

    python -I experiments/own_name_selection_check/self_check.py XLSX
"""
import sys, re, zipfile, itertools
import xml.etree.ElementTree as ET
import numpy as np
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
z = zipfile.ZipFile(sys.argv[1])
ss = ["".join(t.text or "" for t in si.iter(M + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
val = lambda c: ss[int(c.find(M + "v").text)] if c.get("t") == "s" else float(c.find(M + "v").text)
cats = {}
for r in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(M + "row"):
    cells = {re.match(r"[A-Z]+", c.get("r")).group(): val(c) for c in r.iter(M + "c") if c.find(M + "v") is not None}
    if int(r.get("r")) < 3 or "S" not in cells: continue
    k = 5 if cells["B"].startswith("Test") else int(cells["B"][-1])
    cats.setdefault(cells["A"].lower(), {})[k] = cells["S"]
Y = np.array([[c[k] for k in range(1, 6)] for c in cats.values()])
d = Y[:, 4] - Y[:, 3]; hab = Y[:, 3] < Y[:, 0]
signs = np.array(list(itertools.product((1, -1), repeat=len(d))))
sums = np.abs(signs @ np.abs(d))
p = np.mean(sums >= abs(d.sum()) - 1e-9)
print(f"cats {len(d)} habituated {hab.sum()} all-cat mean {d.mean():.4f} exact p {p:.5f} habituated mean {d[hab].mean():.4f}")
# plateau null, vectorized, numpy generator
rng = np.random.default_rng(7)
N = Y[:, :4]; m = N.mean(0); R = N - m; rb = R.mean(1); n = len(N)
su = np.sqrt(max(0, (4 * (rb ** 2).sum() / (n - 1) - ((R - rb[:, None]) ** 2).sum() / (n * 3)) / 4))
se = np.sqrt(((R - rb[:, None]) ** 2).sum() / (n * 3))
mu = np.append(m, m[3]); runs = 200000
S = np.clip(mu + rng.normal(0, su, (runs, n, 1)) + rng.normal(0, se, (runs, n, 5)), 0, 3)
h = S[:, :, 3] < S[:, :, 0]; dd = S[:, :, 4] - S[:, :, 3]
reb = (dd * h).sum(1) / h.sum(1)
print(f"plateau null: expected {reb.mean():.4f} range95 {np.quantile(reb, .025):.3f} {np.quantile(reb, .975):.3f} share>=obs {np.mean(reb >= d[hab].mean()):.5f}")
