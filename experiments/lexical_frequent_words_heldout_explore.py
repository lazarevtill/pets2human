"""Exploratory checks for the T-86 frequent-words run, chosen after the scored run (decide nothing).

    python -I experiments/lexical_frequent_words_heldout_explore.py DIR OUT.json

X1, held-out paper-like pick: on S only, the 200 most frequent non-noisy words, each with its
    best S pair; the 35 with the highest S CS; scored on E.
X2, in-sample paper-like pick (leak benchmark for Table 7): the same pick made once on all joined
    occurrences (every channel, account and AudioSet sentence, as the paper's corpus); scored on E.
X3, largest group out: for each word, its E group with the most pairs of that word is removed
    (chosen on pair counts, not on the outcome); W35 and Table 7 rescored.
X4, in-sample ceiling (added after the independent check of PR #100): the S-picked W35 pairs
    scored within-channel on S itself, the half used to pick them.
The scored harness is imported unchanged. Aggregate output only.
"""

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))  # our own module, not the data folder
import lexical_frequent_words_heldout as t  # noqa: E402

TOP_FREQ = 200


def pick(d, cs, ranked):
    """Top 35 by best-pair CS among the 200 most frequent non-noisy words; ties by word string."""
    rows, val, _ = t.rows_for(cs, np.array(ranked[:TOP_FREQ]))
    order = sorted(range(len(val)), key=lambda j: (-val[j], d["words"][rows[0][j]]))[:t.TOP]
    return tuple(x[order] for x in rows), val[order]


def drop_largest(cells):
    """Zero each row's E group with the most pairs of that row."""
    n, a, b, ga, gt = (x.copy() for x in cells)
    top = n.argmax(1)
    for x in (n, a, b, ga, gt):
        x[np.arange(len(x)), top] = 0
    return n, a, b, ga, gt


def swap_halves(sh):
    """S becomes E and E becomes S; sentences in neither half stay out."""
    return np.where(sh >= 0, 1 - sh, -1)


def main(folder, out):
    d = t.load(folder)
    pairs = t.make_pairs(d, np.arange(len(d["occ_word"])))
    wid = {w: i for i, w in enumerate(d["words"])}
    ranked, _ = t.frequency(d)
    po, cls, before, after = pairs
    cs_all = t.pooled_cs(t.table(d["occ_word"][po], cls, before, after, len(d["words"])))
    x2_rows, x2_val = pick(d, cs_all, ranked)
    t7_ids = {wid[w]: set(t.class_ids(d, v)) for w, v in t.T7.items()}
    x2_words = x2_rows[0].tolist()
    x2_info = {"words_in_table7": sum(w in t7_ids for w in x2_words),
               "pairs_matching_a_table7_activity": sum(w in t7_ids and int(c) in t7_ids[w]
                                                       for w, c in zip(x2_words, x2_rows[2])),
               "cs_all_min_median": [round(float(x2_val.min()), 4), round(float(np.median(x2_val)), 4)],
               "words": [d["words"][w] for w in x2_words]}
    w35 = np.array([wid[w] for w in t.W35])
    t7 = np.array(list(t7_ids))
    t7_allowed = [t.class_ids(d, v) for v in t.T7.values()]
    runs = {k: [] for k in ("X1_heldout_paper_pick", "X2_insample_paper_pick", "X3_W35_largest_group_out",
                            "X3_T7_largest_group_out", "X4_W35_on_S_insample")}
    x1_overlap, x1_above = [], []
    for salt in t.SALTS:
        sh, sg, n_s, n_e = t.split(d, salt)
        cs, _, _ = t.s_side(d, pairs, sh, sg, n_s)
        s_ranked, _ = t.frequency(d, np.flatnonzero(sh[d["occ_sent"]] == 0))
        x1_rows, x1_val = pick(d, cs, s_ranked)
        x1_overlap.append(sum(int(w) in t7_ids for w in x1_rows[0]))
        x1_above.append(int((x1_val > 0.07).sum()))
        runs["X1_heldout_paper_pick"].append(t.score(t.e_cells(d, pairs, sh, sg, n_e, x1_rows), x1_val))
        runs["X2_insample_paper_pick"].append(t.score(t.e_cells(d, pairs, sh, sg, n_e, x2_rows), x2_val))
        for name, words, allowed in (("W35", w35, None), ("T7", t7, t7_allowed)):
            rows, val, _ = t.rows_for(cs, words, allowed)
            runs[f"X3_{name}_largest_group_out"].append(
                t.score(drop_largest(t.e_cells(d, pairs, sh, sg, n_e, rows)), val))
            if name == "W35":
                runs["X4_W35_on_S_insample"].append(
                    t.score(t.e_cells(d, pairs, swap_halves(sh), sg, n_s, rows), val))
        print("salt", salt, json.dumps({k: t.public(v[-1]) for k, v in runs.items()}), flush=True)
    res = {
        "exploratory": True,
        "note": "chosen after the scored run; decides nothing; the frozen rule is applied for reference only",
        "X1_table7_words_picked_per_salt": x1_overlap,
        "X1_picked_words_with_s_cs_above_0.07_per_salt": x1_above,
        "X2_pick": x2_info,
        "rule_applied_to": {k: t.decide(v) for k, v in runs.items()},
        "draws": {k: {str(s): t.public(x) for s, x in zip(t.SALTS, v)} for k, v in runs.items()},
    }
    Path(out).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:3])
