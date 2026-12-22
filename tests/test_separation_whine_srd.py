import unittest

try:
    import numpy as np
    import pandas as pd

    from experiments import separation_whine_srd as s
except ImportError:
    s = None


def frame(n=6):
    row = {"Dog ID": None, "breed": "x", "mixed": "mixed", "sex": "Male", "neut": "Yes", "SRD": "No",
           "age": 3.0, "trauma": "no", "whining": "yes", "f0 whines": 1.0, "g0 whines": 0.0,
           "number of f0 whines": 10.0, "NLP occurrence": 1.0, "NLP ratio": 0.2, "HNR": 3.0,
           "jitter": 0.3, "entropy": -3.0, **{pc: 0.1 for pc in s.PCS}}
    d = pd.DataFrame([row] * n)
    d["Dog ID"] = range(n)
    return d


@unittest.skipIf(s is None, "needs experiments/separation_whine_srd_requirements.txt")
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


if __name__ == "__main__":
    unittest.main()
