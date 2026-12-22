"""Self-check and exploratory checks for research/runs/2026-12-22-ext-s51-grunt-vs-human.md.
Written after the single scoring run; nothing here can change the frozen verdict.

    python -m experiments.s51_grunt_vs_human_check.selfcheck SUPPLEMENT_DIR

1. Recount by a second pairing route: for each test sound, the h2 noise of the same dog and type
   with the highest earlier stimulus number (not the row just above it).
2. Exact two-sided sign-flip p for the primary, the control and secondary checks 1 and 7.
3. Exploratory: reaction to the test sound alone, ignoring the noise.
4. Exploratory: the authors' contrast on the probability scale, (test - noise) for one type minus
   the same for another, with 95% and 89% dog-bootstrap intervals.
"""

import json
import pathlib
import random
import statistics
import sys
from collections import Counter

from experiments import s51_grunt_vs_human as s


def second_route(rows):
    rows = [r for r in rows if r.get("ID") and "4" != r["block"]]
    noises = {}
    for r in rows:
        if r["hab2"] == "h2":
            noises.setdefault((r["ID"], r["species"]), []).append(r)
    out = []
    for t in rows:
        if t["hab2"] != "TestSound":
            continue
        earlier = [n for n in noises.get((t["ID"], t["species"]), [])
                   if int(n["sound_order"]) < int(t["sound_order"])]
        if not earlier:
            continue
        n = max(earlier, key=lambda r: int(r["sound_order"]))
        if int(n["sound_order"]) == int(t["sound_order"]) - 1 and n["aggr"] in s.CODE and t["aggr"] in s.CODE:
            out.append({"dog": t["ID"], "type": t["species"], "block": t["block"], "aggr": (s.CODE[n["aggr"]], s.CODE[t["aggr"]])})
    return out


def exact_sign_flip(diffs):
    """Exact two-sided p; differences are multiples of 1/6 when each dog has at most 3 trials per type."""
    units = [round(d * 6) for d in diffs]
    assert all(abs(u - d * 6) < 1e-9 for u, d in zip(units, diffs))
    dist = Counter({0: 1})
    for u in units:
        step = Counter()
        for total, ways in dist.items():
            step[total + u] += ways
            step[total - u] += ways
        dist = step
    observed = abs(sum(units))
    return sum(w for total, w in dist.items() if abs(total) >= observed) / 2 ** len(units)


def interval(diffs, level, draws=s.DRAWS, seed=s.SEED):
    rng, n = random.Random(seed), len(diffs)
    boot = sorted(statistics.fmean(rng.choices(diffs, k=n)) for _ in range(draws))
    tail = (1 - level) / 2
    return [round(boot[round(tail * (draws - 1))], 4), round(boot[round((1 - tail) * (draws - 1))], 4)]


def main(folder):
    found = s.load(folder)
    sheet = s.read_sheet(next(pathlib.Path(folder).glob("*MOESM2_ESM.xlsx")), "GoodData_corr")
    again = second_route(sheet)
    key = lambda t: (t["dog"], t["type"], t["block"], t["aggr"])
    out = {"1_second_route_same_trials": sorted(map(key, found)) == sorted(map(key, again)),
           "1_second_route_counts": {k: {f"noise{a}_test{b}": n for (a, b), n in sorted(Counter(t["aggr"] for t in again if t["type"] == k).items())} for k in s.TYPES}}
    agreed = s.shares(found)
    exact = {"primary_dog_minus_human": s.differences(agreed, "dog", ("hum",)),
             "control_chimp_minus_human": s.differences(agreed, "chimp", ("hum",)),
             "secondary_1_dog_minus_mean_human_chimp": s.differences(agreed, "dog", ("hum", "chimp")),
             "secondary_7_conditional": s.differences(s.shares(found, kind="conditional"), "dog", ("hum",))}
    out["2_exact_sign_flip_p"] = {k: round(exact_sign_flip(v), 4) for k, v in exact.items()}
    test_only = {d: {k: statistics.fmean(t["aggr"][1] for t in found if t["dog"] == d and t["type"] == k)
                     for k in s.TYPES if any(t["dog"] == d and t["type"] == k for t in found)} for d in agreed}
    out["3_exploratory_test_reaction_only"] = {
        f"{a}_minus_{b}": s.rounded(s.paired(s.differences(test_only, a, (b,))))
        for a, b in (("dog", "hum"), ("chimp", "hum"), ("dog", "chimp"))}
    noise = s.shares(found, kind="noise")
    rise = {d: {k: test_only[d][k] - noise[d][k] for k in test_only[d]} for d in agreed}
    out["4_exploratory_test_minus_noise"] = {}
    for a, b in (("dog", "hum"), ("dog", "chimp"), ("hum", "chimp"), ("dog", "music")):
        diffs = s.differences(rise, a, (b,))
        result = s.rounded(s.paired(diffs))
        result["ci89"] = interval(diffs, 0.89)
        out["4_exploratory_test_minus_noise"][f"{a}_minus_{b}"] = result
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
