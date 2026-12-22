import io
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from tests.test_s02_event_counts import TABLES, fixture

try:
    import numpy as np
    import sklearn  # noqa: F401
    from scipy.io import wavfile
    from experiments import s02_split_inflation as t6
except ModuleNotFoundError:
    np = None


@unittest.skipIf(np is None, "needs numpy, scipy and scikit-learn")
class SplitInflationTest(unittest.TestCase):
    def test_decision_rule(self):
        self.assertEqual(t6.verdict(0.08, 0.02, 0.15), "H2 supported here")
        self.assertEqual(t6.verdict(0.03, 0.01, 0.06), "inconclusive")  # above 0 but small
        self.assertEqual(t6.verdict(0.01, -0.02, 0.04), "counterexample to H2 for event types")
        self.assertEqual(t6.verdict(-0.05, -0.09, -0.01), "counterexample to H2 for event types")
        self.assertEqual(t6.verdict(0.02, -0.03, 0.09), "inconclusive")

    def test_sample_formats_share_one_scale(self):
        tone = np.sin(np.arange(4800) / 7)
        as16 = t6.to_16k(48000, (tone * 10000).astype(np.int16))
        self.assertTrue(np.allclose(as16, t6.to_16k(48000, (tone * 10000).astype(np.int32) * 65536)))
        self.assertTrue(np.allclose(as16, t6.to_16k(48000, np.c_[tone, tone] * 10000 / 32768), atol=1))
        self.assertEqual(len(as16), 1600)
        with self.assertRaises(ValueError):
            t6.to_16k(44100, as16)

    def test_events_and_windows_from_reviewed_calls(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture(root)
            with ZipFile(root / "03", "w") as audio:
                for stem in TABLES:
                    buffer = io.BytesIO()
                    wavfile.write(buffer, 48000, (np.random.default_rng(1).normal(0, 500, 480000)).astype(np.int16))
                    audio.writestr(f"03 Play session recordings/{stem}.wav", buffer.getvalue())
            found = t6.events(root)
            x, keep = t6.features(root, found)
        self.assertEqual([(e[0], e[3]) for e in found], [(0, 1.0), (1, 2.0), (0, 9.8)])
        self.assertEqual(keep.tolist(), [True, True, False])  # 9.8 s + 0.3 s runs past 10 s
        self.assertEqual(x.shape[1], 26)

    def test_leakage_counts_same_session_neighbours_in_training(self):
        y, session = np.array([0, 0, 1, 1]), np.array([0, 0, 0, 1])
        onset, folds = np.array([0.0, 4.0, 20.0, 1.0]), [np.array([0, 1, 1, 0])]
        out = t6.leakage(y, session, onset, folds)
        self.assertEqual(out["any_class"]["mean"], 0.5)  # events 0 and 1 are 4 s apart in different folds
        self.assertEqual(out["same_class"]["mean"], 0.5)

    def test_session_shortcut_inflates_random_split_only(self):
        rng = np.random.default_rng(0)
        session = np.repeat(np.arange(12), 40)
        date = session // 2
        y = np.repeat(rng.permutation(np.tile(np.arange(4), 3)), 40)  # one type per session
        shortcut = rng.normal(0, 1, (12, 26))[session] + rng.normal(0, .3, (480, 26))
        honest = np.eye(4, 26)[y] * 3 + rng.normal(0, 1, (480, 26))
        onset = np.tile(np.arange(40) * 2.0, 12)
        leaky = t6.analyse(shortcut, y, session, date, onset)
        fair = t6.analyse(honest, y, session, date, onset)
        self.assertGreater(leaky["primary"]["R_minus_G"], 0.3)
        self.assertNotEqual(leaky["primary"]["verdict"], "counterexample to H2 for event types")
        self.assertLess(abs(fair["primary"]["R_minus_G"]), 0.05)
        self.assertEqual(fair["primary"]["verdict"], "counterexample to H2 for event types")
        self.assertGreater(fair["R_leakage_within_5s"]["any_class"]["min"], 0.95)
        self.assertAlmostEqual(fair["arms"]["G"]["mean_training_share"], 5 / 6, places=4)
        self.assertEqual(sum(d["support"] for d in fair["per_date"]), 480)


if __name__ == "__main__":
    unittest.main()
