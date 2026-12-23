import unittest
from functools import partial
from unittest.mock import patch
from itertools import combinations

try:
    import numpy as np
    import scipy  # noqa: F401  (after_check)

    from experiments import growl_stranger_sex as g
    from experiments.growl_sex_label_audit import HEADER
except ImportError:
    g = None


def rows_for(dogs):
    """dogs: list of (group, [(test, stranger sex, size, dF), ...]) -> acoust rows with a footer."""
    rows = [list(HEADER)]
    for n, (group, growls) in enumerate(dogs):
        for t, sex, size, df in growls:
            rows.append(["f.wav", 100.0 + df / 10, df, 1.0, f"d{n}", 10.0, group, t, size, sex, 1.0])
    rows.append([None, None, None, None, None, None, None, 106.0])  # footer total, dropped
    return rows


def synthetic(theta, delta, n_mf=11, n_wf=12, seed=0):
    """Mixed dogs: dF toward the man is theta Hz above the woman; test 2 adds delta. Plus a same-sex group."""
    rng = np.random.default_rng(seed)
    dogs = []
    for i in range(n_mf + n_wf):
        base, man_first = rng.normal(1100, 300), i < n_mf
        growls = []
        for t in (1.0, 2.0):
            man = (t == 1.0) == man_first
            for _ in range(2):
                growls.append((t, 1.0 if man else 2.0, 1.0, base + (theta if man else 0) + (delta if t == 2 else 0) + rng.normal(0, 5)))
        dogs.append(("g", growls))
    for i in range(10):
        base = rng.normal(1100, 300)
        dogs.append(("m", [(t, 1.0, 1.0 if (t == 1.0) == (i < 5) else 2.0, base + (delta if t == 2 else 0)) for t in (1.0, 2.0)]))
    return dogs


@unittest.skipIf(g is None, "needs experiments/growl_stranger_sex_requirements.txt")
class CrossoverTest(unittest.TestCase):
    def test_order_effect_cancels(self):
        e = np.array([-10 + 50] * 3 + [10 + 50] * 4, float)  # man-first: e = woman − man + delta
        first = np.array([True] * 3 + [False] * 4)
        self.assertAlmostEqual(g.crossover(e, first), 10.0)

    def test_exact_p_matches_brute_force(self):
        e, first = np.array([3.0, -1.0, 4.0, 1.5, -5.0, 9.0]), np.array([1, 1, 1, 0, 0, 0], bool)
        obs = abs(g.crossover(e, first))
        brute = []
        for s in combinations(range(6), 3):
            lab = np.zeros(6, bool)
            lab[list(s)] = True
            brute.append(abs(g.crossover(e, lab)) >= obs - 1e-9)
        p, n = g.exact_p(e, first)
        self.assertEqual(n, 20)
        self.assertAlmostEqual(p, np.mean(brute))

    def test_holm(self):
        self.assertEqual(g.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])


@unittest.skipIf(g is None, "needs experiments/growl_stranger_sex_requirements.txt")
class AnalyseTest(unittest.TestCase):
    def setUp(self):
        # The fixtures test planted effects and order cancellation. Use smaller
        # Monte Carlo runs here only. The exact assignment test stays exhaustive.
        for name, draws in (("bootstrap", 500), ("perm_p", 2000), ("signflip_p", 2000)):
            sample = partial(getattr(g, name), draws=draws)
            self.enterContext(patch.object(g, name, sample))

    def run_on(self, theta, delta):
        dogs = synthetic(theta, delta)
        return g.analyse(g.load(rows_for(dogs), growls=sum(len(x[1]) for x in dogs), dogs=len(dogs)))

    def test_planted_shift_found_despite_order_effect(self):
        res = self.run_on(theta=-80, delta=200)
        a = res["primary_and_secondary"]["dF"]
        self.assertAlmostEqual(a["estimate"], -80, delta=5)
        self.assertEqual(res["verdict"], "supported")
        self.assertAlmostEqual(res["controls"]["dF"]["1_order_mixed"]["estimate"], 200, delta=5)
        self.assertAlmostEqual(res["controls"]["dF"]["1_order_same_sex"]["mean_test2_minus_test1"], 200, delta=1e-6)

    def test_order_effect_alone_is_not_a_stranger_effect(self):
        res = self.run_on(theta=0, delta=200)
        a = res["primary_and_secondary"]["dF"]
        self.assertLess(abs(a["estimate"]), 5)
        self.assertNotEqual(res["verdict"], "supported")
        self.assertGreater(a["p_exact"], 0.05)

    def test_explore_order_shift_by_group(self):
        dogs = synthetic(theta=-80, delta=200)
        out = g.explore(g.load(rows_for(dogs), growls=sum(len(x[1]) for x in dogs), dogs=len(dogs)))
        self.assertAlmostEqual(out["mixed"]["order_shift_dF"], 200, delta=5)
        self.assertAlmostEqual(out["m"]["order_shift_dF"], 200, delta=1e-6)
        self.assertAlmostEqual(out["mixed_minus_same_sex"]["estimate"], 0, delta=5)

    def test_after_check_robust_shift_and_reach(self):
        dogs = synthetic(theta=-80, delta=200)
        out = g.after_check(g.load(rows_for(dogs), growls=sum(len(x[1]) for x in dogs), dogs=len(dogs)))["dF"]
        self.assertAlmostEqual(out["robust_location"]["strata_median"], -80, delta=5)
        self.assertEqual(out["robust_location"]["dogs_positive"], 12)  # raw d keeps the order effect: woman-first d = θ + δ > 0
        self.assertTrue(out["falsifier_reach"]["contradicted_reachable"])  # growl noise 5 Hz, margin about 60 Hz
        self.assertLess(out["falsifier_reach"]["dogs_factor_needed"], 1)

    def test_stops_on_bad_pairing(self):
        dogs = [("g", [(1.0, 1.0, 1.0, 1000.0), (2.0, 1.0, 1.0, 1000.0)])]
        with self.assertRaises(ValueError):
            g.load(rows_for(dogs), growls=2, dogs=1)

    def test_stops_on_wrong_counts(self):
        with self.assertRaises(ValueError):
            g.load(rows_for(synthetic(0, 0)))


if __name__ == "__main__":
    unittest.main()
