import unittest

try:
    import numpy as np

    from experiments import c01_abstention as a
except ImportError:
    a = None


@unittest.skipIf(a is None, "needs experiments/c01_requirements.txt")
class AbstentionTest(unittest.TestCase):
    """Synthetic features only; no animal data."""

    def planted(self, seed=1):
        rng = np.random.default_rng(seed)
        y, home = np.tile([0, 1, 2], 48), np.repeat(np.arange(8), 18)
        clear = np.arange(len(y)) % 2 == 0  # half the clips carry the label, half are noise
        x = rng.normal(0, 1, (len(y), 3)) + np.eye(3)[y] * 4 * clear[:, None]
        return x, y, home, clear

    def test_confidence_that_marks_correct_answers_raises_accuracy(self):
        x, y, home, clear = self.planted()
        p, cut = a.held_out(x, y, home), a.thresholds(x, y, home)
        draw = np.random.default_rng(0).integers(0, 8, (2000, 8))
        gain, out = a.summarize(y, p, cut[0.5], home, draw)
        self.assertGreater(out["gain_ci95"][0], 0.1)
        self.assertAlmostEqual(out["mean_coverage"], 0.5, delta=0.1)
        self.assertGreater(np.mean(p.max(1)[clear]), np.mean(p.max(1)[~clear]))
        self.assertEqual(sum(h["clips"] for h in out["households"]), len(y))

    def test_threshold_never_sees_the_held_out_home(self):
        x, y, home, _ = self.planted()
        changed = x.copy()
        changed[home == 3] = 100 * np.random.default_rng(2).normal(0, 1, (18, 3))
        before, after = a.thresholds(x, y, home), a.thresholds(changed, y, home)
        self.assertEqual(before[0.5][3], after[0.5][3])
        self.assertNotEqual(before[0.5][0], after[0.5][0])

    def test_home_without_kept_clips_counts_as_zero_gain(self):
        y, home = np.array([0, 1, 2, 0, 1, 2]), np.array([0, 0, 0, 1, 1, 1])
        p = np.array([[.9, .05, .05], [.1, .8, .1], [.7, .2, .1], [.4, .3, .3], [.4, .3, .3], [.3, .3, .4]])
        gain, out = a.summarize(y, p, np.array([0.75, 0.75]), home, np.array([[0, 1]]))
        self.assertEqual(out["homes_without_kept_clips"], ["H02"])
        self.assertAlmostEqual(gain[0], 1 - 2 / 3)
        self.assertEqual(gain[1], 0)
        self.assertEqual(out["situations_without_kept_clip"], ["I"])
        self.assertAlmostEqual(out["selective_balanced_accuracy"], 1.0)
        self.assertEqual(out["households"][0], {"id": "H01", "clips": 3, "kept": 2, "forced_correct": 2,
                                                "kept_correct": 2, "gain": gain[0]})

    def test_stop_when_published_forced_counts_disagree(self):
        y, home = np.array([0, 1, 2, 0]), np.array([0, 0, 1, 1])
        right = np.eye(3)[y]
        probs = {"meow": right, "handles": right, "centred_meow": right}
        published = [{"vocal_correct": 2, "handles_correct": 2}, {"vocal_correct": 2, "handles_correct": 1}]
        with self.assertRaisesRegex(ValueError, "handles"):
            a.check(probs, y, home, published)
        published[1]["handles_correct"] = 2
        with self.assertRaisesRegex(ValueError, "centred"):
            a.check(probs, y, home, published)

    def test_verdict_needs_gain_difference_and_coverage(self):
        self.assertEqual(a.verdict([.01, .2], [.01, .1], .5), "supported in the pilot")
        self.assertEqual(a.verdict([.01, .2], [.01, .1], .61), "inconclusive")
        self.assertEqual(a.verdict([.01, .2], [-.01, .1], .5), "inconclusive")
        self.assertEqual(a.verdict([-.1, 0], [.01, .1], .5), "contradicted for this pipeline")
        self.assertEqual(a.verdict([.01, .2], [-.2, -.01], .5), "contradicted for this pipeline")


if __name__ == "__main__":
    unittest.main()
