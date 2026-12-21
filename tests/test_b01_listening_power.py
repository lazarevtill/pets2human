import random
import unittest

from experiments import b01_listening_power as power


class ListeningPower(unittest.TestCase):
    def test_identical_dates_leave_no_spread(self):
        for value in power.interval([(3, 10, 1, 10)] * 7):
            self.assertAlmostEqual(value, .2)

    def test_interval_matches_hand_calculation(self):
        # Equal dates: leaving one out is the ordinary t interval of the seven differences.
        got = power.interval([(k, 10, 0, 10) for k in range(7)])
        for value, expected in zip(got, (.3, .3 - 2.447 * .21602 / 7 ** .5, .3 + 2.447 * .21602 / 7 ** .5)):
            self.assertAlmostEqual(value, expected, 4)

    def test_verdict_rule(self):
        self.assertEqual(power.verdict(.05, .01, .15), "contradicted")  # above zero, but too small to matter
        self.assertEqual(power.verdict(.16, .01, .31), "supported")
        self.assertEqual(power.verdict(.15, .01, .29), "inconclusive")
        self.assertEqual(power.verdict(.20, -.01, .41), "inconclusive")

    def test_simulated_shares_follow_the_input(self):
        date = power.world(random.Random(1), .3, 0, [1])[0]
        self.assertAlmostEqual(date[0] / date[1], .35, delta=.12)
        self.assertAlmostEqual(date[2] / date[3], .05, delta=.06)


if __name__ == "__main__":
    unittest.main()
