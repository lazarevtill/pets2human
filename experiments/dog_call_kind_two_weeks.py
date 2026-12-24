"""Do dogs differ consistently in their kind of call, bark or whine, over up to two weeks? T-131's number, a third
shelter (S433)

    python -m experiments.dog_call_kind_two_weeks inspect finalData.csv   # counts only, sessions of one dog never compared
    python -m experiments.dog_call_kind_two_weeks score finalData.csv     # once, after the plan is pushed

finalData.csv is in pone.0224252.s001.rar of the figshare record (needs numpy). Only the dog's number and the bark and
whine columns of sessions 2 to 7 are used; session 1 has no bark column. Output holds totals only.
"""
import csv
import hashlib
import io
import json
import math
import sys
from pathlib import Path

import numpy as np

MD5 = "bb080200301f75027cf6086c92609179"
SEED, DRAWS, FOUND = 20261224, 10000, 0.44  # FOUND: T-131's number
SESSIONS = range(2, 8)  # filmed two or three days apart


def value(text):
    """A share of the minute, or nan if the dog was not filmed. Anything else stops the run."""
    if text.strip() in ("", "NA"):
        return math.nan
    try:
        x = float(text)
    except ValueError:
        x = math.nan
    if not 0 <= x <= 1:
        raise SystemExit(f"not a share: {text!r}")
    return x


def table(rows):
    """Dogs x sessions of bark and whine shares. The file repeats a dog on several lines; its lines must agree."""
    head = [h.strip() for h in rows[0]]
    names = [[f"Kennel{s}.{c}" for s in SESSIONS] for c in ("Barking", "Whining")]
    if any(head.count(n) != 1 for n in ["ID"] + names[0] + names[1]):
        raise SystemExit("a needed column is missing or occurs twice")
    columns = [[head.index(n) for n in group] for group in names]
    dogs = {}
    for r in rows[1:]:
        if not r[head.index("ID")].strip():
            raise SystemExit("a line without a dog's number")
        line = tuple(tuple(r[i].strip() for i in c) for c in columns)
        if dogs.setdefault(r[head.index("ID")], line) != line:
            raise SystemExit("two lines of one dog differ")
    return tuple(np.array([[value(v) for v in line[k]] for line in dogs.values()]) for k in (0, 1))


def load(path):
    raw = Path(path).read_bytes()
    if hashlib.md5(raw).hexdigest() != MD5:
        raise SystemExit("not the pinned file")
    return table(list(csv.reader(io.StringIO(raw.decode("utf-8-sig")))))


def label(bark, whine):
    """T-131's label: 1 for more whining than barking, 0 for more barking, nan for a tie, silence or no video. Shares are
    whole intervals of one video, 12 or a few less, so a real difference is never below 1/24."""
    gap = whine - bark
    size = np.abs(gap)
    if ((size > 1e-6) & (size < 1 / 24)).any():
        raise SystemExit("a difference smaller than one interval")
    return np.where(gap > 1e-6, 1.0, np.where(gap < -1e-6, 0.0, np.nan))


def pairs(kind, near=1, far=5):
    """Per dog: pairs of its sessions `near` to `far` apart, how many agree, how many of their members are whining (as
    pairs), and its share of whining sessions (nan without any call)."""
    n, out = len(kind), {k: np.zeros(len(kind)) for k in ("pairs", "agree", "whining")}
    out["share"] = np.full(n, np.nan)
    for i in range(n):
        k = np.flatnonzero(np.isfinite(kind[i]))
        if len(k):
            out["share"][i] = kind[i, k].mean()
            a, b = np.triu_indices(len(k), 1)
            use = (k[b] - k[a] >= near) & (k[b] - k[a] <= far)
            a, b = kind[i, k[a[use]]], kind[i, k[b[use]]]
            out["pairs"][i], out["agree"][i], out["whining"][i] = len(a), (a == b).sum(), (a + b).sum() / 2
    return out


def rows(q, drawn=None):
    """For every row of `drawn` (how often each dog is drawn; default: each once), per dog: agreement of its pairs, and
    the agreement if one of the two came from another drawn dog; copies of the dog itself never count."""
    n = len(q["pairs"])
    drawn = np.ones((1, n)) if drawn is None else drawn
    known, s = np.isfinite(q["share"]), np.nan_to_num(q["share"])
    size = (drawn @ known)[:, None] - drawn * known
    p = np.divide((drawn @ s)[:, None] - drawn * s, size, out=np.full(size.shape, np.nan), where=size > 0)
    m = np.where(q["pairs"] > 0, q["pairs"], np.nan)
    return np.where(np.isfinite(p), q["agree"] / m, np.nan), (q["whining"] * p + (q["pairs"] - q["whining"]) * (1 - p)) / m


def matched_rows(kind, drawn=None):
    """As `rows`, but the other dog's call comes from the same session as the call it replaces: for a pair of sessions A
    and B, the dog's call in A against the other dogs' calls in B, and its call in B against theirs in A."""
    n = len(kind)
    drawn = np.ones((1, n)) if drawn is None else drawn
    known, x = np.isfinite(kind), np.nan_to_num(kind)
    size, top = drawn @ known, drawn @ x  # draws x sessions
    agree, chance = np.full(drawn.shape, np.nan), np.full(drawn.shape, np.nan)
    for i in range(n):
        k = np.flatnonzero(known[i])
        a, b = np.triu_indices(len(k), 1)
        if not len(a):
            continue
        left = size[:, k] - drawn[:, [i]]
        p = np.divide(top[:, k] - drawn[:, [i]] * x[i, k], left, out=np.full(left.shape, np.nan), where=left > 0)
        same = lambda own, other: np.where(x[i, k[own]] == 1, p[:, other], 1 - p[:, other])
        c = (same(a, b) + same(b, a)) / 2  # draws x pairs; nan where nobody else called in a session
        ok = np.isfinite(c)
        count = np.where(ok.any(1), ok.sum(1), np.nan)
        agree[:, i] = (ok * (x[i, k[a]] == x[i, k[b]])).sum(1) / count
        chance[:, i] = np.where(ok, c, 0).sum(1) / count
    return agree, chance


def number(q, drawn=None):
    """T-131's number over the pooled comparison dogs."""
    return score_of(*rows(q, drawn), drawn)


def score_of(a, c, drawn=None):
    """T-131's (agreement - chance) / (1 - chance), each averaged over drawn dogs. nan if undefined."""
    k = np.where(np.isfinite(a), 1.0 if drawn is None else drawn, 0)
    total = np.where(k.sum(1) > 0, k.sum(1), np.nan)
    a, c = (k * np.nan_to_num(a)).sum(1) / total, (k * np.nan_to_num(c)).sum(1) / total
    return (a - c) / np.where(1 - c > 1e-9, 1 - c, np.nan)


def summary(table):
    """`table(drawn)` gives agreement and chance per dog, as `rows` and `matched_rows` do."""
    a, c = (x[0] for x in table(None))
    used, real = int(np.isfinite(a).sum()), float(score_of(a[None], c[None])[0])
    if used < 5 or not np.isfinite(real):
        return {"dogs": used, "number": None, "ci": None}
    n = len(a)
    value = lambda drawn: score_of(*table(drawn), drawn)
    boot = value(np.random.default_rng(SEED).multinomial(n, np.full(n, 1 / n), DRAWS).astype(float))
    loo = value(1 - np.eye(n)[np.isfinite(a)])
    return {"dogs": used, "agreement": float(np.nanmean(a)), "agreement_between_dogs": float(np.nanmean(c)), "number": real,
            "ci": [float(x) for x in np.nanquantile(boot, [.025, .975])], "resamples_without_a_value": int(np.isnan(boot).sum()),
            "leave_one_dog_out": [float(np.nanmin(loo)), float(np.nanmax(loo))]}


def verdict(s, matched=None):
    """Use the amended reporting rule when the session-matched comparison is supplied."""
    if s["number"] is None or s["resamples_without_a_value"] > DRAWS / 100:
        return "insufficient"
    lo, hi = s["ci"]
    if lo > 0:
        if matched is not None:
            if matched["number"] is None or matched["resamples_without_a_value"] > DRAWS / 100:
                return "insufficient"
            if matched["ci"][0] <= 0:
                return "not shown once sessions are matched"
        return "dogs differ consistently over the sessions (dog, kennel or coder)"
    return "not found: half of T-131's number is excluded" if hi < FOUND / 2 else "inconclusive"


SETS = {"primary": {}, "next_session": {"far": 1}, "two_or_more_sessions_apart": {"near": 2}, "three_or_more_sessions_apart": {"near": 3}}


def inspect(path):
    bark, whine = load(path)
    kind = label(bark, whine)
    count = lambda q: {"dogs": int((q["pairs"] > 0).sum()), "pairs": int(q["pairs"].sum())}
    return {"dogs": len(kind), "filmed_per_session": np.isfinite(bark).sum(0).tolist(), "mostly_whining": int((kind == 1).sum()),
            "mostly_barking": int((kind == 0).sum()), "sets": {k: count(pairs(kind, **v)) for k, v in SETS.items()}}


def score(path):
    kind = label(*load(path))
    pooled = lambda q: summary(lambda drawn: rows(q, drawn))
    out = {k: pooled(pairs(kind, **v)) for k, v in SETS.items()}
    out["other_dogs_from_the_same_sessions"] = summary(lambda drawn: matched_rows(kind, drawn))
    return {"verdict": verdict(out["primary"], out["other_dogs_from_the_same_sessions"]), **out}


if __name__ == "__main__":
    print(json.dumps({"inspect": inspect, "score": score}[sys.argv[1]](sys.argv[2]), indent=1))
