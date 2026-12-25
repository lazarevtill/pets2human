"""T-108 continued: which results scored since #108 survive counting all of the project's tests? (standard library)

    python -m experiments.findings_multiplicity_update NEW.csv OLD.csv

NEW.csv has one row per comparison that a frozen rule required for "supported"; OLD.csv has the p-value of each test
that T-108 (#108) counted. Statistics already public in the run records; no data are read.
"""
# shortcut: interval_p and adjust repeat experiments/findings_multiplicity.py of #108; import them once #108 is merged
import csv
import json
import math
import re
import sys
from collections import Counter, defaultdict

LEVEL = 0.05


def number(text):
    text = (text or "").strip()
    return float(text) if text else None


def check(new_rows, old_rows):
    """Stop on impossible numbers, unknown words, repeated rows, or a pull request that is in both lists."""
    def need(ok, row, why):
        if not ok:
            raise SystemExit(f"{why}: {row}")
    seen, prs = set(), set()
    for r in new_rows:
        key = r["pr"], r["tag"], r["what"]
        need(key not in seen, r, "repeated row")
        seen.add(key)
        prs.add(r["pr"].strip())
        need(r["status"] in ("in", "held", "out"), r, "unknown status")
        need(r["verdict"] in ("supported", "contradicted", "inconclusive") or r["status"] == "out", r, "unknown verdict")
        v = {k: number(r[k]) for k in ("p_reported", "estimate", "null", "lo", "hi", "units", "target")}
        need(all(x is None or math.isfinite(x) for x in v.values()), r, "not a finite number")
        need(v["p_reported"] is None or 0 <= v["p_reported"] <= 1, r, "p outside 0 to 1")
        need((v["lo"] is None) == (v["hi"] is None) and (v["lo"] is None or v["lo"] < v["hi"]), r, "interval without width")
        need(all(v[k] is None or v[k] > 0 for k in ("units", "target")), r, "units and target must be above zero")
    names = [r["test"] for r in old_rows]
    need(len(names) == len(set(names)), names, "repeated earlier test")
    for r in old_rows:
        need(0 <= float(r["p"]) <= 1, r, "p outside 0 to 1")
        need(re.match(r"#(\d+)", r["test"]).group(1) not in prs, r, "in both lists")


def interval_p(estimate, null, low, high):
    """Two-sided normal p from a 95% interval."""
    return math.erfc(abs(estimate - null) / ((high - low) / 3.92) / math.sqrt(2))


def adjust(ps):
    """Benjamini-Hochberg, Holm and Benjamini-Yekutieli adjusted p-values, in the input order. The last holds under any
    dependence between the tests."""
    n, order = len(ps), sorted(range(len(ps)), key=ps.__getitem__)
    bh, holm, running = [0.0] * n, [0.0] * n, 1.0
    for rank in range(n, 0, -1):
        running = min(running, ps[order[rank - 1]] * n / rank)
        bh[order[rank - 1]] = running
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (n - rank) * ps[i]))
        holm[i] = running
    harmonic = sum(1 / k for k in range(1, n + 1))
    return bh, holm, [min(1.0, p * harmonic) for p in bh]


def part_p(r, prefer_interval=False):
    """T-108's order: 1 on the wrong side of the bar, else the reported p (one-sided doubled), else the interval."""
    values = [number(r[k]) for k in ("estimate", "null", "lo", "hi")]
    if r["wrong_side"].strip() == "1":
        return 1.0
    p = number(r["p_reported"])
    if p is not None and not (prefer_interval and None not in values):
        return p if r["sides"].strip() == "2" else min(1.0, 2 * p)
    return 1.0 if None in values else interval_p(*values)


def tests(rows, prefer_interval=False, held=False):
    """One entry per test: the largest p of the comparisons it required. Held tests only on request."""
    parts = defaultdict(list)
    for r in rows:
        if r["status"] == "in" or held and r["status"] == "held":
            parts[r["pr"], r["tag"]].append(r)
    return [{"test": f"#{pr}{tag}", "verdict": rs[0]["verdict"], "p": max(part_p(r, prefer_interval) for r in rs)}
            for (pr, tag), rs in parts.items()]


def judge(new, old):
    members = [dict(t, new=True) for t in new] + [dict(t, new=False) for t in old]
    for m, bh, holm, by in zip(members, *adjust([m["p"] for m in members])):
        m["bh"], m["holm"], m["by"] = bh, holm, by
    fresh = [m for m in members if m["new"]]
    kept = [m for m in fresh if m["verdict"] == "supported"]
    return {"family": len(members), "new_tests": len(fresh), "verdicts_new": dict(Counter(m["verdict"] for m in fresh)),
            "supported_new": {m["test"]: {k: round(m[k], 5) for k in ("p", "bh", "by", "holm")} for m in kept},
            "lost_bh": [m["test"] for m in kept if m["bh"] > LEVEL], "lost_by": [m["test"] for m in kept if m["by"] > LEVEL],
            "lost_holm": [m["test"] for m in kept if m["holm"] > LEVEL],
            "old_supported_lost_bh": sorted(m["test"] for m in members if not m["new"] and m["verdict"] == "supported" and m["bh"] > LEVEL)}


def units_needed(r):
    """Rough: units for 80% power at the difference `target` that the plan named, if the spread that the interval shows
    is right and shrinks with the root of the units."""
    values = [number(r[k]) for k in ("units", "target", "lo", "hi")]
    if None in values or not values[1]:
        return None
    units, target, lo, hi = values
    return math.ceil(units * ((1.959964 + 0.841621) * (hi - lo) / 3.92 / target) ** 2)


def audit(new_rows, old_rows):
    check(new_rows, old_rows)
    old = [{"test": r["test"], "verdict": r["verdict"], "p": float(r["p"])} for r in old_rows]
    out = {"all_tests": judge(tests(new_rows), old), "only_new_tests": judge(tests(new_rows), []),
           "all_tests_intervals_first": judge(tests(new_rows, prefer_interval=True), old),
           "all_tests_with_held": judge(tests(new_rows, held=True), old)}
    out["verdict"] = "all new supported results are kept" if not out["all_tests"]["lost_bh"] else "not kept: " + ", ".join(out["all_tests"]["lost_bh"])
    name = lambda r: f"#{r['pr']}{r['tag']}"
    wrong = {name(r) for r in new_rows if r["wrong_side"].strip() == "1"}  # their p is 1, whatever the interval
    out["p_from_interval"] = sorted({name(r) for r in new_rows if r["status"] == "in" and not r["p_reported"].strip()} - wrong)
    out["units_needed_rough"] = {f"#{r['pr']}{r['tag']}": {"units_now": int(float(r["units"])), "difference": float(r["target"]), "needed": units_needed(r)}
                           for r in new_rows if r["verdict"] == "inconclusive" and units_needed(r)}
    out["left_out"] = {f"#{r['pr']}{r['tag']}": r["note"] for r in new_rows if r["status"] != "in"}
    return out


if __name__ == "__main__":
    read = lambda path: list(csv.DictReader(open(path, newline="", encoding="utf-8")))
    print(json.dumps(audit(read(sys.argv[1]), read(sys.argv[2])), indent=1))
