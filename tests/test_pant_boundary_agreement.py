import random
import unittest

from experiments import pant_boundary_agreement as a

S = 1_000_000


def pant(start, end, kind="Pant"):
    return round(start * S), round(end * S), kind


def session(reviewed, first, length=100):
    return {"reviewed": sorted(reviewed), "first": sorted(first), "length": length * S}


class PantBoundaryAgreementTest(unittest.TestCase):
    def test_100ms_is_inclusive_and_needs_both_edges(self):
        rule = a.RULES["both_100ms"]
        self.assertTrue(rule(pant(1, 2), pant(1.1, 1.9)))
        self.assertFalse(rule(pant(1, 2), pant(1.100001, 2)))
        self.assertFalse(rule(pant(1, 2), pant(1, 2.2)))

    def test_matching_is_one_to_one_and_as_large_as_possible(self):
        # A greedy pass would give the first reviewed pant the only partner of the second.
        rule = a.RULES["start_100ms"]
        self.assertEqual(len(a.pairs([pant(1.0, 2), pant(1.1, 2)], [pant(1.05, 2), pant(0.95, 2)], rule)), 2)
        self.assertEqual(len(a.pairs([pant(1.0, 2), pant(1.1, 2)], [pant(1.05, 2)], rule)), 1)

    def test_shared_time_counts_overlapping_annotations_once(self):
        shared, reviewed, first = a.tally([pant(0, 4)], [pant(2, 5), pant(3, 6)], "shared_time")
        self.assertEqual((shared, reviewed, first), (2 * S, 4 * S, 4 * S))

    def test_half_overlap(self):
        self.assertTrue(a.half_overlap(pant(0, 2), pant(0, 1)))
        self.assertFalse(a.half_overlap(pant(0, 2.1), pant(0, 1)))

    def test_kinds_of_change(self):
        reviewed = [pant(0, 1), pant(10, 12), pant(20, 21), pant(22, 23), pant(30, 31), pant(40, 41)]
        first = [pant(0, 1), pant(10, 11), pant(20, 23), pant(30, 31, "Grunt"), pant(50, 51)]
        found = a.changes([session(reviewed, first)])
        self.assertEqual(found["reviewed_pants"], {"same": 1, "moved_edge": 1, "cut_or_joined": 2,
                                                   "relabelled": 1, "only_here": 1})
        self.assertEqual(found["first_pass_pants"], {"same": 1, "moved_edge": 1, "cut_or_joined": 1,
                                                     "only_here": 1})

    def test_clock_control_recovers_a_shifted_session(self):
        reviewed = [pant(5, 6), pant(20, 22), pant(47, 48.5)]
        moved = session(reviewed, [pant(s / S + 0.4, e / S + 0.4) for s, e, _ in reviewed])
        self.assertEqual(a.dog_f1([moved], "both_100ms"), 0)
        self.assertEqual(a.dog_f1([moved], "both_100ms", lambda s: (a.pants(s["reviewed"]), a.best_clock(s))), 1)

    def test_joining_stops_at_another_sound(self):
        events = [pant(0, 1), pant(1.5, 2), pant(2.1, 2.2, "Growl"), pant(2.3, 3)]
        self.assertEqual(a.pants(a.joined(events)), [pant(0, 2), pant(2.3, 3)])

    def test_shift_keeps_lengths_and_destroys_agreement(self):
        events = [pant(5, 6), pant(98, 99.5)]
        self.assertEqual(a.move(events, 3 * S, 100 * S), [pant(8, 9), pant(1, 2.5)])
        s = session(events, events)
        self.assertEqual(a.dog_f1([s], "both_100ms"), 1)
        self.assertLess(a.shifted_f1([s], "both_100ms"), 0.2)

    def test_time_above_shift_is_one_for_equal_layers_and_zero_on_average_for_unrelated_ones(self):
        rng = random.Random(1)

        def layer(now=0.0):
            events = []
            while True:
                begin = now + rng.expovariate(1 / 3)
                now = begin + rng.expovariate(1 / 4)
                if now > 200:
                    return events
                events.append(pant(begin, now))

        same = layer()
        self.assertAlmostEqual(a.above_shift([session(same, same, 200)]), 1)
        unrelated = [a.above_shift([session(layer(), layer(), 200)]) for _ in range(150)]
        self.assertAlmostEqual(sum(unrelated) / 150, 0, delta=0.03)

    def test_untouched_edges(self):
        s = session([pant(1, 2), pant(5, 6)], [pant(1, 2), pant(5.05, 6)])
        found = a.changes([s])
        self.assertEqual((found["untouched_within_1ms"], found["reviewed_pants"]), (1, {"same": 2}))

    def test_verdict_needs_every_date(self):
        row = {"ci95": [0.2, 0.4], "one_date_out": [0.2, 0.4]}
        self.assertIn("contradicted", a.verdict(row))
        self.assertEqual(a.verdict({**row, "one_date_out": [0.2, 0.5]}), "inconclusive")
        self.assertEqual(a.verdict({"ci95": [0.5, 0.9], "one_date_out": [0.6, 0.8]}), "not ruled out")


if __name__ == "__main__":
    unittest.main()
