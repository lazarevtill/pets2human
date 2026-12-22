"""Checks for experiments/puppy_pheromone_heldout.py on synthetic sessions only."""

import tempfile
import unittest
import zipfile
from pathlib import Path

try:
    import numpy as np
except ModuleNotFoundError as exc:
    if exc.name not in {"numpy"}:
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import puppy_pheromone_heldout as t54

CONDITIONS = ["CONTROL", "HARNESS", "PHEROMONE", "BOTH"]


def synthetic(effect, n_puppies=12, n_litters=4, seed=1):
    """Session records in the shape `sessions()` returns; shimmer lower by `effect` with pheromone."""
    g = np.random.default_rng(seed)
    rows = []
    for p in range(n_puppies):
        base = g.normal(8, 1)
        for day, c in zip(g.permutation(4) + 1, CONDITIONS):
            feats = {k: float(g.normal()) for k in t54.FEATURES}
            feats["shimmer"] = base - effect * (c in t54.PHEROMONE) + g.normal(0, 0.3)
            feats["f0_mean"] = 600 - 40 * (c in t54.HARNESS) + g.normal(0, 5)
            rows.append({"puppy": str(p), "litter": p % n_litters, "condition": c, "day": int(day), **feats})
    return rows


class Helpers(unittest.TestCase):
    def test_within_auc(self):
        self.assertEqual(t54.within_auc([3, 4], [1, 2]), 1.0)
        self.assertEqual(t54.within_auc([1], [1, 0]), 0.75)

    def test_exact_sign_flip(self):
        r = t54.exact_sign_flip([1.0, 2.0, 3.0])
        self.assertAlmostEqual(r["p"], 2 / 8)  # only all-plus and all-minus are as extreme

    def test_sign_flip_null_and_effect(self):
        self.assertGreater(t54.sign_flip([1.0, -1.0, 2.0, -2.0], np.random.default_rng(0))["p"], 0.5)
        self.assertLess(t54.sign_flip(np.ones(15), np.random.default_rng(0))["p"], 0.001)

    def test_read_xlsx(self):
        sheet = ('<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'
                 '<row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c></row>'
                 '<row r="2"><c r="A2" t="s"><v>2</v></c><c r="B2"><v>1.5</v></c></row>'
                 '<row r="3"><c r="A3" t="s"><v>2</v></c></row></sheetData></worksheet>')
        strings = ('<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                   '<si><t>condition</t></si><si><t>shimmer_local</t></si><si><t>BOTH</t></si></sst>')
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "t.xlsx"
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("xl/worksheets/sheet1.xml", sheet)
                z.writestr("xl/sharedStrings.xml", strings)
            rows = t54.read_xlsx(path)
        self.assertEqual(rows, [{"condition": "BOTH", "shimmer_local": "1.5"}, {"condition": "BOTH"}])


class Analysis(unittest.TestCase):
    def test_planted_effect_is_found(self):
        r = t54.analyze(synthetic(effect=1.5))
        self.assertLess(r["test1_shimmer_pheromone_minus_other"]["mean"], -1)
        self.assertLess(r["test1_shimmer_pheromone_minus_other"]["p"], 0.001)
        self.assertLess(r["test2_f0_harness_minus_other"]["mean"], -30)
        self.assertGreater(r["test4_shimmer_readability_in_sample"]["mean_within_puppy_auc"], 0.9)
        self.assertEqual(r["control6_litter"]["n"], 4)

    def test_no_effect_and_missing_session(self):
        rows = synthetic(effect=0.0, seed=3)
        rows[0]["shimmer"] = None  # a session without whines keeps its puppy, with fewer pairs
        r = t54.analyze(rows)
        self.assertEqual(r["test1_shimmer_pheromone_minus_other"]["n"], 12)
        self.assertGreater(r["test1_shimmer_pheromone_minus_other"]["p"], 0.05)
        self.assertEqual(r["counts"]["sessions_all_six_features"], 47)


if __name__ == "__main__":
    unittest.main()
