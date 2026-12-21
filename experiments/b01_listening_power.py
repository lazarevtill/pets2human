"""How often would the planned B01 listening check reach the right verdict? Made-up worlds only; reads no data.

Usage: python -m experiments.b01_listening_power
The assumptions and the verdict rule are explained in research/runs/2026-12-21-b01-listening-plan.md.
"""

import json
import random

DATES = 7  # recording dates among the 22 reserved sessions
SOUNDS = 130  # sounds both listeners mark, during dog sounds and again outside them: 328 published, halved, 80% confirmed
BASE = .05  # share the published labels miss outside dog sounds
T = 2.447  # two-sided 95% point of Student's t with DATES - 1 degrees of freedom
MARGIN = .16  # half of what would explain B01's whole shortfall, (268 - 181) / 268 = .32
SPREADS = {"dates alike": [1] * DATES, "one date has 40%": [4] + [1] * (DATES - 1)}
VARY = .05, .15  # standard deviation of the missed share between dates
EXTRA = 0, .08, .16, .24, .32  # true extra share missed during dog sounds


def interval(dates):
    """Extra share missed during dog sounds, pooled, with a leave-one-date-out interval.

    A date is (missed, marked) during dog sounds, then (missed, marked) outside them.
    """
    def pooled(rows):
        a, b, c, d = map(sum, zip(*rows))
        return a / b - c / d
    whole, left = pooled(dates), [pooled(dates[:i] + dates[i + 1:]) for i in range(len(dates))]
    n, middle = len(dates), sum(left) / len(left)
    half = T * ((n - 1) / n * sum((x - middle) ** 2 for x in left)) ** .5
    return whole, whole - half, whole + half


def verdict(estimate, low, high):
    """The sampling part of the rule; the checks on the listeners come on top."""
    if high < MARGIN:
        return "contradicted"
    return "supported" if low > 0 and estimate >= MARGIN else "inconclusive"


def world(rng, extra, vary, weights):
    out = []
    for w in weights:
        n = max(1, round(SOUNDS * w / sum(weights)))
        row = []
        for true in (BASE + extra, BASE):
            share = min(1, max(0, rng.gauss(true, vary)))
            row += [sum(rng.random() < share for _ in range(n)), n]
        out.append(row)
    return out


def main(runs=1000):
    rng, table = random.Random(20261221), []
    for name, weights in SPREADS.items():
        for vary in VARY:
            for extra in EXTRA:
                got = [verdict(*interval(world(rng, extra, vary, weights))) for _ in range(runs)]
                table.append({"sounds": name, "sd_between_dates": vary, "extra_missed": extra,
                              **{v: round(got.count(v) / runs, 2) for v in ("supported", "contradicted", "inconclusive")}})
    print(json.dumps({"assumed": {"dates": DATES, "sounds_each_place": SOUNDS, "missed_outside": BASE, "margin": MARGIN, "runs": runs},
                      "chance_of_each_verdict": table}, indent=1))


if __name__ == "__main__":
    main()
