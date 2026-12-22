"""Independent reconstruction from D01 plan be0f223, with no shared scoring code.

Run with Python 3.11+ and a private folder containing pinned S02 files 04, 05, 07.
The six letters in targets and five controls follow the plan. Only M versus L
is used for inference. The other 29 comparisons check the point estimates.
"""
import csv
import hashlib
import io
import json
import random
import sys
from collections import Counter
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

SECOND = 1_000_000
SHA256 = {
    "04": "01ba1940480263c3ebf11c692e59e68cbfa63c7b0f5469a0e616e51b7067cdb5",
    "05": "20cab75f0109f846555cb395f4b485fba70c33d3c006b492fc3dbdea8888546e",
    "07": "221f4f8a3450d553a0f439e453766ac852feaa2d3371a6d4fe2edec4fe5472b3",
}


def microseconds(s):
    return round(Decimal(s.strip().replace(",", ".")) * SECOND)


def labels(events, n):
    """Integrate the number of active intervals between all boundaries and second ticks."""
    changes = Counter({i * SECOND: 0 for i in range(n + 1)})
    coverage = [0] * n
    starts, ends, restarts = set(), set(), set()
    last_end = 0
    for start, end in sorted(events):
        if not 0 <= start < end:
            raise ValueError("invalid interval")
        if start >= n * SECOND:
            break
        changes[start] += 1
        changes[end] -= 1
        starts.add(start // SECOND)
        if start - last_end >= SECOND:
            restarts.add(start // SECOND)
        last_end = max(last_end, end)
        if end <= n * SECOND:
            ends.add((end - 1) // SECOND)
    active = previous = 0
    for edge in sorted(changes):
        if edge > n * SECOND:
            break
        if active:
            coverage[previous // SECOND] += edge - previous
        active += changes[edge]
        previous = edge
    return {"S": starts, "E": ends, "R": restarts,
            "M": {i for i, dt in enumerate(coverage) if dt >= SECOND // 2},
            "A": {i for i, dt in enumerate(coverage) if dt},
            "F": {i for i, dt in enumerate(coverage) if dt == SECOND}}


def hits(a, b, n):
    """Positives and intersections. Use exact rational counts for shuffles."""
    left, right = Counter(i // 10 for i in a), Counter(i // 10 for i in b)
    local = sum(Fraction(left[k] * right[k], min(10, n - 10 * k)) for k in left)
    return Counter(n=n, first=len(a), reviewed=len(b), aligned=len(a & b),
                   L=local, P=Fraction(len(a) * len(b), n),
                   D=sum((i + 1) % n in b for i in a),
                   V=sum(n - 1 - i in b for i in a), Y=len(b))


def read_layer(z, filename, reviewed):
    start, end, kind, label = (("tmin", "tmax", "text", "Pant") if reviewed else
                               ("Begin Time (s)", "End Time (s)", "Annotation", "E"))
    rows = list(csv.DictReader(io.StringIO(z.read(filename).decode("utf-8-sig")), delimiter="\t"))
    return max(microseconds(r[end]) for r in rows), [
        (microseconds(r[start]), microseconds(r[end])) for r in rows if r[kind].strip() == label]


def groups(root):
    for name, expected in SHA256.items():
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != expected:
            raise ValueError("unrecognized S02 release")
    with (root / "05").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter=";"))
    dates = sorted({r["Recording_date"] for r in rows})
    random.Random(20261221).shuffle(dates)
    dogs = {}
    for r in rows:
        dog, day = r["ID_dog"], dates.index(r["Recording_date"])
        if dogs.setdefault(dog, day) != day:
            raise ValueError("dog spans dates")
    stems = [Path(r["Audio_file"]).stem for r in rows]
    if (len(rows), len(set(stems)), len(dogs), len(dates)) != (30, 30, 17, 11):
        raise ValueError("unexpected release grouping")
    if sum(day < 4 for day in dogs.values()) != 5 or sum(dogs[r["ID_dog"]] < 4 for r in rows) != 8:
        raise ValueError("unexpected split")
    data = [{dog: {k: Counter() for k in "MAFSER"} for dog in dogs if dogs[dog] == day}
            for day in range(len(dates))]
    with ZipFile(root / "04") as z:
        paths = {}
        for member in z.namelist():
            p = Path(member)
            if p.suffix not in (".txt", ".Table") or member.startswith("__MACOSX"):
                continue
            # The first preflight stopped here. First-layer files have compound suffixes.
            key = (p.name.partition(".")[0], p.parent.name)
            if key in paths:
                raise ValueError("duplicate table")
            paths[key] = member
        if set(paths) != {(s, layer) for s in stems for layer in ("FirstLayer", "SecondLayer")}:
            raise ValueError("tables and metadata do not match")
        for r, stem in zip(rows, stems):
            dog = r["ID_dog"]
            first_end, first = read_layer(z, paths[stem, "FirstLayer"], False)
            review_end, review = read_layer(z, paths[stem, "SecondLayer"], True)
            n = min(first_end, review_end, microseconds(r["Total_duration-s"])) // SECOND
            if n <= 0:
                raise ValueError("no complete second")
            a, b = labels(first, n), labels(review, n)
            for k in a:
                data[dogs[dog]][dog][k].update(hits(a[k], b[k], n))
    return data, list(dogs)


def f1(row, arm):
    margin = row["n" if arm == "Y" else "first"] + row["reviewed"]
    return 2 * Fraction(row[arm], margin)


def compare(days, order):
    all_rows = {dog: values for day in days for dog, values in day.items()}
    largest = max((d for d in order if d in all_rows), key=lambda d: all_rows[d]["M"]["n"])
    report = {"dogs": len(all_rows), "dates": len(days), "targets": {}}
    for k in "MAFSER":
        rows = [v[k] for v in all_rows.values() if v[k]["first"] + v[k]["reviewed"]]
        if not rows:
            report["targets"][k] = None
            continue
        totals = Counter()
        for row in rows:
            totals.update(row)
        avg = {arm: mean(f1(r, arm) for r in rows) for arm in ["aligned", *"LPDVY"]}
        report["targets"][k] = {"dogs": len(rows), "counts": dict(totals), "f1": avg,
                                "lift": {arm: avg["aligned"] - avg[arm] for arm in "LPDVY"}}
    report["M_rows"] = sorted([v["M"][c] for c in ("n", "first", "reviewed", "aligned", "L")]
                              for v in all_rows.values())
    grouped = []
    for day in days:
        pairs = {}
        for dog, v in day.items():
            row = v["M"]
            if row["first"] + row["reviewed"]:
                score = f1(row, "aligned")
                pairs[dog] = (score, score - f1(row, "L"))
        grouped.append(pairs)

    def average(blocks, remove=None):
        pairs = [p for block in blocks for dog, p in block.items() if dog != remove]
        return tuple(map(mean, zip(*pairs)))

    rng = random.Random(20261222)
    draws = [average([rng.choice(grouped) for _ in grouped]) for _ in range(10_000)]
    draws = [p for p in draws if p]
    leaves = [average(grouped[:j] + grouped[j + 1:]) for j in range(len(days))]
    report["M_without_largest"] = average(grouped, largest)
    report["M_draws"] = len(draws)
    report["M_verdict"] = "inconclusive"
    if draws and all(leaves):
        wins, losses = [], []
        for i, name in enumerate(("f1", "lift")):
            values = sorted(p[i] for p in draws)
            low, high = [values[(len(values) - 1) * p // 1000] for p in (25, 975)]
            deletion = [p[i] for p in leaves]
            report["M_" + name] = {"ci": [low, high], "deletion": [min(deletion), max(deletion)]}
            def clears(x):
                return x >= Fraction(2, 3) if name == "f1" else x > Fraction(1, 10)
            wins.append(clears(min(low, min(deletion))))
            losses.append(not clears(max(high, max(deletion))))
        if len(all_rows) == sum(map(len, grouped)) == 12:
            if all(wins):
                report["M_verdict"] = "supported within scope"
            elif any(losses):
                report["M_verdict"] = "contradicted within scope"
    return report


if __name__ == "__main__":
    groups_by_date, metadata_order = groups(Path(sys.argv[1]))
    print(json.dumps({"descriptive": compare(groups_by_date[:4], metadata_order),
                      "primary": compare(groups_by_date[4:], metadata_order)}, default=float, indent=2))
