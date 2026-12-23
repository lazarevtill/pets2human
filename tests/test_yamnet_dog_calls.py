import struct
import unittest

try:
    import numpy as np

    from experiments import yamnet_dog_calls as y
except ModuleNotFoundError as e:
    if e.name != "numpy":
        raise
    np = None

CC0 = "http://creativecommons.org/publicdomain/zero/1.0/"


def clip(*labels, title="", licence=CC0):
    return {"labels": set(labels), "title": title, "licence": licence}


def heard(bark=0., growl=0., howl=0., seconds=3., centroid=1000., windows=1):
    return {"scores": [[bark, 0, howl, 0, growl, 0]] * windows, "seconds": seconds, "centroid": centroid}


@unittest.skipIf(np is None, "needs numpy")
class Groups(unittest.TestCase):
    def test_rules_follow_the_labels(self):
        for labels, want in [(("Animal", "Dog", "Bark"), ["bark"]), (("Animal", "Dog", "Growling"), ["growl"]),
                             (("Animal", "Dog", "Bark", "Growling"), []), (("Animal", "Growling"), []), (("Animal", "Dog"), []),
                             (("Animal", "Cat", "Meow"), ["other animal", "cat"]), (("Animal", "Cat", "Growling"), []),
                             (("Animal", "Cat", "Dog"), []), (("Animal", "Human_voice"), ["other animal"]),
                             (("Human_voice", "Speech"), ["human voice"]), (("Rain",), ["no animal, no voice"])]:
            self.assertEqual(y.group_of(clip(*labels)), want, labels)

    def test_a_clip_without_a_listed_licence_is_left_out(self):
        for licence in ("", "All rights reserved", "http://creativecommons.org/licenses/by-nd/3.0/"):
            self.assertEqual(y.group_of(clip("Animal", "Dog", "Bark", licence=licence)), [])
        self.assertEqual(len(y.LICENCES), 4)

    def test_title_names_exactly_one_call(self):
        for title, want in [("Dog_Howl_01.wav", "howl"), ("two dogs whining", "whine"), ("Whimper", "whine"), ("howls then whines", None),
                            ("howl & bark", None), ("half growl + whine", None), ("bark", None), ("shaggyhowl", None), ("dog", None)]:
            self.assertEqual(y.group_of(clip("Animal", "Dog", title=title)), [want] if want else [], title)
        self.assertEqual(y.group_of(clip("Animal", "Dog", "Bark", title="howl")), ["bark"])

    def test_draw_caps_an_uploader_and_takes_one_each(self):
        who = {str(i): "big" if i < 50 else f"u{i}" for i in range(80)}
        ids = list(who)
        capped = y.draw(ids, who, 10)
        self.assertEqual(sum(who[i] == "big" for i in capped), 10)
        self.assertEqual(len(capped), 40)
        one = y.draw(ids, who, 1, 20)
        self.assertEqual((len(one), len({who[i] for i in one})), (20, 20))
        self.assertEqual(len(y.draw(ids, who, 1, 300)), 31)
        self.assertEqual(y.draw(ids[::-1], who, 10), capped)
        self.assertNotEqual(y.draw(ids, who, 10, seed=1), capped)


@unittest.skipIf(np is None, "needs numpy")
class Sound(unittest.TestCase):
    def test_crcs_are_read_from_the_last_part_of_a_split_zip(self):
        def entry(name, crc):
            return b"PK\1\2" + b"\0" * 12 + struct.pack("<I", crc) + b"\0" * 8 + struct.pack("<HHH", len(name), 3, 0) + b"\0" * 12 + name + b"xyz"
        self.assertEqual(y.listed_crcs(b"sound" + entry(b"d/", 0) + entry(b"d/12.wav", 7) + entry(b"d/3.wav", 9) + b"PK\5\6"), {"12": 7, "3": 9})

    def test_centroid_is_that_of_the_loudest_window(self):
        t = np.arange(y.SR) / y.SR
        x = np.concatenate([.1 * np.sin(2 * np.pi * 3000 * t), np.zeros(y.SR), np.sin(2 * np.pi * 500 * t)])
        self.assertAlmostEqual(y.centroid(x), 500, delta=40)
        self.assertTrue(np.isnan(y.centroid(np.zeros(100))))

    def test_unbroken_run_is_one_alarm(self):
        self.assertEqual([y.runs(f) for f in ([], [0, 0], [1], [1, 1, 0, 1], [0, 1, 1])], [0, 0, 1, 2, 1])
        a = y.alarms([heard(howl=.05, seconds=30, windows=4), heard(seconds=30)], 50)
        self.assertEqual((a["minutes"], a["at"]["0.05"]["alarms"], a["at"]["0.05"]["alarms_per_minute"]["estimate"]), (1.0, 1, 1.0))
        self.assertEqual((a["at"]["0.05"]["clips_flagged"]["estimate"], a["at"]["0.05"]["windows_flagged"]["estimate"]), (.5, .8))
        self.assertEqual(a["at"]["0.1"]["alarms"], 0)


@unittest.skipIf(np is None, "needs numpy")
class Statistics(unittest.TestCase):
    def test_tie_is_named_bark(self):
        self.assertEqual(y.named([[.2, 0, 0, 0, .2, 0], [0] * 6, [0, .1, .9, .1, .2, 0], [0, 0, 0, .3, .2, 0]]).tolist(),
                         ["bark", "bark", "growl", "bark"])

    def test_each_uploader_counts_once(self):
        t = y.table([1, 1, 1, 0, 0], ["bark"] * 4 + ["growl"], ["a", "a", "a", "b", "a"])
        np.testing.assert_array_equal(t, [[1, 0], [0, np.nan]])
        self.assertEqual(y.averages(t, np.ones((1, 2))).tolist(), [[.5, 0]])

    def test_uploader_with_both_kinds_is_drawn_as_one(self):
        t = np.array([[1, 0], [0, 1], [1, np.nan]])
        w = y.weights(3, 200)
        self.assertTrue((w.sum(1) == 3).all())
        self.assertEqual(w[0].tolist(), [1, 1, 1])
        got = y.averages(t, w)
        for row, (bark, growl) in zip(w, got):
            picks = np.repeat(np.arange(3), row.astype(int))
            self.assertAlmostEqual(bark, t[picks, 0].mean())
            if row[:2].any():
                self.assertAlmostEqual(growl, np.nanmean(t[picks, 1]))
            else:
                self.assertTrue(np.isnan(growl))

    def test_area_matches_pair_counting(self):
        t = np.array([[1, 2], [3, np.nan], [np.nan, 3], [0, np.nan]])
        w = np.array([[1, 1, 1, 1], [2, 0, 1, 1]])
        for row, got in zip(w, y.area(t, w)):
            picks = np.repeat(np.arange(4), row)
            pairs = [(g > b) + .5 * (g == b) for g in t[picks, 1] for b in t[picks, 0] if not np.isnan(g + b)]
            self.assertAlmostEqual(got, np.mean(pairs))

    def test_verdict_table(self):
        for n, ci, want in [(26, [.76, .9], "supported within scope"), (26, [.75, .9], "inconclusive"), (26, [.6, .75], "inconclusive"),
                            (26, [.5, .74], "contradicted"), (19, [.9, 1], "stopped: 19 growl uploaders with usable sound")]:
            self.assertEqual(y.verdict(n, ci), want)

    def test_whole_analysis_on_made_up_clips(self):
        groups, clips, seen = {g: [] for g in [*y.RULES, "howl", "whine"]}, {}, {}

        def add(group, who, **sound):
            i = str(len(clips))
            groups[group].append(i)
            clips[i], seen[i] = {"who": who, "part": "dev" if len(clips) % 2 else "eval"}, heard(**sound)

        for n in range(40):
            add("bark", f"b{n}", bark=.9, centroid=1500 + n)
            add("growl", f"g{n}" if n else "b0", growl=.6 if n % 4 else 0., centroid=1400 + n, seconds=1 + n % 2 * 2)
        for g in y.ONE_EACH:
            for n in range(5):
                add(g, f"o{n}")
        add("howl", "h", howl=.8)
        add("whine", "h", howl=.8)
        manifest = {"groups": groups, "clips": clips, "largest": {"bark": "b0", "growl": "g1"}}
        r = y.analyse(manifest, seen, 300)
        self.assertEqual(r["primary"]["balanced_accuracy"]["estimate"], .875)
        self.assertEqual(r["verdict"], "supported within scope")
        self.assertEqual(r["ties_named_bark"]["growl"], {"clips": 40, "equal_scores": 10, "both_scores_zero": 10})
        self.assertEqual(r["4_named_only_from_0.1"]["share_named"]["growl"]["estimate"], .75)
        self.assertEqual(r["4_named_only_from_0.1"]["balanced_accuracy"]["estimate"], 1)
        self.assertEqual(r["8_without_largest_uploader"]["clips"], 78)
        self.assertEqual((r["7_howls_and_whines"]["howl"]["clips_won"], r["7_howls_and_whines"]["whine"]["clips_won"]), (1, 0))
        for i in groups["growl"][:21]:
            del seen[i]
        self.assertEqual(y.analyse(manifest, seen, 300), {"verdict": "stopped: 19 growl uploaders with usable sound"})


if __name__ == "__main__":
    unittest.main()
