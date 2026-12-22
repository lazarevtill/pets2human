import tempfile
import unittest
import wave
from pathlib import Path

from experiments import c01_handle_control as c01
from experiments import c01_time_forward as tf


class VerdictTest(unittest.TestCase):
    def test_only_the_difference_interval_contradicts(self):
        self.assertEqual(tf.verdict((.4, .6), (.05, .2), .33), "supported within scope")
        self.assertEqual(tf.verdict((.3, .6), (.05, .2), .33), "inconclusive")
        self.assertEqual(tf.verdict((.4, .6), (-.05, .2), .33), "inconclusive")
        self.assertEqual(tf.verdict((.1, .2), (-.05, .2), .33), "inconclusive")
        self.assertEqual(tf.verdict((.4, .6), (-.2, -.05), .33), "contradicted")


@unittest.skipIf(c01.np is None, "needs experiments/c01_requirements.txt")
class SyntheticTest(unittest.TestCase):
    """Synthetic noise and tones, not animal evidence."""

    def test_cat_mean_uses_session_1_2_clips_only(self):
        np = c01.np
        x = np.array([[1.0], [3.0], [100.0], [7.0]])
        cat, train = np.array(["a", "a", "a", "b"]), np.array([True, True, False, False])
        out = tf.remove_train_cat_means(x, cat, train)
        self.assertEqual(out[:3, 0].tolist(), [-1, 1, 98])
        self.assertTrue(np.isnan(out[3, 0]))

    def planted(self, where):
        np, rng = c01.np, c01.np.random.default_rng(1)
        with tempfile.TemporaryDirectory() as folder:
            first = None
            for h in range(5):
                for i, label in enumerate("BFI"):
                    for session in (1, 2, 3):
                        for clip in range(2):
                            x = rng.normal(0, 20, 14000)
                            tone = 400 * np.sin(2 * np.pi * (500 + 900 * i) * np.arange(14000) / 8000)
                            core = np.zeros(14000, bool)
                            core[4000:-4000] = True
                            x += tone * (core if where == "vocal" else ~core)
                            if first is None:
                                first = x
                            if (h, i, session, clip) == (0, 0, 3, 0):
                                x = first  # one later clip copies a session-1 clip
                            name = f"{label}_CAT{h:02d}_EU_FN_OWN{h:02d}_{session}{clip:02d}.wav"
                            with wave.open(str(Path(folder) / name), "wb") as audio:
                                audio.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
                                audio.writeframes(x.astype("<i2").tobytes())
            rows, _ = c01._parse(p.name for p in Path(folder).glob("*.wav"))
            return tf._evaluate(folder, rows)

    def test_signal_in_one_arm_only(self):
        for where, other in (("vocal", "handles"), ("handles", "meow")):
            result = self.planted(where)
            mine = "meow" if where == "vocal" else "handles"
            self.assertEqual(result["primary_cat_mean_removed"][f"{mine}_macro_f1"], 1.0)
            self.assertLess(result["primary_cat_mean_removed"][f"{other}_macro_f1"], 0.6)
            self.assertEqual(result["verdict"], "supported within scope" if where == "vocal" else "contradicted")
            self.assertEqual(result["split"]["train"]["clips"], 60)
            self.assertEqual(result["split"]["test_clips_dropped_from_b_arms"], 0)
            self.assertEqual(result["without_largest_test_home"]["raw"]["homes"], 4)
            self.assertEqual(result["overlap_audit"]["test_clips_whole_waveform_identical_to_a_training_clip"], 1)
            self.assertNotIn("OWN", str(result))
            self.assertNotIn("CAT", str(result))


if __name__ == "__main__":
    unittest.main()
