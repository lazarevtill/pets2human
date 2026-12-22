"""Self-check of the T-8 on S40 primary estimate by a second code path (same agent, same data).

    python selfcheck.py XLSX RESULT_JSON

Reads the workbook with pandas and openpyxl, parses names by splitting on underscores, and computes
Kendall tau-a with plain loops and tau-b with scipy. Prints aggregates only. Exploratory parts
(ties, leave-one-cat-out) were decided after the score and change no verdict.
"""
import json
import math
import re
import sys
from collections import defaultdict

import pandas as pd
from scipy.stats import kendalltau

sheet = pd.read_excel(sys.argv[1], sheet_name="Data S1_meows F. catus")
assert len(sheet) == 276
groups = defaultdict(list)
for name, cat, seconds in zip(sheet["filename"], sheet["cat ID"], sheet.iloc[:, 4]):
    parts = name.removesuffix(".wav").split("_BP_")[0].split("_")[:-1]  # drop the date token
    if parts[-1] == "food anticipation":
        parts = parts[:-1]
    head = "_".join(parts[:-2])
    if "wahrscheinlich" in head:
        continue
    groups[cat, re.search(r"(\d{3,4})$", head).group(1)].append((int(parts[-1]), float(seconds)))
recordings = [(cat, [s for _, s in sorted(calls)]) for (cat, _), calls in groups.items()
              if len(calls) >= 3 and len({c for c, _ in calls}) == len(calls)]
assert (len(recordings), sum(len(d) for _, d in recordings), len({c for c, _ in recordings})) == (32, 228, 12)


def tau_a(d):
    pairs = [(d[j] > d[i]) - (d[j] < d[i]) for i in range(len(d)) for j in range(i + 1, len(d))]
    return sum(pairs) / len(pairs)


def combine(recs, statistic):
    cats = defaultdict(lambda: [0.0, 0])
    for cat, d in recs:
        cats[cat][0] += (len(d) - 1) * statistic(d)
        cats[cat][1] += len(d) - 1
    return sum(math.sqrt(n) * t / n for t, n in cats.values()) / sum(math.sqrt(n) for _, n in cats.values())


primary = combine(recordings, tau_a)
expected = json.load(open(sys.argv[2]))["primary_duration_tau"]["estimate"]
assert abs(primary - expected) < 1e-4, (primary, expected)
cats = sorted({c for c, _ in recordings}, key=str)
drop_one = [combine([r for r in recordings if r[0] != c], tau_a) for c in cats]
print(json.dumps({
    "primary_tau_a": round(primary, 5), "matches_harness": True,
    "exploratory_tau_b_scipy": round(combine(recordings, lambda d: kendalltau(range(len(d)), d)[0]), 5),
    "exploratory_recordings_with_tied_durations": sum(len(set(d)) < len(d) for _, d in recordings),
    "exploratory_leave_one_cat_out_range": [round(min(drop_one), 5), round(max(drop_one), 5)],
}, indent=1))
