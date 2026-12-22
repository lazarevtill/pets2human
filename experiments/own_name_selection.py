"""T-75: does cats' rebound to their own name survive including cats that did not habituate?
Frozen plan: research/runs/2026-12-22-ext-own-name-selection.md

    python -I experiments/own_name_selection.py XLSX PDF

XLSX and PDF are supplementary files 2 and 1 of 10.1038/s41598-019-40616-4 (Saito and
coauthors 2019, CC BY 4.0), kept outside Git. The PDF only supplies owner IDs for the
homes check. Needs scipy and pypdf (experiments/own_name_selection_requirements.txt); the
rest is standard library. The printed JSON is aggregate only: no cat or owner IDs.
"""

import argparse
import hashlib
import json
import math
import random
import re
import statistics
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

SEED, RUNS, BOOT, FLIPS, GRID = 20261222, 10_000, 10_000, 1_000_000, 2520
SHA256 = {"xlsx": "18c94ec3ab4263ea1b8e96f331c25c344bcd81b1e8c2b303391c70ee096d04ee",
          "pdf": "41dcc8c57e0358327105504ac82ed6dc5441f9f8f981b87ce81098008b9ffb13"}
SHEETS = {1: "Expt1", 2: "Expt2", 3: "Expt3", 4: "Expt4"}
TABLE_PAGE = {1: 3, 2: 4, 3: 5, 4: 6}  # supplementary Tables S2-S5
NAME = "Test Cat's Name"
ENV = {"Ordinay household": "home", "Ordinary household": "home", "Cat café": "cafe"}
NULLS = ("plateau", "continued_decline", "exchangeable")
# Printed in the article: cats, habituated, habituated that rose, paired t (noun 4 minus name).
PRINTED = {"exp1": (16, 11, 9, -3.34), "exp4": (33, 20, 13, -2.10), "exp3": (29, 21, 13, -2.46),
           "exp2_home": (24, 6, 6, None), "exp2_cafe": (10, 9, 3, None)}
X = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
SEX = ("Male", "Female")


def read_xlsx(path):
    """{sheet name: [row as {column letter: value}]} with the standard library only."""
    z = zipfile.ZipFile(path)
    strings = ["".join(t.text or "" for t in si.iter(X + "t"))
               for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    sheets = {}
    for sheet in ET.fromstring(z.read("xl/workbook.xml")).iter(X + "sheet"):
        rows = []
        target = rels[sheet.get(REL)].lstrip("/").removeprefix("xl/")
        for r in ET.fromstring(z.read("xl/" + target)).iter(X + "row"):
            row = {}
            for c in r.iter(X + "c"):
                v = c.find(X + "v")
                if v is not None:
                    col = re.match(r"[A-Z]+", c.get("r")).group()
                    row[col] = strings[int(v.text)] if c.get("t") == "s" else (
                        v.text if c.get("t") else float(v.text))
            rows.append(row)
        sheets[sheet.get("name")] = rows
    return sheets


def cats_from_sheet(rows):
    """One record per cat, in table order: y[0..3] the words in order, y[4] the own name.
    A clip's score is the mean of its raters, as in the paper. IDs match ignoring case."""
    top = {v: k for k, v in rows[0].items() if isinstance(v, str)}
    sub = next(r for r in rows[:3] if "Average" in r.values())
    raters = [k for k, v in sub.items() if isinstance(v, str) and v.startswith("Rater")]
    average = next(k for k, v in sub.items() if v == "Average")
    cats = {}
    for row in rows:
        cid, stim = row.get(top["Cat ID"]), row.get(top["Stimuli"])
        if not isinstance(cid, str) or not isinstance(row.get(average), float):
            continue
        y = sum(row[c] for c in raters) / len(raters)
        if abs(y - row[average]) > 1e-9:
            raise ValueError("a printed average differs from its raters' mean")
        pos = 4 if stim == NAME else int(re.fullmatch(r"(?:Noun|Name) ([1-4])", stim).group(1)) - 1
        cat = cats.setdefault(cid.strip().casefold(), {"id": cid.strip().casefold(), "y": [None] * 5,
                                                      "env": ENV.get(row.get(top.get("Housing Environment")))})
        if cat["y"][pos] is not None:
            raise ValueError("two clips for one cat and word")
        cat["y"][pos] = y
    return list(cats.values()), len(raters)


def load(xlsx, verify=True):
    raw = Path(xlsx).read_bytes()
    if verify and hashlib.sha256(raw).hexdigest() != SHA256["xlsx"]:
        raise ValueError("XLSX is not the pinned file")
    sheets = read_xlsx(xlsx)
    return {exp: cats_from_sheet(sheets[name]) for exp, name in SHEETS.items()}


def table_rows(pdf, verify=True):
    """Token rows of Tables S2-S5: cat ID first, owner ID second to last, owner gender last."""
    from pypdf import PdfReader
    if verify and hashlib.sha256(Path(pdf).read_bytes()).hexdigest() != SHA256["pdf"]:
        raise ValueError("PDF is not the pinned file")
    reader = PdfReader(pdf)
    out = {}
    for exp, page in TABLE_PAGE.items():
        lines = [l.split() for l in (reader.pages[page - 1].extract_text() or "").splitlines()]
        out[exp] = [t for t in lines if len(t) >= 6 and t[-1] in SEX and (t[1] in SEX or t[2] in SEX)]
    return out


def pair_owners(rows, ids):
    """Owner ID per cat. Rows and cats are paired by position; every row whose cat ID
    appears in the data table must sit at that cat's position, else the pairing stops."""
    if len(rows) != len(ids):
        raise ValueError("table and data differ in cat count")
    known = set(ids)
    for tokens, cid in zip(rows, ids):
        if tokens[0].casefold() in known and tokens[0].casefold() != cid:
            raise ValueError("table order differs from data order")
    return [tokens[-2] for tokens in rows]


def signflip_p(d):
    """Two-sided sign-flip p for the mean. Exact by counting subset sums when every |d|
    lies on a grid of 1/2520 (means of up to ten raters' integer scores); else random flips."""
    scaled = [abs(x) * GRID for x in d]
    if all(abs(v - round(v)) < 1e-6 for v in scaled):
        g = math.gcd(*(round(v) for v in scaled)) or 1  # same counts on a coarser grid
        k = [round(v) // g for v in scaled]
        total, obs = sum(k), abs(sum(round(x * GRID) for x in d)) // g
        ways = [1] + [0] * total
        for v in k:
            if v:
                for s in range(total, v - 1, -1):
                    ways[s] += ways[s - v]
        hit = sum(w for t, w in enumerate(ways) if abs(2 * t - total) >= obs)
        return hit / sum(ways), "exact"
    rng, obs = random.Random(SEED), abs(sum(d)) - 1e-12
    hit = sum(abs(sum(x if rng.random() < 0.5 else -x for x in d)) >= obs for _ in range(FLIPS))
    return (1 + hit) / (1 + FLIPS), f"{FLIPS} random flips"


def quantiles(values):
    q = statistics.quantiles(values, n=40, method="inclusive")
    return [q[0], q[-1]]


def boot_ci(d):
    rng = random.Random(SEED)
    return quantiles([sum(rng.choice(d) for _ in d) / len(d) for _ in range(BOOT)])


def paired_t(d):
    """t and two-sided p for mean d = 0; None when undefined. Positive t = rebound."""
    if len(d) < 2 or statistics.stdev(d) == 0:
        return None, None
    from scipy.stats import t as student
    t = statistics.fmean(d) / (statistics.stdev(d) / math.sqrt(len(d)))
    return t, 2 * student.sf(abs(t), len(d) - 1)


def test(d, interval=True):
    if not d:
        return {"n": 0}
    p, method = signflip_p(d)
    t, p_t = paired_t(d)
    out = {"n": len(d), "mean": statistics.fmean(d), "p_signflip": p, "p_method": method,
           "rose": sum(x > 0 for x in d), "fell": sum(x < 0 for x in d), "tied": sum(x == 0 for x in d),
           "paired_t": t, "p_paired_t": p_t}
    if interval:
        out["ci95_bootstrap"] = boot_ci(d)
    return out


def fit(cats):
    """Trial means of words 1-4, and cat and noise SDs by a one-way random-effects
    analysis of the residuals (method of moments). Own-name scores are not used."""
    n = len(cats)
    m = [statistics.fmean(c["y"][t] for c in cats) for t in range(4)]
    res = [[c["y"][t] - m[t] for t in range(4)] for c in cats]
    means = [statistics.fmean(r) for r in res]
    between = 4 * sum(v * v for v in means) / (n - 1)
    within = sum((x - mu) ** 2 for r, mu in zip(res, means) for x in r) / (n * 3)
    return m, math.sqrt(max(0.0, (between - within) / 4)), math.sqrt(within)


def summarise(scores, crit):
    """What the paper's rule would report for one simulated study."""
    hab = [y[4] - y[3] for y in scores if y[3] < y[0]]
    alld = [y[4] - y[3] for y in scores]
    t_hab, t_all = paired_t_fast(hab), paired_t_fast(alld)
    return (len(hab), statistics.fmean(hab) if hab else None,
            t_hab is not None and t_hab > 0 and t_hab >= crit.get(len(hab) - 1, math.inf),
            t_all is not None and t_all > 0 and t_all >= crit.get(len(alld) - 1, math.inf))


def paired_t_fast(d):
    if len(d) < 2:
        return None
    sd = statistics.stdev(d)
    return None if sd == 0 else statistics.fmean(d) / (sd / math.sqrt(len(d)))


def simulate(cats, null, runs=RUNS):
    """Studies in which the own name is one more word, analysed with the paper's rule."""
    from scipy.stats import t as student
    rng, n = random.Random(SEED), len(cats)
    crit = {df: student.ppf(0.975, df) for df in range(1, n)}
    if null != "exchangeable":
        m, sd_cat, sd_noise = fit(cats)
        m5 = m[3] if null == "plateau" else m[3] + (m[3] - m[0]) / 3
        mu = m + [m5]
    out = []
    for _ in range(runs):
        if null == "exchangeable":
            scores = [rng.sample(c["y"], 5) for c in cats]
        else:
            scores = []
            for _ in range(n):
                u = rng.gauss(0, sd_cat)
                scores.append([min(3.0, max(0.0, mu[t] + u + rng.gauss(0, sd_noise))) for t in range(5)])
        out.append(summarise(scores, crit))
    return out


def null_summary(runs, observed):
    rebounds = [r[1] for r in runs if r[1] is not None]
    return {"runs": len(runs), "runs_without_habituated_cats": len(runs) - len(rebounds),
            "runs_with_under_two_habituated": sum(r[0] < 2 for r in runs),
            "habituated_mean": statistics.fmean(r[0] for r in runs),
            "expected_rebound": statistics.fmean(rebounds), "range95": quantiles(rebounds),
            "share_at_or_above_observed": (1 + sum(v >= observed for v in rebounds)) / (1 + len(rebounds)),
            "share_published_analysis_reports_rebound": sum(r[2] for r in runs) / len(runs),
            "share_all_cat_paired_t_reports_rebound": sum(r[3] for r in runs) / len(runs)}


def verdict(primary, observed, null_hi, reproduced):
    if not reproduced:
        return "inconclusive: published numbers not reproduced"
    if primary["mean"] < 0 and primary["p_signflip"] <= 0.05:
        return "contradicted: own name below noun 4 with every cat"
    if primary["mean"] > 0 and primary["p_signflip"] <= 0.05 and observed > null_hi:
        return "supported within scope"
    return "falsifier met: the rebound depends on the habituation exclusion"


def analyse(cats, owners, printed):
    ok = lambda c: None not in (c["y"][0], c["y"][3], c["y"][4])
    eligible = [c for c in cats if ok(c)]
    complete = [c for c in cats if None not in c["y"]]
    d = [c["y"][4] - c["y"][3] for c in eligible]
    hab = [c["y"][4] - c["y"][3] for c in eligible if c["y"][3] < c["y"][0]]
    rest = [c["y"][4] - c["y"][3] for c in eligible if not c["y"][3] < c["y"][0]]
    out = {"cats": len(cats), "eligible": len(eligible), "complete": len(complete),
           "all_cats": test(d), "habituated_only": test(hab), "not_habituated": test(rest)}
    homes = {}
    for c, owner in zip(cats, owners):
        if ok(c):
            homes.setdefault(owner, []).append(c["y"][4] - c["y"][3])
    out["homes_as_unit"] = dict(test([statistics.fmean(v) for v in homes.values()], interval=False),
                                cats_per_home=sorted((len(v) for v in homes.values()), reverse=True))
    loo = [signflip_p(d[:i] + d[i + 1:])[0] for i in range(len(d))]
    out["leave_one_cat_out_p"] = [min(loo), max(loo)]
    observed = out["habituated_only"]["mean"]
    out["nulls"] = {null: null_summary(simulate(complete, null), observed) for null in NULLS}
    n_cats, n_hab, n_rose, t_printed = printed
    t_ours = out["habituated_only"]["paired_t"]
    out["reproduction"] = {"printed": {"cats": n_cats, "habituated": n_hab, "rose": n_rose, "t": t_printed},
                           "cats": len(cats) == n_cats, "habituated": len(hab) == n_hab,
                           "rose": out["habituated_only"]["rose"] == n_rose,
                           "t_within_0.01": None if t_printed is None else abs(-t_ours - t_printed) <= 0.01}
    reproduced = all(v is not False for k, v in out["reproduction"].items() if k != "printed")
    out["verdict_rule"] = verdict(out["all_cats"], observed, out["nulls"]["plateau"]["range95"][1], reproduced)
    return out


def groups(data, owners):
    """The primary group, the secondary group and the descriptive groups of the plan."""
    split = lambda exp, env: [(c, o) for c, o in zip(data[exp][0], owners[exp]) if c["env"] == env]
    out = {"exp1": list(zip(data[1][0], owners[1])), "exp4": list(zip(data[4][0], owners[4])),
           "exp3": list(zip(data[3][0], owners[3])), "exp2_home": split(2, "home"), "exp2_cafe": split(2, "cafe")}
    return {k: ([c for c, _ in v], [o for _, o in v]) for k, v in out.items()}


def run(xlsx, pdf):
    data = load(xlsx)
    rows = table_rows(pdf)
    owners = {exp: pair_owners(rows[exp], [c["id"] for c in data[exp][0]]) for exp in data}
    result = {"source": "10.1038/s41598-019-40616-4, supplementary files 2 (XLSX) and 1 (PDF)",
              "sha256": SHA256, "seed": SEED, "runs": RUNS, "bootstrap": BOOT,
              "raters": {f"exp{e}": data[e][1] for e in data},
              "role": {"exp1": "primary", "exp4": "secondary", "exp3": "descriptive",
                       "exp2_home": "descriptive", "exp2_cafe": "descriptive"},
              "sign": "d = own name minus noun 4; positive is a rebound. The paper prints t for noun 4 minus name."}
    for name, (cats, own) in groups(data, owners).items():
        result[name] = analyse(cats, own, PRINTED[name])
    result["verdict"] = result["exp1"]["verdict_rule"]
    return result


def show(x):
    print(json.dumps(json.loads(json.dumps(x), parse_float=lambda v: float(f"{float(v):.4g}")),
                     indent=1, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("xlsx")
    parser.add_argument("pdf")
    args = parser.parse_args()
    show(run(args.xlsx, args.pdf))
