"""Is the gain from removing each cat's mean a leak of each cat's situation mix?
Frozen plan: research/runs/2026-12-22-c01-cat-mean-composition-null.md

    python -m experiments.c01_composition_null WAV_DIR

WAV_DIR holds the CatMeows dataset.zip clips, kept outside Git. The output is aggregate only.
"""

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments.c01_cat_mean_removed import KNOWN, remove_cat_means
from experiments.c01_handle_control import (LABELS, SEED, admit, compare, confusion, held_out, macro_f1, read,
                                            shuffled_blocks)

FROZEN = {"vocal_macro_f1": 0.3763, "handles_macro_f1": 0.3942}  # C01's published primary scores
PRIOR, PERMUTATIONS, PROCESSES, TOLERANCE = 0.325, 1000, 2, 0.001
_DATA = None


def _init(data):
    global _DATA
    _DATA = data


def _permuted(seed):
    """One within-cat permutation, refitted and scored for every arm."""
    arms, y, cat, block, home = _DATA
    fake = shuffled_blocks(y, cat, block, np.random.default_rng(seed))  # grouped by cat, not by home
    return [float(macro_f1(confusion(fake, held_out(x, fake, home), home).sum(0))) for x in arms], bool(
        (fake == y).all())


def permuted_scores(arms, y, cat, block, home, seeds, processes=PROCESSES):
    with Pool(processes, _init, ((arms, y, cat, block, home),)) as pool:
        out = pool.map(_permuted, seeds, chunksize=10)
    return np.array([o[0] for o in out]), sum(o[1] for o in out)


def tail(null, observed):
    return {"observed": float(observed), "null_mean": float(null.mean()),
            "null_ci95": [float(v) for v in np.percentile(null, [2.5, 97.5])],
            "excess_over_null_mean": float(observed - null.mean()),
            "p": float((1 + np.sum(null >= observed)) / (1 + len(null)))}


def verdict(p, null_mean, prior=PRIOR):
    if p > 0.05:
        return "not supported: cannot be told apart from a leak of each cat's situation mix"
    if null_mean > prior + 0.05:
        return "partly a leak: report the excess over the null mean"
    return "supported within scope: not an artifact of each cat's situation mix"


def reproduces(summary, known):
    return all(abs(summary[k] - v) <= TOLERANCE for k, v in known.items())


def run(folder, permutations=PERMUTATIONS):
    rows, _ = admit(folder)
    y = np.array([LABELS.index(r[1]) for r in rows])
    cat = np.array([r[3][0] for r in rows])
    _, home = np.unique([r[2] for r in rows], return_inverse=True)
    blocks = sorted({r[3] for r in rows})
    block = np.array([blocks.index(r[3]) for r in rows])
    sound = [read(Path(folder) / r[0]) for r in rows]
    frozen = [np.array([s[k] for s in sound]) for k in ("vocal", "handles")]
    centred = [remove_cat_means(x, cat) for x in frozen]  # uses no labels, so the same under every permutation

    # Step 1: reproduce the published scores before any permutation.
    summary, tables, _ = compare(*centred, y, home)
    if not reproduces(summary, KNOWN):
        raise ValueError("the published cat-mean-removed scores do not reproduce")
    arms = {"vocal_centred": centred[0], "handles_centred": centred[1]}
    observed = {k: float(macro_f1(t.sum(0))) for k, t in zip(arms, tables)}
    frozen_summary, frozen_tables, _ = compare(*frozen, y, home)
    control = reproduces(frozen_summary, FROZEN)
    if control:  # otherwise the plan drops check 3
        arms |= {"vocal_frozen": frozen[0], "handles_frozen": frozen[1]}
        observed |= {k: float(macro_f1(t.sum(0))) for k, t in zip(("vocal_frozen", "handles_frozen"), frozen_tables)}

    seeds = np.random.SeedSequence(SEED).spawn(permutations)
    scores, unchanged = permuted_scores(list(arms.values()), y, cat, block, home, seeds)
    null = dict(zip(arms, scores.T))
    out = {k: tail(null[k], observed[k]) for k in arms}
    out["vocal_minus_handles_centred"] = tail(null["vocal_centred"] - null["handles_centred"],
                                              observed["vocal_centred"] - observed["handles_centred"])
    if control:
        out["vocal_gain_from_removal"] = tail(null["vocal_centred"] - null["vocal_frozen"],
                                              observed["vocal_centred"] - observed["vocal_frozen"])
    moving = [c for c in np.unique(cat) if len(set(y[cat == c])) > 1]
    primary = out["vocal_centred"]
    return {
        "verdict": verdict(primary["p"], primary["null_mean"]),
        "prior_reference": PRIOR, "permutations": permutations, "seed": SEED,
        "counts": {"clips": len(y), "cats": len(np.unique(cat)), "homes": int(home.max() + 1), "blocks": len(blocks),
                   "cats_whose_labels_can_move": len(moving), "clips_whose_labels_can_move": int(np.isin(cat, moving).sum()),
                   "permutations_leaving_every_label_unchanged": int(unchanged)},
        "observed_home_bootstrap": {"each_cats_mean_removed": summary, "frozen_pipeline": frozen_summary},
        "control_reproduced": control, "within_cat_null": out}


if __name__ == "__main__":
    start = time.time()
    result = run(sys.argv[1])
    print(json.dumps(json.loads(json.dumps(result), parse_float=lambda x: round(float(x), 4)), indent=1))
    print(f"{time.time() - start:.0f} s", file=sys.stderr)
