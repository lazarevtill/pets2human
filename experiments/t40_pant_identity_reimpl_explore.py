"""Exploratory, written after the primary score and after reading T-40's code: does switching this
rebuild to T-40's two differing choices (symmetric Hann; permutations drawn as argsort of
rng.random) give T-40's published numbers? Same inputs and output limits as the primary harness.

    python -I experiments/t40_pant_identity_reimpl_explore.py AUDIO_ZIP ANNOTATIONS_ZIP METADATA_CSV --out OUT.json
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t40_pant_identity_reimpl as r  # noqa: E402


def variant(events, first, window, t40_perms):
    rows = [e for e in events if e["dog"] in first]
    keys = {d: i for i, d in enumerate(sorted(first))}
    n = len(keys)
    dv, dog = r.arm(rows, keys, first, "vocal", window)
    db, _ = r.arm(rows, keys, first, "background", window)
    av, ab = r.pair_matrix(dv, dog, n), r.pair_matrix(db, dog, n)
    rng = np.random.default_rng(r.SEED)
    draws = rng.integers(0, n, size=(r.NBOOT, n))
    perms = rng.random((r.NPERM, n)).argsort(1) if t40_perms else [rng.permutation(n) for _ in range(r.NPERM)]
    bv, bb = r.boot_means(av, draws), r.boot_means(ab, draws)
    obs = {"vocal": r.upper(av), "background": r.upper(ab)}
    obs["delta"] = obs["vocal"] - obs["background"]
    null = {k: [] for k in obs}
    for p in perms:
        v, b = r.upper(r.pair_matrix(dv, dog, n, p)), r.upper(r.pair_matrix(db, dog, n, p))
        for k, x in (("vocal", v), ("background", b), ("delta", v - b)):
            null[k].append(x)
    return {k: {"value": round(obs[k], 5),
                "interval_95": [round(float(q), 5) for q in np.percentile(x, [2.5, 97.5])],
                "p_one_sided": round((1 + int(np.sum(np.array(null[k]) >= obs[k] - 1e-12))) / (r.NPERM + 1), 5)}
            for k, x in (("vocal", bv), ("background", bb), ("delta", bv - bb))}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("audio_zip"), ap.add_argument("annotations_zip"), ap.add_argument("metadata_csv")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if {"audio": r.md5(a.audio_zip), "annotations": r.md5(a.annotations_zip), "metadata": r.md5(a.metadata_csv)} != r.MD5:
        raise SystemExit("stop: checksum mismatch")
    events, _, sessions = r.load(a.audio_zip, a.annotations_zip, a.metadata_csv)
    first = r.eligible(events, sessions)
    out = {"label": "exploratory, after scoring and after reading T-40's code",
           "primary_reading_5dp": variant(events, first, "periodic", False),
           "symmetric_hann": variant(events, first, "symmetric", False),
           "symmetric_hann_and_t40_permutations": variant(events, first, "symmetric", True),
           "t40_published": {"vocal": [0.69293, 0.61902, 0.77632, 0.0001],
                             "background": [0.58246, 0.4712, 0.68732, 0.05219],
                             "delta": [0.11048, 0.02554, 0.19908, 0.024]}}
    with open(a.out, "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    sys.exit(main())
