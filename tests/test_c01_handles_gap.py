"""Checks for experiments/c01_handles_gap.py on synthetic audio and vectors only."""

import tempfile
import unittest
import wave
from pathlib import Path

from experiments import c01_handles_gap as gap

np = gap.np


class OfflineTest(unittest.TestCase):
    def test_verdict_follows_the_frozen_rule(self):
        def call(p, low, high):
            return gap.verdict({"p": p, "ci95": [low, high]})
        self.assertEqual(call(0.01, 0.6, 0.9), "handles represent the recording background")
        self.assertTrue(call(0.3, 0.3, 0.7).startswith("handles mostly reflect"))
        self.assertEqual(call(0.01, 0.45, 0.9), "inconclusive")  # interval touches chance
        self.assertEqual(call(0.3, 0.3, 0.8), "inconclusive")  # too wide to call it the floor
        self.assertEqual(call(0.04, 0.2, 0.7), "inconclusive")


@unittest.skipIf(np is None, "needs experiments/cat_call_order_requirements.txt")
class SyntheticTest(unittest.TestCase):
    def test_gap_pieces_keep_their_margin(self):
        loud = np.zeros(1000, bool)
        loud[500] = True  # window covers samples 40000-40199
        pieces = gap.gap_pieces(loud, [], 0.5, 0.4)
        self.assertEqual(len(pieces), 22)
        self.assertTrue(all(b - a == 3200 and (b <= 36000 or a >= 44200) for a, b in pieces))
        spans = gap.gap_pieces(np.zeros(1000, bool), [(20000, 30000)], 0.25, 0.4)
        self.assertTrue(all(b <= 18000 or a >= 32000 for a, b in spans))
        # editor's rule: frames 398-602 are dropped, 398 and 397 frames remain on either side
        self.assertEqual(gap.gap_pieces(loud, [], 1.0, 0.8),
                         [(k * 6400, (k + 1) * 6400) for k in range(4)] +
                         [(48240 + k * 6400, 48240 + (k + 1) * 6400) for k in range(4)])

    def test_swap_finds_planted_background_and_not_unrelated_handles(self):
        rng = np.random.default_rng(1)
        home = np.array([0, 0, 1, 1, 2, 3, 4])
        rec = np.repeat(np.arange(7), 4)
        g = rng.normal(size=(7, 26))
        planted = gap.swap_test(g[rec] + rng.normal(0, 0.5, (28, 26)), rec, g, home, 2000)
        self.assertGreater(planted["different_homes"]["accuracy"], 0.9)
        self.assertLess(planted["different_homes"]["p"], 0.01)
        self.assertGreater(planted["different_homes"]["ci95"][0], 0.5)
        self.assertEqual(planted["same_home"]["homes"], 2)
        self.assertIsNone(planted["same_home"]["ci95"])  # two homes give no interval
        unrelated = gap.swap_test(rng.normal(size=(28, 26)), rec, g, home, 2000)
        self.assertGreater(unrelated["different_homes"]["p"], 0.05)
        self.assertAlmostEqual(unrelated["different_homes"]["null_mean"], 0.5, delta=0.02)

    def test_run_on_synthetic_recordings(self):
        rng = np.random.default_rng(4)
        t = np.arange(96000) / 8000

        def write(path, x):
            with wave.open(str(path), "wb") as audio:
                audio.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
                audio.writeframes(np.round(x).astype("<i2").tobytes())

        def world(folder, sequences, copied):
            for home in range(5):
                x = rng.normal(0, 20, len(t)) + 40 * np.sin(2 * np.pi * (300 + 600 * home) * t)
                for i, start in enumerate((8000, 28000, 48000)):
                    x[start:start + 4800] += 3000 * np.hanning(4800) * np.sin(
                        2 * np.pi * (400 + 150 * i + 37 * home) * t[:4800])
                    clip = x[start - 4000:start + 8800].copy()
                    if not copied:  # handles replaced by the same noise in every home
                        clip[:4000], clip[-4000:] = rng.normal(0, 30, (2, 4000))
                    write(Path(folder) / f"I_CAT{home:02d}_EU_FN_OWN{home:02d}_1{i + 1:02d}.wav", clip)
                write(Path(sequences) / f"I_CAT{home:02d}_EU_FN_OWN{home:02d}_1SEQ1.wav", x)
            return gap.evaluate(folder, sequences, permutations=500)

        with tempfile.TemporaryDirectory() as clips, tempfile.TemporaryDirectory() as sequences:
            copied = world(clips, sequences, True)
            audit = gap.evaluate(clips, sequences, audit=True)
        with tempfile.TemporaryDirectory() as clips, tempfile.TemporaryDirectory() as sequences:
            floor = world(clips, sequences, False)
        self.assertEqual(copied["clips_located"], 15)
        self.assertEqual(copied["eligibility"]["frozen_0.5s_0.4s"]["homes"], 5)
        self.assertEqual(copied["handle_copy_check"]["all_located"]["copies_r_above_0.999"], 30)
        self.assertEqual(copied["primary_different_homes"]["accuracy"], 1.0)
        self.assertEqual(copied["verdict"], "handles represent the recording background")
        self.assertAlmostEqual(copied["level_handle_minus_gap_db"]["estimate"], 0, delta=1)
        self.assertIsNone(copied["secondary_same_home"])  # one recording per home
        self.assertNotIn("OWN", str(copied))
        self.assertNotIn("primary_different_homes", audit)
        self.assertEqual(floor["handle_copy_check"]["all_located"]["copies_r_above_0.999"], 0)
        self.assertNotEqual(floor["verdict"], "handles represent the recording background")


if __name__ == "__main__":
    unittest.main()
