import unittest

try:
    import numpy as np
    from scipy.stats import spearmanr
    from experiments import darwins_ark_howl_ancestry as h
except ModuleNotFoundError as exc:
    if exc.name not in ("numpy", "scipy"):
        raise
    raise unittest.SkipTest("requires numpy and scipy for the Darwin's Ark howling study") from exc


def synthetic(n, link_a, link_h, seed):
    """Dogs with ancient (A) and hound (H) ancestry and a 0-4 answer driven by a latent score."""
    rng = np.random.default_rng(seed)
    a, hh = rng.beta(0.6, 6, n), rng.beta(0.5, 8, n)
    latent = link_a * (a - a.mean()) / a.std() + link_h * (hh - hh.mean()) / hh.std() + rng.normal(size=n)
    return np.digitize(latent, np.quantile(latent, [0.4, 0.6, 0.8, 0.93])).astype(float), a, hh


class Rule(unittest.TestCase):
    def test_planted_ancient_link_is_supported(self):
        r = h.compare(*synthetic(1000, 0.5, 0.0, 1), boot=1000, perm=200)
        self.assertGreater(r["rho_A"], 0.2)
        self.assertEqual(h.verdict(r["ci_A"], r["ci_D"])[0], "supported")

    def test_hound_only_link_is_contradicted_on_d(self):
        r = h.compare(*synthetic(1000, 0.0, 0.5, 2), boot=1000, perm=200)
        v, why = h.verdict(r["ci_A"], r["ci_D"])
        self.assertEqual(v, "contradicted")
        self.assertIn("D upper end below 0", why)

    def test_contradiction_is_checked_before_support(self):
        self.assertEqual(h.verdict([0.01, 0.04], [0.01, 0.2])[0], "contradicted")
        self.assertEqual(h.verdict([-0.02, 0.10], [-0.05, 0.15])[0], "inconclusive")

    def test_spearman_handles_ties_and_permutation_p_is_bounded(self):
        q, a, hh = synthetic(300, 0.0, 0.0, 3)
        self.assertAlmostEqual(h.spearman([1, 1, 2, 3], [1, 2, 2, 4]), spearmanr([1, 1, 2, 3], [1, 2, 2, 4])[0], places=12)
        r = h.compare(q, a, hh, boot=200, perm=500)
        self.assertTrue(1 / 501 <= r["p_A"] <= 1)

    def test_superiority_matches_its_bootstrap_centre(self):
        q, a, _ = synthetic(800, 0.5, 0.0, 4)
        s = h.superiority(q, a >= np.median(a), boot=500)
        self.assertGreater(s["ps"], 0.5)
        self.assertLess(s["ci"][0], s["ps"])
        self.assertGreater(s["ci"][1], s["ps"])

    def test_holm(self):
        self.assertEqual(h.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])


class Loader(unittest.TestCase):
    def test_option_text_must_match_the_code(self):
        rows = [{"dog": "1", "question": "17", "answer": "2", "option": "Often", "time": "1", "age_years": "3"}]
        with self.assertRaises(h.Stop):
            h.earliest(rows)

    def test_earliest_non_na_answer_is_used(self):
        rows = [{"dog": "1", "question": "17", "answer": "3", "option": "Often", "time": "20", "age_years": "4"},
                {"dog": "1", "question": "17", "answer": "NA", "option": "NA", "time": "5", "age_years": "3"},
                {"dog": "1", "question": "17", "answer": "1", "option": "Rarely", "time": "10", "age_years": "3"},
                {"dog": "1", "question": "17", "answer": "4", "option": "Always", "time": "10", "age_years": "3"},
                {"dog": "1", "question": "99", "answer": "9", "option": "x", "time": "1", "age_years": "3"}]
        ans, na_time = h.earliest(rows)
        self.assertEqual(ans["17"]["1"], [1, 3.0, 3, 3])  # code, age, answers, distinct codes
        self.assertEqual(na_time, 0)

    def test_missing_frozen_breed_stops(self):
        rows = [{"dog": "1", "breed": "beagle", "pct": "0.3"}, {"dog": "1", "breed": "akita", "pct": "0.3"}]
        with self.assertRaises(h.Stop):
            h.admixed(rows, expect=(1, 2, 1))

    def test_admixed_cut_is_strict(self):
        breeds = h.ANCIENT + h.HOUND
        rows = [{"dog": "a", "breed": b, "pct": "0.05"} for b in breeds]
        rows += [{"dog": "b", "breed": "beagle", "pct": "0.45"}, {"dog": "b", "breed": "akita", "pct": "0.45"}]
        self.assertEqual(set(h.admixed(rows, expect=(2, len(breeds), 1))), {"a"})

    def test_pruning_leaves_no_related_pair_and_is_seeded(self):
        dogs = {str(i) for i in range(10)}
        pairs = {frozenset(p) for p in (("0", "1"), ("1", "2"), ("5", "6"))}
        kept = h.prune(dogs, pairs, 7)
        self.assertFalse(any(p <= set(kept) for p in pairs))
        self.assertEqual(kept, h.prune(dogs, pairs, 7))
        self.assertGreaterEqual(len(kept), 7)

    def test_non_numeric_kinship_stops(self):
        for value in ("NA", None, "NaN", "inf", "-Infinity", "1e999"):
            with self.subTest(value=value), self.assertRaises(h.Stop):
                h.related([{"dog1": "1", "dog2": "2", "kinship": value}], {"1", "2"})

    def test_kinship_threshold_is_inclusive(self):
        dogs = {"1", "2"}
        for value, count in (("0.176", 0), ("0.177", 1)):
            pairs, covered = h.related([{"dog1": "1", "dog2": "2", "kinship": value}], dogs)
            self.assertEqual((len(pairs), covered), (count, 2))


if __name__ == "__main__":
    unittest.main()
