import unittest

try:
    import numpy as np
    import pandas as pd

    from experiments import t60_nlp_whine_count as t
except ImportError:
    t = None


@unittest.skipIf(t is None, "needs experiments/t60_nlp_whine_count_requirements.txt")
class NlpWhineCount(unittest.TestCase):
    def test_tied_counts_share_a_right_closed_stratum(self):
        counts = np.array([1, 1, 1, 2, 5, 5, 9, 30, 30, 30])
        s, edges = t.strata(counts, t.QUINTILES)
        for v in np.unique(counts):
            self.assertEqual(len(set(s[counts == v])), 1)
        self.assertTrue(np.all(np.diff(s[np.argsort(counts, kind="stable")]) >= 0))
        self.assertEqual(int(s[counts == 1][0]), 0)  # the lowest edge is 1 itself: right-closed bin

    def test_mh_or_skips_uninformative_strata_and_corrects_zero_cells(self):
        y = np.array([1, 1, 0, 0, 1, 1, 0, 0, 1, 0, 1, 0], bool)
        x = np.array([1, 0, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1], bool)
        s = np.array([0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2])
        # stratum 0: a=b=c=d=1; stratum 1: a=2,b=0,c=1,d=1 -> +0.5; stratum 2: all NLP, no information
        est, informative = t.mh_or(y, x, s)
        num = 1 * 1 / 4 + 2.5 * 1.5 / 6
        den = 1 * 1 / 4 + 0.5 * 1.5 / 6
        self.assertEqual(informative, 2)
        self.assertAlmostEqual(est, num / den)
        self.assertTrue(np.isnan(t.mh_or(y[8:], x[8:], s[8:])[0]))

    def test_exact_p_matches_the_within_stratum_permutation(self):
        rng = np.random.default_rng(1)
        s = np.repeat([0, 1, 2], 12)
        x = rng.random(36) < np.array([0.3, 0.6, 0.9])[s]
        y = rng.random(36) < 0.5 + 0.3 * x
        self.assertAlmostEqual(t.permutation_p(y, x, s), t.exact_p(y, x, s), delta=0.015)

    def test_a_stratum_without_nlp_carries_no_information(self):
        # E5: dogs with no f0 whine form a count-0 stratum in which no dog can have NLP
        rng = np.random.default_rng(2)
        s = np.repeat([1, 2], 15)
        x = rng.random(30) < 0.7
        y = rng.random(30) < 0.5
        y0, x0, s0 = np.array([0] * 9 + [1], bool), np.zeros(10, bool), np.zeros(10, int)
        ya, xa, sa = np.r_[y, y0], np.r_[x, x0], np.r_[s, s0]
        self.assertEqual(t.mh_or(ya, xa, sa), t.mh_or(y, x, s))
        self.assertAlmostEqual(t.exact_p(ya, xa, sa), t.exact_p(y, x, s))
        self.assertGreater(t.mh_or(ya, xa, np.zeros_like(sa))[0], t.mh_or(y, x, np.zeros_like(s))[0])

    def test_count_only_link_vanishes_within_strata(self):
        # NLP and the report both follow count; within a count level they are independent by construction
        y, x, s = [], [], []
        for level, (p_yes, p_nlp) in enumerate([(0.2, 0.2), (0.5, 0.5), (0.8, 0.8)]):
            for yes in (1, 0):
                for nlp in (1, 0):
                    n = round(100 * (p_yes if yes else 1 - p_yes) * (p_nlp if nlp else 1 - p_nlp))
                    y += [yes] * n
                    x += [nlp] * n
                    s += [level] * n
        y, x, s = np.array(y, bool), np.array(x, bool), np.array(s)
        self.assertAlmostEqual(t.mh_or(y, x, s)[0], 1.0)
        self.assertGreater(t.mh_or(y, x, np.zeros_like(s))[0], 2.0)

    def test_eligibility_counts_each_dog_under_its_first_failing_rule(self):
        base = {"Dog ID": 0, "SRD": "Yes", "neut": "No", "f0 whines": 1.0, "number of f0 whines": 4.0,
                "NLP occurrence": 1.0, "NLP ratio": 0.25}
        d = pd.DataFrame([base] * 6)
        d["Dog ID"] = range(6)
        d.loc[0, ["SRD", "f0 whines"]] = [np.nan, 0.0]
        d.loc[1, "f0 whines"] = np.nan
        d.loc[2, "number of f0 whines"] = 0.0
        d.loc[3, "NLP occurrence"] = np.nan
        kept, excluded = t.eligible(d)
        self.assertEqual(excluded, {"SRD not Yes or No": 1, "f0 whines not 1": 1,
                                    "number of f0 whines missing or below 1": 1, "NLP occurrence not 0 or 1": 1})
        self.assertEqual(len(kept), 2)
        d.loc[5, "Dog ID"] = 4
        with self.assertRaises(ValueError):
            t.eligible(d)

    def test_verdict_rules_in_order(self):
        def primary(mh, lo, hi, p=0.5):
            return {"mh_or": mh, "interval": [lo, hi], "p_permutation": p, "informative_strata": 3,
                    "interval_flagged": False}
        self.assertEqual(t.verdict(0.2, primary(5, 2, 9, 0.01), 4), "not reproduced here")
        self.assertEqual(t.verdict(0.01, primary(3, 1.2, 8, 0.02), 4), "link survives the count")
        self.assertEqual(t.verdict(0.01, primary(1.5, 0.4, 5), 4), "count explains the link")
        self.assertEqual(t.verdict(0.01, primary(3, 0.8, 9), 4), "inconclusive")
        self.assertEqual(t.verdict(0.01, {**primary(3, 1.2, 8, 0.02), "interval_flagged": True}, 4), "inconclusive")


if __name__ == "__main__":
    unittest.main()
