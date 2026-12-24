"""Exploratory, written after the score and after the independent check of #120: does it matter when a unit comes in
its sentence? Names are shuffled among the occurrences of each sentence, so every unit keeps its sentences and loses
its place in them. This says nothing about which unit it is. Picks stay fixed.

    python experiments/lexical_noise_units_explore.py DIR OUT.json
"""

import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import lexical_noise_units as t  # noqa: E402

SHUFFLES = 20


def shuffle_names(d, rng):
    """The same occurrences, times and sentences; unit names permuted inside each sentence."""
    home = np.argsort(d["occ_sent"], kind="stable")
    mixed = np.lexsort((rng.random(len(home)), d["occ_sent"]))
    word = d["occ_word"].copy()
    word[home] = d["occ_word"][mixed]
    return {**d, "occ_word": word}


def main(folder, out):
    d, pairs = t.load(folder)
    u, _ = t.units(d)
    w = t.weights(len(d["keys"]), 2000)
    rng = np.random.default_rng(t.SEED + 2)
    mixed = [shuffle_names(d, rng) for _ in range(SHUFFLES)]
    r = {"label": "exploratory, after the score and the check", "shuffles": SHUFFLES}
    for k in ("dog", "noise"):
        chosen = t.picks(d, pairs, u[k], t.SEED)
        real = t.cells(d, pairs, chosen, t.SEED)
        fake = [t.cells(m, pairs, chosen, t.SEED) for m in mixed]
        rest = t.link(real) - np.mean([t.link(f) for f in fake])
        boot = t.link(real, w) - np.mean([t.link(f, w) for f in fake], axis=0)
        r[k] = {"link": float(t.link(real)), "names shuffled inside sentences": float(np.mean([t.link(f) for f in fake])),
                "left to the place in the sentence": float(rest), "ci95": [float(q) for q in np.percentile(boot, [2.5, 97.5])]}
    Path(out).write_text(json.dumps(r, indent=1) + "\n")
    print(json.dumps(r, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
