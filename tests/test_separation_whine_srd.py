import json
import tempfile
import unittest
from unittest import mock

try:
    import joblib  # noqa: F401
    import numpy as np
    import openpyxl  # noqa: F401
    import pandas as pd
    import scipy  # noqa: F401
    from sklearn.metrics import roc_auc_score
except ModuleNotFoundError as exc:
    if exc.name not in {"joblib", "numpy", "openpyxl", "pandas", "scipy", "sklearn"}:
        raise
    raise unittest.SkipTest("needs experiments/separation_whine_srd_requirements.txt") from exc

from experiments import separation_whine_srd as s
from experiments import separation_whine_srd_recheck as second


def frame(n=6):
    row = {"Dog ID": None, "breed": "x", "mixed": "mixed", "sex": "Male", "neut": "Yes", "SRD": "No",
           "age": 3.0, "trauma": "no", "whining": "yes", "f0 whines": 1.0, "g0 whines": 0.0,
           "number of f0 whines": 10.0, "NLP occurrence": 1.0, "NLP ratio": 0.2, "HNR": 3.0,
           "jitter": 0.3, "entropy": -3.0, **{pc: 0.1 for pc in s.PCS}}
    d = pd.DataFrame([row] * n)
    d["Dog ID"] = range(n)
    return d


class SeparationWhineAudit(unittest.TestCase):
    def test_each_dog_is_excluded_once_by_its_first_failing_rule(self):
        d = frame(7)
        d.loc[0, "SRD"] = np.nan
        d.loc[0, "age"] = np.nan  # also lacks age; counted only under SRD
        d.loc[1, "PC2: escape"] = np.nan
        d.loc[2, "f0 whines"] = 0.0
        d.loc[3, "jitter"] = np.nan
        d.loc[4, "SRD"] = "Yes"
        d.loc[5, "whining"] = "wav missing"
        d.loc[6, ["f0 whines", "whining"]] = [np.nan, "wav missing"]  # blank f0 cell, not 0
        primary, every, excluded = s.prepare(d)
        per = {c: int(c == "jitter") for c in s.WHINE}
        self.assertEqual(excluded, {"SRD missing": 1, "age, sex, neuter or behaviour score missing": 1,
                                    "of which f0 cell blank": 1, "f0 whines not 1": 2,
                                    "of which missing, per measure": per, "a whine measure missing": 1})
        self.assertEqual(sorted(primary["srd"]), [0.0, 1.0])
        # the presence check keeps dogs without f0 whines or whine measures, but not "wav missing"
        self.assertEqual(len(every), 3)

    def test_hnr_summary_counts_the_dropped_dogs_and_ignores_the_label(self):
        d = frame(5)
        d.loc[0, "HNR"] = np.nan
        d.loc[1, ["HNR", "jitter"]] = np.nan
        d.loc[[0, 1], "number of f0 whines"] = 2.0
        d.loc[[0, 2], "NLP occurrence"] = 0.0
        d.loc[3, "f0 whines"] = 0.0  # fails an earlier rule, so not described
        d.loc[3, "HNR"] = np.nan
        h = s.hnr_exclusion(s.columns(d))
        self.assertEqual(h, {"dogs_with_f0_whines": 4, "of_which_hnr_missing": 2, "passing_first_three_rules": 4,
                             "hnr_missing_only": 1,
                             "hnr_missing": {"dogs": 2, "median_f0_whines": 2.0, "nlp_yes": 1},
                             "hnr_present": {"dogs": 2, "median_f0_whines": 10.0, "nlp_yes": 1},
                             "eligible_without_nlp": 1, "check7_dogs": 3})
        d["SRD"] = "Yes"
        self.assertEqual(s.hnr_exclusion(s.columns(d)), h)

    def test_unknown_levels_and_non_binary_nlp_stop_the_audit(self):
        d = frame(2)
        d.loc[0, "SRD"] = "maybe"
        with self.assertRaises(ValueError):
            s.prepare(d)
        d = frame(2)
        d.loc[0, "NLP occurrence"] = 2.0
        with self.assertRaises(ValueError):
            s.prepare(d)

    def test_stop_rule_needs_sixty_dogs_and_ten_per_class(self):
        d = frame(70)
        d.loc[:9, "SRD"] = "Yes"
        self.assertTrue(s.audit(d)["stop_rule_passes"])
        d.loc[9, "SRD"] = "No"
        self.assertFalse(s.audit(d)["stop_rule_passes"])
        self.assertFalse(s.audit(frame(59))["stop_rule_passes"])


def table(n=90, signal=0.0, seed=1):
    """A synthetic table with random inputs; `signal` moves the whine count with the answer."""
    rng = np.random.default_rng(seed)
    d = frame(n)
    yes = np.arange(n) % 2
    d["SRD"] = np.where(yes, "Yes", "No")
    d["sex"] = rng.choice(["Male", "Female"], n)
    d["neut"] = rng.choice(["Yes", "No"], n)
    d["whining"] = rng.choice(["yes", "no"], n)
    d["age"] = rng.uniform(1, 12, n)
    for c in s.PCS + ["HNR", "jitter", "entropy"]:
        d[c] = rng.normal(size=n)
    d["NLP occurrence"] = rng.integers(0, 2, n).astype(float)
    d["NLP ratio"] = rng.uniform(size=n)
    d["number of f0 whines"] = np.round(np.exp(3 + rng.normal(size=n) + signal * yes))
    return d


class SeparationWhineScoring(unittest.TestCase):
    def setUp(self):
        small = {"REPEATS": 2, "DRAWS": 200, "SHUFFLES": 4, "REFITS": 10, "JOBS": 1}
        for name, value in small.items():
            patch = mock.patch.object(s, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def test_auc_and_interval_match_a_direct_count(self):
        rng = np.random.default_rng(3)
        y = np.array([1] * 12 + [0] * 15)
        p = np.round(rng.uniform(size=(2, 27)) + 0.2 * y, 1)  # rounding makes ties
        q = np.round(rng.uniform(size=(2, 27)), 1)
        w = s.wins(p, y)
        np.testing.assert_allclose(w.mean(axis=(1, 2)), [roc_auc_score(y, r) for r in p])
        # Amendment 2 by hand: the same resampled dogs in every repeat, then the mean over repeats
        rng, draws = np.random.default_rng(s.SEED), []
        yes = rng.multinomial(12, np.full(12, 1 / 12), 200)
        no = rng.multinomial(15, np.full(15, 1 / 15), 200)
        for a, b in zip(yes, no):
            dogs = np.repeat(np.arange(27), np.r_[a, b])
            draws.append(np.mean([roc_auc_score(y[dogs], r[dogs]) - roc_auc_score(y[dogs], v[dogs])
                                  for r, v in zip(p, q)]))
        np.testing.assert_allclose(s.interval(w - s.wins(q, y)), np.percentile(draws, [2.5, 97.5]))

    def test_a_held_out_dog_never_shapes_its_own_model(self):
        d, _, _ = s.prepare(table())
        x, y = s.inputs(d, s.BASE), d["srd"].to_numpy(int)
        moved = x.copy()
        moved[0] += 50
        before, after = s.out_of_fold(x, y), s.out_of_fold(moved, y)
        self.assertFalse(np.isnan(before).any())
        unchanged = np.isclose(before, after, atol=1e-12)
        self.assertFalse(unchanged[:, 0].any())
        # only the 17 other dogs of the same held-out fold keep their prediction
        self.assertEqual(unchanged.sum(axis=1).tolist(), [17, 17])

    def test_whine_count_enters_as_log_one_plus_count(self):
        d = pd.DataFrame({"age": [1.0], "number of f0 whines": [9.0]})
        np.testing.assert_allclose(s.inputs(d, ["age", "number of f0 whines"]), [[1.0, np.log(10)]])
        self.assertEqual(d.loc[0, "number of f0 whines"], 9.0)

    def test_verdict_follows_the_frozen_table(self):
        self.assertEqual(s.verdict(0.05, 0.001, 0.2), "Supported")
        self.assertEqual(s.verdict(0.08, 0.0, 0.2), "Inconclusive")
        self.assertEqual(s.verdict(0.04, 0.01, 0.05), "Inconclusive")
        self.assertEqual(s.verdict(0.04, 0.01, 0.049), "Contradicted")
        self.assertEqual(s.verdict(-0.1, -0.2, 0.01), "Contradicted")

    def test_a_planted_signal_is_found(self):
        r = s.score(table(signal=2.0))
        self.assertEqual((r["verdict"], r["falsifier_met"]), ("Supported", False))
        self.assertEqual(r["check1_label_shuffle"]["p_one_sided"], 0.2)  # none of 4 shuffles reaches it
        self.assertGreater(r["check2_out_of_bag_refit"]["delta_2.5_97.5"][0], 0)
        self.assertGreater(r["check5_whines_alone"]["auc"]["interval_95"][0], 0.5)
        self.assertLess(r["check4_nlp_occurrence_only"]["delta"]["mean"], r["primary"]["delta"]["mean"])

    def test_each_check_uses_its_own_dogs_and_only_aggregates_are_returned(self):
        d = table()
        d["Dog ID"] = [f"secret{i}" for i in range(90)]
        d.loc[:3, "HNR"] = np.nan          # back in check 7
        d.loc[4, ["HNR", "jitter"]] = np.nan  # not in check 7
        d.loc[5:7, "f0 whines"] = 0.0      # only in check 6
        d.loc[8, "whining"] = "wav missing"  # not in check 6
        r = s.score(d)
        self.assertEqual([r[k]["dogs"] for k in ("primary", "check5_whines_alone", "check6_whining_at_all",
                                                 "check7_without_hnr")], [82, 82, 89, 86])
        self.assertEqual(r["check3_regularisation"].keys(), {"C=0.1", "C=10"})
        text = json.dumps(r)
        self.assertNotIn("secret", text)
        self.assertLess(len(text), 5000)

    def test_too_few_dogs_stop_before_any_fit(self):
        with mock.patch.object(s, "fit", side_effect=AssertionError("fitted")):
            self.assertEqual(s.score(table(40))["verdict"], "Inconclusive")

    def test_simulated_answers_carry_the_chosen_gain_and_class_sizes(self):
        d, _, _ = s.prepare(table(200))
        xb, xf = s.inputs(d, s.BASE), s.inputs(d, s.BASE + s.WHINE)
        for gain, measured in ((0.0, []), (0.2, [])):
            for seed in range(12):
                y = s.planted(xb, xf, 0.5, 0.65, gain, np.random.default_rng(seed))
                self.assertEqual(y.sum(), 100)
                measured.append(s.simulate(xb, xf, 0.5, 0.65, gain, seed)[0])
            self.assertAlmostEqual(np.mean(measured), gain, delta=0.05)

    def test_the_fast_solver_agrees_with_the_frozen_model(self):
        d, _, _ = s.prepare(table(signal=0.5))
        x, y = s.inputs(d, s.BASE + s.WHINE), d["srd"].to_numpy(int)
        np.testing.assert_allclose(s.newton_out_of_fold(x, y), s.out_of_fold(x, y), atol=2e-3)

    def test_the_second_route_agrees_from_the_file_on(self):
        d = table(signal=0.5)
        d.loc[0, "HNR"] = np.nan
        d.loc[1, "SRD"] = np.nan
        d.loc[2, "f0 whines"] = 0.0
        d.loc[3, "PC5: sitting"] = np.nan
        with tempfile.NamedTemporaryFile(suffix=".xlsx") as f:
            d.to_excel(f.name, sheet_name="Dataset", index=False)
            dogs = [r for r in second.read(f.name) if r["f0"] and r["hnr"] is not None]
        a = s.compare(s.prepare(d)[0], s.BASE, s.BASE + s.WHINE)
        b = second.compare(dogs, lambda r: r["five"] + [r["hnr"]], folds=lambda y: second.same_folds(y)[:s.REPEATS])
        self.assertEqual((a["dogs"], a["srd_yes"]), (b["dogs"], b["srd_yes"]))
        self.assertEqual(a["dogs"], 86)
        for k in ("auc_baseline", "auc_full", "delta"):
            self.assertAlmostEqual(a[k]["mean"], b[k], delta=0.002)


if __name__ == "__main__":
    unittest.main()
