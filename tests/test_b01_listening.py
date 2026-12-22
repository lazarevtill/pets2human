"""Invented recordings, labels and listeners. No animal or human data."""
import csv
import hashlib
import io
import random
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from zipfile import ZipFile

from experiments import b01_human_response as b01
from experiments import b01_listening as check

try:
    import numpy as np
    from scipy.io import wavfile
except ImportError:
    np = None

RATE, LENGTH = 500, 120  # samples per s, seconds per session


def dog_sounds():
    return [(t + 1, t + 5) for t in range(0, LENGTH, 10)]


def real_voices(during_every):
    """(start, end, during a dog sound?). Outside dog sounds there is one voice every 20 s."""
    return ([(t + 2, t + 2.6, True) for t in range(0, LENGTH, during_every)] +
            [(t + 7.5, t + 8, False) for t in range(0, LENGTH, 20)])


def invent(root, during_every, published):
    """30 sessions on 11 dates. published(number, voice) tells whether the annotators noticed a voice."""
    noise = np.random.default_rng(1)
    with ZipFile(root / "03", "w") as sound, ZipFile(root / "04", "w") as tables:
        for i in range(30):
            voices = [v for k, v in enumerate(real_voices(during_every)) if published(k, v)]
            second = [(a, b, "Pant", "calls") for a, b in dog_sounds()] + [(a, b, "Human", "noise") for a, b, _ in voices]
            tables.writestr(f"x/SecondLayer/s{i}.Table", "tmin\ttext\ttmax\ttier\n" +
                            "".join(f"{a}\t{kind}\t{b}\t{tier}\n" for a, b, kind, tier in [*second, (119, 119.9, "Sneeze", "calls")]))
            tables.writestr(f"x/FirstLayer/s{i}.txt", "Begin Time (s)\tEnd Time (s)\tAnnotation\n" +
                            "".join(f"{a}\t{b}\t{'L' if kind == 'Human' else 'E'}\n" for a, b, kind, _ in second))
            wav = io.BytesIO()
            wavfile.write(wav, RATE, (noise.uniform(-.5, .5, LENGTH * RATE) * 32767).astype(np.int16))
            sound.writestr(f"x/s{i}.wav", wav.getvalue())
    (root / "05").write_text("Audio_file;ID_dog;Recording_date;Total_duration-s\n" +
                             "".join(f"s{i}.wav;dog{i % 11};day{i % 11:02};{LENGTH}\n" for i in range(30)))
    return mock.patch.multiple(check, SHA_03=hashlib.sha256((root / "03").read_bytes()).hexdigest())


def listen(out, name, voices, hears):
    """Mark every real voice, and each added voice that hears(row) allows. Returns the mark file."""
    path = out.parent / f"{name}.csv"
    with open(out / "key.csv") as f, open(path, "w", newline="") as g:
        write = csv.writer(g)
        write.writerow(["piece", "start", "end", "sure"])
        for row in csv.DictReader(f):
            if row["listener"] != name:
                continue
            first, last = int(row["first"]) / 10, int(row["core_end"]) / 10 + 2
            found = [(a, b) for a, b, _ in voices if first <= a and b <= last]
            if row["kind"] == "added" and hears(row):
                found.append((int(row["voice_start"]) / 10, int(row["voice_end"]) / 10))
            for a, b in found:
                write.writerow([row["number"], round(a - first, 3), round(b - first, 3), "yes"])
            if not found:
                write.writerow([row["number"], "", "", ""])
    return path


@unittest.skipIf(np is None, "needs numpy and scipy")
class Listening(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root, self.out = Path(folder.name) / "data", Path(folder.name) / "pieces"
        self.root.mkdir()
        patch = mock.patch.object(b01, "MD5", {})
        patch.start()
        self.addCleanup(patch.stop)

    def run_check(self, during_every, published, hears_a=lambda row: True, hears_b=lambda row: True, deaf=False):
        with invent(self.root, during_every, published):
            check.write_pieces(self.root, self.out)
        voices = real_voices(during_every)
        a = listen(self.out, "A", voices, hears_a)
        b = listen(self.out, "B", [] if deaf else voices, hears_b)
        return check.score(self.root, self.out, {"A": a, "B": b})

    def test_missed_voices_are_found(self):
        # Voices during dog sounds are as common as outside them, but the annotators noticed only every second one.
        got = self.run_check(20, lambda k, v: not v[2] or k % 2, hears_b=lambda row: row["place"] == "quiet" or int(row["number"]) % 2)
        self.assertEqual(got["agreement"], {"during": 1, "outside": 1})
        self.assertAlmostEqual(got["main"]["main_number"][0], .5)
        self.assertEqual(got["main"]["contained_outside"], got["main"]["voices_outside"])
        self.assertEqual(got["verdict"], "supported")
        voices = got["added_voices"]
        self.assertEqual(voices["heard_in_quiet"], voices["of_quiet"])
        self.assertTrue(0 < voices["heard_in_dog_sounds"] < voices["of"])
        self.assertAlmostEqual(voices["ratio"], voices["heard_in_dog_sounds"] / voices["of"])
        self.assertEqual(got["cannot_change_the_verdict"]["published_voices_nobody_heard"], {"during": 0, "outside": 0})
        self.assertEqual(got["cannot_change_the_verdict"]["agreement_with_own_repeats"], {"A": 1, "B": 1})

    def test_people_who_wait_for_the_dog_are_not_missed_voices(self):
        got = self.run_check(60, lambda k, v: True)
        self.assertAlmostEqual(got["main"]["main_number"][0], 0)
        self.assertEqual((got["added_voices"]["ratio"], got["verdict"]), (1, "contradicted"))

    def test_voices_the_listeners_lose_block_contradicted(self):
        got = self.run_check(60, lambda k, v: True, hears_a=lambda row: row["place"] == "quiet")
        self.assertEqual((got["added_voices"]["ratio"], got["verdict"]), (0, "inconclusive"))

    def test_disagreement_gives_no_verdict(self):
        got = self.run_check(20, lambda k, v: not v[2] or k % 2, deaf=True)
        self.assertEqual((got["agreement_passed"], got["verdict"]), (False, "inconclusive"))
        self.assertNotIn("b01_on_these_sessions", got)

    def test_pieces_are_blind_complete_and_outside_git(self):
        with invent(self.root, 20, lambda k, v: True):
            with self.assertRaisesRegex(ValueError, "outside the repository"):
                check.write_pieces(self.root, Path(check.__file__).parent / "pieces")
            made = check.write_pieces(self.root, self.out)
            with self.assertRaises(FileExistsError):
                check.write_pieces(self.root, self.out)
        names = {f"{k:03}.wav" for k in range(1, made["main"] + made["added"] + made["repeat"] + 1)}
        self.assertEqual([{p.name for p in (self.out / x).iterdir()} for x in "AB"], [names, names])
        # Nothing but the sound and its number: a file time or a leftover draft could undo the shuffle.
        self.assertEqual({p.stat().st_mtime for x in "AB" for p in (self.out / x).iterdir()}, {0})
        self.assertEqual({p.name for p in self.out.iterdir()}, {"A", "B", "key.csv"})
        self.assertNotEqual((self.out / "A/001.wav").read_bytes(), (self.out / "B/001.wav").read_bytes())
        key = list(csv.DictReader(io.StringIO((self.out / "key.csv").read_text())))
        for row in key:
            path = self.out / row["listener"] / f"{int(row['number']):03}.wav"
            rate, data = wavfile.read(path)
            self.assertEqual((int(row["frames"]), int(row["rate"])), (len(data), rate))
        added = [r for r in key if r["kind"] == "added" and r["listener"] == "A"]
        self.assertEqual({(p, d): sum((r["place"], r["level_db"]) == (p, d) for r in added) for p in ("dog", "quiet") for d in ("0", "-6")},
                         {("dog", "0"): 24, ("dog", "-6"): 24, ("quiet", "0"): 24, ("quiet", "-6"): 24})
        for row in added:
            start, end = int(row["voice_start"]) / 10, int(row["voice_end"]) / 10
            self.assertEqual(any(a <= start and end <= b for a, b in dog_sounds()), row["place"] == "dog")
            self.assertFalse(any(a < end and start < b for a, b, _ in real_voices(20)))
            self.assertTrue(int(row["core_start"]) / 10 <= start and end <= int(row["core_end"]) / 10)

    def test_only_the_voice_is_added(self):
        x = np.random.default_rng(2).uniform(-.4, .4, (60 * RATE, 1)).astype(np.float32)
        plain = {"kind": "main", "core": (200, 400)}
        loud, quiet = ({**plain, "kind": "added", "voice": (500, 506), "at": 300, "level_db": d} for d in (0, -6))
        (a, first), (b, _), (c, _) = (check.render(RATE, x, p) for p in (plain, loud, quiet))
        self.assertEqual((first, len(a)), (180, 24 * RATE))
        changed = np.flatnonzero(a != b)
        self.assertTrue(12 * RATE <= changed[0] < changed[-1] < 12.6 * RATE)
        louder, softer = (np.abs(v.astype(float) - a).sum() for v in (b, c))
        self.assertAlmostEqual(softer / louder, .5, delta=.01)

    def test_both_channels_are_kept(self):
        loud, quiet = (np.sin(np.arange(10 * RATE) / k) * size for k, size in ((3, 20000), (5, 2000)))
        wav = io.BytesIO()
        wavfile.write(wav, RATE, np.stack([loud, quiet], 1).astype(np.int16))
        with ZipFile(self.root / "03", "w") as archive:
            archive.writestr("x/s.wav", wav.getvalue())
        with ZipFile(self.root / "03") as archive:
            rate, x = check.recording(archive, "s")
        plain = {"kind": "main", "core": (0, 100)}
        sound, _ = check.render(rate, x, plain)
        altered, _ = check.render(rate, x, {**plain, "kind": "added", "voice": (50, 55), "at": 20, "level_db": 0})
        self.assertEqual((sound.shape, altered.shape), ((10 * RATE, 2), (10 * RATE, 2)))
        self.assertTrue((sound != altered).any(0).all())
        self.assertAlmostEqual(np.abs(sound[:, 0].astype(float)).mean() / np.abs(sound[:, 1].astype(float)).mean(), 10, delta=.2)
        self.assertAlmostEqual(np.abs(sound).max() / 32767, .45, delta=.001)
        self.assertLess(np.abs(altered).max() / 32767, .9)

    def test_practice_uses_other_dogs_and_gives_agreement_only(self):
        with invent(self.root, 20, lambda k, v: True):
            check.write_pieces(self.root, self.out)
            main = {r["session"] for r in csv.DictReader(io.StringIO((self.out / "key.csv").read_text()))}
            seen = []
            for round_ in (1, 2):
                out = self.out.parent / f"practice{round_}"
                self.assertEqual(check.write_pieces(self.root, out, round_)["main"], 20)
                rows = list(csv.DictReader(io.StringIO((out / "key.csv").read_text())))
                self.assertFalse(main & {r["session"] for r in rows})
                seen.append({(r["session"], r["core_start"]) for r in rows})
            self.assertFalse(seen[0] & seen[1])
            days = [f"day{i:02}" for i in range(11)]
            random.Random(20261221).shuffle(days)
            self.assertEqual({f"day{int(s[1:]) % 11:02}" for s in main}, set(days[4:]))
        files = {name: listen(out, name, real_voices(20), None) for name in "AB"}
        got = check.score(self.root, out, files)
        self.assertEqual((set(got), got["agreement_passed"]), ({"marks_sha256", "agreement", "agreement_passed"}, True))

    def test_both_listeners_omitting_the_same_session_or_pair_cannot_pass(self):
        with invent(self.root, 20, lambda k, v: True):
            check.write_pieces(self.root, self.out)
        path = self.out / "key.csv"
        rows = list(csv.DictReader(io.StringIO(path.read_text())))
        for field, value in (("session", rows[0]["session"]), ("pair_id", "1"), ("kind", "repeat")):
            kept = [r for r in rows if r[field] != value]
            self.assertLess(len(kept), len(rows))
            with path.open("w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=check.FIELDS)
                writer.writeheader()
                writer.writerows(kept)
            files = {name: listen(self.out, name, real_voices(20), lambda row: True) for name in "AB"}
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "complete planned assignment"):
                check.score(self.root, self.out, files)

    def test_mark_files_must_be_complete_and_valid(self):
        path = self.root / "marks.csv"
        key = {1: {"first": 180, "core_end": 399, "frames": 11000, "rate": 500},
               2: {"first": 0, "core_end": 200, "frames": 11000, "rate": 500}}
        path.write_text("piece,start,end,sure\n1,21,22,yes\n2,,,\n")
        self.assertEqual(check.read_marks(path, key)[1], [(39, 40, True)])
        for end in ("22.001", "23", "99", "inf", "nan"):
            with self.subTest(end=end):
                path.write_text(f"piece,start,end,sure\n1,1,{end},yes\n2,,,\n")
                with self.assertRaisesRegex(ValueError, "bad mark"):
                    check.read_marks(path, key)
        for text, problem in (("1,,,\n", "no row for 1"), ("1,,,\n2,,,\n3,,,\n", "unknown piece"),
                              ("1,2,1,yes\n2,,,\n", "bad mark"), ("1,12.3,123.4,yes\n2,,,\n", "bad mark"), ("1,1,2,maybe\n2,,,\n", "bad mark")):
            path.write_text("piece,start,end,sure\n" + text)
            with self.assertRaisesRegex(ValueError, problem):
                check.read_marks(path, key)
        path.write_text("piece,start,end,sure\n1,1,2.5,no\n2,,,\n")
        self.assertEqual(check.read_marks(path, key), {1: [(19, 20.5, False)], 2: []})


def bits(*stretches):
    return sum((1 << end) - (1 << start) for start, end in stretches)


class Rules(unittest.TestCase):
    """Seven dates with one 40 s session each: pants at 1-5 s and 6-10 s, a growl at 21-25 s."""

    def score(self, published, a, b, unsure=(), donors=24, misses=()):
        """published: voices in steps. a, b: marks as (start, end, core) in session seconds, the same in every session."""
        session = {"n": 400, "dog": 0, "human": bits(*published), "pant": bits((10, 50), (60, 100)),
                   "dog_bits": bits((10, 50), (60, 100), (210, 250))}
        sessions = [{**session, "stem": f"s{i}", "day": i} for i in range(7)]
        # Force insertion collisions while keeping the actual listener permutations.
        placements = [{"session": 0, "pair_id": donor, "place": place, "at": at, "voice": (0, 4), "level_db": 0}
                      for donor in range(1, donors + 1) for place, at in (("dog", 30), ("quiet", 130))]
        numbers = check.piece_numbers(14 + len(placements), 0)
        with tempfile.TemporaryDirectory() as folder:
            out, files = Path(folder), {}
            with open(out / "key.csv", "w", newline="") as f:
                key = csv.writer(f)
                key.writerow(check.FIELDS)
                for name, marks in (("A", a), ("B", b)):
                    files[name] = out / f"{name}.csv"
                    rows, piece = [], 0
                    for i in range(7):
                        for core, first in ((0, 0), (200, 180)):
                            piece += 1
                            number = numbers[name][piece - 1]
                            key.writerow([name, number, "main", f"s{i}", first, core, core + 200, "", "", "", "",
                                          22 * RATE, RATE, piece, ""])
                            rows += [f"{number},{s - first / 10},{e - first / 10},{'no' if (name, s) in unsure else 'yes'}"
                                     for s, e, c in marks if c == core] or [f"{number},,,"]
                    for piece, p in enumerate(placements, 15):
                        number, start = numbers[name][piece - 1], p["at"]
                        key.writerow([name, number, "added", "s0", 0, 0, 200, start, start + 4, p["place"], 0,
                                      22 * RATE, RATE, piece, p["pair_id"]])
                        if name == "B" and (p["pair_id"], p["place"]) in misses:
                            rows.append(f"{number},,,")
                        else:
                            rows.append(f"{number},{start / 10},{start / 10 + .4},yes")
                    files[name].write_text("piece,start,end,sure\n" + "\n".join(rows) + "\n")
            with mock.patch.multiple(check, load=lambda root, practice: sessions, b01_again=lambda s: None,
                                     REPEATS=0, added_voices=lambda sessions, rng: placements):
                return check.score(None, out, files)

    PANT, GAP, PANT2 = (2, 2.5, 0), (5.2, 5.6, 0), (7, 7.5, 0)
    GROWL, GROWL2, OUT, OUT2 = (21.5, 22, 200), (23.5, 24, 200), (12, 12.5, 0), (30, 30.5, 200)

    def steps(self, *marks):
        return [(round(s * 10), round(e * 10)) for s, e, _ in marks]

    def test_malformed_csv_cannot_silently_become_an_empty_piece(self):
        key = {1: {"first": 0, "frames": 500, "rate": 500}}
        header = "piece,start,end,sure"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "marks.csv"
            for columns, row in (("piece,start,end,start", "1,,,"),
                                 (header, "1"), (header, "1,,,,0.1,0.5,yes"),
                                 (header, "1,0.1,0.5,yes,extra"),
                                 (header, "1,,,\n1,,,"), (header, "1,,,\n1,0.1,0.5,yes"),
                                 (header, "1,0.1,0.5,yes\n1,,,")):
                with self.subTest(columns=columns, row=row), self.assertRaises(ValueError):
                    path.write_text(f"{columns}\n{row}\n")
                    check.read_marks(path, key)
            path.write_text(f"{header}\n1,0.1,0.5,yes\n1,0.7,1.0,no\n", encoding="utf-8-sig")
            self.assertEqual(check.read_marks(path, key)[1], [(0.1, 0.5, True), (0.7, 1.0, False)])

    def test_repeated_coordinates_do_not_reuse_listener_b_marks(self):
        marks = [self.PANT, self.OUT]
        got = self.score(self.steps(self.OUT), marks, marks, misses={(1, "dog")})
        added = got["added_voices"]
        self.assertEqual((added["heard_in_dog_sounds"], added["heard_in_quiet"], added["ratio"]), (23, 24, 23 / 24))
        self.assertEqual((got["calibration_passed"], got["verdict"]), (True, "supported"))

    def test_sparse_or_undefined_calibration_blocks_a_verdict(self):
        marks = [self.PANT, self.OUT]
        few = self.score(self.steps(self.OUT), marks, marks, donors=23)
        silent = self.score(self.steps(self.OUT), marks, marks, misses={(i, "quiet") for i in range(1, 25)})
        self.assertEqual(few["added_voices"]["ratio"], 1)
        self.assertIsNone(silent["added_voices"]["ratio"])
        for got in (few, silent):
            self.assertEqual((got["calibration_passed"], got["verdict"]), (False, "inconclusive"))

    def test_a_voice_between_two_close_calls_is_during_dog_sound(self):
        marks = [self.GAP, self.OUT]
        got = self.score(self.steps(*marks), marks, marks)
        self.assertEqual((got["main"]["voices_during"], got["main"]["voices_outside"]), (7, 7))
        self.assertEqual(got["cannot_change_the_verdict"]["gaps_not_closed"]["voices_outside"], 14)

    def test_marks_that_start_in_the_margin_are_ignored(self):
        margin = (20.5, 20.9, 0)
        got = self.score(self.steps(self.OUT), [self.OUT, margin], [self.OUT, margin])
        self.assertEqual((got["main"]["voices_during"], got["main"]["voices_outside"]), (0, 7))

    def test_unsure_marks_count_only_in_the_side_table(self):
        marks = [self.PANT, self.PANT2, self.OUT]
        got = self.score(self.steps(*marks), marks, marks, unsure={("B", 2)})
        self.assertEqual(got["main"]["voices_during"], 7)
        self.assertEqual(got["cannot_change_the_verdict"]["unsure_counted"]["voices_during"], 14)

    def test_low_agreement_in_one_place_blocks_a_clear_number(self):
        marks = [self.PANT, self.OUT]
        sure = self.score(self.steps(self.OUT), marks, marks)
        self.assertEqual((sure["main"]["main_number"][0], sure["verdict"]), (1, "supported"))
        got = self.score(self.steps(self.OUT), marks, [*marks, (14, 18, 0)])
        self.assertEqual((got["main"]["main_number"][0], got["agreement"]["during"], got["verdict"]), (1, 1, "inconclusive"))

    def test_voices_missed_only_under_growls_are_not_enough(self):
        marks = [self.PANT, self.PANT2, self.GROWL, self.GROWL2, self.OUT, self.OUT2]
        growls = self.score(self.steps(self.PANT, self.PANT2, self.OUT, self.OUT2), marks, marks)
        spread = self.score(self.steps(self.PANT, self.GROWL, self.OUT, self.OUT2), marks, marks)
        self.assertEqual([got["main"]["main_number"][0] for got in (growls, spread)], [.5, .5])
        self.assertEqual([got["pants_only"]["main_number"][0] for got in (growls, spread)], [0, .5])
        self.assertEqual([got["verdict"] for got in (growls, spread)], ["inconclusive", "supported"])


class Parts(unittest.TestCase):
    def test_session_mix_diagnostic_excludes_unpaired_sessions(self):
        sessions, voices = [], {}
        for day in range(7):
            for i, (a, b, c, d) in enumerate([(10, 40, 1, 4), (4, 4, 40, 40), (0, 0, 0, 0)]):
                stem = (day, i)
                voices[stem] = [(t, t + .2) for t in [*range(b), *range(50, 50 + d)]]
                human = sum(1 << (10 * t) for t in [*range(a), *range(50, 50 + c)])
                sessions.append({"day": day, "stem": stem, "human": human, "n": 1000})
        result, _ = check.tally(sessions, voices, lambda s: (1 << 500) - 1, lambda s: -1 << 500)
        self.assertEqual(result["main_number"][0], .6585)
        self.assertEqual(result["session_diagnostic"], {"paired": 14, "omitted": 7, "outside_minus_during": 0})

    def test_runs_and_fits(self):
        self.assertEqual(list(check.runs(0b1110110)), [(1, 3), (4, 7)])
        self.assertEqual(check.fits((1 << 204) - (1 << 196), 3), [196, 197, 200, 201])  # never across a piece border

    def test_marks_are_joined_and_compared(self):
        self.assertEqual(check.both([(0, 1), (1, 2), (5, 6)], [(.5, 1.5), (5.95, 7)]), [(.5, 1.5)])
        self.assertEqual(check.overlap([(0b0111, 0b0110), (0, 0b1)]), 4 / 6)
        self.assertIsNone(check.overlap([(0, 0)]))

    def test_both_placements_are_excluded_for_one_unsure_mark_in_the_original(self):
        added = []
        marks = {name: {0: []} for name in "AB"}
        original = {name: {("s", 0): 0} for name in "AB"}
        for donor in (1, 2, 3):
            for place, offset in (("dog", 0), ("quiet", 10)):
                start = donor + offset
                row = {"session": "s", "core_start": 0, "pair_id": donor, "place": place,
                       "voice_start": start * 10, "voice_end": start * 10 + 5}
                added.append(({"A": start, "B": start}, row))
                for name in "AB":
                    marks[name][start] = [(start, start + .5, donor != 3)]
        self.assertEqual(check.heard_ratio(added, marks, original)["ratio"], 1)
        marks["B"][0] = [(1.2, 1.4, False)]
        got = check.heard_ratio(added, marks, original)
        self.assertEqual(got["excluded_by_condition"], {"dog": 1, "quiet": 0})
        self.assertEqual((got["excluded_pairs"], got["of"], got["of_quiet"]), (1, 2, 2))
        self.assertEqual((got["heard_in_quiet"], got["heard_in_dog_sounds"], got["ratio"]), (1, 1, 1))
        marks["A"][0] = [(11, 11.4, True)]
        got = check.heard_ratio(added, marks, original)
        self.assertEqual((got["excluded_by_condition"], got["excluded_pairs"]), ({"dog": 1, "quiet": 1}, 1))

    def test_keys_need_one_matching_row_per_listener_and_complete_pairs(self):
        rows = [[name, i, "added", "s", 0, 0, 200, 30, 34, place, 0, 11000, 500, i, 1]
                for name in "AB" for i, place in enumerate(("dog", "quiet"), 1)]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "key.csv"
            for bad in (rows[:-1], rows + [rows[0]], rows[::2],
                        rows[:-1] + [["B", 1, *rows[-1][2:]]],
                        rows[:-1] + [rows[-1][:-2] + [1, 1]],
                        rows[:-1] + [rows[-1][:-1] + [2]]):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    with path.open("w", newline="") as f:
                        csv.writer(f).writerows([check.FIELDS, *bad])
                    check.read_key(path)


if __name__ == "__main__":
    unittest.main()
