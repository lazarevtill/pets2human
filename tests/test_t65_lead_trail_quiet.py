import hashlib
import io
import random
import unittest
import wave
from unittest import mock

from experiments import t65_lead_trail_quiet as t

np = t.np


def wav(samples, channels=1, rate=16000):
    out = io.BytesIO()
    with wave.open(out, "wb") as audio:
        audio.setnchannels(channels)
        audio.setsampwidth(2)
        audio.setframerate(rate)
        audio.writeframes(np.asarray(samples, "<i2").tobytes())
    return out.getvalue()


class BandTest(unittest.TestCase):
    def test_bands_rank_by_file_number_skip_excluded_and_keep_the_seeded_order(self):
        rows = [{"dog_id": "dog_1", "filename": f"{k}_husky_M_dog_1.wav"} for k in range(600)]
        rows += [{"dog_id": "dog_2", "filename": f"{k}_pug_F_dog_2.wav"} for k in range(499)]
        excluded = {"0_husky_M_dog_1.wav", "590_husky_M_dog_1.wav"}
        out = t.bands(rows, excluded)
        self.assertEqual(set(out), {("dog_1", b) for b in t.BANDS})
        numbers = {b: sorted(t.number(n) for n in out["dog_1", b]) for b in t.BANDS}
        self.assertEqual(numbers["R"], list(range(1, 60)))
        self.assertEqual(numbers["N"], list(range(60, 120)))
        self.assertEqual(numbers["F"], [k for k in range(540, 600) if k != 590])
        rng, expected = random.Random(t.SEED), []
        for band, ranks in (("R", range(1, 60)), ("N", range(60, 120))):
            pool = [f"{k}_husky_M_dog_1.wav" for k in ranks]
            rng.shuffle(pool)
            expected.append(pool)
        self.assertEqual([out["dog_1", "R"], out["dog_1", "N"]], expected)
        with mock.patch.object(t, "POSITIONS", 30):
            self.assertEqual(t.bands(rows, excluded)["dog_1", "F"], out["dog_1", "F"][:30])

    def test_an_unpinned_listing_stops_before_any_clip_is_read(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(t, "metadata", return_value=([], {})):
            (Path(folder) / "listing.csv").write_text("a.wav,abc\n")
            with self.assertRaisesRegex(ValueError, "listing.csv is not the pinned version"):
                t.candidates(Path(folder))

    def test_published_digest_is_sha256_or_the_git_blob_sha1(self):
        self.assertTrue(t.published(b"abc", hashlib.sha256(b"abc").hexdigest()))
        self.assertTrue(t.published(b"", "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"))
        self.assertTrue(t.published(b"hello\n", "ce013625030ba8dba906f756967f9e9ca394464a"))
        self.assertFalse(t.published(b"hello", "ce013625030ba8dba906f756967f9e9ca394464a"))


@unittest.skipIf(np is None, "needs experiments/dogspeak_requirements.txt")
class FrameTest(unittest.TestCase):
    def test_usable_drops_by_first_reason_and_all_copies(self):
        rng = np.random.default_rng(0)
        loud = (rng.normal(size=8000) * 100).astype(int)
        data = {"ok": wav(loud), "stereo": wav(np.r_[loud, loud], channels=2), "short": wav(loud[:3000]),
                "silent": wav(np.zeros(8000)), "a": wav(loud[::-1]), "b": wav(loud[::-1]), "empty": b""}
        kept, dropped = t.usable(list(data), data)
        self.assertEqual(list(kept), ["ok"])
        self.assertEqual(dropped, {"unreadable": 2, "too_short": 1, "silent": 1, "pcm_copy": 2})

    def test_sides_split_quiet_frames_around_the_near_peak_run(self):
        level = np.full(40, -60.0)
        level[10], level[25], level[18] = 0.0, -5.0, -25.0
        lead, trail, near = t.sides(level)
        self.assertEqual(near.tolist(), [10, 25])
        self.assertEqual(lead.tolist(), list(range(0, 6)))
        self.assertEqual(trail.tolist(), list(range(30, 40)))
        a, b = t.nearest(lead, trail)
        self.assertEqual((a.tolist(), b.tolist()), (list(range(0, 6)), list(range(30, 36))))
        lead, trail, _ = t.sides(level, gap=10)
        self.assertEqual((lead.tolist(), trail.tolist()), ([0], list(range(35, 40))))
        a, b = t.nearest(np.array([1, 2, 3]), np.array([], int))
        self.assertEqual((len(a), len(b)), (0, 0))

    def test_exploratory_picks_take_the_far_ends_or_the_quietest_frames(self):
        from experiments import t65_lead_trail_quiet_explore as e
        level = -np.arange(20.0)
        lead, trail = np.array([0, 1, 2, 3]), np.array([10, 11, 12, 13, 14, 15])
        self.assertEqual([s.tolist() for s in e.pick(lead, trail, level, "nearest")], [[0, 1, 2, 3], [10, 11, 12, 13]])
        self.assertEqual([s.tolist() for s in e.pick(lead, trail, level, "farthest")], [[0, 1, 2, 3], [12, 13, 14, 15]])
        level[1], level[2] = -50, -40
        lead, trail = np.array([0, 1, 2, 3, 4]), np.array([10, 11, 12])
        self.assertEqual([s.tolist() for s in e.pick(lead, trail, level, "quietest")], [[1, 2, 4], [10, 11, 12]])

    def test_edge_counts_find_clip_starts_ends_and_earlier_sound(self):
        from experiments import t65_lead_trail_quiet_explore as e

        def level(frames, peaks, above=()):
            x = np.full(frames, -60.0)
            x[list(peaks)] = 0.0
            x[list(above)] = -25.0
            return x
        levels = {"plain": level(40, (10, 30)), "some": level(40, (10, 30), (2,)),
                  "all": level(40, (10, 30), (0,)), "inner": level(70, (20, 40)),
                  "late": level(70, (30, 60))}
        split = {n: t.sides(x) for n, x in levels.items()}
        chosen = {("dog_0", b): ["inner"] * 4 for b in ("R", "F")} | {("dog_1", b): ["plain"] * 4 for b in ("R", "F")}
        out = e.edges(chosen, split, levels, list(levels))
        self.assertEqual(out["selected_leading_touches_clip_start"], 4)
        self.assertEqual(out["selected_trailing_touches_clip_end"], 4)
        self.assertEqual(out["above_gate_frame_before_selected_leading"], {"some": 2, "all": 1})
        self.assertEqual(out["dogs_eligible_without_edge_frames"], {"clips_per_band_8": 0, "clips_per_band_4": 1})


@unittest.skipIf(np is None, "needs experiments/dogspeak_requirements.txt")
class ScoreTest(unittest.TestCase):
    def test_swap_shares_match_the_literal_four_distance_rule(self):
        rng = np.random.default_rng(1)
        ref, test = rng.normal(size=(4, 5)), rng.normal(size=(17, 5))
        dog = np.r_[np.zeros(5), np.ones(4), np.full(4, 2), np.full(4, 3)].astype(int)
        s = t.shares(test, dog, ref)
        for i in range(4):
            for j in range(i + 1, 4):
                hits = [float(((ti - ref[i]) ** 2).sum() + ((tj - ref[j]) ** 2).sum()
                              < ((ti - ref[j]) ** 2).sum() + ((tj - ref[i]) ** 2).sum())
                        for ti in test[dog == i] for tj in test[dog == j]]
                self.assertAlmostEqual(s[i, j], np.mean(hits))
        self.assertEqual(s[np.tril_indices(4)].tolist(), [0.0] * 10)
        same = t.shares(np.ones((2, 5)), np.array([0, 1]), ref[:2])
        self.assertEqual(same[0, 1], 0.5)

    def test_pair_weights_equal_an_explicit_dog_resample(self):
        rng = np.random.default_rng(2)
        s = np.triu(rng.uniform(size=(4, 4)), 1)
        got = t.accuracy(s, np.array([[2, 0, 1, 1], [1, 1, 1, 1]]))
        self.assertAlmostEqual(got[0], (2 * s[0, 2] + 2 * s[0, 3] + s[2, 3]) / 5)
        self.assertAlmostEqual(got[1], s[np.triu_indices(4, 1)].mean())
        weights, perms = t.draws(5)
        self.assertEqual(weights.shape, (t.BOOT, 5))
        self.assertTrue((weights.sum(1) == 5).all())
        self.assertEqual(len(perms), t.PERMS)

    def test_verdict_bars(self):
        self.assertEqual(t.verdict([0.6, 0.8], [0.6, 0.8], [-0.03, 0.049]), "channel reading")
        self.assertEqual(t.verdict([0.6, 0.8], [0.6, 0.8], [-0.03, 0.05]), "inconclusive: unresolved")
        self.assertEqual(t.verdict([0.45, 0.6], [0.6, 0.8], [0.01, 0.2]), "tail-leak reading")
        self.assertEqual(t.verdict([0.5, 0.6], [0.6, 0.8], [0.001, 0.2]), "tail-leak reading")
        self.assertEqual(t.verdict([0.51, 0.7], [0.6, 0.9], [0.01, 0.2]), "inconclusive: mixed")
        self.assertEqual(t.verdict([0.45, 0.6], [0.48, 0.6], [-0.1, 0.1]), "inconclusive: no match")
        self.assertEqual(t.verdict([0.45, 0.6], [0.55, 0.7], [-0.01, 0.2]), "inconclusive: unresolved")


def clips(kind, dogs=4, per_band=8, seed=3):
    """1 s clips with a loud 600 Hz bark in the middle. 'channel': a dog-specific hum under the whole clip.
    'tail': a dog-specific decaying tone right after the bark only, 40 dB below the peak."""
    rng, n = np.random.default_rng(seed), np.arange(16000)
    chosen, kept = {}, {}
    for d in range(dogs):
        tone = np.sin(2 * np.pi * (400 + 900 * d) * n / 16000)
        for band in t.BANDS:
            names = [f"{d}{band}{i}" for i in range(per_band)]
            chosen[f"dog_{d}", band] = names
            for name in names:
                start = int(rng.integers(5600, 7000))
                x = rng.normal(size=16000)
                x[start:start + 3200] += 10000 * np.sin(2 * np.pi * 600 * n[:3200] / 16000)
                if kind == "channel":
                    x += 3 * tone
                else:
                    end = start + 3200
                    x[end:end + 3200] += 100 * np.exp(-n[:3200] / 1600) * tone[end:end + 3200]
                kept[name] = x
    return chosen, kept


@unittest.skipIf(np is None, "needs experiments/dogspeak_requirements.txt")
class PlantedCueTest(unittest.TestCase):
    def run_kind(self, kind):
        chosen, kept = clips(kind)
        with mock.patch.multiple(t, MIN_DOGS=3, BOOT=50, PERMS=9):
            return t.analyse(chosen, kept, {f"dog_{d}": "x" for d in range(4)})

    def test_a_hum_under_the_whole_clip_is_found_on_both_sides(self):
        out = self.run_kind("channel")
        self.assertEqual(out["primary_admission"]["dogs"], 4)
        self.assertGreater(out["primary"]["leading"]["acc"], 0.95)
        self.assertGreater(out["primary"]["trailing"]["acc"], 0.95)
        self.assertEqual(out["verdict"], "channel reading")
        self.assertEqual(out["near_band_item2"]["dogs"], 4)

    def test_a_tail_after_the_bark_is_found_on_the_trailing_side_only(self):
        out = self.run_kind("tail")
        self.assertGreater(out["primary"]["trailing"]["acc"], 0.95)
        self.assertLess(out["primary"]["leading"]["acc"], 0.8)
        self.assertGreater(out["primary"]["D"]["value"], 0.2)
        self.assertGreater(out["frames_item5"]["per_clip_trailing_minus_leading_mean_db_median"], 10)

    def test_too_few_dogs_block_before_any_score(self):
        chosen, kept = clips("channel", dogs=2)
        out = t.analyse(chosen, kept, {"dog_0": "x", "dog_1": "x"})
        self.assertEqual(set(out), {"primary_admission", "verdict"})
        self.assertTrue(out["verdict"].startswith("blocked"))


if __name__ == "__main__":
    unittest.main()
