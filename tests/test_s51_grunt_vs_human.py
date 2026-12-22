import tempfile
import unittest
import zipfile
from pathlib import Path

from experiments import s51_grunt_vs_human as s


def row(dog, order, block, hab2, species, noise_code="0", **codes):
    base = {"ID": dog, "sound_order": str(order), "block": block, "hab2": hab2, "species": species}
    return base | {c: codes.get(c, noise_code) for c in s.CODERS}


class Pairing(unittest.TestCase):
    def test_each_test_sound_takes_the_h2_noise_just_before(self):
        rows = [row("1", 1, "1", "h1", "dog"), row("1", 2, "1", "h2", "dog", "0"),
                row("1", 3, "1", "TestSound", "dog", "1"),
                # block label changes between noise and test: still one trial, block from the test row
                row("1", 4, "1", "h2", "hum", "1"), row("1", 5, "2", "TestSound", "hum", "0"),
                # h1 just before the test sound: excluded
                row("1", 6, "2", "h1", "chimp"), row("1", 7, "2", "TestSound", "chimp"),
                # block 4: excluded
                row("1", 8, "4", "h2", "music"), row("1", 9, "4", "TestSound", "music"),
                # missing agreed code: excluded
                row("2", 1, "1", "h2", "dog"), row("2", 2, "1", "TestSound", "dog", aggr=None),
                # another type's noise just before: excluded
                row("2", 3, "1", "h2", "hum"), row("2", 4, "1", "TestSound", "chimp"),
                # a gap in the stimulus order: excluded
                row("2", 5, "1", "h2", "dog"), row("2", 7, "1", "TestSound", "dog")]
        found = s.trials(rows)
        self.assertEqual([(t["dog"], t["type"], t["block"], t["aggr"]) for t in found],
                         [("1", "dog", "1", (0, 1)), ("1", "hum", "2", (1, 0))])

    def test_changed_counts_are_refused(self):
        found = [{"dog": str(d), "type": k} for k, n in s.EXPECTED.items() for d in range(n)]
        with self.assertRaisesRegex(ValueError, "frozen plan"):
            s.require_counts(found)


class Shares(unittest.TestCase):
    trials = [{"dog": "1", "type": "dog", "block": "1", "aggr": (0, 1)},
              {"dog": "1", "type": "dog", "block": "2", "aggr": (1, 1)},
              {"dog": "1", "type": "hum", "block": "1", "aggr": (0, 0)},
              {"dog": "1", "type": "hum", "block": "2", "aggr": (1, 0)}]

    def test_joint_conditional_and_noise_shares(self):
        self.assertEqual(s.shares(self.trials), {"1": {"dog": 0.5, "hum": 0.0}})
        self.assertEqual(s.shares(self.trials, kind="conditional"), {"1": {"dog": 1.0, "hum": 0.0}})
        self.assertEqual(s.shares(self.trials, kind="noise"), {"1": {"dog": 0.5, "hum": 0.5}})
        self.assertEqual(s.shares(self.trials, block="2"), {"1": {"dog": 0.0, "hum": 0.0}})

    def test_differences_skip_dogs_missing_a_type(self):
        per = {"1": {"dog": 1.0, "hum": 0.0, "chimp": 0.5}, "2": {"dog": 1.0}}
        self.assertEqual(s.differences(per, "dog", ("hum", "chimp")), [0.75])


class Statistics(unittest.TestCase):
    def test_consistent_difference_is_found_and_symmetric_one_is_not(self):
        found = s.paired([1 / 3, 0.5, 1 / 3, 2 / 3, 0.0, 1 / 3] * 6, draws=2000)
        self.assertLess(found["p_two_sided"], 0.001)
        self.assertGreater(found["ci95"][0], 0)
        null = s.paired([1 / 3, -1 / 3, 0.5, -0.5, 0.0, 0.0] * 6, draws=2000)
        self.assertAlmostEqual(null["D"], 0.0)
        self.assertGreater(null["p_two_sided"], 0.9)
        self.assertLess(null["ci95"][0], 0)
        self.assertGreater(null["ci95"][1], 0)

    def test_holm(self):
        self.assertEqual(s.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])

    def test_verdict_and_control_reading(self):
        self.assertTrue(s.verdict({"ci95": [0.02, 0.3], "p_two_sided": 0.01}).startswith("supported"))
        self.assertEqual(s.verdict({"ci95": [-0.3, -0.02], "p_two_sided": 0.01}), "contradicted")
        self.assertTrue(s.verdict({"ci95": [-0.01, 0.3], "p_two_sided": 0.04}).startswith("inconclusive"))
        self.assertTrue(s.verdict({"ci95": [0.01, 0.3], "p_two_sided": 0.06}).startswith("inconclusive"))
        self.assertIn("weakened", s.control_reading("supported within scope", {"ci95": [-0.1, 0.1]}))
        self.assertIn("not specific", s.control_reading("supported within scope", {"ci95": [0.05, 0.2]}))


class SelfCheck(unittest.TestCase):
    def test_exact_sign_flip_matches_enumeration(self):
        from itertools import product
        from experiments.s51_grunt_vs_human_check import selfcheck as c
        diffs = [1 / 3, 2 / 3, -1 / 3, 0.5, 0.0, 1 / 6]
        total = abs(sum(diffs))
        brute = sum(abs(sum(sg * d for sg, d in zip(signs, diffs))) >= total - 1e-9
                    for signs in product((1, -1), repeat=len(diffs))) / 2 ** len(diffs)
        self.assertAlmostEqual(c.exact_sign_flip(diffs), brute)
        self.assertAlmostEqual(c.exact_sign_flip([1 / 3, 1 / 3]), 0.5)

    def test_second_route_finds_the_same_trials(self):
        from experiments.s51_grunt_vs_human_check import selfcheck as c
        rows = [row("1", 1, "1", "h2", "dog", "0"), row("1", 2, "1", "TestSound", "dog", "1"),
                row("1", 3, "1", "h2", "hum", "1"), row("1", 4, "2", "TestSound", "hum", "0"),
                row("1", 5, "2", "h1", "chimp"), row("1", 6, "2", "TestSound", "chimp")]
        key = lambda t: (t["dog"], t["type"], t["block"], t["aggr"])
        self.assertEqual(sorted(map(key, c.second_route(rows))), sorted(map(key, s.trials(rows))))


class Reader(unittest.TestCase):
    def test_reads_shared_and_inline_strings_and_drops_the_name_column(self):
        main = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
        rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
        parts = {
            "xl/workbook.xml": f'<workbook {main} xmlns:r="{rel}"><sheets>'
                               '<sheet name="Other" sheetId="1" r:id="rId2"/>'
                               '<sheet name="GoodData_corr" sheetId="2" r:id="rId1"/></sheets></workbook>',
            "xl/_rels/workbook.xml.rels":
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                '<Relationship Id="rId1" Target="worksheets/sheet1.xml"/>'
                '<Relationship Id="rId2" Target="/xl/worksheets/sheet2.xml"/></Relationships>',
            "xl/sharedStrings.xml": f'<sst {main}><si><t>ID</t></si><si><t>Dog name</t></si>'
                                    '<si><r><t>hab</t></r><r><t>2</t></r></si><si><t>Rex</t></si></sst>',
            "xl/worksheets/sheet1.xml": f'<worksheet {main}><sheetData>'
                                        '<row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c>'
                                        '<c r="C1" t="s"><v>2</v></c></row>'
                                        '<row r="2"><c r="A2"><v>7</v></c><c r="B2" t="s"><v>3</v></c>'
                                        '<c r="C2" t="inlineStr"><is><t>h2</t></is></c></row>'
                                        '<row r="3"><c r="A3"><v>8</v></c></row></sheetData></worksheet>',
            "xl/worksheets/sheet2.xml": f'<worksheet {main}><sheetData/></worksheet>'}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "t.xlsx"
            with zipfile.ZipFile(path, "w") as z:
                for name, text in parts.items():
                    z.writestr(name, text)
            self.assertEqual(s.read_sheet(path, "GoodData_corr"),
                             [{"ID": "7", "hab2": "h2"}, {"ID": "8", "hab2": None}])
            with self.assertRaisesRegex(ValueError, "no sheet"):
                s.read_sheet(path, "Missing")


if __name__ == "__main__":
    unittest.main()
