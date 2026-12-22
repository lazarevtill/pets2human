import io
import unittest

try:
    import sklearn  # noqa: F401
    from experiments import d01_relabel_entropy as m
except ImportError:  # the offline CI has no third-party packages
    m = None


@unittest.skipIf(m is None, "needs numpy, scipy and scikit-learn")
class RelabelEntropyTest(unittest.TestCase):
    def test_entropy_bounds(self):
        np = m.np
        h = m.entropy(np.array([[0.25] * 4, [1.0, 0, 0, 0], [0.5, 0.5, 0, 0]]))
        np.testing.assert_allclose(h, [1.0, 0.0, 0.5])

    def test_wins_counts_ties_half_and_skips_one_sided_strata(self):
        np = m.np
        score = np.array([0.9, 0.5, 0.5, 0.1, 0.7, 0.2])
        relabelled = np.array([True, True, False, False, True, True])
        stratum = np.array([0, 0, 0, 0, 1, 1])  # stratum 1 has no agreed event
        w, n, cover = m.wins(score, relabelled, stratum, np.zeros(6, int), 1)
        # 0.9 beats 0.5 and 0.1; 0.5 ties 0.5 and beats 0.1 -> 3.5 of 4
        self.assertEqual((w[0], n[0]), (3.5, 4))
        self.assertEqual(cover, {"strata": 1, "relabelled": 2, "agreed": 2, "pairs": 4})

    def test_ratio_bootstrap_weights_groups(self):
        np = m.np
        counts = np.array([[2, 0], [0, 2], [1, 1]])
        out = m.ratio(np.array([1.0, 3.0]), np.array([2.0, 4.0]), counts)
        self.assertEqual(out["point"], round(4 / 6, 4))
        self.assertEqual(out["undefined_draws"], 0)

    def test_short_event_padded_and_kept_inside(self):
        np = m.np
        x = np.arange(8000.0)  # 1 s at 8 kHz
        self.assertEqual(len(m.segment(x, 0.2, 0.5)), 2400)
        s = m.segment(x, 0.0, 0.02)  # centred window would start before 0
        self.assertEqual((s[0], len(s)), (0.0, 800))
        s = m.segment(x, 0.98, 1.0)  # and here after the end
        self.assertEqual((s[-1], len(s)), (7999.0, 800))

    def test_audio_scale_matches_16_bit_counts(self):
        np = m.np
        from scipy.io import wavfile
        tone = (1000 * np.sin(np.arange(4800) / 7)).astype(np.int16)
        out = []
        for data in (tone, tone.astype(np.int32) << 16, np.c_[tone, tone]):
            raw = io.BytesIO()
            wavfile.write(raw, 48000, data)
            out.append(m.audio(raw.getvalue()))
        np.testing.assert_allclose(out[1], out[0])
        np.testing.assert_allclose(out[2], out[0])
        self.assertEqual(len(out[0]), 800)

    def test_held_out_gives_zero_to_a_class_missing_from_training(self):
        np = m.np
        rng = np.random.default_rng(0)
        y = np.repeat([0, 1, 2, 3], 20)
        x = rng.normal(size=(80, 2)) + y[:, None] * 3
        date = np.tile([0, 1], 40)
        # no class-3 training row on date 0, so the model for held-out date 1 lacks that class
        train = ~((y == 3) & (date == 0))
        p = m.held_out(x, y, date, train)
        np.testing.assert_allclose(p.sum(1), 1)
        self.assertTrue((p[date == 1, 3] == 0).all())

    def test_verdict_follows_frozen_rule(self):
        self.assertEqual(m.verdict(0.65, 0.55, 0.75, 0.4, 13), "supported")
        self.assertEqual(m.verdict(0.58, 0.52, 0.64, 0.4, 13), "inconclusive")
        self.assertEqual(m.verdict(0.52, 0.45, 0.59, 0.4, 13), "contradicted")
        self.assertEqual(m.verdict(0.40, 0.30, 0.48, 0.4, 13), "contradicted")
        self.assertEqual(m.verdict(0.52, 0.45, 0.59, 0.25, 13), "inconclusive: insensitive model")
        self.assertEqual(m.verdict(0.52, 0.45, 0.66, 0.4, 13), "inconclusive")
        self.assertEqual(m.verdict(0.9, 0.8, 0.95, 0.4, 3), "underpowered")

    def test_balanced_accuracy_ignores_absent_classes(self):
        np = m.np
        conf = np.array([[3, 1, 0, 0], [0, 2, 2, 0], [0, 0, 0, 0], [0, 0, 0, 5]])
        self.assertAlmostEqual(float(m.balanced(conf)), (0.75 + 0.5 + 1) / 3)


if __name__ == "__main__":
    unittest.main()
