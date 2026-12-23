import unittest
from itertools import combinations

from experiments import dogspeak_file_bands as fb

np = fb.np


def release(dogs, files):
    """Synthetic metadata rows: file numbers are contiguous within each dog, shuffled row order."""
    rows = [{"filename": f"{1000 * d + k}_husky_M_dog_{d}.wav", "dog_id": f"dog_{d}"}
            for d, n in zip(range(dogs), files) for k in range(n)]
    return rows[::-1]


class BandsTest(unittest.TestCase):
    def test_bands_follow_file_order_and_skip_t6_candidates(self):
        rows = release(3, (600, 499, 520))
        chosen = fb.bands(rows)
        self.assertEqual(sorted(chosen), ["dog_0", "dog_2"])  # dog_1 has fewer than 500 files
        taken = {r["filename"] for clips in fb.t6.sample(rows).values() for r in clips}
        for dog, n in (("dog_0", 600), ("dog_2", 520)):
            for (low, high), band in zip(fb.BANDS, chosen[dog]):
                self.assertEqual(len(band), fb.CANDIDATES)
                for name, rank in band:
                    self.assertTrue(low * n <= 10 * rank < high * n)
                    self.assertEqual(fb.number(name) % 1000, rank)
                    self.assertNotIn(name, taken)
        self.assertEqual(chosen, fb.bands(rows[::-1]))  # row order does not matter


@unittest.skipIf(np is None, "needs experiments/dogspeak_requirements.txt")
class SwapTest(unittest.TestCase):
    def test_table_matches_the_distance_rule(self):
        rng = np.random.default_rng(0)
        ref, test = rng.normal(size=(4, 3)), rng.normal(size=(4, 5, 3))
        s = fb.table(ref, test)
        for p, (i, j) in enumerate(combinations(range(4), 2)):
            for e, f in ((i, j), (j, i), (0, 3)):
                hits = [np.sum((a - ref[i]) ** 2) + np.sum((b - ref[j]) ** 2)
                        < np.sum((a - ref[j]) ** 2) + np.sum((b - ref[i]) ** 2)
                        for a in test[e] for b in test[f]]
                self.assertAlmostEqual(s[p, e, f], np.mean(hits))

    def test_ties_count_half_and_pair_mean_weights_pairs(self):
        ref, test = np.array([[0.0], [1.0], [2.0]]), np.zeros((3, 2, 1))
        self.assertTrue((fb.table(ref, test) == 0.5).all())
        a = np.array([[0, 1, 0.5], [1, 0, 0], [0.5, 0, 0]])
        self.assertAlmostEqual(fb.pair_mean(a, np.ones((1, 3)))[0], 0.5)
        self.assertAlmostEqual(fb.pair_mean(a, np.array([[2, 1, 0]]))[0], 1.0)  # only pair (0, 1)

    def test_planted_locality_lowers_only_the_far_band(self):
        rng = np.random.default_rng(1)
        voice = rng.normal(size=(12, 6)) * 3
        ref = voice + rng.normal(size=(12, 6)) * 0.1
        near = voice[:, None] + rng.normal(size=(12, 20, 6))
        far = rng.normal(size=(12, 20, 6)) * 3  # nothing of the dog is left
        weight = np.random.default_rng(2).multinomial(12, np.full(12, 1 / 12), 200)
        found = fb.arm(ref, near, far, weight)[0]
        self.assertGreater(found["acc_N"], 0.8)
        self.assertLess(abs(found["acc_F"] - 0.5), 0.1)
        self.assertTrue(fb.verdict(found, [0.1, 0.3]).startswith("locality"))
        null_n, _ = fb.null(ref, near, far, np.random.default_rng(3))
        self.assertLess(abs(null_n.mean() - 0.5), 0.05)

    def test_leave_one_out_matches_the_distance_rule(self):
        from experiments.dogspeak_file_bands_explore import leave_one_out
        band = np.random.default_rng(4).normal(size=(3, 4, 2))
        a = leave_one_out(band)
        for i, j in combinations(range(3), 2):
            hits = []
            for k, t in enumerate(band[i]):
                for m, u in enumerate(band[j]):
                    ri, rj = np.delete(band[i], k, 0).mean(0), np.delete(band[j], m, 0).mean(0)
                    hits.append(np.sum((t - ri) ** 2) + np.sum((u - rj) ** 2)
                                < np.sum((t - rj) ** 2) + np.sum((u - ri) ** 2))
            self.assertAlmostEqual(a[i, j], np.mean(hits))
            self.assertEqual(a[i, j], a[j, i])
        from experiments.dogspeak_file_bands_explore import masked_mean
        weight, off = np.array([[1, 2, 0], [1, 1, 1]]), ~np.eye(3, dtype=bool)
        self.assertTrue(np.allclose(masked_mean(a, weight, off), fb.pair_mean(a, weight)))

    def test_verdict_bars(self):
        cases = (([0.6, 0.9], [0.8, 1.0], [0.1, 0.2], "identity transfers across distant parts"),
                 ([0.6, 0.9], [0.8, 1.0], [-0.1, 0.2], "identity transfers across the file range"),
                 ([0.6, 0.9], [0.4, 0.9], [0.1, 0.2], "inconclusive"),
                 ([0.5, 0.9], [0.1, 0.2], [0.1, 0.2], "inconclusive: acc_N"))
        for acc_n, ratio, locality, expected in cases:
            self.assertTrue(fb.verdict({"acc_N_ci95": acc_n, "ratio_ci95": ratio}, locality)
                            .startswith(expected))


if __name__ == "__main__":
    unittest.main()
