import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import cat_vocal_rater_agreement as t


class RaterAgreementTest(unittest.TestCase):
    def test_kappa_matches_the_published_example(self):
        # Fleiss (1971) worked example as given on Wikipedia: 10 subjects, 14 raters, kappa 0.210
        n = np.array([[0, 0, 0, 0, 14], [0, 2, 6, 4, 2], [0, 0, 3, 5, 6], [0, 3, 9, 2, 0], [2, 2, 8, 1, 1],
                      [7, 7, 0, 0, 0], [3, 2, 6, 3, 0], [2, 5, 3, 2, 2], [6, 5, 2, 1, 0], [0, 2, 2, 3, 7]])
        self.assertAlmostEqual(t.kappa(n), 0.210, places=3)

    def test_perfect_and_random_raters(self):
        rng = np.random.default_rng(0)
        same = np.repeat(rng.integers(0, 3, (400, 1)), 3, 1).astype(float)
        self.assertAlmostEqual(t.kappa(t.table(same, range(3))), 1)
        self.assertLess(abs(t.kappa(t.table(rng.integers(0, 3, (4000, 3)).astype(float), range(3)))), 0.03)

    def test_unscored_rows_are_left_out(self):
        r = np.array([[1, 1, 1], [0, 0, np.nan], [0, 0, 0], [0, 1, 1]], float)
        self.assertAlmostEqual(t.kappa(t.table(r, range(2))), t.kappa(t.table(r[[0, 2, 3]], range(2))))

    def test_noted_again(self):
        n = t.table(np.array([[1, 1, 1], [1, 0, 0], [1, 1, 0], [0, 0, 0]], float), range(2))
        self.assertAlmostEqual(t.again(n, 1), (3 * 2 + 0 + 2) / (2 * 6))

    def test_weights_equal_repeated_rows(self):
        rng = np.random.default_rng(1)
        n = t.table(rng.integers(0, 3, (30, 3)).astype(float), range(3))
        w = rng.integers(0, 4, (5, 30))
        for stat, a in ((t.kappa, ()), (t.again, (1,))):
            slow = [stat(np.repeat(n, k, 0), *a) for k in w]
            np.testing.assert_allclose(t.weighted(stat, n, w, *a), slow)

    def test_verdict_and_merge(self):
        self.assertEqual([t.verdict(.6, .9)[:9], t.verdict(.3, .59)[:9], t.verdict(.5, .7)[:9]],
                         ["supported", "contradic", "inconclus"])
        np.testing.assert_array_equal(t.merge(np.array([[0, 1, 2], [3, np.nan, 0]])), [[0, 1, 2], [2, np.nan, 0]])


if __name__ == "__main__":
    unittest.main()
