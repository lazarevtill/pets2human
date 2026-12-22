"""Synthetic checks only; no animal recordings are used."""

import unittest

try:
    import numpy as np

    from experiments import h3_unseen_breed as h
    if h.np is None:
        h = None
except ImportError:
    h = None


def synthetic(centres, dogs=10, spread=1.0, seed=0):
    """Five breeds of `dogs` dogs (half per sex), 20 clips each, around per-breed centres."""
    rng = np.random.default_rng(seed)
    breed = np.repeat(np.arange(len(centres)), dogs)
    sex = np.tile(np.arange(dogs) % 2, len(centres))
    dog_mean = np.asarray(centres, float)[breed] + rng.normal(0, 0.3, (len(breed), len(centres[0])))
    x = np.repeat(dog_mean, h.CLIPS, axis=0) + rng.normal(0, spread, (len(breed) * h.CLIPS, len(centres[0])))
    return x, breed, sex


@unittest.skipIf(h is None, "needs experiments/dogspeak_requirements.txt")
class UnseenBreedTest(unittest.TestCase):
    names = ["a", "b", "c", "d", "e"]

    def test_weighted_pooled_auc_counts_pairs_within_each_model(self):
        groups = [h.pairs(np.array([0]), np.array([1, 2]), np.array([0.5]), np.array([0.2, 0.5])),
                  h.pairs(np.array([3]), np.array([1]), np.array([0.1]), np.array([0.4]))]
        self.assertAlmostEqual(h.pooled_auc(groups, np.ones((1, 4)))[0], (1 + 0.5 + 0) / 3)
        # dog 1 drawn twice, dog 2 never: pairs 0-1 (x2) and 3-1 (x2)
        self.assertAlmostEqual(h.pooled_auc(groups, np.array([[1.0, 2, 0, 1]]))[0], 2 / 4)

    def test_verdict_follows_the_frozen_rule(self):
        self.assertEqual(h.verdict([0.62, 0.8], [0.4, 0.6]), "supported within scope")
        self.assertEqual(h.verdict([0.4, 0.59], [0.4, 0.6]), "contradicted")
        self.assertEqual(h.verdict([0.55, 0.7], [0.4, 0.6]), "inconclusive")
        self.assertEqual(h.verdict([0.62, 0.8], [0.51, 0.6]), "invalid")

    def test_a_breed_between_the_others_is_flagged_and_the_control_is_not(self):
        # breed 2 sits between four well separated breeds, so a model without it is unsure there
        centres = [[4, 4], [4, -4], [0, 0], [-4, 4], [-4, -4]]
        out = h.run(*synthetic(centres), self.names, boot=200)
        self.assertGreater(out["per_round"]["c"]["auroc"], 0.9)
        self.assertGreater(out["per_round"]["c"]["ci95"][0], 0.6)
        self.assertTrue(out["pseudo_novel_control"]["contains_0_5"])
        self.assertEqual((out["models"], out["fits"]), (25, 50))
        rejected = out["rejection_at_50pct_validation_coverage"]
        self.assertAlmostEqual(rejected["validation_coverage_mean"], 0.5, delta=0.02)

    def test_identical_breeds_give_no_separation(self):
        out = h.run(*synthetic([[0, 0]] * 5, seed=1), self.names, boot=200)
        self.assertLess(abs(out["primary_novelty_auroc"]["auroc"] - 0.5), 0.15)
        self.assertLess(abs(out["breed_difficulty_novel_minus_trained"]["mean"]), 0.05)
        self.assertNotEqual(out["verdict"], "supported within scope")


if __name__ == "__main__":
    unittest.main()
