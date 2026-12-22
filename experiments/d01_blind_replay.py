"""Blind replay of D01 pant boundaries, written from the parent's frozen plan text only.
Plan: research/runs/2026-12-22-d01-blind-replay.md (parent: 2026-12-21-d01-pant-boundaries.md)

    python -I experiments/d01_blind_replay.py AUDIO_ZIP ANNOTATIONS_ZIP METADATA_CSV README --out OUT.json

AUDIO_ZIP, ANNOTATIONS_ZIP, METADATA_CSV and README are S02 release files 03, 04, 05 and 07.
This module does not read experiments/d01/. Ranks 20 ms frame energies (2-8 kHz band versus
broadband), turns the top 20% into proposals and matches them to reviewed Pant intervals at
100 ms. Nothing is fitted. The JSON is aggregate: dogs are numbered by reference count and
no file name, dog code, name or date is written.
"""

import argparse
import bisect
import csv
import hashlib
import io
import json
import math
import random
import sys
import time
import zipfile
from pathlib import Path

try:
    import numpy as np
    from scipy.signal.windows import hann
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import maximum_bipartite_matching
except ImportError:  # tests skip without them
    np = None

SEED, FRAME_S, TOP, BRIDGE, MIN_RUN, TOL, PAD = 20261221, 0.02, 0.2, 2, 3, 0.1, 0.1
EPS = 1e-9  # float slack for the inclusive 100 ms rule
BAND = (2000.0, 8000.0)
WIN, STEP, FLAG = 250, 50, 0.995  # reuse screen: 5 s windows of 20 ms RMS, every 1 s
MD5 = {"audio": "655f4ea80ebdc1c2cd5ac0c7eee4b5d3", "annotations": "d6905fd9a6db21afa96b91a3d58a311d",
       "metadata": "21081dc58e2d158512462b768ec0b2e7", "readme": "6b4e5ef1655379419db3ac5448d61687"}
# Published reference values quoted in the frozen plan (allocation also in the parent plan).
EXPECTED_ALLOC = {"development": (2, 141), "validation": (3, 296), "test": (12, 857)}
PUBLISHED_TP = {"band": 17, "broadband": 12}
RULES = ("band", "broadband")


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def allocate(dates):
    """Sorted unique date strings, shuffled with the parent's seed: 2 development, 2 validation, rest test."""
    order = sorted(set(dates))
    random.Random(SEED).shuffle(order)
    return {d: "development" if i < 2 else "validation" if i < 4 else "test" for i, d in enumerate(order)}


def parse_table(text):
    """SecondLayer rows (tmin, tier, text, tmax); header tmin tier text tmax, tab-separated."""
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if [c.strip() for c in lines[0].split("\t")] != ["tmin", "tier", "text", "tmax"]:
        raise ValueError("unexpected table header")
    rows = []
    for ln in lines[1:]:
        tmin, tier, label, tmax = [c.strip() for c in ln.split("\t")]
        rows.append((float(tmin), tier, label, float(tmax)))
    return rows


def frames(x, sr):
    """Frame matrix of non-overlapping 20 ms frames; the incomplete final frame is dropped."""
    n = int(round(FRAME_S * sr))
    m = len(x) // n
    return x[: m * n].reshape(m, n), n


def energies(x, sr, block=8192):
    """Broadband and 2-8 kHz energy per frame, plus raw RMS for the reuse screen."""
    X, n = frames(x, sr)
    win = hann(n, sym=True)
    f = np.fft.rfftfreq(n, 1 / sr)
    band = (f >= BAND[0]) & (f <= BAND[1])
    broad, narrow = np.empty(len(X)), np.empty(len(X))
    for i in range(0, len(X), block):
        B = X[i:i + block]
        P = np.abs(np.fft.rfft((B - B.mean(axis=1, keepdims=True)) * win, axis=1)) ** 2
        broad[i:i + block], narrow[i:i + block] = P.sum(axis=1), P[:, band].sum(axis=1)
    rms = np.sqrt((X ** 2).mean(axis=1))
    return {"broadband": broad, "band": narrow}, rms, n


def select(energy):
    """Top ceil(20%) frames, ties earlier first."""
    mask = np.zeros(len(energy), bool)
    k = math.ceil(TOP * len(energy))
    mask[np.argsort(-energy, kind="stable")[:k]] = True
    return mask


def segments(mask, frame_s):
    """Bridge gaps of at most two frames between runs, then drop runs under three frames."""
    d = np.diff(np.concatenate(([0], mask.astype(np.int8), [0])))
    s, e = np.flatnonzero(d == 1), np.flatnonzero(d == -1)  # e is exclusive
    if not len(s):
        return []
    keep = (s[1:] - e[:-1]) > BRIDGE
    s = np.concatenate((s[:1], s[1:][keep]))
    e = np.concatenate((e[:-1][keep], e[-1:]))
    ok = (e - s) >= MIN_RUN
    return [(a * frame_s, b * frame_s) for a, b in zip(s[ok], e[ok])]


def edges(props, refs):
    """Compatible (proposal, reference) pairs: both onset and offset within 100 ms."""
    order = sorted(range(len(refs)), key=lambda j: refs[j][0])
    on = [refs[j][0] for j in order]
    out = []
    for i, (a, b) in enumerate(props):
        lo, hi = bisect.bisect_left(on, a - TOL - EPS), bisect.bisect_right(on, a + TOL + EPS)
        out += [(i, order[k]) for k in range(lo, hi) if abs(refs[order[k]][1] - b) <= TOL + EPS]
    return out


def match_hk(props, refs):
    """Maximum one-to-one matches (Hopcroft-Karp in SciPy)."""
    pairs = edges(props, refs)
    if not pairs:
        return 0
    r, c = zip(*pairs)
    g = csr_matrix((np.ones(len(r)), (r, c)), shape=(len(props), len(refs)))
    return int((maximum_bipartite_matching(g, perm_type="column") >= 0).sum())


def match_kuhn(props, refs):
    """Recount: plain augmenting paths, independent of SciPy."""
    adj = [[] for _ in props]
    for i, j in edges(props, refs):
        adj[i].append(j)
    owner = [-1] * len(refs)

    def augment(i, seen):
        for j in adj[i]:
            if j not in seen:
                seen.add(j)
                if owner[j] < 0 or augment(owner[j], seen):
                    owner[j] = i
                    return True
        return False

    return sum(augment(i, set()) for i in range(len(props)) if adj[i])


def clear_of(intervals, humans):
    """Intervals that do not touch any human interval padded by 100 ms (closed intervals)."""
    return [(a, b) for a, b in intervals if not any(a <= h1 + PAD and b >= h0 - PAD for h0, h1 in humans)]


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": p, "recall": r, "f1": 2 * p * r / (p + r) if p + r else 0.0}


def score_session(energy_by_rule, refs, humans, frame_s):
    """TP/FP/FN per rule and condition for one session, with the Kuhn recount."""
    out, recount_ok = {}, True
    for rule, e in energy_by_rule.items():
        mask = select(e)
        conds = {"primary": (segments(mask, frame_s), refs),
                 "shifted": (segments(np.roll(mask, len(mask) // 2), frame_s), refs)}
        conds["human"] = (clear_of(conds["primary"][0], humans), clear_of(refs, humans))
        for cond, (p, r) in conds.items():
            tp = match_hk(p, r)
            recount_ok &= tp == match_kuhn(p, r)
            out[rule, cond] = (tp, len(p) - tp, len(r) - tp)
    return out, recount_ok


def date_interval(gain_by_date, n_draws=10_000):
    """Percentile interval of the dog-weighted mean gain over resampled whole dates."""
    sums = np.array([sum(g) for g in gain_by_date])
    counts = np.array([len(g) for g in gain_by_date])
    idx = np.random.default_rng(SEED).integers(0, len(sums), size=(n_draws, len(sums)))
    stat = sums[idx].sum(axis=1) / counts[idx].sum(axis=1)
    return [float(v) for v in np.percentile(stat, [2.5, 97.5], method="linear")]


def decide(lo, hi, human_gain, drop_gains, band_f1, band_shift_f1):
    """Parent decision rule."""
    if lo > 0 and human_gain > 0 and all(g > 0 for g in drop_gains) and band_f1 > band_shift_f1:
        return "gain"
    return "contradicted" if hi < 0 else "inconclusive"


def agreement(alloc, tp, lo, hi, verdict):
    """Frozen replay rule against the published values."""
    same_alloc = alloc == EXPECTED_ALLOC
    close = all(abs(tp[r] - PUBLISHED_TP[r]) <= 2 for r in RULES)
    spans = lo <= 0 <= hi
    if same_alloc and close and spans and verdict == "inconclusive":
        return "reproduced"
    if not same_alloc or not close or not spans:
        return "not reproduced"
    return "undetermined"  # unreachable under the parent rule: a spanning interval is inconclusive


def reuse_flags(envelopes):
    """Pairs of 5 s RMS windows from different sessions with Pearson r >= 0.995."""
    Z, owner = [], []
    for k, env in enumerate(envelopes):
        for s in range(0, len(env) - WIN + 1, STEP):
            w = env[s:s + WIN] - env[s:s + WIN].mean()
            norm = np.linalg.norm(w)
            if norm > 0:
                Z.append(w / norm)
                owner.append(k)
    Z, owner = np.array(Z), np.array(owner)
    flagged, sessions = 0, set()
    for i in range(0, len(Z), 1024):
        r = Z[i:i + 1024] @ Z.T
        a, b = np.nonzero(r >= FLAG)
        a = a + i
        hit = (b > a) & (owner[a] != owner[b])
        flagged += int(hit.sum())
        sessions |= {tuple(sorted(p)) for p in zip(owner[a[hit]].tolist(), owner[b[hit]].tolist())}
    return {"windows": len(Z), "flagged_window_pairs": flagged, "flagged_session_pairs": len(sessions)}


def read_audio(zf, name):
    import soundfile as sf
    x, sr = sf.read(io.BytesIO(zf.read(name)), dtype="float64", always_2d=True)
    return x.mean(axis=1), sr


def run(audio_zip, ann_zip, meta_csv, readme):
    t0 = time.process_time()
    paths = {"audio": audio_zip, "annotations": ann_zip, "metadata": meta_csv, "readme": readme}
    got = {k: md5(p) for k, p in paths.items()}
    if got != MD5:
        sys.exit("MD5 mismatch: " + ", ".join(k for k in MD5 if got[k] != MD5[k]))

    with open(meta_csv, encoding="utf-8-sig", newline="") as f:
        meta = list(csv.DictReader(f, delimiter=";"))
    stems = [Path(r["Audio_file"]).stem for r in meta]
    problems = []
    if len(set(stems)) != len(stems):
        problems.append("duplicate session keys")
    dog_dates = {}
    for r in meta:
        dog_dates.setdefault(r["ID_dog"], set()).add(r["Recording_date"])
    if any(len(v) != 1 for v in dog_dates.values()):
        problems.append("a dog has more than one recording date")
    split_of = allocate(r["Recording_date"] for r in meta)

    def members(zf, suffix):
        names = [n for n in zf.namelist() if "__MACOSX" not in n and not Path(n).name.startswith("._")
                 and n.endswith(suffix)]
        by = {}
        for n in names:
            by.setdefault(Path(n).name[: -len(suffix)], []).append(n)
        return by

    ann = zipfile.ZipFile(ann_zip)
    tables = {k: v for k, v in members(ann, ".Table").items() if all("/SecondLayer/" in n for n in v)}
    audio = zipfile.ZipFile(audio_zip)
    wavs = members(audio, ".wav")
    if any(len(tables.get(s, [])) != 1 or len(wavs.get(s, [])) != 1 for s in stems):
        problems.append("not exactly one WAV and one SecondLayer table per metadata row")
    if problems:
        sys.exit("admission failed: " + "; ".join(problems))

    sessions, hashes, envs, n_dup_rows, n_bad_times, rates = [], set(), [], 0, 0, set()
    for r, stem in zip(meta, stems):
        rows = parse_table(ann.read(tables[stem][0]).decode("utf-8-sig"))
        x, sr = read_audio(audio, wavs[stem][0])
        rates.add(sr)
        hashes.add(hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest())
        dur = len(x) / sr
        n_dup_rows += len(rows) - len(set(rows))
        n_bad_times += sum(not (0 <= a < b <= dur + 1e-6) for a, _, _, b in rows)  # 6-decimal tables
        e, rms, n = energies(x, sr)
        envs.append(rms)
        sessions.append({"dog": r["ID_dog"], "date": r["Recording_date"], "split": split_of[r["Recording_date"]],
                         "mic": r["Microphone"], "energy": e, "frame_s": n / sr,
                         "refs": [(a, b) for a, tier, lab, b in rows if tier == "calls" and lab == "Pant"],
                         "humans": [(a, b) for a, tier, lab, b in rows if tier == "noise" and lab == "Human"]})

    screen = reuse_flags(envs)
    admission = {"sessions": len(meta), "dogs": len(dog_dates), "dates": len(split_of),
                 "sample_rates_hz": sorted(rates), "duplicate_rows": n_dup_rows, "invalid_times": n_bad_times,
                 "exact_audio_repeats": len(meta) - len(hashes), "reuse_screen": screen}
    if (n_dup_rows or n_bad_times or len(hashes) != len(meta) or rates != {48000}
            or screen["flagged_window_pairs"]):
        # Stop before any split is scored.
        return {"admission": admission, "stopped": "admission failed", "md5_verified": True}
    for s in sessions:
        s["counts"], s["recount_ok"] = score_session(s.pop("energy"), s["refs"], s["humans"], s["frame_s"])
        s["refs"] = len(s["refs"])

    out = {"md5_verified": True, "admission": admission, "splits": {}}
    for split in ("development", "validation", "test"):
        ss = [s for s in sessions if s["split"] == split]
        dogs = sorted({s["dog"] for s in ss}, key=lambda d: (-sum(s["refs"] for s in ss if s["dog"] == d), d))
        res = {"dogs": len(dogs), "sessions": len(ss), "dates": len({s["date"] for s in ss}),
               "pants": sum(s["refs"] for s in ss),
               "microphones": {m: sum(s["mic"] == m for s in ss) for m in sorted({s["mic"] for s in ss})},
               "recount_agrees": all(s["recount_ok"] for s in ss), "pooled": {}, "dog_mean_f1": {}, "per_dog": []}
        dog_f1 = {}
        for rule in RULES:
            for cond in ("primary", "shifted", "human"):
                tot = np.sum([s["counts"][rule, cond] for s in ss], axis=0).tolist()
                res["pooled"][f"{rule}/{cond}"] = prf(*tot)
                for d in dogs:
                    c = np.sum([s["counts"][rule, cond] for s in ss if s["dog"] == d], axis=0).tolist()
                    dog_f1[d, rule, cond] = prf(*c)["f1"]
                res["dog_mean_f1"][f"{rule}/{cond}"] = float(np.mean([dog_f1[d, rule, cond] for d in dogs]))
        for k, d in enumerate(dogs, 1):
            dd = [s for s in ss if s["dog"] == d]
            res["per_dog"].append({"dog": k, "sessions": len(dd), "pants": sum(s["refs"] for s in dd),
                                   **{f"{rule}_tp": int(sum(s["counts"][rule, "primary"][0] for s in dd)) for rule in RULES},
                                   **{f"{rule}_f1": dog_f1[d, rule, "primary"] for rule in RULES}})
        out["splits"][split] = res
        if split != "test":
            continue
        gain = {d: dog_f1[d, "band", "primary"] - dog_f1[d, "broadband", "primary"] for d in dogs}
        hgain = {d: dog_f1[d, "band", "human"] - dog_f1[d, "broadband", "human"] for d in dogs}
        date_of = {s["dog"]: s["date"] for s in ss}
        test_dates = sorted(set(date_of.values()))
        lo, hi = date_interval([[gain[d] for d in dogs if date_of[d] == t] for t in test_dates])
        dog_refs = {d: sum(s["refs"] for s in ss if s["dog"] == d) for d in dogs}
        date_refs = {t: sum(s["refs"] for s in ss if s["date"] == t) for t in test_dates}
        top_dogs = {d for d in dogs if dog_refs[d] == max(dog_refs.values())}
        top_dates = {t for t in test_dates if date_refs[t] == max(date_refs.values())}
        drop = {"largest_dog": float(np.mean([gain[d] for d in dogs if d not in top_dogs])),
                "largest_date": float(np.mean([gain[d] for d in dogs if date_of[d] not in top_dates]))}
        band_f1, shift_f1 = res["dog_mean_f1"]["band/primary"], res["dog_mean_f1"]["band/shifted"]
        mean_gain, human_gain = float(np.mean(list(gain.values()))), float(np.mean(list(hgain.values())))
        verdict = decide(lo, hi, human_gain, drop.values(), band_f1, shift_f1)
        alloc = {k: (v["dogs"], v["pants"]) for k, v in out["splits"].items()}
        tp = {rule: res["pooled"][f"{rule}/primary"]["tp"] for rule in RULES}
        out["primary"] = {"mean_paired_f1_gain": mean_gain, "interval_95": [lo, hi], "resamples": 10_000,
                          "test_dates": len(test_dates), "human_excluded_gain": human_gain,
                          "drop": {**drop, "dogs_dropped": len(top_dogs), "dates_dropped": len(top_dates)},
                          "band_dog_mean_f1": band_f1, "band_shifted_dog_mean_f1": shift_f1, "verdict": verdict}
        out["replay"] = {"allocation": {k: list(v) for k, v in alloc.items()},
                         "expected_allocation": {k: list(v) for k, v in EXPECTED_ALLOC.items()},
                         "test_tp": tp, "published_test_tp": PUBLISHED_TP,
                         "agreement": agreement(alloc, tp, lo, hi, verdict)}
    out["cpu_seconds"] = round(time.process_time() - t0, 1)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for name in ("audio_zip", "annotations_zip", "metadata_csv", "readme"):
        ap.add_argument(name)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    result = run(a.audio_zip, a.annotations_zip, a.metadata_csv, a.readme)
    Path(a.out).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result.get("replay", result.get("stopped")), indent=1))


if __name__ == "__main__":
    main()
