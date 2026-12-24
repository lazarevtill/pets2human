"""When a dog shows its owner where a toy is hidden, does vocalising mark the right box better than a silent look? (S426)

    python -m experiments.dog_vocal_showing_accuracy inspect TABLE.xlsx   # counts only, never joined to the real target
    python -m experiments.dog_vocal_showing_accuracy score TABLE.xlsx     # once, after the plan is pushed

TABLE.xlsx is Online Resource 2 of the article (needs numpy, pandas and openpyxl). Output holds totals only.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

MD5 = "f0d8fa3197997894d81e17e6e15d090a"
SEED, DRAWS = 20261224, 10000
POINTING = {"g": "looking at the box", "m": "moving towards it", "t": "being next to it", "j": "standing up at it"}


def load(path):
    """One row per dog, trial and phase. `vocal` and `silent`: showings as rows x ways of pointing x 4 boxes."""
    import pandas as pd
    if hashlib.md5(Path(path).read_bytes()).hexdigest() != MD5:
        raise SystemExit("not the pinned file")
    d = pd.read_excel(path, sheet_name="Raw data 1")
    boxes = lambda way, how: d[[f"show_{way}{b}{how}" for b in range(1, 5)]].to_numpy(float)
    return {"dog": d["id"].to_numpy(), "target": d["target"].to_numpy() - 1, "choice": d["choice"].to_numpy() - 1,
            "trial": d.groupby(["id", "session", "condition", "trial"]).ngroup().to_numpy(),
            "setting": d.groupby(["id", "condition", "phase"]).ngroup().to_numpy(),
            "phase": d["phase"].to_numpy(), "fetched": d["retrieve"].to_numpy() == 1,
            "problem": d["problem_trial"].to_numpy() == 1, "bouts": d["vocalize_freq"].to_numpy(float),
            "vocal": np.stack([boxes(w, "v") for w in POINTING], 1),
            "silent": np.stack([boxes(w, "go") + boxes(w, "mo") for w in POINTING], 1)}


def cells(d, box, keep=None, ways=slice(None)):
    """Per phase and way of pointing: share of vocal showings at `box` minus the share of silent ones, and the weight
    v*s/(v+s), which is zero for cells without both kinds."""
    v, s = d["vocal"][:, ways], d["silent"][:, ways]
    nv, ns, row = v.sum(2), s.sum(2), np.arange(len(box))
    ok = (nv > 0) & (ns > 0) & (box >= 0)[:, None]
    if keep is not None:
        ok &= keep[:, None]
    gap = v[row, :, box] / np.maximum(nv, 1) - s[row, :, box] / np.maximum(ns, 1)
    return gap, np.where(ok, nv * ns / np.maximum(nv + ns, 1), 0)


def per_dog(d, box, keep=None, ways=slice(None)):
    """Weighted mean over each dog's cells."""
    gap, w = cells(d, box, keep, ways)
    dogs, index = np.unique(d["dog"], return_inverse=True)
    top, bottom = np.bincount(index, (w * gap).sum(1)), np.bincount(index, w.sum(1))
    return top[bottom > 0] / bottom[bottom > 0]


def per_dog_by_trial(d, box):
    """Every cell counts the same inside a trial, and every trial the same inside a dog, however often it showed."""
    gap, w = cells(d, box)
    total = {}
    for k in np.unique(d["trial"]):
        m = d["trial"] == k
        if (w[m] > 0).any():
            total.setdefault(d["dog"][m][0], []).append(gap[m][w[m] > 0].mean())
    return np.array([np.mean(x) for x in total.values()])


def trials_without(d, what):
    """Rows of trials in which `what` happened in neither phase."""
    return ~np.isin(d["trial"], d["trial"][d[what]])


def used(d):
    """Dogs, trials and cells behind the primary number."""
    _, w = cells(d, d["target"])
    some = (w > 0).any(1)
    return {"dogs": len(np.unique(d["dog"][some])), "trials": len(np.unique(d["trial"][some])), "cells": int((w > 0).sum()),
            "cells_per_dog": sorted((int((w[d["dog"] == k] > 0).sum()) for k in np.unique(d["dog"][some])), reverse=True)}


def owner_success(d):
    """For each dog: how often the owner picked the right box in phases with vocalising minus phases without, inside the
    same condition and phase number."""
    right, loud, total = d["choice"] == d["target"], d["bouts"] > 0, {}
    for s in np.unique(d["setting"]):
        m = d["setting"] == s
        a, b = right[m & loud], right[m & ~loud]
        if len(a) and len(b):
            w = len(a) * len(b) / (len(a) + len(b))
            top, bottom = total.get(d["dog"][m][0], (0, 0))
            total[d["dog"][m][0]] = top + w * (a.mean() - b.mean()), bottom + w
    return np.array([a / b for a, b in total.values()])


def summary(x):
    rng = np.random.default_rng(SEED)
    boot = x[rng.integers(0, len(x), (DRAWS, len(x)))].mean(1)
    flips = (rng.choice([-1, 1], (DRAWS, len(x))) * x).mean(1)
    loo = (x.sum() - x) / (len(x) - 1)
    return {"dogs": len(x), "mean": float(x.mean()), "ci": [float(q) for q in np.quantile(boot, [.025, .975])],
            "above_zero": int((x > 1e-9).sum()), "below_zero": int((x < -1e-9).sum()),
            "p": float((1 + (np.abs(flips) >= abs(x.mean()) - 1e-12).sum()) / (1 + DRAWS)),
            "leave_one_dog_out": [float(loo.min()), float(loo.max())]}


def verdict(s):
    if s["p"] >= 0.05:
        return "inconclusive"
    return "supported: vocal showings mark the right box better" if s["mean"] > 0 else "contradicted: they mark it worse"


def inspect(path):
    d, rng = load(path), np.random.default_rng(SEED)
    v, s = d["vocal"].sum(2), d["silent"].sum(2)
    both = (v > 0) & (s > 0)
    invented = [per_dog(d, rng.integers(0, 4, d["trial"].max() + 1)[d["trial"]]).mean() for _ in range(1000)]
    return {"dogs": len(np.unique(d["dog"])), "dogs_that_vocalise": len(np.unique(d["dog"][d["bouts"] > 0])),
            "used": {name: {"dogs": len(np.unique(d["dog"][both[:, i]])), "phases": int(both[:, i].sum()),
                            "vocal": int(v[both[:, i], i].sum()), "silent": int(s[both[:, i], i].sum())}
                     for i, name in enumerate(POINTING.values())},
            "spread_with_invented_targets": float(np.std(invented))}


def score(path):
    d = load(path)
    out = {"primary": summary(per_dog(d, d["target"]))}
    out["verdict"] = verdict(out["primary"])
    out["used"] = used(d)
    out["every_trial_counts_once"] = summary(per_dog_by_trial(d, d["target"]))
    out["owner_seated_phase_1"] = summary(per_dog(d, d["target"], d["phase"] == 1))
    out["without_trials_the_dog_fetched"] = summary(per_dog(d, d["target"], trials_without(d, "fetched")))
    out["without_problem_trials"] = summary(per_dog(d, d["target"], trials_without(d, "problem")))
    out["by_way_of_pointing"] = {name: summary(per_dog(d, d["target"], ways=slice(i, i + 1)))
                                 for i, name in enumerate(POINTING.values())}
    out["towards_the_box_the_owner_picked"] = summary(per_dog(d, d["choice"]))
    out["owner_picks_the_right_box"] = summary(owner_success(d))
    return out


if __name__ == "__main__":
    print(json.dumps({"inspect": inspect, "score": score}[sys.argv[1]](sys.argv[2]), indent=1))
