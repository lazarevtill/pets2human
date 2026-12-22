import hashlib
import tempfile
import unittest
import wave
from pathlib import Path
from unittest import mock

from experiments import dogspeak_split_audit as t6
from experiments import t6_residual_frames as r

np = r.np


def clip(rng, quiet=True, seconds=1.0):
    """Low noise with a 0.1 s burst in the middle, or a steady tone with no quiet frames."""
    n = int(seconds * t6.RATE)
    if not quiet:
        return 3000 * np.sin(np.arange(n) * 0.3)
    x = rng.normal(size=n)
    x[n // 2:n // 2 + 1600] += 10000 * np.sin(np.arange(1600) * 0.3)
    return x


@unittest.skipIf(np is None, "needs experiments/dogspeak_requirements.txt")
class FrameRuleTest(unittest.TestCase):
    def test_quiet_frames_keep_their_distance_from_the_bark(self):
        level = np.full(30, -60.0)
        level[15], level[16], level[2] = 0.0, -15.0, -25.0
        quiet, loud = r.masks(level, 30)
        self.assertEqual(np.flatnonzero(quiet).tolist(), [0, 1, 3, 4, 5, 6, 7, 8, 9, 10] + list(range(21, 30)))
        self.assertEqual(np.flatnonzero(loud).tolist(), [15])
        self.assertEqual(r.masks(level, 70)[0].sum(), 0)

    def test_levels_use_t6_frames_and_remove_the_mean(self):
        x = 1000 * np.sin(np.arange(16000) * 0.3) + 500
        level = r.frame_levels(x)
        self.assertEqual(len(level), (16000 - 400) // 160 + 1)
        self.assertTrue(np.allclose(level, 20 * np.log10(1000 / np.sqrt(2)), atol=0.2))
        self.assertTrue(np.isneginf(r.frame_levels(np.full(800, 7.0))).all())


@unittest.skipIf(np is None, "needs experiments/dogspeak_requirements.txt")
class EligibilityTest(unittest.TestCase):
    def test_dogs_need_eight_quiet_clips_and_keep_the_first_twelve(self):
        rng = np.random.default_rng(0)
        rows = [("husky", "male", "a", clip(rng)) for _ in range(15)]
        rows += [("pitbull", "female", "b", clip(rng)) for _ in range(7)]
        rows += [("pitbull", "male", "c", clip(rng, quiet=False)) for _ in range(10)]
        rows += [("pitbull", "male", "d", clip(rng, quiet=i % 2 == 0)) for i in range(16)]
        kept = r.eligible(rows, 30)
        self.assertEqual([c[2] for c in kept], ["a"] * 12 + ["d"] * 8)
        self.assertTrue(all(c[3] >= r.MIN_QUIET and c[4] >= 1 and c[5] > 60 for c in kept))
        found = r.describe(kept, ["husky", "pitbull", "shiba inu"])
        self.assertEqual((found["dogs"], found["clips"]), (2, 20))
        self.assertEqual(found["dogs_female_male_by_breed"],
                         {"husky": [0, 1], "pitbull": [0, 1], "shiba inu": [0, 0]})
        self.assertFalse(found["stop_rule_passed"])
        self.assertIsNone(r.describe([], ["husky"])["median_quiet_frames_per_clip"])

    def test_stop_rule_needs_sixty_dogs_and_eight_per_breed(self):
        def kept(per_breed):
            return [(b, "male", f"{b}{i}", 20, 3, 40.0) for b, n in per_breed.items() for i in range(n)]
        self.assertTrue(r.describe(kept({"a": 52, "b": 8}), ["a", "b"])["stop_rule_passed"])
        self.assertFalse(r.describe(kept({"a": 53, "b": 7}), ["a", "b"])["stop_rule_passed"])
        self.assertFalse(r.describe(kept({"a": 51, "b": 8}), ["a", "b"])["stop_rule_passed"])

    def test_candidates_drop_short_silent_and_repeated_clips_after_the_digest_check(self):
        rng = np.random.default_rng(1)
        sounds = {"0_husky_M_dog_1.wav": clip(rng), "1_husky_M_dog_1.wav": 1000 * rng.normal(size=1600),
                  "2_husky_M_dog_1.wav": np.zeros(8000), "3_husky_M_dog_1.wav": clip(rng, seconds=0.5)}
        sounds["4_husky_M_dog_1.wav"] = sounds["3_husky_M_dog_1.wav"]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "clips").mkdir()
            for name, x in sounds.items():
                with wave.open(str(root / "clips" / name), "wb") as out:
                    out.setparams((1, 2, t6.RATE, 0, "NONE", "not compressed"))
                    out.writeframes(x.astype("<i2").tobytes())
            rows = [{"dog_id": "dog_1", "filename": n, "breed": "husky", "sex": "male"} for n in sounds]
            digest = hashlib.sha256()
            for row in sorted((n, hashlib.sha256((root / "clips" / n).read_bytes()).hexdigest()) for n in sounds):
                digest.update(("\t".join(row) + "\n").encode())
            with mock.patch.object(t6, "metadata", return_value=rows), mock.patch.object(t6, "CLIPS", 1):
                with mock.patch.object(t6, "CANDIDATES_SHA256", digest.hexdigest()):
                    found = r.candidates(root)
                self.assertEqual([(b, s, d, len(x)) for b, s, d, x in found], [("husky", "male", "dog_1", 16000)])
                with self.assertRaisesRegex(ValueError, "pinned release"):
                    r.candidates(root)


if __name__ == "__main__":
    unittest.main()
