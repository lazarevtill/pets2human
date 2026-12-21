"""B01 reactions: does call type shift a listening dog's first move more for dog calls
than for human and chimpanzee calls? Frozen plan:
research/runs/2026-12-21-dog-call-reactions.md

    python -m experiments.dog_call_reactions SUPPLEMENT_DIR   # score the published table
    python -m experiments.dog_call_reactions --simulate       # power and false positives

SUPPLEMENT_DIR holds supplementary files 1 (CSV) and 4 (R script) of 10.1038/s41598-026-46906-y,
kept outside Git. Standard library only. The printed JSON is aggregate only.
"""

import argparse
import csv
import hashlib
import json
import math
import random
import re
import statistics
from pathlib import Path

SEED, Z = 20261221, 1.959964
SHA256 = {"MOESM1_ESM.csv": "c89125df5357fd3b7d0753552dfe887254f2c2490706cdba6f3786f86baa9ff6",
          "MOESM4_ESM.rmd": "c748b1d74021b3d2bce776c3c6e6c644e5421dfd1da4d5c1840a1615c9337011"}
SOURCES, CALLS = ("dog", "chimpanzee", "human", "speech"), ("distress", "agonistic", "play")
FRIENDLY, POSITIVE = ("distress", "play"), ("play",)  # "non-hostile" and "positive" in the paper
GROUPS = {"dog": (19, 20, 20), "chimpanzee": (19, 19, 20), "human": (21, 20, 20), "speech": (18, 21, 20)}
SIZES = {"dog": (39, 20), "chimpanzee": (39, 19), "human": (41, 20), "speech": (38, 21)}  # Table 4


def load(folder, verify=True):
    """One record per dog. The dog the authors' script removes is removed here too."""
    text = {}
    for name, digest in SHA256.items():
        raw = next(Path(folder).glob("*" + name)).read_bytes()
        if verify and hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(f"{name} is not the pinned file")
        text[name[-3:]] = raw.decode("utf-8")
    removed = re.findall(r'filter\(name != "([^"]+)"\)', text["rmd"])
    dogs = []
    for row in csv.DictReader(text["csv"].splitlines(), delimiter="\t"):
        if row["name"] in removed:
            continue
        speech = row["type"] == "Speech"
        dogs.append({"source": "speech" if speech else row["species"].lower(),
                     "call": row["Context"].split("/")[0].lower(), "sex": row["Sex"],
                     "age": float(row["Age"].replace(",", ".")),
                     "approach": {"1": 1, "0": 0, "": None}[row["Initial_reaction"]]})
    if any(d["source"] not in SOURCES or d["call"] not in CALLS for d in dogs):
        raise ValueError("unexpected condition label")
    return dogs


def tables(dogs, target=FRIENDLY, by=lambda dog: ()):
    """(is dog source, approached | target, n target, n other, approached) for each stratum."""
    strata = {}
    for dog in dogs:
        if dog["approach"] is not None:
            strata.setdefault((dog["source"], *by(dog)), []).append(
                (dog["call"] in target, dog["approach"]))
    return [(key[0] == "dog", sum(t and a for t, a in v), sum(t for t, _ in v),
             sum(not t for t, _ in v), sum(a for _, a in v)) for key, v in sorted(strata.items())]


def ways(strata):
    """Count the arrangements giving each number of approaches after target calls, margins fixed."""
    total = {0: 1}
    for _, _, n1, n0, m in strata:
        new = {}
        for x in range(max(0, m - n0), min(n1, m) + 1):
            weight = math.comb(n1, x) * math.comb(n0, m - x)
            for s, w in total.items():
                new[s + x] = new.get(s + x, 0) + w * weight
        total = new
    return total


def ratio_test(strata, interval=True):
    """Exact conditional test that the call-type odds ratio is the same for dog calls and the rest.

    Every stratum keeps its own approach rate and all other sources share one odds ratio; both
    drop out by conditioning. ratio = odds ratio for dog calls / odds ratio for other calls.
    """
    dog, rest = [s for s in strata if s[0]], [s for s in strata if not s[0]]
    seen = sum(s[1] for s in dog)
    both = seen + sum(s[1] for s in rest)
    d, r = ways(dog), ways(rest)
    weight = {x: d[x] * r[both - x] for x in sorted(d) if both - x in r}
    every = sum(weight.values())
    low = sum(w for x, w in weight.items() if x <= seen) / every
    high = sum(w for x, w in weight.items() if x >= seen) / every
    out = {"p_two_sided": min(1.0, 2 * min(low, high))}
    if not interval:
        return out
    logs = {x: math.log(w) for x, w in weight.items()}

    def solve(value, goal):
        """Bisect for the log ratio at which value(probabilities) reaches goal; value increases."""
        a, b = -25.0, 25.0
        for _ in range(80):
            mid = (a + b) / 2
            top = max(l + mid * x for x, l in logs.items())
            prob = {x: math.exp(l + mid * x - top) for x, l in logs.items()}
            scale = sum(prob.values())
            a, b = (mid, b) if value(prob) / scale < goal else (a, mid)
        return math.exp((a + b) / 2)

    least, most = seen == min(weight), seen == max(weight)
    out["ratio"] = (0.0 if least else math.inf if most else
                    solve(lambda q: sum(x * v for x, v in q.items()), seen))
    out["ci95"] = [
        0.0 if least else solve(lambda q: sum(v for x, v in q.items() if x >= seen), 0.025),
        math.inf if most else solve(lambda q: sum(v for x, v in q.items() if x > seen), 0.975)]
    return out


def verdict(p, ratio):
    """Holm across five tests: p <= 0.01 passes whatever the other four show, p > 0.05 never does."""
    if p > 0.05:
        return "inconclusive"
    claim = "supported within scope" if ratio > 1 else "contradicted"
    return claim if p <= 0.01 else f"{claim} only if Holm across the five tests keeps it"


def wilson(k, n):
    mid, half = k + Z * Z / 2, Z * math.sqrt(k * (n - k) / n + Z * Z / 4)
    return k / n, (mid - half) / (n + Z * Z), (mid + half) / (n + Z * Z)


def minus(a, b):
    """Difference of two (estimate, low, high) triples by Newcombe's square-and-add method."""
    d = a[0] - b[0]
    return d, d - math.hypot(a[0] - a[1], b[2] - b[0]), d + math.hypot(a[2] - a[0], b[0] - b[1])


def pooled(strata):
    """Approached and total after target calls, then after other calls, over the given strata."""
    a, n1, n0, m = (sum(s[i] for s in strata) for i in (1, 2, 3, 4))
    return a, n1, m - a, n0


def odds_ratio(a, n1, b, n0, add=0.0):
    return (a + add) * (n0 - b + add) / ((n1 - a + add) * (b + add))


def recording_sets(strata):
    """Each source is one draw of recordings: dog log odds ratio against the other three, t, 2 df."""
    dog, *rest = [math.log(odds_ratio(*pooled([s]), add=0.5)) for s in sorted(strata, reverse=True)]
    gap, se = dog - statistics.mean(rest), statistics.stdev(rest) * math.sqrt(1 + 1 / len(rest))
    t = gap / se
    return {"ratio": math.exp(gap), "t_2df": t, "p_two_sided": 1 - abs(t) / math.sqrt(t * t + 2),
            "ci95": [math.exp(gap - 4.302653 * se), math.exp(gap + 4.302653 * se)]}


def show(x):
    """Print JSON with four significant digits; an unbounded limit becomes the text Infinity."""
    print(json.dumps(json.loads(json.dumps(x), parse_float=lambda v: float(f"{float(v):.4g}"),
                                parse_constant=str), indent=1))


def require_groups(dogs):
    """Refuse a table whose 12 groups differ from the paper's Table 4, in the order of CALLS."""
    found = {s: tuple(sum((d["source"], d["call"]) == (s, c) for d in dogs) for c in CALLS) for s in SOURCES}
    if found != GROUPS:
        raise ValueError("group sizes differ from the published Table 4")


def run(folder):
    dogs = load(folder)
    require_groups(dogs)
    base = tables(dogs)
    ours, rest = (pooled([s for s in base if s[0] is flag]) for flag in (True, False))
    published = [round(odds_ratio(*t), 2) for t in (ours, rest)] + [ours[1] + ours[3], rest[1] + rest[3]]
    if abs(published[0] - 9.07) > 0.011 or abs(published[1] - 0.75) > 0.011 or published[2:] != [57, 174]:
        raise ValueError("the table does not reproduce the published odds ratios")
    main = ratio_test(base)
    gap = [minus(wilson(*t[:2]), wilson(*t[2:])) for t in (ours, rest)]
    median = sorted(d["age"] for d in dogs)[len(dogs) // 2]
    # A source without its agonistic group carries no contrast, so that drop removes the whole source.
    drop = {f"{s} {c}": ratio_test(tables([d for d in dogs if (d["source"], d["call"]) != (s, c)]))
            for s in SOURCES for c in CALLS if (s, c) != ("dog", "agonistic")}
    drop["none; no reaction counted as no approach"] = ratio_test(
        tables([{**d, "approach": d["approach"] or 0} for d in dogs]))
    valence = ratio_test(tables(dogs, POSITIVE))
    return {
        "dogs": len(dogs), "published_odds_ratios_reproduced": published,
        "approach_withdraw_none": {f"{s} {c}": [sum(
            d["approach"] is v for d in dogs if (d["source"], d["call"]) == (s, c))
            for v in (1, 0, None)] for s in SOURCES for c in CALLS},
        "primary": main, "verdict": verdict(main["p_two_sided"], main["ratio"]),
        "approach_rate_difference_with_ci95": {
            "dog_calls": gap[0], "other_calls": gap[1], "dog_minus_other": minus(*gap)},
        "check_1_other_published_contrast": {
            "positive_against_negative": valence,
            "primary_p_doubled_for_choice": min(1, 2 * main["p_two_sided"])},
        "check_2_leave_out_or_recode": drop,
        "check_3_within_sex_and_age_half": ratio_test(
            tables(dogs, by=lambda d: (d["sex"], d["age"] > median))),
        "check_4_recording_sets": recording_sets(base)}


def simulated(rng, ratio=1.0, common=1.0, rates=(0.71,) * 4, spread=0.0, silent=6 / 237):
    """Synthetic strata: per-source approach rates, a shared call-type odds ratio, and the planted ratio."""
    out = []
    for source, rate in zip(SOURCES, rates):
        effect = math.log(common) + (math.log(ratio) if source == "dog" else 0) + rng.gauss(0, spread)
        centre, move = math.log(rate / (1 - rate)), []
        for n, shift in zip(SIZES[source], (effect / 3, -2 * effect / 3)):
            chance = 1 / (1 + math.exp(-centre - shift))
            n = sum(rng.random() >= silent for _ in range(n))
            move.append((sum(rng.random() < chance for _ in range(n)), n))
        (a, n1), (b, n0) = move
        out.append((source == "dog", a, n1, n0, a + b))
    return out


def rejections(rng, draws, **world):
    p = [ratio_test(simulated(rng, **world), interval=False)["p_two_sided"] for _ in range(draws)]
    return {f"at_{level}": sum(x <= level for x in p) / draws for level in (0.05, 0.01)}


def simulation(draws=4000):
    uneven = (0.85, 0.55, 0.75, 0.65)
    worlds = {f"power_ratio_{r}": {"ratio": r} for r in (2, 3, 4, 6, 9, 12, 14, 16)}
    worlds |= {"null_no_effect": {}, "null_uneven_willingness": {"rates": uneven},
               "null_uneven_willingness_shared_call_effect_4": {"rates": uneven, "common": 4.0}}
    worlds |= {f"rival_recording_sets_sd_{s}": {"rates": uneven, "spread": s} for s in (0.5, 1.0)}
    return {k: rejections(random.Random(f"{SEED}-{k}"), draws, **w) for k, w in worlds.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path, nargs="?")
    parser.add_argument("--simulate", action="store_true")
    args = parser.parse_args()
    if not args.simulate and not args.folder:
        parser.error("give SUPPLEMENT_DIR or --simulate")
    show(simulation() if args.simulate else run(args.folder))
