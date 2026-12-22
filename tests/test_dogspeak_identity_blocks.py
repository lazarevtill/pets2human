import unittest

from experiments import dogspeak_identity_blocks as b

np = b.np


@unittest.skipIf(np is None, "needs experiments/dogspeak_requirements.txt")
class IdentityBlocksTest(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(0)
        self.numbers = np.array([self.rng.permutation(np.arange(100, 120)) + 1000 * d for d in range(6)])

    def test_blocks_split_by_file_order_and_reverse(self):
        low, high = b.block_split(self.numbers, True), b.block_split(self.numbers, False)
        self.assertTrue((low == ~high).all())
        trained = self.numbers.ravel()[low].reshape(6, b.HALF)
        self.assertTrue((trained % 1000 < 110).all())

    def test_random_split_gives_every_dog_half_and_depends_on_seed(self):
        one = b.random_split(6, b.SEED)
        self.assertEqual(set(one.reshape(6, -1).sum(1)), {b.HALF})
        self.assertTrue((one == b.random_split(6, b.SEED)).all())
        self.assertFalse((one == b.random_split(6, b.SEED + 1)).all())

    def test_summary_ratio_and_verdict_rule(self):
        hits_r, hits_b = np.full((20, 50), 8), np.full((2, 50), 2)
        found = b.summary(hits_r, hits_b, 0.0)
        self.assertEqual((found["random_R"], found["blocks_B"], found["ratio"]), (0.8, 0.2, 0.25))
        self.assertEqual(found["ratio_ci95"], [0.25, 0.25])
        self.assertTrue(b.verdict(found).startswith("recording locality"))
        cases = (([0.5, 0.9], [0.8, 1.1], "identity transfers"), ([0.5, 0.9], [0.4, 0.9], "inconclusive"),
                 ([0.0, 0.9], [0.0, 0.1], "inconclusive: R not"))
        for r_ci, ratio_ci, expected in cases:
            self.assertTrue(b.verdict({"random_R_ci95": r_ci, "ratio_ci95": ratio_ci, "chance": 0.01})
                            .startswith(expected))

    def test_planted_locality_lowers_only_the_block_score(self):
        dogs = 6
        numbers = np.tile(np.arange(20), (dogs, 1))
        y = np.repeat(np.arange(dogs), 20)
        voice = np.repeat(self.rng.normal(size=(dogs, 8)) * 3, 20, 0)
        drift = np.repeat(self.rng.normal(size=(dogs, 2, 8)) * 6, 10, 1).reshape(-1, 8)
        for x, low in ((voice + drift + self.rng.normal(size=(120, 8)), 0.6),
                       (voice + self.rng.normal(size=(120, 8)), None)):
            r = np.mean([b.fit((x, y, b.random_split(dogs, s)))[0].sum() / 60 for s in range(3)])
            blocks = np.mean([b.fit((x, y, b.block_split(numbers, t)))[0].sum() / 60 for t in (1, 0)])
            if low:
                self.assertLess(blocks, low * r)
            else:
                self.assertGreater(blocks, 0.8 * r)
        self.assertGreater(b.order_check(voice + drift + self.rng.normal(size=(120, 8)), numbers).mean(), 0.3)

    def test_distances_count_release_files_not_file_numbers(self):
        release = [np.array([1, 2, 5, 9] + list(range(20, 40)))]
        numbers = np.array([[1, 2, 5, 9] + list(range(20, 36))])
        share, between, medians = b.distances(numbers, release)[0]
        self.assertEqual((between, medians), (0, 10))
        self.assertAlmostEqual(share, 19 / 23)
        with self.assertRaises(ValueError):
            b.distances(numbers + 1000, release)


if __name__ == "__main__":
    unittest.main()
