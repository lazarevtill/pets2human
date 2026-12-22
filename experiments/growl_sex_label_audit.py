"""Label audit for T-6 sex on the Pongrácz et al. 2024 growl workbook (S180): is `g` the dog's sex?

    python -I experiments/growl_sex_label_audit.py 265_2024_3452_MOESM1_ESM.xlsx > OUT.json

Standard library only. Prints aggregate counts; never dog codes, dog names, file names or values.
"""

import hashlib
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from itertools import combinations
from posixpath import join
from xml.etree import ElementTree

SHA256 = "6c270d82459b2aa935a740821af03dc10fde0ed2c48e4087251c124ddf914585"
HEADER = ["sound", "pitchm", "dF", "cl", "dog", "w", "g", "t", "s", "g", "id"]
DOG, GROUP, TEST, STRANGER = 4, 6, 7, 9  # STRANGER is the second column named g
# Printed in the paper's methods: sex ratio and dogs per stranger pairing (two men, two women, mixed).
PAPER = {"dogs": 56, "growls": 215, "males": 30, "females": 26, "two_male": 15, "two_female": 18, "mixed": 23}
PRIVATE = {"pairs"}  # its header row holds dog names: report its size only
SEXLIKE = re.compile(r"sex|gender", re.I)

M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
PKG = "{http://schemas.openxmlformats.org/package/2006/relationships}Relationship"


def check_digest(path, expected=SHA256):
    with open(path, "rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if digest != expected:
        raise ValueError(f"workbook SHA-256 {digest} is not the pinned release {expected}")


def _column(ref):
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group():
        n = n * 26 + ord(ch) - 64
    return n - 1


def read_workbook(path):
    """Return {sheet name: rows}, each row a list of str, float or None, padded by cell reference."""
    with zipfile.ZipFile(path) as z:
        book = ElementTree.fromstring(z.read("xl/workbook.xml"))
        rels = ElementTree.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        target = {r.get("Id"): r.get("Target") for r in rels.iter(PKG)}
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            shared = ["".join(t.text or "" for t in si.iter(M + "t"))
                      for si in ElementTree.fromstring(z.read("xl/sharedStrings.xml")).iter(M + "si")]
        sheets = {}
        for s in book.iter(M + "sheet"):
            part = target[s.get(REL)].lstrip("/")
            part = part if part.startswith("xl/") else join("xl", part)
            rows = []
            for row in ElementTree.fromstring(z.read(part)).iter(M + "row"):
                cells = {}
                for c in row.iter(M + "c"):
                    kind, v = c.get("t"), c.find(M + "v")
                    if kind == "inlineStr":
                        value = "".join(t.text or "" for t in c.iter(M + "t"))
                    elif v is None:
                        value = None
                    elif kind == "s":
                        value = shared[int(v.text)]
                    elif kind in ("str", "e"):
                        value = v.text
                    elif kind == "b":
                        value = v.text == "1"
                    else:
                        value = float(v.text)
                    cells[_column(c.get("r"))] = value
                rows.append([cells.get(i) for i in range(max(cells) + 1)] if cells else [])
            sheets[s.get("name")] = rows
    return sheets


def is_dog_sex(code_by_dog, males=PAPER["males"], females=PAPER["females"]):
    """The plan's rule: two codes, one per dog, splitting the dogs as the paper's sex ratio."""
    return sorted(Counter(code_by_dog.values()).values()) == sorted([males, females])


def audit(sheets):
    rows = sheets["acoust"]
    if rows[0][:len(HEADER)] != HEADER:
        raise ValueError(f"unexpected acoust header {rows[0]}")
    growls = [r + [None] * (len(HEADER) - len(r)) for r in rows[1:] if len(r) > DOG and r[DOG] not in (None, "")]
    by_dog = defaultdict(list)
    for r in growls:
        by_dog[r[DOG]].append(r)
    groups = {dog: {r[GROUP] for r in rs} for dog, rs in by_dog.items()}
    group = {dog: next(iter(g)) for dog, g in groups.items() if len(g) == 1}
    dogs_per_group = Counter(group.values())
    reachable = sorted({sum(c) for k in range(len(dogs_per_group) + 1)
                        for c in combinations(dogs_per_group.values(), k)})
    stranger = defaultdict(Counter)  # dogs per test group: one stranger code or two
    for dog, rs in by_dog.items():
        stranger[group.get(dog, "several codes")]["varies within dog" if len({r[STRANGER] for r in rs}) > 1 else "constant"] += 1
    scan = {}
    for name, srows in sheets.items():
        if name == "acoust":
            continue
        header = next((r for r in srows if any(v not in (None, "") for v in r)), [])
        entry = {"rows": len(srows), "columns": len(header)}
        if name not in PRIVATE:
            entry["sex_or_gender_columns"] = [h for h in header if isinstance(h, str) and SEXLIKE.search(h)]
            entry["has_dog_column"] = "dog" in header
        scan[name] = entry
    sex = is_dog_sex(group) and len(group) == len(by_dog)
    out = {
        "acoust": {
            "growls": len(growls), "dogs": len(by_dog),
            "growls_per_dog": dict(sorted(Counter(len(v) for v in by_dog.values()).items())),
            "growls_per_test": {str(int(k)): v for k, v in sorted(Counter(r[TEST] for r in growls).items())},
            "first_g": {
                "dogs_with_more_than_one_code": sum(len(g) > 1 for g in groups.values()),
                "dogs_per_code": dict(sorted(dogs_per_group.items())),
                "growls_per_code": dict(sorted(Counter(r[GROUP] for r in growls).items())),
                "dog_totals_reachable_by_joining_codes": reachable,
                "meets_stop_rule_for_dog_sex": sex,
            },
            "second_g_by_first_g": {
                "growls": {f"{a}|{int(b)}": n for (a, b), n in sorted(Counter((r[GROUP], r[STRANGER]) for r in growls).items())},
                "dogs": {k: dict(sorted(v.items())) for k, v in sorted(stranger.items())},
            },
        },
        "paper": PAPER,
        "other_sheets": scan,
        "verdict": "g is dog sex" if sex else "g is not dog sex: stop rule met, nothing scored",
    }
    if "data" in sheets:
        out["playback_sheet_check"] = named_columns_check(growls, sheets["data"])
    return out


def named_columns_check(growls, rows):
    """Second route: the playback sheet names its per-sound columns group1/2 and s_gender1/2."""
    i = next(i for i, r in enumerate(rows) if any(v not in (None, "") for v in r))
    col = {n: rows[i].index(n) for n in ("sound1", "group1", "s_gender1", "sound2", "group2", "s_gender2")}
    seen = defaultdict(set)
    for r in rows[i + 1:]:
        r = r + [None] * (len(rows[i]) - len(r))
        for k in "12":
            if r[col["sound" + k]] is not None:
                seen[r[col["sound" + k]]].add((r[col["group" + k]], r[col["s_gender" + k]]))
    found = [r for r in growls if r[0] in seen]
    return {
        "acoust_growls_found": len(found),
        "first_g_equals_group": sum(all(g == r[GROUP] for g, _ in seen[r[0]]) for r in found),
        "second_g_equals_s_gender": sum(all(s == r[STRANGER] for _, s in seen[r[0]]) for r in found),
    }


def main(argv):
    check_digest(argv[1])
    json.dump(audit(read_workbook(argv[1])), sys.stdout, indent=1, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main(sys.argv)
