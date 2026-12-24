import random
import unittest

from experiments import vocal_label_reliability as t


def study(vocal, other, statistic="kappa", species="dog"):
    make = lambda kind, x: [{"name": "x", "kind": kind, "statistic": statistic, "value": v} for v in x]
    return {"doi": "x", "species": species, "codes": make("vocal", vocal) + make("other", other)}


def world(shift, n=20, seed=0):
    rng = random.Random(seed)
    level = lambda: rng.uniform(0.6, 0.9)
    return [study([a + shift + rng.gauss(0, .05)], [a + rng.gauss(0, .05) for _ in range(6)]) for a in (level() for _ in range(n))]


class ReliabilityTest(unittest.TestCase):
    def test_finds_a_planted_difference_and_not_a_missing_one(self):
        self.assertEqual(t.score(world(-0.08))["verdict"], "calls agree less")
        self.assertEqual(t.score(world(0.08))["verdict"], "calls agree more")
        self.assertEqual(t.score(world(0))["verdict"], "inconclusive")
        self.assertEqual(t.score(world(-0.2, n=6))["verdict"], "too few studies")

    def test_by_hand(self):
        self.assertAlmostEqual(t.gap(study([0.8], [0.7, 0.8, 0.9, 0.9])), (1 + 0.5) / 4 - 0.5)
        self.assertIsNone(t.gap(study([0.8], [0.7, 0.8])))
        both = study([0.8], [0.1, 0.2, 0.3])
        both["codes"] += study([0.5], [0.6, 0.7, 0.8], "icc")["codes"]  # statistics are never mixed
        both["codes"].append({"name": "x", "kind": "mixed", "statistic": "icc", "value": 0.0})
        self.assertAlmostEqual(t.gap(both), 0)
        self.assertAlmostEqual(t.gap(both, "kappa"), 0.5)
        self.assertIsNone(t.gap(both, "percent"))

    def test_levels_use_one_value_per_study(self):
        s = [study([0.5, 0.7], [0.9]), study([0.8], [0.9])]
        self.assertAlmostEqual(t.levels(s, "vocal", "kappa")["median"], 0.7)


if __name__ == "__main__":
    unittest.main()
