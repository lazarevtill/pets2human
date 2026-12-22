import itertools
import tempfile
import unittest
import zipfile
from pathlib import Path

try:
    import numpy as np
except ModuleNotFoundError as exc:
    if exc.name not in {"numpy"}:
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import whine_gaze_control as w

M = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
HEAD = ["ID", "Conditions", "Type", "Session", "Look_Speaker", "Prox_fence", "Stress_B"]


def synthetic_xlsx(path, rows):
    """Minimal workbook: header as shared strings, text inline, numbers plain."""
    def cell(ref, v, header=False):
        if header:
            return f'<c r="{ref}" t="s"><v>{HEAD.index(v)}</v></c>'
        if isinstance(v, str):
            return f'<c r="{ref}" t="inlineStr"><is><t>{v}</t></is></c>'
        return f'<c r="{ref}"><v>{v}</v></c>'
    lines = []
    for i, row in enumerate([HEAD] + rows, start=1):
        cells = "".join(cell(f"{chr(65 + j)}{i}", v, i == 1) for j, v in enumerate(row))
        lines.append(f'<row r="{i}">{cells}</row>')
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("xl/workbook.xml", f'<workbook xmlns="{M}" xmlns:r="{R}"><sheets>'
                   '<sheet name="Cortisol" sheetId="2" r:id="rId2"/>'
                   '<sheet name="Behavior" sheetId="1" r:id="rId1"/></sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels",
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Target="worksheets/sheet1.xml"/>'
                   '<Relationship Id="rId2" Target="worksheets/sheet2.xml"/></Relationships>')
        z.writestr("xl/sharedStrings.xml", f'<sst xmlns="{M}">' + "".join(f"<si><t>{h}</t></si>" for h in HEAD) + "</sst>")
        z.writestr("xl/worksheets/sheet1.xml", f'<worksheet xmlns="{M}"><sheetData>{"".join(lines)}</sheetData></worksheet>')
        z.writestr("xl/worksheets/sheet2.xml", f'<worksheet xmlns="{M}"><sheetData/></worksheet>')


def design(n, effect, rng):
    rows = []
    for dog in range(n):
        order = rng.permutation(["Familiar", "Stranger", "Control"])
        for s, cond in enumerate(order, start=1):
            typ = "Artificial control sounds" if cond == "Control" else "Whines "
            look = float(rng.uniform(0, 10) + (effect if cond != "Control" else 0))
            rows.append([f"dog{dog}", cond, typ, s, round(look, 3), 1.0, 0.0])
    return rows


class WhineGazeControl(unittest.TestCase):
    def test_sign_flip_small_case(self):
        self.assertEqual(w.sign_flip_p([1, 1, 1]), 0.25)
        self.assertEqual(w.sign_flip_p([0, 0, 0]), 1.0)

    def test_holm(self):
        self.assertEqual([round(x, 6) for x in w.holm([0.01, 0.04, 0.03])], [0.03, 0.06, 0.06])

    def test_reader_and_design_checks(self):
        rng = np.random.default_rng(1)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "s1.xlsx"
            synthetic_xlsx(path, design(5, 0.0, rng))
            rows = w.read_sheet(path, verify=False)
            self.assertEqual(len(rows), 15)
            table = w.by_dog(rows, "Look_Speaker")
            self.assertEqual(len(table), 5)
            with self.assertRaises(ValueError):
                w.read_sheet(path)  # not the pinned digest
            with self.assertRaises(ValueError):
                w.by_dog(rows[:-1], "Look_Speaker")  # one dog lacks a condition

    def test_slot_p_matches_brute_force(self):
        rng = np.random.default_rng(2)
        rows = [dict(zip(HEAD, r)) for r in design(5, 2.0, rng)]
        for r in rows:
            r["Session"] = str(r["Session"])
        table = w.by_dog(rows, "Look_Speaker")
        options = []
        for _, dog in sorted(table.items()):
            v = {s: x for s, x in dog.values()}
            options.append([np.mean([v[t] for t in (1, 2, 3) if t != s]) - v[s] for s in (1, 2, 3)])
        obs = abs(w.contrast(table).sum())
        sums = [abs(sum(c)) for c in itertools.product(*options)]
        self.assertAlmostEqual(w.slot_p(table), np.mean([s >= obs - 1e-9 for s in sums]))

    def test_planted_effect_is_found(self):
        rng = np.random.default_rng(3)
        rows = [dict(zip(HEAD, r)) for r in design(16, 8.0, rng)]
        d = w.contrast(w.by_dog(rows, "Look_Speaker"))
        self.assertLess(w.sign_flip_p(d), 0.001)


if __name__ == "__main__":
    unittest.main()
