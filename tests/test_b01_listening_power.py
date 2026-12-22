import random
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from experiments import b01_listening_power as power


class ListeningPower(unittest.TestCase):
    def test_only_short_gaps_are_closed(self):
        dog = 0b11 | 1 << 22 | 1 << 44  # gaps of 20 and 21 steps
        self.assertEqual(power.closed(dog), (1 << 23) - 1 | 1 << 44)

    def test_reserved_sessions_end_at_the_last_label(self):
        # A sneeze is no voice or call, but it shows that the reviewer got that far. The session goes on until 90 s.
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "05").write_text("Audio_file\n" + "".join(f"s{i}.wav\n" for i in range(11)))
            with ZipFile(root / "04", "w") as tables:
                for i in range(11):
                    tables.writestr(f"x/SecondLayer/s{i}.Table",
                                    "tmin\ttext\ttmax\n30\tHuman\t30.1\n41\tSneeze\t41.53\n0.5\tPant\t0.6\n")
                tables.writestr("x/FirstLayer/s0.txt", "ignored")
            ends = power.last_labels(root)
        sessions = [{"day": f"d{i}", "dog": i, "n": 900, "human": 1 << 300, "dog_bits": 1 << 5} for i in range(11)]
        got = power.reserved(sessions, ends)
        self.assertEqual((len(got), {s["n"] for s in got}), (7, {416}))
        self.assertEqual({s["n"] for s in power.reserved(sessions, [950] * 11)}, {900})  # never past the recording

    def test_shortfall_of_voices_that_avoid_the_dog(self):
        # The dog fills half of the session. All ten voices start in the other half.
        voices = sum(1 << k for k in range(510, 1000, 49))
        got = power.shortfall([{"n": 1000, "human": voices, "dog_bits": (1 << 500) - 1, "pant": 0}])
        self.assertEqual((got["voices"], got["during_dog_sounds"], got["rate_during_relative_to_outside"]), (10, 0, 0))
        # Slides skip shifts under 10 s, which keep the voices apart from the dog, so the mean is a little above half.
        self.assertTrue(5 < got["expected_during"] < 6.3)  # at most 10 * 500 / 800

    def test_main_number_and_interval_match_hand_calculation(self):
        for value in power.main_number([(4, 10, 8, 10)] * 7):
            self.assertAlmostEqual(value, .5)
        # Same outside share on every date: leaving one out is the ordinary t interval of the seven values.
        got = power.main_number([(10 - k, 10, 10, 10) for k in range(7)])
        for value, expected in zip(got, (.3, .3 - 2.447 * .21602 / 7 ** .5, .3 + 2.447 * .21602 / 7 ** .5)):
            self.assertAlmostEqual(value, expected, 4)

    def test_pooled_gap_can_come_entirely_from_session_mix(self):
        # Every date has both sessions. Within each, containment is the same during and outside.
        a, b = (10, 40, 1, 4), (4, 4, 40, 40)
        for session in (a, b):
            self.assertEqual(power.main_number([session] * 7)[0], 0)
        pooled = power.main_number([[x + y for x, y in zip(a, b)]] * 7)
        for value in pooled:
            self.assertAlmostEqual(value, 1 - 14 / 41)
        # This tests the numerical rule alone, assuming perfect calibration.
        self.assertEqual(power.verdict(*pooled, 1, 1 / 3), "supported")

    def test_verdict_rule(self):
        self.assertEqual(power.verdict(.10, .01, .30, 1, 1 / 3), "contradicted")  # above zero, but too small
        self.assertEqual(power.verdict(.10, .01, .30, .9, 1 / 3), "inconclusive")  # listeners lose too much themselves
        self.assertEqual(power.verdict(.34, .01, .60, .9, 1 / 3), "supported")
        self.assertEqual(power.verdict(.40, -.01, .80, 1, 1 / 3), "inconclusive")

    def test_made_up_worlds_follow_the_input(self):
        got = power.main_number(power.world(random.Random(1), .5, 0, [1] * 7, 5000, 5000))
        self.assertAlmostEqual(got[0], .5, delta=.03)


if __name__ == "__main__":
    unittest.main()
