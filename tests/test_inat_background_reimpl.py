"""Synthetic checks of the independent T-9 rebuild (no animal data)."""
import importlib.util
import os
import tempfile
import unittest
import wave

from experiments import inat_background_reimpl as study

np = study.np


def blocks_for(sizes, start=0):
    """Observer block lists with dates 0, 10, 20, ... and consecutive row indices."""
    out, row = [], start
    for n in sizes:
        out.append([(10 * d, row + d) for d in range(n)])
        row += n
    return out


def swap_accuracy(vectors, ob):
    m = study.match_table(ob)
    g = vectors @ vectors.T
    return study.accuracy(study.pair_accuracy(study.match_scores(g, m), m)), m


@unittest.skipIf(np is None, "numpy not installed")
class SwapTest(unittest.TestCase):
    sizes = [2, 3, 2, 4, 2, 2, 3, 2, 5, 2, 2, 3]

    def test_no_signature_near_chance_and_planted_signature_above(self):
        rng = np.random.default_rng(1)
        ob = blocks_for(self.sizes)
        n = sum(self.sizes)
        owner = np.repeat(np.arange(len(self.sizes)), self.sizes)
        nulls = [swap_accuracy(rng.normal(size=(n, 25)), ob)[0] for _ in range(40)]
        self.assertLess(abs(np.mean(nulls) - 0.5), 0.03)
        sig = rng.normal(size=(len(self.sizes), 25))
        planted = swap_accuracy(sig[owner] + rng.normal(size=(n, 25)), ob)[0]
        self.assertGreater(planted, 0.8)

    def test_ties_count_half(self):
        ob = blocks_for([2, 2, 3])
        acc, _ = swap_accuracy(np.zeros((7, 4)), ob)
        self.assertEqual(acc, 0.5)

    def test_match_table_uses_every_date_pair(self):
        m = study.match_table(blocks_for([3, 2]))
        self.assertEqual(m["pair"].size, 3)  # C(3,2) x C(2,2)
        self.assertTrue(np.all(m["d"] < m["d2"]) and np.all(m["e"] < m["e2"]))

    def test_discordant_mask(self):
        m = study.match_table([[(0, 0), (30, 1)], [(10, 2), (20, 3)]])
        self.assertTrue(((m["d"] - m["e"]) * (m["d2"] - m["e2"]) < 0).all())

    def test_bootstrap_of_constant_pairs(self):
        pairs = np.array([(i, j) for i in range(5) for j in range(i + 1, 5)])
        lo, hi, skipped = study.bootstrap(np.full(len(pairs), 0.7), pairs, 5, np.random.default_rng(0), draws=200)
        self.assertAlmostEqual(lo, 0.7)
        self.assertAlmostEqual(hi, 0.7)

    def test_null_p_small_for_planted_signature(self):
        rng = np.random.default_rng(2)
        ob = blocks_for(self.sizes)
        owner = np.repeat(np.arange(len(self.sizes)), self.sizes)
        v = 3 * rng.normal(size=(len(self.sizes), 10))[owner] + rng.normal(size=(owner.size, 10))
        v -= v.mean(0)
        acc, m = swap_accuracy(v, ob)
        p = study.null_p(v @ v.T, m, {"primary": acc}, {}, rng, orders=200)["primary"]
        self.assertLessEqual(p, 0.01)


@unittest.skipIf(np is None, "numpy not installed")
class NearCopyTest(unittest.TestCase):
    def brute(self, t_c, x):
        L = t_c.size
        e = np.array([((x[i:i + L] - x[i:i + L].mean()) ** 2).sum() for i in range(x.size - L + 1)])
        keep = e >= study.NEAR_DB * e.max()
        r = [t_c @ (x[i:i + L] - x[i:i + L].mean()) / (np.linalg.norm(t_c) * np.sqrt(e[i]))
             for i in range(x.size - L + 1) if keep[i]]
        return max(r)

    def test_copy_found_and_noise_low(self):
        rng = np.random.default_rng(3)
        a = np.rint(rng.normal(scale=3000, size=12_000))
        t = study.loudest(a - a.mean())
        b = np.rint(rng.normal(scale=3000, size=9_000))
        self.assertLess(study.peak_ncc(t, b), 0.2)
        b[4000:6000] = np.rint(0.5 * t)
        self.assertGreater(study.peak_ncc(t, b), 0.99)

    def test_matches_brute_force_with_quiet_stretch(self):
        rng = np.random.default_rng(4)
        x = np.concatenate([np.rint(rng.normal(scale=20_000, size=3000)), np.zeros(2500),
                            rng.integers(-1, 2, size=2500).astype(float)])
        t = rng.normal(size=study.NEAR_LEN)
        t -= t.mean()
        self.assertAlmostEqual(study.peak_ncc(t, x), self.brute(t, x), places=9)

    def test_silence_and_short_inputs(self):
        t = np.random.default_rng(5).normal(size=study.NEAR_LEN)
        self.assertIsNone(study.peak_ncc(t - t.mean(), np.zeros(5000)))
        self.assertIsNone(study.peak_ncc(t, np.ones(100)))
        self.assertIsNone(study.loudest(np.ones(100)))


@unittest.skipIf(np is None, "numpy not installed")
class FeatureTest(unittest.TestCase):
    def test_mel_bank_and_dct(self):
        for variant in ("hz", "mel"):
            bank = study.BANKS[variant]
            self.assertEqual(bank.shape, (20, 129))
            freqs = np.arange(129) * 8000 / 256
            self.assertEqual(bank[:, freqs <= 100].sum(), 0)
            self.assertEqual(bank[:, freqs >= 3800].sum(), 0)
            self.assertTrue((bank <= 1).all() and (bank.max(1) > 0.5).all())
        self.assertTrue(np.allclose(study.DCT @ study.DCT.T, np.eye(13)))

    def test_whitener_formula(self):
        rng = np.random.default_rng(6)
        x = rng.normal(size=(300, 5)) @ rng.normal(size=(5, 5)) + 7
        w = study.whitener(x)
        s = np.cov(x, rowvar=False)
        d = np.sqrt(np.diag(s))
        r = s / np.outer(d, d)
        vals, vecs = np.linalg.eigh(0.5 * r + 0.5 * np.eye(5))
        root = (vecs * vals ** -0.5) @ vecs.T
        self.assertTrue(np.allclose(w.T @ s @ w, root @ r @ root))

    def test_frame_rules(self):
        rng = np.random.default_rng(7)
        y = rng.normal(size=8000 * 3)
        y[8000:16000] *= 10  # loud second second
        flagged = np.zeros(16, bool)
        flagged[:3] = True  # windows centred at 0, 0.2, 0.4 s
        cat_only = np.zeros(16, bool)
        cat_only[5:11] = True
        bg, voc = study.select_frames(y, flagged, cat_only)
        energy = np.einsum("ij,ij->i", study.frames_of(y), study.frames_of(y))
        centre = (80 * np.arange(energy.size) + 99.5) / 8000
        self.assertTrue((centre[bg] > 0.5).all())
        self.assertTrue((energy[bg] < np.percentile(energy, 30)).all())
        self.assertTrue(((centre[voc] > 0.9) & (centre[voc] < 2.1)).all())
        self.assertTrue((energy[voc] >= np.percentile(energy, 70)).all())
        f = study.cepstra(y * 1000, bg)
        self.assertEqual(f.shape, (25,))
        self.assertTrue(np.isfinite(f).all())


@unittest.skipIf(np is None or importlib.util.find_spec("av") is None, "NumPy or PyAV not installed")
class DecodeTest(unittest.TestCase):
    def test_stereo_wav_is_averaged_and_resampled(self):
        sr, n = 44_100, 44_100 * 2
        t = np.arange(n) / sr
        left = 0.5 * np.sin(2 * np.pi * 440 * t)
        right = 0.25 * np.sin(2 * np.pi * 440 * t)
        pcm = np.rint(np.stack([left, right], 1) * 32767).astype("<i2")
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "tone.wav")
            with wave.open(path, "wb") as w:
                w.setnchannels(2)
                w.setsampwidth(2)
                w.setframerate(sr)
                w.writeframes(pcm.tobytes())
            x8, x16, codec, rate = study.decode(path)
        self.assertEqual((codec, rate), ("pcm_s16le", sr))
        self.assertLess(abs(x8.size - 16_000), 20)
        self.assertLess(abs(x16.size - 32_000), 40)
        self.assertAlmostEqual(np.abs(x16[2000:-2000]).max(), 0.375, places=2)  # mean of the channels
        self.assertAlmostEqual(np.abs(x8[1000:-1000]).max() / 32768, 0.375, places=2)
        self.assertTrue(np.all(x8 == np.rint(x8)))


if __name__ == "__main__":
    unittest.main()
