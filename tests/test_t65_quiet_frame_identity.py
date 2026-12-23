import hashlib
import itertools
import unittest

from experiments import t65_quiet_frame_identity as q
from experiments import t6_residual_frames as t58
from experiments import t65_quiet_frame_identity_explore as x

np = q.np


def rows(dog, numbers, breed="husky"):
    return [{"filename": f"{n}_{breed}_M_{dog}.wav", "breed": breed, "sex": "male", "dog_id": dog}
            for n in numbers]


class BandTest(unittest.TestCase):
    def test_bands_follow_file_rank_and_skip_excluded_files(self):
        big = rows("dog_1", [3 * k + 7 for k in range(600)])  # 600 files, gaps in the numbering
        small = rows("dog_2", range(100))  # under 500 rows: not eligible
        excluded = {r["filename"] for r in big[::4]}
        out = q.bands(big[::-1] + small, excluded)
        rank = {r["filename"]: k for k, r in enumerate(big)}
        self.assertEqual({d for d, _, _ in out}, {"dog_1"})
        for band, (lo, hi) in zip("RNF", ((0, 60), (60, 120), (540, 600))):
            got = [rank[r["filename"]] for d, b, r in out if b == band]
            self.assertEqual(len(got), 30)
            self.assertTrue(all(lo <= k < hi and k % 4 for k in got))
        self.assertEqual(out, q.bands(big + small, excluded))  # input order does not matter

    def test_git_blob_digest_for_files_outside_lfs(self):
        self.assertEqual(q.published_digest(b"", "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"),
                         "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391")
        self.assertEqual(q.published_digest(b"ab", "0" * 64), hashlib.sha256(b"ab").hexdigest())

    def test_verdict_bars(self):
        self.assertEqual(q.verdict([0.8, 1.1], [0.6, 0.9]), "supported: channel reading")
        self.assertEqual(q.verdict([0.1, 0.49], [0.6, 0.9]), "contradicted: channel reading falsified")
        self.assertEqual(q.verdict([0.3, 0.9], [0.6, 0.9]), "inconclusive")
        self.assertEqual(q.verdict([0.9, 1.0], [0.5, 0.9]), "inconclusive")


@unittest.skipIf(np is None, "needs experiments/dogspeak_requirements.txt")
class SwapTest(unittest.TestCase):
    def test_pair_shares_equal_the_literal_distance_rule_with_half_ties(self):
        rng = np.random.default_rng(1)
        ref = rng.normal(size=(4, 5))
        tests = [rng.normal(size=(n, 5)) for n in (3, 4, 5, 6)]
        tests[1][0] = tests[0][0]  # one tied pairing
        got = q.pair_shares(ref, tests)
        for i, j in itertools.combinations(range(4), 2):
            hits = []
            for a in tests[i]:
                for b in tests[j]:
                    own = ((a - ref[i]) ** 2).sum() + ((b - ref[j]) ** 2).sum()
                    swapped = ((a - ref[j]) ** 2).sum() + ((b - ref[i]) ** 2).sum()
                    hits.append(0.5 if abs(own - swapped) < 1e-9 else float(own < swapped))
            self.assertAlmostEqual(got[i, j], np.mean(hits))
            self.assertEqual(got[i, j], got[j, i])
        self.assertAlmostEqual((got[0, 1] * 12) % 1, 0.5)  # 3 x 4 pairings, one tie

    def test_pair_weights_match_an_explicit_dog_resample(self):
        rng = np.random.default_rng(2)
        share = rng.uniform(size=(4, 4))
        share = np.triu(share, 1) + np.triu(share, 1).T
        w = np.array([2, 0, 1, 3])
        drawn = np.repeat(np.arange(4), w)
        pairs = [share[a, b] for a, b in itertools.combinations(drawn, 2) if a != b]
        self.assertAlmostEqual(q.weighted(share, w), np.mean(pairs))
        self.assertAlmostEqual(q.weighted(share, np.ones(4)), share[np.triu_indices(4, 1)].mean())
        full = ~np.eye(4, dtype=bool)
        self.assertAlmostEqual(x.masked(share, w, full), q.weighted(share, w))
        one = np.zeros((4, 4), bool)
        one[0, 3] = one[3, 0] = True
        self.assertAlmostEqual(x.masked(share, w, one), share[0, 3])
        self.assertTrue(np.allclose(q.weighted(share, np.array([w, np.ones(4)])),
                                    [q.weighted(share, w), q.weighted(share, np.ones(4))]))


def synthetic(dogs, channel, seed=3):
    """Clips with a 0.2 s tone over a noise floor. channel=True: the floor's colour marks the dog and
    the tone is shared. channel=False: the tone's pitch marks the dog and the floor is shared."""
    rng, clips = np.random.default_rng(seed), []
    t = np.arange(3200) / 16000
    for d in range(dogs):
        for band in "RNF":
            for _ in range(4):
                floor = rng.normal(size=16000) * 30
                if channel:
                    floor = np.convolve(floor, [1, 0.9 * (2 * d / (dogs - 1) - 1)], "same")
                x = floor.copy()
                x[6400:9600] += 10000 * np.sin(2 * np.pi * (300 if channel else 300 + 250 * d) * t)
                level = t58.frame_levels(x)
                quiet, loud = t58.masks(level, 30)
                clips.append({"dog": f"dog_{d}", "band": band, "breed": "husky", "x": x,
                              "quiet": quiet, "loud": loud, "level": level})
    return clips


@unittest.skipIf(np is None, "needs experiments/dogspeak_requirements.txt")
class PlantedTest(unittest.TestCase):
    def test_a_planted_voice_cue_is_found_only_in_the_loud_arm(self):
        out, acc, _, _ = q.compare(synthetic(4, channel=False), ("quiet", "loud"))
        self.assertGreater(acc["loud", "F"], 0.95)
        self.assertLess(acc["quiet", "F"], 0.8)
        self.assertEqual(set(out["loud"]), {"acc_N", "acc_F", "far_over_near"})

    def test_describe_counts_dogs_not_breeds(self):
        part = q.describe(synthetic(4, channel=False), {}, 0)
        self.assertEqual((part["dogs"], part["clips"], part["dogs_by_breed"]), (4, 48, {"husky": 4}))

    def test_a_planted_channel_cue_is_found_in_the_quiet_arm(self):
        # The floor also colours the mel bands of the loud frames away from the tone, so both arms find it.
        out, acc, boot, _ = q.compare(synthetic(4, channel=True), ("quiet", "loud"), null=("quiet",))
        self.assertGreater(acc["quiet", "F"], 0.85)
        self.assertEqual(len(boot["quiet", "F"]), q.BOOTS)
        self.assertGreaterEqual(out["quiet"]["null_F"]["p"], 1 / (1 + q.PERMS))


@unittest.skipIf(np is None, "needs experiments/dogspeak_requirements.txt")
class AdmitTest(unittest.TestCase):
    def test_drop_reasons_and_the_per_band_minimum(self):
        rng = np.random.default_rng(4)
        good = synthetic(2, channel=False)[0]["x"]

        def pcm(x):
            return np.clip(x, -32768, 32767).astype("<i2").tobytes()
        audio = {"short": pcm(good[:3000]), "silent": bytes(32000), "copy_a": pcm(good * 0.5),
                 "copy_b": pcm(good * 0.5), "tone": pcm(3000 * np.sin(np.arange(16000) * 0.3)),
                 "bad": None}
        candidates = []
        for dog, band, name in [("dog_1", b, n) for b, n in zip("RNF", ("r", "n", "f"))] + [
                ("dog_1", "R", n) for n in ("short", "silent", "copy_a", "copy_b", "tone", "bad")] + [
                ("dog_2", "R", "r2"), ("dog_2", "N", "n2")]:
            audio.setdefault(name, pcm(good + rng.normal(size=16000)))
            candidates.append((dog, band, {"filename": name, "breed": "husky"}))
        clips, drops, dropped = q.admit(candidates, audio, 30, 1)
        self.assertEqual(drops, {"too_short": 1, "silent": 1, "repeated_pcm": 2, "few_quiet": 1,
                                 "unreadable": 1})
        self.assertEqual(dropped, 1)  # dog_2 has no F clip
        self.assertEqual([(c["dog"], c["band"]) for c in clips], [("dog_1", b) for b in "RNF"])


if __name__ == "__main__":
    unittest.main()
