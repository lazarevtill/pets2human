"""Synthetic checks for the D01 test of the composite videos' sound. No recordings are used."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

try:
    import numpy as np
    from experiments import d01_dog_worn_sound as dw
    from experiments.d01.inputs import RATE, Session
except ModuleNotFoundError:
    np = None

SECOND = 1_000_000
VOICED = [(t * SECOND, t * SECOND + SECOND // 2) for t in range(2, 50, 8)]
HUMAN = [(t * SECOND, t * SECOND + SECOND // 2) for t in range(5, 50, 8)]
PANTS = [(t * SECOND, t * SECOND + SECOND // 2) for t in range(3, 58, 4)]


def scene(dog_gain, human_gain, seed=0):
    """One minute in the room, and a second microphone that started one second earlier."""
    rng = np.random.default_rng(seed)
    t = np.arange(60 * RATE) * SECOND // RATE
    def on(events):
        return sum((t >= a) & (t < b) for a, b in events)
    step = np.repeat(rng.exponential(size=60 * 50) ** 2, RATE // 50)  # clicks and rustle both microphones hear
    sound = rng.normal(size=len(t)) * (step + 20 * on(VOICED + HUMAN) + 5 * on(PANTS))
    gain = 0.5 + (dog_gain - 0.5) * on(VOICED + PANTS) + (human_gain - 0.5) * on(HUMAN)
    return 0.001 * sound, 0.001 * np.concatenate([rng.normal(size=RATE), sound * gain])


@unittest.skipIf(np is None, "needs experiments/d01/requirements.txt")
class DogWornSound(unittest.TestCase):
    def step1(self, dog_gain, human_gain):
        return dw.worn_summary([[dw.gains(*scene(dog_gain, human_gain, k), VOICED, HUMAN)] for k in range(6)], list("abcdde"))

    def test_fixed_second_microphone_gives_no_w(self):
        out = self.step1(0.5, 0.5)
        self.assertLess(abs(out["w_db"]), 0.1)
        self.assertNotEqual(out["verdict"], dw.WORN)

    def test_microphone_near_the_dog_gives_a_large_w(self):
        out = self.step1(4, 0.5)
        self.assertAlmostEqual(out["w_db"], 20 * np.log10(8), delta=0.5)
        self.assertEqual((out["verdict"], out["dogs"], out["dates"]), (dw.WORN, 6, 5))

    def test_overlapping_sounds_are_dropped_on_both_sides(self):
        room, video = scene(4, 0.5)
        overlap = (VOICED[0][0] + 1000, VOICED[0][1] + 1000)
        voiced, human = dw.gains(room, video, VOICED, HUMAN + [overlap])
        self.assertEqual((len(voiced), len(human)), (len(VOICED) - 1, len(HUMAN)))

    def test_dog_with_an_unplaced_session_leaves(self):
        room, video = scene(4, 0.5)
        good = dw.gains(room, video, VOICED, HUMAN)
        lost = dw.gains(room, np.random.default_rng(9).normal(size=len(video)), VOICED, HUMAN)
        short = dw.gains(room, video[:50 * RATE], VOICED, HUMAN)  # 82% of the session
        self.assertEqual((lost, short), (None, None))
        out = dw.worn_summary([[good]] * 6 + [[good, lost]], list("abcdefg"))
        self.assertEqual((out["dogs"], out["dogs_not_placed"], out["verdict"]), (6, 1, dw.WORN))

    def test_limits_of_step_1(self):
        far, near = [[1.0] * 5, [0.0] * 5], [[9.0] * 5, [0.0] * 5]
        self.assertNotEqual(dw.worn_summary([[far]] * 8, list("abcdefgh"))["verdict"], dw.WORN)  # under 3 dB
        self.assertNotEqual(dw.worn_summary([[near]] * 8, list("abcabcab"))["verdict"], dw.WORN)  # three dates
        few = dw.worn_summary([[near]] * 5 + [[[[9.0] * 4, [0.0] * 5]]], list("abcdef"))
        self.assertEqual((few["dogs"], few["dogs_with_too_few_sounds"]), (5, 1))
        self.assertNotEqual(few["verdict"], dw.WORN)

    def test_only_a_copy_keeps_one_shift(self):
        room, video = scene(0.5, 0.5)
        self.assertGreater(dw.one_shift_share(room, video), 0.95)
        other = np.random.default_rng(3).normal(size=len(room)) * np.abs(room)  # same loudness, other waveform
        self.assertLess(dw.one_shift_share(room, other), 0.5)
        self.assertIsNone(dw.one_shift_share(room, np.random.default_rng(4).normal(size=len(room))))

    def test_score_needs_step_1(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            with self.assertRaisesRegex(ValueError, "Step 1"):
                dw.score(None, None, work)
            (work / "worn.json").write_text(json.dumps(dict(verdict="not shown to be " + dw.WORN)))
            with self.assertRaisesRegex(ValueError, "Step 1"):
                dw.score(None, None, work)

    def test_score_end_to_end(self):
        """Pants are raised only in the second microphone; one of seven dogs has another sound and leaves."""
        rows = ["tier\ttmin\ttmax\ttext"]
        for name, events in (("Growl", VOICED), ("Pant", PANTS)):
            rows += [f"calls\t{a / SECOND}\t{b / SECOND}\t{name}" for a, b in events]
        table = "\n".join(rows).encode()

        def fake(inputs, work):
            for k in range(7):
                room, video = scene(8, 0.5, k)
                if k == 6:
                    video = np.random.default_rng(99).normal(size=len(video))
                yield k, "abcddef"[k], video, [(Session("", k, "", PANTS, HUMAN), room, table)]

        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(dw, "cohort", fake), \
                mock.patch.object(dw, "load_m1", lambda _, k: scene(0.5, 0.5, k)[1]):
            (Path(tmp) / "worn.json").write_text(json.dumps(dict(verdict=dw.WORN)))
            out = dw.public(dw.score(None, None, Path(tmp)))
        self.assertEqual((out["dogs"], out["dates"], out["dogs_not_placed"], out["wrong_dog_accepted"]), (6, 5, 1, 0))
        self.assertEqual(out["sessions_with_consistent_halves"], 6)
        self.assertEqual(out["primary"]["verdict"], "supported")
        self.assertLess(abs(out["m1_same_dogs"]["difference"]["mean"]), 0.01)
        self.assertEqual(out["local_contrast"]["pants"]["dogs"], 6)
        self.assertNotIn("per_dog_sorted", json.dumps(out))
        self.assertNotIn("collar", json.dumps(out))


if __name__ == "__main__":
    unittest.main()
