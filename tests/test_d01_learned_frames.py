"""Synthetic checks for the D01 learned frame detector. No release data is read."""

import importlib.util
import unittest

NEEDED = ("numpy", "scipy", "sklearn", "soundfile")
MISSING = [m for m in NEEDED if importlib.util.find_spec(m) is None]

if not MISSING:
    import numpy as np

    from experiments import d01_learned_frames as d
    from experiments.d01.inputs import FRAME, RATE
    from experiments.d01.score import masks


def tone(hz, seconds, gain):
    t = np.arange(round(seconds * RATE)) / RATE
    return gain * np.sin(2 * np.pi * hz * t)


def synthetic(day, pant_starts, distractor_starts, seed, dog=1):
    """10 s of faint noise, 1 s faint 4 kHz 'pants' and loud 300 Hz distractors."""
    samples = np.random.default_rng(seed).normal(0, 0.001, 10 * RATE)
    for start in pant_starts:
        samples[start * RATE:(start + 1) * RATE] += tone(4000, 1, 0.05)
    for start in distractor_starts:
        samples[start * RATE:(start + 1) * RATE] += tone(300, 1, 0.5)
    pants = [(s * 1_000_000, (s + 1) * 1_000_000) for s in pant_starts]
    return d.frames(samples, day, dog, pants, d.mel_filters())


@unittest.skipIf(MISSING, f"missing {MISSING}")
class LearnedFramesTest(unittest.TestCase):
    def test_mel_filters_cover_bins_and_ascend(self):
        weights = d.mel_filters()
        self.assertEqual(weights.shape, (40, FRAME // 2 + 1))
        self.assertTrue((weights.max(axis=1) > 0).all())
        self.assertTrue((np.diff(weights.argmax(axis=1)) >= 0).all())

    def test_context_is_truncated_mean_of_eleven_frames(self):
        power = np.random.default_rng(1).uniform(0.1, 2, (30, FRAME // 2 + 1))
        x = d.features(power, d.mel_filters())
        logmel = x[:, :40]
        self.assertTrue(np.allclose(x[0, 40:], logmel[:6].mean(axis=0)))
        self.assertTrue(np.allclose(x[12, 40:], logmel[7:18].mean(axis=0)))
        self.assertTrue(np.allclose(x[29, 40:], logmel[24:].mean(axis=0)))

    def test_frame_label_uses_midpoint_half_open(self):
        self.assertEqual(d.labels([(0, 10_000)], 2).tolist(), [False, False])
        self.assertEqual(d.labels([(10_000, 30_000)], 2).tolist(), [True, False])
        self.assertEqual(d.labels([(10_001, 50_000)], 3).tolist(), [False, True, False])

    def test_budget_and_ties_match_d01_broadband(self):
        self.assertEqual(d.top_fifth(np.zeros(6)).tolist(), [True, True] + [False] * 4)
        samples = np.random.default_rng(2).normal(size=FRAME * 50 + 7)
        same = d.top_fifth(d.spectra(samples).sum(axis=1)) == next(masks(samples))
        self.assertTrue(same.all())

    def test_frozen_decision_rule(self):
        def rule(mean, lo, hi):
            return d.verdict({"mean": mean, "ci95": [lo, hi]})
        self.assertEqual(rule(0.2, 0.01, 0.4), "supported")
        self.assertEqual(rule(0.1, 0.01, 0.2), "inconclusive")
        self.assertEqual(rule(0.05, 0.01, 0.1), "inconclusive")  # wholly inside (0, 0.15)
        self.assertEqual(rule(0.0, -0.1, 0.1), "contradicted")
        self.assertEqual(rule(-0.3, -0.4, -0.1), "contradicted")
        self.assertEqual(rule(0.0, -0.1, 0.2), "inconclusive")

    def test_learned_rule_beats_energy_on_quiet_target(self):
        train = synthetic("a", [1, 4, 7], [2, 5], seed=3)
        tests = [synthetic("b", [0, 3, 8], [5, 6], seed=4, dog=2),
                 synthetic("c", [2, 6], [0, 8], seed=5, dog=3)]
        predict, log = d.fit([train])
        self.assertEqual(log["training_frames"], 500)
        for test in tests:
            test["probability"] = predict(test["x"])
            test["proposals"] = d.proposals(test, test["probability"])
        days, rows = d.dog_scores(tests)
        out = d.report(days, rows, tests, [log])
        learned = out["rules"]["learned_top20"]["score"]["mean"]
        broadband = out["rules"]["broadband"]["score"]["mean"]
        self.assertGreater(learned, 0.5)
        self.assertLess(broadband, 0.1)
        self.assertAlmostEqual(out["primary"]["mean"], learned - broadband)
        self.assertEqual(out["reviewed"], {"pants": 5, "seconds": 5.0})
        self.assertEqual((out["dogs"], out["dates"]), (2, 2))


if __name__ == "__main__":
    unittest.main()
