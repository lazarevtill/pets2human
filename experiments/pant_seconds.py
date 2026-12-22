"""D01 annotation audit. Run python -m experiments.pant_seconds DIR with S02 files 04 and 05.

See research/runs/2026-12-22-d01-pant-seconds.md for the frozen targets and rivals.
All names and dates stay local. Each bit of a mask denotes one complete second.
"""
import csv
import hashlib
import io
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

US = 1_000_000
TASKS = "MAFSER"
RIVALS = "LPDVY"
DIGESTS = {"04": "01ba1940480263c3ebf11c692e59e68cbfa63c7b0f5469a0e616e51b7067cdb5",
           "05": "20cab75f0109f846555cb395f4b485fba70c33d3c006b492fc3dbdea8888546e"}


def micros(value):
    return round(float(value.strip().replace(",", ".")) * US)


def annotations(archive, layer, stems):
    if layer == "FirstLayer":
        start, end, label, pant, suffix = "Begin Time (s)", "End Time (s)", "Annotation", "E", ".txt"
    else:
        start, end, label, pant, suffix = "tmin", "tmax", "text", "Pant", ".Table"
    tables = {}
    for name in archive.namelist():
        path = Path(name)
        if "__MACOSX" in path.parts or path.parent.name != layer or path.suffix != suffix:
            continue
        stem = path.name.split(".")[0]
        if stem not in stems or stem in tables:
            raise ValueError("unexpected or duplicate session table")
        last, events = 0, []
        text = archive.read(name).decode("utf-8-sig")
        for row in csv.DictReader(io.StringIO(text), delimiter="\t"):
            a, b = micros(row[start]), micros(row[end])
            if not 0 <= a < b:
                raise ValueError("invalid annotation interval")
            last = max(last, b)
            if row[label].strip() == pant:
                events.append((a, b))
        tables[stem] = last, events
    if tables.keys() != stems:
        raise ValueError("missing session table")
    return tables


def load(root):
    data = {k: (root / k).read_bytes() for k in DIGESTS}
    if any(hashlib.sha256(data[k]).hexdigest() != v for k, v in DIGESTS.items()):
        raise ValueError("expected S02 files 04 and 05 from Zenodo 23806945")
    rows = list(csv.DictReader(io.StringIO(data["05"].decode("utf-8-sig")), delimiter=";"))
    stems = [Path(row["Audio_file"]).stem for row in rows]
    if len(set(stems)) != 30 or len(rows) != 30:
        raise ValueError("expected 30 unique sessions")
    with ZipFile(io.BytesIO(data["04"])) as archive:
        first, second = (annotations(archive, layer, set(stems)) for layer in ("FirstLayer", "SecondLayer"))
    days = sorted({row["Recording_date"] for row in rows})
    if len(days) != 11:
        raise ValueError("unexpected date count")
    random.Random(20261221).shuffle(days)
    dogs = {}
    for stem, row in zip(stems, rows):
        day = row["Recording_date"]
        recorded, sessions = dogs.setdefault(row["ID_dog"], (day, []))
        if recorded != day:
            raise ValueError("dog crosses recording dates")
        end_a, a = first[stem]
        end_b, b = second[stem]
        length = micros(row["Total_duration-s"])
        n = min(length, end_a, end_b) // US
        if n < 1:
            raise ValueError("no complete second")
        sessions.append((n, a, b, length // US - n))
    cohorts = {}
    for name, dates, count, size in (("explored", days[:4], 5, 8), ("primary", days[4:], 12, 22)):
        part = [(day, sessions) for day, sessions in dogs.values() if day in dates]
        if len(part) != count or sum(len(ss) for _, ss in part) != size:
            raise ValueError("unexpected cohort")
        cohorts[name] = dates, part
    return cohorts


def masks(events, n):
    """Merge coverage, retaining the original boundaries for starts, ends and restarts."""
    duration = [0] * n
    last = starts = ends = restarts = 0
    for a, b in sorted(events):
        if a >= n * US:
            break
        starts |= 1 << (a // US)
        if a - last >= US:
            restarts |= 1 << (a // US)
        if b <= n * US:
            ends |= 1 << ((b - 1) // US)
        # Only the previously uncovered suffix can add time to the union.
        left, right = max(a, last), min(b, n * US)
        while left < right:
            k = left // US
            stop = min(right, (k + 1) * US)
            duration[k] += stop - left
            left = stop
        last = max(last, b)

    def covered(minimum):
        return sum(1 << i for i, value in enumerate(duration) if value >= minimum)

    return dict(M=covered(US // 2), A=covered(1), F=covered(US), S=starts, E=ends, R=restarts)


def counts(x, y, n):
    """Exact positive margins and overlaps. L and P are permutation expectations."""
    first, reviewed = x.bit_count(), y.bit_count()
    local = 0
    for start in range(0, n, 10):
        width = min(n - start, 10)
        block = ((1 << width) - 1) << start
        local += (x & block).bit_count() * (y & block).bit_count() / width
    delayed = (x << 1) | (x >> (n - 1))
    reverse = int(format(x, f"0{n}b")[::-1], 2)
    return Counter(n=n, first=first, reviewed=reviewed, tp=(x & y).bit_count(),
                   L=local, P=first * reviewed / n, D=(delayed & y).bit_count(),
                   V=(reverse & y).bit_count(), Y=reviewed)


def f1(row, rule):
    proposed = row["n"] if rule == "Y" else row["first"]
    return 2 * row[rule] / (proposed + row["reviewed"])


def confusion(row):
    return dict(tp=row["tp"], fp=row["first"] - row["tp"], fn=row["reviewed"] - row["tp"],
                tn=row["n"] - row["first"] - row["reviewed"] + row["tp"])


def samples(dates, draws):
    rng = random.Random(20261222)
    return [tuple(rng.choice(dates) for _ in dates) for _ in range(draws)]


def estimate(values, dates, resamples):
    """Each value is (date, dog score). A repeated date contributes all its dogs again."""
    grouped = {d: [v for day, v in values if day == d] for d in dates}
    totals = {d: (sum(v), len(v)) for d, v in grouped.items()}

    def avg(selected):
        total = size = 0
        for d in selected:
            t, n = totals[d]
            total += t
            size += n
        return total / size if size else None

    boot = sorted(x for sample in resamples if (x := avg(sample)) is not None)
    omitted = [avg(d for d in dates if d != drop) for drop in dates]
    limits = [boot[math.floor(q * (len(boot) - 1))] for q in (.025, .975)] if boot else None
    return {"mean": avg(dates), "ci95": limits, "draws": len(boot),
            "omit_date": [min(omitted), max(omitted)] if None not in omitted else None}


def verdict(majority):
    if majority["dogs"] != 12:
        return "inconclusive"
    aligned, lift = majority["aligned"], majority["controls"]["L"]["gain"]
    if any(s[k] is None for s in (aligned, lift) for k in ("ci95", "omit_date")):
        return "inconclusive"
    if all(aligned[k][0] >= 2 / 3 and lift[k][0] > .10 for k in ("ci95", "omit_date")):
        return "supported within scope"
    if (all(aligned[k][1] < 2 / 3 for k in ("ci95", "omit_date")) or
            all(lift[k][1] <= .10 for k in ("ci95", "omit_date"))):
        return "contradicted within scope"
    return "inconclusive"


def compare(rows, dates, resamples):
    valid = [(d, r) for d, r in rows if r["first"] + r["reviewed"]]
    pooled = Counter()
    for _, row in valid:
        pooled.update(row)
    aligned = estimate([(d, f1(r, "tp")) for d, r in valid], dates, resamples)
    controls = {}
    for rule in RIVALS:
        gain = estimate([(d, f1(r, "tp") - f1(r, rule)) for d, r in valid], dates, resamples)
        controls[rule] = {"f1": sum(f1(r, rule) for _, r in valid) / len(valid) if valid else None,
                          "shared": pooled[rule], "gain": gain}
    return {"dogs": len(valid), "seconds": pooled["n"], "confusion": confusion(pooled),
            "aligned": aligned, "controls": controls}


def audit(dates, dogs, draws=10_000):
    rows = {k: [] for k in TASKS}
    clipped = sessions_count = 0
    for day, sessions in dogs:
        dog = {k: Counter() for k in TASKS}
        for n, a, b, lost in sessions:
            sessions_count += 1
            clipped += lost
            x, y = masks(a, n), masks(b, n)
            for k in TASKS:
                dog[k].update(counts(x[k], y[k], n))
        for k in TASKS:
            rows[k].append((day, dog[k]))
    resamples = samples(dates, draws)
    results = {k: compare(rows[k], dates, resamples) for k in TASKS}
    # Sort published counts by size, without exposing day, file, cohort ordering or identity.
    longest = max(range(len(dogs)), key=lambda i: rows["M"][i][1]["n"])
    primary = []
    for i, (_, row) in enumerate(rows["M"]):
        if row["first"] + row["reviewed"]:
            primary.append({"seconds": row["n"], **confusion(row), "aligned": f1(row, "tp"),
                            "local": f1(row, "L"), "always": f1(row, "Y"), "largest": i == longest})
    rest = [r for r in primary if not r["largest"]]
    omit = {"aligned": sum(r["aligned"] for r in rest) / len(rest),
            "gain": sum(r["aligned"] - r["local"] for r in rest) / len(rest)} if rest else None
    return {"dates": len(dates), "dogs": len(dogs), "sessions": sessions_count,
            "seconds": sum(r["n"] for _, r in rows["M"]), "full_seconds_trimmed": clipped,
            "targets": results, "M_by_dog": sorted(primary, key=lambda r: -r["seconds"]), "omit_longest": omit}


def rounded(value):
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, list):
        return list(map(rounded, value))
    return round(value, 8) if isinstance(value, float) else value


def run(root):
    result = {name: audit(*part) for name, part in load(root).items()}
    result["primary_verdict"] = verdict(result["primary"]["targets"]["M"])
    return rounded(result)


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), indent=2, allow_nan=False))
