"""Synthetic checks for the comparison of S02's raw M2 and M3 tracks. No recordings are used."""

import unittest
from types import SimpleNamespace

try:
    import numpy as np
    from experiments import d01_second_track as st
    from experiments.d01.inputs import FRAME, RATE
except ModuleNotFoundError:
    np = None


def session(pants, humans=(), day="a"):
    return SimpleNamespace(pants=pants, humans=list(humans), day=day, wav="x/P-99-S-P_1.wav")


@unittest.skipIf(np is None, "needs experiments/d01/requirements.txt")
class SecondTrack(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(0)

    def test_only_dogs_with_both_tracks_count_and_the_mix_is_ignored(self):
        names = ["R/P-90/Audios/P-90-M1.wav", "R/P-90/Audios/P-90-M2.wav", "R/P-90/Audios/P-90-M3.WAV", "R/P-91/Audios/P-91-M3.wav"]
        found = st.raw_members([SimpleNamespace(filename=n) for n in names])
        self.assertEqual({d: sorted(t) for d, t in found.items()}, {90: ["M2", "M3"]})
        with self.assertRaises(ValueError):
            st.raw_members([SimpleNamespace(filename=n) for n in names + ["Q/P-90/Audios/P-90-M2.wav"]])

    def test_a_cut_is_found_to_the_sample_and_another_recording_is_refused(self):
        whole = self.rng.normal(size=60 * RATE) * np.repeat(self.rng.exponential(size=3000), FRAME)
        start, agreement = st.place(whole, 2 * whole[700_123:700_123 + 25 * RATE])
        self.assertEqual(start, 700_123)
        self.assertGreater(agreement, st.CUT)
        self.assertLess(st.place(whole, self.rng.normal(size=25 * RATE))[1], 0.5)

    def test_quality_rule_refuses_a_dead_track_and_two_microphones(self):
        x = self.rng.normal(scale=.05, size=20 * RATE)
        good = np.stack([x, .99 * x], 1)
        dead = good.copy()
        dead[: 5 * RATE] = 0
        two = np.stack([x, self.rng.normal(scale=.05, size=len(x))], 1)
        flags = [st.usable(dict(zip(("live", "mono"), st.track_quality(t)), agreement=1.0)) for t in (good, dead, two)]
        self.assertEqual(flags, [True, False, False])

    def test_scores_follow_the_track_that_hears_the_pants(self):
        n = 40 * RATE
        t, pants = np.arange(n) / RATE, [(k * 1_000_000, k * 1_000_000 + 1_000_000) for k in (3, 9, 11, 26, 30, 31, 33, 35)]
        on = np.zeros(n)
        for a, b in pants:
            on[(t >= a / 1e6) & (t < b / 1e6)] = 1
        near, far = (self.rng.normal(size=n) * (1 + g * on) for g in (20, 0))
        s = session(pants, [(20_000_000, 21_000_000)])
        near, far = (st.tallies(x, s, 0) for x in (near, far))
        self.assertGreater(st.cm.chance_score(near[0]), .9)
        self.assertLess(abs(st.cm.chance_score(far[0])), .2)
        self.assertEqual(int(near[0].sum(axis=1)[0] - near[1].sum(axis=1)[0]), 0)  # no pant or detection lies near the human sound

    def test_the_table_reads_second_minus_shotgun(self):
        out = st.compare([[.5, .2], [.4, .2], [.5, .1], [.4, .1], [.6, .2], [.5, .3]], list("aabbcd"))
        self.assertEqual((out["table"], out["difference"]["dogs_second_higher"]), ("supported", 6))
        self.assertEqual(st.compare([[.2, .5]] * 6, list("aabbcd"))["table"], "contradicted")

    def test_contrast_names_the_tracks(self):
        rows = [np.tile([.5, .7], (10, 1))] * 3
        out = st.contrast(rows, list("abc"))
        self.assertAlmostEqual(out["difference"]["mean"], .2)
        self.assertAlmostEqual(out["second"]["mean_auc"], .7)


if __name__ == "__main__":
    unittest.main()
