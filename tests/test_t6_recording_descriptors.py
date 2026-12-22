import unittest
from unittest import mock

try:
    import numpy as np
    import sklearn  # noqa: F401  T-6's classifier

    from experiments import dogspeak_split_audit as t6
    from experiments import t6_recording_descriptors as r
except ImportError:
    r = None


class InlinePool:
    """Runs pool work in this process, so patched settings apply."""
    def __init__(self, workers):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def starmap(self, f, tasks, chunk=1):
        return [f(*task) for task in tasks]

    def map(self, f, tasks, chunk=1):
        return [f(task) for task in tasks]


@unittest.skipIf(r is None or r.np is None, "needs experiments/dogspeak_requirements.txt")
class RecordingDescriptorsTest(unittest.TestCase):
    def test_descriptors_of_known_signals(self):
        t = np.arange(16000)
        sine = 16384 * np.sin(2 * np.pi * 440 * t / 16000)  # half full scale
        rms, peak, crest, clipped, dc, span = r.descriptors(sine)
        self.assertAlmostEqual(rms, -9.031, places=2)
        self.assertAlmostEqual(peak, -6.021, places=2)
        self.assertAlmostEqual(crest, 3.010, places=2)
        self.assertEqual(clipped, 0)
        self.assertAlmostEqual(dc, 0, places=4)
        self.assertLess(span, 3.1)  # steady tone: quiet frames are as loud as the rest
        square = np.where(np.sin(2 * np.pi * 50 * t / 16000) >= 0, 32767, -32768)
        self.assertEqual(r.descriptors(square)[3], 1)
        self.assertAlmostEqual(r.descriptors(np.full(4000, 3276.8))[4], 0.1)

    def test_digital_silence_stays_finite_and_sets_the_floor(self):
        x = np.zeros(8000)
        x[4000] = 32767
        values = r.descriptors(x)
        self.assertTrue(np.isfinite(values).all())
        self.assertAlmostEqual(values[5], values[1] + 20 * np.log10(32768), places=3)

    def test_held_out_folds_are_t6s(self):
        rng = np.random.default_rng(3)
        label, other = np.repeat(np.arange(5), 6), np.tile([0, 1], 15)
        x = rng.normal(size=(len(label) * t6.CLIPS, 3)) + np.repeat(label, t6.CLIPS)[:, None] * 0.3
        mine = r.held_out([x, x[:, :2]], label, other, [7, 8])
        theirs = t6.arms(x, label, other, [7, 8])[:, 1]
        self.assertEqual(mine.shape, (2, 2, len(label), 5, 5))
        np.testing.assert_array_equal(mine[0], theirs)
        np.testing.assert_array_equal(mine[1], t6.arms(x[:, :2], label, other, [7, 8])[:, 1])

    def test_verdict_rule(self):
        self.assertEqual(r.verdict(0.005, [0.25, 0.6]), "carries breed")
        self.assertEqual(r.verdict(0.005, [0.1, 0.249]), "not shown")
        self.assertEqual(r.verdict(0.05, [0.3, 0.9]), "not shown")
        self.assertEqual(r.verdict(0.005, [0.2, 0.4]), "inconclusive")

    def test_replay_gate_needs_both_published_scores(self):
        good = np.array([[0.4992, 0.4306], [0.4988, 0.4314]])
        self.assertTrue(r.reproduces_t6(good)[0])
        self.assertFalse(r.reproduces_t6(good + [0, 0.002])[0])

    def test_synthetic_run_and_replay_gate(self):
        """Synthetic clips only: louder breeds, so the descriptors should carry the label."""
        rng, rows = np.random.default_rng(5), []
        for dog in range(30):
            breed, sex = "abcde"[dog % 5], "FM"[dog // 5 % 2]
            for n in range(t6.CLIPS):
                gain = 300 * (1 + "abcde".index(breed)) * rng.uniform(0.8, 1.2)
                pcm = np.clip(rng.normal(0, gain, 4000), -32768, 32767).astype("<i2").tobytes()
                rows.append((breed, sex, f"d{dog}", n, pcm))
        seen, original = [], t6.arms

        def arms(x, *args):
            seen.append(x.shape[1])
            return original(x, *args)
        with mock.patch.object(t6, "admit", return_value=(rows, {})), \
                mock.patch.object(r, "Pool", InlinePool), mock.patch.object(t6, "arms", arms), \
                mock.patch.multiple(r, SHUFFLES=4, NULL_DRAWS=1, RESAMPLES=50), \
                mock.patch.object(t6, "DRAWS", 2):
            with mock.patch.object(r, "reproduces_t6", return_value=(False, {})):
                self.assertRaisesRegex(ValueError, "does not reproduce", r.score, None)
            self.assertEqual(seen, [41, 41])  # stopped before any descriptor model
            with mock.patch.object(r, "reproduces_t6", return_value=(True, {})):
                out = r.score(None)
        self.assertEqual((out["dogs"], out["clips"]), (30, 600))
        self.assertEqual([a["columns"] for a in out["arms"].values()], [6, 41, 7])
        self.assertGreater(out["arms"]["A_descriptors"]["dog_held_out"]["macro_f1"], 0.6)
        self.assertEqual(out["arms"]["A_descriptors"]["p"], 0.2)  # 1 / (1 + 4 shuffles)
        self.assertIn(out["verdict"], ("carries breed", "not shown", "inconclusive"))

    def test_resamples_stay_within_breed(self):
        label = np.array([0, 0, 0, 1, 1, 2])
        times = r.resample_weights(label)
        self.assertEqual(times.shape, (r.RESAMPLES, 6))
        for c, n in ((0, 3), (1, 2), (2, 1)):
            self.assertTrue((times[:, label == c].sum(1) == n).all())


if __name__ == "__main__":
    unittest.main()
