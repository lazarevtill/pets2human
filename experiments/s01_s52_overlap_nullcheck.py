"""Written after scoring (2026-12-22 cleanup): the per-test null-validity check the frozen plan names,
which the scored harness replaced with a sum over tests. It does not enter the verdict.
Run record: research/runs/2026-12-22-s01-s52-overlap-screen.md

    python -I experiments/s01_s52_overlap_nullcheck.py S01_DIR S52_DIR

Replays the harness's seeded same-breed shuffles on the barkseq sequence. For k = 1 to 6, counts tests
where the Monte Carlo tail (shuffles with a run of at least k, over 1,000) exceeds the bound by more
than three standard errors, sqrt(bound * (1 - bound) / 1,000), and the count expected if the bound were
exact (binomial). Asserts that the summed shuffles reproduce the committed JSON. Aggregate counts only.
"""

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))  # run as a file under -I
from experiments import s01_s52_overlap as s  # noqa: E402
from scipy.stats import binom  # noqa: E402

RECORD = ROOT / "research/runs/2026-12-22-s01-s52-overlap-screen.json"


def main(s01_dir, s52_dir):
    dogs01, _ = s.load_s01(s01_dir)
    raw52, _ = s.load_s52(s52_dir)
    groups = {}
    for dog in sorted(dogs01, key=s.number):
        groups.setdefault(s.BREEDS.get(dogs01[dog][0]), []).append(dog)
    q, n = s.SEQUENCES.index("barkseq"), s.SHUFFLES
    hits, bounds, over, expected = ([0] * s.CHECK_K for _ in range(4))
    for e in sorted(raw52, key=s.number):  # same order and seeds as s.compare
        breed, b = raw52[e][0], s.to_units(raw52[e][1]["barkseq"])
        same = groups.get(breed, [])
        if not same:
            continue
        null = s.null_runs([dogs01[d][1] for d in same], b, s.np.random.default_rng([s.SEED, q, s.number(e)]), [])
        for i, d in enumerate(same):
            for k in range(1, s.CHECK_K + 1):
                tail, bound = int((null[:, i] >= k).sum()), min(1.0, math.exp(s.log_bound(dogs01[d][1], b, k)))
                hits[k - 1] += tail
                bounds[k - 1] += n * math.exp(s.log_bound(dogs01[d][1], b, k))
                limit = bound + 3 * math.sqrt(bound * (1 - bound) / n)
                over[k - 1] += tail / n > limit
                expected[k - 1] += float(binom.sf(math.floor(n * limit + 1e-9), n, bound))
    committed = json.loads(RECORD.read_text())["frozen_result"]["null_check_shuffles_reaching_k_observed_vs_bound"]
    for k in range(s.CHECK_K):  # same shuffles as the scored run
        assert [hits[k], round(bounds[k], 1)] == committed[str(k + 1)], (k + 1, hits[k], bounds[k])
    return {"k": list(range(1, s.CHECK_K + 1)), "tests": sum(len(groups.get(v[0], [])) for v in raw52.values()),
            "tests_with_tail_above_bound_plus_3se": over,
            "expected_if_bound_exact": [round(x, 1) for x in expected]}


if __name__ == "__main__":
    print(json.dumps(main(*map(Path, sys.argv[1:3])), indent=1))
