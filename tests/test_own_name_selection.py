import itertools
import random
import statistics
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from experiments import own_name_selection as o

try:
    import scipy  # noqa: F401
except ImportError:
    scipy = None

NS = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'


def brute(d):
    obs = abs(sum(d)) - 1e-12
    pats = list(itertools.product((1, -1), repeat=len(d)))
    return sum(abs(sum(s * x for s, x in zip(p, d))) >= obs for p in pats) / len(pats)


def workbook(path, rows):
    """A one-sheet XLSX with shared strings, as the published file is built."""
    strings, cells = [], []
    for i, row in enumerate(rows, 1):
        xs = []
        for j, v in enumerate(row):
            ref = f"{chr(65 + j)}{i}"
            if isinstance(v, str):
                strings.append(v)
                xs.append(f'<c r="{ref}" t="s"><v>{len(strings) - 1}</v></c>')
            elif v is not None:
                xs.append(f'<c r="{ref}"><v>{v}</v></c>')
        cells.append(f'<row r="{i}">{"".join(xs)}</row>')
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("xl/workbook.xml", f'<workbook {NS} xmlns:r="http://schemas.openxmlformats.org/'
                   'officeDocument/2006/relationships"><sheets><sheet name="Expt1" sheetId="1" '
                   'r:id="rId1"/></sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/'
                   'package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml"/>'
                   '</Relationships>')
        z.writestr("xl/sharedStrings.xml", f'<sst {NS}>' + "".join(f"<si><t>{s}</t></si>" for s in strings)
                   + "</sst>")
        z.writestr("xl/worksheets/sheet1.xml", f'<worksheet {NS}><sheetData>{"".join(cells)}</sheetData>'
                   "</worksheet>")


class OwnNameSelection(unittest.TestCase):
    def test_exact_sign_flip_matches_enumeration(self):
        rng = random.Random(1)
        for n in (1, 5, 9):
            d = [rng.choice((-3, -1, 0, 1, 2, 7)) / 10 for _ in range(n)]
            p, method = o.signflip_p(d)
            self.assertEqual(method, "exact")
            self.assertAlmostEqual(p, brute(d))

    def test_off_grid_scores_fall_back_to_random_flips(self):
        d = [0.1234567, -0.05, 0.31, 0.2, 0.017, 0.4]
        with mock.patch.object(o, "FLIPS", 20000):
            p, method = o.signflip_p(d)
        self.assertNotEqual(method, "exact")
        self.assertAlmostEqual(p, brute(d), delta=0.015)

    def test_reader_averages_raters_and_joins_ids_that_differ_in_case(self):
        head = [["Cat ID", "Stimuli", "Response Magnitude", None, None],
                [None, None, "Rater 1", "Rater 2", "Average"]]
        body = [["Tama", f"Noun {k}", 2, 1, 1.5] for k in range(1, 5)] + [["tama", "Test Cat's Name", 3, 2, 2.5]]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "t.xlsx"
            workbook(path, head + body)
            cats, raters = o.cats_from_sheet(o.read_xlsx(path)["Expt1"])
            self.assertEqual((len(cats), raters, cats[0]["y"]), (1, 2, [1.5, 1.5, 1.5, 1.5, 2.5]))
            body[0][4] = 1.0
            workbook(path, head + body)
            with self.assertRaises(ValueError):
                o.cats_from_sheet(o.read_xlsx(path)["Expt1"])

    def test_owner_pairing_is_by_position_and_refuses_a_shuffled_table(self):
        rows = [["A", "x", "Male", "3", "Mongrel", "o1", "Female"], ["Bb", "y", "Female", "2", "Mix", "o2", "Male"]]
        self.assertEqual(o.pair_owners(rows, ["a", "b"]), ["o1", "o2"])  # 'Bb' is a spelling variant of 'b'
        with self.assertRaises(ValueError):
            o.pair_owners(rows, ["bb", "a"])

    @unittest.skipIf(scipy is None, "needs experiments/own_name_selection_requirements.txt")
    def test_selection_alone_makes_a_rebound_and_a_planted_one_is_found(self):
        rng = random.Random(2)
        flat = [{"y": [min(3, max(0, 1.2 + rng.gauss(0, 0.5))) for _ in range(5)]} for _ in range(16)]
        runs = o.simulate(flat, "plateau", runs=2000)
        summary = o.null_summary(runs, observed=0.0)
        self.assertGreater(summary["expected_rebound"], 0.1)  # regression to the mean
        self.assertGreater(summary["share_published_analysis_reports_rebound"],
                           2 * summary["share_all_cat_paired_t_reports_rebound"])
        self.assertLess(summary["share_all_cat_paired_t_reports_rebound"], 0.05)
        planted = [c["y"][3] + 0.6 + rng.gauss(0, 0.2) for c in flat]
        d = [p - c["y"][3] for p, c in zip(planted, flat)]
        self.assertLess(o.signflip_p([round(x, 1) for x in d])[0], 0.01)
        self.assertGreater(statistics.fmean(d), 0.4)


if __name__ == "__main__":
    unittest.main()
