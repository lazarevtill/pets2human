"""Synthetic checks for experiments/b01_audioset_speech.py. No real labels."""

import tempfile
import unittest
from pathlib import Path

try:
    import numpy as np
except ModuleNotFoundError as exc:
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import b01_audioset_speech as f

BIRD = "Chirp, tweet"


def clip(calls, speech, sound="Bark"):
    ev = {"span": [0, 10_000]}
    if calls:
        ev[sound] = calls
    if speech:
        ev["Speech"] = speech
    return ev


def reverse(ev):
    return {k: [f.LENGTH - v[1], f.LENGTH - v[0]] if k == "span" else [(f.LENGTH - b, f.LENGTH - a) for a, b in v]
            for k, v in ev.items()}


def trains(rng, mean_on, mean_off):
    """A stationary on/off track, cut to the 10 s clip."""
    t, out = -20_000 + rng.exponential(mean_off), []
    while t < f.LENGTH:
        b = t + rng.exponential(mean_on)
        if b > 0:
            out.append((round(max(t, 0)), round(min(b, f.LENGTH))))
        t = b + rng.exponential(mean_off)
    return out


def subtract(track, holes):
    for h0, h1 in holes:
        track = [p for a, b in track for p in ((a, min(b, h0)), (max(a, h1), b)) if p[1] > p[0]]
    return track


def world(name, sound, n, seed):
    rng, out = np.random.default_rng(seed), []
    for _ in range(n):
        speech, calls = trains(rng, 1200, 3000), trains(rng, 700, 3500)
        if name == "masking" and sound == "Bark":  # voices under a bark are lost, up to 80 ms past either edge
            speech = subtract(speech, [(a - rng.integers(1, 80), b + rng.integers(1, 80)) for a, b in calls])
        if name == "sloppy":  # voices avoid every sound; every end is marked late, voices less so
            speech = subtract(speech, [(a - 150, b + 150) for a, b in calls])
            speech = [(a, min(b + int(rng.integers(0, 100)), f.LENGTH)) for a, b in speech]
            calls = [(a, min(b + int(rng.integers(0, 900)), f.LENGTH)) for a, b in calls]
        if name == "response" and sound == "Bark":
            speech += [(b + g, min(b + g + 800, f.LENGTH)) for _, b in calls
                       for g in [int(rng.integers(200, 1500))] if rng.random() < 0.3 and b + g < f.LENGTH]
        if name == "dog_answers" and sound == "Bark":
            calls += [(b + g, min(b + g + 500, f.LENGTH)) for _, b in speech
                      for g in [int(rng.integers(200, 1500))] if rng.random() < 0.3 and b + g < f.LENGTH]
        out.append(clip(calls, speech, sound))
    return out


def leans(name, n=6000):
    dogs = f.layout(world(name, "Bark", n, 1), f.CALLS)
    birds = f.layout(world(name, BIRD, n, 2), f.BIRD)
    return f.lean(f.table(dogs).sum(0)), f.lean(f.table(birds).sum(0))


def one(calls, speech, **kw):
    """(share after, eligible after, share before, eligible before) of a single clip."""
    return tuple(f.table(f.layout([clip(calls, speech)], f.CALLS), **kw)[0])


class Worlds(unittest.TestCase):
    def test_masking_only_gives_no_difference(self):
        dog, bird = leans("masking")
        self.assertLess(abs(dog), 0.06)
        self.assertLess(abs(dog - bird), 0.06)

    def test_sloppy_ends_tilt_both_sounds_alike(self):
        dog, bird = leans("sloppy")
        self.assertLess(dog, -0.08)  # the world does tilt the lean, so the baseline has something to remove
        self.assertLess(abs(dog - bird), 0.06)

    def test_planted_response_is_positive(self):
        dog, bird = leans("response")
        self.assertGreater(dog - bird, 0.04)  # 2 SE; a 30% reply rate among dense barks gives only about 0.08

    def test_dog_answering_speech_is_negative(self):
        dog, bird = leans("dog_answers")
        self.assertLess(dog - bird, -0.04)


class Definitions(unittest.TestCase):
    def test_bouts_merge_at_half_a_second_and_keep_types(self):
        self.assertEqual(f.join([(0, 100, "bark"), (600, 700, "yip")], 500), [[0, 700, {"bark", "yip"}]])
        self.assertEqual(len(f.join([(0, 100, "bark"), (601, 700, "bark")], 500)), 2)
        self.assertEqual(f.join([(0, 900, 0), (100, 200, 0), (1150, 1200, 0)], 250), [[0, 1200, {0}]])
        L = f.layout([{**clip([(3000, 3100)], []), "Yip": [(3400, 3500)], "Growling": [(5000, 5100)]}], f.CALLS)
        self.assertEqual(L.kind.tolist(), ["mixed", "growl"])

    def test_window_edges(self):
        call = [(4000, 5000)]
        for start, hit in ((5001, 1), (7000, 1), (7001, 0)):
            self.assertEqual(one(call, [(start, 9000)])[:2], (hit, 1), start)
        for end, hit in ((3999, 1), (2000, 1), (1999, 0)):
            self.assertEqual(one(call, [(500, end)])[2:], (hit, 1), end)
        self.assertEqual(one(call, [(5200, 9000)], lo=200)[0], 0)
        self.assertEqual(one(call, [(5201, 9000)], lo=200)[0], 1)
        self.assertEqual(one(call, [(500, 3800)], lo=200)[2], 0)
        self.assertEqual(one(call, [(500, 3799)], lo=200)[2], 1)

    def test_speech_touching_the_boundary_is_active_in_both_directions(self):
        self.assertEqual(one([(4000, 5000)], [(5000, 6000)])[1], 0)
        self.assertEqual(one([(4000, 5000)], [(3000, 4000)])[3], 0)
        self.assertEqual(one([(4000, 5000)], [(4500, 5500)]), (0, 0, 0, 1))  # speech under the end only

    def test_time_limits_and_one_direction_only(self):
        self.assertEqual(one([(1999, 8000)], [(9000, 9500)]), (1, 1, 0, 0))
        self.assertEqual(one([(2000, 8001)], [(500, 900)]), (0, 0, 1, 1))
        self.assertEqual(one([(1999, 8000)], [(9000, 9500)], both=True), (0, 0, 0, 0))
        # a clip eligible in one direction only enters only that direction's mean
        M = f.table(f.layout([clip([(1000, 3000)], [(4000, 4500)]), clip([(4000, 5000)], [])], f.CALLS))
        self.assertEqual((M.sum(0)[0] / M.sum(0)[1], M.sum(0)[3]), (0.5, 1))

    def test_clip_share_is_over_its_eligible_bouts(self):
        self.assertEqual(one([(2500, 2600), (4000, 4100), (7000, 7100)], [(4500, 5000)])[0], 2 / 3)

    def test_reversing_every_clip_flips_the_sign(self):
        for name in ("masking", "sloppy", "response"):
            evs = world(name, "Bark", 400, 5)
            for kw in ({}, {"reach": 1000}, {"lo": 200}, {"both": True}):
                t = [f.table(f.layout(e, f.CALLS), **kw).sum(0) for e in (evs, [reverse(ev) for ev in evs])]
                np.testing.assert_allclose(t[0], t[1][[2, 3, 0, 1]])
                self.assertEqual(f.lean(t[0]), -f.lean(t[1]))

    def test_groups(self):
        clips = {"growl alone": clip([(1, 2)], [], "Growling"), "howl alone": clip([(1, 2)], [], "Howl"),
                 "growl and pant": {**clip([(1, 2)], [], "Growling"), "Pant (dog)": [(3, 4)]},
                 "dog, no call": clip([(1, 2)], [], "Dog"), "bird": clip([(1, 2)], [], BIRD),
                 "bird and dog": {**clip([(1, 2)], [], BIRD), "Dog": [(3, 4)]},
                 "bird and growl": {**clip([(1, 2)], [], BIRD), "Growling": [(3, 4)]}}
        self.assertEqual(f.dog_clips(clips), [clips["growl and pant"]])
        self.assertEqual(f.other_clips(clips, f.BIRD), [clips["bird"]])

    def test_verdict(self):
        self.assertEqual(f.verdict([0.01, 0.3], 0.10, [0.001, 0.2]), "supported")
        self.assertEqual(f.verdict([-0.01, 0.3], 0.12, [0.001, 0.2]), "inconclusive")
        self.assertEqual(f.verdict([0.01, 0.3], 0.09, [0.001, 0.2]), "inconclusive")
        self.assertEqual(f.verdict([0.01, 0.3], 0.05, [0.001, 0.0999]), "contradicted")


class Pipeline(unittest.TestCase):
    def test_digest_and_video_checks(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.tsv"
            p.write_bytes(b"abc")
            f.check_digest(p, "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
            with self.assertRaises(SystemExit):
                f.check_digest(p, "0" * 64)
        f.check_videos({"a_b_0": {}, "a_c_0": {}}, {"a_d_0": {}})
        with self.assertRaises(SystemExit):
            f.check_videos({"a_b_0": {}}, {"a_b_30000": {}})
        with self.assertRaises(SystemExit):
            f.check_videos({"a_b_0": {}, "a_b_30000": {}})

    def test_load_reads_whole_milliseconds(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / f.NAMES).write_text("".join(f"/m/{i}\t{n}\n" for i, n in enumerate(sorted(f.USED) + ["Wind"])))
            mid = {n: f"/m/{i}" for i, n in enumerate(sorted(f.USED) + ["Wind"])}
            (Path(d) / f.EVAL).write_text("segment_id\tstart_time_seconds\tend_time_seconds\tlabel\n"
                                          f"v_0\t1.001\t2.300\t{mid['Bark']}\nv_0\t0.000\t9.950\t{mid['Wind']}\n")
            self.assertEqual(f.load(d, f.EVAL), {"v_0": {"span": [0, 9950], "Bark": [(1001, 2300)]}})

    def test_analyse_and_power_run_end_to_end(self):
        clips = dict(enumerate(world("response", "Bark", 300, 3) + world("response", BIRD, 300, 4)
                               + world("response", "Thunder", 100, 6)))
        out = f.analyse(clips, draws=200, swaps=50)
        self.assertGreater(out["primary"]["dog"]["I"]["value"], 0)
        self.assertLess(out["control_swapped_speech"]["dog"]["share_of_null_at_or_above_real"], 0.05)
        self.assertEqual(len(out["secondary"]["8_time_profile_0.25s_bins"]["dog"]["speech_starts_after"]), 12)
        made = f.calibrate(clips, rates=(0.0, 0.5), repeats=2)
        self.assertGreater(made[1]["I"], made[0]["I"])
        p = f.power(clips, sims=20, draws=100, levels=(0.2,), planted=np.array([0.0, 0.8]))["by_level"]["0.2"]
        self.assertGreater(p["cells"][1]["supported"], p["cells"][0]["supported"])


if __name__ == "__main__":
    unittest.main()
