"""Do cats in an unfamiliar room call more while exploring than the clock alone predicts? (S420)

    python -m experiments.cat_calls_while_exploring inspect DIR   # counts only, calls never joined to behaviours
    python -m experiments.cat_calls_while_exploring score DIR     # once, after the plan is pushed

DIR holds BehaviouralTestPWCW.RData and BehaviouralTestHH.RData (needs numpy and pyreadr). Output holds totals only.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

MD5 = {"BehaviouralTestPWCW": "3b2447f79d3f05b2e165df2aad151019",
       "BehaviouralTestHH": "cc50f0de22810f066b8e25c47e23fd33"}
CALL, EXPLORE, SIT, CONTACT = "Vocalizando", "Explorando", "Sentado", "Contato"
ROOM, OBJECT, PERSON = "Open field", "Novel object", "Unknown human"
MIN_CALLS, SHARE = 5, (0.1, 0.9)
MARGIN, SEED, DRAWS = 0.1, 20261224, 10000


def load(folder, name):
    """{stage: {cat: {behaviour: [(start, stop)]}}}, seconds from the first coded event of that stage."""
    import pyreadr
    path = Path(folder) / f"{name}.RData"
    if hashlib.md5(path.read_bytes()).hexdigest() != MD5[name]:
        raise SystemExit(f"{name}: not the pinned file")
    d = pyreadr.read_r(str(path))[name].rename(columns={"Subject": "subject"})
    out = {}
    for (stage, cat), g in d.groupby(["subject", "CatId"]):
        a, b = g["Start (s)"].astype(float), g["Stop (s)"].astype(float)
        cats = out.setdefault(stage, {}).setdefault(cat, {"span": (a.min(), b.max())})
        for k, s, e in zip(g["Behavior"], a - a.min(), b - a.min()):
            cats.setdefault(k, []).append((s, e))
    return out


def inside(t, bouts):
    t = np.asarray(t, float)
    return np.any([(t >= a) & (t < b) for a, b in bouts], axis=0) if bouts else np.zeros(t.shape, bool)


def cat(rec, state):
    """Call times, stage length, bouts of `state`, share of the stage in it."""
    length = rec["span"][1] - rec["span"][0]
    bouts = rec.get(state, [])
    return np.sort([a for a, _ in rec.get(CALL, [])]), length, bouts, sum(b - a for a, b in bouts) / length


def eligible(cats, state):
    keep = {}
    for k, rec in cats.items():
        calls, _, _, share = cat(rec, state)
        if len(calls) >= MIN_CALLS and SHARE[0] <= share <= SHARE[1]:
            keep[k] = rec
    return keep


def excess(calls, length, bouts):
    """Share of calls inside the bouts minus the share of the first `length` seconds they fill."""
    filled = sum(max(0.0, min(b, length) - max(a, 0.0)) for a, b in bouts) / length
    return inside(calls, bouts).mean() - filled


def per_cat(cats, state, shift=None):
    """Own excess, and own excess minus the mean excess of the same calls on every other cat's timeline.
    The second removes whatever all cats share by the clock: they explore less, and may call less, as time passes."""
    raw, matched = [], []
    for k in eligible(cats, state):
        calls, length, bouts, _ = cat(cats[k], state)
        if shift is not None:
            calls = (calls + shift.uniform(0, length)) % length
        others = [excess(calls[calls < min(length, o_len)], min(length, o_len), o_bouts)
                  for j in cats if j != k for _, o_len, o_bouts, _ in [cat(cats[j], state)]
                  if (calls < o_len).any()]
        raw.append(excess(calls, length, bouts))
        matched.append(raw[-1] - np.mean(others))
    return np.array(raw), np.array(matched)


def summary(x, seed=SEED):
    rng = np.random.default_rng(seed)
    boot = x[rng.integers(0, len(x), (DRAWS, len(x)))].mean(1)
    flips = (rng.choice([-1, 1], (DRAWS, len(x))) * x).mean(1)
    return {"cats": len(x), "mean": float(x.mean()), "ci": [float(q) for q in np.quantile(boot, [.025, .975])],
            "above_zero": int((x > 0).sum()),
            "p": float((1 + (np.abs(flips) >= abs(x.mean()) - 1e-12).sum()) / (1 + DRAWS))}


def verdict(s):
    lo, hi = s["ci"]
    if lo > 0:
        return "supported: more calls while exploring"
    if hi < 0:
        return "contradicted: fewer calls while exploring"
    return "no link larger than the margin" if -MARGIN < lo and hi < MARGIN else "inconclusive"


def only(cats, a, b):
    """The timeline cut down to the seconds coded `a` or `b`, joined end to end."""
    out = {}
    for k, rec in cats.items():
        bouts = sorted([(s, e, a) for s, e in rec.get(a, [])] + [(s, e, b) for s, e in rec.get(b, [])])
        new, at = {a: [], b: [], CALL: []}, 0.0
        for s, e, what in bouts:
            new[CALL] += [(at + (c - s), at + (c - s)) for c, _ in rec.get(CALL, []) if s <= c < e]
            new[what].append((at, at + e - s))
            at += e - s
        if at:
            out[k] = {**new, "span": (0.0, at)}
    return out


def coders(one, two, step=0.5):
    """Agreement of the two coders on the same cats and video clock: exploring (kappa), and calls within 1 s."""
    a, b, hit, total = [], [], 0, [0, 0]
    for k in set(one) & set(two):
        lo, hi = max(one[k]["span"][0], two[k]["span"][0]), min(one[k]["span"][1], two[k]["span"][1])
        t = np.arange(lo, hi, step)
        a.append(inside(t - one[k]["span"][0], one[k].get(EXPLORE, [])))
        b.append(inside(t - two[k]["span"][0], two[k].get(EXPLORE, [])))
        x = np.array([s for s, _ in one[k].get(CALL, [])]) + one[k]["span"][0]
        y = np.array([s for s, _ in two[k].get(CALL, [])]) + two[k]["span"][0]
        total = [total[0] + len(x), total[1] + len(y)]
        hit += int((np.abs(x[:, None] - y[None]).min(1) <= 1).sum()) if len(x) and len(y) else 0
    a, b = np.concatenate(a), np.concatenate(b)
    chance = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return {"cats": len(set(one) & set(two)), "exploring_share": [float(a.mean()), float(b.mean())],
            "kappa": float(((a == b).mean() - chance) / (1 - chance)), "calls": total,
            "first_coder_calls_matched_within_1s": hit}


def pair(cats, state):
    raw, matched = per_cat(cats, state)
    return {"clock_matched": summary(matched), "raw": summary(raw)}


def inspect(folder):
    """Eligibility, and the spread of the primary score when each call train is moved by a random shift."""
    one, rng = load(folder, "BehaviouralTestPWCW"), np.random.default_rng(SEED)
    out = {f"{stage} / {state}": len(eligible(one[stage], state))
           for stage, state in ((ROOM, EXPLORE), (OBJECT, EXPLORE), (PERSON, CONTACT))}
    out["exploring versus sitting"] = len(eligible(only(one[ROOM], EXPLORE, SIT), EXPLORE))
    null = [per_cat(one[ROOM], EXPLORE, rng)[1].mean() for _ in range(200)]
    return {"eligible": out, "shifted_mean": float(np.mean(null)), "shifted_sd": float(np.std(null))}


def score(folder):
    one, two = load(folder, "BehaviouralTestPWCW"), load(folder, "BehaviouralTestHH")
    out = {"primary": pair(one[ROOM], EXPLORE)}
    out["verdict"] = verdict(out["primary"]["clock_matched"])
    x = per_cat(one[ROOM], EXPLORE)[1]
    out["primary"]["leave_one_cat_out"] = [float(min(np.delete(x, i).mean() for i in range(len(x)))),
                                           float(max(np.delete(x, i).mean() for i in range(len(x))))]
    out["exploring_versus_sitting"] = pair(only(one[ROOM], EXPLORE, SIT), EXPLORE)
    out["novel_object_stage"] = pair(one[OBJECT], EXPLORE)
    out["contact_with_unknown_person"] = pair(one[PERSON], CONTACT)
    out["coders_open_field"] = coders(one[ROOM], two[ROOM])
    return out


if __name__ == "__main__":
    print(json.dumps({"inspect": inspect, "score": score}[sys.argv[1]](sys.argv[2]), indent=1))
