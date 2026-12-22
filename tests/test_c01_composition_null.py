import unittest
from unittest.mock import patch

try:
    import numpy as np

    from experiments import c01_composition_null as c
except ImportError:
    c = None


def synthetic(signal, rng):
    """4 homes x 2 cats; cat 0 of each home has one situation, cat 1 has all three in two sessions each."""
    y, cat, block, home = [], [], [], []
    for h in range(4):
        for k in range(2):
            for label in ([h % 3] if k == 0 else range(3)):
                for session in range(2):
                    n = 4 + session
                    y += [label] * n
                    cat += [f"c{h}{k}"] * n
                    block += [f"c{h}{k}{label}{session}"] * n
                    home += [h] * n
    y, cat, home = map(np.array, (y, cat, home))
    _, block = np.unique(block, return_inverse=True)
    offset = {c_: rng.normal(0, 5, 2) for c_ in np.unique(cat)}
    x = np.array([offset[c_] for c_ in cat]) + rng.normal(0, 1, (len(y), 2))
    x[:, 0] += signal * y
    return x, y, cat, block, home


@unittest.skipIf(c is None, "needs experiments/c01_requirements.txt")
class CompositionNullTest(unittest.TestCase):
    def test_moves_whole_blocks_inside_each_cat_only(self):
        x, y, cat, block, home = synthetic(0, np.random.default_rng(1))
        for seed in range(20):
            fake = c.shuffled_blocks(y, cat, block, np.random.default_rng(seed))
            for b in np.unique(block):
                self.assertEqual(len(set(fake[block == b])), 1)
            for c_ in np.unique(cat):
                blocks = np.unique(block[cat == c_])
                self.assertEqual(sorted(y[block == b][0] for b in blocks), sorted(fake[block == b][0] for b in blocks))
            self.assertTrue((fake[cat == "c00"] == y[cat == "c00"]).all())  # one situation: nothing moves

    def test_p_counts_ties_and_includes_the_observed(self):
        out = c.tail(np.array([0.1, 0.5, 0.5]), 0.5)
        self.assertAlmostEqual(out["p"], 3 / 4)
        self.assertAlmostEqual(out["excess_over_null_mean"], 0.5 - 1.1 / 3)

    def test_verdict_follows_the_frozen_table(self):
        self.assertTrue(c.verdict(0.06, 0.33).startswith("not supported"))
        self.assertTrue(c.verdict(0.06, 0.45).startswith("not supported"))
        self.assertTrue(c.verdict(0.01, 0.37).startswith("supported"))
        self.assertTrue(c.verdict(0.01, 0.25).startswith("supported"))
        self.assertTrue(c.verdict(0.01, 0.40).startswith("partly"))

    def test_null_rejects_within_cat_signal_not_noise_and_keeps_cat_only_labels(self):
        rng = np.random.default_rng(2)
        seeds = np.random.SeedSequence(5).spawn(19)
        x, y, cat, block, home = synthetic(3, rng)
        noise = rng.normal(0, 1, x.shape)
        arms = [c.remove_cat_means(a, cat) for a in (x, noise)]
        scores, unchanged = c.permuted_scores(arms, y, cat, block, home, seeds, processes=1)
        observed = [c.macro_f1(c.confusion(y, c.held_out(a, y, home), home).sum(0)) for a in arms]
        self.assertAlmostEqual(c.tail(scores[:, 0], observed[0])["p"], 1 / 20)
        self.assertGreater(c.tail(scores[:, 1], observed[1])["p"], 0.05)
        self.assertLess(unchanged, 19)
        # Labels fixed by cat alone: the null keeps every label, so it keeps the whole score.
        fixed = np.array([int(k[1]) % 3 for k in cat])
        scores, unchanged = c.permuted_scores([x], fixed, cat, block, home, seeds, processes=1)
        self.assertEqual(unchanged, 19)
        self.assertTrue((scores[:, 0] == c.macro_f1(c.confusion(fixed, c.held_out(x, fixed, home), home).sum(0))).all())

    def test_stops_before_any_permutation_when_scores_do_not_reproduce(self):
        rows = [("x.wav", "B", "home", ("cat", "B", "0"))]
        bad = ({**c.KNOWN, "vocal_macro_f1": c.KNOWN["vocal_macro_f1"] + 0.0011}, [], None)
        with (patch.object(c, "admit", return_value=(rows, 0)),
              patch.object(c, "read", return_value={"vocal": [1.0], "handles": [1.0]}),
              patch.object(c, "compare", return_value=bad),
              patch.object(c, "permuted_scores") as null):
            with self.assertRaisesRegex(ValueError, "do not reproduce"):
                c.run("unused")
            null.assert_not_called()
        self.assertTrue(c.reproduces({**c.KNOWN, "vocal_macro_f1": c.KNOWN["vocal_macro_f1"] + 0.0009}, c.KNOWN))


if __name__ == "__main__":
    unittest.main()
