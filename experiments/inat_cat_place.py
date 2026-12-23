"""Does quiet background match the same cat recorder across dates recorded at distant places? (T-9, place)
Plan: research/runs/2026-12-23-t9-inat-cat-place.md (frozen in eb4d070, PR #88)

    python -m experiments.inat_cat_place CACHE_DIR YAMNET_DIR OUT_DIR

PR #77's harness (experiments.inat_background_recorder) runs unchanged on S88. Then only date pairs whose two dates
lie more than 1 km apart (far) or within 0.2 km (near) enter its swap test. Coordinates come from the private
observation pages in CACHE_DIR and never leave this process. OUT_DIR is private and outside Git (the harness's
features, near copies and credits, plus level.json). The printed JSON is aggregate only. Nothing is fitted.
"""

import argparse
import json
import math
from collections import defaultdict
from itertools import combinations
from multiprocessing import Pool
from pathlib import Path

from experiments import inat_background_recorder as harness
from experiments.cat_identity_one_household import RATE, framed, whitener

np = harness.np
PLAN = "research/runs/2026-12-23-t9-inat-cat-place.md"
PAGES = {"page_001.json": "7e98b724901b6d87278e111136aea1e256dd89fed1060482d42903eb3eec7a69",
         "page_002.json": "da9cbe4ca02f7949f2c00a50973ee1b1023e336f8ee74efd4520fe5f1af22472"}
LICENCES = {"cc0", "cc-by", "cc-by-nc", "cc-by-sa", "cc-by-nc-sa"}
FAR, NEAR, SPREAD = 1.0, 0.2, 0.2  # km
GAP = (30, 730)  # days, check 1
ALL_PAIRS_77 = 0.7696  # #77's corrected primary; the unchanged harness must reproduce it


def km(p, q):
    """Great-circle (haversine) distance in km between two (lat, lon) points in degrees."""
    (a, b), (c, d) = (map(math.radians, x) for x in (p, q))
    h = math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2
    return 2 * 6371.0088 * math.asin(min(1., math.sqrt(h)))


def eligible(o):
    """The frozen place rule for one observation."""
    if (o.get("license_code") not in LICENCES or o.get("obscured") is not False
            or o.get("geoprivacy") not in (None, "open") or o.get("taxon_geoprivacy") not in (None, "open")):
        return False
    acc = o.get("positional_accuracy")
    return (acc is None or acc <= 1000) and bool(o.get("location"))


def places(cache, rows):
    """Sound ID -> (lat, lon) for the sounds of place-eligible observations. Private."""
    obs = {}
    for name, digest in PAGES.items():
        path = Path(cache) / "observations" / name
        if harness.sha256(path) != digest:
            raise SystemExit(f"{name} differs from the pinned query")
        obs.update({o["id"]: o for o in json.loads(path.read_text())["results"]})
    out = {}
    for r in rows:
        o = obs.get(int(r["observation_id"]))
        if o is not None and eligible(o):
            out[int(r["sound_id"])] = tuple(float(v) for v in o["location"].split(","))
    return out


def block_places(records, keys, where):
    """Place of each block, or None: every background recording placed and none more than 0.2 km apart."""
    pts = defaultdict(list)
    for r in records:
        if r["background"] is not None:
            pts[r["observer"], r["day"]].append(where.get(r["id"]))
    out = []
    for k in keys:
        p = pts[k]
        ok = p and all(p) and all(km(a, b) <= SPREAD for a, b in combinations(p, 2))
        out.append((float(np.median([a for a, _ in p])), float(np.median([b for _, b in p]))) if ok else None)
    return out


def pair_class(place):
    """Block x block: 2 far (> 1 km), 1 near (<= 0.2 km), 0 between or unplaced."""
    cls = np.zeros((len(place),) * 2, int)
    for a, b in combinations(range(len(place)), 2):
        if place[a] is not None and place[b] is not None:
            d = km(place[a], place[b])
            cls[a, b] = cls[b, a] = 2 if d > FAR else 1 if d <= NEAR else 0
    return cls


def c0(*segments):
    """T-9's `summary` cepstra, coefficient 0 only, per frame: (1/sqrt 20) x sum of log(mel band + 1)."""
    mel = np.linspace(*(2595 * np.log10(1 + np.array([100, 3800]) / 700)), 22)
    edge, freq = 700 * (10 ** (mel / 2595) - 1), np.arange(129)[:, None] * RATE / 256
    bank = np.clip(np.minimum((freq - edge[:-2]) / np.diff(edge)[:-1],
                              (edge[2:] - freq) / np.diff(edge)[1:]), 0, None)
    power = [np.abs(np.fft.rfft(framed(s - s.mean()) * np.hanning(200), 256)) ** 2 for s in segments]
    return np.log(np.concatenate(power) @ bank + 1).sum(1) / np.sqrt(20)


def measure_level(path):
    """Check 3: mean c0 over the harness's own background frames; None below the harness's 2.0 s."""
    try:
        x16 = harness.decode(path, 16000)[0]
        x8 = np.round(np.clip(harness.decode(path, 8000)[0], -1, 1) * 32767)
    except Exception as error:
        return {"error": type(error).__name__}
    k = np.flatnonzero(harness.masks(x8, harness.yamnet(x16))[0])
    if len(k) < harness.NEED["background"]:
        return {"level": None}
    return {"level": float(c0(*(x8[80 * j:80 * j + 200] for j in k)).mean())}


def difference(vectors, near, far, order, rng):
    """Near minus far; each draw applies one set of observer multiplicities, over either arm's observers, to both."""
    if len(near) == 0 or len(far) == 0:
        return {"estimable": False}
    seen = np.unique(np.r_[near[:, :2].ravel(), far[:, :2].ravel()])
    arms = []
    for rows in (near, far):
        acc, defined = harness.pair_matrix(harness.correct(vectors, order[:1], rows)[0], rows)
        k = np.searchsorted(seen, np.unique(rows[:, :2]))
        A, D = np.zeros((len(seen),) * 2), np.zeros((len(seen),) * 2, bool)
        A[np.ix_(k, k)], D[np.ix_(k, k)] = acc, defined
        arms.append((A, D))
    m = harness.bootstrap(seen, rng)
    draws = harness.resampled(*arms[0], m) - harness.resampled(*arms[1], m)
    ones = np.ones((1, len(seen)))
    estimate = harness.resampled(*arms[0], ones)[0] - harness.resampled(*arms[1], ones)[0]
    # no more estimable than either arm (swap_test's 5 observer pairs); added after the independent check of #88
    ok = all(len(np.unique(r[:, :2], axis=0)) >= 5 for r in (near, far))
    return {"estimable": ok, "observers": len(seen), "estimate": float(estimate),
            "ci95": np.nanpercentile(draws, [2.5, 97.5]).tolist()}


def arms(vectors, rows, far, near, order, rng):
    """Far, near and near minus far, in that bootstrap order."""
    f = harness.swap_test(vectors, rows[far], order, rng)
    n = harness.swap_test(vectors, rows[near], order, rng)
    return f, n, difference(vectors, rows[near], rows[far], order, rng)


def verdict(far, near):
    lo, hi = far["ci95"]
    if lo > .5 and far["p"] <= .05:
        return "supported within scope (place is not needed for the match)"
    if lo <= .5 <= hi and hi <= .6 and near.get("ci95", [0])[0] > .5:
        return "contradicted (the room carries the match)"
    return "inconclusive"


def score_place(records, metric, where):
    """Everything after feature extraction. `records`: scored-observer recordings after near copies, with id,
    observer, day, fmt, background and level; `metric`: the never-scored recordings; `where`: sound ID -> place."""
    rng = np.random.default_rng(harness.SEED)
    W = {a: whitener(np.array([m[a] for m in metric if m[a] is not None]),
                     np.zeros(sum(m[a] is not None for m in metric))) for a in ("background", "level")}
    keys, vectors = harness.blocks(records, "background", W["background"])
    level_keys, levels = harness.blocks(records, "level", W["level"])
    if level_keys != keys:
        raise SystemExit("level and background blocks differ")
    order = harness.shuffles(len(keys), rng)  # drawn first, as in #77, so the orders equal #77's
    rows = harness.matchings(keys)
    place = block_places(records, keys, where)
    cls = pair_class(place)
    ci, cj = cls[rows[:, 2], rows[:, 3]], cls[rows[:, 4], rows[:, 5]]
    far, near = (ci == 2) & (cj == 2), (ci == 1) & (cj == 1)

    day = np.array([d for _, d in keys])
    who, pairs, gaps = defaultdict(set), defaultdict(int), defaultdict(list)
    for a, b in combinations(range(len(keys)), 2):
        if keys[a][0] == keys[b][0]:
            c = "far" if cls[a, b] == 2 else "near" if cls[a, b] == 1 else "neither"
            who[c].add(keys[a][0])
            pairs[c] += 1
            gaps[c].append(abs(day[b] - day[a]))
    out = {"place_arms": {
        "blocks": len(keys), "observers": len({o for o, _ in keys}),
        "blocks_with_place": sum(p is not None for p in place),
        "observers_with_far_pair": len(who["far"]), "observers_with_near_pair": len(who["near"]),
        "observers_with_both": len(who["far"] & who["near"]), "date_pairs": dict(pairs),
        "date_gap_days_p10_p50_p90": {c: np.percentile(g, [10, 50, 90]).tolist() for c, g in gaps.items() if g}}}
    if len(who["far"]) < 10:
        out["verdict"] = "inconclusive (stop rule: fewer than 10 observers with a far date pair)"
        return out

    f, n, d = arms(vectors, rows, far, near, order, rng)
    out["primary_far"], out["secondary_near"], out["near_minus_far"] = harness.public(f), harness.public(n), d
    out["verdict"] = verdict(f, n)
    fmt = defaultdict(set)
    for r in records:
        if r["background"] is not None:
            fmt[r["observer"], r["day"]].add(r["fmt"])
    gi, gj = day[rows[:, 3]] - day[rows[:, 2]], day[rows[:, 5]] - day[rows[:, 4]]
    band = (gi >= GAP[0]) & (gi <= GAP[1]) & (gj >= GAP[0]) & (gj <= GAP[1])
    checks = {}
    for name, v, keep in (("date_gap_band_30_730_days", vectors, band),
                          ("same_format", vectors, harness.same_format(keys, fmt, rows)),
                          ("level_only", levels, np.ones(len(rows), bool))):
        f, n, d = arms(v, rows, far & keep, near & keep, order, rng)
        checks[name] = {"far": harness.public(f), "near": harness.public(n), "near_minus_far": d}
    out["checks"] = checks
    return out


def run(cache, yamnet_dir, out_dir, workers=2):
    from experiments import inat_background_recorder_explore as explore  # needs numpy at import

    cache, out_dir = Path(cache), Path(out_dir)
    full = harness.run(cache, yamnet_dir, out_dir, workers)  # #77 unchanged: features.json, near_copies.json
    if abs(full["primary_background"]["estimate"] - ALL_PAIRS_77) > 1e-4:
        raise SystemExit(f"the unchanged harness gives {full['primary_background']['estimate']}, not #77's 0.770")
    rows, _ = harness.admit(cache)
    where = places(cache, rows)
    level_file = out_dir / "level.json"
    if not level_file.exists():
        with Pool(workers, initializer=harness._load, initargs=(str(yamnet_dir),)) as pool:
            level_file.write_text(json.dumps(pool.map(measure_level, [cache / r["sound_file"] for r in rows],
                                                      chunksize=2)))
    measured = json.loads(level_file.read_text())
    level = {int(r["sound_id"]): m.get("level") for r, m in zip(rows, measured)}
    decodable = {int(r["sound_id"]) for r, m in zip(rows, measured) if "error" not in m}
    records, metric, copies = explore.load(cache, out_dir)
    for r in records + metric:
        r["level"] = None if level.get(r["id"]) is None else np.array([level[r["id"]]])
    kept = [r for r in records if r["id"] not in copies]
    out = {"plan": PLAN, "seed": harness.SEED,
           "all_pairs_77_unchanged": {k: full[k] for k in ("admitted", "background_arm", "primary_background")},
           "place_eligible_sounds": len(where), "of_distinct_files": len(rows),  # 415; includes the 2 undecodable
           "place_eligible_decodable": len(where.keys() & decodable), "of_decodable": len(decodable),
           **score_place(kept, metric, where)}
    return harness.tidy(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("cache", type=Path)
    parser.add_argument("yamnet", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    a = parser.parse_args()
    result = run(a.cache, a.yamnet, a.out, a.workers)
    (a.out / "place_result.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
