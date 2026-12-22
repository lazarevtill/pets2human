"""B01 cat listeners: do female but not male cats orient faster to High-arousal kitten calls
when each cat counts once? Frozen plan:
research/runs/2026-12-22-ext-kitten-arousal-cat-level.md

    python -m experiments.kitten_arousal_cat_level XLSX --describe   # structure and coding only
    python -m experiments.kitten_arousal_cat_level XLSX --out OUT.json  # score once

XLSX is Additional file 1 of 10.1186/s12862-016-0718-9 (figshare file 7152122), kept outside
Git. Standard library only. The JSON holds aggregates and per-cat summaries under new labels.
"""

import argparse
import hashlib
import itertools
import json
import math
import random
import re
import statistics
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

SHA256 = "16691c2ef895488e94365a2f4c4af9941ccbb73f9477e29eb3301ebe0e837508"
SEED, BOOT, WINDOW, TOL = 20261222, 10_000, 1.0, 1e-12
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
      "p": "http://schemas.openxmlformats.org/package/2006/relationships"}
COLUMNS = {"cat": r"^(id|subject|animal)", "sex": r"^sex", "experience": r"^exp",
           "arousal": r"^arousal", "trial": r"^trial", "latency": r"latenc"}
CALLER = r"caller|kitten|sender|stimul"


def read_xlsx(path):
    """{sheet name: rows as lists of str, float or None}. Values only, no formulas or styles."""
    with zipfile.ZipFile(path) as z:
        strings = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
                strings.append("".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t")))
        rels = {r.get("Id"): r.get("Target") for r in
                ET.fromstring(z.read("xl/_rels/workbook.xml.rels")).findall("p:Relationship", NS)}
        sheets = {}
        for sheet in ET.fromstring(z.read("xl/workbook.xml")).find("m:sheets", NS):
            target = rels[sheet.get(f"{{{NS['r']}}}id")].lstrip("/")
            target = target if target.startswith("xl/") else "xl/" + target
            rows = []
            for row in ET.fromstring(z.read(target)).iter(f"{{{NS['m']}}}row"):
                cells = {}
                for c in row.findall("m:c", NS):
                    col = column_index(re.match(r"[A-Z]+", c.get("r")).group())
                    kind, v = c.get("t"), c.find("m:v", NS)
                    if kind == "inlineStr":
                        cells[col] = "".join(t.text or "" for t in c.iter(f"{{{NS['m']}}}t"))
                    elif v is None or v.text is None:
                        cells[col] = None
                    elif kind == "s":
                        cells[col] = strings[int(v.text)]
                    elif kind in ("str", "e"):
                        cells[col] = v.text
                    else:
                        cells[col] = float(v.text)
                rows.append([cells.get(i) for i in range(max(cells, default=-1) + 1)])
            sheets[sheet.get("name")] = rows
    return sheets


def column_index(letters):
    n = 0
    for ch in letters:
        n = n * 26 + ord(ch) - 64
    return n - 1


def find_header(rows, wanted):
    """Index of the first row whose labels match every wanted pattern, and the column map."""
    for i, row in enumerate(rows):
        labels = [str(x).strip().lower() if x is not None else "" for x in row]
        found = {}
        for key, pattern in wanted.items():
            hits = [j for j, label in enumerate(labels) if re.search(pattern, label)]
            if hits:
                found[key] = hits[0]
        if len(found) == len(wanted):
            return i, found, labels
    raise ValueError(f"no header row with columns {sorted(wanted)}")


def load_trials(sheets):
    """One record per presentation from 'Raw data_GEE'. Raw latency kept for the coding step."""
    name = next(n for n in sheets if "gee" in n.lower())
    rows = sheets[name]
    h, col, labels = find_header(rows, COLUMNS)
    caller = [j for j, label in enumerate(labels) if re.search(CALLER, label)]
    trials = []
    for row in rows[h + 1:]:
        get = lambda k: row[col[k]] if col[k] < len(row) else None
        if get("cat") is None and get("sex") is None:
            continue
        trials.append({"cat": str(get("cat")), "sex": {1.0: "M", 2.0: "F"}[float(get("sex"))],
                       "experience": get("experience"), "high": {1.0: False, 2.0: True}[float(get("arousal"))],
                       "trial": get("trial"), "raw": get("latency"),
                       "caller": row[caller[0]] if caller and caller[0] < len(row) else None})
    return trials, {"sheet": name, "labels": [x for x in labels if x], "caller_column": bool(caller)}


def code_latency(raw):
    """Frozen non-response rule: everything without an orientation inside 1 s becomes 1.0 s.
    Numbers stored as text are numbers (amendment 0, before scoring); other text is a code."""
    text_numbers = sum(isinstance(x, str) and as_number(x) is not None for x in raw)
    raw = [as_number(x) if isinstance(x, str) else x for x in raw]
    nums = [x for x in raw if isinstance(x, float)]
    positive = [x for x in nums if x > 0]
    scale = 1000.0 if positive and sum(x > 5 for x in positive) > len(positive) / 2 else 1.0
    zero_code = sum(x == 0 for x in nums) >= 0.25 * len(raw)
    out, counts = [], {"blank_or_text": 0, "negative": 0, "above_window": 0, "zero_as_code": 0,
                       "at_window_already": 0, "oriented_inside_window": 0}
    for x in raw:
        if not isinstance(x, float):
            counts["blank_or_text"] += 1
            out.append(WINDOW)
            continue
        x /= scale
        if x < 0:
            counts["negative"] += 1
        elif x > WINDOW:
            counts["above_window"] += 1
        elif x == 0 and zero_code:
            counts["zero_as_code"] += 1
        elif x == WINDOW:
            counts["at_window_already"] += 1
            out.append(WINDOW)
            continue
        else:
            counts["oriented_inside_window"] += 1
            out.append(x)
            continue
        out.append(WINDOW)
    counts["milliseconds"] = scale == 1000.0
    counts["numbers_stored_as_text"] = text_numbers
    return out, counts


def as_number(text):
    try:
        return float(text.strip())
    except ValueError:
        return None


def check_design(trials):
    """Stop rules and reported differences from the paper."""
    cats = {}
    for t in trials:
        cats.setdefault(t["cat"], []).append(t)
    sexes = {c: {t["sex"] for t in ts} for c, ts in cats.items()}
    if any(len(s) != 1 for s in sexes.values()):
        raise ValueError("a cat has two sexes")
    n_f = sum(s == {"F"} for s in sexes.values())
    if len(cats) != 17 or n_f != 8 or len(trials) != 238:
        raise ValueError(f"stop rule: {len(cats)} cats, {n_f} female, {len(trials)} rows")
    notes = []
    for c, ts in cats.items():
        if sum(t["high"] for t in ts) != 7 or sum(not t["high"] for t in ts) != 7:
            notes.append("a cat without 7 Low and 7 High rows")
    exp = sum(float(ts[0]["experience"] or 0) == 1 for c, ts in cats.items() if sexes[c] == {"F"})
    if exp != 4:
        notes.append(f"{exp} experienced females, paper says 4")
    return notes


def per_cat(trials, coded):
    """Per cat: sex, d (mean), median d, response-share gap, responders-only gap, order-adjusted d."""
    cats = {}
    for t, r in zip(trials, coded):
        cats.setdefault(t["cat"], []).append({**t, "r": r})
    out = {}
    for c, ts in cats.items():
        lo = [t["r"] for t in ts if not t["high"]]
        hi = [t["r"] for t in ts if t["high"]]
        lo_resp, hi_resp = [x for x in lo if x < WINDOW], [x for x in hi if x < WINDOW]
        out[c] = {"sex": ts[0]["sex"], "experienced": float(ts[0]["experience"] or 0) == 1,
                  "d": statistics.fmean(lo) - statistics.fmean(hi),
                  "d_median": statistics.median(lo) - statistics.median(hi),
                  "share_gap": len(hi_resp) / len(hi) - len(lo_resp) / len(lo),
                  "responders_gap": (statistics.fmean(lo_resp) - statistics.fmean(hi_resp)
                                     if lo_resp and hi_resp else None),
                  "d_order": order_adjusted(ts),
                  "trial_gap": trial_gap(ts),
                  "raw_mean_gap": raw_mean_gap(ts)}
    return out


def order_adjusted(ts):
    """Minus the High coefficient of r ~ 1 + High + trial, by partialling out [1, trial]."""
    if any(not isinstance(t["trial"], float) for t in ts):
        return None
    x = [float(t["high"]) for t in ts]
    z = [t["trial"] for t in ts]
    y = [t["r"] for t in ts]

    def resid(v):
        zm, vm = statistics.fmean(z), statistics.fmean(v)
        szz = sum((a - zm) ** 2 for a in z)
        b = sum((a - zm) * (w - vm) for a, w in zip(z, v)) / szz if szz else 0.0
        return [w - vm - b * (a - zm) for a, w in zip(z, v)]
    ex, ey = resid(x), resid(y)
    sxx = sum(a * a for a in ex)
    return -sum(a * b for a, b in zip(ex, ey)) / sxx if sxx > TOL else None


def trial_gap(ts):
    if any(not isinstance(t["trial"], float) for t in ts):
        return None
    return (statistics.fmean(t["trial"] for t in ts if t["high"])
            - statistics.fmean(t["trial"] for t in ts if not t["high"]))


def raw_mean_gap(ts):
    """Low minus High mean of the latency as coded in the file, numbers only (Figure 3b check)."""
    num = lambda x: as_number(x) if isinstance(x, str) else x
    lo = [num(t["raw"]) for t in ts if not t["high"] and isinstance(num(t["raw"]), float)]
    hi = [num(t["raw"]) for t in ts if t["high"] and isinstance(num(t["raw"]), float)]
    return statistics.fmean(lo) - statistics.fmean(hi) if lo and hi else None


def sex_difference(values, female):
    f = [v for v, s in zip(values, female) if s]
    m = [v for v, s in zip(values, female) if not s]
    return statistics.fmean(f) - statistics.fmean(m)


def permutation_test(values, female):
    """Exact two-sided test of mean(female) - mean(male) over every relabeling with the same sizes."""
    n, k, whole = len(values), sum(female), math.fsum(values)
    obs = sex_difference(values, female)
    total, extreme = 0, 0
    for chosen in itertools.combinations(values, k):
        part = math.fsum(chosen)
        total += 1
        extreme += abs(part / k - (whole - part) / (n - k)) >= abs(obs) - TOL
    return {"difference": obs, "p_two_sided": extreme / total, "labelings": total}


def sign_flip(values, one_sided=True):
    """Exact sign-flip test of the mean. One-sided: H1 mean > 0."""
    obs = statistics.fmean(values)
    total, extreme = 0, 0
    for signs in itertools.product((1, -1), repeat=len(values)):
        m = statistics.fmean(s * v for s, v in zip(signs, values))
        total += 1
        extreme += (m >= obs - TOL) if one_sided else (abs(m) >= abs(obs) - TOL)
    return {"mean": obs, "p": extreme / total, "assignments": total,
            "positive": sum(v > 0 for v in values), "zero": sum(v == 0 for v in values), "n": len(values)}


def quantile(sorted_values, q):
    pos = q * (len(sorted_values) - 1)
    lo = math.floor(pos)
    hi = min(lo + 1, len(sorted_values) - 1)
    return sorted_values[lo] + (sorted_values[hi] - sorted_values[lo]) * (pos - lo)


def bootstrap(values, female, seed=SEED, n=BOOT):
    """95% percentile intervals: female mean, male mean and their difference, cats resampled within sex."""
    rng = random.Random(seed)
    f = [v for v, s in zip(values, female) if s]
    m = [v for v, s in zip(values, female) if not s]
    fs, ms, ds = [], [], []
    for _ in range(n):
        a = statistics.fmean(rng.choices(f, k=len(f)))
        b = statistics.fmean(rng.choices(m, k=len(m)))
        fs.append(a), ms.append(b), ds.append(a - b)
    ci = lambda xs: [quantile(sorted(xs), 0.025), quantile(sorted(xs), 0.975)]
    return {"female": ci(fs), "male": ci(ms), "difference": ci(ds)}


def verdict(difference, p):
    if difference <= 0:
        return "contradicted in direction"
    return "supported at the cat level" if p <= 0.05 else "inconclusive (falsifier met: p > 0.05)"


def caller_check(trials, coded, info, sheets):
    """Route 1: a caller column in the GEE sheet. Route 2: per-stimulus latencies in the acoustic sheet."""
    if info["caller_column"]:
        per = {}
        for t, r in zip(trials, coded):
            per.setdefault((t["sex"], t["caller"]), {}).setdefault(t["cat"], {})[t["high"]] = r
        out = {"route": 1}
        for sex in ("F", "M"):
            s = {}
            for (sx, caller), cats in per.items():
                if sx == sex:
                    s[caller] = statistics.fmean(v[False] - v[True] for v in cats.values()
                                                 if True in v and False in v)
            out[sex] = caller_summary(list(s.values()))
        return out
    acoustic = [n for n in sheets if "acoustic" in n.lower()]
    if not acoustic:
        return {"route": 3, "status": "blocked: no caller column and no acoustic sheet"}
    return acoustic_route(sheets[acoustic[0]])


def acoustic_route(rows):
    """Use a per-stimulus latency column as given, if a sender label and an arousal label exist."""
    try:
        h, col, labels = find_header(rows, {"caller": r"caller|kitten|sender|individ|^id",
                                            "arousal": r"arousal|condition|context"})
    except ValueError:
        return {"route": 3, "status": "blocked: the acoustic sheet has no sender and arousal labels",
                "labels": [str(x) for r in rows[:3] for x in r if x is not None]}
    lat = {j: label for j, label in enumerate(labels) if re.search("latenc|respons", label)}
    if not lat:
        return {"route": 3, "status": "blocked: the acoustic sheet has no latency column",
                "labels": [x for x in labels if x]}
    out = {"route": 2, "latency_columns": list(lat.values())}
    for j, label in lat.items():
        pairs = {}
        for row in rows[h + 1:]:
            if col["caller"] >= len(row) or row[col["caller"]] is None or j >= len(row):
                continue
            value = as_number(row[j]) if isinstance(row[j], str) else row[j]
            if not isinstance(value, float):
                continue
            level = str(row[col["arousal"]]).strip().lower()
            high = level in ("2", "2.0", "high", "h")
            low = level in ("1", "1.0", "low", "l")
            if high or low:
                if high in pairs.setdefault(str(row[col["caller"]]), {}):
                    raise ValueError("a sender has two calls of one arousal level")
                pairs[str(row[col["caller"]])][high] = value
        s = [v[False] - v[True] for v in pairs.values() if True in v and False in v]
        out[label] = caller_summary(s)
        # Each female heard each stimulus once, so these means must equal the GEE sheet's female means.
        out[label]["sheet_mean"] = {"low": statistics.fmean(v[False] for v in pairs.values() if False in v),
                                    "high": statistics.fmean(v[True] for v in pairs.values() if True in v)}
    return out


def caller_summary(s):
    if len(s) < 2:
        return {"status": "blocked: fewer than 2 callers with both calls", "callers": len(s)}
    test = sign_flip(s, one_sided=True)
    loo = [statistics.fmean(s[:i] + s[i + 1:]) for i in range(len(s))]
    test.update({"leave_one_out_min": min(loo), "leave_one_out_max": max(loo),
                 "shown_across_callers": test["p"] < 0.05 and min(loo) > 0})
    return test


def score(trials, coded, info, sheets):
    cats = per_cat(trials, coded)
    order = sorted(cats, key=lambda c: (cats[c]["sex"], c))
    labels = {}
    for sex in ("F", "M"):
        for i, c in enumerate([c for c in order if cats[c]["sex"] == sex], 1):
            labels[c] = f"{sex}{i}"
    ids = sorted(order, key=lambda c: labels[c][0] + labels[c][1:].zfill(2))
    female = [cats[c]["sex"] == "F" for c in ids]
    d = [cats[c]["d"] for c in ids]

    primary = permutation_test(d, female)
    primary["ci95"] = bootstrap(d, female)
    primary["verdict"] = verdict(primary["difference"], primary["p_two_sided"])

    def by_sex(key):
        f = [cats[c][key] for c in ids if cats[c]["sex"] == "F" and cats[c][key] is not None]
        m = [cats[c][key] for c in ids if cats[c]["sex"] == "M" and cats[c][key] is not None]
        return f, m

    f, m = by_sex("d")
    each_sex = {"female": sign_flip(f, True), "male": sign_flip(m, False)}

    def same_test(key):
        keep = [c for c in ids if cats[c][key] is not None]
        if not any(cats[c]["sex"] == "F" for c in keep) or not any(cats[c]["sex"] == "M" for c in keep):
            return {"status": "not applicable"}
        out = permutation_test([cats[c][key] for c in keep], [cats[c]["sex"] == "F" for c in keep])
        out["cats"] = {"F": sum(cats[c]["sex"] == "F" for c in keep), "M": sum(cats[c]["sex"] == "M" for c in keep)}
        out["female_mean"] = statistics.fmean(cats[c][key] for c in keep if cats[c]["sex"] == "F")
        out["male_mean"] = statistics.fmean(cats[c][key] for c in keep if cats[c]["sex"] == "M")
        return out

    loo = []
    for i in range(len(ids)):
        rest = permutation_test(d[:i] + d[i + 1:], female[:i] + female[i + 1:])
        loo.append({"dropped": labels[ids[i]], "difference": rest["difference"], "p": rest["p_two_sided"]})

    fixed_trial = all(len({t["high"] for t in trials if t["trial"] == k}) == 1
                      for k in {t["trial"] for t in trials})
    exp_f = [cats[c]["d"] for c in ids if cats[c]["sex"] == "F" and cats[c]["experienced"]]
    naive_f = [cats[c]["d"] for c in ids if cats[c]["sex"] == "F" and not cats[c]["experienced"]]
    raw_f = [cats[c]["raw_mean_gap"] for c in ids if cats[c]["sex"] == "F"]

    tg_f, tg_m = by_sex("trial_gap")
    robustness = {
        "R1_medians": same_test("d_median"),
        "R2_response_share_high_minus_low": same_test("share_gap"),
        "R3_latency_among_responses": same_test("responders_gap"),
        "R4_leave_one_cat_out": {"p_min": min(x["p"] for x in loo), "p_max": max(x["p"] for x in loo),
                                 "difference_min": min(x["difference"] for x in loo),
                                 "difference_max": max(x["difference"] for x in loo),
                                 "sign_changes": sum(x["difference"] <= 0 for x in loo),
                                 "p_above_0.05": sum(x["p"] > 0.05 for x in loo), "each": loo},
        "R5_trial_order": ({"status": "not applicable: arousal is fixed by trial number in every cat"}
                           if fixed_trial else
                           {**same_test("d_order"),
                            "mean_trial_gap_high_minus_low": {"F": statistics.fmean(tg_f),
                                                              "M": statistics.fmean(tg_m)}}),
        "R6_experience": {"experienced_mean": statistics.fmean(exp_f) if exp_f else None,
                          "naive_mean": statistics.fmean(naive_f) if naive_f else None,
                          "experienced_n": len(exp_f), "naive_n": len(naive_f)},
        "printed_fact_females_faster_to_high": {"females_with_lower_raw_mean_for_high":
                                                sum(x is not None and x > 0 for x in raw_f),
                                                "of": len(raw_f), "paper": "8 of 8"},
    }
    return {
        "primary": primary,
        "each_sex": each_sex,
        "callers": {**caller_check(trials, coded, info, sheets),
                    "gee_female_mean": {"low": statistics.fmean(r for t, r in zip(trials, coded)
                                                                if t["sex"] == "F" and not t["high"]),
                                        "high": statistics.fmean(r for t, r in zip(trials, coded)
                                                                 if t["sex"] == "F" and t["high"])}},
        "robustness": robustness,
        "per_cat": [{"cat": labels[c], **{k: cats[c][k] for k in
                     ("experienced", "d", "d_median", "share_gap", "responders_gap", "d_order")}}
                    for c in ids],
        "reference": {"published_sex_by_arousal_W": 11.81, "published_p": "< 0.001",
                      "published_female_arousal_W": 22.67, "published_male_arousal_W": 0.0},
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("xlsx")
    parser.add_argument("--describe", action="store_true", help="structure and coding only, no scores")
    parser.add_argument("--out")
    args = parser.parse_args(argv)
    raw = Path(args.xlsx).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise SystemExit("not the pinned file")
    sheets = read_xlsx(args.xlsx)
    trials, info = load_trials(sheets)
    coded, counts = code_latency([t["raw"] for t in trials])
    notes = check_design(trials)
    oriented = counts["oriented_inside_window"]
    if not 40 <= oriented <= 120:
        notes.append(f"{oriented} orientations inside 1 s, outside the expected 40 to 120")
    design = {"sheets": list(sheets), **info, "rows": len(trials), "coding": counts,
              "notes": notes, "sha256": SHA256}
    if args.describe:
        print(json.dumps(design, indent=1))
        return design
    result = {"design": design, **score(trials, coded, info, sheets)}
    text = json.dumps(result, indent=1)
    if args.out:
        Path(args.out).write_text(text + "\n")
    print(text)
    return result


if __name__ == "__main__":
    sys.exit(main() and None)
