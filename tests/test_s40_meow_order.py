"""Checks for experiments/s40_meow_order.py on synthetic workbooks and calls only."""

import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from experiments import s40_meow_order as order

np = order.np
MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
RELS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def workbook(folder, rows):
    """A minimal xlsx holding the meow sheet: header, then (file name, cat ID, duration) rows."""
    strings, lines = [], []
    for i, (name, cat, seconds) in enumerate([("filename", "cat ID", "duration \n[s]")] + rows, 1):
        cells = []
        for column, value in zip("ADE", (name, cat, seconds)):
            if isinstance(value, str):
                strings.append(value)
                cells.append(f'<c r="{column}{i}" t="s"><v>{len(strings) - 1}</v></c>')
            else:
                cells.append(f'<c r="{column}{i}"><v>{value}</v></c>')
        lines.append(f'<row r="{i}">{"".join(cells)}</row>')
    path = Path(folder) / "book.xlsx"
    with zipfile.ZipFile(path, "w") as book:
        book.writestr("xl/workbook.xml", f'<workbook xmlns="{MAIN}" xmlns:r="{RELS}"><sheets>'
                      f'<sheet name="{order.SHEET}" sheetId="1" r:id="rId1"/></sheets></workbook>')
        book.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/'
                      'package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml"/>'
                      '</Relationships>')
        book.writestr("xl/sharedStrings.xml", f'<sst xmlns="{MAIN}">'
                      + "".join(f"<si><t>{escape(s)}</t></si>" for s in strings) + "</sst>")
        book.writestr("xl/worksheets/sheet1.xml", f'<worksheet xmlns="{MAIN}"><sheetData>{"".join(lines)}'
                      "</sheetData></worksheet>")
    return path


ROWS = [  # cat A: one recording in counter order 1, 3, 4 (a gap); cat B shares date 0101 with A
    ("Anna_0012_Meow_4_0101_BP_0020.wav", "1", 0.9), ("Anna_0012_MeowLang_1_0101_BP_0,120.wav", "1", 1.5),
    ("Anna_0012_Meow_3_0101_BP_0512.wav", "1", 0.7),
    ("Bo007_Meow_1_0101_BP_0,020.wav", "2", 0.5), ("Bo007_Meow_2_0101_BP_0,020.wav", "2", 0.6),
    ("Bo007_Meow_3_0101_BP_0,020.wav", "2", 0.7),
    ("Bo_0099_Meow_1_food anticipation_0303_BP_0020.wav", "2", 0.4),  # too few calls
    ("Cy_0050_Meow_1_0404_BP_0020.wav", "3", 0.5), ("Cy_0050_GurrMeow_1_0404_BP_0020.wav", "3", 0.5),
    ("Cy_0050_Meow_2_0404_BP_0020.wav", "3", 0.5),  # counter repeats: order unknown
    ("Cy wahrscheinlich_0051_Meow_1_0404_BP_0020.wav", "3", 0.5),  # caller uncertain
]


class Admission(unittest.TestCase):
    def test_reads_orders_and_filters(self):
        with tempfile.TemporaryDirectory() as folder:
            rows = order.read(workbook(folder, ROWS))
        self.assertEqual(rows[0], ROWS[0])
        kept = order.admit(rows)
        self.assertEqual(order.size(kept), {"recordings": 2, "calls": 6, "cats": 2, "home_proxy_units": 1})
        self.assertEqual(kept[0]["duration"], [1.5, 0.7, 0.9])  # counter order, not row or BP order
        self.assertEqual(kept[0]["lengthy"], [True, False, False])

    def test_audit_never_reads_durations(self):
        with tempfile.TemporaryDirectory() as folder:
            rows = order.read(workbook(folder, [(n, c, "not a number") for n, c, _ in ROWS]), durations=False)
        self.assertTrue(all(seconds is None for _, _, seconds in rows))
        self.assertEqual(order.size(order.admit(rows))["calls"], 6)

    def test_rejects_bad_input(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                order.read(workbook(folder, [(ROWS[0][0], "1", -1.0)]))
        with self.assertRaises(ValueError):
            order.admit([("Anna_12_Meow_1.wav", "1", 1.0)])
        with self.assertRaises(ValueError):
            order.run(__file__)  # not the pinned workbook

    def test_dates_join_cats(self):
        self.assertEqual(order.homes({("a", "0101"), ("b", "0101"), ("b", "0202"), ("c", "0202"), ("d", "0303")}),
                         {"a": "a", "b": "a", "c": "a", "d": "d"})


@unittest.skipIf(np is None, "needs experiments/cat_call_order_requirements.txt")
class Scoring(unittest.TestCase):
    def setUp(self):
        self.draws, order.DRAWS = order.DRAWS, 300

    def tearDown(self):
        order.DRAWS = self.draws

    def recordings(self, change, seed=1):
        rng = np.random.default_rng(seed)
        return [{"cat": cat, "home": cat // 3, "duration": np.exp(rng.normal(0, 0.3, n) + change * np.linspace(-0.5, 0.5, n)),
                 "lengthy": [False] * n} for cat in range(12) for n in (4, 7, 9)]

    def test_verdicts(self):
        flat, strong = self.recordings(0.0), self.recordings(2.0)
        self.assertTrue(order.verdict(order.test(flat)).startswith("supported"))
        self.assertTrue(order.verdict(order.test(strong)).startswith("contradicted"))
        self.assertLess(order.permutation_p(strong), 0.01)
        self.assertTrue(order.verdict({"bootstrap_ci95": [0.3, 0.5], "signflip_ci95": None}).startswith("inconclusive"))
        self.assertTrue(order.verdict({"bootstrap_ci95": [0.3, 0.5], "signflip_ci95": [0.2, 0.6]}).startswith("inconclusive"))

    def test_planting_and_percent(self):
        flat = self.recordings(0.0)
        self.assertGreater(order.estimate(order.planted(flat, 1.25)), order.estimate(flat))
        exact = [{**r, "duration": 1.25 ** np.linspace(-0.5, 0.5, len(r["duration"]))} for r in flat]
        self.assertAlmostEqual(order.percent(exact, order.log_slope)["estimate"], 25.0, places=6)
        self.assertAlmostEqual(order.estimate(exact), 1.0)

    def test_score_runs(self):
        result = order.score([{**r, "lengthy": [i == 0 for i in range(len(r["duration"]))]}
                              for r in self.recordings(0.0, seed=2)])
        self.assertEqual(result["check_c2_without_length_labels"]["eligible"]["calls"], 12 * 17)
        self.assertEqual(result["check_c1_shared_homes"]["units"], 4)


if __name__ == "__main__":
    unittest.main()
