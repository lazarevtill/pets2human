import unittest
import warnings

from experiments import h3_threshold_promise as h

np = h.np


def scorer(shift, silent=False):
    """No model: each clip has a fixed confidence that is calibrated on dogs in the fitting set
    and overconfident by `shift` on every other dog."""
    def score_arm(x, y, fit, val, test):
        heard = np.repeat(fit.reshape(-1, h.CLIPS).any(1), h.CLIPS)
        right = x[:, 1] < x[:, 0] - np.where(heard, 0, shift)
        return x[val, 0], right[val], x[test, 0] * (not silent), right[test]
    return score_arm


@unittest.skipIf(np is None, "needs experiments/dogspeak_requirements.txt")
class ThresholdPromiseTest(unittest.TestCase):
    def setUp(self):
        self.breed = np.repeat(np.arange(5), 12)
        self.sex = np.tile([0, 1], 30)
        self.x = np.random.default_rng(0).uniform(size=(60 * h.CLIPS, 2))

    def test_random_arm_holds_out_clips_and_dog_arm_whole_dogs_of_each_breed(self):
        breed, train = np.repeat(np.arange(3), 10), np.arange(30) % 5 != 0
        r, d = (m.reshape(30, h.CLIPS) for m in h.validation(train, breed, np.random.default_rng(0)))
        self.assertEqual(r.sum(1).tolist(), [4 if t else 0 for t in train])
        self.assertTrue((d.all(1) | ~d.any(1)).all())
        self.assertFalse(d[~train].any())
        self.assertEqual(np.bincount(breed[d[:, 0]]).tolist(), [2, 2, 2])

    def test_median_threshold_answers_half_and_promises_their_accuracy(self):
        cut, promise, forced, keep = h.answer(np.array([0.1, 0.2, 0.3, 0.4]),
                                              np.array([False, True, True, False]), np.array([0.3, 0.2]))
        self.assertAlmostEqual(cut, 0.25)
        self.assertEqual((promise, forced, keep.tolist()), (0.5, 0.5, [True, False]))

    def test_resamples_keep_dogs_per_breed(self):
        weights = h.dog_weights(self.breed, 50)
        for b in range(5):
            self.assertTrue((weights[:, self.breed == b].sum(1) == 12).all())

    def test_verdict_rule(self):
        self.assertEqual(h.verdict(0.05, (0.01, 0.09)), "supported within scope")
        self.assertEqual(h.verdict(0.049, (0.01, 0.09)), "inconclusive")
        self.assertEqual(h.verdict(0.06, (-0.01, 0.12)), "inconclusive")
        self.assertEqual(h.verdict(0.0, (-0.02, 0.029)), "contradicted")

    def test_planted_shift_on_unheard_dogs_is_missed_only_by_random_validation(self):
        planted = h.run(self.x, self.breed, self.sex, scorer(0.2), draws=2, boot=300)
        null = h.run(self.x, self.breed, self.sex, scorer(0.0), draws=2, boot=300)
        self.assertGreater(planted["primary_gap_random_minus_whole_dogs"]["mean"], 0.12)
        self.assertEqual(planted["verdict"], "supported within scope")
        self.assertLess(abs(planted["arms"]["whole_dogs"]["promise_gap"]["mean"]), 0.05)
        self.assertLess(abs(null["primary_gap_random_minus_whole_dogs"]["mean"]), 0.05)
        self.assertNotEqual(null["verdict"], "supported within scope")
        self.assertLess(planted["arms"]["random_clips"]["coverage_error"]["mean"], 0.1)

    def test_logistic_scorer_reports_top_probability_and_whether_its_class_is_right(self):
        y = np.repeat(np.arange(3), 40)
        x = np.random.default_rng(1).normal(size=(120, 2)) + np.c_[y * 4, -y * 4]
        fit = np.arange(120) % 4 != 0
        val_conf, val_right, test_conf, test_right = h.logistic(x, y, fit, ~fit, ~fit)
        self.assertTrue(((val_conf >= 1 / 3) & (val_conf <= 1)).all())
        self.assertTrue(val_right.all() and (val_conf == test_conf).all())
        x[~fit] = x[~fit][::-1]  # reversed held-out clips now sit with other classes
        self.assertLess(h.logistic(x, y, fit, ~fit, ~fit)[3].mean(), 0.5)

    def test_fold_that_answers_nothing_is_counted_not_scored(self):
        with warnings.catch_warnings():  # every selective accuracy is empty here, by design
            warnings.simplefilter("ignore", RuntimeWarning)
            out = h.run(self.x, self.breed, self.sex, scorer(0.0, silent=True), draws=1, boot=20)
        arm = out["arms"]["whole_dogs"]
        self.assertEqual(arm["folds_answering_no_test_clip"], h.FOLDS)
        self.assertEqual(arm["realized_coverage"]["mean"], 0.0)


if __name__ == "__main__":
    unittest.main()
