"""Checks for experiments/cat_identity_s40.py on synthetic calls only. No animal evidence."""

import tempfile
import unittest
import zipfile
from itertools import combinations
from pathlib import Path

from experiments import cat_identity_s40 as study
from experiments import cat_identity_s40_explore as explore

np = study.np
MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
RELS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
HEAD = ["filename", "cat ID", "duration \n[s]", "centroid \n(mean) [Hz]"] + [f"MEAN_MFCC\n_{k:02d}" for k in range(1, 11)]


def workbook(folder, rows, head=HEAD):
    """A minimal xlsx holding the meow sheet: (file name, cat ID, 12 values) rows under a header."""
    strings, lines = [], []
    for i, row in enumerate([head] + [[name, cat, *values] for name, cat, values in rows], 1):
        cells = []
        for column, value in zip("ADEFGHIJKLMNOP", row):
            if isinstance(value, str):
                strings.append(value)
                cells.append(f'<c r="{column}{i}" t="s"><v>{len(strings) - 1}</v></c>')
            else:
                cells.append(f'<c r="{column}{i}"><v>{value}</v></c>')
        lines.append(f'<row r="{i}">{"".join(cells)}</row>')
    path = Path(folder) / "book.xlsx"
    with zipfile.ZipFile(path, "w") as book:
        book.writestr("xl/workbook.xml", f'<workbook xmlns="{MAIN}" xmlns:r="{RELS}"><sheets>'
                      f'<sheet name="{study.SHEET}" sheetId="1" r:id="rId1"/></sheets></workbook>')
        book.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/'
                      'package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml"/>'
                      '</Relationships>')
        book.writestr("xl/sharedStrings.xml", f'<sst xmlns="{MAIN}">'
                      + "".join(f"<si><t>{s}</t></si>" for s in strings) + "</sst>")
        book.writestr("xl/worksheets/sheet1.xml", f'<worksheet xmlns="{MAIN}"><sheetData>{"".join(lines)}'
                      "</sheetData></worksheet>")
    return path


def synthetic(voice, seed=0, recordings=(5, 4, 3, 3, 3, 2, 2, 2, 1), size=6, recording_sd=.7):
    """Calls with noise SD 1, an offset per recording and a stable offset per cat of SD `voice`.
    Every second recording of a cat falls on the same day token as the one before."""
    rng = np.random.default_rng(seed)
    cat, session = np.array([(c, r) for c, k in enumerate(recordings) for r in range(k) for _ in range(size)]).T
    x = voice * rng.normal(size=(len(recordings), 12))[cat] + rng.normal(size=(len(cat), 12))
    x += recording_sd * rng.normal(size=(len(recordings), max(recordings), 12))[cat, session]
    x = x @ rng.normal(size=(12, 12))  # correlated measurements on unequal scales
    return {"cat": cat, "recording": (session * 7 + 95).tolist(), "token": (session // 2).tolist(), "x": x}


def slow_accuracy(calls, slots, block, order, without=None):
    """The plan's definition written as plain loops for one order: relabel calls, then score."""
    keep, cat, rank = np.ones(len(block), bool), calls["cat"].copy(), np.full(len(block), -1)
    for slot, b in enumerate(order):  # block b now sits in this slot
        cat[block == b], rank[block == b] = slots[slot]
    if without is not None:
        keep = cat != without
    x, cat, rank = calls["x"][keep], cat[keep], rank[keep]
    pairs = []
    for i, j in combinations(sorted({c for c, _ in slots} - {without}), 2):
        s = sum((x[cat == c] - x[cat == c].mean(0)).T @ (x[cat == c] - x[cat == c].mean(0))
                for c in set(cat) - {i, j})
        both = sorted(set(rank[cat == i]) & set(rank[cat == j]))
        mean = {(c, r): x[(cat == c) & (rank == r)].mean(0) for c in (i, j) for r in both}
        pairs.append(np.mean([(mean[i, p] - mean[j, p]) @ np.linalg.inv(s) @ (mean[i, q] - mean[j, q]) > 0
                              for p, q in combinations(both, 2)]))
    return np.mean(pairs)


@unittest.skipIf(np is None, "needs experiments/c01_requirements.txt")
class Admission(unittest.TestCase):
    def rows(self):
        names = [("Anna_0999_Meow_1_0502_BP_0020.wav", 1), ("Anna_0999_Meow_2_0502_BP_0,120.wav", 1),
                 ("Anna_1000_Meow_1_3101_BP_0020.wav", 1),  # later recording number, earlier month
                 ("Bo_0999_Meow_1_0502_BP_0020.wav", 2),    # a number shared by two cats
                 ("Bo_1200_MeowLang_1_food anticipation_0502_BP_0512.wav", 2),
                 ("Bo wahrscheinlich_1300_Meow_1_0602_BP_0020.wav", 2),  # caller uncertain
                 ("Cy_0050_Meow_1_0404_BP_0020.wav", 3)]    # one recording: not eligible
        values = np.random.default_rng(0).normal(size=(len(names), 12)).tolist()
        return [(name, cat, v) for (name, cat), v in zip(names, values)]

    def test_reads_ranks_and_drops(self):
        with tempfile.TemporaryDirectory() as folder:
            rows = study.read(workbook(folder, self.rows()))
        self.assertEqual(rows[4][2], self.rows()[4][2])
        calls = study.admit(rows)
        slots, block = study.blocks(calls, "recording")
        self.assertEqual(slots, [(0, 0), (0, 1), (1, 0), (1, 1)])
        self.assertEqual(block.tolist(), [0, 0, 1, 2, 3, -1])  # numeric order: 999 before 1000
        self.assertEqual(study.counts(calls, "recording"),
                         {"calls": 6, "cats": 2, "blocks": 4, "strata": [2, 2], "pairs": 1, "matches": 1})
        slots, block = study.blocks(calls, "token")
        self.assertEqual(block.tolist(), [1, 1, 0, -1, -1, -1])  # January before February; one-day cats sit out
        self.assertEqual(len(study.admit(rows, probable=True)["cat"]), 7)

    def test_rejects_bad_input(self):
        rows = self.rows()
        with tempfile.TemporaryDirectory() as folder:
            for bad, head in ((rows, HEAD[:3] + HEAD[4:] + ["x"]), ([(rows[0][0], 1, rows[0][2][:-1])], HEAD),
                              ([(rows[0][0], 1, [float("nan")] * 12)], HEAD)):
                with self.assertRaises((ValueError, KeyError)):
                    study.read(workbook(folder, bad, head))
        with self.assertRaises(ValueError):
            study.admit([("Anna_12_Meow_1.wav", "1", [0.0] * 12)])
        with self.assertRaises(ValueError):
            study.load(__file__)  # not the pinned workbook


@unittest.skipIf(np is None, "needs experiments/c01_requirements.txt")
class Matching(unittest.TestCase):
    def test_agrees_with_the_plain_definition(self):
        for session in ("recording", "token"):
            calls = synthetic(.3, seed=1)
            slots, block = study.blocks(calls, session)
            order = study.shuffles(slots, 6, np.random.default_rng(2))
            for without in (None, 0, 4):
                self.assertTrue(np.allclose(study.accuracy(calls, slots, block, order, without),
                                            [slow_accuracy(calls, slots, block, o, without) for o in order]))

    def test_shuffles_stay_within_a_rank(self):
        slots, _ = study.blocks(synthetic(0), "recording")
        order, rank = study.shuffles(slots, 50, np.random.default_rng(0)), np.array([r for _, r in slots])
        self.assertEqual(order[0].tolist(), list(range(len(slots))))
        self.assertTrue((rank[order] == rank).all() and (np.sort(order, 1) == order[0]).all())
        self.assertGreater(len(np.unique(order, axis=0)), 40)

    def test_rescaling_measurements_changes_nothing(self):
        calls = synthetic(.3, seed=3)
        scaled = {**calls, "x": calls["x"] * np.logspace(-2, 2, 12) + 5}
        slots, block = study.blocks(calls, "recording")
        order = study.shuffles(slots, 20, np.random.default_rng(0))
        self.assertTrue(np.allclose(study.accuracy(calls, slots, block, order),
                                    study.accuracy(scaled, slots, block, order)))

    def test_chunks_do_not_change_the_result(self):
        calls = synthetic(.3, seed=3)
        whole = study.matching(calls, "recording", orders=300)
        study.CHUNK, chunk = 70, study.CHUNK
        self.addCleanup(setattr, study, "CHUNK", chunk)
        self.assertEqual(study.matching(calls, "recording", orders=300), whole)

    def test_planted_voice_is_found_and_noise_is_not(self):
        found = study.matching(synthetic(1.5), "recording", orders=500)
        self.assertEqual(study.verdict(found["p"], found["ci95"]), "supported within scope")
        self.assertAlmostEqual(found["null_mean"], .5, delta=.03)
        p = np.array([study.matching(synthetic(0, seed), "recording", orders=100)["p"] for seed in range(40)])
        self.assertLessEqual((p <= .05).mean(), .15)  # nominal 0.05; 40 draws
        self.assertAlmostEqual(p.mean(), .5, delta=.12)

    def test_verdict_rules(self):
        self.assertEqual(study.verdict(.01, [.51, .9]), "supported within scope")
        self.assertEqual(study.verdict(.01, [.5, .9]), "inconclusive")
        self.assertEqual(study.verdict(.051, [.3, .74]), "contradicted")
        self.assertEqual(study.verdict(.051, [.3, .75]), "inconclusive")
        self.assertEqual(study.verdict(.03, [.51, .7]), "inconclusive")


@unittest.skipIf(np is None, "needs experiments/c01_requirements.txt")
class Naming(unittest.TestCase):
    def naming(self, calls, session="recording"):
        return study.naming(calls, session, study.named(calls, np.arange(len(calls["cat"]))))

    def test_a_recording_effect_inflates_and_a_voice_does_not(self):
        inflated = self.naming(synthetic(0, recording_sd=3))
        self.assertEqual((inflated["cats"], inflated["inflation"]), (8, "supported"))
        self.assertGreater(inflated["clip_out"], .5)
        self.assertLess(inflated["session_out"], .3)  # chance is 1 in 9: the held recording is truly unseen
        voiced = self.naming(synthetic(3, recording_sd=0))
        self.assertGreater(voiced["session_out"], .9)
        self.assertLess(abs(voiced["gap"]), .05)

    def test_day_out_hides_every_recording_of_the_day(self):
        calls = synthetic(0, recording_sd=0)
        day = np.array(calls["token"])
        calls["x"] = np.random.default_rng(1).normal(size=(9, 3, 12))[calls["cat"], day] * 5 + calls["x"]
        self.assertGreater(self.naming(calls)["session_out"], self.naming(calls, "token")["session_out"] + .2)

    def test_stops_when_the_parsing_check_fails(self):
        orders, study.ORDERS = study.ORDERS, 50
        self.addCleanup(setattr, study, "ORDERS", orders)
        noise = synthetic(0, recording_sd=0)
        self.assertEqual(set(study.score(noise, noise)), {"parsing_check", "verdict"})
        window, study.WINDOW = study.WINDOW, (0, 1)
        self.addCleanup(setattr, study, "WINDOW", window)
        self.assertEqual(len(study.score(noise, noise)), 6)


@unittest.skipIf(np is None, "needs experiments/c01_requirements.txt")
class FilterLabel(unittest.TestCase):
    def test_label_alone(self):
        calls = synthetic(.3, seed=1)
        slots, block = study.blocks(calls, "recording")
        own = explore.explore(calls, [f"{c}" for c in calls["cat"]], "recording", 200)
        self.assertAlmostEqual(own["estimate"], 1)  # one label per cat matches every time
        self.assertEqual(own["p"], 1 / 200)
        same = explore.explore(calls, ["0020"] * len(block), "recording", 200)
        self.assertAlmostEqual(same["estimate"], .5)
        self.assertEqual(same["p"], 1)  # no information: every match is a tie
        tied = same["measurements_where_label_is_tied"]
        self.assertEqual(tied["matches"], same["matches"])
        self.assertAlmostEqual(tied["accuracy"], study.accuracy(calls, slots, block, np.arange(len(slots))[None])[0])

    def test_labels_follow_admitted_calls(self):
        rows = [("Anna_0999_Meow_1_0502_BP_0,120.wav", 1, []), ("Bo wahrscheinlich_1300_Meow_1_0602_BP_0020.wav", 2, []),
                ("Bo_1200_Meow_1_0502_BP_0512.wav", 2, [])]
        self.assertEqual(explore.labels(rows), ["0,120", "0512"])


@unittest.skipIf(np is None, "needs experiments/c01_requirements.txt")
class CheckerScript(unittest.TestCase):
    def test_agrees_with_the_frozen_statistic(self):
        from experiments import cat_identity_s40_check as check
        calls = synthetic(.3, seed=1)
        ours, theirs = study.matching(calls, "recording", orders=50), check.Match(
            calls["x"], calls["cat"], np.array(calls["recording"])).summary(orders=50)
        self.assertEqual((ours["pairs"], ours["matches"]), (theirs["pairs"], theirs["matches"]))
        self.assertTrue(np.allclose([ours["accuracy"], *ours["ci95"]], [theirs[k] for k in ("accuracy", "low", "high")]))

    def test_same_day_group_needs_interleaved_cats(self):
        from experiments import cat_identity_s40_check as check
        cat, rec = np.repeat([0, 1, 0, 1, 2, 2, 3], 6), np.repeat([1, 2, 3, 4, 5, 6, 7], 6)  # 0 and 1 alternate, 2 does not
        x = 9 * np.eye(12)[cat] + np.random.default_rng(0).normal(size=(42, 12))
        found = check.same_day_group({"X": x, "cat": cat, "rec": rec, "day": np.where(cat < 2, 101, 102)}, orders=20)
        self.assertEqual((found["days"], found["cats"], found["recordings"], found["accuracy"]), (1, 2, 4, 1))


if __name__ == "__main__":
    unittest.main()
