"""How many homes would a repeat of C01 need? Frozen plan: research/runs/2026-12-21-c01-homes-needed.md

    python -m experiments.c01_homes_needed

Reads C01's published per-home counts. No recording is opened and no model is fitted.
"""

import json
from math import sqrt
from pathlib import Path

import numpy as np
from scipy.stats import chi2, nct, t

SEED, TARGET, FLOOR, POWER = 20261221, 0.10, 16, 0.80
C01 = Path(__file__).parents[1] / "research/runs/2026-12-21-c01-household-handle-control.json"
# 95% intervals of the pooled macro-F1 difference printed in the C01 record (check 5).
PUBLISHED = {"frozen pipeline": (-0.1918, 0.1097), "each cat's mean removed": (-0.033, 0.123)}


def power(homes, effect, spread):
    """Chance that a two-sided 5% one-sample t test finds the advantage, in the right direction."""
    return float(nct.sf(t.ppf(0.975, homes - 1), homes - 1, effect / spread * sqrt(homes)))


def homes_needed(effect, spread):
    high = 2
    while power(high, effect, spread) < POWER:
        high *= 2
    low = high // 2
    while high - low > 1:
        middle = (low + high) // 2
        low, high = (low, middle) if power(middle, effect, spread) >= POWER else (middle, high)
    return max(high, 2)


def smallest_effect(homes, spread):
    low, high = 0.0, 10 * spread
    for _ in range(50):
        middle = (low + high) / 2
        low, high = (low, middle) if power(homes, middle, spread) >= POWER else (middle, high)
    return high


def spread_interval(spread, homes):
    df = homes - 1
    return [spread * sqrt(df / chi2.ppf(q, df)) for q in (0.975, 0.025)]


def verdict(interval, floor=FLOOR):
    if interval[0] > floor:
        return "contradicted"
    return "supported" if interval[1] <= floor else "inconclusive"


def resampled_power(d, homes, effect, draws=20_000):
    new = np.random.default_rng(SEED).choice(d - d.mean() + effect, (draws, homes))
    spread = new.std(axis=1, ddof=1)
    return float(np.mean(new.mean(axis=1) > t.ppf(0.975, homes - 1) * spread / sqrt(homes)))


def primary(d):
    spread = float(d.std(ddof=1))
    interval = [homes_needed(TARGET, s) for s in spread_interval(spread, len(d))]
    return {"homes_in_c01": len(d), "mean_advantage": float(d.mean()), "spread": spread,
            "spread_ci95": spread_interval(spread, len(d)),
            "homes_needed": homes_needed(TARGET, spread), "homes_needed_ci95": interval,
            "verdict_16_homes_are_enough": verdict(interval)}


def report(homes):
    clips, vocal, handles = (np.array(x, float) for x in zip(
        *((sum(h["support"].values()), h["vocal_correct"], h["handles_correct"]) for h in homes)))
    v, b = vocal / clips, handles / clips
    d = v - b
    main = primary(d)
    spread = main["spread"]
    noise = float(np.mean((v * (1 - v) + b * (1 - b)) / clips))
    between = sqrt(max(spread ** 2 - noise, 0))
    sizes = (11, FLOOR, 34)
    return {"primary": main,
            "homes_needed_by_advantage": {e: homes_needed(e, spread) for e in (0.05, 0.10, 0.15, 0.20)},
            "power_for_10_points": {n: power(n, TARGET, spread) for n in sizes},
            "smallest_advantage_found": {n: smallest_effect(n, spread) for n in sizes},
            "unlimited_clips_per_home": {"spread": between, "homes_needed":
                                         homes_needed(TARGET, between) if between else None},
            "power_resampling_c01_homes": {n: resampled_power(d, n, TARGET) for n in sizes[1:]},
            "homes_with_10_or_more_clips": primary(d[clips >= 10]),
            "pooled_macro_f1": {name: {"homes_needed_by_advantage": {
                e: ceil_homes(high - low, e) for e in (0.05, 0.10, 0.15, 0.20)}}
                for name, (low, high) in PUBLISHED.items()}}


def ceil_homes(width, effect, homes=11):
    """Normal approximation from a published interval, scaled by the square root of the homes."""
    return int(np.ceil(homes * ((1.959964 + 0.841621) * width / 3.92 / effect) ** 2))


if __name__ == "__main__":
    result = report(json.loads(C01.read_text())["households"])
    print(json.dumps(json.loads(json.dumps(result), parse_float=lambda x: round(float(x), 4)), indent=1))
