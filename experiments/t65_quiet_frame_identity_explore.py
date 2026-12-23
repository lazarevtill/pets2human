"""Exploratory, chosen after the T-65 quiet-frame scores were seen; cannot change the verdict.
Plan and results: research/runs/2026-12-23-t65-quiet-frame-identity.md

    python -I -c "import sys; sys.path.insert(0, '.'); from experiments.t65_quiet_frame_identity_explore import main; main()" DIR

1. Cross-arm swap: reference centroids from one arm, test clips from the other, each arm z-scored on
   its own. Near 0.5 means the quiet and loud arms carry different cues; above 0.5, a shared one.
2. Same-breed pairs only: the swap scores and Q_F when both dogs of a pair share a breed.
Same admitted clips, bootstrap weights and null seed as the primary. Output is aggregate only.
"""

import argparse
import json
from pathlib import Path

from experiments import dogspeak_split_audit as t6
from experiments import t65_quiet_frame_identity as q

np = q.np


def masked(share, w, mask):
    """Mean pair share over the pairs in mask, each pair of distinct original dogs counted w_i * w_j times."""
    w = np.asarray(w, float)
    return (np.einsum("...i,ij,...j->...", w, share * mask, w)
            / np.einsum("...i,ij,...j->...", w, mask * 1.0, w))


def run(folder):
    rows = t6.metadata(folder)
    candidates = q.bands(rows, {r["filename"] for v in t6.sample(rows).values() for r in v})
    names = [r["filename"] for _, _, r in candidates]
    q.load(folder, names)
    audio = {n: q.pcm(folder / "clips" / n) for n in names}
    clips, _, _ = q.admit(candidates, audio, *q.GATES["primary_gate_30_db"])
    dogs = sorted({c["dog"] for c in clips})
    dog = np.array([dogs.index(c["dog"]) for c in clips])
    band = np.array([c["band"] for c in clips])
    feats, n = q.features(clips), len(dogs)
    w = np.random.default_rng(q.BOOT_SEED).multinomial(n, np.full(n, 1 / n), q.BOOTS)
    ones = np.ones(n)
    refs = {a: np.array([feats[a][(dog == i) & (band == "R")].mean(0) for i in range(n)]) for a in ("quiet", "loud")}
    tests = {(a, b): [feats[a][(dog == i) & (band == b)] for i in range(n)] for a in ("quiet", "loud") for b in "NF"}
    out = {"dogs": n, "clips": len(clips), "cross_arm": {}}
    rng = np.random.default_rng(q.NULL_SEED)
    orders = [rng.permutation(n) for _ in range(q.PERMS)]
    for ref_arm, test_arm in (("loud", "quiet"), ("quiet", "loud")):
        part = out["cross_arm"][f"{ref_arm}_reference_{test_arm}_test"] = {}
        for b in "NF":
            share = q.pair_shares(refs[ref_arm], tests[test_arm, b])
            value = q.weighted(share, ones)
            null = np.array([q.weighted(q.pair_shares(refs[ref_arm], [tests[test_arm, b][k] for k in o]), ones)
                             for o in orders])
            part[f"acc_{b}"] = {**q.summary(value, q.weighted(share, w)),
                                "null_mean": round(float(null.mean()), 4), "null_range95": q.interval(null),
                                "p": round(float((1 + (null >= value).sum()) / (1 + q.PERMS)), 4)}
    breed = np.array([next(c["breed"] for c in clips if c["dog"] == d) for d in dogs])
    same = (breed[:, None] == breed[None, :]) & ~np.eye(n, dtype=bool)
    acc, boot, part = {}, {}, {"pairs": int(same.sum() // 2)}
    for a in ("quiet", "loud"):
        for b in "NF":
            share = q.pair_shares(refs[a], tests[a, b])
            acc[a, b], boot[a, b] = masked(share, ones, same), masked(share, w, same)
            part[f"{a}_acc_{b}"] = q.summary(acc[a, b], boot[a, b])
    part["Q_F"] = q.summary(q.ratio(acc["quiet", "F"], acc["loud", "F"]), q.ratio(boot["quiet", "F"], boot["loud", "F"]))
    out["same_breed_pairs"] = part
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install numpy (experiments/dogspeak_requirements.txt) first\n")
    print(json.dumps(run(args.folder), indent=1))


if __name__ == "__main__":
    main()
