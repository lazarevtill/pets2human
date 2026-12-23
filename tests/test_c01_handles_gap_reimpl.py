"""Synthetic checks for experiments/c01_handles_gap_reimpl.py; no animal data."""

import unittest

try:
    import numpy as np
    from scipy.signal import lfilter
    from experiments import c01_handles_gap_reimpl as m
except ImportError:  # numpy, scipy or soundfile missing
    np = None


@unittest.skipIf(np is None, "needs numpy, scipy and soundfile")
class HandlesGapReimpl(unittest.TestCase):
    def test_admit_drops_minority_owner_and_stops_on_tie(self):
        names = ["I_CAT01_EU_FN_OWA01_101.wav", "I_CAT01_EU_FN_OWA01_102.wav", "I_CAT01_EU_FN_OWB01_103.wav",
                 "F_CAT02_EU_MN_OWC01_201.wav"]
        kept, home = m.admit(names)
        self.assertEqual(kept, names[:2] + names[3:])
        self.assertEqual(home, {"CAT01": "OWA01", "CAT02": "OWC01"})
        with self.assertRaises(SystemExit):
            m.admit(names[1:])
        self.assertEqual(m.parse_recording("I_CAT01_EU_FN_OWA01_1SEQ2.wav")["session"], ("I", "CAT01", "1"))
        self.assertEqual(m.parse_clip(names[0])["session"], ("I", "CAT01", "1"))

    def test_best_lag_finds_a_planted_core_and_rejects_other_audio(self):
        rng = np.random.default_rng(0)
        rec = np.round(rng.normal(0, 300, 40000))
        core = rec[12345:12345 + 5000].copy()
        r, lag = m.best_lag(core, rec + 7.0)  # an offset must not matter
        self.assertEqual(lag, 12345)
        self.assertGreater(r, 0.999999)
        r2, _ = m.best_lag(np.round(rng.normal(0, 300, 5000)), rec)
        self.assertLess(r2, 0.2)

    def test_gap_pieces_respect_margin_and_cut_from_run_start(self):
        loud = np.zeros(200, bool)
        loud[100] = True  # window 8000..8199
        blocked = m.blocked_intervals(loud, [])
        self.assertEqual(blocked, [(8000, 8200)])
        pieces = m.gap_pieces(200, blocked, 4000, 3200)
        # kept frames: windows ending before 4000 (f <= 47) and starting after 12200 (f >= 153)
        self.assertEqual(pieces, [(0, 3200), (12240, 15440)])
        for a, b in pieces:
            self.assertTrue(b <= 8000 - 4000 or a > 8200 + 4000 - m.FRAME)

    def test_mel_bank_shape_and_band_edges(self):
        self.assertEqual(m.BANK.shape, (20, 129))
        self.assertTrue((m.BANK.max(axis=1) > 0.5).all())
        freqs = np.arange(129) * 8000 / 256
        used = freqs[m.BANK.sum(axis=0) > 0]
        self.assertGreaterEqual(used.min(), 100)
        self.assertLessEqual(used.max(), 3800)
        self.assertEqual(m.summary([np.ones(3200), np.zeros(3200)]).shape, (26,))

    def test_swap_accuracy_is_one_for_matching_background_and_half_for_ties(self):
        rng = np.random.default_rng(1)
        g = rng.normal(size=(4, 5))
        rec_of_clip = [0, 0, 1, 1, 2, 2, 3, 3]
        h = g[rec_of_clip] + 0.01 * rng.normal(size=(8, 5))
        home_of_rec = [1, 1, 2, 3]
        pairs = m.pair_accuracies(h, g, rec_of_clip)
        self.assertEqual(len(pairs), 6)
        self.assertEqual(m.aggregate(pairs, home_of_rec, False)[0], 1.0)
        same, homes = m.aggregate(pairs, home_of_rec, True)
        self.assertEqual((same, list(homes)), (1.0, [1]))
        flat = m.pair_accuracies(np.zeros((8, 5)), g, rec_of_clip)
        self.assertTrue(all(v == 0.5 for v in flat.values()))

    def test_aggregate_weights_homes_equally(self):
        pairs = {(0, 1): 1.0, (0, 2): 0.0, (1, 2): 0.0}
        acc, homes = m.aggregate(pairs, [1, 2, 2], False)
        # recordings: 0 -> 0.5; 1 -> 1.0; 2 -> 0.0; homes: 1 -> 0.5, 2 -> 0.5
        self.assertEqual(homes, {1: 0.5, 2: 0.5})
        self.assertEqual(acc, 0.5)
        self.assertEqual(m.aggregate(pairs, [1, 2, 2], False, drop_home=1)[1], {})

    def test_end_to_end_on_synthetic_recordings_with_distinct_backgrounds(self):
        rng = np.random.default_rng(2)
        t = np.arange(6400) / 8000
        recs, clips = {}, {}
        for r in range(6):
            home, a = r // 2, 0.2 + 0.12 * r  # each recording its own noise colour and level
            x = lfilter([1.0], [1.0, -a], rng.normal(0, 40 * (1 + r), 160000))
            for c, s in enumerate((16000, 56000, 96000, 136000)):
                x[s:s + 6400] += 8000 * np.sin(2 * np.pi * (500 + 50 * r) * t)
                clips[f"I_C{r}_EU_FN_O{home}_1{c + 1:02d}.wav"] = (np.round(x[s - 4000:s + 10400]), "")
            recs[f"I_C{r}_EU_FN_O{home}_1SEQ1.wav"] = (np.round(x), "")
        found, loc = m.locate_all(clips, recs)
        self.assertEqual((loc["located"], loc["located_in_two_recordings"]), (24, 0))
        home_of_cat = {f"C{r}": f"O{r // 2}" for r in range(6)}
        old = m.N_PERM
        m.N_PERM = 50
        try:
            res = m.run_setting(clips, recs, found, home_of_cat, 4000, 3200, detail=True)
        finally:
            m.N_PERM = old
        self.assertEqual(res["counts"]["homes"], 3)
        self.assertGreater(res["primary"]["accuracy"], 0.85)  # neighbouring settings are alike
        self.assertLess(res["primary"]["p"], 0.05)
        self.assertEqual(m.copy_check(clips, recs, found)["above_r_0.999"], 48)
        self.assertLess(abs(res["level_db"]["estimate"]), 1.0)

    def test_jackknife_matches_formula(self):
        v = [0.9, 1.0, 0.95, 0.85, 1.0]
        est = 0.94
        h = 5
        se = np.sqrt((h - 1) / h * sum((x - np.mean(v)) ** 2 for x in v))
        lo, hi = m.jackknife(est, v)
        self.assertAlmostEqual(lo, est - 2.7764451 * se, places=5)
        self.assertEqual(hi, 1.0)
        self.assertIsNone(m.jackknife(est, v[:2]))


if __name__ == "__main__":
    unittest.main()
