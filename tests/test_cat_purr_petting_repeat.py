import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import cat_purr_petting_repeat as t

t.DRAWS = 1000


class RepeatTest(unittest.TestCase):
    def test_verdicts(self):
        rng = np.random.default_rng(0)
        x = rng.normal(size=30)
        self.assertTrue(t.verdict(t.spearman(x, x + rng.normal(size=30))).startswith("between-cat link found"))
        self.assertTrue(t.verdict(t.spearman(x, -x + rng.normal(size=30))).startswith("no between-cat link"))
        hits = sum(t.verdict(t.spearman(rng.normal(size=30), rng.normal(size=30))).startswith("between-cat link found") for _ in range(40))
        self.assertLessEqual(hits, 4)

    def test_ranks_and_correlation_by_hand(self):
        np.testing.assert_allclose(t.ranks(np.array([5.0, 1, 5, 9])), [2.5, 1, 2.5, 4])
        self.assertAlmostEqual(t.correlation(t.ranks(np.array([1.0, 2, 3])), t.ranks(np.array([10.0, 30, 20]))), 0.5)
        self.assertTrue(np.isnan(t.correlation(np.ones(3), np.arange(3.0))))

    def test_a_shared_cause_can_be_taken_away(self):
        rng = np.random.default_rng(1)
        z = rng.normal(size=400)
        a, b = z + 0.5 * rng.normal(size=400), z + 0.5 * rng.normal(size=400)
        self.assertGreater(t.correlation(t.ranks(a), t.ranks(b)), 0.6)
        self.assertLess(abs(t.correlation(t.without(a, z), t.without(b, z))), 0.15)

    def test_within_cats_by_hand(self):
        calls = np.array([[4.0, 0], [1, 1], [0, 0]])
        touch = np.array([[0.6, 0.2], [0.1, 0.5], [0.3, 0.3]])
        r = t.within(calls, touch)  # cat 0: own 0.2; others -0.2 and 0, mean -0.1. cat 1: own 0; others 0 and 0
        self.assertEqual(r["cats"], 2)
        self.assertAlmostEqual(r["mean"], (0.3 + 0) / 2)

    def test_missing_or_negative_values_stop_the_run(self):
        for bad in ([1, float("nan")], [1, -1]):
            with self.assertRaises(SystemExit):
                t.numbers(bad)


if __name__ == "__main__":
    unittest.main()
