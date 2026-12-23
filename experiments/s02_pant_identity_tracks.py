"""T-40: does a dog's pant profile from one of the recorder's two tracks fit its later pants on the other track?

Run from the repository root with S02's files 03, 04, 05, 07 in INPUTS and the raw tracks of
`python -m experiments.d01_second_track fetch INPUTS RAW` in RAW:

  python -m experiments.s02_pant_identity_tracks inspect INPUTS RAW   # who is eligible; no features
  python -m experiments.s02_pant_identity_tracks score INPUTS RAW > result.json

The plan is research/runs/2026-12-24-t40-pant-identity-across-microphones.md. Windows, features, pair
accuracy and intervals are T-40's (experiments/s02_pant_identity.py). Output holds aggregates only.
"""

import argparse
import json
import zipfile
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly

from experiments import d01_second_track as st
from experiments import s02_pant_identity as t40

ARMS, TRACKS = ("vocal", "background"), ("shotgun", "second")


def events(inputs, raw, features=True):
    """One row per kept pant: dog, session number, date, human overlap, {arm: {track: 25 values}}."""
    rows = []
    with zipfile.ZipFile(inputs / "04") as tables:
        first = {Path(p).name.split(".")[0]: p for p in tables.namelist()
                 if "FirstLayer" in p and not p.startswith("__MACOSX") and p.endswith((".Table", ".txt"))}
        for dog, s, shotgun, second, table, info in st.sessions(inputs, raw):
            if not st.usable(info):
                continue
            stem = Path(s.wav).stem
            reviewed, early = t40.table(table), t40.table(tables.read(first[stem]))
            spans = [(float(r["tmin"]), float(r["tmax"])) for r in reviewed]
            busy = spans + [(float(r["Begin Time (s)"]), float(r["End Time (s)"])) for r in early]
            pants = [a for a, r in zip(spans, reviewed) if (r["tier"].strip(), r["text"].strip()) == ("calls", "Pant")]
            human = [a for a, r in zip(spans, reviewed) if r["text"].strip() == "Human"]
            kept = t40.windows(pants, busy, human, len(shotgun) / st.RATE)
            low = [resample_poly(x * 32768, 1, 3) for x in (shotgun, second)] if features else None
            for a, b, g, n, h in kept:
                cuts = dict(vocal=(a, b), background=(g, g + n))
                rows.append((dog, int(stem.rsplit("_", 1)[1]), s.day, h, {
                    arm: {t: t40.summary(x[round(p * t40.RATE):round(q * t40.RATE)]) for t, x in zip(TRACKS, low)}
                    for arm, (p, q) in cuts.items()} if features else None))
    return rows


def eligible(rows):
    """T-40's rule on the usable sessions: at least 5 events in a dog's first and in its later sessions together."""
    start = {d: min(r[1] for r in rows if r[0] == d) for d in {r[0] for r in rows}}
    per = {d: [sum(r[0] == d and (r[1] == start[d]) == first for r in rows) for first in (True, False)] for d in start}
    dogs = sorted(d for d in per if min(per[d]) >= t40.MIN_EVENTS)
    return dogs, [r for r in rows if r[0] in dogs], start, [per[d] for d in dogs]


def inspect(inputs, raw):
    dogs, rows, _, per = eligible(events(inputs, raw, features=False))
    day = {r[0]: r[2] for r in rows}
    a, b = np.triu_indices(len(dogs), 1)
    return dict(dogs=len(dogs), dates=len(set(day.values())), pairs=len(a), same_date_pairs=sum(day[dogs[i]] == day[dogs[j]] for i, j in zip(a, b)),
                first_session_events=sum(p[0] for p in per), later_events=sum(p[1] for p in per), fewest_events=min(map(min, per)))


def scores(features, dog, first, date, draws=t40.DRAWS):
    """features: arm -> track -> (events x 25). Pair accuracies with profile and test on the same or on different tracks."""
    n = dog.max() + 1
    rng = np.random.default_rng(t40.SEED)
    resample = rng.integers(0, n, (draws, n))
    perms = np.vstack([np.arange(n), rng.random((draws, n)).argsort(1)])  # row 0: the true profiles
    null = {}
    for arm in ARMS:
        z = {}
        for t, x in features[arm].items():  # each track is scaled with its own first-session events
            sd = x[first].std(0)
            z[t] = (x - x[first].mean(0)) / np.where(sd > 0, sd, 1)
        m = {(p, q): t40.tensor(z[p][first], dog[first], z[q][~first], dog[~first], n)[0] for p in TRACKS for q in TRACKS}
        p, q = TRACKS
        null[arm, "across"] = t40.pair_scores((m[p, q] + m[q, p]) / 2, perms)
        null[arm, "within"] = t40.pair_scores((m[p, p] + m[q, q]) / 2, perms)
        for key, value in m.items():
            null[arm, "{} to {}".format(*key)] = t40.pair_scores(value, perms)
    kinds = list(dict.fromkeys(k for _, k in null))
    for kind in kinds:
        null["difference", kind] = null["vocal", kind] - null["background", kind]
    null["vocal", "within minus across"] = null["vocal", "within"] - null["vocal", "across"]
    a, b = np.triu_indices(n, 1)
    same = np.array([date[i] == date[j] for i, j in zip(a, b)])
    out = {}
    for (arm, kind), s in null.items():
        boot = t40.bootstrap(s[0], resample)
        out.setdefault(kind, {})[arm] = dict(
            mean=s[0].mean(), ci95=np.nanpercentile(boot, [2.5, 97.5]).tolist(), p_one_sided=np.mean(s.mean(1) >= s[0].mean() - 1e-12),
            same_date_pairs=s[0][same].mean() if same.any() else None)
    main = out["across"]["difference"]
    return dict(verdict=verdict(main["ci95"], main["p_one_sided"]), dogs=int(n), pairs=len(a), same_date_pairs=int(same.sum()), **out)


def verdict(ci, p):
    if ci[0] > 0 and p <= .05:
        return "supported"
    return "contradicted" if ci[1] <= 0 else "inconclusive"


def score(inputs, raw):
    dogs, rows, start, _ = eligible(events(inputs, raw))
    day = {r[0]: r[2] for r in rows}
    features = {arm: {t: np.array([r[4][arm][t] for r in rows]) for t in TRACKS} for arm in ARMS}
    return scores(features, np.array([dogs.index(r[0]) for r in rows]), np.array([r[1] == start[r[0]] for r in rows]), [day[d] for d in dogs])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("inspect", "score"))
    parser.add_argument("inputs", type=Path)
    parser.add_argument("raw", type=Path)
    args = parser.parse_args()
    run = dict(inspect=inspect, score=score)[args.command]
    print(json.dumps(t40.tidy(run(args.inputs, args.raw)), indent=1, allow_nan=False))


if __name__ == "__main__":
    main()
