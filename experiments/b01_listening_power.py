"""Size the planned B01 listening check: how large is the shortfall of human voices during dog sounds in the
published labels, and how often would the check reach the right verdict in made-up worlds?

Usage: python -m experiments.b01_listening_power DIR
DIR holds files 04 (annotations zip) and 05 (metadata csv) of Zenodo 23806945. No sound is read.
Definitions and the verdict rule: research/runs/2026-12-21-b01-listening-plan.md.
"""

import csv
import io
import json
import math
import random
import sys
from pathlib import Path
from zipfile import ZipFile

from experiments import b01_human_response as b01

SEED = 20261221
GAP = 20  # 100 ms steps; dog-sound gaps up to this long count as dog sound
CONFIRMED = .8  # assumed share of published voices that both listeners also mark
HEARD = .9  # assumed: added voices are heard this often in dog sounds, relative to quiet
BASE = .05  # assumed share of voices the published labels lack outside dog sounds
VARY = .05, .15  # assumed standard deviation of the lacking shares between dates
T = 2.447  # two-sided 95% point of Student's t with 6 degrees of freedom, for 7 dates
WEIGHTS = {"dates alike": [1] * 7, "one date has 40%": [4] + [1] * 6}


def closed(dog):
    """Dog sound with gaps of up to GAP steps filled."""
    wide = out = b01.around(dog, -GAP, 0)
    for j in range(1, GAP + 1):
        out &= wide >> j
    return out


def last_labels(root):
    """End of each session's last reviewed label of any kind, in steps, in metadata order like b01.load."""
    ends = []
    with ZipFile(root / "04") as tables:
        paths = {Path(p).name.split(".")[0]: p for p in tables.namelist()
                 if "/SecondLayer/" in p and p.endswith(".Table") and not p.startswith("__MACOSX")}
        for m in csv.DictReader(io.StringIO((root / "05").read_text("utf-8-sig")), delimiter=";"):
            text = tables.read(paths[Path(m["Audio_file"]).stem]).decode("utf-8-sig")
            ends.append(max(math.ceil(round(float(r["tmax"]) * 10, 6))
                            for r in csv.DictReader(io.StringIO(text), delimiter="\t")))
    return ends


def reserved(sessions, ends):
    """Sessions of the last seven shuffled dates, cut after the last reviewed label."""
    days = sorted({s["day"] for s in sessions})
    random.Random(SEED).shuffle(days)
    return [{**s, "n": min(s["n"], end), "dog_bits": closed(s["dog_bits"])}
            for s, end in zip(sessions, ends, strict=True) if s["day"] in days[4:]]


def shortfall(sessions, draws=1000):
    """Voices that start during dog sounds, against the mean when each dog track is slid around its session."""
    def during(rows):
        return sum((s["human"] & ~(s["human"] << 1) & s["dog_bits"]).bit_count() for s in rows)
    rng = random.Random(SEED)
    voices = sum((s["human"] & ~(s["human"] << 1)).bit_count() for s in sessions)
    seen, expected = during(sessions), sum(during(b01.slide(sessions, rng)) for _ in range(draws)) / draws
    return {"voices": voices, "during_dog_sounds": seen, "expected_during": round(expected, 1),
            "rate_during_relative_to_outside": round(seen / expected / ((voices - seen) / (voices - expected)), 3)}


def limits(counts):
    """Main numbers that would explain the whole shortfall, and half of it."""
    whole = 1 - counts["rate_during_relative_to_outside"]
    return whole, 1 - (1 - whole) / (1 - whole / 2)


def main_number(dates):
    """1 - X / Y with a leave-one-date-out interval. X and Y: shares of the listeners' voices that the published
    labels contain, during and outside dog sounds. A date is (contained, all) during, then (contained, all) outside."""
    def pooled(rows):
        a, b, c, d = map(sum, zip(*rows))
        return 1 - a / b / (c / d)
    whole, left = pooled(dates), [pooled(dates[:i] + dates[i + 1:]) for i in range(len(dates))]
    n, middle = len(dates), sum(left) / len(left)
    half = T * ((n - 1) / n * sum((x - middle) ** 2 for x in left)) ** .5
    return whole, whole - half, whole + half


def verdict(estimate, low, high, heard, limit):
    """The numerical part of the rule. The agreement check and the pants rule come on top."""
    if 1 - min(1, heard) * (1 - high) < limit:  # as if annotators also missed every voice the listeners lose
        return "contradicted"
    return "supported" if low > 0 and estimate >= limit else "inconclusive"


def world(rng, true, vary, weights, during, outside):
    """One made-up result. The published voices are given; voices the labels lack come on top."""
    out = []
    for w in weights:
        row = []
        for published, lacking in ((during, 1 - (1 - true) * (1 - BASE)), (outside, BASE)):
            share = min(.9, max(0, rng.gauss(lacking, vary)))
            n = max(1, round(published * CONFIRMED * w / sum(weights) / (1 - lacking)))
            row += [sum(rng.random() >= share for _ in range(n)), n]
        out.append(row)
    return out


def main(root, runs=1000):
    counts = shortfall(reserved(b01.load(root), last_labels(root)))
    whole, limit = limits(counts)
    during, outside = counts["during_dog_sounds"], counts["voices"] - counts["during_dog_sounds"]
    rng, table = random.Random(SEED), []
    for name, weights in WEIGHTS.items():
        for vary in VARY:
            for label, true in (("none", 0), ("half of the limit", limit / 2), ("half", limit), ("all", whole)):
                got = [verdict(*main_number(world(rng, true, vary, weights, during, outside)), HEARD, limit)
                       for _ in range(runs)]
                table.append({"voices": name, "sd_between_dates": vary, "explained": label, "true_main_number": round(true, 3),
                              **{v: round(got.count(v) / runs, 2) for v in ("supported", "contradicted", "inconclusive")}})
    print(json.dumps({"published_labels": counts, "explains_all": round(whole, 3), "limit_explains_half": round(limit, 3),
                      "assumed": {"confirmed": CONFIRMED, "heard_ratio": HEARD, "lacking_outside": BASE, "runs": runs},
                      "chance_of_each_verdict": table}, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
