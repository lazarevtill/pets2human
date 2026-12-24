import unittest

from experiments import findings_multiplicity_update as t


def row(pr, verdict="supported", p="", sides="2", est="", null="", lo="", hi="", **k):
    return {"pr": pr, "tag": "", "status": "in", "verdict": verdict, "p_reported": p, "sides": sides, "estimate": est,
            "null": null, "lo": lo, "hi": hi, "wrong_side": "", "units": "", "target": "", "note": "", **k}


class UpdateTest(unittest.TestCase):
    def test_adjustments_by_hand(self):
        bh, holm = t.adjust([0.01, 0.04, 0.03])
        for got, want in zip(bh + holm, [0.03, 0.04, 0.04, 0.03, 0.06, 0.06]):
            self.assertAlmostEqual(got, want)

    def test_p_follows_the_order_of_t108(self):
        self.assertEqual(t.part_p(row("1", p="0.01", sides="1")), 0.02)
        self.assertEqual(t.part_p(row("1", p="0.01", wrong_side="1")), 1.0)
        self.assertEqual(t.part_p(row("1")), 1.0)
        self.assertAlmostEqual(t.part_p(row("1", est="0.2", null="0", lo="0.004", hi="0.396")), 0.0455, places=3)

    def test_the_weakest_required_comparison_counts(self):
        rows = [row("1", p="0.001"), row("1", p="0.03"), row("2", verdict="inconclusive", p="0.5"), row("3", p="0.01", status="held")]
        got = {x["test"]: x["p"] for x in t.tests(rows)}
        self.assertEqual(got, {"#1": 0.03, "#2": 0.5})
        self.assertEqual(len(t.tests(rows, held=True)), 3)

    def test_a_larger_family_can_take_a_result_away(self):
        new = [row("1", p="0.02"), row("2", p="0.0001")]
        old = [{"test": f"#o{i}", "verdict": "inconclusive", "p": "0.9"} for i in range(20)]
        r = t.audit(new, old)
        self.assertEqual(r["only_new_tests"]["lost_bh"], [])
        self.assertEqual(r["verdict"], "not kept: #1")

    def test_units_by_hand(self):
        r = row("1", verdict="inconclusive", est="0", null="0", lo="-0.196", hi="0.196", units="25", target="0.1")
        self.assertEqual(t.units_needed(r), 197)  # 25 * (2.8016 * 0.1 / 0.1)^2
        self.assertIsNone(t.units_needed(row("1", verdict="inconclusive")))


if __name__ == "__main__":
    unittest.main()
