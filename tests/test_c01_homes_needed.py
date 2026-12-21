import unittest

try:
    import numpy as np

    from experiments import c01_homes_needed as c
except ImportError:
    c = None


@unittest.skipIf(c is None, "needs experiments/c01_requirements.txt")
class HomesNeededTest(unittest.TestCase):
    def test_matches_textbook_sample_sizes(self):
        # One-sample t test, two-sided 5%, 80% power: Cohen's d of 0.5 needs 34 and 0.8 needs 15.
        self.assertEqual(c.homes_needed(0.5, 1), 34)
        self.assertEqual(c.homes_needed(0.8, 1), 15)

    def test_smallest_effect_is_the_inverse(self):
        self.assertAlmostEqual(c.power(16, c.smallest_effect(16, 0.2), 0.2), 0.8, places=6)

    def test_spread_interval_covers_the_truth(self):
        rng = np.random.default_rng(1)
        hits = [low < 0.2 < high for low, high in (
            c.spread_interval(rng.normal(0, 0.2, 11).std(ddof=1), 11) for _ in range(4000))]
        self.assertAlmostEqual(np.mean(hits), 0.95, delta=0.012)

    def test_simulated_power_agrees_with_the_formula(self):
        d = np.random.default_rng(2).normal(0, 0.2, 5000)
        self.assertAlmostEqual(c.resampled_power(d, 34, 0.1), c.power(34, 0.1, d.std(ddof=1)), delta=0.01)

    def test_verdict_boundaries(self):
        self.assertEqual([c.verdict(i) for i in ([17, 90], [5, 16], [16, 17])],
                         ["contradicted", "supported", "inconclusive"])

    def test_unlimited_clips_removes_chance_differences_only(self):
        rng = np.random.default_rng(3)
        homes = [{"support": {"B": 30}, "vocal_correct": int(rng.binomial(30, 0.4)),
                  "handles_correct": int(rng.binomial(30, 0.4))} for _ in range(3000)]
        found = c.report(homes)
        self.assertGreater(found["primary"]["spread"], 0.11)
        self.assertLess(found["unlimited_clips_per_home"]["spread"], 0.04)


if __name__ == "__main__":
    unittest.main()
