"""Count all of the project's scored tests and ask which findings still pass (standard library only).

    python -m experiments.findings_multiplicity TESTS.csv PARTS.csv [--out RESULT.json]

Plan: research/runs/2026-12-23-findings-multiplicity-audit.md. The tables hold statistics already public in the run
records: one row per scored test, and one row per comparison that its frozen rule required.
"""

import argparse
import csv
import json
import math
from collections import Counter, defaultdict

LEVEL = 0.05


def number(text):
    text = (text or "").strip()
    return float(text) if text else None


def interval_p(estimate, null, low, high):
    """Two-sided normal p from a 95% interval."""
    z = abs(estimate - null) / ((high - low) / 3.92)
    return math.erfc(z / math.sqrt(2))


def part_p(part, prefer_interval=False):
    """(p, how it was obtained). One-sided values, and values whose side is not stated, are doubled."""
    p = number(part["p_reported"])
    values = [number(part[k]) for k in ("estimate", "null", "lo", "hi")]
    if p is not None and not (prefer_interval and None not in values):
        return (p if part["sides"].strip() == "2" else min(1.0, 2 * p)), "reported"
    if part.get("wrong_side", "").strip() == "1":  # amendment 1: the result points away from "supported"
        return 1.0, "wrong side of the bar"
    return (None, "none") if None in values else (interval_p(*values), "approximate")


def adjust(ps):
    """Benjamini-Hochberg and Holm adjusted p-values, in the input order."""
    n, order = len(ps), sorted(range(len(ps)), key=ps.__getitem__)
    bh, holm, running = [0.0] * n, [0.0] * n, 1.0
    for rank in range(n, 0, -1):
        running = min(running, ps[order[rank - 1]] * n / rank)
        bh[order[rank - 1]] = running
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (n - rank) * ps[i]))
        holm[i] = running
    return bh, holm


def family(tests, parts, prefer_interval=False, wanted=("1",)):
    """Family members with the largest p among their required parts; p = 1 if any part has no usable number."""
    required = defaultdict(list)
    for part in parts:
        required[part["pr"], part["tag"]].append(part)
    members = []
    for t in tests:
        if t["in_family"].strip() not in wanted:
            continue
        found = [part_p(p, prefer_interval) for p in required[t["pr"], t["tag"]]]
        usable = bool(found) and all(p is not None for p, _ in found)
        p, how = max(found) if usable else (1.0, "missing, set to 1")
        members.append({"pr": t["pr"], "tag": t["tag"], "verdict": t["verdict"], "index_entry": t["index_entry"].strip() == "1",
                        "sources": t["source_ids"], "new_animals_pr": t["new_animals_pr"], "p": p, "p_from": how})
    return members


def score(members):
    for m, bh, holm in zip(members, *adjust([m["p"] for m in members])):
        m["bh"], m["holm"] = bh, holm
    return members


def summary(members):
    index = [m for m in members if m["index_entry"]]
    supported = [m for m in members if m["verdict"] == "supported"]
    name = lambda m: f"#{m['pr']}{m['tag']}"  # noqa: E731
    return {
        "family": len(members),
        "verdicts": dict(Counter(m["verdict"] for m in members)),
        "index_entries": {name(m): {k: m[k] for k in ("p", "p_from", "bh", "holm")} for m in index},
        "index_entries_not_kept_bh": [name(m) for m in index if m["bh"] > LEVEL],
        "supported": len(supported),
        "supported_kept_bh": sum(m["bh"] <= LEVEL for m in supported),
        "supported_kept_holm": sum(m["holm"] <= LEVEL for m in supported),
        "supported_p": {"0.01 or less": sum(m["p"] <= 0.01 for m in supported),
                        "0.01 to 0.05": sum(0.01 < m["p"] <= 0.05 for m in supported),
                        "above 0.05": sum(m["p"] > 0.05 for m in supported)},
        "supported_scored_on_new_animals": [name(m) for m in supported if m["new_animals_pr"].strip() not in ("", "none")],
        "missing_p": [name(m) for m in members if m["p_from"].startswith("missing")],
    }


def audit(tests, parts):
    members = score(family(tests, parts))
    both = []
    for part in parts:
        values = [number(part[k]) for k in ("estimate", "null", "lo", "hi")]
        if number(part["p_reported"]) is not None and None not in values:
            both.append({"test": f"#{part['pr']}{part['tag']}", "part": part["part"], "reported": part_p(part)[0],
                         "approximate": interval_p(*values)})
    return {
        "level": LEVEL,
        "verdict": "supported" if not summary(members)["index_entries_not_kept_bh"] else "contradicted for the entries named",
        "primary": summary(members),
        "without_missing": summary(score([dict(m) for m in members if not m["p_from"].startswith("missing")])),
        "without_p_of_1": summary(score([dict(m) for m in members if m["p"] < 1])),
        "intervals_before_reported_p": summary(score(family(tests, parts, prefer_interval=True))),
        "with_finished_drafts": summary(score(family(tests, parts, wanted=("1", "draft")))),
        "scored_tests_per_source": dict(Counter(s.strip() for m in members for s in m["sources"].split(";") if s.strip()).most_common()),
        "approximation_check": {"parts_with_both": len(both),
                                "same_side_of_0.05": sum((b["reported"] <= LEVEL) == (b["approximate"] <= LEVEL) for b in both),
                                "parts": both},
        "members": members,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("tests")
    ap.add_argument("parts")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    tables = []
    for path in (a.tests, a.parts):
        with open(path, newline="", encoding="utf-8") as f:
            tables.append(list(csv.DictReader(f)))
    text = json.dumps(audit(*tables), indent=1)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
