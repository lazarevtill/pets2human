"""T-86 follow-up: do the 35 most frequent canineLexical dog "words" keep their best activity link
inside held-out channels and accounts, over 21 split draws?
Plan: research/runs/2026-12-23-t86-frequent-words-heldout.md

    python -I experiments/lexical_frequent_words_heldout.py DIR OUT.json
    python -I experiments/lexical_frequent_words_heldout.py DIR --reproduce-only

DIR holds the pinned canineLexical files outside Git. Nothing is trained or tuned: Causality
Strength (CS) is a count statistic. The measures, split hash, salts and seeds follow #86's frozen
plan and code (read, not imported); Algorithm 1 follows the authors' `analysis2`
(UTA-ACL2/canineLexical, MIT). The output is aggregate only: channel, account, video and sentence
names never leave memory.
"""

import argparse
import csv
import gzip
import hashlib
import json
import platform
import re
import sys
import time
from pathlib import Path

import numpy as np

REVISION = "5ed2fb99fa8caf3f88bea519fec8435aeff22537"
PINNED = {
    "words/word_occurrences.csv.gz": "40f5b7b1b32dbfa1a591ac9db3eb906aedd7ee92fae8bfaa05f9df2e5a1b2d4a",
    "activity/train_activity.jsonlines": "167368250a4851a01524eeafca529ec8c5274c3dc11f904e656817334d84748a",
    "words/train_audio.dat": "722db9d9f0a3d23c6340e222b43c22eebf869561bc98937e9e72693ce0ba3ec2",
}
SEED = 20261223
SALTS = [SEED] + list(range(1, 21))
N_CLASSES = 16
# Upstream notice for the noise phone IDs from UTA-ACL2/canineLexical (65f3c757).
# MIT License
#
# Copyright (c) 2024 Arlington Computational Linguistic Lab
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
# Noise phone labels from the authors' evaluation/phone_durations.py and get_top100 (MIT, 65f3c757).
NOISE_LABELS = frozenset({4, 10, 20, 23, 24, 32, 37, 39, 50, 52, 53, 54, 65, 71, 72, 78, 79,
                          82, 85, 87, 89, 108, 109, 114, 119, 120, 122, 134, 137})
TOP, BAR, MIN_EVAL, MAJORITY = 35, 0.02, 20, 11
N_BOOT, N_PERM, N_COMP = 2000, 200, 1000
COMP_RANKS = (36, 105)  # comparator pool: non-noisy frequency ranks, inclusive

# Frozen in the plan (af47645), from outcome-blind frequency counts.
W35 = ("113 133 139 127 2 68 103 44 38 112 13 73 123 136 115 132 69 97 30 110 55 99 91 121 104 "
       "18 101 14 48 0 62 84 28 94 35").split()
# Table 7 of Wang et al. (2024), "Top 35 words (CS >0.07) and their associated activities".
T7 = {
    "59-124-11": ["standing"], "113-59-124": ["standing"], "124-11-104": ["standing"],
    "27-91": ["standing", "sitting"], "110-31": ["standing"], "124-11": ["standing", "walking"],
    "59-124-74": ["standing"], "11-104": ["standing"], "7-42-22": ["laying down"],
    "91-131": ["standing"], "59-124": ["standing"], "27": ["standing"], "46-3": ["laying down"],
    "116-46-3": ["laying down"], "128": ["sitting", "begging for food"],
    "92-36": ["sitting", "begging for food"], "7-42-51": ["laying down"],
    "34": ["playing with human"], "81-4-81": ["sitting", "taking shower"],
    "61-70": ["begging for food"], "125": ["walking"], "36": ["sitting", "begging for food"],
    "5-70": ["sitting", "begging for food"], "38-135": ["laying down"],
    "113-59-83-17": ["laying down"], "59-74-130": ["standing"],
    "57-92": ["sitting", "begging for food"], "56": ["sitting", "playing with human"],
    "51-22": ["laying down"], "12-36": ["sitting"], "98": ["playing with human"],
    "136": ["standing"], "126-4-126": ["playing with human"], "66": ["standing"],
    "83-9-16": ["begging for food"],
}
ALIAS = {"taking shower": "taking a shower"}
# #86's published values for its strongest-CS set (its scored JSON for 20261223, its after-check
# JSON for salts 1 to 20): salt -> (M_S, M_pooled on E, M_within on E, M_within 95% low, high).
PUBLISHED_86 = {
    20261223: (0.1472, 0.0125, 0.0021, -0.0088, 0.0104),
    1: (0.1358, 0.0354, 0.0177, -0.0065, 0.0506), 2: (0.1476, 0.0102, -0.0042, -0.0211, 0.0254),
    3: (0.1292, 0.0611, 0.0194, 0.0011, 0.0382), 4: (0.1321, 0.0179, 0.0081, -0.0006, 0.0262),
    5: (0.1166, 0.038, 0.016, 0.0021, 0.0249), 6: (0.1085, 0.0086, 0.0108, 0.0007, 0.0235),
    7: (0.1331, 0.0211, -0.0001, -0.0117, 0.0148), 8: (0.1316, 0.0144, 0.0081, -0.0062, 0.0248),
    9: (0.1611, 0.0159, -0.0003, -0.0115, 0.0197), 10: (0.1224, 0.0231, 0.0132, -0.0041, 0.0578),
    11: (0.1153, 0.0074, -0.0013, -0.0126, 0.0126), 12: (0.128, 0.0214, 0.0125, -0.0019, 0.035),
    13: (0.1653, 0.0243, 0.0004, -0.0099, 0.021), 14: (0.1136, 0.0402, 0.0215, 0.0069, 0.0432),
    15: (0.1323, 0.011, 0.0017, -0.009, 0.0093), 16: (0.1416, 0.0362, 0.013, -0.0096, 0.0429),
    17: (0.1486, 0.0287, 0.0114, -0.0018, 0.0256), 18: (0.1432, 0.0068, -0.0022, -0.009, 0.0067),
    19: (0.134, 0.0137, 0.0043, -0.0109, 0.0251), 20: (0.1419, 0.0146, 0.0045, -0.0122, 0.0301),
}

YOUTUBE = re.compile(r"^\[([^\]]+)\]_\[([^\]]+)\]_\d+_\d+$")
ACCOUNT = re.compile(r"^(.+)_video(\d+)_\d+_\d+$")
AUDIOSET = re.compile(r"^([A-Za-z0-9_-]{11})_\d+_\d+$")


def group_of(name):
    """(group key, video key) for a sentence name; group key None for AudioSet or unparsed."""
    m = YOUTUBE.match(name)
    if m:
        return f"channel:{m[1]}", f"{m[1]}/{m[2]}"
    m = ACCOUNT.match(name)
    if m:
        return f"account:{m[1]}", f"{m[1]}/video{m[2]}"
    m = AUDIOSET.match(name)
    return (None, f"audioset:{m[1]}") if m else (None, None)


def half(key, salt):
    """0 (selection half S) if the first 16 hex digits of SHA-256('<salt>|<key>') are even, else 1."""
    return int(hashlib.sha256(f"{salt}|{key}".encode()).hexdigest()[:16], 16) % 2


def noisy(word):
    phones = [int(p) for p in word.split("-")]
    return sum(p in NOISE_LABELS for p in phones) >= 0.5 * len(phones)


def algorithm1(ws, we, cs, ce, thr1=0.5, thr2=0.3):
    """Before and after flags of the authors' analysis2. A pair takes the first rule that matches,
    in the authors' order; 'during' is not needed here. Clips must have ce > cs."""
    length = ce - cs
    before = ce <= ws
    after = ~before & (we <= cs)
    left = ~before & ~after
    inside = left & (ws <= cs) & (ce <= we)
    left &= ~inside
    ends_in = left & (ws < ce) & (ce <= we)
    before = before | (ends_in & ((ws - cs) / length >= thr1))
    left &= ~ends_in
    starts_in = left & (ws <= cs) & (cs < we)
    after = after | (starts_in & ((ce - we) / length >= thr1))
    left &= ~starts_in
    covers = left & (cs <= ws) & (ws < we) & (we <= ce)
    lead, tail, span = ws - cs, ce - we, we - ws
    split = covers & ~((span >= lead) & (span >= tail))  # word shorter than a side: not 'during' only
    before = before | (split & (lead / length >= thr2))
    after = after | (split & (tail / length >= thr2))
    return before, after


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load(folder):
    folder = Path(folder)
    for rel, digest in PINNED.items():
        if sha256(folder / rel) != digest:
            sys.exit(f"digest mismatch: {rel}")
    names, start, labels = [], [], {}
    clip_sent, clip_s, clip_e, clip_cls = [], [], [], []
    with open(folder / "activity/train_activity.jsonlines") as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            for c in row["clips"]:
                if labels.setdefault(int(c["class_id"]), c["class_label"]) != c["class_label"]:
                    sys.exit("class ID and label disagree")
                if c["end"] > c["start"]:
                    clip_sent.append(len(names))
                    clip_s.append(c["start"]); clip_e.append(c["end"]); clip_cls.append(int(c["class_id"]))
            names.append(row["name"]); start.append(row["start"])
    index = {n: i for i, n in enumerate(names)}
    if len(index) != len(names):
        sys.exit("duplicate sentence names")
    vocab, occ_word, occ_sent, occ_ws, occ_we = {}, [], [], [], []
    rows = 0
    with gzip.open(folder / "words/word_occurrences.csv.gz", "rt", newline="") as f:
        for r in csv.DictReader(f):
            rows += 1
            s = index.get(r["filename"].removesuffix(".wav"))
            if s is not None:
                occ_word.append(vocab.setdefault(r["word"], len(vocab)))
                occ_sent.append(s); occ_ws.append(float(r["start_time"])); occ_we.append(float(r["end_time"]))
    start = np.array(start, float)
    occ_sent = np.array(occ_sent)
    parsed = [group_of(n) for n in names]
    keys = sorted({g for g, _ in parsed if g})
    kid = {k: i for i, k in enumerate(keys)}
    videos = sorted({v for g, v in parsed if g})
    vid = {v: i for i, v in enumerate(videos)}
    clip_sent = np.array(clip_sent)
    return {
        "n_sent": len(names), "start": start, "labels": labels,
        "ptr": np.searchsorted(clip_sent, np.arange(len(names) + 1)),  # clips are in sentence order
        "clip_s": np.array(clip_s, float), "clip_e": np.array(clip_e, float), "clip_cls": np.array(clip_cls),
        "words": sorted(vocab, key=vocab.get), "occ_word": np.array(occ_word), "occ_sent": occ_sent,
        "occ_ws": start[occ_sent] + np.array(occ_ws), "occ_we": start[occ_sent] + np.array(occ_we),
        "keys": keys, "sent_key": np.array([kid[g] if g else -1 for g, _ in parsed]),
        "sent_video": np.array([vid[v] if g else -1 for g, v in parsed]), "n_videos": len(videos),
        "counts": {"sentences": len(names), "clips_kept": len(clip_s), "word_occurrence_rows": rows,
                   "occurrences_joined": len(occ_word), "distinct_words_joined": len(vocab),
                   "sentences_by_kind": {k: sum(1 for g, v in parsed if (g or v or "none").startswith(k))
                                         for k in ("channel", "account", "audioset", "none")},
                   "channels": sum(k.startswith("channel:") for k in keys),
                   "accounts": sum(k.startswith("account:") for k in keys)},
    }


def make_pairs(d, occ, ctx=None):
    """(occurrence, class, before, after) for each occurrence with each clip of its context sentence.
    ctx maps a sentence to the sentence whose clips it uses, re-anchored to its own start."""
    own = d["occ_sent"][occ]
    src = own if ctx is None else ctx[own]
    lo = d["ptr"][src]
    cnt = d["ptr"][src + 1] - lo
    po = np.repeat(occ, cnt)
    pc = np.arange(cnt.sum()) + np.repeat(lo - (np.cumsum(cnt) - cnt), cnt)
    cs, ce = d["clip_s"][pc], d["clip_e"][pc]
    if ctx is not None:
        shift = np.repeat(d["start"][own] - d["start"][src], cnt)
        cs, ce = cs + shift, ce + shift
    before, after = algorithm1(d["occ_ws"][po], d["occ_we"][po], cs, ce)
    return po, d["clip_cls"][pc], before, after


def table(key, cls, before, after, n_keys):
    """Counts [key, direction (0 before, 1 after), class]."""
    out = np.zeros((n_keys, 2, N_CLASSES))
    for j, flag in enumerate((before, after)):
        out[:, j] = np.bincount(key[flag] * N_CLASSES + cls[flag],
                                minlength=n_keys * N_CLASSES).reshape(n_keys, N_CLASSES)
    return out


def pooled_cs(tab):
    """Pooled CS [word, direction, class]: the word's class share minus the half's class share."""
    with np.errstate(divide="ignore", invalid="ignore"):
        base = tab.sum(0) / tab.sum(0).sum(-1, keepdims=True)
        return tab / tab.sum(-1, keepdims=True) - base


def best_pair(cs_word, allowed=None):
    """(class, direction, CS) with the highest CS; ties go to the lower class, then before."""
    flat = np.where(np.isfinite(cs_word), cs_word, -np.inf).T.reshape(-1)  # index class * 2 + dir
    if allowed is not None:
        keep = np.zeros(N_CLASSES * 2, bool)
        for c in allowed:
            keep[2 * c:2 * c + 2] = True
        flat = np.where(keep, flat, -np.inf)
    k = int(np.argmax(flat))
    return (k // 2, k % 2, float(flat[k])) if np.isfinite(flat[k]) else None


def split(d, salt):
    """Per sentence: half (0 S, 1 E, -1 neither) and group index inside its half (sorted keys)."""
    side = np.array([half(k, salt) for k in d["keys"]])
    rank = np.zeros(len(side), int)
    for h in (0, 1):
        rank[side == h] = np.arange((side == h).sum())
    k = d["sent_key"]
    return (np.where(k >= 0, side[k], -1), np.where(k >= 0, rank[k], -1),
            int((side == 0).sum()), int((side == 1).sum()))


def s_side(d, pairs, sh, sg, n_s):
    """Pooled CS on S [word, dir, class], S occurrences and S groups per word."""
    po, cls, before, after = pairs
    n_words = len(d["words"])
    m = sh[d["occ_sent"][po]] == 0
    cs = pooled_cs(table(d["occ_word"][po[m]], cls[m], before[m], after[m], n_words))
    occ = np.flatnonzero(sh[d["occ_sent"]] == 0)
    w = d["occ_word"][occ]
    n_occ = np.bincount(w, minlength=n_words)
    wg = np.unique(w * n_s + sg[d["occ_sent"][occ]])
    return cs, n_occ, np.bincount(wg // n_s, minlength=n_words)


def e_cells(d, pairs, sh, sg, n_e, rows, strata=None):
    """For rows (distinct words, directions, classes): n, a, b, ga, gt as [row, E group].
    n: the word's pairs in its direction; a: those with its class; b: expected a under each pair's
    stratum share (a group, or a video for strata='video'); ga, gt: the group's class and total."""
    po, cls, before, after = pairs
    words, dirs, classes = rows
    sent = d["occ_sent"][po]
    m = sh[sent] == 1
    po, cls, before, after, sent = po[m], cls[m], before[m], after[m], sent[m]
    g = sg[sent]
    grp = table(g, cls, before, after, n_e)
    if strata == "video":
        st = d["sent_video"][sent]
        st_tab = table(st, cls, before, after, d["n_videos"])
    else:
        st, st_tab = g, grp
    row_of = np.full(len(d["words"]), -1)
    row_of[words] = np.arange(len(words))
    r = row_of[d["occ_word"][po]]
    take = r >= 0
    take[take] = np.where(dirs[r[take]] == 0, before[take], after[take])
    r, g, st, c = r[take], g[take], st[take], cls[take]
    hit = (c == classes[r]).astype(float)
    rate = st_tab[st, dirs[r], classes[r]] / st_tab[st, dirs[r]].sum(-1)
    k, size = r * n_e + g, len(words) * n_e
    shape = (len(words), n_e)
    n = np.bincount(k, minlength=size).reshape(shape).astype(float)
    a = np.bincount(k, hit, size).reshape(shape)
    b = np.bincount(k, rate, size).reshape(shape)
    return n, a, b, grp[:, dirs, classes].T, grp[:, dirs].sum(-1).T


def means(n, a, b, ga, gt):
    """Per-row within-channel and pooled CS from [row] sums; NaN where the row has no pairs."""
    with np.errstate(divide="ignore", invalid="ignore"):
        return (a - b) / n, a / n - ga / gt


def bootstrap(cells, draws=N_BOOT):
    """95% percentile intervals of M_within and M_pooled, resampling E groups, rows fixed."""
    n, a, b, ga, gt = cells
    rng = np.random.default_rng(np.random.SeedSequence(SEED).spawn(3)[0])
    n_g = n.shape[1]
    w = np.array([np.bincount(rng.integers(0, n_g, n_g), minlength=n_g) for _ in range(draws)], float)
    within, pooled = means(w @ n.T, w @ a.T, w @ b.T, w @ ga.T, w @ gt.T)
    ci = lambda x: [round(float(v), 4) for v in np.percentile(np.nanmean(x, 1), [2.5, 97.5])]
    return ci(within), ci(pooled), [float(v) for v in np.percentile(np.nanmean(within, 1), [2.5, 97.5])]


def score(cells, cs_s, boot=True):
    """M_S, M_pooled, M_within over rows with E pairs, and their bootstrap intervals."""
    n, a, b, ga, gt = cells
    within, pooled = means(n.sum(1), a.sum(1), b.sum(1), ga.sum(1), gt.sum(1))
    ok = n.sum(1) > 0
    m_s, m_p, m_w = float(np.mean(cs_s[ok])), float(np.mean(pooled[ok])), float(np.mean(within[ok]))
    out = {"evaluable": int(ok.sum()), "m_s": round(m_s, 4), "m_pooled_e": round(m_p, 4),
           "m_within_e": round(m_w, 4), "shrinkage_pooled_over_s": round(m_p / m_s, 3),
           "_m_within": m_w}
    if boot:
        out["ci_within"], out["ci_pooled"], out["_ci_within"] = bootstrap(cells)
    return out


def decide(draws):
    """The frozen rule over all draws, on unrounded values."""
    m = np.array([x["_m_within"] for x in draws])
    full = [x["evaluable"] >= MIN_EVAL for x in draws]
    lo_pos = sum(f and x["_ci_within"][0] > 0 for f, x in zip(full, draws))
    hi_low = sum(f and x["_ci_within"][1] < BAR for f, x in zip(full, draws))
    med = float(np.median(m))
    if med >= BAR and lo_pos >= MAJORITY:
        verdict = "supported within scope"
    elif hi_low >= MAJORITY:
        verdict = "contradicted within scope"
    else:
        verdict = "inconclusive"
    return {"draws": len(draws), "median_m_within_e": round(med, 4),
            "min_m_within_e": round(float(m.min()), 4), "max_m_within_e": round(float(m.max()), 4),
            "draws_lower_above_0": lo_pos, "draws_upper_below_bar": hi_low,
            "draws_short_of_support": full.count(False),
            "median_upper": round(float(np.median([x["_ci_within"][1] for x in draws])), 4),
            "max_upper": round(float(max(x["_ci_within"][1] for x in draws)), 4),
            "median_m_pooled_e": round(float(np.median([x["m_pooled_e"] for x in draws])), 4),
            "median_m_s": round(float(np.median([x["m_s"] for x in draws])), 4),
            "draws_pooled_under_half_of_s": sum(x["m_pooled_e"] < 0.5 * x["m_s"] for x in draws),
            "verdict": verdict}


def public(x):
    return {k: v for k, v in x.items() if not k.startswith("_")}


def frequency(d, occ=None):
    """Non-noisy word ids by joined occurrence count (descending), ties by word string."""
    occ_word = d["occ_word"] if occ is None else d["occ_word"][occ]
    c = np.bincount(occ_word, minlength=len(d["words"]))
    ids = [i for i, w in enumerate(d["words"]) if c[i] > 0 and not noisy(w)]
    return sorted(ids, key=lambda i: (-c[i], d["words"][i])), c


def rows_for(cs, words, allowed=None):
    """Best S pair per word; words without S pairs are dropped and returned apart."""
    keep, cls, dirs, val, dropped = [], [], [], [], []
    for i, w in enumerate(words):
        bp = best_pair(cs[w], None if allowed is None else allowed[i])
        if bp is None:
            dropped.append(int(w))
            continue
        keep.append(w); cls.append(bp[0]); dirs.append(bp[1]); val.append(bp[2])
    return (np.array(keep, int), np.array(dirs, int), np.array(cls, int)), np.array(val), dropped


def effective_groups(d, sh, sg, h):
    occ = np.flatnonzero(sh[d["occ_sent"]] == h)
    c = np.bincount(sg[d["occ_sent"][occ]])
    p = c[c > 0] / c.sum()
    return round(float(1 / (p ** 2).sum()), 1)


def select_86(d, cs, n_occ, n_grp):
    """#86's rule: non-noisy, >= 30 S occurrences in >= 5 S groups; top 35 by best-pair S CS."""
    elig = [i for i, w in enumerate(d["words"]) if n_occ[i] >= 30 and n_grp[i] >= 5 and not noisy(w)]
    rows, val, _ = rows_for(cs, elig)
    order = sorted(range(len(val)), key=lambda j: (-val[j], d["words"][rows[0][j]]))[:TOP]
    return tuple(x[order] for x in rows), val[order]


def reproduce_86(d, pairs):
    out = {}
    for salt in SALTS:
        sh, sg, n_s, n_e = split(d, salt)
        cs, n_occ, n_grp = s_side(d, pairs, sh, sg, n_s)
        rows, val = select_86(d, cs, n_occ, n_grp)
        r = score(e_cells(d, pairs, sh, sg, n_e, rows), val)
        got = (r["m_s"], r["m_pooled_e"], r["m_within_e"], *r["ci_within"])
        if not np.allclose(got, PUBLISHED_86[salt], atol=1e-9):
            sys.exit(f"#86 not reproduced on salt {salt}: {got} vs {PUBLISHED_86[salt]}")
        out[salt] = r
        print("reproduced #86 on salt", salt, got, flush=True)
    return out


def permutation(d, sh, sg, n_e, arms, observed, n_perm=N_PERM):
    """Shuffle sentence contexts among each E group's sentences; recompute M_within per arm."""
    rng = np.random.default_rng(np.random.SeedSequence(SEED).spawn(3)[1])
    e_sent = np.flatnonzero(sh == 1)
    grp = sg[e_sent]
    blocks = e_sent[np.lexsort((e_sent, grp))]
    occ_e = np.flatnonzero(sh[d["occ_sent"]] == 1)
    null = {k: [] for k in arms}
    for _ in range(n_perm):
        ctx = np.arange(d["n_sent"])
        ctx[blocks] = e_sent[np.lexsort((rng.random(len(e_sent)), grp))]
        pairs = make_pairs(d, occ_e, ctx)
        for k, rows in arms.items():
            n, a, b, ga, gt = e_cells(d, pairs, sh, sg, n_e, rows)
            within = means(n.sum(1), a.sum(1), b.sum(1), ga.sum(1), gt.sum(1))[0]
            null[k].append(float(np.nanmean(within)))
    out = {}
    for k, v in null.items():
        v = np.array(v)
        out[k] = {"null_mean": round(float(v.mean()), 4),
                  "null_95": [round(float(x), 4) for x in np.percentile(v, [2.5, 97.5])],
                  "p_one_sided": round(float((1 + (v >= observed[k]).sum()) / (n_perm + 1)), 4)}
    return out


def class_ids(d, names):
    by_label = {v.lower(): k for k, v in d["labels"].items()}
    return [by_label[ALIAS.get(x, x)] for x in names]


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("data")
    p.add_argument("out", nargs="?")
    p.add_argument("--reproduce-only", action="store_true")
    p.add_argument("--permutations", type=int, default=N_PERM)
    args = p.parse_args(argv)
    if not (args.reproduce_only or args.out):
        p.error("OUT.json is required unless --reproduce-only")
    t0 = time.time()
    d = load(args.data)
    pairs = make_pairs(d, np.arange(len(d["occ_word"])))
    repro = reproduce_86(d, pairs)  # stops unless #86's published values come out on every salt
    if args.reproduce_only:
        return
    wid = {w: i for i, w in enumerate(d["words"])}
    ranked, count = frequency(d)
    if [d["words"][i] for i in ranked[:TOP]] != W35:
        sys.exit("frozen W35 list not reproduced")
    w35 = np.array([wid[w] for w in W35])
    t7 = np.array([wid[w] for w in T7])
    t7_allowed = [class_ids(d, v) for v in T7.values()]
    pool = np.array(ranked[COMP_RANKS[0] - 1:COMP_RANKS[1]])
    comp_rng = np.random.default_rng(np.random.SeedSequence(SEED).spawn(3)[2])
    comp_draws = np.array([comp_rng.choice(len(pool), TOP, replace=False) for _ in range(N_COMP)])

    arms = {k: [] for k in ("W35", "T7", "R1_s_frequency", "R2_video_base_rates", "B3_86_set")}
    perm, comp, picks, dropped = {}, {}, {"W35": {}, "T7": {}}, {}
    per_word = {"W35": {d["words"][w]: [] for w in w35}, "T7": {d["words"][w]: [] for w in t7}}
    for salt in SALTS:
        sh, sg, n_s, n_e = split(d, salt)
        cs, n_occ, n_grp = s_side(d, pairs, sh, sg, n_s)
        rows = {}
        for name, words, allowed in (("W35", w35, None), ("T7", t7, t7_allowed)):
            rows[name], val, drop = rows_for(cs, words, allowed)
            dropped[f"{name}:{salt}"] = len(drop)
            cells = e_cells(d, pairs, sh, sg, n_e, rows[name])
            r = score(cells, val)
            r.update(groups_s=n_s, groups_e=n_e, effective_groups_e=effective_groups(d, sh, sg, 1),
                     min_s_occurrences=int(n_occ[rows[name][0]].min()),
                     min_s_groups=int(n_grp[rows[name][0]].min()), words_dropped_no_s_pairs=len(drop))
            arms[name].append(r)
            n, a, b, ga, gt = cells
            within, pooled = means(n.sum(1), a.sum(1), b.sum(1), ga.sum(1), gt.sum(1))
            for i, w in enumerate(rows[name][0]):
                lab = d["labels"][int(rows[name][2][i])]
                per_word[name][d["words"][w]].append(
                    [f"{lab}|{'before' if rows[name][1][i] == 0 else 'after'}", round(float(val[i]), 4),
                     None if not np.isfinite(pooled[i]) else round(float(pooled[i]), 4),
                     None if not np.isfinite(within[i]) else round(float(within[i]), 4), int(n[i].sum())])
            if name == "W35" and salt == SEED:
                print("primary salt", salt, json.dumps(public(r)), flush=True)
        # R1: frequency counted on S only
        s_ranked, _ = frequency(d, np.flatnonzero(sh[d["occ_sent"]] == 0))
        r1_rows, r1_val, _ = rows_for(cs, np.array(s_ranked[:TOP]))
        r1 = score(e_cells(d, pairs, sh, sg, n_e, r1_rows), r1_val)
        r1["words_shared_with_W35"] = len(set(r1_rows[0].tolist()) & set(w35.tolist()))
        arms["R1_s_frequency"].append(r1)
        # R2: video base rates, bootstrap still over channels and accounts
        _, val, _ = rows_for(cs, w35)
        arms["R2_video_base_rates"].append(score(e_cells(d, pairs, sh, sg, n_e, rows["W35"], "video"), val))
        arms["B3_86_set"].append(repro[salt])
        # B2: comparator words, each with its own best S pair
        c_rows, _, _ = rows_for(cs, pool)
        n, a, b, ga, gt = e_cells(d, pairs, sh, sg, n_e, c_rows)
        within = means(n.sum(1), a.sum(1), b.sum(1), ga.sum(1), gt.sum(1))[0]
        if len(c_rows[0]) != len(pool):
            sys.exit("a comparator word has no S pairs")
        vals = np.array([np.nanmean(within[k]) for k in comp_draws])
        obs = arms["W35"][-1]["_m_within"]
        comp[salt] = {"mean": round(float(vals.mean()), 4),
                      "range_95": [round(float(x), 4) for x in np.percentile(vals, [2.5, 97.5])],
                      "share_at_or_above_primary": round(float((vals >= obs).mean()), 4)}
        # B1: within-group permutation null, W35 and T7 pairs fixed
        perm[salt] = permutation(d, sh, sg, n_e, {"W35": rows["W35"], "T7": rows["T7"]},
                                 {"W35": obs, "T7": arms["T7"][-1]["_m_within"]}, args.permutations)
        print("salt", salt, json.dumps({k: public(v[-1]) for k, v in arms.items()}),
              json.dumps(comp[salt]), json.dumps(perm[salt]), round(time.time() - t0), flush=True)

    out = {
        "test": "T-86 follow-up: 35 most frequent words, 21 split draws", "revision": REVISION,
        "plan": "research/runs/2026-12-23-t86-frequent-words-heldout.md",
        "inputs_sha256": PINNED, "salts": SALTS, "seed": SEED, "python": platform.python_version(),
        "numpy": np.__version__, "counts": d["counts"], "class_labels": d["labels"],
        "word_sets": {
            "W35": [[w, int(count[wid[w]])] for w in W35],
            "T7": [[w, int(count[wid[w]]), v] for w, v in T7.items()],
            "comparator_pool": [[d["words"][i], int(count[i])] for i in pool],
        },
        "reproduced_86_on_all_salts": True,
        "decision_primary_W35": decide(arms["W35"]),
        "rule_applied_to": {k: decide(v) for k, v in arms.items() if k != "W35"},
        "draws": {k: {str(s): public(x) for s, x in zip(SALTS, v)} for k, v in arms.items()},
        "B1_permutation": {"permutations_per_salt": args.permutations,
                           "runs": {str(s): v for s, v in perm.items()},
                           "summary": {k: {"median_null_mean": round(float(np.median([perm[s][k]["null_mean"] for s in SALTS])), 4),
                                           "median_p": round(float(np.median([perm[s][k]["p_one_sided"] for s in SALTS])), 4),
                                           "salts_p_le_0.05": sum(perm[s][k]["p_one_sided"] <= 0.05 for s in SALTS)}
                                       for k in ("W35", "T7")}},
        "B2_comparator": {"draws_per_salt": N_COMP, "pool_ranks": list(COMP_RANKS),
                          "runs": {str(s): v for s, v in comp.items()},
                          "median_mean": round(float(np.median([v["mean"] for v in comp.values()])), 4)},
        "per_word_by_salt": {"columns": ["best S pair", "pooled CS on S", "pooled CS on E",
                                         "within-channel CS on E", "E pairs"], **per_word},
        "words_dropped_no_s_pairs": sum(dropped.values()),
    }
    out["seconds"] = round(time.time() - t0, 1)
    Path(args.out).write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
