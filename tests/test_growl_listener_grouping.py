import tempfile
import unittest
import zipfile
from pathlib import Path

try:
    import numpy as np
    import scipy  # noqa: F401
except ModuleNotFoundError as exc:
    if exc.name not in {"numpy", "scipy"}:
        raise
    raise unittest.SkipTest("needs numpy and scipy") from exc

from experiments import growl_listener_grouping as g

SAMPLES = [f"{l}{i}" for l in "abc" for i in range(1, 9)]
DOG = {**{f"a{i}": i for i in range(1, 9)}, **{f"b{i}": i if i <= 4 else 4 + i for i in range(1, 9)},
       **{f"c{i}": 12 + i for i in range(1, 7)}, "c7": 1, "c8": 2}


def sequences():
    out = []
    for s in range(20):
        a = lambda letter, x: f"{letter}{x % 8 + 1}"
        six = [a("a", s), a("b", s + 1), a("c", s + 2), a("a", s + 3 + s // 8), a("b", s + 5), a("c", s + 6 + s // 8)]
        out.append(six + six[:1])
    return out


def write_fixture(folder, answer):
    """Synthetic workbook and docx with the layout of the real supplement; answers from `answer`."""
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    rns = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
    cell = lambda ref, v: f'<c r="{ref}" t="inlineStr"><is><t>{v}</t></is></c>'
    rows = [["ID", "order", "sample", "context", "answer", "correct"]]
    for lid in range(40):
        for k, s in enumerate(sequences()[lid // 2]):
            truth = g.CODES[g.LETTER[s[0]]]
            a = answer(lid, s, truth)
            rows.append([str(lid + 1), str(k + 1), s, truth, a, str(int(a == truth))])
    body = "".join(f'<row r="{i + 1}">' + "".join(cell(f"{'ABCDEF'[j]}{i + 1}", v) for j, v in enumerate(r)) + "</row>"
                   for i, r in enumerate(rows))
    xlsx = folder / "rsos170134_si_003.xlsx"
    with zipfile.ZipFile(xlsx, "w") as z:
        z.writestr("xl/workbook.xml", f'<workbook {ns} {rns}><sheets><sheet name="Context recognition" sheetId="1" r:id="rId1"/></sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>')
        z.writestr("xl/worksheets/sheet1.xml", f"<worksheet {ns}><sheetData>{body}</sheetData></worksheet>")

    w = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    table = lambda rows: "<w:tbl>" + "".join("<w:tr>" + "".join(f"<w:tc><w:p><w:r><w:t>{v}</w:t></w:r></w:p></w:tc>" for v in r) + "</w:tr>" for r in rows) + "</w:tbl>"
    names = ["food guarding", "threatening", "play"]
    s2 = [["Growl ID", "Context", "ID", "sex"]] + [[s, names[g.LETTER[s[0]]] if s.endswith("1") else "", str(DOG[s]), "1"] for s in SAMPLES]
    s3 = [["Session", "Order of growls"], [""] + [str(k) for k in range(1, 8)]] + [[str(i + 1)] + q for i, q in enumerate(sequences())]
    docx = folder / "rsos170134_si_002.docx"
    with zipfile.ZipFile(docx, "w") as z:
        z.writestr("word/document.xml", f"<w:document {w}><w:body>{table([['ID', 'gender']])}{table(s2)}{table(s3)}</w:body></w:document>")
    return xlsx, docx


class GrowlListenerGrouping(unittest.TestCase):
    def load(self, answer):
        with tempfile.TemporaryDirectory() as tmp:
            return g.load(*write_fixture(Path(tmp), answer), verify=False)

    def test_fixture_loads_with_the_planned_design(self):
        d = self.load(lambda lid, s, truth: truth)
        self.assertEqual(d["Y"].sum(), 240)
        self.assertEqual(len(d["dogs"]), 18)
        self.assertEqual(g.agonistic_dogs(d), list(range(12)))
        r = g.score(d, draws=200)
        self.assertEqual(r["point"]["A"], 1.0)
        self.assertEqual(r["point"]["B"], 1.0)
        self.assertEqual(r["two_stage"]["A"]["lo"], 1.0)
        self.assertEqual(r["repeat"]["agreement"], 1.0)
        self.assertEqual(g.verdicts(r, guard_passed=True)["primary"], "supported")

    def test_failed_calibration_guard_downgrades_only_positive_verdicts(self):
        r = g.score(self.load(lambda lid, s, truth: truth), draws=200)
        r["two_stage"]["B"]["lo"] = 0.4  # one negative verdict must stay negative
        v = g.verdicts(r, guard_passed=False)
        self.assertTrue(v["primary"].startswith("inconclusive"))
        self.assertTrue(all(x.startswith("inconclusive") for x in v["per_situation"].values()))
        self.assertEqual(v["secondary"], "falsifier met")
        self.assertFalse(v["calibration_guard_passed"])

    def test_one_growl_blind_rule_for_all_listeners_scores_exactly_chance_in_every_draw(self):
        # Exact only when every listener uses the same rule; listener-specific rules give A = 1/3,
        # B = 0.5 and D_c = 0 on average only.
        d = self.load(lambda lid, s, truth: "FG")
        rng = np.random.default_rng(0)
        m = g.metrics(d["Y"], d["ctx"], d["dog"], g.weights(rng, 300, 40), g.weights(rng, 300, 18))
        keep = ~np.isnan(m["A"])
        np.testing.assert_allclose(m["A"][keep], 1 / 3)
        np.testing.assert_allclose(m["D_c"][keep], 0, atol=1e-12)
        np.testing.assert_allclose(m["B"][~np.isnan(m["B"])], 0.5)

    def test_unit_weights_reproduce_the_point_estimate(self):
        d = self.load(lambda lid, s, truth: truth if (lid + int(s[1])) % 3 else "TS")
        one = g.metrics(d["Y"], d["ctx"], d["dog"], np.ones((1, 40)), np.ones((1, 18)))
        pooled_per_growl = (d["Y"][:, np.arange(24), d["ctx"]].sum(0) / d["Y"].sum((0, 2))).mean()
        self.assertAlmostEqual(float(one["A"][0]), float(pooled_per_growl))

    def test_design_checks_stop_on_a_wrong_correct_column(self):
        with tempfile.TemporaryDirectory() as tmp:
            xlsx, docx = write_fixture(Path(tmp), lambda lid, s, truth: truth)
            with zipfile.ZipFile(xlsx) as z:
                parts = {n: z.read(n) for n in z.namelist()}
            parts["xl/worksheets/sheet1.xml"] = parts["xl/worksheets/sheet1.xml"].replace(b"<t>FG</t></is></c><c r=\"F2\" t=\"inlineStr\"><is><t>1</t>", b"<t>FG</t></is></c><c r=\"F2\" t=\"inlineStr\"><is><t>0</t>", 1)
            with zipfile.ZipFile(xlsx, "w") as z:
                for n, b in parts.items():
                    z.writestr(n, b)
            with self.assertRaises(AssertionError):
                g.load(xlsx, docx, verify=False)

    def test_synthetic_worlds_use_only_the_design(self):
        d = self.load(lambda lid, s, truth: truth)
        rng = np.random.default_rng(1)
        for world in ("N1", "N2", "N3", "A1"):
            Y = g.simulate_answers(world, rng, d)
            np.testing.assert_array_equal(Y.sum(-1), d["Y"].sum(-1))
        hits = [g.metrics(g.simulate_answers("A1", rng, d), d["ctx"], d["dog"], np.ones((1, 40)), np.ones((1, 18)))["A"][0] for _ in range(50)]
        self.assertGreater(np.mean(hits), 0.5)


if __name__ == "__main__":
    unittest.main()
