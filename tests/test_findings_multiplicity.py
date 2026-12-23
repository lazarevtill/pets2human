"""Checks for experiments/findings_multiplicity.py on made-up tables."""

import unittest

from experiments import findings_multiplicity as m


def part(pr, p="", sides="2", estimate="", null="", lo="", hi="", tag=""):
    return {"pr": pr, "tag": tag, "part": "x", "p_reported": p, "sides": sides, "estimate": estimate, "null": null, "lo": lo, "hi": hi}


def row(pr, verdict="supported", index="0", family="1", sources="S1", new="none"):
    return {"pr": pr, "tag": "", "in_family": family, "verdict": verdict, "index_entry": index, "source_ids": sources,
            "new_animals_pr": new}


class FindingsMultiplicity(unittest.TestCase):
    def test_adjustments_match_worked_values(self):
        bh, holm = m.adjust([0.04, 0.001, 0.03, 0.5])  # by hand: 0.04*4/3, 0.001*4, min(0.03*4/2, that), 0.5
        for got, want in zip(bh, [0.16 / 3, 0.004, 0.16 / 3, 0.5]):
            self.assertAlmostEqual(got, want)
        for got, want in zip(holm, [0.09, 0.004, 0.09, 0.5]):
            self.assertAlmostEqual(got, want)

    def test_interval_that_just_touches_the_null_gives_p_of_005(self):
        self.assertAlmostEqual(m.interval_p(1.0, 0.0, 0.0, 2.0), 0.05, places=3)
        self.assertLess(m.interval_p(1.0, 0.0, 0.5, 1.5), 0.001)

    def test_one_sided_and_unstated_sides_are_doubled(self):
        self.assertEqual(m.part_p(part("1", "0.02", "1"))[0], 0.04)
        self.assertEqual(m.part_p(part("1", "0.02", "unknown"))[0], 0.04)
        self.assertEqual(m.part_p(part("1", "0.02", "2"))[0], 0.02)
        self.assertEqual(m.part_p(part("1", "0.7", "1"))[0], 1.0)

    def test_a_result_on_the_wrong_side_never_counts_as_evidence(self):
        wrong = {**part("1", estimate="0.1", null="0.5", lo="0.05", hi="0.15"), "wrong_side": "1"}
        self.assertEqual(m.part_p(wrong)[0], 1.0)
        self.assertLess(m.part_p({**wrong, "wrong_side": "0"})[0], 0.001)

    def test_wrong_direction_overrides_reported_p_even_without_an_interval(self):
        for sides in ("1", "2"):
            wrong = {**part("1", "0.01", sides), "wrong_side": "1"}
            for prefer_interval in (False, True):
                with self.subTest(sides=sides, prefer_interval=prefer_interval):
                    self.assertEqual(m.part_p(wrong, prefer_interval)[0], 1.0)

    def test_the_sensitivity_takes_the_interval_when_both_are_given(self):
        both = part("1", "0.0001", "2", "1.0", "0.0", "0.0", "2.0")
        self.assertEqual(m.part_p(both)[0], 0.0001)
        self.assertAlmostEqual(m.part_p(both, prefer_interval=True)[0], 0.05, places=3)
        self.assertEqual(m.part_p(part("1", "0.02"), prefer_interval=True)[0], 0.02)

    def test_every_required_part_must_pass(self):
        tests = [row("1", index="1")]
        got = m.family(tests, [part("1", "0.001"), part("1", "0.04")])
        self.assertEqual(got[0]["p"], 0.04)
        got = m.family(tests, [part("1", "0.001"), part("1")])
        self.assertEqual((got[0]["p"], got[0]["p_from"]), (1.0, "missing, set to 1"))
        self.assertEqual(m.family(tests, [])[0]["p"], 1.0)

    def test_index_entry_that_passes_alone_can_fail_in_the_family(self):
        tests = [row("1", index="1")] + [row(str(i), "inconclusive") for i in range(2, 12)] + [row("99", family="0")]
        parts = [part("1", "0.03")] + [part(str(i), "0.6") for i in range(2, 12)]
        r = m.audit(tests, parts)
        self.assertEqual(r["primary"]["family"], 11)
        self.assertEqual(r["primary"]["index_entries_not_kept_bh"], ["#1"])
        self.assertEqual(r["verdict"], "contradicted for the entries named")
        with_blank = m.audit(tests + [row("50")], parts)  # a member without a number gets p = 1
        self.assertEqual((with_blank["primary"]["family"], with_blank["without_p_of_1"]["family"]), (12, 11))
        self.assertEqual(m.audit(tests[:1], parts[:1])["verdict"], "supported")


if __name__ == "__main__":
    unittest.main()
