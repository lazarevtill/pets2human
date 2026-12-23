"""T-54 self-check: recount tests 1 and 2 with a separate parser and textbook tests (SciPy).

    python -B -m experiments.puppy_pheromone_heldout_check DATABASE_XLSX

Same author as the main script, so this is a self-check, not an independent replay.
Prints aggregates only: puppy-level differences, Wilcoxon and sign tests, condition-by-day counts.
"""

import re
import sys
import zipfile
from collections import Counter, defaultdict
from statistics import mean

from scipy import stats


def table(path):
    """Header-keyed rows, parsed with regular expressions instead of an XML tree."""
    z = zipfile.ZipFile(path)
    strings = [re.sub(r"<[^>]+>", "", s) for s in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
    rows = []
    for row in re.findall(r"<row [^>]*>(.*?)</row>", z.read("xl/worksheets/sheet1.xml").decode(), re.S):
        cells = {}
        for ref, attrs, body in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', row, re.S):
            v = re.search(r"<v>(.*?)</v>", body or "")
            if v:
                cells[ref] = strings[int(v.group(1))] if 't="s"' in attrs else v.group(1)
        rows.append(cells)
    head = rows[0]
    return [{head[k]: v for k, v in r.items()} for r in rows[1:] if r]


def puppy_diff(rows, column, group):
    by = defaultdict(lambda: ([], []))
    for r in rows:
        if r.get(column):
            by[r["identity"]][r["condition"] not in group].append(float(r[column]))
    return [mean(a) - mean(b) for a, b in by.values() if a and b]


def report(name, d):
    neg = sum(x < 0 for x in d)
    print(f"{name}: n={len(d)} mean={mean(d):.4f} negative={neg} "
          f"wilcoxon_p={stats.wilcoxon(d).pvalue:.2g} sign_test_p={stats.binomtest(neg, len(d)).pvalue:.2g}")


def main(path):
    rows = table(path)
    report("shimmer, pheromone minus other", puppy_diff(rows, "shimmer_local", {"PHEROMONE", "BOTH"}))
    report("mean f0, harness minus other", puppy_diff(rows, "mean_pitch_vr", {"HARNESS", "BOTH"}))
    days = Counter((r["condition"], int(float(r["day"]))) for r in rows)
    for c in ("CONTROL", "HARNESS", "PHEROMONE", "BOTH"):
        print(f"{c:9s} sessions on day 1-4:", [days[c, k] for k in (1, 2, 3, 4)])
    # Exploratory, chosen after scoring: Praat pitch-window settings were set per recording; do they track pheromone?
    for column in ("pitch_setting_min", "pitch_setting_max"):
        report(f"exploratory {column}, pheromone minus other", puppy_diff(rows, column, {"PHEROMONE", "BOTH"}))


if __name__ == "__main__":
    main(sys.argv[1])
