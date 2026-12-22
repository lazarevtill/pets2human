"""C01 positive control: within a cat, do the 0.4 s handles tell the unfamiliar isolation room
from home? Plan: research/runs/2026-12-22-c01-handles-room-positive-control.md

    python -m experiments.c01_handles_room_control WAV_DIR
    python -m experiments.c01_handles_room_control WAV_DIR --simulate 2000

WAV_DIR holds the CatMeows dataset.zip clips, kept outside Git. The printed JSON is aggregate
only: homes are numbered by clip count and no source identifier appears. --simulate uses the
file names only (clip counts per block) and replaces the audio with synthetic features.
"""

import argparse
import json
import wave
from functools import partial
from multiprocessing import Pool
from pathlib import Path

from experiments import c01_handle_control as c01
from experiments.cat_identity_one_household import tidy, whitener

np = c01.np
if np is not None:
    from scipy.stats import t as student

SEED, LABELINGS, HOME = c01.SEED, 20000, ("B", "F")
STRENGTHS = (0, .3, .45, .6, .75, .9, 1.2, 1.8)  # synthetic room vectors, SD per feature


def layout(rows):
    """Per-clip cat, home, session digit and situation from c01.admit rows."""
    _, cat = np.unique([r[3][0] for r in rows], return_inverse=True)
    _, home = np.unique([r[2] for r in rows], return_inverse=True)
    return cat, home, np.array([int(r[3][2]) for r in rows]), np.array([r[1] for r in rows])


def blocks(cat, session, situation, home=HOME):
    """Block key per clip, (cat * 2 + isolation) * 10 + session; -1 outside I and `home`."""
    keep = np.isin(situation, ("I", *home))
    return np.where(keep, (cat * 2 + (situation == "I")) * 10 + session, -1)


def triplets(keys):
    """Rows (anchor, I block, home block) into sorted block keys. The I and home blocks share
    session v; the anchor is any block of the same cat at another session."""
    where = {k: i for i, k in enumerate(keys)}
    rows = [(where[a], where[k], where[k - 10]) for k in keys if k // 10 % 2 and k - 10 in where
            for a in keys if a // 20 == k // 20 and a % 10 != k % 10]
    return np.array(rows, int).reshape(-1, 3)


def units(keys):
    """Cat x session unit of each block if it holds both places, else the dummy last unit."""
    both = sorted({k // 20 * 10 + k % 10 for k in keys if k // 10 % 2 and k - 10 in set(keys)})
    return np.array([both.index(u) if u in both else len(both) for u in keys // 20 * 10 + keys % 10]), len(both)


def outcomes(means, noise, keys, trip):
    """1 where the anchor is nearer the block of its own place, 0.5 on a tie."""
    a, i, h = trip.T
    d_i = ((means[a] - means[i]) ** 2).sum(1) - noise[i]
    d_h = ((means[a] - means[h]) ** 2).sum(1) - noise[h]
    return np.where(np.isclose(d_i, d_h), .5, (keys[a] // 10 % 2 == 1) == (d_i < d_h))


def evaluate(x, cat, home, session, situation, *, check=HOME, correct=True, labelings=LABELINGS, seed=SEED):
    """Triplet accuracy (cats, then homes, weighted equally), block-label shuffle p and home jackknife."""
    key = blocks(cat, session, situation, check)
    keys = np.unique(key[key >= 0])
    trip = triplets(keys)
    keys = keys[np.unique(trip)]  # blocks of cats with at least one triplet
    trip = triplets(keys)
    block_home = np.array([home[key == k][0] for k in keys])
    scored = np.unique(block_home)
    pooled, z, t = blocks(cat, session, situation), np.zeros_like(x, float), np.zeros(home.max() + 1)
    for h in scored:  # metric and clip noise from the other homes only
        other = home != h
        w = whitener(x[other], cat[other])
        zo = x[other] @ w
        _, b, n = np.unique(pooled[other], return_inverse=True, return_counts=True)
        centre = np.zeros((len(n), x.shape[1]))
        np.add.at(centre, b, zo)
        t[h] = ((zo - (centre / n[:, None])[b]) ** 2).sum() / (len(zo) - len(n))
        z[home == h] = x[home == h] @ w
    member = key[:, None] == keys
    n = member.sum(0)
    means = member.T.astype(float) @ z / n[:, None]
    base = outcomes(means, t[block_home] / n if correct else np.zeros(len(n)), keys, trip)

    trip_cat, trip_home = keys[trip[:, 0]] // 20, block_home[trip[:, 0]]
    per_cat = np.bincount(trip_cat)[trip_cat]
    cats_in_home = np.array([len(np.unique(trip_cat[trip_home == h])) for h in trip_home])
    weight = 1 / per_cat / cats_in_home / len(scored)
    unit, count = units(keys)
    flip = np.random.default_rng(seed).integers(0, 2, (labelings, count + 1)).astype(bool)
    flip[0], flip[:, -1] = False, False  # row 0 is the true labeling; the last unit never swaps
    hits = np.where(base == .5, .5, base != (flip[:, unit[trip[:, 0]]] ^ flip[:, unit[trip[:, 1]]]))
    null = hits @ weight

    per_home = np.array([base[trip_home == h] @ weight[trip_home == h] * len(scored) for h in scored])
    left = (per_home.sum() - per_home) / (len(scored) - 1)
    half = student.ppf(.975, len(scored) - 1) * np.sqrt((len(scored) - 1) * left.var())
    return {"homes": len(scored), "cats": len(np.unique(trip_cat)), "triplets": len(trip), "blocks": len(keys),
            "clips": int(n.sum()), "swappable_units": count,
            "estimate": null[0], "ci95": np.clip([null[0] - half, null[0] + half], 0, 1).tolist(),
            "p": np.mean(null >= null[0] - 1e-12), "null_mean": null[1:].mean(),
            "range_dropping_one_home": [left.min(), left.max()],
            "per_home": dict(zip(scored.tolist(), per_home)),
            "triplets_per_home": dict(zip(scored.tolist(), np.bincount(trip_home)[scored].tolist())),
            "cats_per_home": {int(h): len(np.unique(trip_cat[trip_home == h])) for h in scored},
            "used": member.any(1), "null": null, "base": base, "trip_cat": trip_cat}


def verdict(p, ci):
    if p <= .05 and ci[0] > .5:
        return "handles see place"
    if p > .05 and ci[1] < .75:
        return "handles insensitive to place"
    return "inconclusive"


def clip_features(path):
    out = c01.read(path)  # also checks mono 16-bit 8 kHz
    with wave.open(str(path)) as audio:
        x = np.frombuffer(audio.readframes(audio.getnframes()), "<i2").astype(float)
    out["handle_peak_db"] = c01.peak_db(x[:c01.EDGE], x[-c01.EDGE:])
    return out


def run(folder):
    rows, dropped = c01.admit(folder)
    cat, home, session, situation = layout(rows)
    clips = [clip_features(Path(folder) / r[0]) for r in rows]
    arm = {k: np.array([c[k] for c in clips]) for k in ("handles", "vocal", "handle_peak_db")}
    score = partial(evaluate, cat=cat, home=home, session=session, situation=situation)
    handles = score(arm["handles"])
    if handles["homes"] < 4:
        return {"stopped": "fewer than 4 homes qualify", "homes": handles["homes"]}
    meow = score(arm["vocal"])

    used, is_i = handles["used"], situation == "I"
    clips_in = {h: int((used & (home == h)).sum()) for h in handles["per_home"]}
    # number scored homes by scored clips, then triplets; internal codes never leave this function
    order = sorted(clips_in, key=lambda h: (-clips_in[h], -handles["triplets_per_home"][h], h))
    peak = {h: arm["handle_peak_db"][used & (home == h) & is_i].mean()
            - arm["handle_peak_db"][used & (home == h) & ~is_i].mean() for h in order}

    def public(result):
        return {k: v for k, v in result.items() if k not in ("per_home", "triplets_per_home", "cats_per_home", "used", "null", "base", "trip_cat")}

    return tidy({
        "admitted": len(rows), "dropped_miscoded_duplicates": dropped,
        "verdict": verdict(handles["p"], handles["ci95"]),
        "primary_handles": public(handles), "secondary_meow": public(meow),
        "per_home": [{"id": f"H{i + 1}", "cats": handles["cats_per_home"][h],
                      "triplets": handles["triplets_per_home"][h],
                      "handles": handles["per_home"][h], "meow": meow["per_home"][h],
                      "handle_peak_db_isolation_minus_home": peak[h]} for i, h in enumerate(order)],
        "also_reported": {
            "handles_without_level_t9_features": public(score(arm["handles"][:, 1:])),
            "handles_plain_distance": public(score(arm["handles"], correct=False)),
            "home_food_only": {"handles": public(score(arm["handles"], check=("F",))),
                               "meow": public(score(arm["vocal"], check=("F",)))},
            "home_brushing_only": {"handles": public(score(arm["handles"], check=("B",))),
                                   "meow": public(score(arm["vocal"], check=("B",)))},
            "handle_peak_db_isolation_minus_home_median_over_homes": float(np.median(list(peak.values())))}})


def exploratory(folder):
    """Post hoc, written after the frozen score: other weightings, the lower tail of the null and
    level-only handles. None of it can change the verdict."""
    rows, _ = c01.admit(folder)
    struct = layout(rows)
    clips = [clip_features(Path(folder) / r[0]) for r in rows]
    handles = np.array([c["handles"] for c in clips])
    out = {}
    for name, x in (("handles", handles), ("handles_mean_level_only", handles[:, :1]),
                    ("handle_peak_db_only", np.array([[c["handle_peak_db"]] for c in clips]))):
        r = evaluate(x, *struct)
        out[name] = {"homes_equal": r["estimate"], "ci95": r["ci95"], "p": r["p"],
                     "share_of_labelings_at_or_below": np.mean(r["null"] <= r["null"][0] + 1e-12),
                     "cats_equal": np.mean([r["base"][r["trip_cat"] == c].mean() for c in np.unique(r["trip_cat"])]),
                     "triplets_equal": r["base"].mean()}
    return tidy(out)


def simulated(seed, struct, strength, labelings=2000, dims=26, block_sd=.7):
    """One synthetic study on the real block structure: cat, block and clip noise, plus a random
    isolation-room vector per home of SD `strength` per feature; then random scale and rotation."""
    cat, home, session, situation = struct
    rng = np.random.default_rng([SEED, seed, int(strength * 1000)])
    _, b = np.unique(blocks(cat, session, situation), return_inverse=True)
    x = (rng.normal(size=(cat.max() + 1, dims))[cat] + block_sd * rng.normal(size=(b.max() + 1, dims))[b]
         + rng.normal(size=(len(cat), dims)) + strength * rng.normal(size=(home.max() + 1, dims))[home]
         * (situation == "I")[:, None])
    x = x * np.exp(rng.normal(0, .7, dims)) @ np.linalg.qr(rng.normal(size=(dims, dims)))[0]
    out = []
    for correct in (True, False):
        r = evaluate(x, cat, home, session, situation, correct=correct, labelings=labelings, seed=rng.integers(2 ** 32))
        out += [r["estimate"], r["p"], *r["ci95"]]
    return out


def simulate(struct, studies, mapper=map):
    table = {}
    for s in STRENGTHS:
        a = np.array(list(mapper(partial(simulated, struct=struct, strength=s), range(studies))))
        call = [verdict(p, (lo, hi)) for p, lo, hi in a[:, 1:4]]
        table[f"room strength {s}"] = tidy({
            "mean_accuracy": a[:, 0].mean(), "handles see place": call.count("handles see place") / studies,
            "handles insensitive to place": call.count("handles insensitive to place") / studies,
            "inconclusive": call.count("inconclusive") / studies, "p<=0.05": (a[:, 1] <= .05).mean(),
            "plain_distance_mean_accuracy": a[:, 4].mean(), "plain_distance_p<=0.05": (a[:, 5] <= .05).mean()})
    return table


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--simulate", type=int, metavar="STUDIES", help="synthetic power table; reads names only")
    parser.add_argument("--exploratory", action="store_true", help="post hoc checks added after scoring")
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/c01_requirements.txt first\n")
    if args.simulate:
        structure = layout(c01.admit(args.folder)[0])
        with Pool(2) as pool:
            print(json.dumps(simulate(structure, args.simulate, partial(pool.map, chunksize=16)), indent=1))
    else:
        print(json.dumps(exploratory(args.folder) if args.exploratory else run(args.folder), indent=1))
