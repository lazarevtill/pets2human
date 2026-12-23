"""T-39: do dog play-sound types still match across dogs when the sound fills the whole 0.3 s
window and durations are matched? Distance-only triplets; nothing is fitted.
Frozen plan: research/runs/2026-12-23-t39-type-triplets-long-sounds.md

    python -I experiments/t39_type_triplets.py DATA_DIR

DATA_DIR holds the S02 files 03, 04 and 05 as for experiments/s02_sound_type_background.py, whose
load(), events(), background() and features() are reused unchanged. The printed JSON is aggregate
only: dates and dogs are numbered by event count. Uses 2 processes.
"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

if not __package__:  # run as a file under -I: put the repository, not the data, on the path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import s02_sound_type_background as t39  # noqa: E402

np = t39.np
SEED, DRAWS, MATCH, MIN_DOGS, BAR = 20261223, 2000, 0.1, 5, 0.55
CLASSES = t39.CLASSES
PAIRS = [(a, b) for a in range(len(CLASSES)) for b in range(len(CLASSES)) if a != b]
BLOCK = 4096  # pair columns scored at a time, to bound memory


def zscore(x):
    """Columns centred and scaled by their population SD over all rows; no labels used."""
    sd = x.std(0)
    sd[sd == 0] = 1
    return (x - x.mean(0)) / sd


def kept_types(y, dog, keep):
    """Types with at least MIN_DOGS dogs among the kept events (the plan's stop rule)."""
    return [c for c in range(len(CLASSES)) if len(set(dog[keep & (y == c)])) >= MIN_DOGS]


def triplets(y, dog, log_length, keep, matched=True, session=None):
    """Per ordered type pair (A, B): anchors (kept events of type A) and every (p, n) with p of type
    A and n of type B from one dog, duration-matched if asked and from one session if given."""
    out = []
    for a, b in PAIRS:
        P, N = [np.zeros(0, int)], [np.zeros(0, int)]
        for j in np.unique(dog[keep]):
            p = np.flatnonzero(keep & (dog == j) & (y == a))
            n = np.flatnonzero(keep & (dog == j) & (y == b))
            ok = np.ones((len(p), len(n)), bool)
            if matched:
                ok &= np.abs(log_length[p][:, None] - log_length[n][None]) <= MATCH
            if session is not None:
                ok &= session[p][:, None] == session[n][None]
            i, k = np.nonzero(ok)
            P.append(p[i])
            N.append(n[k])
        out.append((np.flatnonzero(keep & (y == a)), np.concatenate(P), np.concatenate(N)))
    return out


def tally(dist, trips, dog, date, dog_date, cross_date=False):
    """Score sums and triplet counts per (type pair, anchor date, pair dog). The anchor's dog must
    differ from the pair dog; a triplet scores 1 if d(a, p) < d(a, n), 0.5 on a tie."""
    dates, dogs = int(date.max()) + 1, len(dog_date)
    S, W = np.zeros((len(trips), dates, dogs)), np.zeros((len(trips), dates, dogs))
    for t, (A, P, N) in enumerate(trips):
        onehot_a = np.eye(dates)[date[A]]
        for s in range(0, len(P), BLOCK):
            p, n = P[s:s + BLOCK], N[s:s + BLOCK]
            dp, dn = dist[np.ix_(A, p)], dist[np.ix_(A, n)]
            valid = (dog[A][:, None] != dog[p][None]).astype(float)
            onehot_j = np.eye(dogs)[dog[p]]
            S[t] += onehot_a.T @ (((dp < dn) + 0.5 * (dp == dn)) * valid) @ onehot_j
            W[t] += onehot_a.T @ valid @ onehot_j
    if cross_date:
        same = np.arange(dates)[:, None] == np.asarray(dog_date)[None]
        S[:, same], W[:, same] = 0, 0
    return S, W


def accuracy(S, W, m, dog_date):
    """Balanced accuracy for each row of date multiplicities m: a triplet weighs m[anchor date] x
    m[pair dog's date]; mean within each type pair, then over the type pairs with any weight."""
    md = m[:, dog_date]
    num = np.einsum("ra,tad,rd->rt", m, S, md)
    den = np.einsum("ra,tad,rd->rt", m, W, md)
    per = np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)
    return np.nanmean(per, 1), per


def draws(dates):
    pick = np.random.default_rng(SEED).integers(0, dates, (DRAWS, dates))
    return (pick[..., None] == np.arange(dates)).sum(1).astype(float)


def interval(values):
    return [round(float(v), 4) for v in np.percentile(values, [2.5, 97.5])]


def score(arms, trips, dog, date, dog_date, m, cross_date=False):
    """Point, interval and per-type-pair values per arm, differences V - B and V - D on the same
    draws, and each arm's tally."""
    one = np.ones((1, m.shape[1]))
    out, boot, tallies = {}, {}, {}
    for name, dist in arms.items():
        S, W = tallies[name] = tally(dist, trips, dog, date, dog_date, cross_date)
        point, per = accuracy(S, W, one, dog_date)
        boot[name], per_boot = accuracy(S, W, m, dog_date)
        present = W.sum((1, 2)) > 0
        out["triplets"], out["type_pairs"] = int(W.sum()), int(present.sum())
        out["draws_missing_a_type_pair"] = int(np.isnan(per_boot[:, present]).any(1).sum())
        out[name] = {"accuracy": round(float(point[0]), 4), "ci95": interval(boot[name]),
                     "per_type_pair": {f"{CLASSES[a]}>{CLASSES[b]}": round(float(v), 4)
                                       for (a, b), v, k in zip(PAIRS, per[0], present) if k}}
    for other in ("B", "D"):
        if other in arms:
            out[f"V_minus_{other}"] = {"delta": round(out["V"]["accuracy"] - out[other]["accuracy"], 4),
                                       "ci95": interval(boot["V"] - boot[other])}
    return out, tallies


def detail(W, trips):
    """Triplets, anchors and pair dogs per type pair."""
    return {f"{CLASSES[a]}>{CLASSES[b]}": {"triplets": int(W[t].sum()), "anchors": len(A),
                                           "pair_dogs": int((W[t].sum(0) > 0).sum())}
            for t, ((a, b), (A, _, _)) in enumerate(zip(PAIRS, trips)) if W[t].sum() > 0}


def per_dog(tallies):
    """Per pair dog: V and B balanced over the type pairs it contributes to."""
    W = tallies["V"][1]
    out = []
    for j in range(W.shape[2]):
        den = W[:, :, j].sum(1)
        if den.sum() == 0:
            continue
        row = {k: round(float(np.mean(S[:, :, j].sum(1)[den > 0] / den[den > 0])), 4)
               for k, (S, _) in tallies.items() if k in ("V", "B")}
        out.append({"dog": f"D{j + 1:02d}", "type_pairs": int((den > 0).sum()), **row})
    return out


def verdict(v_ci, vb_ci):
    if v_ci[1] < BAR:
        return "contradicted"
    if v_ci[0] > 0.5 and vb_ci[0] > 0:
        return "supported within scope"
    return "inconclusive"


def support(y, dog, keep):
    return {CLASSES[c]: {"events": int((keep & (y == c)).sum()), "dogs": len(set(dog[keep & (y == c)]))}
            for c in range(len(CLASSES))}


def analyse(y, dog, date, session, length, human, cardioid, vocal, back):
    """dog and date are codes 0, 1, ... numbered by event count; every dog has one date."""
    from scipy.spatial.distance import cdist
    if any(len(set(date[dog == d])) != 1 for d in range(dog.max() + 1)):
        raise ValueError("a dog has more than one date")
    dog_date = np.array([date[dog == d][0] for d in range(dog.max() + 1)])
    log_length = np.log(length)
    long_ = ~(length < t39.WINDOW)
    arms = {"V": cdist(zscore(vocal), zscore(vocal)), "B": cdist(zscore(back), zscore(back)),
            "D": np.abs(log_length[:, None] - log_length[None])}
    vb = {k: arms[k] for k in ("V", "B")}
    types = kept_types(y, dog, long_)
    every = np.isin(y, types)
    L, short = long_ & every, ~long_ & every
    short &= np.isin(y, kept_types(y, dog, short))
    trips = lambda keep, **k: triplets(y, dog, log_length, keep, **k)  # noqa: E731
    primary = trips(L)
    sets = {"primary_matched_long": (arms, primary, False),
            "unmatched_long": (arms, trips(L, matched=False), False),
            "all_events_matched": (arms, trips(every), False),
            "short_only_matched": (arms, trips(short), False),
            "without_human_overlap": (vb, trips(L & ~human), False),
            "shotgun_only": (vb, trips(L & ~cardioid), False),
            "same_session": (vb, trips(L, session=session), False),
            "different_dates": (vb, primary, True)}
    m = draws(int(date.max()) + 1)
    out, first = {}, None
    for name, (use, found, cross) in sets.items():
        out[name], tallies = score(use, found, dog, date, dog_date, m, cross)
        first = first or tallies
    p = out["primary_matched_long"]
    dogs = per_dog(first)
    return {
        "verdict": verdict(p["V"]["ci95"], p["V_minus_B"]["ci95"]),
        "background_informative": bool(p["B"]["ci95"][0] > 0.5),
        "residual_duration_above_bar": bool(p["D"]["ci95"][0] > BAR),
        "types_kept": [CLASSES[c] for c in types],
        "support_long": support(y, dog, L), "support_short": support(y, dog, ~long_ & every),
        "primary_type_pairs": detail(first["V"][1], primary),
        **out,
        "per_pair_dog": dogs,
        "dogs_V_above_half": sum(d["V"] > 0.5 for d in dogs),
        "dogs_V_above_B": sum(d["V"] > d["B"] for d in dogs),
    }


def run(folder):
    sessions = t39.load(folder)
    with Pool(2) as pool:
        measured = pool.map(t39.features, [(folder / "03", s["member"], s["events"]) for s in sessions], 1)
    rows = [(e, k, m) for k, (s, ms) in enumerate(zip(sessions, measured))
            for e, m in zip(s["events"], ms)]
    kept = [(e, k, m) for e, k, m in rows if m is not None]
    col = lambda f: np.array([f(e, sessions[k], m) for e, k, m in kept])  # noqa: E731
    result = analyse(
        col(lambda e, s, m: e[0]), t39.rank(col(lambda e, s, m: s["dog"])),
        t39.rank(col(lambda e, s, m: s["date"])), np.array([k for _, k, _ in kept]),
        col(lambda e, s, m: e[2]), col(lambda e, s, m: e[4]), col(lambda e, s, m: s["cardioid"]),
        col(lambda e, s, m: m[0]), col(lambda e, s, m: m[1]))
    return {"sessions": len(sessions), "dogs": len({s["dog"] for s in sessions}),
            "eligible_with_clean_background": len(rows),
            "dropped_vocal_window_past_recording_end": len(rows) - len(kept), **result}


if __name__ == "__main__":
    if np is None:
        sys.exit("error: install experiments/c01_requirements.txt first")
    print(json.dumps(run(Path(sys.argv[1])), indent=1))
