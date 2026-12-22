import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from experiments import growl_sex_label_audit as a

NS = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
RNS = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'


def write_xlsx(path, sheets):
    """Tiny workbook: strings go to the shared table, numbers inline, None leaves a gap."""
    strings = []
    def cell(ref, v):
        if v is None:
            return ""
        if isinstance(v, str):
            strings.append(v)
            return f'<c r="{ref}" t="s"><v>{len(strings) - 1}</v></c>'
        return f'<c r="{ref}"><v>{v}</v></c>'
    with zipfile.ZipFile(path, "w") as z:
        book, rels = [], []
        for i, (name, rows) in enumerate(sheets.items(), 1):
            body = "".join(f'<row r="{n}">' + "".join(cell(f"{chr(65 + j)}{n}", v) for j, v in enumerate(r)) + "</row>"
                           for n, r in enumerate(rows, 1))
            z.writestr(f"xl/worksheets/sheet{i}.xml", f"<worksheet {NS}><sheetData>{body}</sheetData></worksheet>")
            book.append(f'<sheet name="{escape(name)}" sheetId="{i}" r:id="rId{i}"/>')
            rels.append(f'<Relationship Id="rId{i}" Target="worksheets/sheet{i}.xml" Type="worksheet"/>')
        z.writestr("xl/workbook.xml", f"<workbook {NS} {RNS}><sheets>{''.join(book)}</sheets></workbook>")
        z.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
                   f'relationships">{"".join(rels)}</Relationships>')
        z.writestr("xl/sharedStrings.xml", f"<sst {NS}>" + "".join(f"<si><t>{escape(s)}</t></si>" for s in strings) + "</sst>")


def acoust(codes):
    """Two growls per dog and test; second g = stranger sex per test, as in the real design."""
    rows = [a.HEADER]
    for d, code in enumerate(codes):
        for test in (1, 2):
            stranger = {"m": 1, "f": 2}.get(code, test)
            rows += [[f"s{d}{test}{k}", 100.0, 1000.0, 1.0, f"dog{d}", 10.0, code, test, 1, stranger, 1] for k in (1, 2)]
    return rows + [[None, None, None, 2.0, None, None, None, 106.0]]


class AuditTest(unittest.TestCase):
    def run_audit(self, sheets):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "w.xlsx"
            write_xlsx(path, sheets)
            return a.audit(a.read_workbook(path))

    def test_stranger_groups_are_not_dog_sex(self):
        rows = acoust(["m"] * 15 + ["f"] * 18 + ["g"] * 23)
        data = [[None, "sound1", "group1", "s_gender1", "sound2", "group2", "s_gender2", "sex"]]
        data += [[None, x[0], x[6], x[9], y[0], y[6], 3 - y[9], 1] for x, y in zip(rows[1:-1:2], rows[2:-1:2])]
        out = self.run_audit({"acoust": rows, "subjects": [["#", "sex", "doglove"], [1, "x", 3]],
                              "pairs": [[None, "name_a", "name_b"]], "data": data})
        g = out["acoust"]["first_g"]
        self.assertEqual((out["acoust"]["dogs"], out["acoust"]["growls"]), (56, 224))
        self.assertEqual(g["dogs_per_code"], {"f": 18, "g": 23, "m": 15})
        self.assertNotIn(30, g["dog_totals_reachable_by_joining_codes"])
        self.assertFalse(g["meets_stop_rule_for_dog_sex"])
        self.assertEqual(out["acoust"]["second_g_by_first_g"]["dogs"]["g"], {"varies within dog": 23})
        self.assertEqual(out["other_sheets"]["subjects"]["sex_or_gender_columns"], ["sex"])
        self.assertEqual(out["other_sheets"]["pairs"], {"rows": 1, "columns": 3})  # names never echoed
        self.assertTrue(out["verdict"].startswith("g is not dog sex"))
        # every second sound had its stranger code flipped in the fake playback sheet
        self.assertEqual(out["playback_sheet_check"], {"acoust_growls_found": 224, "first_g_equals_group": 224,
                                                       "second_g_equals_s_gender": 112})

    def test_a_real_sex_column_passes(self):
        out = self.run_audit({"acoust": acoust(["m"] * 30 + ["f"] * 26)})
        self.assertTrue(out["acoust"]["first_g"]["meets_stop_rule_for_dog_sex"])
        self.assertEqual(out["verdict"], "g is dog sex")

    def test_wrong_header_or_digest_stops(self):
        rows = acoust(["m", "f"])
        rows[0] = ["sound", "pitch"] + a.HEADER[2:]
        with self.assertRaisesRegex(ValueError, "header"):
            self.run_audit({"acoust": rows})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "w.xlsx"
            path.write_bytes(b"not the release")
            with self.assertRaisesRegex(ValueError, "pinned release"):
                a.check_digest(path)


if __name__ == "__main__":
    unittest.main()
