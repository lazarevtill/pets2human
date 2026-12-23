import tempfile
import unittest
import zipfile
from pathlib import Path

try:
    import numpy as np
    from experiments import ext_growl_weight as e
except ModuleNotFoundError as exc:
    if exc.name not in {"numpy", "scipy"}:
        raise
    e = None

WB = ('<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
      '<sheet name="private" sheetId="1" r:id="rId1"/><sheet name="acoust" sheetId="2" r:id="rId2"/>'
      '</sheets></workbook>')
RELS = ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Target="worksheets/sheet1.xml"/>'
        '<Relationship Id="rId2" Target="/xl/worksheets/sheet2.xml"/></Relationships>')
SST = ('<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
       '<si><t>secret name</t></si><si><t>dF</t></si><si><r><t>do</t></r><r><t>g</t></r></si></sst>')
SHEET2 = ('<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'
          '<row r="1"><c r="A1" t="s"><v>1</v></c><c r="B1" t="s"><v>2</v></c>'
          '<c r="AA1" t="inlineStr"><is><t>far</t></is></c></row>'
          '<row r="2"><c r="A2"><v>1113.5</v></c><c r="C2"><v>7</v></c></row></sheetData></worksheet>')


def synthetic(rng, n=40, cue=-0.002, noise=0.15):
    """Growl table with 4 growls per dog, two per test; log weight falls with dF if cue < 0."""
    dog = np.repeat(np.arange(n), 4)
    true_df = rng.uniform(700, 1600, n)
    y = 3 + cue * (true_df - 1100) + rng.normal(0, noise, n)
    return {"dog": dog, "dF": true_df[dog] + rng.normal(0, 60, 4 * n),
            "pitchm": rng.uniform(80, 200, 4 * n), "cl": rng.uniform(0.3, 3, 4 * n),
            "w": np.exp(y)[dog], "group": np.array(["m", "f", "g", "f"] * n)[dog],
            "test": np.tile([1, 1, 2, 2], n)}


@unittest.skipIf(e is None, "needs experiments/ext_growl_weight_requirements.txt")
class GrowlWeight(unittest.TestCase):
    def test_reader_keeps_only_the_named_sheet_and_its_strings(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wb.xlsx"
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("xl/workbook.xml", WB)
                z.writestr("xl/_rels/workbook.xml.rels", RELS)
                z.writestr("xl/sharedStrings.xml", SST)
                z.writestr("xl/worksheets/sheet1.xml", SHEET2.replace("<v>1</v>", "<v>0</v>"))
                z.writestr("xl/worksheets/sheet2.xml", SHEET2)
            rows = e.read_sheet(path, "acoust")
        self.assertEqual(len(rows[0]), 27)
        self.assertEqual(rows[0][:3] + rows[0][26:], ["dF", "dog", None, "far"])
        self.assertEqual(rows[1][:3], ["1113.5", None, "7"])
        self.assertNotIn("secret name", sum(rows, []))

    def test_vectorized_leave_one_out_matches_refits(self):
        rng = np.random.default_rng(0)
        X, y = rng.normal(size=(12, 3)), rng.normal(size=12)
        m = rng.integers(1, 4, 12).astype(float)  # bootstrap copies
        for alpha in (0.0, 1.0):
            a, b, base = e.loo_coefs(X, y, m, alpha)
            for i in range(12):
                keep = np.arange(12) != i
                Xr, yr = np.repeat(X[keep], m[keep].astype(int), 0), np.repeat(y[keep], m[keep].astype(int))
                mu, sd = Xr.mean(0), Xr.std(0)
                Z = (Xr - mu) / sd
                beta = np.linalg.solve(Z.T @ Z + alpha * np.eye(3), Z.T @ (yr - yr.mean())) / sd
                self.assertAlmostEqual(base[i], yr.mean())
                np.testing.assert_allclose(b[i], beta, atol=1e-10)
                self.assertAlmostEqual(a[i], yr.mean() - mu @ beta)

    def test_planted_cue_is_found_and_direction_read(self):
        g = synthetic(np.random.default_rng(1))
        res = e.analyse(e.dog_table(g), g, n_boot=200, n_perm=200)
        self.assertGreater(res["arms"]["dF"]["r2"], 0.5)
        self.assertEqual(e.decide(res)["verdict"], "supported within scope")
        self.assertEqual(e.decide(res)["direction"], "agrees with the classic cue")
        self.assertEqual(e.decide(res)["rivals"], {"pitch": "dF better", "length": "dF better"})

    def test_no_cue_meets_the_falsifier(self):
        g = synthetic(np.random.default_rng(2), cue=0.0)
        res = e.analyse(e.dog_table(g), g, n_boot=200, n_perm=200)
        self.assertLessEqual(res["arms"]["dF"]["r2"], 0.05)
        self.assertNotEqual(e.decide(res)["verdict"], "supported within scope")

    def test_weight_must_be_constant_within_dog(self):
        g = synthetic(np.random.default_rng(3))
        g["w"][0] += 1
        with self.assertRaises(ValueError):
            e.dog_table(g)


if __name__ == "__main__":
    unittest.main()
