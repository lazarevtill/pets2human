"""Synthetic checks of the within-cat brushing/food test, plus a loop-based self-check:

    python -m tests.test_c01_within_cat_bf --replay WAV_DIR   # aggregate only
"""

import json
import sys
import unittest
from pathlib import Path

from experiments import c01_within_cat_bf as study

np = study.np
# (home, cat, situation, session) -> clips; two homes, three cats, invented codes
TOY = {("h1", "a", "B", "1"): 3, ("h1", "a", "F", "1"): 2, ("h1", "a", "B", "2"): 1, ("h1", "a", "F", "2"): 4,
       ("h1", "a", "F", "3"): 2, ("h1", "b", "B", "1"): 2, ("h1", "b", "F", "1"): 1, ("h1", "b", "B", "3"): 5,
       ("h2", "c", "B", "2"): 2, ("h2", "c", "F", "2"): 2, ("h2", "c", "F", "1"): 3, ("h2", "c", "I", "1"): 4}


def toy_rows():
    return [(f"x{h}{c}{s}{v}{k}", s, h, (c, s, v)) for (h, c, s, v), n in TOY.items() for k in range(n)]


def slow_accuracy(z, blocks, label):
    """Triplet accuracy written as loops from the plan's wording, for any block labels."""
    homes = {}
    for h, c in sorted({b[:2] for b in blocks}):
        mine = [k for k, b in enumerate(blocks) if b[:2] == (h, c)]
        scores = []
        for v in sorted({blocks[k][3] for k in mine}):
            here = [k for k in mine if blocks[k][3] == v]
            if sorted(label[k] for k in here) != ["B", "F"]:
                continue
            for a in (k for k in mine if blocks[k][3] != v):
                same = next(k for k in here if label[k] == label[a])
                other = next(k for k in here if label[k] != label[a])
                gap = z[a] @ z[same] - z[a] @ z[other]
                scores.append(.5 if abs(gap) < 1e-9 else float(gap > 0))
        if scores:
            homes.setdefault(h, []).append(np.mean(scores))
    return np.mean([np.mean(s) for s in homes.values()])


def slow_squares(z, blocks):
    """Square accuracy as loops: (a_B - a_F).(b_B - b_F) > 0 for two sessions with both situations."""
    homes = {}
    for h, c in sorted({b[:2] for b in blocks}):
        mine = {(b[2], b[3]): z[k] for k, b in enumerate(blocks) if b[:2] == (h, c)}
        both = sorted(v for s, v in mine if s == "B" and ("F", v) in mine)
        scores = []
        for i, u in enumerate(both):
            for v in both[i + 1:]:
                gap = (mine["B", u] - mine["F", u]) @ (mine["B", v] - mine["F", v])
                scores.append(.5 if abs(gap) < 1e-9 else float(gap > 0))
        if scores:
            homes.setdefault(h, []).append(np.mean(scores))
    return np.mean([np.mean(s) for s in homes.values()])


@unittest.skipIf(np is None, "numpy and scipy are not installed")
class WithinCat(unittest.TestCase):
    def test_design(self):
        blocks, pairs, triplets, squares = study.design(toy_rows())
        self.assertEqual(len(blocks), 11)  # isolation is not a block
        self.assertEqual(len(pairs), 4)  # a1, a2, b1, c2
        # a: pair 1 x {B2, F2, F3} + pair 2 x {B1, F1, F3}; b: pair 1 x {B3}; c: pair 2 x {F1}
        self.assertEqual(len(triplets), 8)
        self.assertEqual(len(squares), 1)
        n = study.counts(toy_rows(), blocks, pairs, triplets, squares)
        self.assertEqual((n["triplet_cats"], n["triplet_homes"], n["square_homes"]), (3, 2, 1))
        self.assertEqual(n["triplet_clips"], sum(v for k, v in TOY.items() if k[2] != "I"))

    def test_weights(self):
        blocks, _, triplets, _ = study.design(toy_rows())
        m = study.home_weights(triplets, blocks)
        np.testing.assert_allclose(m.sum(1), 1)
        a = [k for k, t in enumerate(triplets) if blocks[t[0]][1] == "a"]
        np.testing.assert_allclose(m[0, a], 1 / 6 / 2)  # six triplets, one of two cats

    def test_matches_loops_with_and_without_swaps(self):
        blocks, pairs, triplets, _ = study.design(toy_rows())
        rng = np.random.default_rng(1)
        z = study.centre(rng.normal(size=(len(blocks), 5)), study.block_cats(blocks))
        swaps = study.patterns(len(pairs), rng)
        self.assertEqual(len(swaps), 2 ** len(pairs))  # few pairs: every pattern enumerated
        self.assertFalse(swaps[0].any())
        is_b = np.array([b[2] == "B" for b in blocks])
        null = study.null_scores(study.hits(z, triplets, is_b), triplets,
                                 study.home_weights(triplets, blocks).mean(0), swaps)
        for row in range(len(swaps)):
            label = [b[2] for b in blocks]
            for p, (h, c, v) in enumerate(pairs):
                if swaps[row, p]:
                    for k, b in enumerate(blocks):
                        if b[:2] == (h, c) and b[3] == v:
                            label[k] = "F" if label[k] == "B" else "B"
            self.assertAlmostEqual(null[row], slow_accuracy(z, blocks, label))

    def test_squares_and_ties(self):
        blocks, pairs, _, squares = study.design(toy_rows())
        z = np.zeros((len(blocks), 3))
        self.assertTrue((study.hits(z, squares, np.ones(len(blocks), bool)) == .5).all())
        z[[b[2] == "B" for b in blocks]] = 1
        self.assertTrue((study.hits(study.centre(z, study.block_cats(blocks)), squares, None) == 1).all())
        z = np.random.default_rng(2).normal(size=(len(blocks), 4))
        m = study.home_weights(squares, blocks)
        self.assertAlmostEqual(m.mean(0) @ study.hits(z, squares, None), slow_squares(z, blocks))

    def test_jackknife_and_verdict(self):
        est, ci, spread = study.jackknife(np.array([.5, .6, .7, .8]), 0)
        self.assertAlmostEqual(est, .65)
        self.assertAlmostEqual(spread[0], .6)
        self.assertLess(ci[0], .5)
        good = {"meow": {"p": .01, "ci95": [.6, .9]}, "difference": {"p": .04, "ci95": [.1, .3]}}
        self.assertEqual(study.verdict(good), "supported within scope")
        weak = {"meow": {"p": .3, "ci95": [.3, .7]}, "difference": {"p": .4, "ci95": [-.2, .3]}}
        self.assertEqual(study.verdict(weak), "contradicted")
        wide = {"meow": {"p": .3, "ci95": [.3, .9]}, "difference": {"p": .01, "ci95": [-.2, .3]}}
        self.assertEqual(study.verdict(wide), "inconclusive")

    def test_simulation_separates_cue_from_none(self):
        blocks, pairs, triplets, _ = study.design(toy_rows() * 3)
        sizes = np.full(len(blocks), 3)
        none = study.simulate(blocks, sizes, triplets, len(pairs), ("", 0, 0, 0), 40, 200)
        strong = study.simulate(blocks, sizes, triplets, len(pairs), ("", 4, 0, 0), 40, 200)
        self.assertLess(abs(none["meow_accuracy_mean"] - .5), .1)
        self.assertGreater(strong["meow_accuracy_mean"], .9)


def replay(folder):
    """Self-check on the real clips: the scored accuracies from loops, reusing only the features."""
    rows, _ = study.admit(folder)
    blocks = study.design(rows)[0]
    clips = [study.read(Path(folder) / r[0]) for r in rows]
    label, out = [b[2] for b in blocks], {}
    for arm in ("vocal", "handles"):
        z = study.block_vectors(np.array([c[arm] for c in clips]), rows, blocks)
        out[arm] = {"triplets": round(float(slow_accuracy(z, blocks, label)), 5),
                    "squares": round(float(slow_squares(z, blocks)), 5)}
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["--replay"]:
        print(json.dumps(replay(Path(sys.argv[2]))))
    else:
        unittest.main()
