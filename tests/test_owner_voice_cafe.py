import random
import tempfile
import unittest
import zipfile
from pathlib import Path

from experiments import owner_voice_cafe as o

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def docx(path, rows):
    cell = lambda t: f"<w:tc><w:p><w:r><w:t>{t}</w:t></w:r></w:p></w:tc>"
    body = "".join("<w:tr>" + "".join(map(cell, r)) + "</w:tr>" for r in rows)
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", f"<w:document {W}><w:body><w:tbl>{body}</w:tbl></w:body></w:document>")


def fixture(folder, exp1_home):
    """Three cats per experiment; cat 2 lost its second trial; Experiment 1 table renumbered."""
    head = ["N", "age", "sex", "home", "join", "error"]
    tables = {"s001": [[f"N{k}", "1", "F", exp1_home, "1", "e" if k == 2 else ""] for k in (1, 2, 3)],
              "s002": [[f"v{k}", "1", "F", "A", "1,2" if k == 1 else "2", "e" if k == 2 else ""] for k in (1, 2, 3)],
              "s003": [[f"c{k}", "1", "F", "House", "3", "e" if k == 2 else ""] for k in (1, 2, 3)]}
    for name, rows in tables.items():
        docx(Path(folder) / f"x.{name}.docx", [head] + rows)
    ids = {"s008": ("n1", "n4", "n5"), "s010": ("v1", "v2", "v3"), "s009": ("c1", "c2", "c3")}
    lat = ["n,Latency,exp,sound,location,order"]
    for name, cats in ids.items():
        lines = ["catID,ID,sound,position,order,surprise"]
        for k, cat in enumerate(cats):
            for order, pos in (("1", "same"), ("2", "diff"))[: 1 if k == 1 else 2]:
                lines += [f"{cat},r{r},same,{pos},{order},9" for r in range(8)]
                code = cat + "11" if name == "s010" else cat  # the real file suffixes Experiment 2 codes
                lat.append(f"{code},9,exp{ {'s008': 1, 's010': 2, 's009': 3}[name]},same,{pos},{order}")
        (Path(folder) / f"x.{name}.csv").write_text("\n".join(lines))
    (Path(folder) / "x.s011.csv").write_text("\n".join(lat))


class OwnerVoiceCafe(unittest.TestCase):
    def test_audit_blocks_without_cafe_letters_and_drops_outcomes(self):
        with tempfile.TemporaryDirectory() as d:
            fixture(d, "Cat café")
            out = o.audit(d, verify=False)
            self.assertTrue(out["primary"].startswith("blocked"))
            self.assertEqual(out["exp1"]["A3_same_name_trial_loss_agreement"], 1)  # only n1 shares a name
            self.assertEqual(out["exp2"]["A3_same_name_trial_loss_agreement"], 3)
            self.assertEqual(out["exp2"]["A6_eligible_by_cafe"], {"A": 2})
            self.assertEqual(out["exp1"]["A4_table_cats_listing_exp2"], 0)
            self.assertEqual(out["exp2"]["A4_table_cats_listing_exp1"], 1)
            self.assertEqual((out["exp2"]["A7_latency_code_suffix_stripped"],
                              out["exp2"]["A7_latency_cats_missing_from_ratings"]), (True, 0))
            self.assertFalse(out["exp1"]["A7_latency_code_suffix_stripped"])
            rows = o.design_rows((Path(d) / "x.s008.csv").read_bytes(), "catID", ("ID", "sound", "position", "order"))
            self.assertNotIn("surprise", rows[0])
            fixture(d, "B")
            self.assertEqual(o.audit(d, verify=False)["primary"], "not run by this script")

    def test_renumbering_finds_the_dropped_row(self):
        table = [{"error": e} for e in ("", "e", "", "", "e", "")]
        one = {"n1": False, "n2": True, "n4": False, "n7": True, "n9": False}  # row 3 dropped
        miss, drops, mapping = o.best_renumbering(table, one)
        self.assertEqual((miss, drops), (0, [2, 3]))  # rows 3 and 4 are both clean, so they tie
        self.assertIs(mapping["n7"], table[4])

    def test_eligibility(self):
        self.assertTrue(o.eligible({"1": ("same", "same"), "2": ("same", "diff")}))
        self.assertFalse(o.eligible({"1": ("diff", "same"), "2": ("diff", "diff")}))
        self.assertFalse(o.eligible({"1": ("same", "diff")}))

    def test_primary_finds_a_planted_difference_and_not_a_null(self):
        rng = random.Random(1)
        cats = lambda shift: [(e, f"k{k % 6}", rng.gauss(shift if e == 1 else 0, 1))
                              for e in (1, 2) for k in range(30)]
        found = o.primary(cats(1.5), n_boot=2000)
        self.assertGreater(found["ci95"][0], 0)
        self.assertEqual((found["cats"], found["cafes"]), ({1: 30, 2: 30}, 6))
        covered = 0
        for seed in range(20):
            low, high = o.primary(cats(0.0), seed=seed, n_boot=500)["ci95"]
            covered += low <= 0 <= high
        self.assertGreater(covered, 14)

    def test_cafe_effects_widen_the_interval(self):
        rng = random.Random(2)
        effect = {f"k{k}": rng.gauss(0, 2) for k in range(5)}
        cats = [(e, f"k{k % 5}", effect[f"k{k % 5}"] * (e == 1) + rng.gauss(0, 0.3))
                for e in (1, 2) for k in range(25)]
        width = lambda c: (lambda ci: ci[1] - ci[0])(o.primary(c, n_boot=2000)["ci95"])
        each_cat_alone = [(e, f"x{i}", d) for i, (e, _, d) in enumerate(cats)]
        self.assertGreater(width(cats), 2 * width(each_cat_alone))  # 3.6 against 1.5 points


if __name__ == "__main__":
    unittest.main()
