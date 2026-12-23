"""T-40 play-pant identity, rebuilt from the frozen plan text only (commit 876be69).
Plan: research/runs/2026-12-23-t40-pant-identity-reimpl.md (parent: 2026-12-22-s02-pant-identity-sessions.md)

    python -I experiments/t40_pant_identity_reimpl.py AUDIO_ZIP ANNOTATIONS_ZIP METADATA_CSV --out OUT.json

AUDIO_ZIP, ANNOTATIONS_ZIP and METADATA_CSV are S02 release files 03, 04 and 05. Written without
reading experiments/s02_pant_identity.py, its tests or its JSON. Each reviewed Pant of at least
0.2 s gives a 0.5 s vocal window and a paired clean background window from the same session; both
become 25 cepstral values. Each dog's session-1 mean is its profile; later-session events are
scored pair by pair. Nothing is fitted beyond means and SDs. The JSON is aggregate only: no file
names, dog codes, names, dates, features or per-event values.
"""

import argparse
import collections
import csv
import hashlib
import io
import json
import math
import platform
import sys
import time
import zipfile

import numpy as np
import scipy
import soundfile as sf
from scipy.fft import dct
from scipy.signal import get_window, resample_poly

SEED, NBOOT, NPERM = 20261221, 10_000, 10_000
SR, FRAME, HOP, NFFT, NMEL, NCEP = 16_000, 400, 160, 512, 20, 13
MIN_PANT, VOCAL_S, GUARD_S, GRID_S = 0.2, 0.5, 0.5, 0.01
BG_LENGTHS = (0.5, 0.3)  # 0.3 s only if a session has no clean 0.5 s window
MD5 = {"audio": "655f4ea80ebdc1c2cd5ac0c7eee4b5d3", "annotations": "d6905fd9a6db21afa96b91a3d58a311d",
       "metadata": "21081dc58e2d158512462b768ec0b2e7"}
REF = {"vocal": 0.693, "background": 0.582, "delta": 0.110, "same_date_vocal": 0.534}  # T-40, public


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def index(t):
    return int(math.floor(t * SR + 0.5))  # A4


def mel_filters():
    """A7: 20 HTK-mel triangles, 100-7600 Hz, peak 1, on the 257 rfft bin frequencies."""
    mel = lambda f: 2595.0 * np.log10(1.0 + f / 700.0)
    hz = lambda m: 700.0 * (10.0 ** (m / 2595.0) - 1.0)
    edges = hz(np.linspace(mel(100.0), mel(7600.0), NMEL + 2))
    f = np.arange(NFFT // 2 + 1) * SR / NFFT
    lo, mid, hi = edges[:-2, None], edges[1:-1, None], edges[2:, None]
    return np.maximum(0.0, np.minimum((f - lo) / (mid - lo), (hi - f) / (hi - mid)))


MEL = mel_filters()
HANN = {"periodic": get_window("hann", FRAME), "symmetric": np.hanning(FRAME)}


def features(x, window="periodic"):
    """A7: mean of cepstra 1-12 and population SD of cepstra 0-12 (25 values)."""
    x = np.asarray(x, dtype=float) - np.mean(x)
    n = 1 + (len(x) - FRAME) // HOP
    frames = np.stack([x[i * HOP:i * HOP + FRAME] for i in range(n)]) * HANN[window]
    power = np.abs(np.fft.rfft(frames, NFFT, axis=1)) ** 2
    cep = dct(np.log(power @ MEL.T + 1.0), type=2, norm="ortho", axis=1)[:, :NCEP]
    return np.concatenate([cep[:, 1:].mean(axis=0), cep.std(axis=0)])


def clean_starts(intervals, n_samples, length):
    """A5: grid indices k of clean windows [k*0.01, k*0.01 + length] inside the signal."""
    k = np.arange(max(0, (n_samples - index(length)) // HOP + 1))
    s = k * GRID_S
    bad = np.zeros(len(k), dtype=bool)
    for a, b in intervals:  # not clean unless b <= s - guard or a >= s + length + guard
        bad |= (b > s - GUARD_S) & (a < s + length + GUARD_S)
    return k[~bad]


def nearest(onsets, starts, length):
    """A6: the clean start whose centre is nearest each onset; ties to the earlier (sorted) start."""
    centres = starts * GRID_S + length / 2
    return starts[np.argmin(np.abs(centres[None, :] - np.asarray(onsets)[:, None]), axis=1)]


def read_table(zf, name):
    return list(csv.DictReader(io.StringIO(zf.read(name).decode("utf-8-sig")), delimiter="\t"))


def load(audio_zip, ann_zip, meta_csv):
    """Cut and pair events per session (A1-A6, A9). Returns events and counts; no scaling yet."""
    rows = list(csv.DictReader(open(meta_csv, encoding="utf-8-sig"), delimiter=";"))
    za, zn = zipfile.ZipFile(audio_zip), zipfile.ZipFile(ann_zip)
    wavs = collections.defaultdict(list)
    for i in za.infolist():
        if i.filename.lower().endswith(".wav") and "__MACOSX" not in i.filename:
            wavs[i.filename.rsplit("/", 1)[-1][:-4]].append(i.filename)
    names = set(zn.namelist())
    events, counts = [], collections.Counter()
    dates, sessions = collections.defaultdict(set), collections.defaultdict(set)
    for r in rows:
        stem = r["Audio_file"].strip()[:-4]
        second, first = f"04 Annotations/SecondLayer/{stem}.Table", f"04 Annotations/FirstLayer/{stem}.Table.1.selections.txt"
        if len(wavs[stem]) != 1 or second not in names or first not in names:
            raise SystemExit(f"stop: session row {counts['sessions'] + 1} lacks exactly one WAV and both tables")
        dog, date = r["ID_dog"].strip(), r["Recording_date"].strip()
        dates[dog].add(date)
        sessions[dog].add(int(r["Session"]))
        s2, s1 = read_table(zn, second), read_table(zn, first)
        intervals = [(float(a["tmin"]), float(a["tmax"])) for a in s2]
        intervals += [(float(a["Begin Time (s)"]), float(a["End Time (s)"])) for a in s1]
        human = [(float(a["tmin"]), float(a["tmax"])) for a in s2
                 if a["tier"].strip() == "noise" and a["text"].strip() == "Human"]
        pants = [(float(a["tmin"]), float(a["tmax"])) for a in s2
                 if a["tier"].strip() == "calls" and a["text"].strip() == "Pant"]
        counts["pants_all"] += len(pants)
        pants = [p for p in pants if p[1] - p[0] >= MIN_PANT]
        counts["pants_min_length"] += len(pants)
        x, rate = sf.read(io.BytesIO(za.read(wavs[stem][0])), dtype="float64", always_2d=True)
        if rate != 48_000:
            raise SystemExit("stop: a session is not 48 kHz")
        y = resample_poly(x.mean(axis=1) * 32768.0, 1, 3)
        counts["sessions"] += 1
        for length in BG_LENGTHS:
            starts = clean_starts(intervals, len(y), length)
            if len(starts):
                break
        if not len(starts):
            counts["dropped_no_clean_window"] += len(pants)
            continue
        if length != BG_LENGTHS[0]:
            counts["short_background_events"] += len(pants)
        paired = nearest([p[0] for p in pants], starts, length) if pants else []
        for (a, b), k in zip(pants, paired):
            end = min(a + VOCAL_S, b)
            v = y[index(a):min(index(end), len(y))]
            if len(v) < FRAME:
                counts["dropped_too_short"] += 1
                continue
            g = y[k * HOP:k * HOP + index(length)]
            events.append(dict(dog=dog, session=int(r["Session"]), date=date, stereo=int(r["Channels"]) == 2,
                               human=any(h0 < end and h1 > a for h0, h1 in human), bg_key=(stem, int(k), length),
                               vocal={w: features(v, w) for w in HANN}, background={w: features(g, w) for w in HANN}))
    if any(len(d) != 1 for d in dates.values()):
        raise SystemExit("stop: a dog has more than one recording date")
    return events, counts, sessions


def eligible(events, sessions):
    """A9: dogs with 2+ metadata sessions, 5+ kept events in the lowest session and 5+ in the others."""
    keep = {}
    for dog, ss in sessions.items():
        first = min(ss)
        n1 = sum(e["dog"] == dog and e["session"] == first for e in events)
        n2 = sum(e["dog"] == dog and e["session"] != first for e in events)
        if len(ss) >= 2 and n1 >= 5 and n2 >= 5:
            keep[dog] = first
    return keep


def shares(dist, dog, n):
    """A10: S[a, b] = share of a's test events nearer a's profile than b's (ties 0.5)."""
    s = np.full((n, n), np.nan)
    for a in range(n):
        d = dist[dog == a]
        if len(d):
            s[a] = ((d[:, [a]] < d) + 0.5 * (d[:, [a]] == d)).mean(axis=0)
    return s


def pair_matrix(dist, dog, n, perm=None):
    s = shares(dist if perm is None else dist[:, perm], dog, n)
    return (s + s.T) / 2


def upper(a, mask=None):
    iu = np.triu_indices(len(a), 1)
    vals = a[iu] if mask is None else a[iu][mask[iu]]
    return float(np.nanmean(vals)) if np.isfinite(vals).any() else float("nan")


def boot_means(a, draws, distinct=False):
    """A12: per draw, mean pair accuracy over position pairs of different dogs (repeats counted)."""
    out = np.full(len(draws), np.nan)
    for i, g in enumerate(draws):
        g = np.unique(g) if distinct else g
        m = np.triu(g[:, None] != g[None, :], 1)
        if m.any():
            out[i] = a[g[:, None], g[None, :]][m].mean()
    return out


def interval(x):
    lo, hi = np.percentile(x[np.isfinite(x)], [2.5, 97.5])
    return [round(float(lo), 4), round(float(hi), 4)]


def arm(rows, keys, first, key, window):
    """A8, A9: z-score on session-1 rows of all eligible dogs; profiles; test distances."""
    x = np.stack([r[key][window] for r in rows])
    train = np.array([r["session"] == first[r["dog"]] for r in rows])
    dog = np.array([keys[r["dog"]] for r in rows])
    mu, sd = x[train].mean(axis=0), x[train].std(axis=0)
    z = (x - mu) / np.where(sd > 0, sd, 1.0)
    prof = np.stack([z[train & (dog == d)].mean(axis=0) for d in range(len(keys))])
    zt = z[~train]
    return ((zt[:, None, :] - prof[None, :, :]) ** 2).sum(axis=2), dog[~train]


def naming(dist, dog, n):
    pred = dist.argmin(axis=1)
    return float(np.mean([np.mean(pred[dog == d] == d) for d in range(n)]))


def score(events, first, window="periodic", distinct_boot=False):
    rows = [e for e in events if e["dog"] in first]
    keys = {d: i for i, d in enumerate(sorted(first))}  # A18: draw indices follow sorted ID_dog
    n = len(keys)
    dv, dog_t = arm(rows, keys, first, "vocal", window)
    db, _ = arm(rows, keys, first, "background", window)
    av, ab = pair_matrix(dv, dog_t, n), pair_matrix(db, dog_t, n)
    rng = np.random.default_rng(SEED)
    draws = rng.integers(0, n, size=(NBOOT, n))  # A11: bootstrap first, then permutations
    perms = [rng.permutation(n) for _ in range(NPERM)]
    bv, bb = boot_means(av, draws, distinct_boot), boot_means(ab, draws, distinct_boot)
    obs = {"vocal": upper(av), "background": upper(ab)}
    obs["delta"] = obs["vocal"] - obs["background"]
    null = collections.defaultdict(list)
    for p in perms:
        v, b = upper(pair_matrix(dv, dog_t, n, p)), upper(pair_matrix(db, dog_t, n, p))
        for k, x in (("vocal", v), ("background", b), ("delta", v - b)):
            null[k].append(x)
    pval = {k: (1 + int(np.sum(np.array(null[k]) >= obs[k] - 1e-12))) / (NPERM + 1) for k in obs}
    primary = {k: {"value": round(obs[k], 4), "interval_95": interval(x), "p_one_sided": round(pval[k], 5)}
               for k, x in (("vocal", bv), ("background", bb), ("delta", bv - bb))}
    date = {keys[d]: next(e["date"] for e in rows if e["dog"] == d) for d in keys}
    same = np.array([[date[i] == date[j] for j in range(n)] for i in range(n)])
    stereo = {keys[e["dog"]] for e in rows if e["stereo"]}
    no_st = np.array([[i not in stereo and j not in stereo for j in range(n)] for i in range(n)])

    def subset(mask):
        v, b = upper(av, mask), upper(ab, mask)
        return {"pairs": int(np.triu(mask, 1).sum()), "vocal": round(v, 4), "background": round(b, 4),
                "delta": round(v - b, 4)}

    test_rows = [r for r in rows if r["session"] != first[r["dog"]]]
    keep = np.array([not r["human"] for r in test_rows])
    ah = pair_matrix(dv[keep], dog_t[keep], n)
    largest = int(np.bincount(dog_t, minlength=n).argmax())
    loo = []
    for d in range(n):
        m = np.array([[d not in (i, j) for j in range(n)] for i in range(n)])
        loo.append((upper(av, m), upper(av, m) - upper(ab, m)))
    return {
        "primary": primary,
        "counts": {"dogs": n, "pairs": n * (n - 1) // 2, "same_date_pairs": int(np.triu(same, 1).sum()),
                   "dates": len(set(date.values())), "stereo_dogs": len(stereo),
                   "session1_events": len(rows) - len(test_rows), "test_events": len(test_rows),
                   "distinct_background_windows": len({r["bg_key"] for r in rows}),
                   "test_events_per_dog_min_max": [int(np.bincount(dog_t, minlength=n).min()),
                                                   int(np.bincount(dog_t, minlength=n).max())]},
        "check1_same_date": subset(same),
        "check2_different_date": subset(~same),
        "check3_no_human_overlap": {"vocal": round(upper(ah), 4), "test_events_kept": int(keep.sum()),
                                    "pairs_scored": int(np.isfinite(ah[np.triu_indices(n, 1)]).sum())},
        "check4_without_stereo_dog": subset(no_st),
        "check5_one_of_n": {"chance": round(1 / n, 4), "vocal": round(naming(dv, dog_t, n), 4),
                            "background": round(naming(db, dog_t, n), 4)},
        "r1_leave_one_dog_out": {"vocal_min_max": [round(min(v for v, _ in loo), 4), round(max(v for v, _ in loo), 4)],
                                 "delta_min_max": [round(min(x for _, x in loo), 4), round(max(x for _, x in loo), 4)],
                                 "without_largest_dog": {"vocal": round(loo[largest][0], 4),
                                                         "delta": round(loo[largest][1], 4)}},
    }


def decide(p, same_date_vocal):
    v, d, (lo, hi) = p["vocal"]["value"], p["delta"]["value"], p["delta"]["interval_95"]
    if lo <= 0 or abs(v - REF["vocal"]) > 0.05:
        rep = "not reproduced"
    elif abs(v - REF["vocal"]) <= 0.02 and abs(d - REF["delta"]) <= 0.03:
        rep = "reproduced"
    else:
        rep = "partly reproduced"
    if lo > 0 and p["delta"]["p_one_sided"] <= 0.05:
        t40 = "supported within scope (same day)" if same_date_vocal > 0.5 else "recording-day confounding"
    else:
        t40 = "contradicted" if hi <= 0 else "inconclusive"
    forecast = abs(v - REF["vocal"]) <= 0.01 and abs(d - REF["delta"]) <= 0.01
    return {"reproduction": rep, "t40_rule": t40, "forecast_within_0_01_met": forecast}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("audio_zip"), ap.add_argument("annotations_zip"), ap.add_argument("metadata_csv")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    t0 = time.time()
    got = {"audio": md5(a.audio_zip), "annotations": md5(a.annotations_zip), "metadata": md5(a.metadata_csv)}
    if got != MD5:
        raise SystemExit("stop: checksum mismatch")
    events, counts, sessions = load(a.audio_zip, a.annotations_zip, a.metadata_csv)
    first = eligible(events, sessions)
    if len(first) < 3:
        raise SystemExit("stop: fewer than 3 eligible dogs")
    out = score(events, first)
    out["decision"] = decide(out["primary"], out["check1_same_date"]["vocal"])
    sym, dis = score(events, first, window="symmetric"), score(events, first, distinct_boot=True)
    out["r2_reading_sensitivity"] = {
        "symmetric_hann": {k: sym["primary"][k]["value"] for k in ("vocal", "background", "delta")},
        "distinct_dog_bootstrap_delta_interval": dis["primary"]["delta"]["interval_95"]}
    elig_sessions = {(e["dog"], e["session"]) for e in events if e["dog"] in first}
    out["counts"].update({"sessions_read": counts["sessions"], "eligible_sessions": len(elig_sessions),
                          "pants_all_sessions": counts["pants_all"],
                          "pants_at_least_0_2_s_all_sessions": counts["pants_min_length"],
                          "dropped_no_clean_window": counts["dropped_no_clean_window"],
                          "dropped_too_short": counts["dropped_too_short"],
                          "events_with_0_3_s_background": counts["short_background_events"]})
    out["reference_t40"] = REF
    out["inputs_md5"] = got
    out["runtime"] = {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                      "soundfile": sf.__version__, "seed": SEED, "bootstrap": NBOOT, "permutations": NPERM,
                      "seconds": round(time.time() - t0, 1)}
    with open(a.out, "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps({k: out[k] for k in ("primary", "decision")}, indent=2))


if __name__ == "__main__":
    sys.exit(main())
