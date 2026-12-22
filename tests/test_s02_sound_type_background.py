import importlib.util
import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from experiments import s02_sound_type_background as t39

SCIPY = importlib.util.find_spec("scipy") is not None


class WindowsAndLabelsTest(unittest.TestCase):
    def test_latest_clean_window_before_the_guard(self):
        self.assertAlmostEqual(t39.background(1.0, []), 0.65)
        # a span ending inside the first candidate pushes the window to end at its start
        self.assertAlmostEqual(t39.background(1.0, [(0.8, 0.9)]), 0.5)
        # touching the guard gap is allowed; a span covering it is not
        self.assertAlmostEqual(t39.background(1.0, [(0.95, 1.0)]), 0.65)
        self.assertIsNone(t39.background(0.3, []))  # would start before the recording
        self.assertIsNone(t39.background(10.0, [(4.0, 9.9)]))  # clean gap is more than 5 s back

    def test_eligible_classes_and_human_overlap(self):
        table = "tmin\ttier\ttext\ttmax\n" + "".join(
            f"{a}\t{tier}\t{label}\t{b}\n" for a, tier, label, b in [
                (1.0, "calls", "Pant", 1.5), (3.0, "calls", "Bark/yelp", 3.2),
                (5.0, "noise", "Human", 5.25), (5.5, "calls", "Growl", 5.6),
                (8.0, "calls", "Moan", 8.4), (9.0, "calls", "Other", 9.1),
                (0.1, "calls", "Grunt", 0.3)])
        found, labels = t39.events(table)
        self.assertEqual(labels, {"Pant": 1, "Bark/yelp": 1, "Growl": 1, "Moan": 1, "Other": 1, "Grunt": 1})
        # Grunt starts too early for a window; Bark/yelp and Moan are not classes
        self.assertEqual([(t39.CLASSES[c], h) for c, _, _, _, h in found],
                         [("Pant", False), ("Growl", False), ("Other", False)])
        # a voice covering 0.4-5.45 s leaves no clean window within 5 s of Pant or Growl
        found, _ = t39.events(table.replace("5.0\tnoise\tHuman\t5.25", "0.4\tnoise\tHuman\t5.45"))
        self.assertEqual([t39.CLASSES[c] for c, *_ in found], ["Other"])
        found, _ = t39.events(table.replace("5.0\tnoise\tHuman\t5.25", "2.0\tnoise\tHuman\t2.1")
                              .replace("1.0\tcalls\tPant\t1.5", "1.0\tcalls\tPant\t2.05"))
        self.assertTrue(found[0][4])  # Pant overlaps the voice

    def test_label_on_wrong_tier_is_refused(self):
        with self.assertRaisesRegex(ValueError, "tier"):
            t39.events("tmin\ttier\ttext\ttmax\n1\tcalls\tHuman\t2\n")

    def test_verdict(self):
        self.assertEqual(t39.verdict((.4, .6), (.01, .2), .3), "supported within scope")
        self.assertEqual(t39.verdict((.25, .6), (.01, .2), .3), "inconclusive")
        self.assertEqual(t39.verdict((.4, .6), (-.01, .2), .3), "inconclusive")
        self.assertEqual(t39.verdict((.1, .2), (-.3, -.01), .3), "contradicted")


@unittest.skipIf(t39.np is None or not SCIPY, "needs numpy, scipy and scikit-learn")
class AudioTest(unittest.TestCase):
    def wav(self, x):
        from scipy.io import wavfile
        out = io.BytesIO()
        wavfile.write(out, 48000, x)
        return out.getvalue()

    def test_bit_depths_and_channels_land_on_one_scale(self):
        np = t39.np
        x = (8000 * np.sin(np.arange(48000) / 7)).astype(np.int16)
        ref = t39.audio(self.wav(x))
        self.assertEqual(len(ref), 16000)
        for other in (x.astype(np.int32) * 65536, (x / 32768).astype(np.float32),
                      np.stack([x, x], 1)):
            self.assertLess(np.abs(t39.audio(self.wav(other)) - ref).max(), 0.01)

    def test_features_cut_both_windows_and_drop_a_vocal_window_past_the_end(self):
        np = t39.np
        x = np.random.default_rng(0).normal(0, 50, 48000 * 2).astype(np.int16)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "03"
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("a/s.wav", self.wav(x))
            out = t39.features((path, "a/s.wav", [(0, 1.0, .2, .65, False), (1, 1.8, .1, 1.4, False)]))
        self.assertEqual(len(out[0][0]), 26)
        self.assertEqual(len(out[0][1]), 26)
        self.assertIsNone(out[1])


@unittest.skipIf(t39.np is None, "needs numpy and scikit-learn")
class PlantedSignalTest(unittest.TestCase):
    """Only the arm that carries the class may beat the other one."""

    def data(self):
        np, rng = t39.np, t39.np.random.default_rng(3)
        y = np.tile(np.repeat(np.arange(4), [20, 6, 6, 8]), 6)
        date = np.repeat(np.arange(6), 40)
        dog = date * 2 + (np.arange(240) % 2)
        signal = np.eye(4)[y] * 3 + rng.normal(0, 1, (240, 4))
        noise = rng.normal(0, 1, (240, 4))
        length = np.exp(rng.normal(-1, .5, 240))
        return y, date, dog, length, np.arange(240) % 7 == 0, date == 5, signal, noise

    def test_vocal_signal_is_supported_and_background_signal_contradicts(self):
        y, date, dog, length, human, cardioid, signal, noise = self.data()
        result = t39.analyse(y, date, dog, length, human, cardioid, signal, noise)
        self.assertEqual(result["verdict"], "supported within scope")
        self.assertFalse(result["background_above_prior"])
        self.assertEqual(result["primary"]["dates"], 6)
        self.assertEqual(result["shotgun_only"]["dates"], 5)
        self.assertEqual(sum(d["events"] for d in result["per_dog"]), 240)
        self.assertGreater(result["duration_only"]["vocal_minus_duration"]["ci95"][0], 0)
        flipped = t39.analyse(y, date, dog, length, human, cardioid, noise, signal)
        self.assertEqual(flipped["verdict"], "contradicted")
        self.assertTrue(flipped["background_above_prior"])

    def test_prior_matches_proportional_guessing(self):
        np = t39.np
        y = np.repeat(np.arange(4), [70, 10, 10, 10])
        date = np.arange(100) % 5
        expected = (0.7 + 3 * 0.1) / 4  # recall equals precision equals the share when guessing
        self.assertAlmostEqual(t39.prior(y, date, 5, np.random.default_rng(0)), expected, delta=.02)


if __name__ == "__main__":
    unittest.main()
