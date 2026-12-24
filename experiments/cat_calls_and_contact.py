"""Within a cat, do purrs fall in the episodes with more body contact, and meows in those with less? (S421)

    python -m experiments.cat_calls_and_contact inspect TABLE.xlsx   # counts only, calls never joined to contact
    python -m experiments.cat_calls_and_contact score TABLE.xlsx     # once, after the plan is pushed

TABLE.xlsx is supplement S3 of the article (needs numpy, pandas and openpyxl). Output holds totals only.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

MD5 = "33ea557175a639ad8a3ffdc3332f7d71"
SEED, DRAWS = 20261224, 10000
FILMED_BY_PARTNER, FILMED_BY_OTHER = [0, 2, 4], [1, 3]  # who holds the camera in episodes 1, 3, 5 and 2, 4


def load(path):
    """Cats x 5 episodes: share of the video in body contact with either person, purr counts, meow counts."""
    import pandas as pd
    if hashlib.md5(Path(path).read_bytes()).hexdigest() != MD5:
        raise SystemExit("not the pinned file")
    d = pd.read_excel(path)
    d = d[d["Pilot"] == 1]  # 1 marks the 82 cats of the final protocol, 0 the 19 pilot cats
    col = lambda *names: d[list(names)].fillna(0).sum(axis=1).to_numpy(float)
    contact = np.stack([col("Con_t_1"), col("Con_t_f_2", "Con_t_b_2"), col("Con_t_3"),
                        col("Con_t_f_4", "Con_t_b_4"), col("Con_t_5")], 1)
    video = np.stack([col(f"Videodauer_{i}") for i in range(1, 6)], 1)
    calls = lambda name: np.stack([col(f"Lau_pro_{name}_{i}") for i in range(1, 6)], 1)
    return np.minimum(contact / video, 1), calls("schnu"), calls("miau")


def usable(contact, *calls):
    """Contact differs between episodes, and every call type given occurs at least once."""
    return (np.ptp(contact, 1) > 0) & np.all([c.sum(1) > 0 for c in calls], axis=0)


def scores(contact, weight, keep):
    """Contact in the episodes where the calls fall minus the cat's own mean contact; then the same after taking off
    what these calls score on every other cat's contact, which removes any course over episodes that cats share."""
    x = contact - contact.mean(1, keepdims=True)
    s = weight @ x.T  # calls of cat i on the contact of cat j
    own, n = np.diag(s), len(x)
    matched = own - (s.sum(1) - own) / (n - 1)
    return own[keep], matched[keep]


def share(calls):
    total = calls.sum(1, keepdims=True)
    return np.divide(calls, total, out=np.zeros_like(calls), where=total > 0)


def summary(x):
    rng = np.random.default_rng(SEED)
    boot = x[rng.integers(0, len(x), (DRAWS, len(x)))].mean(1)
    flips = (rng.choice([-1, 1], (DRAWS, len(x))) * x).mean(1)
    return {"cats": len(x), "mean": float(x.mean()), "ci": [float(q) for q in np.quantile(boot, [.025, .975])],
            "above_zero": int((x > 1e-9).sum()), "below_zero": int((x < -1e-9).sum()),
            "p": float((1 + (np.abs(flips) >= abs(x.mean()) - 1e-12).sum()) / (1 + DRAWS))}


def one_type(contact, calls, episodes=None):
    if episodes is not None:
        contact, calls = contact[:, episodes], calls[:, episodes]
    raw, matched = scores(contact, share(calls), usable(contact, calls))
    return {"matched": summary(matched), "raw": summary(raw)}


def verdict(purr, meow):
    """Holm over the two co-primaries; the predicted signs are purr above zero and meow below."""
    p = {"purr": purr["p"], "meow": meow["p"]}
    first = min(p, key=p.get)
    passed = {k: p[k] < 0.025 if k == first else (min(p.values()) < 0.025 and p[k] < 0.05) for k in p}
    up, down = passed["purr"] and purr["mean"] > 0, passed["meow"] and meow["mean"] < 0
    if (passed["purr"] and purr["mean"] < 0) or (passed["meow"] and meow["mean"] > 0):
        return "contradicted for a call type with the opposite sign"
    return ("supported for both" if up and down else "supported for purrs only" if up
            else "supported for meows only" if down else "inconclusive")


def inspect(path):
    contact, purr, meow = load(path)
    rng, out = np.random.default_rng(SEED), {"cats": len(contact)}
    for name, calls in (("purr", purr), ("meow", meow)):
        keep = usable(contact, calls)
        null = []
        for _ in range(500):  # each cat gets the calls of another cat
            order = rng.permutation(np.flatnonzero(keep))
            moved = calls.copy()
            moved[keep] = calls[order]
            null.append(scores(contact, share(moved), keep)[1].mean())
        out[name] = {"usable": int(keep.sum()), "shuffled_sd": float(np.std(null)),
                     "usable_partner_films": int(usable(contact[:, FILMED_BY_PARTNER], calls[:, FILMED_BY_PARTNER]).sum()),
                     "usable_other_films": int(usable(contact[:, FILMED_BY_OTHER], calls[:, FILMED_BY_OTHER]).sum())}
    out["both"] = int(usable(contact, purr, meow).sum())
    return out


def score(path):
    contact, purr, meow = load(path)
    out = {"purr": one_type(contact, purr), "meow": one_type(contact, meow)}
    out["verdict"] = verdict(out["purr"]["matched"], out["meow"]["matched"])
    keep = usable(contact, purr, meow)
    raw, matched = scores(contact, share(purr) - share(meow), keep)
    out["purr_minus_meow_same_cats"] = {"matched": summary(matched), "raw": summary(raw)}
    for name, calls in (("purr", purr), ("meow", meow)):
        out[f"{name}_partner_films"] = one_type(contact, calls, FILMED_BY_PARTNER)
        out[f"{name}_other_person_films"] = one_type(contact, calls, FILMED_BY_OTHER)
        x = scores(contact, share(calls), usable(contact, calls))[1]
        loo = [np.delete(x, i).mean() for i in range(len(x))]
        out[name]["leave_one_cat_out"] = [float(min(loo)), float(max(loo))]
    return out


if __name__ == "__main__":
    print(json.dumps({"inspect": inspect, "score": score}[sys.argv[1]](sys.argv[2]), indent=1))
