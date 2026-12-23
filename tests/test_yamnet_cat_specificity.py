import unittest

try:
    import numpy as np
    from experiments import yamnet_cat_specificity as y
except ModuleNotFoundError:
    np = None


@unittest.skipIf(np is None, "needs numpy")
class YamnetCatSpecificity(unittest.TestCase):
    def test_clopper_pearson(self):
        self.assertEqual(y.clopper_pearson(0, 15), [0.0, round(1 - 0.025 ** (1 / 15), 4)])
        self.assertEqual(y.clopper_pearson(15, 15), [round(0.025 ** (1 / 15), 4), 1.0])
        try:
            from scipy.stats import binomtest
        except ModuleNotFoundError:
            return
        for k, n in [(1, 6), (3, 15), (2, 9), (7, 15)]:
            ci = binomtest(k, n).proportion_ci(method="exact")
            self.assertEqual(y.clopper_pearson(k, n), [round(ci.low, 4), round(ci.high, 4)])

    def test_item_flags_ties_and_robust_views(self):
        s = np.zeros((3, 5))
        s[0, :2] = .5  # Meow and Purr tie in the one qualifying window
        s[1:, 1] = .08  # Purr below 0.1, above 0.05
        s[:, 4] = .3
        r = y.item(s)
        self.assertEqual((r["named"], r["tie"], r["named_if_tie_went_other_way"]), ("Meow", True, "Purr"))
        self.assertEqual(r["named_threshold_0.05"], "Purr")  # mean over three windows: Purr .22, Meow .17
        self.assertEqual(r["named_threshold_0.2"], "Meow")
        self.assertEqual((r["qualifying_windows"], r["windows_topped_by_named"], r["cat_over_threshold"]), (1, 1, True))
        self.assertEqual(y.item(np.zeros((2, 5)))["named"], "none")

    def test_top_classes_skip_the_cat_family(self):
        full = np.zeros((2, 521))
        full[:, 78], full[:, 0], full[:, 500], full[:, 3] = .9, .5, .4, .3
        names = [f"c{i}" for i in range(521)]
        r = y.item(full[:, y.ROWS], full, names)
        self.assertEqual(list(r["top3_other_classes_mean"]), ["c0", "c500", "c3"])
        self.assertEqual(r["named"], "Meow")

    def test_bars_and_worst_case_failures(self):
        row = lambda named, cat=True: {"item": "x", "named": named, "cat_over_threshold": cat, "tie": False}
        primary = [row("Meow"), row("none"), row("none"), row("Hiss"), row("none"), row("none")]
        secondary = [row("Purr"), row("Purr")] + [row("none")] * 7
        purrs = [row("Purr"), row("none"), row("none")]
        v = y.verdicts(primary, secondary, purrs)
        self.assertEqual((v["primary_named_meow_or_purr"], v["secondary_named_meow_or_purr"]), (1, 2))
        self.assertTrue(v["primary_verdict"].startswith("specificity not contradicted (weak"))
        self.assertEqual(v["q23_gate"], "weakly cleared for these call types")
        self.assertEqual(v["sensitivity_note"], "poor on short stimuli")
        primary[1] = {"item": "x", "named": y.FAILED}  # a decode failure counts as named
        v = y.verdicts(primary, secondary, purrs)
        self.assertTrue(v["primary_verdict"].startswith("falsifier met"))
        self.assertTrue(v["q23_gate"].startswith("blocked"))
        quiet = [row("none", cat=False)] * 6
        self.assertIn("uninformative", y.verdicts(quiet, secondary, purrs)["primary_verdict"])
        self.assertIn("uninformative", y.verdicts(quiet, secondary, purrs)["q23_gate"])
        secondary[2] = row("Meow")
        self.assertEqual(y.verdicts(quiet, secondary, purrs)["secondary_verdict"], "counts against specificity")
        r = y.robustness(primary, secondary, purrs)
        self.assertEqual(r["cat_over_threshold"]["primary"], 5)

    def test_stimulus_path_stops_before_any_input(self):
        with self.assertRaisesRegex(ValueError, "no documented basis"):
            y.run(["missing", "missing", "stimuli.zip", "missing", "missing"])

    def test_blocked_secondary_arm(self):
        row = lambda named: {"item": "x", "named": named, "named_window_vote": named, "cat_over_threshold": True,
                             "tie": False}
        primary = [row("Meow"), row("Meow")] + [row("none")] * 4
        v = y.verdicts(primary, None, None)
        self.assertEqual(v["secondary_verdict"], y.S79_BLOCKED)
        self.assertTrue(v["q23_gate"].startswith("blocked"))  # the primary alone fails its bar
        self.assertNotIn("secondary_named_meow_or_purr", v)
        primary[1] = row("none")
        self.assertEqual(y.verdicts(primary, None, None)["q23_gate"], "not decided: S79 arm blocked")
        r = y.robustness(primary, None, None)
        self.assertEqual(r["named_window_vote"], {"primary_named_meow_or_purr": 1})
        self.assertEqual(r["cat_over_threshold"], {"primary": 6, "named_among_non_target_with_cat": ["Meow"] + ["none"] * 5})
