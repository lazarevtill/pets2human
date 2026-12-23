"""Self-check of the T-76 FSD50K primary by a second route: own naming rule, scikit-learn kappa, own uploader bootstrap.

    python -I experiments/yamnet_fsd50k_cats_check.py PRIVATE_DIR

Reads the private manifest.json and scores.json written by experiments/yamnet_fsd50k_cats.py. Prints counts only.
Needs numpy and scikit-learn (checked with 2.4.6 and 1.10.0).
"""
import json, sys
from pathlib import Path
import numpy as np
from sklearn.metrics import cohen_kappa_score
p = Path(sys.argv[1])
m, seen = json.loads((p / "manifest.json").read_text()), json.loads((p / "scores.json").read_text())
CLS = ["Meow", "Purr", "Hiss", "Caterwaul"]
def name(s):
    s = np.array(s)[:, :4]
    good = s[(s > 0.1).any(1)]
    return CLS[int(np.argmax(good.mean(0)))] if len(good) else "none"
ids = m["arms"]["primary"]
y = [m["clips"][i]["kind"] for i in ids]; yhat = [name(seen[i]) for i in ids]; who = [m["clips"][i]["who"] for i in ids]
print("clips", len(ids), "uploaders", len(set(who)), "kappa", round(cohen_kappa_score(y, yhat), 4),
      "acc", round(np.mean(np.array(y) == np.array(yhat)), 4))
print({c: {d: sum(a == c and b == d for a, b in zip(y, yhat)) for d in CLS + ["none"]} for c in ("Meow", "Purr")})
u = sorted(set(who)); by = {g: [k for k, w in enumerate(who) if w == g] for g in u}
rng = np.random.default_rng(1)  # different seed on purpose: checks the size of the interval, not its digits
ks = []
for _ in range(2000):
    ix = [k for g in rng.choice(u, len(u)) for k in by[g]]
    ks.append(cohen_kappa_score([y[k] for k in ix], [yhat[k] for k in ix]))
print("kappa 95% interval (seed 1)", np.round(np.quantile(ks, [.025, .975]), 4))
