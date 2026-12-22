"""Exploratory, written after scoring: how long a shared ordered stretch would the screen have flagged?
Run record: research/runs/2026-12-22-s01-s52-overlap-screen.md

    python -I experiments/s01_s52_overlap_reach.py S01_DIR S52_DIR

For each same-breed pair on the compared CATVD sequence, the shortest run (at least 10) whose bound gives
family-wise p < 0.001. Aggregate counts only.
"""

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # run as a file under -I
from experiments import s01_s52_overlap as s  # noqa: E402


def reach(a, b, tests):
    """Shortest flaggable run for one pair, or None when the shorter sequence is too short."""
    for k in range(s.LONG, min(len(a), len(b)) + 1):
        if s.log_bound(a, b, k) + math.log(tests) < math.log(0.001):
            return k
    return None


def main(s01_dir, s52_dir):
    dogs01, _ = s.load_s01(s01_dir)
    raw52, _ = s.load_s52(s52_dir)
    pairs = [(a, s.to_units(seqs["barkseq"])) for breed, seqs in raw52.values()
             for b01, a in dogs01.values() if s.BREEDS[b01] == breed]
    found = [reach(a, b, len(pairs)) for a, b in pairs]
    k = sorted(x for x in found if x is not None)
    return {"pairs": len(pairs), "pairs_too_short_to_flag": len(pairs) - len(k),
            "pairs_with_a_sequence_under_10": sum(min(len(a), len(b)) < s.LONG for a, b in pairs),
            "flaggable_run_min_median_p90_max": [k[0], k[len(k) // 2], k[int(len(k) * 0.9)], k[-1]],
            "pairs_flaggable_at_10": sum(x == s.LONG for x in k)}


if __name__ == "__main__":
    print(json.dumps(main(*map(Path, sys.argv[1:3])), indent=1))
