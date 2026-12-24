import unittest

from experiments import findings_multiplicity_update as t


def row(pr, verdict="supported", p="", sides="2", est="", null="", lo="", hi="", **k):
    return {"pr": pr, "tag": "", "status": "in", "verdict": verdict, "p_reported": p, "sides": sides, "estimate": est,
            "null": null, "lo": lo, "hi": hi, "wrong_side": "", "units": "", "target": "", "note": "", "what": "", **k}


class UpdateTest(unittest.TestCase):
    def test_adjustments_by_hand(self):
        bh, holm, by = t.adjust([0.01, 0.04, 0.03])
        c = 1 + 1 / 2 + 1 / 3
        for got, want in zip(bh + holm + by, [0.03, 0.04, 0.04, 0.03, 0.06, 0.06, 0.03 * c, 0.04 * c, 0.04 * c]):
            self.assertAlmostEqual(got, want)

    def test_p_follows_the_order_of_t108(self):
        self.assertEqual(t.part_p(row("1", p="0.01", sides="1")), 0.02)
        self.assertEqual(t.part_p(row("1", p="0.01", wrong_side="1")), 1.0)
        self.assertEqual(t.part_p(row("1")), 1.0)
        self.assertAlmostEqual(t.part_p(row("1", est="0.2", null="0", lo="0.004", hi="0.396")), 0.0455, places=3)

    def test_the_weakest_required_comparison_counts(self):
        rows = [row("1", p="0.001", what="a"), row("1", p="0.03", what="b"), row("2", verdict="inconclusive", p="0.5"), row("3", p="0.01", status="held")]
        got = {x["test"]: x["p"] for x in t.tests(rows)}
        self.assertEqual(got, {"#1": 0.03, "#2": 0.5})
        self.assertEqual(len(t.tests(rows, held=True)), 3)

    def test_a_larger_family_can_take_a_result_away(self):
        new = [row("1", p="0.02"), row("2", p="0.0001")]
        old = [{"test": f"#{100 + i}", "verdict": "inconclusive", "p": "0.9"} for i in range(20)]
        r = t.audit(new, old)
        self.assertEqual(r["only_new_tests"]["lost_bh"], [])
        self.assertEqual(r["verdict"], "not kept: #1")
        half = [row("5", est="1", null="0", lo="0", hi="2", what="a"), row("5", wrong_side="1", what="b")]
        self.assertEqual(t.audit(new + half + [row("6", est="1", null="0", lo="0", hi="2")], old)["p_from_interval"], ["#6"])

    def test_bad_rows_stop_the_run(self):
        good = row("1", p="0.02", est="0.1", null="0", lo="0.01", hi="0.2", what="a")
        t.check([good], [])
        for bad in ({"p_reported": "1.2"}, {"p_reported": "nan"}, {"lo": "0.3"}, {"status": "maybe"}, {"verdict": "yes"},
                    {"units": "0"}, {"target": "-1"}, {"hi": "inf"}):
            with self.assertRaises(SystemExit):
                t.check([{**good, **bad}], [])
        with self.assertRaises(SystemExit):
            t.check([good, dict(good)], [])
        with self.assertRaises(SystemExit):  # the same pull request among the earlier tests
            t.check([good], [{"test": "#1a", "verdict": "supported", "p": "0.1"}])
        with self.assertRaises(SystemExit):
            t.check([good], [{"test": "#2", "verdict": "supported", "p": "2"}])

    def test_units_by_hand(self):
        r = row("1", verdict="inconclusive", est="0", null="0", lo="-0.196", hi="0.196", units="25", target="0.1")
        self.assertEqual(t.units_needed(r), 197)  # 25 * (2.8016 * 0.1 / 0.1)^2
        self.assertIsNone(t.units_needed(row("1", verdict="inconclusive")))


if __name__ == "__main__":
    unittest.main()
