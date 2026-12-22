import unittest
from unittest import mock

from experiments import t6_refit_bootstrap as t

np = t.np


def synthetic(dogs_per_breed=6, seed=0):
    """Five breeds; each dog has its own strong offset, so a random split can memorize dogs."""
    rng = np.random.default_rng(seed)
    breed = np.repeat(np.arange(5), dogs_per_breed)
    sex = np.tile([0, 1], len(breed) // 2)
    dog = rng.normal(0, 2, (len(breed), 41)) + breed[:, None] * 0.3
    x = np.repeat(dog, t.CLIPS, 0) + rng.normal(0, 0.5, (len(breed) * t.CLIPS, 41))
    return x, breed, sex


@unittest.skipIf(np is None, "needs experiments/dogspeak_requirements.txt")
class RefitBootstrapTest(unittest.TestCase):
    def test_verdict_boundaries(self):
        self.assertEqual(t.verdict([[1.25, 1.0, 0.8], [1.1, 1.2, 1.25]]), "standard adequate")
        self.assertEqual(t.verdict([[1.0, 1.0, 1.0], [1.5, 1.6, 1.0]]), "understates")
        self.assertEqual(t.verdict([[1.5, 1.0, 1.0], [1.3, 1.0, 1.0]]), "inconclusive")
        self.assertEqual(t.verdict([[1.26, 1.0, 1.0], [1.0, 1.0, 1.0]]), "inconclusive")

    def test_copies_share_folds_and_stay_in_their_breed(self):
        label, other = np.repeat(np.arange(5), 8), np.tile([0, 1], 20)
        for seed in range(30):
            pick, held, dealt = t.draw(label, other, np.random.default_rng(seed))
            np.testing.assert_array_equal(np.bincount(label[pick]), np.bincount(label))
            for dog in np.unique(pick):
                self.assertEqual(len(set(held[pick == dog])), 1)
                self.assertTrue((dealt[pick == dog] == dealt[pick == dog][0]).all())
            self.assertTrue((np.sort(dealt, 1) == np.repeat(np.arange(5), 4)).all())
            for f in range(5):
                self.assertEqual(len(np.unique(label[pick][held != f])), 5)

    def test_fixed_interval_is_zero_when_dogs_within_a_breed_agree(self):
        label = np.repeat(np.arange(3), 4)
        counts = np.zeros((2, 12, 3, 3), int)
        counts[:, np.arange(12), label, label] = 6
        counts[1, np.arange(12), label, (label + 1) % 3] = 4
        held, gap = t.fixed(counts, label, 200)
        self.assertEqual((np.ptp(held), np.ptp(gap)), (0, 0))
        self.assertAlmostEqual(gap[0], 1 - held[0])

    def test_refit_without_duplicates_reproduces_the_stored_arms(self):
        x, breed, sex = synthetic()
        rng = np.random.default_rng(t.SEED)
        held = t.dog_folds(breed * 2 + sex, rng)
        dealt = t.random_folds(len(breed), rng).reshape(-1, t.CLIPS)
        f1 = t.macro_f1(t.arms(x, breed, sex, [t.SEED])[0].sum(1))
        with mock.patch.object(t, "draw", return_value=(np.arange(len(breed)), held, dealt)):
            out, gap = t.refit(x, breed, sex, None)
        self.assertAlmostEqual(out, f1[1])
        self.assertAlmostEqual(gap, f1[0] - f1[1])

    def test_report_runs_end_to_end_on_synthetic_dogs(self):
        x, breed, sex = synthetic()
        found = t.report(x, breed, sex, workers=1, fixed_resamples=50, refit_resamples=4)
        self.assertIn(found["verdict"], ("standard adequate", "understates", "inconclusive"))
        self.assertEqual([len(v) for v in found["width_ratios"].values()], [3, 3])
        self.assertGreater(found["fixed_seed_20261221"]["gap"], 0.1)  # memorized dogs help only the random split
        self.assertEqual(sorted(found["refit"]), [str(s) for s in t.REFIT_SEEDS])


if __name__ == "__main__":
    unittest.main()
