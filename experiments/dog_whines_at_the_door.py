"""While the owner is away, do a dog's whines fall in the same episodes as its time at the door? (S429)

    python -m experiments.dog_whines_at_the_door inspect Database.CSV   # counts only, calls never joined to the door
    python -m experiments.dog_whines_at_the_door score Database.CSV     # once, after the plan is pushed

Database.CSV is the Zenodo file (needs numpy). Output holds totals only.
"""
import csv
import hashlib
import io
import json
import re
import sys
from pathlib import Path

import numpy as np

MD5 = "05169901897a24600a25bccb4b6362bd"
SEED, DRAWS = 20261224, 10000
AWAY = [2, 4, 5]  # episodes 3 (stranger), 5 (alone) and 6 (stranger); the owner is there in 1, 2, 4 and 7
COLUMNS = {"whines": "whining/yelping F", "barks": "barking F", "door": "door sniffing D", "door_visits": "door sniffing F",
           "moving": "locomotion D", "escape": "escape attempts F"}


def number(s):
    """A count or a time. The file has no blank fields; one would mean "not recorded", never zero."""
    s = s.strip().replace(",", ".")
    if not re.fullmatch(r"\d+(\.\d+)?", s):
        raise SystemExit(f"not a count or a time: {s!r}")
    return float(s)


def table(rows):
    """{name: dogs x 7 episodes}; the file writes the episode as Ep1, Ep 2 or eP1."""
    head, body = rows[0], [r for r in rows[1:] if r and r[0].strip()]
    out = {}
    for name, stem in COLUMNS.items():
        where = [[i for i, h in enumerate(head) if re.fullmatch(re.escape(stem) + rf"\s*ep\s*{e}\s*", h.strip(), re.I)]
                 for e in range(1, 8)]
        if any(len(w) != 1 for w in where):
            raise SystemExit(f"cannot find the seven columns of {stem}")
        out[name] = np.array([[number(r[w[0]]) for w in where] for r in body])
    return out


def load(path):
    raw = Path(path).read_bytes()
    if hashlib.md5(raw).hexdigest() != MD5:
        raise SystemExit("not the pinned file")
    text = raw.decode("latin-1")
    return table(list(csv.reader(io.StringIO(text), csv.Sniffer().sniff(text.splitlines()[0], ";,\t"))))


def shares(x):
    total = x.sum(1, keepdims=True)
    return np.divide(x, total, out=np.zeros_like(x), where=total > 0)


def overlap(calls, other, episodes):
    """For the dogs with both, m[i, j]: the share of dog j's `other` that lies in the episode of a random call of dog i."""
    c, o = shares(calls[:, episodes]), shares(other[:, episodes])
    use = (c.sum(1) > 0) & (o.sum(1) > 0)
    return c[use] @ o[use].T


def centred(m, k):
    """For every row of k (how often each dog is drawn): the mean over drawn dogs of the own share minus the mean share
    of the other drawn dogs. Copies of a dog are not other dogs. What all dogs share over the episodes drops out."""
    own, n = np.diag(m), k.sum(1, keepdims=True)
    rest = n - k
    with np.errstate(divide="ignore", invalid="ignore"):
        gap = own - (k @ m.T - k * own) / rest
    return np.where((rest > 0).all(1), (k * np.where(k > 0, gap, 0)).sum(1) / n[:, 0], np.nan)


def summary(m):
    """Interval from resampled dogs, the other dogs taken from the same resample; p from giving every dog the course of a
    random dog."""
    n = len(m)
    if n < 2:
        return {"dogs": n, "mean": None, "ci": None, "p": None}
    rng, everyone = np.random.default_rng(SEED), np.ones((1, n))
    real = float(centred(m, everyone)[0])
    boot = centred(m, rng.multinomial(n, np.full(n, 1 / n), DRAWS).astype(float))
    lo, hi = np.nanquantile(boot, [.025, .975])
    rows = np.arange(n)
    null = np.array([m[rows, rng.permutation(n)].mean() for _ in range(DRAWS)])
    away = abs(np.diag(m).mean() - null.mean())
    x = np.diag(m) - (m.sum(1) - np.diag(m)) / (n - 1)
    without = centred(m, 1 - np.eye(n)) if n > 2 else [np.nan]
    return {"dogs": n, "mean": real, "ci": [float(lo), float(hi)], "above_zero": int((x > 1e-9).sum()),
            "below_zero": int((x < -1e-9).sum()),
            "p": float((1 + (np.abs(null - null.mean()) >= away - 1e-12).sum()) / (1 + DRAWS)),
            "leave_one_dog_out": [float(np.min(without)), float(np.max(without))]}


def compare(d, calls, other, episodes=AWAY):
    return summary(overlap(d[calls], d[other], episodes))


def verdict(s):
    if s["mean"] is None:
        return "insufficient"
    lo, hi = s["ci"]
    if s["p"] < 0.05 and (lo > 0 or hi < 0):
        return "supported: whines fall with time at the door" if lo > 0 else "contradicted: whines fall away from the door"
    return "inconclusive"


def inspect(path):
    d, rng = load(path), np.random.default_rng(SEED)
    out = {"dogs": len(d["whines"])}
    for calls in ("whines", "barks"):
        for other in ("door", "moving", "escape"):
            m = overlap(d[calls], d[other], AWAY)
            off = [m[np.arange(len(m)), (np.arange(len(m)) + k) % len(m)].mean() for k in range(1, len(m))]
            out[f"{calls}_and_{other}"] = {"dogs": len(m), "spread_with_other_dogs_course": float(np.std(off))}
    w = d["whines"][:, AWAY]
    out["dogs_whining_in_1_2_3_of_the_episodes"] = [int(((w > 0).sum(1) == k).sum()) for k in (1, 2, 3)]
    return out


def score(path):
    d = load(path)
    out = {"primary": compare(d, "whines", "door")}
    out["verdict"] = verdict(out["primary"])
    out["door_visits_instead_of_time"] = compare(d, "whines", "door_visits")
    out["all_seven_episodes"] = compare(d, "whines", "door", list(range(7)))
    out["whines_and_moving"] = compare(d, "whines", "moving")
    out["whines_and_escape_attempts"] = compare(d, "whines", "escape")
    out["barks_and_door"] = compare(d, "barks", "door")
    out["barks_and_moving"] = compare(d, "barks", "moving")
    return out


if __name__ == "__main__":
    print(json.dumps({"inspect": inspect, "score": score}[sys.argv[1]](sys.argv[2]), indent=1))
