"""Exploratory checks chosen after scoring the dog run (PR #87). They cannot change the verdict.

    python -m experiments.inat_dog_background_recorder_explore CACHE_DIR OUT_DIR

OUT_DIR is the private folder written by experiments.inat_dog_background_recorder. Prints aggregates only.

- X1: leave one recorder out: range of the primary estimate.
- X2: format-stratified null: block vectors shuffled only among blocks with the same set of codec and rate.
  In a stratum that holds one recorder only, format and recorder cannot be told apart; those are counted.
- X3: format alone: the swap test on one-hot codec-and-rate vectors instead of background features.
"""

import json
import sys
from collections import defaultdict
from pathlib import Path
from unittest import mock

from experiments import inat_background_recorder as harness
from experiments import inat_background_recorder_explore as explore
from experiments.inat_dog_background_recorder import SETTINGS

np = harness.np


def stratified(strata, rng):
    """Row 0 is the true order; the others shuffle blocks only within their stratum."""
    order = np.tile(np.arange(len(strata)), (harness.ORDERS, 1))
    for s in sorted(set(strata)):  # sorted: set order follows PYTHONHASHSEED (checker's finding 1)
        idx = np.array([i for i, t in enumerate(strata) if t == s])
        order[1:, idx] = rng.permuted(np.tile(idx, (harness.ORDERS - 1, 1)), axis=1)
    return order


def main(cache, out):
    records, metric, copies = explore.load(Path(cache), Path(out))
    kept = [r for r in records if r["id"] not in copies]
    W = harness.whitener(np.array([m["background"] for m in metric if m["background"] is not None]),
                         np.zeros(sum(m["background"] is not None for m in metric)))
    keys, v = harness.blocks(kept, "background", W)
    rows, rng = harness.matchings(keys), np.random.default_rng(harness.SEED)
    loo = []
    for o in sorted({o for o, _ in keys}):
        sub = [k for k in keys if k[0] != o]
        idx = [keys.index(k) for k in sub]
        loo.append(harness.swap_test(v[idx], harness.matchings(sub), np.arange(len(sub))[None], rng)["estimate"])
    fmt = defaultdict(set)
    for r in kept:
        if (r["observer"], r["day"]) in set(keys) and r["background"] is not None:
            fmt[r["observer"], r["day"]].add(r["fmt"])
    strata = [tuple(sorted(fmt[k])) for k in keys]
    alone = {s for s in strata if len({o for (o, _), t in zip(keys, strata) if t == s}) == 1}
    names = sorted({f for s in strata for f in s})
    onehot = np.array([[f in s for f in names] for s in strata], float) / np.array([len(s) for s in strata])[:, None]
    result = {
        "X1_leave_one_recorder_out": {"recorders": len(loo), "min": min(loo), "max": max(loo)},
        "X2_format_stratified_null": {"strata": len(set(strata)),
                                      "blocks_alone_in_their_stratum": sum(strata.count(s) == 1 for s in strata),
                                      "strata_with_one_recorder": len(alone),
                                      "blocks_in_one_recorder_strata": sum(s in alone for s in strata),
                                      **harness.public(harness.swap_test(v, rows, stratified(strata, rng), rng))},
        "X3_format_alone": harness.public(harness.swap_test(onehot, rows, harness.shuffles(len(keys), rng), rng)),
    }
    print(json.dumps(harness.tidy(result), indent=1))


if __name__ == "__main__":
    with mock.patch.multiple(harness, **SETTINGS):
        main(*sys.argv[1:3])
