"""Synthetic checks of the S02 pant identity harness; no recordings are read."""

import unittest

from experiments import s02_pant_identity as study

np = study.np


@unittest.skipIf(np is None, "needs experiments/d01/requirements.txt")
class PantIdentity(unittest.TestCase):
    def test_background_is_the_nearest_clean_window(self):
        busy = [(1.0, 2.0), (3.0, 3.4)]
        free = study.clean_starts(busy, 10.0, 0.5)
        self.assertAlmostEqual(free.min(), 0.0)  # 0 to 0.5 s ends exactly 0.5 s before the first event
        self.assertFalse(((free < 2.5) & (free + 0.5 > 0.5)).any())
        self.assertAlmostEqual(free[free > 1].min(), 3.9)
        (vocal0, vocal1, start, length, human), = study.windows([(1.0, 2.0)], busy, [(1.9, 2.5)], 10.0)
        self.assertEqual((vocal0, vocal1, length, human), (1.0, 1.5, 0.5, False))
        self.assertAlmostEqual(start, 0.0)  # centre 0.25 s is nearer the onset than 4.15 s
        self.assertTrue(study.windows([(1.6, 2.0)], busy, [(1.9, 2.5)], 10.0)[0][4])

    def test_short_pants_drop_and_crowded_sessions_fall_back_to_0_3_s(self):
        busy = [(0.0, 1.0), (2.35, 4.0)]  # 1.0-2.35 s: room for 0.35 s once 0.5 s margins are kept
        kept = study.windows([(0.0, 0.15), (2.4, 3.0)], busy, [], 4.0)
        self.assertEqual(len(kept), 1)
        self.assertEqual(kept[0][3], 0.3)
        self.assertEqual(study.windows([(2.4, 3.0)], [(0.0, 4.0)], [], 4.0), [])

    def test_summary_has_25_finite_features_for_short_and_long_windows(self):
        rng = np.random.default_rng(1)
        for seconds in (0.2, 0.3, 0.5):
            x = rng.normal(0, 1000, int(seconds * study.RATE))
            self.assertEqual(study.summary(x).shape, (25,))
            self.assertTrue(np.isfinite(study.summary(x)).all())

    def test_a_profile_that_attracts_everything_scores_chance(self):
        z1 = np.array([[0.0], [0.0], [10.0], [10.0]])
        m, _ = study.tensor(z1, np.array([0, 0, 1, 1]), np.array([[1.0], [2.0], [3.0]]), np.array([0, 1, 1]), 2)
        self.assertEqual(study.pair_scores(m, np.array([[0, 1]]))[0, 0], 0.5)

    def synthetic(self, voice, place, dogs=10, seed=3):
        rng = np.random.default_rng(seed)
        dog = np.repeat(np.arange(dogs), 20)
        first = np.tile(np.r_[np.ones(8, bool), np.zeros(12, bool)], dogs)
        day = rng.normal(0, place, (dogs, 25))
        vocal = rng.normal(0, voice, (dogs, 25))[dog] + day[dog] + rng.normal(size=(len(dog), 25))
        background = day[dog] + rng.normal(size=(len(dog), 25))
        return study.evaluate({"vocal": vocal, "background": background}, dog, first,
                              rng.random(len(dog)) < .3, [k // 2 for k in range(dogs)], [0], draws=500)

    def test_a_planted_voice_is_found_and_background_alone_is_not(self):
        out = self.synthetic(voice=1.0, place=0.0)
        self.assertGreater(out["primary"]["vocal"]["pairwise_accuracy"], .9)
        self.assertLess(abs(out["primary"]["background"]["pairwise_accuracy"] - .5), .1)
        self.assertEqual(out["verdict"], "supported within scope (same day)")
        self.assertEqual(out["pair_groups"]["same_date"]["pairs"], 5)
        self.assertEqual(out["pair_groups"]["without_other_microphone_dog"]["pairs"], 36)
        self.assertGreater(out["naming_one_of_n_balanced_accuracy"]["vocal"], .5)
        self.assertGreater(out["vocal_no_human_overlap"]["pairwise_accuracy"], .9)

    def test_a_shared_dog_signature_in_both_arms_is_not_called_a_voice(self):
        out = self.synthetic(voice=0.0, place=1.0)
        self.assertGreater(out["primary"]["background"]["pairwise_accuracy"], .9)
        self.assertNotEqual(out["verdict"], "supported within scope (same day)")
        self.assertGreater(out["primary"]["delta"]["p_one_sided"], .05)

    def test_nothing_stable_is_near_chance(self):
        out = self.synthetic(voice=0.0, place=0.0)
        self.assertLess(abs(out["primary"]["vocal"]["pairwise_accuracy"] - .5), .1)
        self.assertGreater(out["primary"]["vocal"]["p_one_sided"], .05)

    def test_verdict_rule(self):
        self.assertEqual(study.verdict([.01, .2], .01, .6), "supported within scope (same day)")
        self.assertEqual(study.verdict([.01, .2], .01, .5), "recording-day confounding, not identity")
        self.assertEqual(study.verdict([.01, .2], .06, .9), "inconclusive")
        self.assertEqual(study.verdict([-.2, 0.0], .9, .9), "contradicted")
        self.assertEqual(study.verdict([-.2, .1], .5, .9), "inconclusive")


if __name__ == "__main__":
    unittest.main()
