"""Does the quiet background of iNaturalist cat recordings match the observer across dates?
Plan: research/runs/2026-12-22-ext-inat-background-recorder.md (frozen in 32f8975, PR #77)

    python -m experiments.inat_background_recorder CACHE_DIR YAMNET_DIR OUT_DIR

CACHE_DIR holds the private sounds_manifest.tsv and sounds/; YAMNET_DIR holds S65 yamnet.tflite.
OUT_DIR is private and outside Git: per-recording features and a credit list. The printed JSON is
aggregate only. Nothing is fitted: the statistic is T-9's swap test with observers in place of cats.
"""

import argparse
import csv
import hashlib
import json
import os
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations
from multiprocessing import Pool
from pathlib import Path

from experiments.cat_identity_one_household import correct, framed, summary, whitener

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
try:
    import numpy as np
except ImportError:  # the offline CI has no third-party packages
    np = None

MANIFEST_SHA = "01b9f90cf899f1ffd5dfb68eb44b06a15cf48a4a3670c55d8b8cbf12a05c135e"
YAMNET_SHA = "4d8b4a53282dc83ef04e3e7dbc4fbc98082e34e44ed798e16c3a0cdd4c584faf"
SEED, DRAWS, ORDERS = 20261222, 10_000, 10_000
CAT = [67, 68, 76, 77, 78, 79, 80]  # Animal, Domestic animals, Cat, Purr, Meow, Hiss, Caterwaul
CAT_ONLY = [76, 77, 78, 79, 80]
VOICE = [*range(19), 24]  # speech, shouting, whispering, laughter and singing, as in #21
STEP = 3200  # YAMNet window centres every 0.2 s at 16 kHz
NEED = {"background": 200, "vocal": 50}  # frames of 10 ms: 2.0 s and 0.5 s


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def admit(cache):
    """Manifest rows after the digest checks, one per distinct file (lowest sound ID kept)."""
    if sha256(cache / "sounds_manifest.tsv") != MANIFEST_SHA:
        raise SystemExit("sounds_manifest.tsv differs from the pinned query")
    with open(cache / "sounds_manifest.tsv", newline="") as f:
        rows = sorted(csv.DictReader(f, delimiter="\t"), key=lambda r: int(r["sound_id"]))
    kept, seen = [], set()
    for r in rows:
        if sha256(cache / r["sound_file"]) != r["sha256"]:
            raise SystemExit(f"sound {r['sound_id']} differs from its pinned digest")
        if r["sha256"] not in seen:
            seen.add(r["sha256"])
            kept.append(r)
    return kept, len(rows) - len(kept)


def decode(path, rate):
    """Mono (channel average) at `rate`, via FFmpeg's resampler; also the codec and native rate."""
    import av
    with av.open(str(path)) as f:
        stream = f.streams.audio[0]
        resampler = av.AudioResampler(format="fltp", rate=rate)
        parts = [o.to_ndarray() for frame in f.decode(stream) for o in resampler.resample(frame)]
        parts += [o.to_ndarray() for o in resampler.resample(None)]
        info = (stream.codec_context.name, stream.codec_context.sample_rate)
    return np.concatenate(parts, axis=1).mean(0, dtype=float), info  # float64, as T-9 (fixed after scoring)


_yam = None


def _load(folder):
    global _yam
    from ai_edge_litert.interpreter import Interpreter
    _yam = Interpreter(str(Path(folder) / "yamnet.tflite"), num_threads=1)
    _yam.allocate_tensors()


def yamnet(x):
    """Highest cat, cat-only and voice scores of 0.975 s windows centred every 0.2 s (16 kHz input)."""
    i, o = _yam.get_input_details()[0], _yam.get_output_details()[0]
    x = np.clip(x * .9 / max(np.quantile(np.abs(x), .9999), 1e-9), -1, 1)  # as in #21
    x = np.pad(x, 7800).astype(np.float32)
    out = []
    for start in range(0, len(x) - 15600 + 1, STEP):
        _yam.set_tensor(i["index"], x[start:start + 15600].reshape(i["shape"]))
        _yam.invoke()
        s = _yam.get_tensor(o["index"])[0]
        out.append((s[CAT].max(), s[CAT_ONLY].max(), s[VOICE].max()))
    return np.array(out)


def masks(x8, scores):
    """Background and vocal frames among T-9's frames (200 samples every 80 at 8 kHz)."""
    energy = (framed(x8 - x8.mean()) ** 2).sum(1)
    if len(energy) == 0:
        return np.zeros(0, bool), np.zeros(0, bool)
    window = np.minimum(np.rint((80 * np.arange(len(energy)) + 100) / 1600).astype(int), len(scores) - 1)
    cat, cat_only, voice = scores[window].T
    low, high = np.percentile(energy, [30, 70])
    return (cat <= .1) & (voice <= .1) & (energy < low), (cat_only > .1) & (voice <= .1) & (energy >= high)


def cepstra(x8, mask, need):
    """T-9's 25 features over the selected frames, each frame its own segment; None if too few."""
    k = np.flatnonzero(mask)
    return summary(*(x8[80 * j:80 * j + 200] for j in k)) if len(k) >= need else None


def measure(path):
    try:
        x16, info = decode(path, 16000)
        x8 = np.round(np.clip(decode(path, 8000)[0], -1, 1) * 32767)  # 8 kHz, 16-bit scale as in CatMeows
    except Exception as error:  # reported as undecodable, never silently dropped
        return {"error": type(error).__name__}
    background, vocal = masks(x8, yamnet(x16))
    return {"codec": info[0], "rate": info[1], "seconds": len(x8) / 8000,
            "frames": {"background": int(background.sum()), "vocal": int(vocal.sum())},
            "background": cepstra(x8, background, NEED["background"]),
            "vocal": cepstra(x8, vocal, NEED["vocal"])}


def peak_similarity(template, y):
    """Highest normalized cross-correlation of `template` anywhere in `y`, in float64.

    Windows more than 80 dB below the loudest window of `y` are skipped: a running sum cannot
    resolve their energy. (Fixed after scoring: the first run summed float32 and gave r up to 716.)
    """
    from scipy.signal import correlate
    template, y = np.asarray(template, float), np.asarray(y, float)
    if len(y) < len(template) or not template.any():
        return 0.
    energy = np.r_[0, np.cumsum(y ** 2)]
    window = energy[len(template):] - energy[:-len(template)]
    ok = window > 1e-8 * window.max()
    if not ok.any():
        return 0.
    r = correlate(y, template, "valid", "fft")[ok] / (np.linalg.norm(template) * np.sqrt(window[ok]))
    return float(r.max())


def near_copies(cache, records):
    """Sound IDs to drop: within an observer, a loudest 0.25 s that recurs on another date (r > 0.90)."""
    drop, by = set(), defaultdict(list)
    for r in records:
        by[r["observer"]].append(r)
    for recs in by.values():
        audio = {}
        for r in recs:
            x = decode(cache / r["sound_file"], 8000)[0]
            c = np.r_[0, np.cumsum(x ** 2)]
            start = int((c[2000:] - c[:-2000]).argmax()) if len(x) > 2000 else 0
            audio[r["id"]] = x, x[start:start + 2000]
        for r, s in combinations(recs, 2):
            if r["day"] != s["day"] and max(peak_similarity(audio[r["id"]][1], audio[s["id"]][0]),
                                            peak_similarity(audio[s["id"]][1], audio[r["id"]][0])) > .9:
                drop.add(max(r["id"], s["id"]))
    return drop


# ------------------------------------------------------------------ scoring (no audio below)

def blocks(records, arm, W):
    """Block keys (observer, day) of observers with 2+ dates, and each block's mean of x·W."""
    groups = defaultdict(list)
    for r in records:
        if r[arm] is not None:
            groups[r["observer"], r["day"]].append(r[arm] @ W)
    dates = Counter(o for o, _ in groups)
    keys = sorted(k for k in groups if dates[k[0]] >= 2)
    return keys, np.array([np.mean(groups[k], 0) for k in keys])


def matchings(keys):
    """Rows (i, j, a_i, b_i, a_j, b_j): every date pair of observer i (earlier first) with every date
    pair of observer j. Observers are numbered in sorted order; a and b index `keys`."""
    by = defaultdict(list)
    for k, (o, _) in enumerate(keys):
        by[o].append(k)
    pairs = [np.array(list(combinations(by[o], 2))) for o in sorted(by)]
    rows = [np.c_[np.full(len(p) * len(q), i), np.full(len(p) * len(q), j), np.repeat(p, len(q), 0),
                  np.tile(q, (len(p), 1))]
            for (i, p), (j, q) in combinations(enumerate(pairs), 2)]
    return np.vstack(rows).astype(int)


def discordant(keys, rows):
    day = np.array([d for _, d in keys])
    return (day[rows[:, 2]] - day[rows[:, 4]]) * (day[rows[:, 3]] - day[rows[:, 5]]) < 0


def same_format(keys, fmt, rows):
    """All recordings in the four blocks share one codec and rate. `fmt` maps a key to its set of formats."""
    names = sorted({f for k in keys for f in fmt[k]})
    code = np.array([names.index(next(iter(fmt[k]))) if len(fmt[k]) == 1 else -1 for k in keys])[rows[:, 2:6]]
    return (code[:, 0] >= 0) & (code == code[:, :1]).all(1)


def shuffles(n, rng):
    """Row 0 is the true order; the others shuffle all block vectors among all block slots."""
    order = np.tile(np.arange(n), (ORDERS, 1))
    order[1:] = rng.permuted(order[1:], axis=1)
    return order


def pair_matrix(hit, rows):
    """Mean hit per pair of observers, over the observers that appear in `rows`, and which pairs exist."""
    seen, ij = np.unique(rows[:, :2], return_inverse=True)
    ij = ij.reshape(-1, 2)
    total, count = np.zeros((len(seen),) * 2), np.zeros((len(seen),) * 2)
    np.add.at(total, (ij[:, 0], ij[:, 1]), hit)
    np.add.at(count, (ij[:, 0], ij[:, 1]), 1)
    total, count = total + total.T, count + count.T
    return np.divide(total, count, out=np.zeros_like(total), where=count > 0), count > 0


def bootstrap(defined, rng):
    """Multiplicities of observers drawn with replacement, DRAWS x observers."""
    n = len(defined)
    return rng.multinomial(n, np.full(n, 1 / n), DRAWS).astype(float)


def resampled(acc, defined, m):
    """Pair-weighted accuracy for each draw: pair (i, j) of distinct observers weighs m_i m_j."""
    num = np.einsum("bi,ij,bj->b", m, acc * defined, m)
    den = np.einsum("bi,ij,bj->b", m, defined.astype(float), m)
    return np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)


def swap_test(vectors, rows, order, rng):
    """T-9's swap test: pairs of observers weighted equally, observer-bootstrap interval, shuffle p."""
    if len(rows) == 0:
        return {"estimable": False, "matches": 0}
    _, key, size = np.unique(rows[:, :2], axis=0, return_inverse=True, return_counts=True)
    weight = 1 / size[key.ravel()] / len(size)
    score = np.concatenate([correct(vectors, chunk, rows) @ weight
                            for chunk in np.array_split(order, max(len(order) // 25, 1))])
    acc, defined = pair_matrix(correct(vectors, order[:1], rows)[0], rows)
    out = {"estimable": len(size) >= 5, "observers": len(acc), "observer_pairs": len(size),
           "matches": len(rows), "estimate": float(score[0]), "p": float(np.mean(score >= score[0] - 1e-12))}
    draws = resampled(acc, defined, bootstrap(defined, rng))
    out["ci95"] = np.nanpercentile(draws, [2.5, 97.5]).tolist()
    out["_draws"], out["_acc"] = draws, (acc, defined)
    return out


def cosine_auc(vectors, keys, rng):
    v = vectors - vectors.mean(0)
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    cos, owner = v @ v.T, np.array([o for o, _ in keys])
    aucs = []
    for o in np.unique(owner):
        mine = owner == o
        pos = cos[np.ix_(mine, mine)][np.triu_indices(mine.sum(), 1)][:, None]
        neg = cos[np.ix_(mine, ~mine)].ravel()
        aucs.append(float((pos > neg).mean() + .5 * (pos == neg).mean()))
    aucs = np.array(aucs)
    draws = aucs[rng.integers(0, len(aucs), (DRAWS, len(aucs)))].mean(1)
    return {"observers": len(aucs), "estimate": float(aucs.mean()),
            "ci95_approximate": np.percentile(draws, [2.5, 97.5]).tolist()}


def verdict(ci, p):
    if ci[0] > .5 and p <= .05:
        return "supported within scope"
    if ci[0] <= .5 <= ci[1] and ci[1] <= .6:
        return "contradicted"
    return "inconclusive"


def public(result):
    return {k: v for k, v in result.items() if not k.startswith("_")}


def score(records, metric):
    """Everything after feature extraction. `records` are scored-observer recordings with keys observer,
    day, fmt, background, vocal; `metric` are the never-scored recordings."""
    rng = np.random.default_rng(SEED)
    W = {arm: whitener(np.array([m[arm] for m in metric if m[arm] is not None]),
                       np.zeros(sum(m[arm] is not None for m in metric))) for arm in NEED}
    keys, vectors = blocks(records, "background", W["background"])
    observers, scored = len({o for o, _ in keys}), set(keys)
    used = [r for r in records if r["background"] is not None and (r["observer"], r["day"]) in scored]
    out = {"metric_recordings": {arm: sum(m[arm] is not None for m in metric) for arm in NEED},
           "background_arm": {"recordings": len(used), "blocks": len(keys), "observers": observers}}
    if observers < 10:
        out["verdict"] = "inconclusive (stop rule: fewer than 10 observers)"
        return out
    fmt = defaultdict(set)
    for r in used:
        fmt[r["observer"], r["day"]].add(r["fmt"])
    rows = matchings(keys)
    order = shuffles(len(keys), rng)
    primary = swap_test(vectors, rows, order, rng)
    out["primary_background"] = public(primary)
    out["verdict"] = verdict(primary["ci95"], primary["p"])
    checks = {}
    for name, keep in (("discordant_dates", discordant(keys, rows)), ("same_format", same_format(keys, fmt, rows))):
        checks[name] = public(swap_test(vectors, rows[keep], order, rng))
    # Check 3: both arms on the blocks that have both, same shuffles for both arms
    vk, vv = blocks(records, "vocal", W["vocal"])
    both = sorted(set(keys) & set(vk))
    both = [k for k in both if sum(o == k[0] for o, _ in both) >= 2]
    if len({o for o, _ in both}) >= 3:
        r3, o3 = matchings(both), shuffles(len(both), rng)
        b3 = swap_test(vectors[[keys.index(k) for k in both]], r3, o3, rng)
        v3 = swap_test(vv[[vk.index(k) for k in both]], r3, o3, rng)
        (acc_b, d), (acc_v, _) = b3["_acc"], v3["_acc"]
        diff = resampled(acc_v - acc_b, d, bootstrap(d, rng))
        checks["vocal_vs_background_same_blocks"] = {
            "background": public(b3), "vocal": public(v3),
            "vocal_minus_background": {"estimate": v3["estimate"] - b3["estimate"],
                                       "ci95": np.nanpercentile(diff, [2.5, 97.5]).tolist()}}
    else:
        checks["vocal_vs_background_same_blocks"] = {"estimable": False, "observers": len({o for o, _ in both})}
    checks["cosine_auc"] = cosine_auc(vectors, keys, rng)
    out["checks"] = checks
    days = defaultdict(list)
    for o, d in keys:
        days[o].append(d)
    gaps = [b - a for d in days.values() for a, b in combinations(d, 2)]
    out["date_gap_days_of_date_pairs_p10_p50_p90"] = np.percentile(gaps, [10, 50, 90]).tolist()
    out["formats_of_scored_recordings"] = Counter("%s %s" % r["fmt"] for r in used).most_common()
    out["observers_with_mixed_formats"] = sum(len({f for k in keys if k[0] == o for f in fmt[k]}) > 1
                                              for o in days)
    return out


def tidy(x):
    if isinstance(x, dict):
        return {k: tidy(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [tidy(v) for v in x]
    if isinstance(x, (float, np.floating)):
        return round(float(x), 4)
    if isinstance(x, np.integer):
        return int(x)
    return x


def run(cache, yamnet_dir, out_dir, workers=2):
    cache, out_dir = Path(cache), Path(out_dir)
    if sha256(Path(yamnet_dir) / "yamnet.tflite") != YAMNET_SHA:
        raise SystemExit("yamnet.tflite differs from S65")
    rows, duplicates = admit(cache)
    dates = defaultdict(set)
    for r in rows:
        if r["observed_on"]:
            dates[r["observer_login"]].add(r["observed_on"])
    features = out_dir / "features.json"
    if not features.exists():
        with Pool(workers, initializer=_load, initargs=(str(yamnet_dir),)) as pool:
            measured = pool.map(measure, [cache / r["sound_file"] for r in rows], chunksize=2)
        out_dir.mkdir(parents=True, exist_ok=True)
        features.write_text(json.dumps([{k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in m.items()}
                                        for m in measured]))
        with open(out_dir / "credits.tsv", "w", newline="") as f:  # private: who to credit
            w = csv.writer(f, delimiter="\t")
            w.writerow(["sound_id", "sound_license", "sound_attribution", "source_url"])
            w.writerows([r["sound_id"], r["sound_license"], r["sound_attribution"], r["source_url"]] for r in rows)
    measured = json.loads(features.read_text())
    observer = {o: k for k, o in enumerate(sorted({r["observer_login"] for r in rows}))}
    records, metric, errors = [], [], 0
    for r, m in zip(rows, measured):
        if "error" in m:
            errors += 1
            continue
        rec = {"id": int(r["sound_id"]), "sound_file": r["sound_file"], "observer": observer[r["observer_login"]],
               "day": date.fromisoformat(r["observed_on"]).toordinal() if r["observed_on"] else None,
               "fmt": (m["codec"], m["rate"]), "seconds": m["seconds"], "frames": m["frames"],
               **{arm: None if m[arm] is None else np.array(m[arm]) for arm in NEED}}
        (records if rec["day"] and len(dates[r["observer_login"]]) >= 2 else metric).append(rec)
    copies_file = out_dir / "near_copies.json"
    if not copies_file.exists():
        copies_file.write_text(json.dumps(sorted(near_copies(cache, records))))
    copies = set(json.loads(copies_file.read_text()))
    records = [r for r in records if r["id"] not in copies]
    bg = np.array([r["frames"]["background"] / 100 for r in records])
    out = {"plan": "research/runs/2026-12-22-ext-inat-background-recorder.md", "seed": SEED,
           "admitted": {"files": len(rows) + duplicates, "exact_duplicates_dropped": duplicates,
                        "undecodable": errors, "near_copies_dropped": len(copies),
                        "scored_observer_recordings": len(records), "metric_recordings": len(metric)},
           "background_seconds_per_scored_recording_p10_p50_p90": np.percentile(bg, [10, 50, 90]).tolist(),
           **score(records, metric)}
    return tidy(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("cache", type=Path)
    parser.add_argument("yamnet", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    a = parser.parse_args()
    result = run(a.cache, a.yamnet, a.out, a.workers)
    (a.out / "result.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
