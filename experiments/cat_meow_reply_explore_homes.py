"""Exploratory X4 for the B01 meow-reply run, added after the independent check (not part of the frozen plan).

    python -I experiments/cat_meow_reply_explore_homes.py DATA_DIR > research/runs/2026-12-23-b01-cat-meow-reply-exploratory-homes.json

X2 treated cats as independent. Cats of one home share sessions and caregivers. X4 repeats X2 with homes as
units (a home counts as meowing if any of its cats meowed), counts the multi-cat homes whose cats differ, and
gives an exact within-home permutation p: sound status is shuffled among the cats of each home while picture
status stays fixed, so the statistic (cats meowing in both) follows one hypergeometric law per home. Aggregates only.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # our own code folder, not the data folder

import json  # noqa: E402

import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

import cat_meow_reply as m  # noqa: E402
import cat_meow_reply_explore as x  # noqa: E402


def within_home_null(per_cat):
    """Exact null of the number of cats meowing in both modalities, sound status permuted within each home."""
    homes = {}
    for (_, home), v in per_cat.items():
        homes.setdefault(home, []).append((v["sound"], v["picture"]))
    dist = np.ones(1)
    for cats in homes.values():
        n, k, big_k = len(cats), sum(s for s, _ in cats), sum(p for _, p in cats)
        dist = np.convolve(dist, stats.hypergeom.pmf(np.arange(min(k, big_k) + 1), n, big_k, k))
    return dist, homes


def main(data_dir):
    trials, _, _ = x.meow_trials(data_dir)
    per_cat = x.any_meow(trials)
    dist, homes = within_home_null(per_cat)
    t_obs = sum(v["sound"] and v["picture"] for v in per_cat.values())
    t = np.arange(len(dist))
    mean = float(t @ dist)
    p_two = dist[np.abs(t - mean) >= abs(t_obs - mean) - m.EPS].sum()
    home_any = [(max(s for s, _ in c), max(p for _, p in c)) for c in homes.values()]
    table = [[sum(h == (s, p) for h in home_any) for p in (1, 0)] for s in (1, 0)]
    odds, p_home = stats.fisher_exact(table)
    multi = [c for c in homes.values() if len(c) > 1]
    return {"exploratory": True, "decided_after_independent_check": True,
            "X4_X2_with_homes": {
                "homes": len(homes), "multi_cat_homes": len(multi),
                "multi_cat_homes_mixed_for_sound_meowing": sum(len({s for s, _ in c}) > 1 for c in multi),
                "multi_cat_homes_mixed_for_picture_meowing": sum(len({p for _, p in c}) > 1 for c in multi),
                "homes_sound_yes_picture_yes_no": table[0], "homes_sound_no_picture_yes_no": table[1],
                "homes_fisher_odds_ratio": None if not np.isfinite(odds) else round(float(odds), 3),
                "homes_fisher_p_two_sided": m.sig(p_home),
                "within_home_permutation_cats_meowing_in_both": int(t_obs),
                "within_home_permutation_null_mean": round(mean, 4),
                "within_home_permutation_p_two_sided": m.sig(min(1.0, float(p_two)))}}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(json.dumps(main(sys.argv[1]), indent=2))
