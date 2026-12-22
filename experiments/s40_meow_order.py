"""Do meows in one S40 recording get longer or shorter with call order? T-8 on a new source.
Frozen plan: research/runs/2026-12-22-ext-s40-meow-order.md

    python -m experiments.s40_meow_order XLSX [--audit]

XLSX is Supplementary Material 2 of Russo, Schild and Knörnschild 2025 (S40), kept outside Git.
--audit prints counts only and never reads the duration column. Output is aggregate JSON: cats
are numbered by amount of data and no name, ID, file name or date appears.
"""

import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path

from experiments.cat_call_order import MARGIN, MIN_CALLS, log_slope, np, tau, trend, unit_values

SHA256 = "96e9ce58d7835f2e4c18eecbc4f7a479f9a4fd82e6092f05393cf5714d93d45c"
SHEET, ROWS = "Data S1_meows F. catus", 276
EXPECTED = {"recordings": 32, "calls": 228, "cats": 12}
SEED, DRAWS = 20261222, 10_000
T8_S03 = {"estimate": -0.042, "ci95": [-0.159, 0.131], "source": "research/runs/2026-12-21-cat-call-order.json"}
# cat name, recording number, call label, call counter, day-month token; the BP token is a filter setting
NAME = re.compile(r"(.+?)_?(\d{3,4})_([^_]+)_(\d+)_(?:food anticipation_)?(\d{4})_BP_[\d,]+\.wav")
LENGTH_LABEL = re.compile(r"lang|kurz", re.I)
X = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def read(path, durations=True):
    """File name, cat ID and (unless auditing) duration of every row of the meow sheet."""
    columns = "ADE" if durations else "AD"
    with zipfile.ZipFile(path) as book:
        targets = {r.get("Id"): r.get("Target") for r in ET.fromstring(book.read("xl/_rels/workbook.xml.rels"))}
        sheets = {s.get("name"): targets[s.get(REL)] for s in ET.fromstring(book.read("xl/workbook.xml")).iter(X + "sheet")}
        strings = ["".join(t.text or "" for t in si.iter(X + "t"))
                   for si in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        target = sheets[SHEET]
        sheet = ET.fromstring(book.read(target[1:] if target.startswith("/") else "xl/" + target))
    table = []
    for row in sheet.iter(X + "row"):
        cells = {}
        for cell in row.iter(X + "c"):
            column, value = cell.get("r").rstrip("0123456789"), cell.find(X + "v")
            if column in columns and value is not None:
                cells[column] = strings[int(value.text)] if cell.get("t") == "s" else value.text
        table.append(cells)
    head, body = table[0], table[1:]
    if head.get("A") != "filename" or head.get("D") != "cat ID" or durations and not head["E"].startswith("duration"):
        raise ValueError("unexpected header in the meow sheet")
    rows = []
    for cells in body:
        seconds = float(cells["E"]) if durations else None
        if durations and not 0 < seconds < 60:
            raise ValueError("duration is not a positive number of seconds")
        rows.append((cells["A"], cells["D"], seconds))
    return rows


def homes(pairs):
    """Join cats that share any recording date token: a proxy for shared households and visits."""
    root = {cat: cat for cat, _ in pairs}

    def find(cat):
        while root[cat] != cat:
            cat = root[cat]
        return cat

    by_token = defaultdict(list)
    for cat, token in sorted(pairs):
        by_token[token].append(cat)
    for cats in by_token.values():
        for cat in cats[1:]:
            root[find(cat)] = find(cats[0])
    return {cat: find(cat) for cat in root}


def admit(rows):
    """Recordings (cat, recording number) with 3 or more calls and a counter that never repeats."""
    groups, tokens = defaultdict(list), defaultdict(set)
    for name, cat, seconds in rows:
        match = NAME.fullmatch(name)
        if not match:
            raise ValueError("unexpected file name")
        caller, number, label, counter, token = match.groups()
        if "wahrscheinlich" in caller:  # the caller is only probably the named cat
            continue
        groups[cat, number].append((int(counter), label, seconds))
        tokens[cat, number].add(token)
    if any(len(t) != 1 for t in tokens.values()):
        raise ValueError("a recording number spans two dates")
    home = homes({(cat, t) for (cat, _), ts in tokens.items() for t in ts})
    recordings = []
    for (cat, _), calls in sorted(groups.items()):
        if len(calls) < MIN_CALLS or len({c for c, _, _ in calls}) < len(calls):
            continue
        calls.sort(key=lambda call: call[0])
        recordings.append({"cat": cat, "home": home[cat], "duration": [s for _, _, s in calls],
                           "lengthy": [bool(LENGTH_LABEL.search(label)) for _, label, _ in calls]})
    return recordings


def size(recordings):
    return {"recordings": len(recordings), "calls": sum(len(r["duration"]) for r in recordings),
            "cats": len({r["cat"] for r in recordings}), "home_proxy_units": len({r["home"] for r in recordings})}


def estimate(recordings, key="duration", unit="cat", statistic=tau):
    """T-8's statistic: recordings weighted by calls - 1 within a unit, units by its square root."""
    values = list(unit_values(recordings, key, unit, statistic).values())
    weight = np.sqrt([n for _, n in values])
    return float(np.dot([v for v, _ in values], weight) / weight.sum())


def bootstrap(recordings, key="duration", unit="cat", statistic=tau):
    """95% percentile interval: units with replacement, then each unit's recordings with replacement."""
    rng = np.random.default_rng(SEED)
    by_unit = defaultdict(list)
    for r in recordings:
        by_unit[r[unit]].append((statistic(r[key]), len(r[key]) - 1))
    units = [np.array(v) for v in by_unit.values()]
    draws = np.empty(DRAWS)
    for d in range(DRAWS):
        total = weight = 0.0
        for i in rng.integers(len(units), size=len(units)):
            u = units[i][rng.integers(len(units[i]), size=len(units[i]))]
            w = np.sqrt(u[:, 1].sum())
            total += w * (u[:, 0] @ u[:, 1]) / u[:, 1].sum()
            weight += w
        draws[d] = total / weight
    return [float(v) for v in np.percentile(draws, [2.5, 97.5])]


def permutation_p(recordings, key="duration", unit="cat"):
    """Two-sided p from shuffling call order within every recording."""
    rng = np.random.default_rng(SEED)
    observed = abs(estimate(recordings, key, unit)) - 1e-12
    hits = sum(abs(estimate([{**r, key: rng.permutation(r[key])} for r in recordings], key, unit)) >= observed
               for _ in range(DRAWS))
    return (1 + hits) / (1 + DRAWS)


def test(recordings, key="duration", unit="cat", statistic=tau):
    flip = trend(recordings, key, unit=unit, statistic=statistic)
    return {"units": flip["units"], "estimate": flip["estimate"],
            "bootstrap_ci95": bootstrap(recordings, key, unit, statistic),
            "signflip_p": flip["p"], "signflip_ci95": flip["ci95"]}


def verdict(result):
    """Supported if both intervals lie inside the margin, contradicted if both lie beyond it on one side."""
    intervals = [result["bootstrap_ci95"], result["signflip_ci95"]]
    if None in intervals:
        return "inconclusive"
    if all(-MARGIN < low and high < MARGIN for low, high in intervals):
        return "supported within scope: no shared trend of |tau| 0.25 or more"
    if all(low > MARGIN for low, _ in intervals) or all(high < -MARGIN for _, high in intervals):
        return "contradicted: a shared trend beyond |tau| 0.25"
    return "inconclusive"


def percent(recordings, statistic):
    result = test(recordings, statistic=statistic)
    return {"estimate": float(100 * np.expm1(result["estimate"])),
            "bootstrap_ci95": [float(100 * np.expm1(v)) for v in result["bootstrap_ci95"]]}


def planted(recordings, factor):
    """Multiply durations by factor**x, x from -0.5 at the first call to +0.5 at the last."""
    return [{**r, "duration": r["duration"] * factor ** np.linspace(-0.5, 0.5, len(r["duration"]))}
            for r in recordings]


def score(recordings):
    """Primary test, descriptive percentages and checks C1 to C3 of the frozen plan."""
    recordings = [{**r, "duration": np.asarray(r["duration"], float)} for r in recordings]
    primary = test(recordings)
    primary["permutation_p"] = permutation_p(recordings)
    primary["bootstrap_excludes_zero"] = not primary["bootstrap_ci95"][0] <= 0 <= primary["bootstrap_ci95"][1]
    shorter = [{**r, "duration": r["duration"][~np.array(r["lengthy"])]} for r in recordings]
    shorter = [r for r in shorter if len(r["duration"]) >= MIN_CALLS]
    cats = sorted(unit_values(recordings, "duration", "cat").values(), key=lambda v: -v[1])
    result = {"primary_duration_tau": primary,
              "cats_tau_and_calls_minus_recordings": cats,
              "descriptive_first_to_last_percent": percent(recordings, log_slope),
              "descriptive_per_call_percent": percent(recordings, lambda v: log_slope(v) / (len(v) - 1)),
              "check_c1_shared_homes": test(recordings, unit="home"),
              "check_c2_without_length_labels": test(shorter) | {"eligible": size(shorter)},
              "check_c3_planted_25pct_longer": test(planted(recordings, 1.25)),
              "check_c3_planted_20pct_shorter": test(planted(recordings, 1 / 1.25))}
    for key in ("check_c1_shared_homes", "check_c2_without_length_labels",
                "check_c3_planted_25pct_longer", "check_c3_planted_20pct_shorter"):
        result[key]["verdict"] = verdict(result[key])
    result["reference_t8_s03"] = T8_S03
    result["verdict"] = verdict(primary)
    return result


def run(path, audit=False):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != SHA256:
        raise ValueError("workbook differs from the pinned S40 supplement")
    rows = read(path, durations=not audit)
    if len(rows) != ROWS:
        raise ValueError("the meow sheet does not hold 276 rows")
    recordings = admit(rows)
    counts = size(recordings)
    if {k: counts[k] for k in EXPECTED} != EXPECTED:
        raise ValueError(f"eligible counts {counts} differ from the frozen plan")
    report = {"rows": len(rows), "eligible": counts,
              "eligible_length_labelled_calls": sum(sum(r["lengthy"]) for r in recordings)}
    return report if audit else report | score(recordings)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--audit", action="store_true", help="counts only; the duration column is not read")
    args = parser.parse_args()
    if np is None and not args.audit:
        parser.exit(2, "error: install experiments/cat_call_order_requirements.txt first\n")
    result = run(args.workbook, args.audit)
    print(json.dumps(json.loads(json.dumps(result), parse_float=lambda v: round(float(v), 5)), indent=1))
