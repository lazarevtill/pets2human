"""T-86: do canineLexical's top dog "word" to activity links survive holding out channels?
Plan: research/runs/2026-12-23-dog-lexical-channel-null.md

    python -I experiments/lexical_channel_cs.py DIR OUT.json [--permutations 1000]

DIR holds the pinned canineLexical files outside Git (words/word_occurrences.csv.gz,
activity/train_activity.jsonlines, words/train_audio.dat). Nothing is trained or tuned: Causality
Strength (CS) is a count statistic. The output is aggregate only. Channel, account, video and
sentence names never leave memory.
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
N_CLASSES = 16  # class IDs 0-15 in the release; the paper names 14 of them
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
# Noise phone labels, copied from UTA-ACL2/canineLexical evaluation/phone_durations.py
# (MIT, commit 65f3c757): a word is "noisy" if at least half of its phones are in this set.
NOISE_LABELS = {4, 10, 20, 23, 24, 32, 37, 39, 50, 52, 53, 54, 65, 71, 72, 78, 79,
                82, 85, 87, 89, 108, 109, 114, 119, 120, 122, 134, 137}
MIN_OCC, MIN_GROUPS, TOP, MIN_EVALUABLE = 30, 5, 35, 20
BAR, R_SUPPORT, R_CONTRA = 0.02, 0.5, 0.25
N_BOOT, N_PERM, N_C1, C1_POOL = 2000, 1000, 1000, 20

YOUTUBE = re.compile(r"^\[([^\]]+)\]_\[([^\]]+)\]_(\d+)_(\d+)$")
ACCOUNT = re.compile(r"^(.+)_video(\d+)_(\d+)_(\d+)$")
AUDIOSET = re.compile(r"^([A-Za-z0-9_-]{11})_(\d+)_(\d+)$")


def parse_group(name):
    """(kind, group key, video key) from a sentence name; kind None if unparsed."""
    m = YOUTUBE.match(name)
    if m:
        return "channel", f"channel:{m[1]}", f"video:{m[1]}/{m[2]}"
    m = ACCOUNT.match(name)
    if m:
        return "account", f"account:{m[1]}", f"video:{m[1]}/{m[2]}"
    m = AUDIOSET.match(name)
    if m:
        return "audioset", f"audioset:{m[1]}", f"audioset:{m[1]}"
    return None, None, None


def half(key, seed=SEED):
    """'S' (selection) or 'E' (evaluation), from SHA-256 of '<seed>|<key>'."""
    h = hashlib.sha256(f"{seed}|{key}".encode()).hexdigest()
    return "S" if int(h[:16], 16) % 2 == 0 else "E"


def is_noisy(word):
    phones = [int(p) for p in word.split("-")]
    return sum(p in NOISE_LABELS for p in phones) / len(phones) >= 0.5


def algorithm1(ws, we, cs, ce, thr1=0.5, thr2=0.3):
    """The authors' analysis2 (Algorithm 1), vectorized: before, during, after flags per pair.

    Conditions are tested in the authors' order; a pair leaves the queue at its first match.
    """
    ws, we, cs, ce = (np.asarray(x, float) for x in (ws, we, cs, ce))
    length = ce - cs
    before, during, after = (np.zeros(ws.shape, bool) for _ in range(3))
    todo = np.ones(ws.shape, bool)
    with np.errstate(divide="ignore", invalid="ignore"):
        m = todo & (ce <= ws)
        before |= m; todo &= ~m
        m = todo & (we <= cs)
        after |= m; todo &= ~m
        m = todo & (ws <= cs) & (cs < ce) & (ce <= we)
        during |= m; todo &= ~m
        m = todo & (ws < ce) & (ce <= we)
        far = (ws - cs) / length >= thr1
        before |= m & far; during |= m & ~far; todo &= ~m
        m = todo & (ws <= cs) & (cs < we)
        far = (ce - we) / length >= thr1
        after |= m & far; during |= m & ~far; todo &= ~m
        m = todo & (cs <= ws) & (ws < we) & (we <= ce)
        left, right, over = ws - cs, ce - we, we - ws
        fl, fr = left / length >= thr2, right / length >= thr2
        mid = m & (over >= left) & (over >= right)
        rest = m & ~mid
        during |= mid | (rest & fl & fr)
        before |= rest & fl
        after |= rest & fr
    return before, during, after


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
    names, start, end, video_field = [], [], [], []
    clip_sent, clip_s, clip_e, clip_cls, labels = [], [], [], [], {}
    bad_clips = 0
    with open(folder / "activity/train_activity.jsonlines") as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            i = len(names)
            names.append(row["name"]); start.append(row["start"]); end.append(row["end"])
            video_field.append(row.get("video") or "")
            for c in row["clips"]:
                if labels.setdefault(c["class_id"], c["class_label"]) != c["class_label"]:
                    sys.exit("class ID and label disagree")
                if c["end"] <= c["start"]:
                    bad_clips += 1
                    continue
                clip_sent.append(i); clip_s.append(c["start"]); clip_e.append(c["end"])
                clip_cls.append(c["class_id"])
    if len(set(names)) != len(names):
        sys.exit("duplicate sentence names")
    index = {n: i for i, n in enumerate(names)}
    vocab, occ_word, occ_sent, occ_ws, occ_we = {}, [], [], [], []
    rows = unjoined = 0
    with gzip.open(folder / "words/word_occurrences.csv.gz", "rt", newline="") as f:
        for r in csv.DictReader(f):
            rows += 1
            s = index.get(r["filename"].removesuffix(".wav"))
            if s is None:
                unjoined += 1
                continue
            occ_word.append(vocab.setdefault(r["word"], len(vocab)))
            occ_sent.append(s)
            occ_ws.append(float(r["start_time"])); occ_we.append(float(r["end_time"]))
    with open(folder / "words/train_audio.dat") as f:
        audio = [Path(x.strip()).name.removesuffix(".wav") for x in f if x.strip()]
    occ_sent = np.array(occ_sent)
    sent_start = np.array(start)
    words_by_sent = set(occ_sent.tolist())
    return {
        "names": names, "video_field": video_field, "start": sent_start, "end": np.array(end),
        "clip_sent": np.array(clip_sent), "clip_s": np.array(clip_s), "clip_e": np.array(clip_e),
        "clip_cls": np.array(clip_cls), "labels": {int(k): v for k, v in labels.items()},
        "words": sorted(vocab, key=vocab.get), "occ_word": np.array(occ_word),
        "occ_sent": occ_sent,
        "occ_ws": sent_start[occ_sent] + np.array(occ_ws),  # source-video time, as the authors
        "occ_we": sent_start[occ_sent] + np.array(occ_we),
        "counts": {
            "sentences": len(names), "clips_kept": len(clip_s), "clips_dropped_end_le_start": bad_clips,
            "word_occurrence_rows": rows, "occurrences_joined": rows - unjoined,
            "occurrences_without_activity_row": unjoined, "distinct_words_joined": len(vocab),
            "sentences_with_words": len(words_by_sent),
            "train_audio_lines": len(audio),
            "train_audio_in_activity": sum(a in index for a in audio),
            "train_audio_with_words": sum(index.get(a, -1) in words_by_sent for a in audio),
        },
    }


def pairs(occ, occ_sent, ctx, ptr):
    """Every (occurrence, clip) pair, clips taken from each occurrence's context sentence."""
    src = ctx[occ_sent[occ]]
    cnt = ptr[src + 1] - ptr[src]
    po = np.repeat(occ, cnt)
    offset = np.arange(cnt.sum()) - np.repeat(np.cumsum(cnt) - cnt, cnt)
    return po, np.repeat(ptr[src], cnt) + offset


def positions(d, keep_clip, occ, ctx, mode):
    """Pair arrays (occurrence, class, before, after) for the given occurrences."""
    order = np.flatnonzero(keep_clip)  # clips are stored in sentence order
    ptr = np.searchsorted(d["clip_sent"][order], np.arange(len(d["names"]) + 1))
    po, pc = pairs(occ, d["occ_sent"], ctx, ptr)
    pc = order[pc]
    own, src = d["occ_sent"][po], ctx[d["occ_sent"][po]]
    shift = d["start"][own] - d["start"][src]  # exactly 0.0 when the context is the own sentence
    cs, ce = d["clip_s"][pc] + shift, d["clip_e"][pc] + shift
    if mode == "word":
        before, _, after = algorithm1(d["occ_ws"][po], d["occ_we"][po], cs, ce)
    else:  # C6: sentence-level, overlapping clips excluded
        before, after = ce <= d["start"][own], cs >= d["end"][own]
    return po, d["clip_cls"][pc], before, after


def table(keys, po, cls, before, after, n_keys):
    """Counts [key, direction, class]; keys index occurrences."""
    out = np.zeros((n_keys, 2, N_CLASSES))
    for j, flag in enumerate((before, after)):
        idx = keys[po[flag]] * 2 * N_CLASSES + j * N_CLASSES + cls[flag]
        out += np.bincount(idx, minlength=n_keys * 2 * N_CLASSES).reshape(n_keys, 2, N_CLASSES)
    return out


def share(counts):
    with np.errstate(divide="ignore", invalid="ignore"):
        return counts / counts.sum(-1, keepdims=True)


def cells(words, dirs, classes, occ_word, egrp, estrat, po, cls, before, after, n_g, n_st, loo):
    """Per (selected row, E group): n pairs, n with the class, and the expected n under the
    stratum's own base rate (optionally leaving the word out)."""
    strat = table(estrat, po, cls, before, after, n_st)
    row_of = np.full(occ_word.max() + 1, -1)
    row_of[words] = np.arange(len(words))
    rows = row_of[occ_word[po]]
    flag = np.where(dirs[np.maximum(rows, 0)] == 0, before, after) & (rows >= 0)
    r, c, g, st = rows[flag], cls[flag], egrp[po[flag]], estrat[po[flag]]
    hit = (c == classes[r]).astype(float)
    n_rs = np.bincount(r * n_st + st, minlength=len(words) * n_st).reshape(len(words), n_st)
    a_rs = np.bincount(r * n_st + st, hit, len(words) * n_st).reshape(len(words), n_st)
    tot = strat[st, dirs[r]].sum(-1)
    num = strat[st, dirs[r], classes[r]]
    if loo:
        tot, num = tot - n_rs[r, st], num - a_rs[r, st]
    use = tot > 0
    rate = np.where(use, num / np.where(use, tot, 1), 0.0)
    k = r[use] * n_g + g[use]
    size = len(words) * n_g
    n = np.bincount(k, minlength=size).reshape(len(words), n_g).astype(float)
    a = np.bincount(k, hit[use], size).reshape(len(words), n_g)
    b = np.bincount(k, rate[use], size).reshape(len(words), n_g)
    return n, a, b


def means(n, a, b, ga, gt):
    """M_within, M_pooled and the number of evaluable rows; arrays sum over the last axis."""
    with np.errstate(divide="ignore", invalid="ignore"):
        within = (a - b) / n
        pooled = a / n - ga / gt
    ok = n > 0
    if not ok.any():
        return np.nan, np.nan, 0
    return within[ok].mean(), pooled[ok].mean(), int(ok.sum())


def boot_rng():
    return np.random.default_rng(np.random.SeedSequence(SEED).spawn(3)[0])


def bootstrap(n, a, b, ga, gt, draws=N_BOOT):
    """Resample E groups; n, a, b, ga, gt are [row, group]."""
    rng, n_g = boot_rng(), n.shape[1]
    out = []
    for _ in range(draws):
        w = np.bincount(rng.integers(0, n_g, n_g), minlength=n_g).astype(float)
        with np.errstate(divide="ignore", invalid="ignore"):
            nn, aa, bb = n @ w, a @ w, b @ w
            within = (aa - bb) / nn
            pooled = aa / nn - (ga @ w) / (gt @ w)
        ok = nn > 0
        out.append((within[ok].mean(), pooled[ok].mean()))
    out = np.array(out)
    ratio = out[:, 0] / out[:, 1]
    bad = int((out[:, 1] <= 0).sum())
    ci = lambda x: [round(float(v), 4) for v in np.percentile(x, [2.5, 97.5])]
    return {"m_within": ci(out[:, 0]), "m_pooled": ci(out[:, 1]),
            "r": None if bad else ci(ratio), "draws_with_m_pooled_le_0": bad}


def verdict(n_eval, m_within_ci, r, r_ci):
    if n_eval < MIN_EVALUABLE:
        return "inconclusive by support"
    if m_within_ci[0] > BAR and r >= R_SUPPORT:
        return "supported within scope"
    if m_within_ci[1] < BAR or (r_ci is not None and r_ci[1] < R_CONTRA):
        return "contradicted within scope"
    return "inconclusive"


def setup(d, audioset=False, drop_nodog=False, swap=False, mode="word", strata="channel"):
    """Groups, halves, eligible occurrences and pair arrays for one configuration."""
    parsed = [parse_group(n) for n in d["names"]]
    gkey = [p[1] if p[0] in ("channel", "account") or (audioset and p[0] == "audioset") else None
            for p in parsed]
    skey = [p[2] if strata == "video" else p[1] for p in parsed]
    groups = sorted({k for k in gkey if k})
    hv = {k: half(k) for k in groups}
    if swap:
        hv = {k: "E" if v == "S" else "S" for k, v in hv.items()}
    s_groups = [k for k in groups if hv[k] == "S"]
    e_groups = [k for k in groups if hv[k] == "E"]
    gi = {k: i for i, k in enumerate(s_groups)} | {k: i for i, k in enumerate(e_groups)}
    sent_half = np.array([hv[k] if k else "" for k in gkey])
    sent_grp = np.array([gi[k] if k else -1 for k in gkey])
    e_strata = sorted({skey[i] for i, k in enumerate(gkey) if k and hv[k] == "E"})
    si = {k: i for i, k in enumerate(e_strata)}
    sent_strat = np.array([si.get(skey[i], -1) if k and hv[k] == "E" else -1
                           for i, k in enumerate(gkey)])
    keep_clip = np.ones(len(d["clip_s"]), bool)
    if drop_nodog:
        nodog = [k for k, v in d["labels"].items() if v == "No dog"]
        keep_clip &= ~np.isin(d["clip_cls"], nodog)
    occ_half = sent_half[d["occ_sent"]]
    return {
        "parsed": parsed, "sent_half": sent_half, "sent_grp": sent_grp, "sent_strat": sent_strat,
        "n_s": len(s_groups), "n_e": len(e_groups), "n_strata": len(e_strata),
        "keep_clip": keep_clip, "mode": mode,
        "occ_s": np.flatnonzero(occ_half == "S"), "occ_e": np.flatnonzero(occ_half == "E"),
    }


def select(d, cfg):
    """Eligible words, each word's best (class, direction) on S, and the top 35."""
    occ = cfg["occ_s"]
    ident = np.arange(len(d["names"]))
    po, cls, before, after = positions(d, cfg["keep_clip"], occ, ident, cfg["mode"])
    n_words = len(d["words"])
    w = table(d["occ_word"], po, cls, before, after, n_words)
    base = share(w.sum(0))
    cs = share(w) - base
    cs = np.where(np.isfinite(cs), cs, -np.inf)
    n_occ = np.bincount(d["occ_word"][occ], minlength=n_words)
    pair_wg = np.unique(d["occ_word"][occ] * (cfg["n_s"] + 1) + cfg["sent_grp"][d["occ_sent"][occ]])
    n_grp = np.bincount(pair_wg // (cfg["n_s"] + 1), minlength=n_words)
    noisy = np.array([is_noisy(x) for x in d["words"]])
    eligible = np.flatnonzero(~noisy & (n_occ >= MIN_OCC) & (n_grp >= MIN_GROUPS))
    flat = cs[eligible].transpose(0, 2, 1).reshape(len(eligible), -1)  # order (class, direction)
    best = flat.argmax(1)
    best_cs = flat[np.arange(len(eligible)), best]
    keep = np.isfinite(best_cs)
    eligible, best, best_cs = eligible[keep], best[keep], best_cs[keep]
    order = sorted(range(len(eligible)), key=lambda i: (-best_cs[i], d["words"][eligible[i]]))
    return {"eligible": eligible, "cls": best // 2, "dir": best % 2, "cs_s": best_cs,
            "top": np.array(order[:TOP]), "n_occ_s": n_occ, "n_grp_s": n_grp,
            "n_noisy": int(noisy.sum())}


def e_pairs(d, cfg, ctx=None):
    occ = cfg["occ_e"]
    ctx = np.arange(len(d["names"])) if ctx is None else ctx
    return positions(d, cfg["keep_clip"], occ, ctx, cfg["mode"])


def evaluate(d, cfg, words, dirs, classes, pairs_e, loo=False):
    po, cls, before, after = pairs_e
    egrp = cfg["sent_grp"][d["occ_sent"]]
    estrat = cfg["sent_strat"][d["occ_sent"]]
    n, a, b = cells(words, dirs, classes, d["occ_word"], egrp, estrat, po, cls, before, after,
                    cfg["n_e"], cfg["n_strata"], loo)
    grp = table(egrp, po, cls, before, after, cfg["n_e"])  # [group, direction, class]
    ga = grp[:, dirs, classes].T
    gt = grp[:, dirs].sum(-1).T
    return n, a, b, ga, gt


def run(d, loo=False, **opts):
    cfg = setup(d, **opts)
    sel = select(d, cfg)
    top = sel["top"]
    words, dirs, classes = sel["eligible"][top], sel["dir"][top], sel["cls"][top]
    n, a, b, ga, gt = evaluate(d, cfg, words, dirs, classes, e_pairs(d, cfg), loo)
    m_w, m_p, n_eval = means(n.sum(1), a.sum(1), b.sum(1), ga.sum(1), gt.sum(1))
    ok = n.sum(1) > 0
    m_s = float(sel["cs_s"][top][ok].mean())
    ci = bootstrap(n, a, b, ga, gt)
    r = m_w / m_p
    res = {
        "groups_s": cfg["n_s"], "groups_e": cfg["n_e"], "strata_e": cfg["n_strata"],
        "occurrences_s": int(len(cfg["occ_s"])), "occurrences_e": int(len(cfg["occ_e"])),
        "sentences_s": int((cfg["sent_half"] == "S").sum()),
        "sentences_e": int((cfg["sent_half"] == "E").sum()),
        "eligible_words": int(len(sel["eligible"])), "noisy_words": sel["n_noisy"],
        "evaluable_pairs": n_eval, "m_s": round(m_s, 4), "m_pooled_e": round(float(m_p), 4),
        "m_within_e": round(float(m_w), 4), "r": round(float(r), 4), "bootstrap": ci,
        "verdict_rule_applied": verdict(n_eval, ci["m_within"], r, ci["r"]),
    }
    return res, cfg, sel, (words, dirs, classes), (n, a, b, ga, gt)


def per_word(d, sel, chosen, arrays):
    words, dirs, classes = chosen
    n, a, b, ga, gt = arrays
    out = []
    for i, w in enumerate(words):
        nn = n[i].sum()
        row = {"word": d["words"][w], "activity": d["labels"].get(int(classes[i]), str(classes[i])),
               "direction": "activity before word" if dirs[i] == 0 else "activity after word",
               "cs_s": round(float(sel["cs_s"][sel["top"][i]]), 4),
               "occurrences_s": int(sel["n_occ_s"][w]), "groups_s": int(sel["n_grp_s"][w]),
               "pairs_e": int(nn), "groups_e_with_pairs": int((n[i] > 0).sum())}
        if nn > 0:
            row["pooled_cs_e"] = round(float(a[i].sum() / nn - ga[i].sum() / gt[i].sum()), 4)
            row["within_cs_e"] = round(float((a[i].sum() - b[i].sum()) / nn), 4)
        out.append(row)
    return out


def permutation(d, cfg, chosen, observed, n_perm=N_PERM):
    """Shuffle sentence contexts among each E group's sentences; recompute M_within."""
    rng = np.random.default_rng(np.random.SeedSequence(SEED).spawn(3)[1])
    words, dirs, classes = chosen
    e_sent = np.flatnonzero(cfg["sent_half"] == "E")
    grp = cfg["sent_grp"][e_sent]
    blocks = e_sent[np.lexsort((e_sent, grp))]
    null = []
    for _ in range(n_perm):
        ctx = np.arange(len(d["names"]))
        ctx[blocks] = e_sent[np.lexsort((rng.random(len(e_sent)), grp))]
        n, a, b, ga, gt = evaluate(d, cfg, words, dirs, classes, e_pairs(d, cfg, ctx))
        null.append(means(n.sum(1), a.sum(1), b.sum(1), ga.sum(1), gt.sum(1))[0])
    null = np.array(null)
    return {"permutations": n_perm, "null_mean": round(float(null.mean()), 4),
            "null_95": [round(float(v), 4) for v in np.percentile(null, [2.5, 97.5])],
            "p_one_sided": round(float((1 + (null >= observed).sum()) / (n_perm + 1)), 4)}


def comparator(d, cfg, sel, observed, draws=N_C1):
    """C1: frequency-matched non-selected eligible words, each with its own best S pair."""
    rng = np.random.default_rng(np.random.SeedSequence(SEED).spawn(3)[2])
    elig, top = sel["eligible"], set(sel["top"].tolist())
    pool = np.array([i for i in range(len(elig)) if i not in top])
    occ = sel["n_occ_s"][elig]
    n, a, b, ga, gt = evaluate(d, cfg, elig[pool], sel["dir"][pool], sel["cls"][pool], e_pairs(d, cfg))
    nn, aa, bb = n.sum(1), a.sum(1), b.sum(1)
    near = []
    for t in sel["top"]:
        dist = sorted(range(len(pool)), key=lambda j: (abs(occ[pool[j]] - occ[t]), d["words"][elig[pool[j]]]))
        near.append(dist[:C1_POOL])
    near = np.array(near)
    vals = []
    for _ in range(draws):
        pick = near[np.arange(len(near)), rng.integers(0, C1_POOL, len(near))]
        ok = nn[pick] > 0
        vals.append(((aa[pick] - bb[pick])[ok] / nn[pick][ok]).mean())
    vals = np.array(vals)
    return {"draws": draws, "mean_m_within_e": round(float(vals.mean()), 4),
            "range_95": [round(float(v), 4) for v in np.percentile(vals, [2.5, 97.5])],
            "share_of_draws_at_or_above_primary": round(float((vals >= observed).mean()), 4)}


def parse_report(d):
    kinds = {}
    agree = {}
    for (kind, gkey, vkey), field in zip((parse_group(n) for n in d["names"]), d["video_field"]):
        kinds[str(kind)] = kinds.get(str(kind), 0) + 1
        if kind == "channel":
            ch, vid = vkey[len("video:"):].split("/", 1)
            ok = field == f"[{ch}]_[{vid}].mp4"
        elif kind == "account":
            acc, num = vkey[len("video:"):].rsplit("/", 1)
            ok = acc in field and f"video{num}" in field
        elif kind == "audioset":
            ok = gkey[len("audioset:"):] in field
        else:
            continue
        agree.setdefault(kind, [0, 0])[0] += ok
        agree[kind][1] += 1
    groups = {}
    for kind, gkey, _ in (parse_group(n) for n in d["names"]):
        if kind:
            groups.setdefault(kind, set()).add(gkey)
    return {"sentences_by_kind": kinds, "groups_by_kind": {k: len(v) for k, v in groups.items()},
            "video_field_agrees": {k: f"{v[0]}/{v[1]}" for k, v in agree.items()}}


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("data")
    p.add_argument("out")
    p.add_argument("--permutations", type=int, default=N_PERM)
    args = p.parse_args(argv)
    t0 = time.time()
    d = load(args.data)
    out = {"test": "T-86", "revision": REVISION, "inputs_sha256": PINNED, "seed": SEED,
           "python": platform.python_version(), "numpy": np.__version__,
           "counts": d["counts"], "class_labels": d["labels"], "parse": parse_report(d)}
    res, cfg, sel, chosen, arrays = run(d)
    out["primary"] = res
    out["primary_words"] = per_word(d, sel, chosen, arrays)
    print(json.dumps(res), flush=True)
    out["permutation"] = permutation(d, cfg, chosen, res["m_within_e"], args.permutations)
    out["controls"] = {"C1_comparator_words": comparator(d, cfg, sel, res["m_within_e"])}
    primary_words = {w["word"] for w in out["primary_words"]}
    for name, kw in (("C2_video_base_rates", {"strata": "video"}),
                     ("C3_audioset_singletons", {"audioset": True}),
                     ("C4_no_dog_removed", {"drop_nodog": True}),
                     ("C5_halves_swapped", {"swap": True}),
                     ("C6_sentence_positions", {"mode": "sentence"}),
                     ("C7_leave_word_out", {"loo": True})):
        r, _, s, ch, _ = run(d, **kw)
        r["selected_words_shared_with_primary"] = len(primary_words & {d["words"][w] for w in ch[0]})
        out["controls"][name] = r
        print(name, json.dumps(r), flush=True)
    out["seconds"] = round(time.time() - t0, 1)
    Path(args.out).write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
