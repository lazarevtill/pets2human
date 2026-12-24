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

    def test_constant_or_few_values_give_no_result(self):
        for x, y in ((np.ones(20), np.arange(20.0)), (np.arange(5.0), np.arange(5.0))):
            r = t.spearman(x, y)
            self.assertEqual((r["rho"], r["p"]), (None, None))
            self.assertEqual(t.verdict(r), "insufficient")
        self.assertIsNone(t.within(np.ones((4, 4)), np.arange(16.0).reshape(4, 4))["mean"])

    def test_within_cats_finds_a_link_and_not_a_shared_course(self):
        rng = np.random.default_rng(2)
        own, course = rng.uniform(size=(40, 4)), np.array([0.0, 0, 0, 1])
        linked = t.within(rng.poisson(10 * own), own / 2)
        self.assertGreater(linked["ci"][0], 0)
        self.assertLess(linked["p"], 0.01)
        shared = [t.within(rng.poisson(3 + 9 * course, (40, 4)), (rng.uniform(size=(40, 4)) + course) / 3)["mean"] for _ in range(10)]
        self.assertLess(abs(np.mean(shared)), 0.01)

    def test_missing_odd_or_negative_values_stop_the_run(self):
        for bad in ([1, float("nan")], [1, -1], [1, None], [1, "x"]):
            with self.assertRaises(SystemExit):
                t.numbers(bad)
        with self.assertRaises(SystemExit):  # one of the four cells is missing
            t.cells4([1, 1, 1], [1, 1, 2], ["O", "S", "O"], [1.0, 2, 3])
        got = t.cells4([2, 2, 2, 2], [2, 1, 1, 2], ["O", "S", "O", "S"], [1.0, 2, 3, 4])
        np.testing.assert_array_equal(got, [[3, 2, 1, 4]])

    def test_only_the_asked_column_is_read(self):
        class Sheet:  # stands in for a worksheet and notes what is asked of it
            asked = []

            def iter_rows(self, min_row, min_col, max_col, values_only):
                self.asked.append((min_col, max_col))
                return iter([("CAT_PURRED_S",), (3,), (4,)])

        s = Sheet()
        self.assertEqual(t.column(s, 46, "CAT_PURRED_S"), [3, 4])
        self.assertEqual(s.asked, [(46, 46)])
        with self.assertRaises(SystemExit):
            t.column(s, 45, "GENTLE_PETTING_S")


if __name__ == "__main__":
    unittest.main()
