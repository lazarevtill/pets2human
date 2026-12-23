"""Checks for experiments/puppy_pheromone_heldout.py on synthetic sessions only."""

import importlib
import importlib.util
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


class VerdictRule(unittest.TestCase):
    def test_frozen_rule(self):
        for args, expected in [((0.80, [0.70, 0.90], [0.05, 0.30]), "supported"),
                               ((0.80, [0.70, 0.90], [0.00, 0.30]), "inconclusive"),
                               ((0.60, [0.51, 0.70], [0.01, 0.20]), "supported"),
                               ((0.59, [0.55, 0.65], [0.05, 0.30]), "falsified"),
                               ((0.65, [0.50, 0.80], [0.05, 0.30]), "falsified"),
                               ((0.20, [0.10, 0.30], [-0.50, -0.10]), "falsified")]:
            self.assertEqual(t54.verdict(*args), expected, args)


@unittest.skipUnless(importlib.util.find_spec("sklearn"), "needs scikit-learn")
class Primary(unittest.TestCase):
    def test_planted_effect_is_supported(self):
        rows = synthetic(effect=1.5)
        rows[0]["shimmer"] = None
        r = t54.primary(rows, permutations=20)
        self.assertEqual(r["counts"], {"sessions": 47, "pheromone_sessions": 24, "puppies": 12,
                                       "litters_held_out_in_turn": 4})
        self.assertGreater(r["acoustic"]["mean_within_puppy_auc"], 0.9)
        self.assertEqual(sum(r["acoustic"]["puppies_by_auc"].values()), 12)
        self.assertEqual(r["verdict"], "supported")
        self.assertEqual(r["sensitivity_day_only_all_sessions"]["sessions"], 48)
        self.assertEqual(r["added_control_label_permutation"]["p_one_sided"], 1 / 21)

    def test_no_effect_is_not_supported_and_chance_is_half(self):
        r = t54.primary(synthetic(effect=0.0, n_puppies=16, seed=3), permutations=150)
        self.assertNotEqual(r["verdict"], "supported")
        null = r["added_control_label_permutation"]
        self.assertLess(abs(null["chance_mean"] - 0.5), 4 * null["chance_sd"] / 150 ** 0.5)

    def test_effect_that_day_order_also_explains_is_not_supported(self):
        rows = synthetic(effect=1.5)
        for r in rows:
            r["day"] = CONDITIONS.index(r["condition"]) + 1
        r = t54.primary(rows, permutations=2)
        self.assertEqual(r["day_only"]["mean_within_puppy_auc"], 1.0)
        self.assertEqual(r["verdict"], "inconclusive")

    def test_held_out_labels_never_reach_their_own_scores(self):
        rows = synthetic(effect=1.5)
        y, puppy, litter, _ = t54.design(rows)
        x = t54.centred_features(rows, puppy)
        flipped = np.where(litter == 0, 1 - y, y)
        before, after = t54.litter_out_scores(x, y, litter), t54.litter_out_scores(x, flipped, litter)
        np.testing.assert_array_equal(before[litter == 0], after[litter == 0])
        self.assertFalse(np.array_equal(before[litter != 0], after[litter != 0]))

    def test_days_with_equal_label_counts_tie(self):
        rows = [{"puppy": str(p), "litter": p % 4, "condition": c, "day": d + 1, **dict.fromkeys(t54.FEATURES, 0.0)}
                for p in range(16) for d, c in enumerate(np.roll(CONDITIONS, p // 4))]
        y, puppy, litter, days = t54.design(rows)  # each litter holds all four orders, so every day is half pheromone
        aucs = t54.aucs_by_puppy(t54.litter_out_scores(days, y, litter), y, puppy)
        np.testing.assert_array_equal(aucs, np.full(16, 0.5))

    def test_permutation_keeps_each_puppys_class_counts(self):
        y, puppy, _, _ = t54.design(synthetic(effect=0.0)[1:])
        g = np.random.default_rng(0)
        shuffled = [t54.permute_within(y, puppy, g) for _ in range(5)]
        for s in shuffled:
            for p in np.unique(puppy):
                self.assertEqual(s[puppy == p].sum(), y[puppy == p].sum())
        self.assertTrue(any(not np.array_equal(s, y) for s in shuffled))

    def test_litter_bootstrap_resamples_whole_litters(self):
        values, litter = np.array([1.0, 1.0, 1.0, 0.0]), np.array([0, 0, 0, 1])
        self.assertEqual(t54.litter_boot_ci(values, litter, np.random.default_rng(0)), [0.0, 1.0])
        self.assertEqual(t54.litter_boot_ci(values[:3], litter[:3], np.random.default_rng(0)), [1.0, 1.0])

    def test_paired_by_litter_matches_the_primary_mean(self):
        rows = synthetic(effect=1.5)
        paired, primary = t54.paired_by_litter(rows), t54.primary(rows, permutations=2)
        self.assertAlmostEqual(paired["mean"], primary["acoustic_minus_day_only"]["mean"])
        self.assertEqual(paired["litters"], 4)
        low, high = paired["ci95_litter_bootstrap"]
        self.assertTrue(low <= paired["mean"] <= high)

    def test_the_self_check_imports_without_running(self):
        if importlib.util.find_spec("scipy") is None:
            self.skipTest("needs scipy")
        importlib.import_module("experiments.puppy_pheromone_heldout_check")


if __name__ == "__main__":
    unittest.main()
