import csv
import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

try:
    import numpy as np
    from scipy.io import wavfile
    from sklearn.metrics import f1_score

    from experiments import t6_blind_replay as t
except ImportError:
    t = None


def write_release(root, dogs):
    """dogs: {dog_id: (breed, sex, [int16 arrays])}. Writes clips, metadata.csv and files.csv."""
    (root / "clips").mkdir()
    rows = []
    for dog, (breed, sex, clips) in dogs.items():
        for i, x in enumerate(clips):
            name = f"{dog}_{i:02d}.wav"
            wavfile.write(root / "clips" / name, t.SR, np.asarray(x, np.int16))
            rows.append((name, breed, sex, dog))
    with open(root / "metadata.csv", "w", newline="") as fh:
        csv.writer(fh).writerows([("filename", "breed", "sex", "dog_id"), *rows])
    with open(root / "files.csv", "w", newline="") as fh:
        csv.writer(fh).writerows((r[0], hashlib.sha256((root / "clips" / r[0]).read_bytes()).hexdigest(), 0)
                                 for r in rows)
    return hashlib.sha256((root / "metadata.csv").read_bytes()).hexdigest()


@unittest.skipIf(t is None, "needs experiments/dogspeak_requirements.txt")
class BlindReplayTest(unittest.TestCase):
    def test_mel_bands_stay_between_100_and_7600_hz(self):
        f = np.arange(t.NFFT // 2 + 1) * t.SR / t.NFFT
        self.assertEqual(t.MEL.shape, (40, 257))
        self.assertTrue(np.all(t.MEL.max(1) > 0) and t.MEL.max() <= 1)
        self.assertEqual(t.MEL[:, (f < 100) | (f > 7600)].sum(), 0)

    def test_features_ignore_offset_and_end_with_log_duration(self):
        n = np.arange(8000)
        tone = 3000 * np.sin(2 * np.pi * 1000 * n / t.SR)
        a, b = t.features(tone), t.features(tone + 500)
        self.assertEqual(a.shape, (41,))
        np.testing.assert_allclose(a, b, atol=1e-6)
        self.assertAlmostEqual(a[-1], np.log(0.5))
        self.assertGreater(np.abs(a - t.features(3000 * np.sin(2 * np.pi * 4000 * n / t.SR))).max(), 1)

    def test_admit_drops_short_silent_and_every_copy_and_checks_hashes(self):
        rng = np.random.default_rng(0)
        noise = lambda: rng.integers(-2000, 2000, 4000)
        shared = noise()
        dogs = {"dog_a": ("husky", "male", [noise() for _ in range(22)] + [noise()[:3000], np.full(4000, 7), shared]),
                "dog_b": ("pitbull", "female", [noise() for _ in range(20)] + [shared]),
                "dog_c": ("husky", "female", [noise() for _ in range(19)] + [noise()[:100]])}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sha = write_release(root, dogs)
            with patch.object(t, "METADATA_SHA256", sha):
                clips, dog, breed, sex, breeds, counts = t.admit(root)
                self.assertEqual(counts["excluded_clips"], {"short": 2, "silent": 1, "byte_identical": 2})
                self.assertEqual((counts["dogs"], counts["clips"], len(clips)), (2, 40, 40))
                self.assertEqual([breeds[b] for b in breed], ["husky", "pitbull"])
                self.assertEqual(sex.tolist(), ["male", "female"])
                self.assertEqual(np.bincount(dog).tolist(), [20, 20])
                again = t.admit(root)[0]
                self.assertTrue(all(np.array_equal(x, y) for x, y in zip(clips, again)))
                (root / "clips" / "dog_b_00.wav").write_bytes(b"RIFF")
                with self.assertRaisesRegex(ValueError, "SHA-256"):
                    t.admit(root)
            with self.assertRaisesRegex(ValueError, "pinned"):
                t.admit(root)

    def test_random_folds_deal_four_clips_per_dog_per_fold(self):
        dog = np.repeat(np.arange(7), 20)
        fold = t.random_folds(dog, np.random.default_rng(1))
        for d in range(7):
            self.assertEqual(np.bincount(fold[dog == d]).tolist(), [4] * 5)

    def test_held_out_folds_balance_cells_and_fold_sizes(self):
        breed = np.repeat([0, 0, 1, 1, 2, 2, 3, 3, 4, 4], [9, 11, 9, 17, 16, 8, 13, 12, 14, 17])
        sex = np.array(["female", "male"] * 5).repeat([9, 11, 9, 17, 16, 8, 13, 12, 14, 17])
        fold = t.held_out_folds(breed, sex, np.random.default_rng(2))
        self.assertEqual(sorted(np.bincount(fold).tolist()), [25, 25, 25, 25, 26])
        for b in range(5):
            for s in ("female", "male"):
                sizes = np.bincount(fold[(breed == b) & (sex == s)], minlength=5)
                self.assertLessEqual(sizes.max() - sizes.min(), 1)

    def test_macro_f1_matches_sklearn_and_resamples_keep_breed_sizes(self):
        rng = np.random.default_rng(3)
        breed = rng.integers(0, 5, 30)
        counts = rng.integers(0, 5, (30, 5)).astype(float)
        truth = np.repeat(np.repeat(breed, 5), counts.astype(int).ravel())
        guess = np.repeat(np.tile(np.arange(5), 30), counts.astype(int).ravel())
        self.assertAlmostEqual(t.macro_f1(t.confusion(counts, breed)), f1_score(truth, guess, average="macro"))
        w = t.dog_resamples(breed, rng, 50)
        for b in range(5):
            self.assertTrue(np.all(w[:, breed == b].sum(1) == np.sum(breed == b)))
        np.testing.assert_allclose(t.confusion(counts, breed, np.ones((1, 30)))[0], t.confusion(counts, breed))
        same = np.stack([counts, counts])
        boot = t.macro_f1(t.confusion(same, breed, w))
        self.assertTrue(np.all(boot[:, 0] == boot[:, 1]))

    def test_permutation_keeps_breed_mix_within_each_sex(self):
        rng = np.random.default_rng(4)
        breed, sex = rng.integers(0, 5, 40), np.array(["female", "male"])[rng.integers(0, 2, 40)]
        fake = t.permute_within_sex(breed, sex, rng)
        for s in ("female", "male"):
            self.assertEqual(sorted(fake[sex == s]), sorted(breed[sex == s]))
        self.assertFalse(np.array_equal(fake, breed))

    def test_decision_rules(self):
        ok = [0.06] * 20
        self.assertEqual(t.t6_verdict(0.068, [0.056, 0.082], ok), "supported")
        self.assertEqual(t.t6_verdict(0.068, [0.056, 0.082], ok[:-1] + [-0.01]), "inconclusive")
        self.assertEqual(t.t6_verdict(0.01, [-0.01, 0.04], ok), "contradicted")
        self.assertEqual(t.t6_verdict(0.04, [0.01, 0.07], ok), "inconclusive")
        rule = lambda **k: t.agreement(**{"verdict": "supported", "random": 0.5, "held": 0.43, "gap": 0.07,
                                          "interval": [0.05, 0.09], "draw_gaps": ok, "p": 0.01, **k})
        self.assertEqual(rule(), "reproduced")
        self.assertEqual(rule(random=0.53, gap=0.08), "verdict reproduced, numerical discrepancy")
        self.assertEqual(rule(gap=0.084), "verdict reproduced, numerical discrepancy")
        for bad in ({"gap": 0.049}, {"interval": [0.0, 0.09]}, {"draw_gaps": ok[:-1] + [0.0]}, {"p": 0.05}):
            self.assertEqual(rule(**bad), "not reproduced")

    def test_scoring_on_separable_synthetic_breeds(self):
        rng = np.random.default_rng(5)
        breed, sex = np.repeat(np.arange(5), 2), np.array(["female", "male"] * 5)
        dog = np.repeat(np.arange(10), 20)
        X = rng.normal(size=(200, 41))
        X[np.arange(200), breed[dog]] += 6
        r, h, capped = t.both_arms(X, dog, breed, sex, np.random.default_rng(6), np.random.default_rng(7))
        self.assertEqual((r.sum(), h.sum(), capped), (200, 200, 0))
        self.assertEqual((t.macro_f1(t.confusion(r, breed)), t.macro_f1(t.confusion(h, breed))), (1.0, 1.0))
        t._init(X, dog, breed, sex)
        with patch.object(t, "DRAWS", (11, 12)):
            real = [t._task(("real", s)) for s in t.DRAWS]
            perms = [t._task(("perm", k)) for k in (1, 2, 3)]
        self.assertTrue(np.array_equal(real[0][0], t._task(("real", 11))[0]))
        for _, fake, _, _ in perms:
            self.assertEqual(sorted(fake[sex == "male"]), sorted(breed[sex == "male"]))
        perm = np.array([o[0] for o in perms])
        out = t.summarize(np.array([o[0] for o in real]), np.array([o[1] for o in real]), perm, breed,
                          ["a", "b", "c", "d", "e"])
        self.assertEqual((out["random_split"]["mean"], out["dog_held_out"]["mean"], out["gap"]["mean"]), (1, 1, 0))
        self.assertEqual(out["gap"]["interval"], [0, 0])
        self.assertAlmostEqual(out["shuffled_label_control"]["held_out_p"], 0.25)
        self.assertAlmostEqual(out["shuffled_label_control"]["chance_mean_shuffled_held_out"], perm[:, 1].mean())
        self.assertEqual(out["t6_rule_verdict"], "contradicted")
        self.assertEqual(out["agreement_with_t6"], "not reproduced")
        self.assertEqual(out["random_split"]["per_class"]["support_clips_per_draw"]["a"], 40)


if __name__ == "__main__":
    unittest.main()
