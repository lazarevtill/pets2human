"""Synthetic checks for experiments/t9_other_homes_reimpl.py; no animal data."""

import unittest

try:
    import numpy as np
    from experiments import t9_other_homes_reimpl as m
except ImportError:  # numpy, scipy or soundfile missing
    np = None


def recs(spec):
    """spec: list of (sit, sess, cat) blocks, one clip each."""
    return [{"name": f"{s}_{c}_{k}", "sit": s, "sess": k, "cat": c} for s, k, c in spec]


@unittest.skipIf(np is None, "needs numpy, scipy and soundfile")
class OtherHomesReimpl(unittest.TestCase):
    def test_admit_drops_minority_owner_and_stops_on_tie(self):
        names = ["dataset/I_CAT01_EU_FN_OWA01_101.wav", "dataset/I_CAT01_EU_FN_OWA01_202.wav",
                 "dataset/B_CAT01_EU_FN_OWB01_103.wav", "dataset/F_CAT02_EU_MN_OWC01_301.wav"]
        kept, home = m.admit(names)
        self.assertEqual([r["name"] for r in kept], names[:2] + names[3:])
        self.assertEqual(home, {"CAT01": "OWA01", "CAT02": "OWC01"})
        self.assertEqual((kept[1]["sess"], kept[2]["sex"]), (2, "M"))
        with self.assertRaises(SystemExit):
            m.admit(names[1:])

    def test_features_have_the_planned_sizes(self):
        self.assertEqual(m.BANK.shape, (20, 129))
        self.assertTrue(np.all(m.BANK.max(1) > 0.5) and m.BANK.max() <= 1.0)
        x = np.round(np.random.default_rng(1).normal(0, 500, 12000))
        self.assertEqual(len(m.vocal_features(x)), 26)
        self.assertEqual(len(m.handle_features(x)), 25)
        self.assertEqual(len(m.handle_features(x, "concat")), 25)
        self.assertEqual(m.frames(np.arange(3200.0)).shape, (38, 200))

    def test_swap_rule_scores_stable_cats_and_ties(self):
        spec = [(s, k, c) for s in "BI" for k in (1, 2) for c in ("A", "B", "C")]
        st = m.structure(recs(spec), ["A", "B", "C"])
        self.assertEqual(len(st["matches"]), 3 * 4)  # 3 pairs x 4 cell pairs with different sessions
        perms = m.draw_orders(st, n_orders=200, seed=3)
        idx = m.match_index(st, perms)
        cat_vec = {"A": [1.0, 0.0], "B": [0.0, 1.0], "C": [-1.0, -1.0]}
        rng = np.random.default_rng(0)
        B = np.array([cat_vec[b[2]] for b in st["blocks"]]) + rng.normal(0, 0.05, (len(st["blocks"]), 2))
        pm, keys = m.pair_means(m.match_scores(B, idx), st["matches"], [True] * len(st["matches"]))
        acc = pm.mean(1)
        self.assertEqual(acc[0], 1.0)
        self.assertLess(m.p_value(acc), 0.05)
        same = np.ones_like(B)
        self.assertTrue(np.all(m.match_scores(same, idx) == 0.5))

    def test_scaling_is_diag_inverse_sd_when_features_are_uncorrelated(self):
        rng = np.random.default_rng(2)
        X = rng.normal(0, 1, (4000, 3)) * [1.0, 3.0, 10.0]
        cats = np.repeat(np.arange(4), 1000)
        X[cats == 1] += 5.0  # a cat mean must not enter
        W = m.scaling(X, cats)
        np.testing.assert_allclose(W, np.diag([1.0, 1 / 3, 0.1]), atol=0.08)

    def test_jackknife_and_clipping(self):
        keys = [("A", "B"), ("A", "C"), ("B", "C")]
        ci, loo = m.jackknife(np.array([1.0, 1.0, 1.0]), keys, ["A", "B", "C"], 0.0, 1.0)
        self.assertEqual(ci, [1.0, 1.0])
        ci, loo = m.jackknife(np.array([1.0, 0.0, 0.5]), keys, ["A", "B", "C"], 0.0, 1.0)
        np.testing.assert_allclose(loo, [0.5, 0.0, 1.0])  # drop A keeps B-C, etc.
        self.assertEqual(ci[1], 1.0)  # clipped

    def test_pitch_tracker_finds_a_tone(self):
        t = np.arange(16000) / m.SR
        x = np.round(3000 * np.sin(2 * np.pi * 440 * t))
        f0, voiced = m.f0_track(x)
        self.assertTrue(voiced.all())
        self.assertAlmostEqual(np.median(f0), 440, delta=5)
        feats, fallback = m.pitch_features(x)
        self.assertFalse(fallback)
        self.assertAlmostEqual(feats[0], np.log2(440), delta=0.02)

    def test_shared_audio_search_finds_a_planted_window(self):
        rng = np.random.default_rng(4)
        a = np.round(rng.normal(0, 300, 9000))
        b = np.round(rng.normal(0, 300, 12000))
        b[5000:7000] = a[3000:5000] + 9.0
        self.assertGreater(m.best_r(a[3000:5000], b), 0.999)
        self.assertLess(m.best_r(a[3000:5000], np.round(rng.normal(0, 300, 12000))), 0.2)
        self.assertIsNone(m.best_r(a[:2000], b[:100]))

    def test_verdict_rule(self):
        self.assertEqual(m.verdict(0.001, 0.001, [0.6, 1.0], [0.01, 0.6]), ("supported within scope", None))
        self.assertEqual(m.verdict(0.001, 0.001, [0.6, 1.0], [-0.01, 0.6]), ("inconclusive", "cat plus home"))
        self.assertEqual(m.verdict(0.2, 0.2, [0.4, 0.7], [-0.2, 0.3])[0], "contradicted")
        self.assertEqual(m.verdict(0.001, 0.001, [0.6, 1.0], [0.01, 0.6], 0.2)[1], "cat plus headset or home")


if __name__ == "__main__":
    unittest.main()
