"""Synthetic checks for experiments/t40_pant_identity_reimpl.py; no animal data."""

import unittest
import unittest.mock

try:
    import numpy as np
    from experiments import t40_pant_identity_reimpl as r
except ImportError:
    np = None


@unittest.skipIf(np is None, "needs numpy, scipy and soundfile")
class PantIdentityReimpl(unittest.TestCase):
    def test_clean_window_keeps_an_exact_half_second_gap(self):
        n = 16_000 * 3  # 3 s at 16 kHz
        k = r.clean_starts([(1.0, 1.2)], n, 0.5)
        self.assertIn(0, k)  # window [0, 0.5] ends exactly 0.5 s before the label
        self.assertNotIn(1, k)
        self.assertEqual(int(k.min()), 0)
        self.assertTrue(all(kk * 0.01 >= 1.7 - 1e-9 for kk in k if kk > 0))  # after 1.2 + 0.5
        self.assertEqual(int(k.max()), (n - 8000) // 160)  # last window still fits

    def test_nearest_window_ties_go_earlier(self):
        starts = np.array([0, 100])  # centres 0.25 s and 1.25 s
        self.assertEqual(r.nearest([0.75], starts, 0.5).tolist(), [0])
        self.assertEqual(r.nearest([0.8], starts, 0.5).tolist(), [100])

    def test_features_have_25_values_and_ignore_offset(self):
        x = np.random.default_rng(0).normal(size=3200)
        f = r.features(x)
        self.assertEqual(f.shape, (25,))
        np.testing.assert_allclose(r.features(x + 5.0), f)  # segment mean removed
        self.assertTrue(np.all(f[12:] >= 0))  # SDs

    def test_mel_filters_span_the_band(self):
        m = r.MEL
        self.assertEqual(m.shape, (20, 257))
        freqs = np.arange(257) * 16_000 / 512
        self.assertTrue(np.all(m[:, (freqs <= 100) | (freqs >= 7600)] == 0))
        self.assertTrue(np.all(np.diff(m.argmax(axis=1)) > 0))
        self.assertLessEqual(m.max(), 1.0)

    def test_pair_accuracy_ties_and_swapped_profiles(self):
        dist = np.array([[0.0, 1.0], [0.0, 1.0], [2.0, 1.0], [1.0, 1.0]])
        dog = np.array([0, 0, 1, 1])
        a = r.pair_matrix(dist, dog, 2)
        self.assertAlmostEqual(a[0, 1], (1.0 + 0.75) / 2)  # dog 1: one win, one tie
        self.assertAlmostEqual(r.pair_matrix(dist, dog, 2, np.array([1, 0]))[0, 1], (0.0 + 0.25) / 2)

    def test_bootstrap_counts_repeats_and_skips_one_dog_draws(self):
        a = np.array([[np.nan, 0.8, 0.6], [0.8, np.nan, 0.4], [0.6, 0.4, np.nan]])
        draws = np.array([[0, 0, 1], [2, 2, 2], [0, 1, 2]])
        b = r.boot_means(a, draws)
        self.assertAlmostEqual(b[0], 0.8)
        self.assertTrue(np.isnan(b[1]))
        self.assertAlmostEqual(b[2], 0.6)
        self.assertAlmostEqual(r.boot_means(a, np.array([[0, 0, 1, 2]]), distinct=True)[0], 0.6)
        self.assertAlmostEqual(r.boot_means(a, np.array([[0, 0, 1, 2]]))[0], (0.8 * 2 + 0.6 * 2 + 0.4) / 5)

    def test_score_end_to_end_on_planted_identity(self):
        rng = np.random.default_rng(1)
        centres = rng.normal(scale=3.0, size=(4, 25))
        events = []
        for d in range(4):
            for session in (1, 2):
                for _ in range(6):
                    f = {w: centres[d] + rng.normal(size=25) for w in ("periodic", "symmetric")}
                    g = {w: rng.normal(size=25) for w in ("periodic", "symmetric")}
                    events.append(dict(dog=f"d{d}", session=session, date="x" if d < 2 else f"y{d}",
                                       stereo=d == 3, human=False, bg_key=(d, session, len(events)),
                                       vocal=f, background=g))
        sessions = {f"d{d}": {1, 2} for d in range(4)}
        first = r.eligible(events, sessions)
        self.assertEqual(first, {f"d{d}": 1 for d in range(4)})
        with unittest.mock.patch.multiple(r, NBOOT=200, NPERM=200):
            out = r.score(events, first)
        self.assertGreater(out["primary"]["vocal"]["value"], 0.95)
        self.assertLess(abs(out["primary"]["background"]["value"] - 0.5), 0.2)
        self.assertEqual(out["counts"]["same_date_pairs"], 1)
        self.assertEqual(out["check4_without_stereo_dog"]["pairs"], 3)
        from experiments import t40_pant_identity_reimpl_explore as x
        with unittest.mock.patch.multiple(x.r, NBOOT=200, NPERM=200):
            v = x.variant(events, first, "periodic", False)
        self.assertEqual(round(v["vocal"]["value"], 4), out["primary"]["vocal"]["value"])
        self.assertEqual(round(v["delta"]["p_one_sided"], 5), out["primary"]["delta"]["p_one_sided"])

    def test_decision_rule(self):
        p = lambda v, d, lo: {"vocal": {"value": v}, "delta": {"value": d, "interval_95": [lo, 0.2],
                                                                "p_one_sided": 0.01}}
        self.assertEqual(r.decide(p(0.70, 0.12, 0.02), 0.53)["reproduction"], "reproduced")
        self.assertEqual(r.decide(p(0.72, 0.12, 0.02), 0.53)["reproduction"], "partly reproduced")
        self.assertEqual(r.decide(p(0.70, 0.12, -0.01), 0.53)["reproduction"], "not reproduced")
        self.assertEqual(r.decide(p(0.75, 0.12, 0.02), 0.53)["reproduction"], "not reproduced")
        self.assertEqual(r.decide(p(0.70, 0.12, 0.02), 0.45)["t40_rule"], "recording-day confounding")


if __name__ == "__main__":
    unittest.main()
