"""T-86: do units labelled as noise carry the same small activity link as dog units?
Plan: research/runs/2026-12-24-t86-noise-units.md

    python experiments/lexical_noise_units.py DIR OUT.json
    python experiments/lexical_noise_units.py DIR --inspect

DIR holds the pinned canineLexical files outside Git. Counting only: nothing is trained. Loading, placement, link and
null follow #100's harness, imported unchanged. Channel, account, video and sentence names never leave memory.
"""

import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import lexical_frequent_words_heldout as h  # noqa: E402

SEED, TOP, FOLDS, N_BOOT, N_PERM, MARGIN = 20261224, 35, 10, 10_000, 200, 0.005
OTHER_SALTS = (1, 2, 3, 4, 5)


def all_noise(word):
    return all(int(p) in h.NOISE_LABELS for p in word.split("-"))


def ranked(words, count, keep):
    """Ids of the units that pass `keep`, most frequent first, ties by unit string."""
    return sorted((i for i, w in enumerate(words) if count[i] and keep(w)), key=lambda i: (-count[i], words[i]))


def match(noise, dog, count, words):
    """For each noise unit in turn, the unused dog unit closest in count; ties by unit string."""
    free, out = set(dog), []
    for i in noise:
        j = min(free, key=lambda k: (abs(int(count[k]) - int(count[i])), words[k]))
        free.remove(j)
        out.append(j)
    return out


def units(d):
    count = np.bincount(d["occ_word"], minlength=len(d["words"]))
    words = d["words"]
    dog = ranked(words, count, lambda w: not h.noisy(w))
    noise = ranked(words, count, all_noise)[:TOP]
    return {"noise": np.array(noise), "dog": np.array(match(noise, dog, count, words)),
            "noisy_100": np.array(ranked(words, count, h.noisy)[:TOP]), "dog_100": np.array(dog[:TOP])}, count


def folds(d, salt):
    """Per fold: (0 pick / 1 score / -1 neither per sentence, group index inside its side, sizes)."""
    fold = np.array([int(hashlib.sha256(f"{salt}|{k}".encode()).hexdigest()[:16], 16) % FOLDS for k in d["keys"]])
    key = d["sent_key"]
    for f in range(FOLDS):
        side = (fold == f).astype(int)
        rank = np.where(side == 1, np.cumsum(side) - 1, np.cumsum(1 - side) - 1)
        yield (np.where(key >= 0, side[key], -1), np.where(key >= 0, rank[key], -1),
               int((side == 0).sum()), int(side.sum()))


def picks(d, pairs, words, salt):
    """Each unit's best (direction, activity) chosen on the other nine folds, per fold."""
    out = []
    for sh, sg, n_s, _ in folds(d, salt):
        rows, _, dropped = h.rows_for(h.s_side(d, pairs, sh, sg, n_s)[0], words)
        if dropped:
            sys.exit("a unit has no pairs on the picking side")
        out.append(rows)
    return out


def cells(d, pairs, chosen, salt, strata=None):
    """n, a, b as [unit, group] over all groups, each scored only in its own fold."""
    parts = [h.e_cells(d, pairs, sh, sg, n_e, rows, strata)[:3]
             for (sh, sg, _, n_e), rows in zip(folds(d, salt), chosen)]
    return [np.hstack(x) for x in zip(*parts)]


def link(c, w=None):
    """Mean over units of the within-channel link; w = group weights [draw, group]."""
    n, a, b = (x.sum(1) if w is None else w @ x.T for x in c)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.nanmean((a - b) / n, axis=-1)


def weights(n_groups, draws):
    rng = np.random.default_rng(SEED)
    return np.array([np.bincount(rng.integers(0, n_groups, n_groups), minlength=n_groups) for _ in range(draws)], float)


def compare(dog, noise, draws=N_BOOT):
    """Both links and their difference, with 95% intervals over groups drawn together for both."""
    w = weights(dog[0].shape[1], draws)
    a, b = link(dog, w), link(noise, w)
    # The frozen verdict compares interval endpoints strictly against zero and MARGIN.
    def row(x, v):
        return {"link": float(x), "ci95": np.percentile(v, [2.5, 97.5]).tolist()}

    return {"dog": row(link(dog), a), "noise": row(link(noise), b),
            "dog minus noise": row(link(dog) - link(noise), a - b)}


def reported(rows):
    """Keep the five-decimal output format for the published comparisons."""
    return {k: {"link": round(v["link"], 5), "ci95": [round(q, 5) for q in v["ci95"]]}
            for k, v in rows.items()}


def verdict(r):
    lo, hi = r["dog minus noise"]["ci95"]
    if lo > 0:
        return "supported"
    if hi < MARGIN and r["noise"]["ci95"][0] > 0:
        return "contradicted"
    return "inconclusive"


def shuffled(d, chosen, observed, n_perm):
    """Null: whole sentences' activities shuffled inside each channel or account, picks fixed."""
    rng = np.random.default_rng(SEED + 1)
    sent = np.flatnonzero(d["sent_key"] >= 0)
    grp = d["sent_key"][sent]
    home = sent[np.lexsort((sent, grp))]
    null = {k: [] for k in chosen}
    for _ in range(n_perm):
        ctx = np.arange(d["n_sent"])
        ctx[home] = sent[np.lexsort((rng.random(len(sent)), grp))]
        pairs = h.make_pairs(d, np.arange(len(d["occ_word"])), ctx)
        for k, c in chosen.items():
            null[k].append(float(link(cells(d, pairs, c, SEED))))
    return {k: {"null_mean": round(float(np.mean(v)), 5),
                "p_one_sided": round((1 + sum(x >= observed[k] for x in v)) / (n_perm + 1), 4)} for k, v in null.items()}


def load(folder):
    d = h.load(folder)
    return d, h.make_pairs(d, np.arange(len(d["occ_word"])))


def inspect(folder):
    d = h.load(folder)
    u, count = units(d)
    groups = lambda i: len(np.unique(d["sent_key"][d["occ_sent"][d["occ_word"] == i]]))
    return {k: [[d["words"][i], int(count[i]), groups(i)] for i in v] for k, v in u.items()}


def score(folder, n_perm=N_PERM):
    d, pairs = load(folder)
    u, count = units(d)
    chosen = {k: picks(d, pairs, v, SEED) for k, v in u.items()}
    c = {k: cells(d, pairs, v, SEED) for k, v in chosen.items()}
    main = compare(c["dog"], c["noise"])
    decision = verdict(main)
    main = reported(main)
    observed = {k: main[k]["link"] for k in ("dog", "noise")}
    exact = {k: float(link(c[k])) for k in ("dog", "noise")}
    common = np.flatnonzero(count[u["noise"]] <= count[u["dog"]].max())
    size = c["dog"][0].sum(0) + c["noise"][0].sum(0)
    rest = np.arange(len(size)) != size.argmax()
    video = {k: cells(d, pairs, chosen[k], SEED, "video") for k in ("dog", "noise")}
    salts = {}
    for s in OTHER_SALTS:
        x = {k: cells(d, pairs, picks(d, pairs, u[k], s), s) for k in ("dog", "noise")}
        salts[str(s)] = reported(compare(x["dog"], x["noise"], 2000))
    return {"verdict": decision, "units": TOP, "groups": int(len(size)), "seed": SEED, "primary": main,
            "observed": observed, "shuffle": shuffled(d, {k: chosen[k] for k in ("dog", "noise")}, exact, n_perm),
            "secondary": {
                "as #100 worded it": reported(compare(c["dog_100"], c["noisy_100"])),
                "without units more frequent than any dog unit":
                    {"units": len(common), **reported(compare([x[common] for x in c["dog"]], [x[common] for x in c["noise"]]))},
                "video base rates": reported(compare(video["dog"], video["noise"])),
                "without the largest group": reported(compare([x[:, rest] for x in c["dog"]], [x[:, rest] for x in c["noise"]])),
                "other fold draws": salts}}


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("data")
    p.add_argument("out", nargs="?")
    p.add_argument("--inspect", action="store_true")
    args = p.parse_args(argv)
    if args.inspect:
        print(json.dumps(inspect(args.data)))
    elif args.out:
        Path(args.out).write_text(json.dumps(score(args.data), indent=1) + "\n")
    else:
        p.error("OUT.json is required to score")


if __name__ == "__main__":
    main()
