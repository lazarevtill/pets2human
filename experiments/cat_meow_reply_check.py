"""Self-check for experiments/cat_meow_reply.py by a second route (same agent, not independent).

    python -I experiments/cat_meow_reply_check.py DATA_DIR

Reads data_auditory.csv and data_visual.csv with pandas (name column dropped on read), recounts meows and
purrs by call type, and recomputes the primary exact p with a dictionary convolution instead of an array.
Prints aggregates only.
"""

import itertools
import json
import sys
from pathlib import Path

import pandas as pd

TYPES = ["hiss", "yowl", "trill", "purr"]
COLUMNS = ["Subject", "Household", "Stim_category", "Meow", "Purr"]


def load(path):
    df = pd.read_csv(path, sep=";", usecols=COLUMNS, dtype=str).dropna(subset=["Subject"])
    df["Stim_category"] = df["Stim_category"].str.lower().str.strip()
    return df


def exact_p(rows):
    """P(S >= observed) under within-cat label permutation, by convolution over a dict of count tuples."""
    dist = {(0, 0, 0, 0): 1.0}
    for row in rows:
        places = set(itertools.permutations(row))
        new = {}
        for counts, prob in dist.items():
            for place in places:
                key = tuple(c + x for c, x in zip(counts, place))
                new[key] = new.get(key, 0.0) + prob / len(places)
        dist = new
    n = len(rows)

    def s(counts):
        shares = [c / n for c in counts]
        mean = sum(shares) / 4
        return sum((x - mean) ** 2 for x in shares)

    observed = s([sum(r[j] for r in rows) for j in range(4)])
    return sum(p for counts, p in dist.items() if s(counts) >= observed - 1e-12)


def main(data_dir):
    aud = load(Path(data_dir) / "data_auditory.csv")
    vis = load(Path(data_dir) / "data_visual.csv")
    # presence: value above 0 (amendment 1)
    meow = (aud.pivot(index=["Subject", "Household"], columns="Stim_category", values="Meow")[TYPES].astype(int) > 0).astype(int)
    purr = (aud.pivot(index=["Subject", "Household"], columns="Stim_category", values="Purr")[TYPES].astype(int) > 0).astype(int)
    delta = (meow[["hiss", "yowl"]].mean(axis=1) - meow[["trill", "purr"]].mean(axis=1)).mean()
    vis = vis[vis["Stim_category"].isin(["arch", "crouch", "approach", "roll"])]
    vis_cat = vis.assign(Meow=(vis["Meow"].astype(float) > 0).astype(float)).groupby(["Subject", "Household"])["Meow"].mean()
    a = (meow.mean(axis=1) - vis_cat.reindex(meow.index)).dropna()
    return {"cats": len(meow), "homes": int(meow.index.get_level_values("Household").nunique()),
            "meow_cats_by_type": meow.sum().to_dict(), "purr_cats_by_type": purr.sum().to_dict(),
            "delta_neg_minus_pos": round(float(delta), 4), "exact_p": float(f"{exact_p(meow.values.tolist()):.6g}"),
            "a_mean_auditory_minus_visual": round(float(a.mean()), 4), "a_cats": len(a),
            "visual_trials_with_purr": [int((vis["Purr"].astype(int) > 0).sum()), len(vis)]}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(json.dumps(main(sys.argv[1]), indent=2, default=int))
