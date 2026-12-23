"""T-9: independent rebuild of #77's iNaturalist cat background-observer match.

Written from #77's frozen plan text (32f8975) and the readings A1-A18 in
research/runs/2026-12-23-t9-inat-background-reimpl.md, without #77's code.
Reads the private S88 cache and S65 YAMNet; writes aggregates only.

    python -I experiments/inat_background_reimpl.py CACHE/inaturalist-cats CACHE/S65 --out OUT.json --workers 2
"""
import argparse
import csv
import datetime
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

try:
    import numpy as np
except ImportError:  # the offline CI has no third-party packages
    np = None

MANIFEST_SHA256 = "01b9f90cf899f1ffd5dfb68eb44b06a15cf48a4a3670c55d8b8cbf12a05c135e"
YAMNET_SHA256 = "4d8b4a53282dc83ef04e3e7dbc4fbc98082e34e44ed798e16c3a0cdd4c584faf"
SEED = 20261222
DRAWS = 10_000
ORDERS = 10_000  # including the true order
PUBLISHED = 0.770
CAT_ONLY = list(range(76, 81))
VOICE = list(range(19)) + [24]
FLAG_SET = sorted(set([67, 68] + CAT_ONLY + VOICE))
THRESHOLD = 0.1
WIN, HOP16, PAD = 15_600, 3_200, 7_800
FRAME, STEP, NFFT, SR8 = 200, 80, 256, 8_000
BG_MIN, VOC_MIN = 200, 50
NEAR_LEN, NEAR_R, NEAR_DB = 2_000, 0.90, 1e-8


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- features (pure NumPy)

def mel_bank(variant="hz"):
    """20 unnormalized HTK-mel triangles, 100-3800 Hz, on the 129 bins of a 256-point FFT at 8 kHz (A9, S2)."""
    mel = lambda f: 2595.0 * np.log10(1.0 + f / 700.0)
    pts_mel = np.linspace(mel(100.0), mel(3800.0), 22)
    pts_hz = 700.0 * (10.0 ** (pts_mel / 2595.0) - 1.0)
    freqs = np.arange(NFFT // 2 + 1) * SR8 / NFFT
    axis, pts = (freqs, pts_hz) if variant == "hz" else (mel(freqs), pts_mel)
    bank = np.zeros((20, freqs.size))
    for b in range(20):
        lo, c, hi = pts[b], pts[b + 1], pts[b + 2]
        rise = (axis - lo) / (c - lo)
        fall = (hi - axis) / (hi - c)
        bank[b] = np.clip(np.minimum(rise, fall), 0.0, None)
    return bank


def dct_matrix(n=20, k=13):
    """Orthonormal DCT-II rows 0..k-1."""
    m = np.arange(k)[:, None]
    i = np.arange(n)[None, :]
    d = np.sqrt(2.0 / n) * np.cos(np.pi * m * (i + 0.5) / n)
    d[0] /= np.sqrt(2.0)
    return d


if np is not None:
    BANKS = {"hz": mel_bank("hz"), "mel": mel_bank("mel")}
    DCT = dct_matrix()
    HANN = np.hanning(FRAME)


def frames_of(y):
    if y.size < FRAME:
        return np.zeros((0, FRAME))
    return np.lib.stride_tricks.sliding_window_view(y, FRAME)[::STEP]


def select_frames(y, flagged, cat_only):
    """Background and vocal frame indices (A7, A8)."""
    fr = frames_of(y)
    if fr.shape[0] == 0 or flagged.size == 0:
        return np.zeros(0, int), np.zeros(0, int)
    energy = np.einsum("ij,ij->i", fr, fr)
    centre = (STEP * np.arange(fr.shape[0]) + 99.5) / SR8
    win = np.clip(np.rint(centre / 0.2).astype(int), 0, flagged.size - 1)
    bg = np.flatnonzero(~flagged[win] & (energy < np.percentile(energy, 30)))
    voc = np.flatnonzero(cat_only[win] & (energy >= np.percentile(energy, 70)))
    return bg, voc


def cepstra(y, idx, variant="hz"):
    """T-9's 25 features on the chosen frames: mean of c1..c12, population SD of c0..c12 (A9)."""
    fr = frames_of(y)[idx] * HANN
    power = np.abs(np.fft.rfft(fr, NFFT, axis=1)) ** 2
    c = np.log(power @ BANKS[variant].T + 1.0) @ DCT.T
    return np.concatenate([c[:, 1:].mean(0), c.std(0)])


def whitener(x):
    """T-9's whitener: W = diag(1/s) (0.5 R + 0.5 I)^(-1/2), spread around the overall mean (A10)."""
    s_mat = np.cov(x, rowvar=False, ddof=1)
    s = np.sqrt(np.diag(s_mat))
    r = s_mat / np.outer(s, s)
    vals, vecs = np.linalg.eigh(0.5 * r + 0.5 * np.eye(r.shape[0]))
    return np.diag(1.0 / s) @ (vecs * vals ** -0.5) @ vecs.T


# ---------------------------------------------------------------- near copies (A11)

def loudest(y):
    if y.size < NEAR_LEN:
        return None
    c = np.concatenate([[0.0], np.cumsum(y * y)])
    t = y[int(np.argmax(c[NEAR_LEN:] - c[:-NEAR_LEN])):][:NEAR_LEN]
    return t - t.mean()


def peak_ncc(t_c, x):
    """Largest normalized cross-correlation of a centred template against every full window of x.

    x is the integer-valued 8 kHz signal; window sums use exact int64 cumulative sums, and windows
    more than 80 dB below the loudest window of x are skipped.
    """
    if t_c is None or x.size < t_c.size:
        return None
    n, L = x.size, t_c.size
    xi = np.rint(x).astype(np.int64)
    c1 = np.concatenate([[0], np.cumsum(xi)])
    c2 = np.concatenate([[0], np.cumsum(xi * xi)])
    s1 = c1[L:] - c1[:-L]
    s2 = c2[L:] - c2[:-L]
    energy = (L * s2 - s1 * s1).astype(np.float64) / L  # centred energy, exact before the division
    keep = energy >= NEAR_DB * energy.max() if energy.max() > 0 else np.zeros(energy.size, bool)
    if not keep.any():
        return None
    size = 1 << int(np.ceil(np.log2(n + L)))
    num = np.fft.irfft(np.fft.rfft(x.astype(np.float64), size) * np.conj(np.fft.rfft(t_c, size)), size)[: n - L + 1]
    r = num[keep] / (np.linalg.norm(t_c) * np.sqrt(energy[keep]))
    return float(r.max())


# ---------------------------------------------------------------- swap test (A12-A17)

def date_pairs(blocks):
    """blocks: list of (date_ordinal, block_index) sorted by date; all pairs d < d'."""
    return [(blocks[a], blocks[b]) for a in range(len(blocks)) for b in range(a + 1, len(blocks))]


def match_table(observer_blocks):
    """All matches between scored observers. observer_blocks: list (per observer) of sorted (date, block)."""
    rows = []
    pairs = []
    n = len(observer_blocks)
    dp = [date_pairs(b) for b in observer_blocks]
    for i in range(n):
        for j in range(i + 1, n):
            pid = len(pairs)
            pairs.append((i, j))
            for (d, ai), (d2, bi) in dp[i]:
                for (e, aj), (e2, bj) in dp[j]:
                    rows.append((pid, ai, bi, aj, bj, d, d2, e, e2))
    t = np.array(rows, dtype=np.int64).reshape(-1, 9)
    return dict(pair=t[:, 0], ai=t[:, 1], bi=t[:, 2], aj=t[:, 3], bj=t[:, 4],
                d=t[:, 5], d2=t[:, 6], e=t[:, 7], e2=t[:, 8], pairs=np.array(pairs, dtype=np.int64).reshape(-1, 2))


def match_scores(gram, m, order=None):
    p = np.arange(gram.shape[0]) if order is None else order
    s = gram[p[m["ai"]], p[m["bi"]]] + gram[p[m["aj"]], p[m["bj"]]] - gram[p[m["ai"]], p[m["bj"]]] - gram[p[m["aj"]], p[m["bi"]]]
    return (s > 0) + 0.5 * (s == 0)


def pair_accuracy(scores, m, mask=None):
    """Mean match score per observer pair (NaN where the pair has no match under the mask)."""
    w = np.ones(scores.size) if mask is None else mask.astype(float)
    npairs = len(m["pairs"])
    cnt = np.bincount(m["pair"], weights=w, minlength=npairs)
    tot = np.bincount(m["pair"], weights=scores * w, minlength=npairs)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(cnt > 0, tot / cnt, np.nan)


def accuracy(acc):
    return float(np.nanmean(acc))


def bootstrap(acc, pairs, n_obs, rng, draws=DRAWS):
    ok = ~np.isnan(acc)
    a, pi, pj = acc[ok], pairs[ok, 0], pairs[ok, 1]
    out, skipped = [], 0
    for _ in range(draws):
        mult = np.bincount(rng.integers(0, n_obs, n_obs), minlength=n_obs).astype(float)
        w = mult[pi] * mult[pj]
        if w.sum() == 0:
            skipped += 1
            continue
        out.append(float(w @ a / w.sum()))
    lo, hi = np.percentile(out, [2.5, 97.5])
    return float(lo), float(hi), skipped


def null_p(gram, m, true_values, masks, rng, orders=ORDERS):
    """One-sided shuffle p for the primary and each mask, over the same orders (A15)."""
    hits = {k: 0 for k in true_values}
    nb = gram.shape[0]
    for _ in range(orders - 1):
        sc = match_scores(gram, m, rng.permutation(nb))
        for k, tv in true_values.items():
            if tv is None:
                continue
            a = pair_accuracy(sc, m, masks.get(k))
            if accuracy(a) >= tv:
                hits[k] += 1
    return {k: (1 + hits[k]) / orders if true_values[k] is not None else None for k in true_values}


def cosine_auc(vectors, observer_blocks, rng):
    """Check 4: per-observer AUC of own-block cosines against cosines with other observers' blocks."""
    u = vectors / np.linalg.norm(vectors, axis=1, keepdims=True)
    cos = u @ u.T
    allb = np.array([b for blocks in observer_blocks for _, b in blocks])
    aucs = []
    for blocks in observer_blocks:
        own = np.array([b for _, b in blocks])
        others = np.setdiff1d(allb, own)
        pos = cos[np.ix_(own, own)][np.triu_indices(own.size, 1)]
        neg = cos[np.ix_(own, others)].ravel()
        diff = pos[:, None] - neg[None, :]
        aucs.append(float(((diff > 0) + 0.5 * (diff == 0)).mean()))
    aucs = np.array(aucs)
    boots = [aucs[rng.integers(0, aucs.size, aucs.size)].mean() for _ in range(DRAWS)]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return dict(observers=int(aucs.size), auc=float(aucs.mean()), ci=[float(lo), float(hi)])


# ---------------------------------------------------------------- audio (needs PyAV and LiteRT)

def decode(path):
    """A3: PyAV decode, FFmpeg to planar float64, channel mean, FFmpeg resampling to 8 and 16 kHz."""
    import av
    with av.open(path) as cont:
        stream = cont.streams.audio[0]
        codec, rate = stream.codec_context.name, stream.codec_context.sample_rate
        conv, chunks, sr = None, [], None
        for frame in cont.decode(stream):
            if conv is None:
                sr = frame.sample_rate
                conv = av.AudioResampler(format="dblp", layout=frame.layout, rate=sr)
            chunks += [f.to_ndarray() for f in conv.resample(frame) if f is not None]
        if conv is not None:
            chunks += [f.to_ndarray() for f in conv.resample(None) if f is not None]
    if not chunks:
        raise ValueError("no samples")
    mono = np.concatenate(chunks, axis=1).mean(axis=0)
    if mono.size == 0:
        raise ValueError("no samples")
    out = {}
    for target in (SR8, 16_000):
        fr = av.AudioFrame.from_ndarray(np.ascontiguousarray(mono[None, :], dtype=np.float64), format="dbl", layout="mono")
        fr.sample_rate = sr
        rs = av.AudioResampler(format="dbl", layout="mono", rate=target)
        parts = [f.to_ndarray()[0] for f in rs.resample(fr) + rs.resample(None) if f is not None]
        out[target] = np.concatenate(parts)
    x8 = np.clip(np.rint(out[SR8] * 32768.0), -32768, 32767)
    return x8, out[16_000], codec, rate


_INTERP = None


def yamnet_scores(x16, model_path):
    global _INTERP
    if _INTERP is None:
        from ai_edge_litert.interpreter import Interpreter
        _INTERP = Interpreter(model_path=model_path, num_threads=1)
        _INTERP.allocate_tensors()
    it = _INTERP
    inp, out = it.get_input_details()[0]["index"], it.get_output_details()[0]["index"]
    q = np.percentile(np.abs(x16), 99.99)
    g = 0.9 / q if q > 0 else 1.0
    padded = np.concatenate([np.zeros(PAD), x16 * g, np.zeros(PAD)]).astype(np.float32)
    scores = []
    for k in range(x16.size // HOP16 + 1):
        it.set_tensor(inp, padded[HOP16 * k: HOP16 * k + WIN])
        it.invoke()
        scores.append(it.get_tensor(out)[0].copy())
    return np.array(scores)


def process(task):
    """Per recording: decode, gate, select frames, features. Returns no audio except the 8 kHz integers if asked."""
    path, model_path, keep_audio = task
    try:
        x8, x16, codec, rate = decode(path)
    except Exception as exc:  # A3: any decoding failure makes the file undecodable
        return dict(error=type(exc).__name__)
    sc = yamnet_scores(x16, model_path)
    flagged = (sc[:, FLAG_SET] > THRESHOLD).any(1)
    cat_only = (sc[:, CAT_ONLY].max(1) > THRESHOLD) & ~(sc[:, VOICE] > THRESHOLD).any(1)
    y = x8 - x8.mean()
    bg, voc = select_frames(y, flagged, cat_only)
    res = dict(codec=codec, rate=rate, seconds=x8.size / SR8, n_bg=int(bg.size), n_voc=int(voc.size), windows=int(flagged.size))
    for variant in ("hz", "mel"):
        res["bg_" + variant] = cepstra(y, bg, variant) if bg.size >= BG_MIN else None
        res["voc_" + variant] = cepstra(y, voc, variant) if voc.size >= VOC_MIN else None
    if keep_audio:
        res["x8"] = x8.astype(np.int16)
    return res


# ---------------------------------------------------------------- study

def load_manifest(cache):
    path = os.path.join(cache, "sounds_manifest.tsv")
    if sha256(path) != MANIFEST_SHA256:
        sys.exit("manifest digest differs")
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    for r in rows:
        if sha256(os.path.join(cache, r["sound_file"])) != r["sha256"]:
            sys.exit("a sound file's digest differs")
    return rows


def parse_date(s):
    s = (s or "").strip()
    return datetime.date.fromisoformat(s[:10]).toordinal() if s else None


def build_blocks(recs, arm, variant, dropped, w):
    """Blocks of the scored cohort in one arm: {(observer, date): mean of x·W}; then scored observers."""
    key = f"{arm}_{variant}"
    groups = {}
    for r in recs:
        if r["cohort"] and r["id"] not in dropped and r[key] is not None:
            groups.setdefault((r["observer"], r["date"]), []).append(r)
    blocks = {k: np.mean([g[key] @ w for g in v], axis=0) for k, v in groups.items()}
    per_obs = {}
    for (o, d) in blocks:
        per_obs.setdefault(o, []).append(d)
    scored = sorted(o for o, ds in per_obs.items() if len(ds) >= 2)
    return blocks, groups, scored, per_obs


def layout(blocks, scored, only=None):
    """Stack centred block vectors; observer_blocks as sorted (date, row) lists."""
    keys, obs_blocks = [], []
    for o in scored:
        ds = sorted(d for (oo, d) in blocks if oo == o and (only is None or (oo, d) in only))
        obs_blocks.append([(d, len(keys) + i) for i, d in enumerate(ds)])
        keys += [(o, d) for d in ds]
    v = np.array([blocks[k] for k in keys])
    return v - v.mean(0), obs_blocks, keys


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cache", help="S88 cache directory (inaturalist-cats)")
    ap.add_argument("yamnet", help="S65 directory with yamnet.tflite")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--extract-only", action="store_true", help="stop after feature extraction (no scoring)")
    args = ap.parse_args(argv)
    t0 = time.time()
    model = os.path.join(args.yamnet, "yamnet.tflite")
    if sha256(model) != YAMNET_SHA256:
        sys.exit("YAMNet digest differs")
    rows = load_manifest(args.cache)

    # A2, A3: exact copies keep the lowest sound ID
    by_hash = {}
    for r in sorted(rows, key=lambda r: int(r["sound_id"])):
        by_hash.setdefault(r["sha256"], r)
    unique = sorted(by_hash.values(), key=lambda r: int(r["sound_id"]))
    dated = {}
    for r in unique:
        if parse_date(r["observed_on"]) is not None:
            dated.setdefault(r["observer_login"], set()).add(parse_date(r["observed_on"]))
    multi = {o for o, ds in dated.items() if len(ds) >= 2}
    tasks = [(os.path.join(args.cache, r["sound_file"]), model,
              r["observer_login"] in multi and parse_date(r["observed_on"]) is not None) for r in unique]
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        results = list(ex.map(process, tasks, chunksize=1))
    t1 = time.time()

    recs, undecodable, errors = [], 0, {}
    for r, res in zip(unique, results):
        if "error" in res:
            undecodable += 1
            errors[res["error"]] = errors.get(res["error"], 0) + 1
            continue
        recs.append(dict(res, id=int(r["sound_id"]), observer=r["observer_login"], date=parse_date(r["observed_on"])))
    # A4: cohorts after copies and undecodable files are removed
    dates = {}
    for r in recs:
        if r["date"] is not None:
            dates.setdefault(r["observer"], set()).add(r["date"])
    for r in recs:
        r["cohort"] = r["date"] is not None and len(dates.get(r["observer"], ())) >= 2
    cohort = [r for r in recs if r["cohort"]]
    metric = [r for r in recs if not r["cohort"]]
    counts = dict(files=len(rows), exact_copies=len(rows) - len(unique), undecodable=undecodable, decode_errors=errors,
                  recordings=len(recs), cohort_recordings=len(cohort),
                  cohort_observers=len({r["observer"] for r in cohort}), metric_recordings=len(metric),
                  extraction_minutes=round((t1 - t0) / 60, 1))
    if args.extract_only:
        print(json.dumps(counts, indent=1))
        return

    # A11: near copies, all ordered pairs on different dates within an observer
    tmpl = {r["id"]: loudest(r["x8"] - r["x8"].astype(np.float64).mean()) for r in cohort}
    flagged_pairs, compared = [], 0
    for o in sorted({r["observer"] for r in cohort}):
        rs = [r for r in cohort if r["observer"] == o]
        for a in rs:
            for b in rs:
                if a["id"] < b["id"] and a["date"] != b["date"]:
                    peaks = []
                    for t_rec, x_rec in ((a, b), (b, a)):
                        t = tmpl[t_rec["id"]]
                        if t is not None:
                            p = peak_ncc(t, x_rec["x8"].astype(np.float64))
                            if p is not None:
                                peaks.append(p)
                    compared += 1
                    if peaks and max(peaks) > NEAR_R:
                        flagged_pairs.append((a["id"], b["id"]))
    dropped = {max(p) for p in flagged_pairs}
    for r in recs:
        r.pop("x8", None)

    rng = np.random.default_rng(SEED)
    out = dict(test="T-9 independent rebuild of #77", plan="research/runs/2026-12-23-t9-inat-background-reimpl.md",
               seed=SEED, counts=counts)
    out["near_copies"] = dict(pairs_compared=compared, pairs_flagged=len(flagged_pairs), dropped=len(dropped))
    fmt = {r["id"]: (r["codec"], r["rate"]) for r in recs}

    def arm_setup(arm, variant, drop):
        key = f"{arm}_{variant}"
        mx = np.array([r[key] for r in metric if r[key] is not None])
        w = whitener(mx)
        blocks, groups, scored, per_obs = build_blocks(recs, arm, variant, drop, w)
        return mx.shape[0], w, blocks, groups, scored

    # primary, background arm
    n_metric_bg, w_bg, blocks, groups, scored = arm_setup("bg", "hz", dropped)
    vec, ob, keys = layout(blocks, scored)
    rec_in = sum(len(groups[k]) for k in keys)
    out["background_arm"] = dict(metric_recordings=n_metric_bg, eligible_cohort_recordings=sum(
        1 for r in cohort if r["bg_hz"] is not None), scored_observers=len(scored), scored_blocks=len(keys),
        scored_recordings=rec_in, blocks_per_observer=sorted((len(b) for b in ob), reverse=True))
    if len(scored) < 10:
        out["verdict"] = "not reproduced (stop rule: fewer than 10 observers)"
        json.dump(out, open(args.out, "w"), indent=1)
        return

    def format_ids(merge_pcm):
        ids, table = [], {}
        for k in keys:
            fs = {fmt[g["id"]] for g in groups[k]}
            if merge_pcm:
                fs = {("pcm" if c.startswith("pcm_") else c, r) for c, r in fs}
            ids.append(table.setdefault(fs.pop(), len(table)) if len(fs) == 1 else -1)
        return np.array(ids)

    def same(m, fid):
        f = fid[m["ai"]]
        return (f >= 0) & (fid[m["bi"]] == f) & (fid[m["aj"]] == f) & (fid[m["bj"]] == f)

    m = match_table(ob)
    gram = vec @ vec.T
    true = match_scores(gram, m)
    mk = {"check1_discordant": (m["d"] - m["e"]) * (m["d2"] - m["e2"]) < 0,
          "check2_same_format": same(m, format_ids(False)),
          "s4_same_format_pcm_merged": same(m, format_ids(True))}
    acc = pair_accuracy(true, m)
    res = {"primary": dict(acc=acc, A=accuracy(acc))}
    for k, v in mk.items():
        a = pair_accuracy(true, m, v)
        res[k] = dict(acc=a, A=accuracy(a) if (~np.isnan(a)).any() else None)
    n_obs = len(scored)
    lo, hi, skipped = bootstrap(res["primary"]["acc"], m["pairs"], n_obs, rng)
    true_vals = {"primary": res["primary"]["A"], "check1_discordant": res["check1_discordant"]["A"],
                 "check2_same_format": res["check2_same_format"]["A"]}
    pvals = null_p(gram, m, true_vals, {"check1_discordant": mk["check1_discordant"],
                                         "check2_same_format": mk["check2_same_format"]}, rng)
    A = res["primary"]["A"]
    out["primary"] = dict(A=A, ci=[lo, hi], p=pvals["primary"], observers=n_obs,
                          observer_pairs=int((~np.isnan(res["primary"]["acc"])).sum()), matches=int(m["pair"].size),
                          bootstrap_draws_skipped=skipped, orders=ORDERS)
    supported = lo > 0.5 and pvals["primary"] <= 0.05
    if abs(A - PUBLISHED) <= 0.02 and supported:
        verdict = "reproduced"
    elif lo <= 0.5 or abs(A - PUBLISHED) > 0.05:
        verdict = "not reproduced"
    else:
        verdict = "partly reproduced"
    out["decision"] = dict(published=PUBLISHED, difference=A - PUBLISHED, rule_77_supported=bool(supported), verdict=verdict)

    def check_entry(name, p=None):
        acc = res[name]["acc"]
        npairs = int((~np.isnan(acc)).sum())
        entry = dict(observer_pairs=npairs, matches=int(mk[name].sum()),
                     observers=int(len(set(m["pairs"][~np.isnan(acc)].ravel()))))
        if npairs < 5:
            entry["estimate"] = "not estimable"
            return entry
        clo, chi, _ = bootstrap(acc, m["pairs"], n_obs, rng)
        entry.update(A=res[name]["A"], ci=[clo, chi])
        if p is not None:
            entry["p"] = p
        return entry

    out["check1_discordant"] = check_entry("check1_discordant", pvals["check1_discordant"])
    out["check2_same_format"] = check_entry("check2_same_format", pvals["check2_same_format"])

    # check 3: vocal arm on blocks present in both arms
    n_metric_voc, w_voc, vblocks, vgroups, vscored = arm_setup("voc", "hz", dropped)
    both = set(blocks) & set(vblocks)
    per = {}
    for (o, d) in both:
        per.setdefault(o, []).append(d)
    obs3 = sorted(o for o, ds in per.items() if len(ds) >= 2)
    c3 = dict(metric_recordings_vocal=n_metric_voc, vocal_scored_observers=len(vscored), observers=len(obs3))
    if len(obs3) >= 4:  # 4 observers give 6 pairs; fewer cannot reach 5 pairs
        arms = {}
        for name, bl in (("vocal", vblocks), ("background", blocks)):
            v3, ob3, _ = layout(bl, obs3, only=both)
            m3 = match_table(ob3)
            g3 = v3 @ v3.T
            acc3 = pair_accuracy(match_scores(g3, m3), m3)
            arms[name] = (g3, m3, acc3)
        for name in ("vocal", "background"):
            g3, m3, acc3 = arms[name]
            clo, chi, _ = bootstrap(acc3, m3["pairs"], len(obs3), rng)
            c3[name] = dict(A=accuracy(acc3), ci=[clo, chi], observer_pairs=int((~np.isnan(acc3)).sum()),
                            matches=int(m3["pair"].size))
        hits = {"vocal": 0, "background": 0}
        nb = arms["vocal"][0].shape[0]
        for _ in range(ORDERS - 1):
            order = rng.permutation(nb)
            for name in hits:
                g3, m3, _ = arms[name]
                if accuracy(pair_accuracy(match_scores(g3, m3, order), m3)) >= c3[name]["A"]:
                    hits[name] += 1
        for name in hits:
            c3[name]["p"] = (1 + hits[name]) / ORDERS
    else:
        c3["estimate"] = "not estimable"
    out["check3_vocal_arm"] = c3
    out["check4_cosine_auc"] = cosine_auc(vec, ob, rng)

    # sensitivity, A only
    loo = []
    for i in range(n_obs):
        keep = (m["pairs"][:, 0] != i) & (m["pairs"][:, 1] != i)
        loo.append(float(np.nanmean(res["primary"]["acc"][keep])))
    sens = dict(s1_leave_one_observer_out=dict(min=min(loo), max=max(loo)))
    _, _, b2, _, sc2 = arm_setup("bg", "mel", dropped)
    v2, ob2, _ = layout(b2, sc2)
    m2 = match_table(ob2)
    sens["s2_mel_linear_triangles"] = dict(A=accuracy(pair_accuracy(match_scores(v2 @ v2.T, m2), m2)), observers=len(sc2))
    eligible = {r["id"] for r in cohort if r["bg_hz"] is not None}
    drop3 = {max(p) for p in flagged_pairs if p[0] in eligible and p[1] in eligible}
    _, _, b3, _, sc3 = arm_setup("bg", "hz", drop3)
    v3, ob3, _ = layout(b3, sc3)
    m3 = match_table(ob3)
    sens["s3_near_copies_after_eligibility"] = dict(A=accuracy(pair_accuracy(match_scores(v3 @ v3.T, m3), m3)),
                                                    observers=len(sc3), dropped=len(drop3))
    s4 = res["s4_same_format_pcm_merged"]
    sens["s4_same_format_pcm_merged"] = dict(A=s4["A"], observer_pairs=int((~np.isnan(s4["acc"])).sum()),
                                             matches=int(mk["s4_same_format_pcm_merged"].sum()))
    out["sensitivity"] = sens
    out["runtime_minutes"] = round((time.time() - t0) / 60, 1)
    out["versions"] = versions()
    with open(args.out, "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(dict(primary=out["primary"], decision=out["decision"]), indent=1))


def versions():
    import av
    from importlib.metadata import version
    return dict(python=sys.version.split()[0], numpy=np.__version__, av=av.__version__,
                ffmpeg=av.ffmpeg_version_info, ai_edge_litert=version("ai-edge-litert"))


if __name__ == "__main__":
    main()
