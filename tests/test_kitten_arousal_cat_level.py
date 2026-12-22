import itertools
import math
import random
import statistics
import tempfile
import unittest
import zipfile
from pathlib import Path

from experiments import kitten_arousal_cat_level as k

M = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def write_xlsx(path, sheets):
    """A minimal workbook: shared strings for text, numbers inline, blanks as missing cells."""
    strings, parts = [], {}
    for n, (name, rows) in enumerate(sheets.items(), 1):
        xml = []
        for i, row in enumerate(rows, 1):
            cells = []
            for j, v in enumerate(row):
                ref = chr(65 + j) + str(i)
                if v is None:
                    continue
                if isinstance(v, str):
                    strings.append(v)
                    cells.append(f'<c r="{ref}" t="s"><v>{len(strings) - 1}</v></c>')
                else:
                    cells.append(f'<c r="{ref}"><v>{v}</v></c>')
            xml.append(f'<row r="{i}">{"".join(cells)}</row>')
        parts[f"xl/worksheets/sheet{n}.xml"] = f'<worksheet xmlns="{M}"><sheetData>{"".join(xml)}</sheetData></worksheet>'
    names = "".join(f'<sheet name="{s}" sheetId="{n}" r:id="rId{n}"/>' for n, s in enumerate(sheets, 1))
    rels = "".join(f'<Relationship Id="rId{n}" Target="worksheets/sheet{n}.xml" Type="x"/>'
                   for n in range(1, len(sheets) + 1))
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("xl/workbook.xml", f'<workbook xmlns="{M}" xmlns:r="{R}"><sheets>{names}</sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels",
                   f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{rels}</Relationships>')
        z.writestr("xl/sharedStrings.xml",
                   f'<sst xmlns="{M}">' + "".join(f"<si><t>{s}</t></si>" for s in strings) + "</sst>")
        for name, xml in parts.items():
            z.writestr(name, xml)


def synthetic(rng, female_gain=0.15, blank_code=True, caller=False):
    """17 cats, 8 female; non-responses blank (or 0); females orient sooner to High calls."""
    header = ["ID", "Sex", "Experience", "Arousal", "Trial", "Latency"] + (["Kitten"] if caller else [])
    rows = [header]
    for cat in range(17):
        sex = 2 if cat < 8 else 1
        order = rng.sample([(a, c) for a in (1, 2) for c in range(7)], 14)
        for trial, (arousal, kitten) in enumerate(order, 1):
            p = 0.5 + (0.3 if sex == 2 and arousal == 2 else 0)
            lat = round(rng.uniform(0.2, 0.9) - (female_gain if sex == 2 and arousal == 2 else 0), 2)
            value = max(lat, 0.04) if rng.random() < p else (None if blank_code else 0)
            rows.append([f"c{cat}", sex, 1 if cat < 4 else 0, arousal, trial, value]
                        + ([kitten + 1] if caller else []))
    return rows


class KittenArousalCatLevel(unittest.TestCase):
    def test_reader_and_loader_round_trip(self):
        rows = synthetic(random.Random(1), caller=True)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "t.xlsx"
            write_xlsx(path, {"Raw data_GEE": rows, "Raw data_Acoustic analysis": [["x"]]})
            sheets = k.read_xlsx(path)
        self.assertEqual(sheets["Raw data_GEE"][1][:5], ["c0", 2.0, 1.0, 1.0 if rows[1][3] == 1 else 2.0, 1.0])
        trials, info = k.load_trials(sheets)
        self.assertEqual(len(trials), 238)
        self.assertTrue(info["caller_column"])
        self.assertEqual(k.check_design(trials), [])

    def test_coding_rules(self):
        coded, counts = k.code_latency([None, "n.r.", -1.0, 1.4, 0.48, 1.0, 0.0])
        self.assertEqual(coded, [1.0, 1.0, 1.0, 1.0, 0.48, 1.0, 0.0])  # one zero in seven is a latency
        self.assertEqual(counts["oriented_inside_window"], 2)
        coded, counts = k.code_latency(["0.28", " 0.4", "n.r.", 1.0])  # the real file stores latencies as text
        self.assertEqual(coded, [0.28, 0.4, 1.0, 1.0])
        self.assertEqual((counts["numbers_stored_as_text"], counts["blank_or_text"]), (2, 1))
        coded, counts = k.code_latency([0.0, 0.0, 0.3, 0.5])  # half the rows are 0: a code
        self.assertEqual(coded, [1.0, 1.0, 0.3, 0.5])
        coded, counts = k.code_latency([400.0, 1200.0, 640.0])  # milliseconds
        self.assertEqual(coded, [0.4, 1.0, 0.64])
        self.assertTrue(counts["milliseconds"])

    def test_permutation_test_matches_enumeration_and_extreme_split(self):
        values = [1.0] * 8 + [0.0] * 9  # every female above every male
        out = k.permutation_test(values, [True] * 8 + [False] * 9)
        self.assertEqual(out["labelings"], math.comb(17, 8))
        self.assertAlmostEqual(out["p_two_sided"], 1 / math.comb(17, 8))  # split by value is unique
        rng = random.Random(2)
        v = [rng.gauss(0, 1) for _ in range(7)]
        sex = [True, True, True, False, False, False, False]
        obs = k.sex_difference(v, sex)
        hits = sum(abs(k.sex_difference(v, [i in c for i in range(7)])) >= abs(obs) - 1e-12
                   for c in itertools.combinations(range(7), 3))
        self.assertAlmostEqual(k.permutation_test(v, sex)["p_two_sided"], hits / 35)

    def test_sign_flip(self):
        self.assertAlmostEqual(k.sign_flip([0.1] * 7)["p"], 1 / 128)
        self.assertAlmostEqual(k.sign_flip([0.1, -0.1], one_sided=False)["p"], 1.0)

    def test_planted_female_effect_is_found_and_null_is_not(self):
        hits = {}
        for gain in (0.0, 0.25):
            found = 0
            for s in range(20):
                rows = synthetic(random.Random(100 + s), female_gain=gain)
                trials = [{"cat": r[0], "sex": "F" if r[1] == 2 else "M", "experience": float(r[2]),
                           "high": r[3] == 2, "trial": float(r[4]),
                           "raw": None if r[5] is None else float(r[5]), "caller": None} for r in rows[1:]]
                coded, _ = k.code_latency([t["raw"] for t in trials])
                cats = k.per_cat(trials, coded)
                ids = sorted(cats)
                out = k.permutation_test([cats[c]["d"] for c in ids], [cats[c]["sex"] == "F" for c in ids])
                found += out["p_two_sided"] <= 0.05 and out["difference"] > 0
            hits[gain] = found
        self.assertGreaterEqual(hits[0.25], 15)
        self.assertLessEqual(hits[0.0], 4)

    def test_order_adjustment_removes_a_pure_trial_trend(self):
        ts = [{"high": h, "trial": float(t), "r": 0.05 * t} for t, h in
              zip(range(1, 15), [True] * 7 + [False] * 7)]
        self.assertAlmostEqual(k.order_adjusted(ts), 0.0, places=9)
        self.assertGreater(statistics.fmean(t["r"] for t in ts if not t["high"])
                           - statistics.fmean(t["r"] for t in ts if t["high"]), 0.3)

    def test_full_score_runs_on_synthetic_workbook_with_caller_column(self):
        rows = synthetic(random.Random(3), caller=True)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "t.xlsx"
            write_xlsx(path, {"Raw data_GEE": rows})
            sheets = k.read_xlsx(path)
        trials, info = k.load_trials(sheets)
        coded, _ = k.code_latency([t["raw"] for t in trials])
        out = k.score(trials, coded, info, sheets)
        self.assertEqual(out["callers"]["route"], 1)
        self.assertEqual(out["callers"]["F"]["n"], 7)
        self.assertEqual(len(out["robustness"]["R4_leave_one_cat_out"]["each"]), 17)
        self.assertEqual({c["cat"] for c in out["per_cat"]},
                         {f"F{i}" for i in range(1, 9)} | {f"M{i}" for i in range(1, 10)})

    def test_caller_route_two_reads_text_numbers_from_the_acoustic_sheet(self):
        acoustic = [["Sender (Kitten ID)", "Arousal", "female latency [s]", "duration"]]
        for kitten in range(7):
            acoustic.append([kitten + 1, "high", f"{0.70 + 0.01 * kitten:.3f}", "0.6"])
            acoustic.append([kitten + 1, "low", f"{0.85 + 0.01 * kitten:.3f}", "0.6"])
        out = k.acoustic_route(acoustic)
        test = out["female latency [s]"]
        self.assertEqual((out["route"], test["n"], test["positive"]), (2, 7, 7))
        self.assertAlmostEqual(test["p"], 1 / 128)
        self.assertTrue(test["shown_across_callers"])
        self.assertAlmostEqual(test["sheet_mean"]["low"] - test["sheet_mean"]["high"], 0.15)
        with self.assertRaisesRegex(ValueError, "two calls"):
            k.acoustic_route(acoustic + [[1, "high", "0.5", "0.6"]])
        self.assertEqual(k.acoustic_route([["a", "b"], [1, 2]])["route"], 3)

    def test_verdict(self):
        self.assertEqual(k.verdict(0.05, 0.01), "supported at the cat level")
        self.assertIn("falsifier", k.verdict(0.05, 0.2))
        self.assertEqual(k.verdict(-0.01, 0.01), "contradicted in direction")


if __name__ == "__main__":
    unittest.main()
