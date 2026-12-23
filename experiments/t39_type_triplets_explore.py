"""T-39 exploratory checks, decided after the independent check of PR #105; not in the frozen plan.
Same events, frozen primary triplets (duration-matched long sounds) and frozen date draws as
experiments/t39_type_triplets.py, whose functions are reused unchanged. Nothing is fitted.

1. Level: V from the two level numbers alone (mean and SD of the 0th cepstral coefficient, the
   overall log mel level) and V from the other 24 numbers, each against the full background B.
2. Any three dogs left out: for each of the 680 sets of three of the 17 dogs, drop every triplet
   whose anchor or pair dog is in the set, then score V, B and V - B with the frozen rule. The range
   covers triplet removal only. Scaling still uses all events and the original date draws stay fixed.
   See the S02 provenance audit (#111) for the microphone question.

    python -I experiments/t39_type_triplets_explore.py DATA_DIR

Aggregate output only; dogs are numbered by event count as in the scored output.
"""
import itertools
import json
import sys
from multiprocessing import Pool
from pathlib import Path

if not __package__:  # run as a file under -I: put the repository, not the data, on the path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import t39_type_triplets as tt  # noqa: E402

np, t39 = tt.np, tt.t39
LEVEL = [0, 13]  # c0 mean and c0 SD: c01.summary gives 13 cepstral means, then 13 SDs
LEFT_OUT = 3


def by_dog(dist, trips, dog, dogs):
    """The harness's tally with anchor dogs in place of anchor dates: (type pair, anchor dog, pair dog)."""
    return tt.tally(dist, trips, dog, dog, np.arange(dogs))


def scores(tallies, keep, m_dog):
    """Point, interval, V - B and frozen verdict. keep is 0/1 per dog, m_dog the frozen draws as
    multiplicities of each dog's date; a triplet weighs its anchor dog's times its pair dog's weight."""
    idx = np.arange(len(keep))
    point = {k: float(tt.accuracy(S, W, keep[None], idx)[0][0]) for k, (S, W) in tallies.items()}
    boot = {k: tt.accuracy(S, W, m_dog * keep, idx)[0] for k, (S, W) in tallies.items()}
    out = {k: {"accuracy": round(point[k], 4), "ci95": tt.interval(boot[k])} for k in tallies}
    out["V_minus_B"] = {"delta": round(point["V"] - point["B"], 4), "ci95": tt.interval(boot["V"] - boot["B"])}
    out["verdict"] = tt.verdict(out["V"]["ci95"], out["V_minus_B"]["ci95"])
    return out


def leave_out(tallies, m_dog, dogs, k=LEFT_OUT):
    """Frozen-rule scores with every set of k dogs left out, and the worst values over the sets."""
    rows = []
    for drop in itertools.combinations(range(dogs), k):
        keep = np.ones(dogs)
        keep[list(drop)] = 0
        rows.append((drop, scores(tallies, keep, m_dog)))
    worst = min(rows, key=lambda r: r[1]["V"]["accuracy"])
    verdicts = [s["verdict"] for _, s in rows]
    return {"sets": len(rows),
            "verdicts": {v: verdicts.count(v) for v in sorted(set(verdicts))},
            "V_point_range": [min(s["V"]["accuracy"] for _, s in rows), max(s["V"]["accuracy"] for _, s in rows)],
            "lowest_V_lower_end": min(s["V"]["ci95"][0] for _, s in rows),
            "lowest_V_minus_B_lower_end": min(s["V_minus_B"]["ci95"][0] for _, s in rows),
            "lowest_V_set": {"dogs_left_out": [f"D{d + 1:02d}" for d in worst[0]], **worst[1]}}


def analyse(y, dog, length, date, vocal, back):
    from scipy.spatial.distance import cdist
    dogs = int(dog.max()) + 1
    dog_date = np.array([date[dog == d][0] for d in range(dogs)])
    long_ = ~(length < t39.WINDOW)
    types = tt.kept_types(y, dog, long_)
    L = long_ & np.isin(y, types)
    # the stop rule cannot drop a type when any three dogs are left out
    assert min(len(set(dog[L & (y == c)])) for c in types) - LEFT_OUT >= tt.MIN_DOGS
    trips = tt.triplets(y, dog, np.log(length), L)
    zv, zb = tt.zscore(vocal), tt.zscore(back)  # over all eligible events, as in the scored run
    rest = [c for c in range(zv.shape[1]) if c not in LEVEL]
    B = by_dog(cdist(zb, zb), trips, dog, dogs)
    arms = {"V_full": zv, "V_level_only": zv[:, LEVEL], "V_without_level": zv[:, rest]}
    tallies = {k: by_dog(cdist(x, x), trips, dog, dogs) for k, x in arms.items()}
    m_dog = tt.draws(int(date.max()) + 1)[:, dog_date]
    every = np.ones(dogs)
    return {"triplets": int(B[1].sum()), "dogs": dogs,
            **{k: scores({"V": t, "B": B}, every, m_dog) for k, t in tallies.items()},
            "any_three_dogs_left_out": leave_out({"V": tallies["V_full"], "B": B}, m_dog, dogs)}


def run(folder):
    sessions = t39.load(folder)
    with Pool(2) as pool:
        measured = pool.map(t39.features, [(folder / "03", s["member"], s["events"]) for s in sessions], 1)
    kept = [(e, s, m) for s, ms in zip(sessions, measured) for e, m in zip(s["events"], ms) if m is not None]
    col = lambda f: np.array([f(e, s, m) for e, s, m in kept])  # noqa: E731
    return analyse(col(lambda e, s, m: e[0]), t39.rank(col(lambda e, s, m: s["dog"])),
                   col(lambda e, s, m: e[2]), t39.rank(col(lambda e, s, m: s["date"])),
                   col(lambda e, s, m: m[0]), col(lambda e, s, m: m[1]))


if __name__ == "__main__":
    if np is None:
        sys.exit("error: install experiments/c01_requirements.txt first")
    print(json.dumps(run(Path(sys.argv[1])), indent=1))
