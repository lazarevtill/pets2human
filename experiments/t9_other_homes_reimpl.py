"""T-9 blind reimplementation of PR #29: the eight CatMeows cats outside the ten-cat home.

Written only from the frozen plan texts of #29 (7a4a5d7) and T-9 (ae60694); see
research/runs/2026-12-23-t9-other-homes-reimpl.md. Imports no other experiment code.

    python -I experiments/t9_other_homes_reimpl.py DATASET_ZIP OUT.json [--audit]

Reads the WAVs inside the archive (no extraction). Writes aggregates only: no file names,
cat or owner codes, features or per-clip rows.
"""

import hashlib
import io
import json
import sys
import zipfile
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np
import scipy.fft
import scipy.stats
import soundfile as sf

ARCHIVE_SHA256 = "214000280e6ef33b10e39ef063ccc1f2f83d789ab57f2a5d111da63b06f659ae"
SR = 8000
SEED = 20261221
N_ORDERS = 20000
TOL = 1e-12
SIT_NAME = {"B": "brushing", "F": "food", "I": "isolation"}

PUBLISHED = {"vocal": 0.788, "handles": 0.443, "delta": 0.344, "vocal_ci": [0.49, 1.00],
             "delta_ci": [0.012, 0.677], "p": 0.00025, "verdict": "supported within scope"}
EXPECTED_COUNTS = {
    "clips": 439, "cats": 21, "homes": 11, "metric_cats": 10, "metric_clips": 187,
    "test_cats": 8, "test_homes": 8, "test_clips": 213, "test_sex": {"F": 7, "M": 1},
    "clips_per_test_cat": [54, 48, 27, 27, 26, 21, 5, 5],
    "sessions_per_test_cat": [2, 2, 3, 3, 3, 3, 3, 4], "unused_cat_clips": [5, 14, 20],
    "blocks": 47,
    "blocks_per_cell": {"brushing": [6, 6, 6], "food": [5, 5, 4], "isolation": [4, 7, 3, 1]},
    "matches": 128, "pairs": 24, "match_cats": 8,
    "other_situation_matches": 74, "other_situation_pairs": 22, "other_situation_cats": 8,
}


def stop(msg):
    raise SystemExit(f"stop: {msg}")


# ---------- admission ----------

def parse(name):
    base = name.rsplit("/", 1)[-1]
    if not base.endswith(".wav"):
        stop("not a wav")
    f = base[:-4].split("_")
    if len(f) != 6 or len(f[5]) != 3 or not f[5].isdigit():
        stop("unexpected name pattern")
    return {"name": name, "sit": f[0], "cat": f[1], "breed": f[2], "sex": f[3][0],
            "owner": f[4], "sess": int(f[5][0])}


def admit(names):
    """Drop clips whose owner code is not their cat's majority; stop on a tie."""
    recs = [parse(n) for n in names]
    by_cat = defaultdict(Counter)
    for r in recs:
        by_cat[r["cat"]][r["owner"]] += 1
    home = {}
    for cat, c in by_cat.items():
        top = c.most_common()
        if len(top) > 1 and top[0][1] == top[1][1]:
            stop("tie in a cat's owner codes")
        home[cat] = top[0][0]
    return [r for r in recs if r["owner"] == home[r["cat"]]], home


def cohorts(recs, home):
    cats_by_home = defaultdict(set)
    for cat, h in home.items():
        cats_by_home[h].add(cat)
    sizes = sorted((len(c) for c in cats_by_home.values()), reverse=True)
    if len(sizes) > 1 and sizes[0] == sizes[1]:
        stop("tie for the home with the most cats")
    metric_home = max(cats_by_home, key=lambda h: len(cats_by_home[h]))
    metric = sorted(cats_by_home[metric_home])
    sess = defaultdict(set)
    clips = Counter(r["cat"] for r in recs)
    for r in recs:
        sess[r["cat"]].add(r["sess"])
    others = [c for c in home if home[c] != metric_home]
    test = [c for c in others if len(sess[c]) >= 2]
    unused = [c for c in others if len(sess[c]) < 2]
    if len(test) < 5:
        stop("fewer than 5 test cats")
    test.sort(key=lambda c: (-clips[c], c))  # T01..: most clips first, tie by code
    return metric, test, unused


# ---------- features ----------

def mel_bank(n_fft=256, n_bands=20, lo=100.0, hi=3800.0):
    mel = lambda f: 2595.0 * np.log10(1.0 + f / 700.0)
    hz = 700.0 * (10.0 ** (np.linspace(mel(lo), mel(hi), n_bands + 2) / 2595.0) - 1.0)
    f = np.arange(n_fft // 2 + 1) * SR / n_fft
    bank = np.zeros((n_bands, f.size))
    for b in range(n_bands):
        l, c, u = hz[b], hz[b + 1], hz[b + 2]
        bank[b] = np.maximum(0.0, np.minimum((f - l) / (c - l), (u - f) / (u - c)))
    return bank


BANK = mel_bank()
HANN200 = np.hanning(200)


def frames(x, size=200, hop=80):
    """Frame f covers samples hop*f to hop*f + size - 1; no padding, partial frame dropped."""
    if len(x) < size:
        return np.empty((0, size))
    return np.lib.stride_tricks.sliding_window_view(x, size)[::hop]


def cepstra(seg, power_scale=1.0):
    fr = frames(seg - seg.mean())
    p = np.abs(np.fft.rfft(fr * HANN200, 256, axis=1)) ** 2 / power_scale
    return scipy.fft.dct(np.log(p @ BANK.T + 1.0), type=2, norm="ortho", axis=1)[:, :13]


def summary(segments, power_scale=1.0):
    c = np.vstack([cepstra(s, power_scale) for s in segments])
    if len(c) == 0:
        stop("segment without a frame")
    return np.concatenate([c[:, 1:13].mean(0), c.std(0)])


def vocal_segment(x):
    v = x[4000:len(x) - 4000]
    if len(v) < 200:
        stop("vocal segment shorter than 200 samples")
    return v


def vocal_features(x, dur="clip", power_scale=1.0):
    v = vocal_segment(x)
    d = len(x) if dur == "clip" else len(v)
    return np.append(summary([v], power_scale), np.log(d / SR))


def handle_features(x, join="pooled", power_scale=1.0):
    h = [x[:3200], x[-3200:]]
    return summary(h if join == "pooled" else [np.concatenate(h)], power_scale)


HANN240 = np.hanning(240)
_rw = np.fft.irfft(np.abs(np.fft.rfft(HANN240, 512)) ** 2)[:82]
RW = _rw / _rw[0]


def f0_track(seg):
    """Own Boersma-style autocorrelation tracker; returns (f0 per frame, voiced mask)."""
    fr = frames(seg - seg.mean(), 240, 80)
    if len(fr) == 0:
        return np.empty(0), np.empty(0, bool)
    ra = np.fft.irfft(np.abs(np.fft.rfft(fr * HANN240, 512, axis=1)) ** 2, axis=1)[:, :82]
    e = ra[:, 0]
    r = np.where(e[:, None] > 0, ra / np.where(e > 0, e, 1.0)[:, None], 0.0) / RW
    lag = 6 + np.argmax(r[:, 6:81], axis=1)
    rows = np.arange(len(fr))
    y0, y1, y2 = r[rows, lag - 1], r[rows, lag], r[rows, lag + 1]
    den = y0 - 2 * y1 + y2
    # parabola only where it is a true peak (den < 0); avoids division by zero
    d = np.where(den < 0, 0.5 * (y0 - y2) / np.where(den < 0, den, -1.0), 0.0)
    f0 = SR / (lag + np.clip(d, -1.0, 1.0))
    return f0, (y1 >= 0.45) & (e > 0)


def pitch_features(x, dur="clip"):
    """Median, 10-90% spread, last-third minus first-third of log2 F0, ln duration.
    Returns (features, used_all_frames)."""
    v = vocal_segment(x)
    f0, voiced = f0_track(v)
    if len(f0) == 0:
        stop("pitch arm: clip without a frame")
    fallback = not voiced.any()
    lf = np.log2(f0 if fallback else f0[voiced])
    m = len(lf)
    idx = np.arange(m)
    change = lf[idx >= 2 * m / 3].mean() - lf[idx < m / 3].mean() if m >= 3 else 0.0
    d = len(x) if dur == "clip" else len(v)
    feats = [np.median(lf), np.percentile(lf, 90) - np.percentile(lf, 10), change, np.log(d / SR)]
    return np.array(feats), fallback


# ---------- scaling and blocks ----------

def scaling(X, cats):
    """W = diag(1/s) (0.5 R + 0.5 I)^(-1/2) from within-cat covariance (label-free per cat)."""
    cats = np.asarray(cats)
    res = X.copy()
    for c in np.unique(cats):
        res[cats == c] -= X[cats == c].mean(0)
    S = res.T @ res / (len(X) - len(np.unique(cats)))
    s = np.sqrt(np.diag(S))
    if np.any(s == 0):
        stop("constant feature in the metric cats")
    R = S / np.outer(s, s)
    lam, V = np.linalg.eigh(0.5 * R + 0.5 * np.eye(len(s)))
    return np.diag(1.0 / s) @ (V @ np.diag(lam ** -0.5) @ V.T)


def structure(test_recs, test_cats):
    """Blocks, cells and matches of the test cats (codes stay in memory only)."""
    blocks = sorted({(r["sit"], r["sess"], r["cat"]) for r in test_recs})
    bidx = {b: i for i, b in enumerate(blocks)}
    members = [[] for _ in blocks]
    for k, r in enumerate(test_recs):
        members[bidx[(r["sit"], r["sess"], r["cat"])]].append(k)
    cells = sorted({b[:2] for b in blocks})
    cell_blocks = {c: [bidx[b] for b in blocks if b[:2] == c] for c in cells}  # sorted by cat
    pos = {(c, blocks[bi][2]): p for c in cells for p, bi in enumerate(cell_blocks[c])}
    rank = {c: i for i, c in enumerate(test_cats)}
    matches = []  # (cat_i, cat_j, u, v)
    for ci, cj in combinations(sorted(test_cats), 2):
        for u, v in combinations(cells, 2):
            if u[1] != v[1] and all((c, k) in pos for c in (u, v) for k in (ci, cj)):
                matches.append((ci, cj, u, v))
    return {"blocks": blocks, "members": members, "cells": cells, "cell_blocks": cell_blocks,
            "pos": pos, "matches": matches, "rank": rank}


def draw_orders(st, n_orders=N_ORDERS, seed=SEED):
    rng = np.random.default_rng(seed)
    perms = {c: np.empty((n_orders, len(st["cell_blocks"][c])), int) for c in st["cells"]}
    for c in st["cells"]:
        perms[c][0] = np.arange(perms[c].shape[1])
    for k in range(1, n_orders):
        for c in st["cells"]:
            perms[c][k] = rng.permutation(perms[c].shape[1])
    return perms


def match_index(st, perms):
    """Block index of each role (a_i, a_j, b_i, b_j) for every order and match: (K, M) each."""
    cb, pos = st["cell_blocks"], st["pos"]
    cols = {k: [] for k in ("ai", "aj", "bi", "bj")}
    for ci, cj, u, v in st["matches"]:
        for key, cell, cat in (("ai", u, ci), ("aj", u, cj), ("bi", v, ci), ("bj", v, cj)):
            cols[key].append(np.asarray(cb[cell])[perms[cell][:, pos[(cell, cat)]]])
    return {k: np.stack(v, axis=1) for k, v in cols.items()}


def match_scores(B, idx):
    G = B @ B.T
    lhs = G[idx["ai"], idx["bi"]] + G[idx["aj"], idx["bj"]]
    rhs = G[idx["ai"], idx["bj"]] + G[idx["aj"], idx["bi"]]
    return (lhs > rhs) + 0.5 * (lhs == rhs)


def pair_means(scores, matches, keep):
    """Per-pair mean of the kept matches. scores: (K, M). Returns (K, P) and pair keys."""
    keys = sorted({(m[0], m[1]) for m, k in zip(matches, keep) if k})
    P = np.zeros((len(matches), len(keys)))
    col = {p: i for i, p in enumerate(keys)}
    cnt = Counter((m[0], m[1]) for m, k in zip(matches, keep) if k)
    for r, (m, k) in enumerate(zip(matches, keep)):
        if k:
            P[r, col[(m[0], m[1])]] = 1.0 / cnt[(m[0], m[1])]
    return scores @ P, keys


def jackknife(pair_true, keys, cats, lo, hi, centre="full"):
    """Leave one cat out; t(n-1) interval clipped to [lo, hi]. pair_true: per-pair values."""
    est = pair_true.mean()
    loo = np.array([pair_true[[c not in k for k in keys]].mean() for c in cats])
    n = len(cats)
    se = np.sqrt((n - 1) / n * ((loo - loo.mean()) ** 2).sum())
    mid = est if centre == "full" else n * est - (n - 1) * loo.mean()
    t = scipy.stats.t.ppf(0.975, n - 1)
    return [float(max(lo, mid - t * se)), float(min(hi, mid + t * se))], loo


def p_value(stat):
    return float(np.mean(stat >= stat[0] - TOL))


def verdict(p, p_vocal, vocal_ci, delta_ci, p_pitch=None):
    if p <= 0.01 and delta_ci[0] > 0:
        v = "supported within scope"
    elif p > 0.05 and (vocal_ci[1] < 0.75 or delta_ci[1] < 0):
        v = "contradicted"
    else:
        v = "inconclusive"
    wording = None
    if p_vocal <= 0.01 and delta_ci[0] <= 0:
        wording = "cat plus home"
    elif v == "supported within scope" and p_pitch is not None and p_pitch > 0.05:
        wording = "cat plus headset or home"
    return v, wording


def block_vectors(F, W, members):
    Z = F @ W
    return np.stack([Z[m].mean(0) for m in members])


def analyse(arms, st, idx, keep_sets, centre="full"):
    """arms: name -> block matrix. Returns accuracies, p-values, intervals, verdict."""
    out = {}
    for label, keep in keep_sets.items():
        acc, pair_true, keys = {}, {}, None
        for a, B in arms.items():
            pm, keys = pair_means(match_scores(B, idx), st["matches"], keep)
            acc[a], pair_true[a] = pm.mean(1), pm[0]
        cats = sorted({c for k in keys for c in k})
        res = {"matches": int(sum(keep)), "pairs": len(keys), "cats": len(cats)}
        for a in arms:
            ci, loo = jackknife(pair_true[a], keys, cats, 0.0, 1.0, centre)
            res[a] = {"accuracy": float(acc[a][0]), "p": p_value(acc[a]), "ci": ci,
                      "loo_range": [float(loo.min()), float(loo.max())],
                      "null_mean": float(acc[a][1:].mean())}
        for a in [x for x in arms if x != "handles"]:
            d = acc[a] - acc["handles"]
            ci, loo = jackknife(pair_true[a] - pair_true["handles"], keys, cats, -1.0, 1.0, centre)
            res[f"{a}_minus_handles"] = {"delta": float(d[0]), "p": p_value(d), "ci": ci,
                                         "loo_range": [float(loo.min()), float(loo.max())]}
        if "vocal" in arms:
            pv, dv = res["vocal"], res["vocal_minus_handles"]
            p = max(pv["p"], dv["p"])
            pp = res["pitch"]["p"] if "pitch" in res else None
            v, w = verdict(p, pv["p"], pv["ci"], dv["ci"], pp)
            res["primary_p"], res["verdict"], res["wording_limit"] = p, v, w
        if "pitch" in arms:
            pt, dp = res["pitch"], res["pitch_minus_handles"]
            res["pitch_as_vocal"] = dict(zip(("verdict", "wording_limit"),
                                             verdict(max(pt["p"], dp["p"]), pt["p"], pt["ci"], dp["ci"])))
            res["pitch_as_vocal"]["p"] = max(pt["p"], dp["p"])
        if label == "primary":
            res["per_cat"] = per_cat(pair_true, keys, st)
        out[label] = res
    return out


def per_cat(pair_true, keys, st):
    rows = []
    for c, r in sorted(st["rank"].items(), key=lambda x: x[1]):
        sel = [c in k for k in keys]
        rows.append({"cat": f"T{r + 1:02d}", "pairs": int(sum(sel)),
                     **{a: float(pair_true[a][sel].mean()) for a in ("vocal", "handles")}})
    return rows


# ---------- pre-score audit: shared audio between sessions ----------

def loudest(x, n=2000):
    y = x - x.mean()
    c = np.concatenate([[0.0], np.cumsum(y * y)])
    s = int(np.argmax(c[n:] - c[:-n]))
    return x[s:s + n]


def best_r(query, target):
    """Max Pearson r of query against every same-length window of target (window-centred)."""
    L = len(query)
    if len(target) < L:
        return None
    q = query - query.mean()
    qn = np.sqrt((q * q).sum())
    nfft = 1 << int(np.ceil(np.log2(len(target) + L)))
    num = np.fft.irfft(np.fft.rfft(target, nfft) * np.conj(np.fft.rfft(q, nfft)), nfft)[:len(target) - L + 1]
    c1 = np.concatenate([[0.0], np.cumsum(target)])
    c2 = np.concatenate([[0.0], np.cumsum(target * target)])
    s1, s2 = c1[L:] - c1[:-L], c2[L:] - c2[:-L]
    var = np.maximum(s2 - s1 * s1 / L, 0.0)
    r = np.where(var > 1e-9, num / (qn * np.sqrt(np.where(var > 1e-9, var, 1.0))), 0.0)
    return float(r.max()) if qn > 0 else 0.0


def shared_audio_audit(xs, sess):
    q = [loudest(x) for x in xs]
    n_cmp = n_hit = 0
    top = -1.0
    for i in range(len(xs)):
        for j in range(len(xs)):
            if sess[i] != sess[j]:
                r = best_r(q[i], xs[j])
                if r is not None:
                    n_cmp += 1
                    n_hit += r > 0.90
                    top = max(top, r)
    return {"comparisons": n_cmp, "above_0.90": int(n_hit), "max_r": round(top, 4)}


# ---------- main ----------

def read_archive(path):
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if h != ARCHIVE_SHA256:
        stop("archive digest differs")
    zf = zipfile.ZipFile(path)
    names = sorted(n for n in zf.namelist() if n.startswith("dataset/") and n.endswith(".wav"))
    if len(names) != 440:
        stop(f"{len(names)} wavs, not 440")
    audio = {}
    for n in names:
        with sf.SoundFile(io.BytesIO(zf.read(n))) as f:
            if (f.samplerate, f.channels, f.subtype) != (SR, 1, "PCM_16"):
                stop("unexpected wav format")
            audio[n] = f.read(dtype="int16").astype(np.float64)
    return names, audio


def counts(recs, home, metric, test, unused, st):
    clips = Counter(r["cat"] for r in recs)
    sess = defaultdict(set)
    sex = {}
    for r in recs:
        sess[r["cat"]].add(r["sess"])
        sex[r["cat"]] = r["sex"]
    test_set = set(test)
    per_cell = defaultdict(list)
    for c in st["cells"]:
        per_cell[SIT_NAME[c[0]]].append(len(st["cell_blocks"][c]))
    other = [m[2][0] != m[3][0] for m in st["matches"]]
    om = [m for m, k in zip(st["matches"], other) if k]
    return {
        "clips": len(recs), "cats": len(home), "homes": len(set(home.values())),
        "metric_cats": len(metric), "metric_clips": sum(clips[c] for c in metric),
        "test_cats": len(test), "test_homes": len({home[c] for c in test}),
        "test_clips": sum(r["cat"] in test_set for r in recs),
        "test_sex": dict(sorted(Counter(sex[c] for c in test).items())),
        "clips_per_test_cat": [clips[c] for c in test],
        "sessions_per_test_cat": sorted(len(sess[c]) for c in test),
        "unused_cat_clips": sorted(clips[c] for c in unused),
        "blocks": len(st["blocks"]), "blocks_per_cell": dict(per_cell),
        "matches": len(st["matches"]), "pairs": len({m[:2] for m in st["matches"]}),
        "match_cats": len({c for m in st["matches"] for c in m[:2]}),
        "other_situation_matches": len(om), "other_situation_pairs": len({m[:2] for m in om}),
        "other_situation_cats": len({c for m in om for c in m[:2]}),
    }


def reproduction(cnt, res):
    count_diff = sorted(k for k in EXPECTED_COUNTS if cnt.get(k) != EXPECTED_COUNTS[k])
    gaps = {"vocal": res["vocal"]["accuracy"] - PUBLISHED["vocal"],
            "handles": res["handles"]["accuracy"] - PUBLISHED["handles"],
            "delta": res["vocal_minus_handles"]["delta"] - PUBLISHED["delta"]}
    within = abs(gaps["vocal"]) <= 0.02 and abs(gaps["handles"]) <= 0.02 and abs(gaps["delta"]) <= 0.03
    same_verdict = res["verdict"] == PUBLISHED["verdict"]
    if count_diff or not same_verdict:
        status = "not reproduced"
    elif within:
        status = "reproduced"
    else:
        status = "verdict reproduced, numbers not"
    return {"status": status, "count_differences": count_diff,
            "gaps": {k: round(v, 4) for k, v in gaps.items()}, "within_tolerance": within,
            "same_verdict": same_verdict}


def main(argv):
    if len(argv) < 3:
        raise SystemExit(__doc__)
    zpath, out = argv[1], argv[2]
    names, audio = read_archive(zpath)
    recs, home = admit(names)
    metric, test, unused = cohorts(recs, home)
    test_set, metric_set = set(test), set(metric)
    test_recs = [r for r in recs if r["cat"] in test_set]
    metric_recs = [r for r in recs if r["cat"] in metric_set]
    st = structure(test_recs, test)
    cnt = counts(recs, home, metric, test, unused, st)
    lens = np.array([len(audio[r["name"]]) for r in recs])
    report = {"run": "T-9 blind reimplementation of #29", "archive_sha256": ARCHIVE_SHA256,
              "counts": cnt, "expected_counts": EXPECTED_COUNTS,
              "count_differences": sorted(k for k in EXPECTED_COUNTS if cnt.get(k) != EXPECTED_COUNTS[k]),
              "clip_seconds": {"min": float(lens.min() / SR), "median": float(np.median(lens) / SR),
                               "max": float(lens.max() / SR)}}
    if "--audit" in argv:
        print(json.dumps(report, indent=1))
        return
    xs = [audio[r["name"]] for r in test_recs]
    report["shared_audio_audit"] = shared_audio_audit(xs, [r["sess"] for r in test_recs])
    print("shared-audio audit:", report["shared_audio_audit"], flush=True)
    if report["shared_audio_audit"]["above_0.90"]:
        report["status"] = "blocked: shared audio between sessions"
        json.dump(report, open(out, "w"), indent=1)
        return
    perms = draw_orders(st)
    idx = match_index(st, perms)
    other = [m[2][0] != m[3][0] for m in st["matches"]]
    keeps = {"primary": [True] * len(st["matches"]), "other_situation": other}

    def arm(feat, recs_):
        return np.stack([feat(audio[r["name"]]) for r in recs_])

    def blocks_for(feat):
        W = scaling(arm(feat, metric_recs), [r["cat"] for r in metric_recs])
        return block_vectors(arm(feat, test_recs), W, st["members"])

    pitch_rows = [pitch_features(audio[r["name"]]) for r in metric_recs + test_recs]
    fallback = sum(fb for _, fb in pitch_rows)
    nm = len(metric_recs)
    Pm = np.stack([f for f, _ in pitch_rows[:nm]])
    Pt = np.stack([f for f, _ in pitch_rows[nm:]])
    pitch_B = block_vectors(Pt, scaling(Pm, [r["cat"] for r in metric_recs]), st["members"])

    arms = {"vocal": blocks_for(vocal_features), "handles": blocks_for(handle_features),
            "pitch": pitch_B}
    res = analyse(arms, st, idx, keeps)
    report["primary"] = res["primary"]
    report["other_situation"] = res["other_situation"]
    report["pitch_clips_without_voiced_frame"] = int(fallback)
    report["reproduction"] = reproduction(cnt, res["primary"])
    report["published"] = PUBLISHED
    print("primary:", json.dumps({k: res["primary"][k] for k in ("vocal", "handles", "vocal_minus_handles",
                                                                 "primary_p", "verdict", "wording_limit")}), flush=True)
    sens = {}
    sens["S1_handles_concatenated"] = analyse(
        {"vocal": arms["vocal"], "handles": blocks_for(lambda x: handle_features(x, "concat"))},
        st, idx, {"primary": keeps["primary"]})["primary"]
    sens["S2_duration_of_vocal_segment"] = analyse(
        {"vocal": blocks_for(lambda x: vocal_features(x, "vocal")), "handles": arms["handles"]},
        st, idx, {"primary": keeps["primary"]})["primary"]
    sens["S3_power_divided_by_256"] = analyse(
        {"vocal": blocks_for(lambda x: vocal_features(x, power_scale=256.0)),
         "handles": blocks_for(lambda x: handle_features(x, power_scale=256.0))},
        st, idx, {"primary": keeps["primary"]})["primary"]
    sens["S4_bias_corrected_jackknife"] = analyse(
        {"vocal": arms["vocal"], "handles": arms["handles"]}, st, idx,
        {"primary": keeps["primary"]}, centre="bias_corrected")["primary"]
    for v in sens.values():
        v.pop("per_cat", None)
    report["sensitivity"] = sens
    report["n_orders"], report["seed"] = N_ORDERS, SEED
    with open(out, "w") as f:
        json.dump(report, f, indent=1)
    print("reproduction:", report["reproduction"])


if __name__ == "__main__":
    main(sys.argv)
