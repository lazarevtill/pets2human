"""Synthetic checks of the T-50 blind reimplementation (no real data)."""

import tempfile
import unittest
import zipfile
from pathlib import Path

try:
    from experiments import t50_whine_identity_reimpl as study
    np = study.np
except ImportError:  # the offline CI has no numpy
    np = None
MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
RELS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def tiny_xlsx(path):
    parts = {
        "xl/workbook.xml": f'<workbook xmlns="{MAIN}" xmlns:r="{RELS}"><sheets>'
                           '<sheet name="S" sheetId="1" r:id="rId1"/></sheets></workbook>',
        "xl/_rels/workbook.xml.rels": '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
                                      'relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml"/>'
                                      '</Relationships>',
        "xl/sharedStrings.xml": f'<sst xmlns="{MAIN}"><si><t>identity</t></si><si><t>day</t></si>'
                                '<si><t>NA</t></si></sst>',
        "xl/worksheets/sheet1.xml": f'<worksheet xmlns="{MAIN}"><sheetData>'
                                    '<row r="1"><c r="A1" t="s"><v>0</v></c><c r="C1" t="s"><v>1</v></c></row>'
                                    '<row r="2"><c r="A2" t="inlineStr"><is><t>p1</t></is></c>'
                                    '<c r="C2"><v>2.5</v></c></row>'
                                    '<row r="3"><c r="A3" t="s"><v>2</v></c></row>'
                                    '<row r="4"></row></sheetData></worksheet>',
    }
    with zipfile.ZipFile(path, "w") as z:
        for name, text in parts.items():
            z.writestr(name, text)


def synthetic(n=12, f=5, identity=1.0, seed=0, drop=(3, 2)):
    rng = np.random.default_rng(seed)
    voice = rng.normal(size=(n, f)) * identity
    X = voice[:, None, :] + rng.normal(size=(n, study.DAYS, f))
    X[drop] = np.nan
    return X


@unittest.skipIf(np is None, "numpy not installed")
class Reader(unittest.TestCase):
    def test_cells(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "t.xlsx"
            tiny_xlsx(p)
            header, rows = study.read_xlsx(p)
        self.assertEqual(header, ["identity", "", "day"])
        self.assertEqual(rows, [["p1", None, 2.5], ["NA", None, None]])
        self.assertIsNone(study.number("NA"))
        self.assertIsNone(study.number(float("nan")))
        self.assertEqual(study.number("1.5"), 1.5)


@unittest.skipIf(np is None, "numpy not installed")
class Scoring(unittest.TestCase):
    def test_normalize_removes_cells_and_clips(self):
        rng = np.random.default_rng(1)
        cell = np.repeat(np.arange(4), 10)
        raw = rng.normal(size=(40, 2)) + cell[:, None] * 100.0
        raw[0, 0] = 1e6
        z = study.normalize(raw, cell)
        self.assertLessEqual(np.abs(z).max(), 3.0)
        self.assertEqual(z[0, 0], 3.0)
        self.assertTrue(np.allclose(study.normalize(raw, cell, clip=None).std(0), 1.0))

    def test_swap_rule_and_ties(self):
        M = np.array([[0.0, 2.0, 1.0], [2.0, 0.0, 5.0], [1.0, 3.0, 2.0]])
        O, tie = study.swap_outcomes(M)
        self.assertEqual(O[0, 1], 1.0)   # 0 + 0 < 2 + 2
        self.assertEqual(O[0, 2], 0.5)   # 0 + 2 == 1 + 1
        self.assertEqual(O[1, 2], 1.0)   # 0 + 2 < 5 + 3
        self.assertTrue(tie[0, 2])

    def test_counts_and_signal(self):
        n = 12
        X = synthetic(n)
        S, N, _ = study.pair_tables(X)
        pairs = n * (n - 1) // 2
        self.assertEqual(N.sum(), 3 * pairs + (n - 1) * (n - 2) // 2)
        self.assertGreater(study.accuracy(S, N), 0.8)
        S6, N6, _ = study.pair_tables(X, min_rows=3)
        self.assertEqual(N6.sum(), 4 * (n - 1) * (n - 2) // 2)
        null = [study.accuracy(*study.pair_tables(synthetic(n, identity=0.0, seed=s))[:2]) for s in range(30)]
        self.assertLess(abs(np.mean(null) - 0.5), 0.05)

    def test_relabel_keeps_rows_and_gaps(self):
        X = synthetic()
        groups = [(np.arange(X.shape[0]), d) for d in range(study.DAYS)]
        Y = study.relabel(X, groups, study.draw_perms(X, groups, np.random.default_rng(2)))
        self.assertTrue(np.array_equal(np.isnan(X), np.isnan(Y)))
        for d in range(study.DAYS):
            a, b = X[:, d], Y[:, d]
            self.assertTrue(np.allclose(np.sort(a[~np.isnan(a)]), np.sort(b[~np.isnan(b)])))

    def test_top1_and_bootstrap(self):
        X = synthetic(identity=5.0)
        credit, rows, chance = study.top1(X)
        self.assertEqual(rows, 4 * 12 - 1)
        self.assertGreater(credit / rows, 0.8)
        self.assertAlmostEqual(chance, (3 * 12 / 12 + 11 / 11) / 47)
        S, N, _ = study.pair_tables(X)
        ones = np.ones((1, 12))
        self.assertAlmostEqual(study.boot_stat(ones, S, N)[0], study.accuracy(S, N))

    def test_verdict(self):
        self.assertEqual(study.verdict(0.001, 0.94, 0.99), "supported within scope")
        self.assertEqual(study.verdict(0.2, 0.4, 0.55), "contradicted")
        self.assertEqual(study.verdict(0.2, 0.4, 0.7), "inconclusive")


if __name__ == "__main__":
    unittest.main()
