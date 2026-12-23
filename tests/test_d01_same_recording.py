import unittest

try:
    import numpy as np
    from experiments import d01_same_recording as d
except ModuleNotFoundError as error:
    if error.name not in {"numpy", "scipy", "soundfile"}:
        raise
    np = None


@unittest.skipIf(np is None, "needs numpy, scipy and soundfile")
class SameRecording(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(1)
        self.x = self.rng.standard_normal(5 * d.PIECE)

    def test_gain_sign_and_a_small_shift_do_not_hide_a_copy(self):
        self.assertTrue(d.same_pieces(self.x, -0.2 * np.roll(self.x, 24)).all())

    def test_an_echo_added_noise_or_a_long_shift_is_another_recording(self):
        for y in (self.x + 0.5 * np.roll(self.x, 300), self.x + 0.3 * self.rng.standard_normal(len(self.x)), np.roll(self.x, 700)):
            self.assertFalse(d.same_pieces(self.x, y).any())

    def test_low_rumble_alone_does_not_count_and_silence_is_not_a_copy(self):
        rumble = 50 * np.sin(2 * np.pi * 40 * np.arange(len(self.x)) / d.RATE)
        other = self.rng.standard_normal(len(self.x))
        self.assertFalse(d.same_pieces(self.x + rumble, other + rumble).any())
        self.assertFalse(d.same_pieces(0 * self.x, 0 * self.x).any())

    def test_compare_recovers_gain_and_shift_of_a_copy_and_measures_what_is_left(self):
        c = d.compare(.25 * np.roll(self.x, 24), self.x)[1:-1]
        self.assertTrue(np.allclose(c["gain"], .25, atol=.002))
        self.assertEqual(set(c["shift"]), {24})
        self.assertLess(c["left_db"].max(), -25)
        noisy = d.compare(self.x, self.x + self.rng.standard_normal(len(self.x)))
        self.assertAlmostEqual(float(noisy["left_db"].mean()), -3, delta=.2)

    def test_a_copy_from_the_middle_on(self):
        y = self.rng.standard_normal(len(self.x))
        y[2 * d.PIECE:] = self.x[2 * d.PIECE:]
        self.assertEqual(d.same_pieces(self.x, y).tolist(), [False, False, True, True, True])

    def test_microphone_letter(self):
        self.assertEqual([d.microphone(n) for n in ("a/P-05-S-P_2.wav", "P-05-G-P_1.wav")], ["S", "G"])
        with self.assertRaises(ValueError):
            d.microphone("P-05.wav")

    def test_recompute_drops_only_the_affected_dogs(self):
        def dog(collar_hits):
            f = lambda tp: np.array([[[tp, 10, 40], [10, 40, 40]]] * 2)
            return {"room": {"frames": f(10)}, "collar": {"frames": f(collar_hits)}}
        order, hits = list(range(17)), [10, 10, 10] + [20 + i for i in range(12)] + [10, 10]
        merged = [dog(h) for h in hits]
        value = [d.cm.chance_score(m["collar"]["frames"][0]) - d.cm.chance_score(m["room"]["frames"][0]) for m in merged]
        replay = {"primary": {"difference": {"per_dog_sorted": sorted(value[3:15])}}}
        contrast = [np.tile([.5, .6], (10, 1))] * 12
        r = d.recompute(order, {i: str(i // 2) for i in order}, merged, contrast, replay, {3, 4, 16}, {3}, dict.fromkeys(order, 1))
        self.assertEqual((r["affected_among_fresh"], r["affected_among_seen"]), (2, 1))
        self.assertEqual([r[k]["dogs"] for k in ("fresh_as_published", "fresh_without_affected", "fresh_without_fully_same",
                                                 "all_without_affected")], [12, 10, 11, 14])
        self.assertAlmostEqual(r["fresh_without_affected"]["difference"]["mean"], np.mean(value[5:15]))
        self.assertAlmostEqual(r["local_contrast_without_affected"]["difference"]["mean"], .1)


if __name__ == "__main__":
    unittest.main()
