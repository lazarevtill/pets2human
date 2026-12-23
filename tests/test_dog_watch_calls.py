import json
import struct
import tempfile
import unittest
import wave
from pathlib import Path

try:
    import numpy as np

    from experiments import dog_watch_calls as t
except ImportError:
    np = None

FPS = 25


def video(watch_spans, n=1000, people=((0, 1000),), end=None):
    """A minimal VidOR record: dog 0 always boxed, adult 1 boxed over `people`."""
    box = {"xmin": 0, "ymin": 0, "xmax": 50, "ymax": 50}
    return {"video_id": "1", "video_path": "a/1.mp4", "fps": FPS, "frame_count": n, "width": 100, "height": 100,
            "subject/objects": [{"tid": 0, "category": "dog"}, {"tid": 1, "category": "adult"}],
            "trajectories": [[{"tid": 0, "bbox": box}] + [{"tid": 1, "bbox": box}] * any(a <= f < b for a, b in people)
                             for f in range(n)],
            "relation_instances": [{"subject_tid": 0, "object_tid": 1, "predicate": "watch", "begin_fid": a, "end_fid": b}
                                   for a, b in watch_spans]}


def spells(n, rng, length=4):
    """A watching track of short spells with at least one window of each kind."""
    while True:
        w = np.repeat(rng.random(n // length + 1) < .4, length)[:n]
        if w.any() and not w.all():
            return w


def dataset(ratio, rng, videos=40, rho=.8, share=.15):
    tracks = [spells(int(rng.integers(40, 120)), rng) for _ in range(videos)]
    calls = [t.simulate_calls(w, share, ratio, rho, rng) for w in tracks]
    return tracks, calls


def analyse(tracks, calls, draws=1000):
    r = t.contrast([t.differences(c, t.rotated(w)) for w, c in zip(tracks, calls)], draws)
    return r, t.verdict(r, np.mean([c.mean() for c in calls]))


@unittest.skipIf(np is None, "needs numpy")
class Tracks(unittest.TestCase):
    def test_watching_needs_dog_and_person_boxes_and_end_frame_is_exclusive(self):
        x = t.track(video([(100, 300)], people=((0, 200), (250, 1000))))
        self.assertEqual(int(x["watch"].sum()), 150)
        self.assertEqual(int(x["usable"].sum()), 950)
        self.assertFalse(x["watch"][200] or x["watch"][300])
        self.assertAlmostEqual(x["area"][0], .25)

    def test_exactly_one_dog_and_a_person(self):
        two = video([(0, 100)])
        two["subject/objects"].append({"tid": 2, "category": "dog"})
        alone = video([])
        alone["subject/objects"].pop()
        alone["trajectories"] = [b[:1] for b in alone["trajectories"]]
        self.assertIsNone(t.track(two))
        self.assertIsNone(t.track(alone))

    def test_two_second_limits(self):
        self.assertTrue(t.eligible(t.track(video([(0, 50)], n=100, people=((0, 100),)))))
        self.assertFalse(t.eligible(t.track(video([(0, 49)], n=100, people=((0, 100),)))))
        self.assertFalse(t.eligible(t.track(video([(0, 51)], n=100, people=((0, 100),)))))

    def test_half_window_rules(self):
        fps, half = 1000, 488  # 0.975 s window: half is 487.5 frames
        def one(usable, watch):
            use, see = np.zeros(2000, bool), np.zeros(2000, bool)
            use[:usable], see[:watch] = True, True
            counts, inside, _ = t.label_windows({"usable": use, "watch": see & use, "area": np.ones(2000), "fps": fps}, 1)
            return bool(counts[0]), bool(inside[0])
        self.assertEqual(one(half, 0), (True, False))
        self.assertEqual(one(half - 1, half - 1), (False, False))  # too little usable time, however much watching
        self.assertEqual(one(600, 300), (True, True))              # exactly half of the usable part
        self.assertEqual(one(600, 299), (True, False))
        self.assertEqual(one(975, 488), (True, True))

    def test_windows_past_the_picture_do_not_count(self):
        counts, _, area = t.label_windows(t.track(video([(0, 100)], n=250, people=((0, 250),))), 30)
        self.assertTrue(counts[:19].all())
        self.assertFalse(counts[20:].any())  # window 20 starts at 9.6 s of a 10 s picture
        self.assertAlmostEqual(area[0], .25)


@unittest.skipIf(np is None, "needs numpy")
class Statistics(unittest.TestCase):
    def test_differences_match_a_direct_count_and_average_to_zero(self):
        rng = np.random.default_rng(1)
        w, c = spells(30, rng), rng.random(30) < .3
        d = t.differences(c, t.rotated(w))
        self.assertAlmostEqual(d[0], c[w].mean() - c[~w].mean())
        shifted = np.roll(w, 7)
        self.assertTrue(np.isclose(d, c[shifted].mean() - c[~shifted].mean()).any())
        self.assertAlmostEqual(d.mean(), 0)

    def test_planted_effect_is_found(self):
        r, v = analyse(*dataset(4, np.random.default_rng(2)))
        self.assertEqual(v, "supported within scope")
        self.assertGreater(r["D"], 0)

    def test_wrong_direction_is_contradicted(self):
        r, v = analyse(*dataset(.25, np.random.default_rng(3)))
        self.assertLess(r["D"], 0)
        self.assertLess(r["p"], .05)
        self.assertTrue(v.startswith("contradicted"))

    def test_clustered_calls_and_short_spells_do_not_look_like_an_effect(self):
        rng = np.random.default_rng(4)
        seen = [analyse(*dataset(1, rng, videos=20), draws=400) for _ in range(80)]
        self.assertLess(np.mean([r["p"] <= .05 for r, _ in seen]), .11)
        self.assertLess(np.mean([v == "supported within scope" for _, v in seen]), .07)

    def test_matching_removes_a_nearness_effect(self):
        rng, plain, matched = np.random.default_rng(5), [], []
        for _ in range(60):
            near = np.repeat(rng.random(30) < .5, 5)
            if near.all() or not near.any():
                continue
            w, c = rng.random(150) < np.where(near, .8, .2), rng.random(150) < np.where(near, .5, .05)
            plain.append(t.differences(c, t.rotated(w)))
            matched.append(t.differences(c, t.rotated(w), near.astype(int)))
        self.assertGreater(t.contrast(plain, 500)["ci95"][0], .1)
        self.assertLess(abs(t.contrast(matched, 500)["D"]), .04)

    def test_no_shared_stratum_drops_the_video(self):
        d = t.differences([1, 1, 0, 0], t.rotated([True, True, False, False]), [0, 0, 1, 1])
        self.assertTrue(np.isnan(d[0]))
        self.assertEqual(t.contrast([d, d]), {"videos": 0})

    def test_verdict_reads_the_table_from_the_top(self):
        self.assertEqual(t.verdict({"ci95": [.01, .02], "p": .01}, 1), "supported within scope")
        self.assertTrue(t.verdict({"ci95": [-.1, .03], "p": .5}, .1).startswith("contradicted"))
        self.assertEqual(t.verdict({"ci95": [-.1, .05], "p": .5}, .1), "inconclusive")
        self.assertEqual(t.verdict({"ci95": [.01, .2], "p": .06}, .1), "inconclusive")

    def test_upload_groups_keep_one_video(self):
        kept = t.one_per_upload([{"id": i} for i in (9_000_000, 1_000_000, 2_500_000, 4_400_000)])
        self.assertEqual([v["id"] for v in kept], [1_000_000, 9_000_000])

    def test_a_spell_that_starts_as_the_dog_comes_into_view_has_no_before(self):
        usable, watch = np.ones(100, bool), np.zeros(100, bool)
        usable[:40] = False
        watch[40:60] = watch[80:90] = True
        self.assertEqual(t.onsets({"fps": 10, "usable": usable, "watch": watch}).tolist(), [8.0])

    def test_calls_just_before_a_look(self):
        n = 40
        inside = np.arange(n) >= 20
        v = {"counts": np.ones(n, bool), "inside": inside, "onsets": np.array([20 * .48 + .4]),
             "call": np.where((np.arange(n) >= 16) & (np.arange(n) < 20), 1., 0.)}
        before, after = t.around_onsets(v, .5)
        self.assertEqual((before, after), (1, 0))
        self.assertIsNone(t.around_onsets({**v, "onsets": np.array([])}, .5))


def mp4(sound_delay):
    box = lambda kind, body: struct.pack(">I4s", len(body) + 8, kind) + body
    mvhd = box(b"mvhd", bytes(12) + struct.pack(">II", 1000, 9000))
    def trak(kind, edits):
        elst = box(b"elst", struct.pack(">II", 0, len(edits)) + b"".join(struct.pack(">IiI", a, b, 65536) for a, b in edits))
        return box(b"trak", box(b"edts", elst) + box(b"mdia", box(b"hdlr", bytes(8) + kind + bytes(12))))
    return box(b"ftyp", b"isom") + box(b"moov", mvhd + trak(b"vide", [(9000, 0)]) + trak(b"soun", [(sound_delay, -1), (9000, 0)]))


@unittest.skipIf(np is None, "needs numpy")
class Files(unittest.TestCase):
    def test_empty_edit_before_the_sound(self):
        self.assertEqual(t.start_delays(mp4(750)), {"vide": 0, "soun": .75})

    def test_mp3_stream_of_an_flv_file(self):
        tag = lambda kind, ms, body: bytes([kind]) + len(body).to_bytes(3, "big") + ms.to_bytes(3, "big") + bytes(4) + body + bytes(4)
        b = b"FLV\1\5" + (9).to_bytes(4, "big") + bytes(4) + tag(18, 0, b"meta") + tag(9, 0, b"\x12x") + tag(8, 0, b"") + \
            tag(8, 40, b"\x2fab") + tag(8, 66, b"\x2fcd")
        self.assertEqual(t.flv_sound(b), (b"abcd", {"vide": 0, "soun": .04}))

    def private(self, folder, flip=False):
        """Twenty videos whose calls fall mostly inside the spells."""
        rng, tracks, scores = np.random.default_rng(6), [], {}
        for i in range(20):
            x = t.track(video([(100, 300), (600, 750)]))
            tracks.append({"id": str(i * 10_000_000), "path": "", **{k: np.asarray(v).tolist() for k, v in x.items()}})
            _, inside, _ = t.label_windows(x, 82)
            s = np.zeros((82, 8))
            s[:, 1] = rng.random(82) < np.where(inside, .6, .1)
            s[:, 7] = -40
            scores[str(i * 10_000_000)] = s[::-1] if flip else s
        folder.mkdir()
        (folder / "tracks.json").write_text(json.dumps(tracks + [{**tracks[0], "id": k} for k in "789"]))
        (folder / "licences.json").write_text(json.dumps(
            {**{k: "CC BY-ND 2.0" if k == "0" else "CC BY 2.0" for k in scores}, "7": "All Rights Reserved", "8": "not found", "9": "CC UNKNOWN 9.9"}))
        (folder / "admission.json").write_text(json.dumps({k: {"author_url": str(int(k) // 20_000_000)} for k in scores}))
        scores["7"] = scores["8"] = scores["9"] = scores["0"]
        (folder / "fetch.json").write_text(json.dumps({k: {"delays": {"vide": 0, "soun": 0}} for k in scores}))
        np.savez(folder / "scores.npz", **scores)
        (folder / "out.json").write_text(json.dumps({"threshold": {"threshold": .5}}))
        return folder, folder / "out.json"

    def test_count_then_score_end_to_end(self):
        full = t.power
        t.power = lambda *a: full(*a, sims=4, draws=50)
        try:
            with tempfile.TemporaryDirectory() as d:
                a, b = self.private(Path(d) / "a"), self.private(Path(d) / "b", flip=True)
                counted, flipped = t.count(*a), t.count(*b)
                self.assertTrue(counted["count"]["go"])
                self.assertNotIn("primary", counted)
                # Playing every call track backwards changes which calls meet which spells, but not one counted number.
                self.assertEqual(counted["count"], flipped["count"])
                self.assertEqual(counted["power"], flipped["power"])
                done = t.score(*a)
                self.assertEqual(done["primary"]["verdict"], "supported within scope")
                self.assertGreater(done["secondary"]["5_rate_ratio"]["ratio"], 1.5)
                self.assertEqual(done["secondary"]["1_speech"]["speech_difference"]["D"], 0)
                self.assertEqual(done["secondary"]["7_one_video_per_upload_group"]["videos"], 20)
                people = t.uploaders(*a)
                self.assertEqual([people[k] for k in ("their_uploaders", "uploaders_with_calls", "most_videos_by_one")], [10, 10, 2])
                self.assertLess(people["ci95_over_uploaders"][0], people["D"])
                # The three videos without an accepted licence have calls, and appear nowhere.
                self.assertEqual(counted["count"]["videos_with_sound_and_both_kinds_of_window"], 20)
                self.assertEqual(done["secondary"]["8_without_no_derivatives_licences"]["videos"], 19)
        finally:
            t.power = full

    def test_listen_scores_only_licensed_videos(self):
        yamnet, t.Yamnet = t.Yamnet, lambda path: lambda x, rows: np.zeros((len(t.windows(x)), len(rows)))
        try:
            with tempfile.TemporaryDirectory() as d:
                folder, _ = self.private(Path(d) / "a")
                (folder / "sound").mkdir()
                for name in ("0", "7", "8", "9"):  # only 0 has an accepted licence
                    with wave.open(str(folder / "sound" / f"{name}.wav"), "wb") as w:
                        w.setnchannels(1), w.setsampwidth(2), w.setframerate(t.SR)
                        w.writeframes(bytes(4 * t.SR))
                self.assertEqual(t.listen("unused", folder)["videos"], 1)
        finally:
            t.Yamnet = yamnet

    def test_no_track_is_read_before_licences_are_checked(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "tracks.json").write_text("[]")
            with self.assertRaises(FileNotFoundError):
                t.load_tracks(d)

    def test_short_link_counts_in_base_58(self):
        self.assertEqual([t.short_link(n)[18:] for n in (1, 57, 58, 58 * 58 + 9)], ["2", "Z", "21", "21a"])

    def test_score_refuses_after_a_stop(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "out.json"
            out.write_text(json.dumps({"count": {"go": False}, "threshold": {"threshold": .1}}))
            with self.assertRaises(AssertionError):
                t.score(d, out)


if __name__ == "__main__":
    unittest.main()
