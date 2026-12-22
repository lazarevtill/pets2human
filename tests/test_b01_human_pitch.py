import unittest
from unittest import mock

try:
    import numpy as np
    import scipy  # noqa: F401
except ModuleNotFoundError as exc:
    if exc.name not in {"numpy", "scipy"}:
        raise
    raise unittest.SkipTest("needs numpy and scipy") from exc

from experiments import b01_human_pitch as hp

SR = 48000


def tone(hz, seconds=0.5, harmonics=(1.0, 0.6, 0.3), noise=0.05, seed=0):
    t = np.arange(int(seconds * SR)) / SR
    x = sum(a * np.sin(2 * np.pi * hz * (k + 1) * t) for k, a in enumerate(harmonics))
    return x + noise * np.random.default_rng(seed).standard_normal(len(t))


def synthetic(shift, seed, dogs=10, days=7, per_class=8):
    """Kept units of several dogs; AFTER units are `shift` semitones above OTHER units."""
    rng, rows = np.random.default_rng(seed), []
    for d in range(dogs):
        base = 150 * 2 ** rng.normal(0, 0.3)
        for i in range(2 * per_class):
            cls = "AFTER" if i % 2 else "OTHER"
            st = rng.normal(shift if cls == "AFTER" else 0, 2)
            start = 5.0 + 7 * i
            rows.append({"stem": f"s{d}", "order": d, "day": f"day{d % days}", "dog": f"dog{d}",
                         "start": start, "end": start + rng.uniform(0.3, 1.0), "cls": cls,
                         "hz": base * 2 ** (st / 12), "db": rng.normal(-30, 3),
                         "voiced": 20, "frames": 30})
    return rows


class HumanPitchTest(unittest.TestCase):
    def test_units_follow_the_two_second_rule(self):
        dog = [(3.0, 4.0)]
        human = [(3.5, 4.5), (4.0, 4.5), (5.9, 6.2), (6.0, 6.5), (0.5, 0.9), (2.5, 3.0), (10.0, 11.0)]
        got = [u and u[2] for u in hp.units(dog, human)]
        # overlap; touching end; gap 1.9 s; gap 2.0 s; session start without a dog sound;
        # 2.5 s into the session with no dog sound yet; long gap
        self.assertEqual(got, [None, "AFTER", "AFTER", "OTHER", None, "OTHER", "OTHER"])

    def test_tracker_finds_the_fundamental_across_the_range(self):
        for hz in (80, 120, 200, 310, 550):
            found, frames = hp.f0(tone(hz))
            self.assertEqual(frames, 47)  # (24000 - 1920) // 480 + 1
            self.assertGreater(len(found), 40, hz)
            self.assertLess(abs(12 * np.log2(np.median(found) / hz)), 0.15, hz)

    def test_octave_guard_with_a_strong_second_harmonic(self):
        found, _ = hp.f0(tone(140, harmonics=(0.4, 1.0, 0.5)))
        self.assertLess(abs(12 * np.log2(np.median(found) / 140)), 0.15)

    def test_noise_and_rumble_are_not_voiced(self):
        noise = np.random.default_rng(1).standard_normal(SR)
        self.assertLess(len(hp.f0(noise)[0]), 5)
        t = np.arange(SR) / SR
        rumble = np.sin(2 * np.pi * 20 * t) + 0.3 * noise
        self.assertLess(len(hp.f0(hp.highpass(rumble))[0]), 5)
        self.assertEqual(len(hp.f0(np.sin(2 * np.pi * 20 * t))[0]), 0)  # no interior peak
        self.assertEqual(hp.f0(np.zeros(1000))[1], 0)

    def test_measure_drops_short_and_silent_segments(self):
        x = np.r_[np.zeros(SR), tone(200, 1.0)]
        hz, db, voiced, frames = hp.measure(x, 1.0, 2.0)
        self.assertAlmostEqual(hz, 200, delta=2)
        self.assertGreater(voiced, 90)
        self.assertEqual(hp.measure(x, 0.0, 0.5)[0], None)
        self.assertEqual(hp.measure(x, 1.0, 1.03)[2:], (0, 0))  # 30 ms: shorter than one frame

    def test_verdict_bounds(self):
        self.assertEqual(hp.verdict(1.2, 3.0), "supported within scope")
        self.assertEqual(hp.verdict(-3.0, -1.1), "supported within scope")
        self.assertEqual(hp.verdict(-0.9, 0.95), "contradicted")
        self.assertEqual(hp.verdict(0.5, 1.5), "inconclusive")
        self.assertEqual(hp.verdict(-2.0, 2.0), "inconclusive")

    def test_matching_pairs_closest_durations_once(self):
        mk = lambda cls, start, dur: {"day": "d", "dog": "x", "order": 0, "stem": "s", "cls": cls,
                                      "start": start, "end": start + dur, "st": 1.0 if cls == "AFTER" else 0.0}
        kept = [mk("AFTER", 0, 0.5), mk("AFTER", 10, 2.0), mk("AFTER", 20, 0.6), mk("AFTER", 30, 0.7),
                mk("OTHER", 40, 0.55), mk("OTHER", 50, 0.9), mk("OTHER", 60, 0.62), mk("OTHER", 70, 0.1)]
        self.assertEqual(hp.matched(kept), {("d", "x"): 1.0})  # three pairs; 2.0 s and 0.1 s unmatched
        self.assertEqual(hp.matched(kept[:2] + kept[4:6]), {})  # one pair is too few

    def test_blocks_need_both_classes(self):
        mk = lambda cls, start, st: {"day": "d", "dog": "x", "stem": "s", "cls": cls, "start": start, "st": st}
        kept = [mk("AFTER", 1, 2.0), mk("OTHER", 5, 0.0), mk("AFTER", 31, 9.0), mk("OTHER", 65, 0.0),
                mk("AFTER", 70, 1.0)]
        self.assertEqual(hp.blocks(kept), {("d", "x"): 1.5})

    @mock.patch.object(hp, "DRAWS", 400)
    def test_planted_shift_is_recovered(self):
        report = hp.score(synthetic(3.0, seed=2))
        self.assertEqual(report["verdict"], "supported within scope")
        self.assertAlmostEqual(report["primary"]["mean"], 3.0, delta=0.8)
        self.assertLess(report["primary"]["permutation_p"], 0.01)
        self.assertEqual(report["primary"]["dogs"], 10)
        self.assertEqual(report["counts"]["AFTER"]["kept"], 80)

    @mock.patch.object(hp, "DRAWS", 400)
    def test_no_shift_is_not_supported(self):
        report = hp.score(synthetic(0.0, seed=3, per_class=40))
        self.assertEqual(report["verdict"], "contradicted")
        self.assertGreater(report["primary"]["permutation_p"], 0.05)

    def test_units_with_few_voiced_frames_are_dropped(self):
        rows = synthetic(0.0, seed=4, dogs=4)
        for r in rows[:5]:
            r["voiced"] = 4
        kept = hp.normalize(rows)
        self.assertEqual(len(kept), len(rows) - 5)
        self.assertEqual(hp.score(rows)["verdict"], "no primary test: fewer than 5 dogs")


if __name__ == "__main__":
    unittest.main()
