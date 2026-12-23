"""Synthetic checks for the D01 collar comparison on unscored dogs. No recordings are used."""

import unittest

try:
    import numpy as np
    from experiments import d01_collar_fresh as cf
    from experiments import d01_collar_mic as cm
    from experiments.d01.inputs import RATE
except ModuleNotFoundError:
    np = None


@unittest.skipIf(np is None, "needs experiments/d01/requirements.txt")
class CollarFresh(unittest.TestCase):
    def test_dog_list_is_pinned(self):
        with self.assertRaises(ValueError):
            cf.ordered_dogs([{"ID_dog": str(d), "Recording_date": f"2026-01-{d:02d}"} for d in range(1, 18)])

    def test_only_the_calls_tier_counts_as_dog_sound(self):
        table = "tier\ttmin\ttext\ttmax\ncalls\t1\tPant\t2.5\nnoise\t3\tHuman\t4\ncalls\t5\tBark\t5.1\n"
        self.assertEqual(cf.dog_sounds(table.encode()), [(1_000_000, 2_500_000), (5_000_000, 5_100_000)])
        self.assertEqual(cf.dog_sounds(table.encode(), {"Bark"}), [(5_000_000, 5_100_000)])

    def test_wrong_dog_comes_from_another_date(self):
        self.assertEqual(cf.wrong_dog([4, 7, 9], {4: "a", 7: "a", 9: "b"}), {4: 9, 7: 9, 9: 4})

    def test_halves_agree_only_without_a_jump(self):
        rng = np.random.default_rng(0)
        collar = rng.exponential(size=6000) ** 3
        self.assertTrue(cf.halves_agree(collar, collar[700:2700], 700))
        spliced = np.concatenate([collar[700:1700], collar[1750:2750]])
        self.assertFalse(cf.halves_agree(collar, spliced, 700))

    def test_linear_placement_needs_a_clear_peak_and_coverage(self):
        rng = np.random.default_rng(2)
        loud = np.repeat(rng.exponential(size=1500), 960)
        collar = loud * rng.normal(size=len(loud))
        self.assertTrue(cf.placed_linear(collar, collar[300 * 960:900 * 960]))
        self.assertFalse(cf.placed_linear(collar[:800 * 960], collar[300 * 960:900 * 960]))
        self.assertFalse(cf.placed_linear(rng.normal(size=len(loud)), collar[300 * 960:900 * 960]))

    def test_auc(self):
        self.assertEqual(cf.auc(np.array([2.0, 3.0]), np.array([1.0])), 1.0)
        self.assertEqual(cf.auc(np.array([1.0]), np.array([1.0, 1.0])), 0.5)
        self.assertEqual(cf.auc(np.array([1.0, 3.0]), np.array([2.0])), 0.5)

    def test_local_contrast_skips_neighbouring_dog_sounds(self):
        rng = np.random.default_rng(1)
        t = np.arange(20 * RATE) / RATE
        pant, bark = (t >= 5) & (t < 6), (t >= 6.2) & (t < 7)
        noise = rng.normal(size=len(t))
        room = noise * (1 + 2 * pant + 50 * bark)
        collar = np.concatenate([np.zeros(RATE), noise * (1 + 20 * pant + 50 * bark)])
        pants = [(5_000_000, 6_000_000), (12_000_000, 12_040_000)]  # the second is under five frames
        rows = cf.local_contrast(room, collar, 50, pants, pants + [(6_200_000, 7_000_000)])
        self.assertEqual(rows.shape, (1, 2))
        self.assertGreater(rows.min(), 0.99)
        unmasked = cf.local_contrast(room, collar, 50, pants, pants)
        self.assertLess(unmasked.max(), 0.8)

    def test_contrast_verdicts_and_minimum_pants(self):
        self.assertEqual(cf.contrast_verdict(dict(mean=0.06, ci95=[0.01, 0.1])), "pants stand out more on the collar")
        self.assertEqual(cf.contrast_verdict(dict(mean=0.01, ci95=[-0.01, 0.04])), "no useful collar gain")
        self.assertEqual(cf.contrast_verdict(dict(mean=0.04, ci95=[0.01, 0.07])), "inconclusive")
        rows = [np.tile([0.5, 0.7], (10, 1)), np.tile([0.5, 0.1], (9, 1))]
        out = cf.contrast_summary(rows, ["a", "b"])
        self.assertEqual((out["dogs"], out["pants"]), (1, 10))
        self.assertAlmostEqual(out["difference"]["mean"], 0.2)

    def test_empty_group(self):
        self.assertEqual(cf.score_difference([], []), {"dogs": 0})


if __name__ == "__main__":
    unittest.main()
