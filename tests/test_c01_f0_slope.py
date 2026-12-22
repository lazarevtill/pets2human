"""Synthetic checks for experiments/c01_f0_slope.py; no animal recordings are used."""

import tempfile
import unittest
import wave
from pathlib import Path

from experiments import c01_f0_slope as study

np = study.np


def glide(start, end, seconds=1.5, level=3000.0):
    """Three-harmonic tone whose log2 F0 moves linearly from start to end Hz."""
    f = np.geomspace(start, end, int(seconds * study.RATE))
    phase = 2 * np.pi * np.cumsum(f) / study.RATE
    return level * (np.sin(phase) + .5 * np.sin(2 * phase) + .25 * np.sin(3 * phase))


def write(path, core, rng, noise=10.0):
    x = np.r_[np.zeros(study.HANDLE), core, np.zeros(study.HANDLE)] + rng.normal(0, noise, len(core) + 2 * study.HANDLE)
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1), out.setsampwidth(2), out.setframerate(study.RATE)
        out.writeframes(np.clip(x, -32768, 32767).astype("<i2").tobytes())


class InputTest(unittest.TestCase):
    def test_anything_but_the_pinned_release_is_refused(self):
        with tempfile.TemporaryDirectory() as folder, self.assertRaisesRegex(ValueError, "440"):
            study.run(folder)


@unittest.skipIf(np is None, "needs experiments/c01_requirements.txt")
class SyntheticTest(unittest.TestCase):
    def test_rising_and_falling_glides(self):
        # Medians of the outer thirds of a log-linear glide sit about 2/3 of its span apart.
        voiced, up = study.measure(glide(400, 800) + np.random.default_rng(1).normal(0, 10, 12000))
        self.assertGreater(voiced, .9)
        self.assertAlmostEqual(up, 2 / 3, delta=.04)
        self.assertAlmostEqual(study.measure(glide(800, 400))[1], -2 / 3, delta=.04)
        self.assertAlmostEqual(study.measure(glide(500, 500))[1], 0, delta=.01)

    def test_noise_is_mostly_unvoiced(self):
        voiced, _ = study.measure(np.random.default_rng(2).normal(0, 1000, 12000))
        self.assertLess(voiced, study.VOICED)

    def test_added_background_keeps_the_donor_ratio(self):
        rng = np.random.default_rng(3)
        core, handles, donor = glide(400, 600), rng.normal(0, 50, 6400), rng.normal(0, 2000, 9000)
        noisy = study.add_noise(core, handles, donor)
        self.assertAlmostEqual(study.power(noisy - core) / study.power(core),
                               study.power(handles) / study.power(donor), places=6)

    def test_sign_flip_is_exact(self):
        self.assertEqual(study.sign_flip([1, 2, 3]), 1 / 8)
        self.assertEqual(study.sign_flip([1, -1]), 3 / 4)
        self.assertEqual(study.sign_flip([-1, -2]), 1.0)

    def test_homes_weigh_equally_and_missing_values_are_skipped(self):
        clips = [{"home": h, "cat": c, "situation": s, "x": x} for h, c, s, x in [
            ("A", 1, "F", 1), ("A", 1, "I", 0), ("A", 2, "F", 3), ("A", 2, "I", 0), ("A", 2, "I", np.nan),
            ("B", 3, "F", 5), ("B", 3, "I", 1), ("C", 4, "F", 9)]]  # cat 4 has no I clip
        out = study.contrast(clips, "F", "I", "x")
        self.assertEqual((out["cats"], out["homes"], out["estimate"]), (3, 2, 3.0))
        self.assertEqual(out["home_values_sorted"], [2.0, 4.0])

    def test_verdict_order(self):
        quiet = {"homes": 8, "p_one_sided": .5, "ci95": [-.1, .1]}
        rise = {"homes": 8, "p_one_sided": .01, "ci95": [.02, .3]}
        self.assertEqual(study.verdict(rise, quiet), "supported within scope")
        self.assertEqual(study.verdict(rise, rise), "inconclusive")  # background alone gives the rise
        self.assertEqual(study.verdict({"p_one_sided": .01, "ci95": [.01, .08]}, quiet), "contradicted")
        self.assertEqual(study.verdict({"p_one_sided": .9, "ci95": [-.3, 0]}, quiet), "contradicted")
        self.assertEqual(study.verdict({"p_one_sided": .2, "ci95": [-.1, .2]}, quiet), "inconclusive")

    def test_planted_rise_is_found_and_background_control_stays_near_zero(self):
        rng, rows = np.random.default_rng(4), []
        with tempfile.TemporaryDirectory() as folder:
            for home in range(6):
                for s, (a, b) in (("F", (450, 600)), ("I", (600, 450)), ("B", (500, 500))):
                    for k in range(3):
                        name = f"{s}_CAT{home:02d}_MC_FN_OWN{home:02d}_1{k:02d}.wav"
                        write(Path(folder) / name, glide(a * (1 + .02 * k), b * (1 + .02 * k)), rng)
                        rows.append((name, s, f"OWN{home:02d}", (f"CAT{home:02d}", s, "1")))
            out = study.evaluate(folder, sorted(rows), 0)
        primary = out["primary_f0_change_F_minus_I_octaves"]
        span = 2 * 2 / 3 * np.log2(600 / 450)
        self.assertEqual((primary["homes"], primary["cats"]), (6, 6))
        self.assertAlmostEqual(primary["estimate"], span, delta=.03)
        self.assertAlmostEqual(primary["p_one_sided"], 1 / 64, places=4)  # output rounded to 5 places
        self.assertEqual(out["verdict"], "supported within scope")
        self.assertLess(abs(out["noise_control_F_minus_pseudo_I_octaves"]["estimate"]), .01)
        self.assertAlmostEqual(out["secondary"]["f0_change_B_minus_I_octaves"]["estimate"], span / 2, delta=.03)
        self.assertAlmostEqual(out["secondary"]["log_duration_I_minus_F"]["estimate"], 0, places=9)
        food = out["situations_among_F_and_I_cats"]["F"]
        self.assertEqual((food["usable_f0_change"], food["homes_with_usable_f0_change"]), (18, 6))
        self.assertAlmostEqual(food["f0_change_home_mean"], span / 2, delta=.02)


if __name__ == "__main__":
    unittest.main()
