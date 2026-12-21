import unittest

try:
    import numpy as np

    from experiments import c01_cat_mean_removed as c
except ImportError:
    c = None


@unittest.skipIf(c is None, "needs experiments/c01_requirements.txt")
class CatMeanRemovedTest(unittest.TestCase):
    def test_removes_each_cats_mean_and_nothing_else(self):
        x, cat = np.array([[1.0, 5], [3, 5], [10, 0]]), np.array(["a", "a", "b"])
        self.assertEqual(c.remove_cat_means(x, cat).tolist(), [[-1, 0], [1, 0], [0, 0]])
        self.assertEqual(x[0, 0], 1)

    def test_jackknife_equals_the_plain_spread_without_refitting(self):
        d = np.random.default_rng(1).normal(0, 0.3, 11)
        without = [np.delete(d, i).mean() for i in range(11)]
        self.assertAlmostEqual(c.jackknife_spread(without), d.std(ddof=1))

    def test_spread_comparison_sees_a_large_difference_only(self):
        rng = np.random.default_rng(2)
        shared, own = rng.normal(0, 1, 200), rng.normal(0, 1, 200)
        self.assertLess(c.same_spread(shared, 0.5 * shared + 0.1 * own)["p"], 0.001)
        found = [c.same_spread(*rng.normal(0, 1, (2, 11)))["p"] < 0.05 for _ in range(2000)]
        self.assertAlmostEqual(np.mean(found), 0.05, delta=0.02)

    def test_counts_and_verdict_come_from_held_out_homes(self):
        rng = np.random.default_rng(3)
        y, home = np.tile([0, 1, 2], 40), np.repeat(np.arange(8), 15)
        signal, noise = np.eye(3)[y] * 6 + rng.normal(0, 1, (120, 3)), rng.normal(0, 1, (120, 3))
        d, out = c.version(signal, noise, y, home)
        self.assertGreater(d.min(), 0.2)
        self.assertEqual(sum(sum(h["support"].values()) for h in out["households"]), 120)
        self.assertGreater(out["pooled"]["vocal_macro_f1"], 0.95)
        self.assertEqual(c.verdict([12, 34], c.CANDIDATE), "supported")
        self.assertEqual(c.verdict([35, 90], c.CANDIDATE), "contradicted")
        self.assertEqual(c.verdict([12, 35], c.CANDIDATE), "inconclusive")


if __name__ == "__main__":
    unittest.main()
