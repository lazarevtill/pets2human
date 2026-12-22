"""Synthetic checks for experiments/c01_pitch_arm.py; no animal recordings are used."""

import tempfile
import unittest
import wave
from pathlib import Path

from experiments import c01_handle_control as c01
from experiments import c01_pitch_arm as arm

np = c01.np


def glide(start, end, samples, level=3000.0):
    """Three-harmonic tone whose log2 F0 moves linearly from start to end Hz."""
    f = np.geomspace(start, end, samples)
    phase = 2 * np.pi * np.cumsum(f) / c01.RATE
    return level * (np.sin(phase) + .5 * np.sin(2 * phase) + .25 * np.sin(3 * phase))


class InputTest(unittest.TestCase):
    def test_anything_but_the_pinned_release_is_refused(self):
        with tempfile.TemporaryDirectory() as folder, self.assertRaisesRegex(ValueError, "440"):
            arm.run(folder)


@unittest.skipIf(np is None, "needs experiments/c01_requirements.txt")
class FeatureTest(unittest.TestCase):
    def test_steady_tone_and_glide(self):
        noise = np.random.default_rng(1).normal(0, 10, 12000)
        steady, share = arm.features(glide(400, 400, 12000) + noise)
        self.assertGreater(share, .9)
        self.assertAlmostEqual(steady[0], np.log2(400), delta=.02)
        self.assertLess(steady[1], .02)
        self.assertAlmostEqual(steady[2], 0, delta=.02)
        self.assertAlmostEqual(steady[3], np.log(1.5))
        self.assertEqual(steady[4], 0)
        # Means of the outer thirds of a log-linear glide sit 2/3 of its span apart; IQR is half.
        rising = arm.features(glide(400, 800, 12000) + noise)[0]
        self.assertAlmostEqual(rising[2], 2 / 3, delta=.04)
        self.assertAlmostEqual(rising[1], .5, delta=.04)
        self.assertAlmostEqual(arm.features(glide(800, 400, 12000) + noise)[0][2], -2 / 3, delta=.04)

    def test_noise_is_unvoiced_and_missing(self):
        values, share = arm.features(np.random.default_rng(2).normal(0, 500, 6000))
        self.assertTrue(np.isnan(values[:3]).all())
        self.assertEqual(values[4], 1)
        self.assertLess(share, 3 / 70)

    def test_missing_values_take_the_training_homes_median(self):
        rng = np.random.default_rng(3)
        home, y = np.repeat(np.arange(4), 12), np.tile(np.arange(3), 16)
        x = rng.normal(size=(48, 2)) + y[:, None]
        x[rng.random(48) < .3, 0] = np.nan
        got = c01.held_out(x, y, home)
        for h in range(4):
            filled = np.where(np.isnan(x), np.nanmedian(x[home != h], 0), x)
            self.assertEqual(got[home == h].tolist(), c01.held_out(filled, y, home)[home == h].tolist())
        complete = rng.normal(size=(48, 2))
        self.assertEqual(c01.held_out(complete, y, home).tolist(),
                         c01.held_out(complete.copy(), y, home).tolist())

    def test_cat_means_skip_missing_values(self):
        x = np.array([[1., 10.], [3., np.nan], [np.nan, 4.], [5., 6.]])
        out = arm.remove_cat_means(x, np.array(["a", "a", "a", "b"]))
        np.testing.assert_allclose(out, [[-1, 3], [1, np.nan], [np.nan, -3], [0, 0]])


@unittest.skipIf(np is None, "needs experiments/c01_requirements.txt")
class PlantedSignalTest(unittest.TestCase):
    """Only the arm that carries the label may recover it."""

    def planted(self, where, **check):
        rng, names = np.random.default_rng(4), []
        with tempfile.TemporaryDirectory() as folder:
            for h in range(6):
                for i, label in enumerate(c01.LABELS):
                    for clip in range(4):
                        x = rng.normal(0, 20, 14000)
                        f0 = (300, 500, 800)[i] if where == "pitch" else 500
                        x[4000:-4000] += glide(f0, f0, 6000) * (h + i + clip > 0)  # one unvoiced core
                        if where == "handles":
                            x[:3200] += 400 * np.sin(2 * np.pi * (500 + 900 * i) * np.arange(3200) / 8000)
                        names.append(f"{label}_CAT{h:02d}_EU_FN_OWN{h:02d}_1{clip:02d}.wav")
                        with wave.open(str(Path(folder) / names[-1]), "wb") as audio:
                            audio.setnchannels(1), audio.setsampwidth(2), audio.setframerate(c01.RATE)
                            audio.writeframes(np.clip(x, -32768, 32767).astype("<i2").tobytes())
            rows, dropped = c01._parse(names)
            return arm.evaluate(folder, rows, dropped, permutations=19, **check)

    def test_pitch_planted(self):
        out = self.planted("pitch")
        self.assertEqual(out["unvoiced_clips"], 1)
        self.assertGreater(out["primary"]["pitch_macro_f1"], .9)
        self.assertEqual(out["verdict"], "supported within scope")
        self.assertEqual(out["secondary"]["block_permutation_pitch"]["p"], .05)

    def test_handles_planted(self):
        out = self.planted("handles")
        self.assertGreater(out["primary"]["handles_macro_f1"], .9)
        self.assertEqual(out["verdict"], "contradicted")

    def test_published_check_stops_the_run(self):
        with self.assertRaisesRegex(ValueError, "do not reproduce"):
            self.planted("pitch", check={"prior": -1})


if __name__ == "__main__":
    unittest.main()
