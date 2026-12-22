"""Exploratory replay for research/runs/2026-12-22-c01-archive-batch-confound.md, added after scoring.

    python -I experiments/c01_batch_check/null_v.py DATASET_ZIP WAV_DIR

Rebuilds the primary block null exactly as c01_batch_audit.audit does (same batches, homes, blocks and seed
stream [20261221, 0], 10,000 draws) and prints how its home-weighted Cramer's V is distributed, so the claim
about the frozen V < 0.3 cutoff can be checked. Aggregates only. It makes no new scoring decision.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments import c01_batch_audit as a  # noqa: E402
from experiments import c01_handle_control as c01  # noqa: E402

rows, _, meta = a.load(sys.argv[1], sys.argv[2])
# same construction as a.audit
y = np.array([c01.LABELS.index(r[1]) for r in rows])
totals = {}
for _, label, owner, _ in rows:
    totals.setdefault(owner, a.Counter())[label] += 1
order = sorted(totals, key=lambda o: (-totals[o].total(), *(-totals[o][c] for c in c01.LABELS)))
home = np.array([order.index(r[2]) for r in rows])
block = np.unique([str(r[3]) for r in rows], return_inverse=True)[1]
cluster = a.date_clusters([t.date() for t, _ in meta])
keys = sorted({(cluster[t.date()], lay) for t, lay in meta})
batch = np.array([keys.index((cluster[t.date()], lay)) for t, lay in meta])

rng = np.random.default_rng([a.SEED, 0])
null_v = np.array([a.weighted(a.home_v(batch, c01.shuffled_blocks(y, home, block, rng), home))
                   for _ in range(a.DRAWS)])
print(json.dumps({"observed_v": round(a.weighted(a.home_v(batch, y, home)), 4), "draws": a.DRAWS,
                  "null_mean_v": round(float(null_v.mean()), 4), "null_min_v": round(float(null_v.min()), 4),
                  "null_5th_v": round(float(np.percentile(null_v, 5)), 4),
                  "share_null_v_below_0_3": round(float((null_v < 0.3).mean()), 4)}))
