"""C01 within one cat: does a brushing or food meow block match the same situation in another
session better than the other situation, and better than the handles of the same clips?
Frozen plan: research/runs/2026-12-22-c01-within-cat-bf-sessions.md

    python -m experiments.c01_within_cat_bf WAV_DIR --power   # pre-score power, file names only
    python -m experiments.c01_within_cat_bf WAV_DIR           # the single scored run

WAV_DIR holds the CatMeows dataset.zip clips, kept outside Git. The printed JSON is aggregate
only: no file name, cat or owner code, per-cat value or feature appears.
"""

import argparse
import json
from itertools import combinations
from pathlib import Path

from experiments.c01_handle_control import admit, read
from experiments.cat_identity_one_household import tidy, whitener

try:
    import numpy as np
    from scipy.stats import t as student
except ImportError:  # the offline CI has no third-party packages; the design still runs
    np = None

SEED, DRAWS, MIN_HOMES = 20261221, 20000, 4
POWER_ROWS = [  # name, meow cue, handles cue (within-cat SD), extra block noise SD
    ("no cue", 0, 0, 0), ("meow cue 0.5 SD", .5, 0, 0), ("meow cue 1 SD", 1, 0, 0),
    ("no cue, session noise", 0, 0, .5), ("meow cue 0.5 SD, session noise", .5, 0, .5),
    ("meow cue 1 SD, session noise", 1, 0, .5), ("same 1 SD cue in both arms", 1, 1, 0),
    ("meow cue 2 SD", 2, 0, 0), ("meow cue 3 SD", 3, 0, 0)]  # last two added before scoring, see record


def design(rows):
    """B and F blocks (home, cat, situation, session) from admitted C01 rows, with the pairs
    (a cat and session with both situations), triplets and squares built on them.

    A triplet is (anchor, B at v, F at v, pair of the anchor's session or -1, pair at v); a square
    is (B at u, F at u, B at v, F at v, pair u, pair v). Indices point into blocks and pairs.
    """
    blocks = sorted({(owner, key[0], label, key[2]) for _, label, owner, key in rows if label in "BF"})
    at = {b: k for k, b in enumerate(blocks)}
    pairs = sorted({(h, c, v) for h, c, _, v in blocks if (h, c, "B", v) in at and (h, c, "F", v) in at})
    unit = {p: k for k, p in enumerate(pairs)}
    triplets = [(k, at[h, c, "B", v], at[h, c, "F", v], unit.get((h, c, u), -1), unit[h, c, v])
                for h, c, v in pairs for k, (h2, c2, _, u) in enumerate(blocks) if (h2, c2) == (h, c) and u != v]
    squares = [(at[h, c, "B", u], at[h, c, "F", u], at[h, c, "B", v], at[h, c, "F", v], unit[h, c, u], unit[h, c, v])
               for (h, c, u), (h2, c2, v) in combinations(pairs, 2) if (h, c) == (h2, c2)]
    return blocks, pairs, triplets, squares


def home_weights(items, blocks):
    """One row per home: items weigh equally within a cat, cats equally within the home."""
    who = [blocks[i[0]][:2] for i in items]
    homes = sorted({h for h, _ in who})
    out = np.zeros((len(homes), len(items)))
    for k, (h, c) in enumerate(who):
        out[homes.index(h), k] = 1 / who.count((h, c)) / len({c2 for h2, c2 in set(who) if h2 == h})
    return out


def hits(z, items, is_b):
    """1 if the item points the right way, 0.5 on a tie. Triplets have five fields, squares six."""
    i = np.array(items).T
    if len(i) == 5:  # anchor closer to the block of its own situation
        gap = (z[i[0]] * (z[i[1]] - z[i[2]])).sum(1)
        right = (gap > 0) == is_b[i[0]]
    else:  # (a_B - a_F).(b_B - b_F) > 0
        gap = ((z[i[0]] - z[i[1]]) * (z[i[2]] - z[i[3]])).sum(1)
        right = gap > 0
    return np.where(np.abs(gap) < 1e-9, .5, right)


def patterns(units, rng, draws=DRAWS):
    """Row 0 keeps the true labels; each other row swaps B and F within some pairs."""
    if 2 ** units <= draws:
        return ((np.arange(2 ** units)[:, None] >> np.arange(units)) & 1).astype(bool)
    return np.vstack([np.zeros((1, units), bool), rng.random((draws, units)) < .5])


def null_scores(hit, items, weight, swaps):
    """Swapping a pair's labels reverses every item whose two ends see an odd number of swaps."""
    i = np.array(items).T
    swaps = np.hstack([swaps, np.zeros((len(swaps), 1), bool)])  # column -1: an unpaired anchor
    turned = swaps[:, i[-2]] ^ swaps[:, i[-1]]
    return np.where(turned, 1 - hit, hit) @ weight


def jackknife(home_scores, low):
    """Equal-weight mean of homes, delete-one-home t interval and the range dropping one home."""
    n, est = len(home_scores), home_scores.mean()
    left = (home_scores.sum() - home_scores) / (n - 1)
    half = student.ppf(.975, n - 1) * np.sqrt((n - 1) * left.var())
    return est, np.clip([est - half, est + half], low, 1).tolist(), [left.min(), left.max()]


def score(z_meow, z_handles, items, blocks, swaps):
    is_b = np.array([b[2] == "B" for b in blocks])
    m = home_weights(items, blocks)
    hit = [hits(z, items, is_b) for z in (z_meow, z_handles)]
    null = [null_scores(h, items, m.mean(0), swaps) for h in hit]
    out = {"homes": len(m), "cats": len({blocks[i[0]][:2] for i in items}), "items": len(items)}
    for name, h, n in (("meow", hit[0], null[0]), ("handles", hit[1], null[1]),
                       ("difference", hit[0] - hit[1], null[0] - null[1])):
        est, ci, spread = jackknife(m @ h, -1 if name == "difference" else 0)
        out[name] = {"estimate": est, "ci95": ci, "p": np.mean(n >= n[0] - 1e-12),
                     "range_dropping_one_home": spread}
    return out


def verdict(primary):
    meow, diff = primary["meow"], primary["difference"]
    if max(meow["p"], diff["p"]) <= .05:
        return "supported within scope"
    if meow["ci95"][1] < .75 or diff["ci95"][1] < 0:
        return "contradicted"
    return "inconclusive"


def counts(rows, blocks, pairs, triplets, squares):
    used = {blocks[k][:2] for t in triplets for k in t[:3]}
    return {"admitted_clips": len(rows), "bf_blocks": len(blocks), "pairs": len(pairs),
            "triplet_cats": len(used), "triplet_homes": len({h for h, _ in used}), "triplets": len(triplets),
            "triplet_clips": sum(1 for _, s, o, k in rows if s in "BF" and (o, k[0]) in used),
            "square_cats": len({blocks[q[0]][:2] for q in squares}),
            "square_homes": len({blocks[q[0]][0] for q in squares}), "squares": len(squares)}


def block_vectors(x, rows, blocks):
    """Whiten each home with the other homes' clips (all situations), average per block, then
    centre each cat on the mean of its own B and F blocks (no labels used)."""
    owner, cat = np.array([r[2] for r in rows]), np.array([r[3][0] for r in rows])
    where = {b: k for k, b in enumerate(blocks)}
    block = np.array([where.get((r[2], r[3][0], r[1], r[3][2]), -1) for r in rows])
    z = np.zeros((len(blocks), x.shape[1]))
    for h in {b[0] for b in blocks}:
        w = whitener(x[owner != h], cat[owner != h])
        for k in (k for k, b in enumerate(blocks) if b[0] == h):
            z[k] = x[block == k].mean(0) @ w
    return centre(z, block_cats(blocks))


def block_cats(blocks):
    ids = {c: k for k, c in enumerate(sorted({b[:2] for b in blocks}))}
    return np.array([ids[b[:2]] for b in blocks])


def centre(z, cat):
    """Subtract each cat's unweighted mean over its blocks."""
    total = np.zeros((cat.max() + 1, z.shape[1]))
    np.add.at(total, cat, z)
    return z - (total / np.bincount(cat)[:, None])[cat]


def simulate(blocks, sizes, triplets, units, row, studies, draws=2000, seed=0):
    """Synthetic block means at the real counts, already whitened (clip noise SD 1)."""
    _, meow_cue, handles_cue, block_sd = row
    rng = np.random.default_rng([SEED, seed])
    cat = block_cats(blocks)
    side = np.array([.5 if b[2] == "B" else -.5 for b in blocks])[:, None]
    out = []
    for _ in range(studies):
        z = []
        for cue, dims in ((meow_cue, 27), (handles_cue, 26)):
            way = rng.normal(size=(cat.max() + 1, dims))
            way /= np.linalg.norm(way, axis=1, keepdims=True)
            z.append(centre(rng.normal(size=(cat.max() + 1, dims))[cat] + cue * side * way[cat]
                            + block_sd * rng.normal(size=(len(blocks), dims))
                            + rng.normal(size=(len(blocks), dims)) / np.sqrt(sizes)[:, None], cat))
        r = score(*z, triplets, blocks, patterns(units, rng, draws))
        out.append((r["meow"]["estimate"], r["meow"]["p"] <= .05, verdict(r)))
    acc, sig, v = zip(*out)
    return {"meow_accuracy_mean": np.mean(acc), "p_meow_le_0.05": np.mean(sig),
            **{k: np.mean([x == k for x in v]) for k in ("supported within scope", "contradicted", "inconclusive")}}


def power(folder, studies=1000, draws=2000):
    rows, _ = admit(folder)
    blocks, pairs, triplets, squares = design(rows)
    size = {b: 0 for b in blocks}
    for _, s, o, k in rows:
        if s in "BF":
            size[o, k[0], s, k[2]] += 1
    sizes = np.array([size[b] for b in blocks])
    return tidy({"counts": counts(rows, blocks, pairs, triplets, squares), "studies_per_row": studies,
                 "null_patterns_per_study": draws, "rows": [
                     {"row": r[0], "meow_cue_sd": r[1], "handles_cue_sd": r[2], "block_noise_sd": r[3],
                      **simulate(blocks, sizes, triplets, len(pairs), r, studies, draws, seed)}
                     for seed, r in enumerate(POWER_ROWS)]})


def run(folder):
    rows, dropped = admit(folder)
    blocks, pairs, triplets, squares = design(rows)
    n = counts(rows, blocks, pairs, triplets, squares)
    if n["triplet_homes"] < MIN_HOMES:
        return {"counts": n, "verdict": "underpowered: fewer than 4 homes, not scored"}
    clips = [read(Path(folder) / r[0]) for r in rows]
    z = [block_vectors(np.array([c[arm] for c in clips]), rows, blocks) for arm in ("vocal", "handles")]
    swaps = patterns(len(pairs), np.random.default_rng(SEED))
    primary = score(*z, triplets, blocks, swaps)
    return tidy({"dropped_miscoded_duplicates": dropped, "counts": n, "null_patterns": len(swaps),
                 "verdict": verdict(primary), "primary_p": max(primary["meow"]["p"], primary["difference"]["p"]),
                 "primary_triplets": primary, "secondary_squares": score(*z, squares, blocks, swaps)})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--power", action="store_true", help="pre-score power from file-name counts only")
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install numpy and scipy first\n")
    print(json.dumps(power(args.folder) if args.power else run(args.folder), indent=1))
