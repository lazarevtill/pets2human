import unittest

from experiments import t6_size_matched as t


class VerdictTest(unittest.TestCase):
    def test_frozen_rule(self):
        self.assertEqual(t.verdict([0.56, 0.9], 0.01, [0.4, 0.9]), "size-only contradicted")
        self.assertEqual(t.verdict([0.56, 0.9], 0.06, [0.7, 0.9]), "inconclusive")
        self.assertEqual(t.verdict([0.30, 0.59], 0.5, [0.61, 0.9]), "consistent with size-only")
        self.assertEqual(t.verdict([0.30, 0.59], 0.5, [0.60, 0.9]), "inconclusive")
        self.assertEqual(t.verdict([0.30, 0.60], 0.5, [0.70, 0.9]), "inconclusive")
        self.assertEqual(t.verdict([0.51, 0.58], 0.5, [0.70, 0.9]), "inconclusive")


class Pool:
    """In-process stand-in for multiprocessing.Pool."""
    def starmap(self, f, tasks):
        return [f(*a) for a in tasks]

    def map(self, f, tasks, chunk=None):
        return [f(a) for a in tasks]


@unittest.skipIf(t.np is None, "needs experiments/dogspeak_requirements.txt")
class PairTest(unittest.TestCase):
    np = t.np

    def test_subsample_matches_the_planned_sex_split_and_repeats(self):
        counts = {"chihuahua": (9, 11), "german shepherd": (9, 17), "husky": (16, 8), "pitbull": (13, 12)}
        breed = self.np.array([b for b, n in counts.items() for s in (0, 1) for _ in range(n[s])])
        sex = self.np.array([s for n in counts.values() for s in (0, 1) for _ in range(n[s])])
        keep = t.subsample(breed, sex, self.np.random.default_rng(t.SEED))
        found = {b: tuple(int(((breed[keep] == b) & (sex[keep] == s)).sum()) for s in (0, 1)) for b in counts}
        self.assertEqual(found, {"chihuahua": (9, 11), "german shepherd": (9, 11), "husky": (12, 8),
                                 "pitbull": (10, 10)})
        self.assertTrue((keep == t.subsample(breed, sex, self.np.random.default_rng(t.SEED))).all())
        with self.assertRaisesRegex(ValueError, "too few"):
            t.subsample(breed[:30], sex[:30], self.np.random.default_rng(0))

    def test_wins_counts_ties_and_resamples_keep_a_perfect_split(self):
        label = self.np.array([0, 0, 1, 1])
        table = t.wins(self.np.array([0.1, 0.5, 0.5, 0.9]), label)
        self.assertEqual(table.mean(), 0.875)
        boot = t.resampled(label, t.wins(self.np.array([0.1, 0.2, 0.8, 0.9]), label), self.np.random.default_rng(0))
        self.assertEqual((boot.min(), boot.max()), (1.0, 1.0))

    def test_planted_breed_separates_and_noise_does_not(self):
        rng = self.np.random.default_rng(1)
        label, sex = self.np.repeat([0, 1], 20), self.np.tile([0, 1], 20)
        noise = rng.normal(size=(40 * t.CLIPS, 4))
        found, _ = t.pair(Pool(), noise + self.np.repeat(label, t.CLIPS)[:, None], label, sex, rng, 19)
        self.assertGreater(found["dog_auc"], 0.95)
        self.assertEqual(found["p"], 0.05)
        self.assertLess(found["shuffled_mean"], 0.7)
        found, _ = t.pair(Pool(), noise, label, sex, rng, 0)
        self.assertLess(found["ci95"][0], 0.5)
        self.assertGreater(found["ci95"][1], 0.5)
        self.assertNotIn("p", found)


if __name__ == "__main__":
    unittest.main()
