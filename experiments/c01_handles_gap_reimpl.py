"""C01 · blind reimplementation of PR #35: do a clip's 0.4 s handles match the quiet gaps of its own
uncut recording better than another home's recording?

Written only from the frozen plan text of #35 (plan commit 4821f57), the C01 plan section and the T-8
text, as fixed in research/runs/2026-12-23-c01-handles-gap-reimpl.md. It does not import or reuse
#35's, C01's or T-8's code. Nothing is trained or tuned: swap accuracies, permutations and a jackknife.

    python -I experiments/c01_handles_gap_reimpl.py DATASET_ZIP EXTRAS_ZIP [OUT.json] [--audit | --exploratory]

Audio is read inside the CatMeows 1.0.2 archives (MD5 checked). Output holds aggregates only: no file
names, cat or owner codes, features or per-clip values.
"""

import argparse
import hashlib
import io
import json
import sys
import zipfile
from collections import Counter, defaultdict

import numpy as np
import soundfile as sf
from numpy.lib.stride_tricks import sliding_window_view
from scipy.fft import dct
from scipy.stats import t as t_dist

MD5 = {"dataset": "b5fa911bcd6514e39dfef6876f747df4", "extras": "7663bb5e1de2c808beeb202a52dc99ab"}
SR, FRAME, HOP, NFFT = 8000, 200, 80, 256
CUT = 4000  # 0.5 s handles around the core
HANDLE = 3200  # 0.4 s
R_LOCATE, LOUD_DB, MIN_PIECES = 0.999, 10.0, 3
SEED, N_PERM = 20261221, 20000
PUBLISHED = {"accuracy": 0.985, "low": 0.938, "high": 1.000}


# ---------- inputs ----------

def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def read_wavs(zip_path, folder):
    """{file name: (int16 samples as float64, sha256)} for the WAVs directly in `folder/`."""
    out = {}
    with zipfile.ZipFile(zip_path) as z:
        for n in sorted(z.namelist()):
            parts = n.split("/")
            if len(parts) == 2 and parts[0] == folder and parts[1].lower().endswith(".wav"):
                data = z.read(n)
                x, sr = sf.read(io.BytesIO(data), dtype="int16")
                if sr != SR or x.ndim != 1:
                    raise SystemExit(f"unexpected format in {folder}/")
                out[parts[1]] = (x.astype(np.float64), hashlib.sha256(data).hexdigest())
    return out


def parse_clip(name):
    sit, cat, _breed, _sex, owner, code = name[:-4].split("_")
    return {"sit": sit, "cat": cat, "owner": owner, "session": (sit, cat, code[0])}


def parse_recording(name):
    sit, cat, _breed, _sex, _owner, code = name[:-4].split("_")
    return {"sit": sit, "cat": cat, "session": (sit, cat, code.split("SEQ")[0])}


def admit(names):
    """C01's rule: a clip whose owner code is not its cat's majority code is dropped.
    Returns (admitted names, {cat: home code})."""
    owners = defaultdict(Counter)
    for n in names:
        p = parse_clip(n)
        owners[p["cat"]][p["owner"]] += 1
    home = {}
    for cat, c in owners.items():
        top = c.most_common()
        if len(top) > 1 and top[0][1] == top[1][1]:
            raise SystemExit("tie in a cat's owner codes")
        home[cat] = top[0][0]
    return [n for n in names if parse_clip(n)["owner"] == home[parse_clip(n)["cat"]]], home


def digest(hashes):
    return hashlib.sha256("".join(sorted(hashes)).encode()).hexdigest()


# ---------- location ----------

def pearson(a, b):
    a, b = a - a.mean(), b - b.mean()
    d = np.sqrt((a @ a) * (b @ b))
    return float(a @ b / d) if d > 0 else 0.0


def best_lag(core, rec):
    """Best Pearson correlation of `core` with every equal-length window of `rec`: (r, lag)."""
    m, n = len(core), len(rec)
    if m < 2 or n < m:
        return -1.0, -1
    c = core - core.mean()
    size = 1 << int(np.ceil(np.log2(n + m)))
    xc = np.fft.irfft(np.fft.rfft(rec, size) * np.conj(np.fft.rfft(c, size)), size)[: n - m + 1]
    s1 = np.concatenate([[0.0], np.cumsum(rec)])
    s2 = np.concatenate([[0.0], np.cumsum(rec * rec)])
    w1, w2 = s1[m:] - s1[:-m], s2[m:] - s2[:-m]
    den = np.sqrt(np.maximum(w2 - w1 * w1 / m, 0.0) * (c @ c))
    r = np.divide(xc, den, out=np.zeros_like(xc), where=den > 1e-9)
    k = int(np.argmax(r))
    return float(r[k]), k


def locate_all(clips, recs):
    """Search each admitted clip's core in the recordings of its session."""
    by_session = defaultdict(list)
    for name in recs:
        by_session[parse_recording(name)["session"]].append(name)
    found, twice, unlocated_r, located_r = {}, 0, [], []
    for cname, (x, _) in clips.items():
        core = x[CUT: len(x) - CUT]
        hits = []
        for rname in by_session.get(parse_clip(cname)["session"], []):
            r, lag = best_lag(core, recs[rname][0])
            if r > R_LOCATE:
                hits.append((r, rname, lag))
            else:
                unlocated_r.append(r)
        if len(hits) > 1:
            twice += 1
        if hits:
            r, rname, lag = max(hits)
            located_r.append(r)
            found[cname] = {"rec": rname, "core_start": lag, "span": (lag - CUT, lag + len(core) + CUT)}
    return found, {
        "located": len(found), "located_in_two_recordings": twice,
        "searched_pairs_not_located": len(unlocated_r),
        "max_r_not_located": round(max(unlocated_r), 4) if unlocated_r else None,
        "min_r_located": round(min(located_r), 6) if located_r else None,
    }


# ---------- loud frames and gap pieces ----------

def frame_levels(rec, int_scale=False):
    x = rec - rec.mean()
    if not int_scale:
        x = x / 32768.0
    p = (sliding_window_view(x, FRAME)[::HOP] ** 2).mean(axis=1)
    return 10 * np.log10(p + 1e-9)


def loud_frames(rec, int_scale=False):
    lev = frame_levels(rec, int_scale)
    return lev > np.percentile(lev, 20) + LOUD_DB


def blocked_intervals(loud, spans):
    """Loud windows merged into intervals [80·g0, 80·g1 + 200), plus the located clip spans."""
    out, f, F = [], 0, len(loud)
    while f < F:
        if loud[f]:
            g = f
            while g + 1 < F and loud[g + 1]:
                g += 1
            out.append((HOP * f, HOP * g + FRAME))
            f = g + 1
        else:
            f += 1
    return out + list(spans)


def gap_pieces(n_frames, blocked, margin, piece):
    """Sample intervals of the gap pieces. Frame f (window 80f..80f+199) is excluded if its distance to
    any blocked interval is at most `margin`; frame f stands for samples 80f..80f+79 when cutting."""
    starts = np.arange(n_frames) * HOP
    ends = starts + FRAME
    keep = np.ones(n_frames, bool)
    for c, d in blocked:
        keep &= np.maximum(0, np.maximum(c - ends, starts - d)) > margin
    out, f = [], 0
    while f < n_frames:
        if keep[f]:
            g = f
            while g + 1 < n_frames and keep[g + 1]:
                g += 1
            for k in range((g - f + 1) * HOP // piece):
                out.append((HOP * f + k * piece, HOP * f + (k + 1) * piece))
            f = g + 1
        else:
            f += 1
    return out


# ---------- features ----------

def mel_bank():
    hz2mel = lambda f: 2595 * np.log10(1 + f / 700.0)
    mel2hz = lambda m: 700 * (10 ** (m / 2595.0) - 1)
    pts = mel2hz(np.linspace(hz2mel(100), hz2mel(3800), 22))
    freqs = np.arange(NFFT // 2 + 1) * SR / NFFT
    bank = np.zeros((20, len(freqs)))
    for i in range(20):
        lo, c, hi = pts[i: i + 3]
        bank[i] = np.maximum(0, np.minimum((freqs - lo) / (c - lo), (hi - freqs) / (hi - c)))
    return bank


BANK, WINDOW = mel_bank(), np.hanning(FRAME)


def cepstra(seg, spec_div=1.0):
    fr = sliding_window_view(seg - seg.mean(), FRAME)[::HOP] * WINDOW
    power = np.abs(np.fft.rfft(fr, NFFT, axis=1)) ** 2 / spec_div
    return dct(np.log(power @ BANK.T + 1), type=2, norm="ortho", axis=1)[:, :13]


def summary(segments, spec_div=1.0):
    c = np.vstack([cepstra(s, spec_div) for s in segments])
    return np.concatenate([c.mean(axis=0), c.std(axis=0)])


def scale(h, g):
    mu, sd = h.mean(axis=0), h.std(axis=0)
    sd[sd == 0] = 1.0
    return (h - mu) / sd, (g - mu) / sd


# ---------- statistic ----------

def pair_accuracies(h, g, rec_of_clip):
    """Swap accuracy for each unordered recording pair: mean over clip pairs of
    1 if (h_i - h_j)·(g_A - g_B) > 0, 0.5 if 0, else 0. Computed as M[i,A]-M[i,B]-M[j,A]+M[j,B]."""
    m = h @ g.T
    idx = defaultdict(list)
    for i, r in enumerate(rec_of_clip):
        idx[r].append(i)
    recs = sorted(idx)
    out = {}
    for x, a in enumerate(recs):
        ia = idx[a]
        for b in recs[x + 1:]:
            ib = idx[b]
            u = m[ia, a] - m[ia, b]
            v = m[ib, a] - m[ib, b]
            out[(a, b)] = float(((np.sign(u[:, None] - v[None, :]) + 1) / 2).mean())
    return out


def aggregate(pairs, home_of_rec, same_home, drop_home=None):
    per_rec = defaultdict(list)
    for (a, b), acc in pairs.items():
        if (home_of_rec[a] == home_of_rec[b]) != same_home or drop_home in (home_of_rec[a], home_of_rec[b]):
            continue
        per_rec[a].append(acc)
        per_rec[b].append(acc)
    per_home = defaultdict(list)
    for r, v in per_rec.items():
        per_home[home_of_rec[r]].append(np.mean(v))
    homes = {k: float(np.mean(v)) for k, v in per_home.items()}
    return (float(np.mean(list(homes.values()))) if homes else float("nan")), homes


def jackknife(est, values_without, clip=True):
    """Delete-one-home interval: est ± t(0.975, H-1)·sqrt((H-1)/H·Σ(θ₋ₕ - mean)²), clipped to [0, 1]
    for accuracies (not for levels in dB)."""
    v = np.array(values_without, float)
    h = len(v)
    if h < 3 or np.isnan(v).any():
        return None
    se = np.sqrt((h - 1) / h * ((v - v.mean()) ** 2).sum())
    q = t_dist.ppf(0.975, h - 1)
    lo, hi = est - q * se, est + q * se
    return [max(0.0, lo), min(1.0, hi)] if clip else [lo, hi]


def score(h, g, rec_of_clip, home_of_rec):
    """Primary (different homes) and secondary (same home) accuracies, null, p and interval."""
    pairs = pair_accuracies(h, g, rec_of_clip)
    prim, prim_homes = aggregate(pairs, home_of_rec, False)
    sec, sec_homes = aggregate(pairs, home_of_rec, True)
    homes = sorted(set(home_of_rec))
    jk = jackknife(prim, [aggregate(pairs, home_of_rec, False, drop_home=k)[0] for k in homes])
    rng = np.random.default_rng(SEED)
    null_p, null_s = np.empty(N_PERM), np.empty(N_PERM)
    for k in range(N_PERM):
        pp = pair_accuracies(h, g[rng.permutation(len(g))], rec_of_clip)
        null_p[k] = aggregate(pp, home_of_rec, False)[0]
        null_s[k] = aggregate(pp, home_of_rec, True)[0]
    p = lambda obs, null: (1 + int((null >= obs - 1e-12).sum())) / (N_PERM + 1)
    out = {
        "primary": {"accuracy": prim, "p": p(prim, null_p), "null_mean": float(null_p.mean()),
                    "interval95": jk, "homes": len(prim_homes)},
        "same_home": None,
        "_per_home": (prim_homes, sec_homes),
    }
    if sec_homes:
        out["same_home"] = {"accuracy": sec, "p": p(sec, null_s), "null_mean": float(np.nanmean(null_s)),
                            "homes": len(sec_homes)}
    return out


# ---------- one setting ----------

def eligible(recs, found, margin, piece, int_level=False):
    """{recording: [gap pieces]} for recordings with >= 1 located clip and >= 3 pieces; all counted."""
    spans = defaultdict(list)
    for c in found.values():
        spans[c["rec"]].append(c["span"])
    pieces = {}
    for name, (x, _) in recs.items():
        loud = loud_frames(x, int_level)
        pieces[name] = gap_pieces(len(loud), blocked_intervals(loud, spans[name]), margin, piece)
    keep = {r: p for r, p in pieces.items() if spans[r] and len(p) >= MIN_PIECES}
    return keep, {r: len(p) for r, p in pieces.items()}


def counts(keep, found, home_of_cat):
    clips = [c for c, v in found.items() if v["rec"] in keep]
    per_home = Counter(home_of_cat[parse_recording(r)["cat"]] for r in keep)
    return {
        "recordings": len(keep), "clips": len(clips),
        "cats": len({parse_recording(r)["cat"] for r in keep}), "homes": len(per_home),
        "recordings_per_home": sorted(per_home.values()),
        "gap_pieces": sum(len(p) for p in keep.values()),
        "situations": dict(sorted(Counter(parse_recording(r)["sit"] for r in keep).items())),
    }


def run_setting(clips, recs, found, home_of_cat, margin, piece, int_level=False, spec_div=1.0,
                drop_level=False, detail=False):
    keep, _ = eligible(recs, found, margin, piece, int_level)
    cnt = counts(keep, found, home_of_cat)
    if cnt["homes"] < 3:
        return {"counts": cnt, "blocked": "fewer than 3 eligible homes; nothing scored"}
    recs_sorted = sorted(keep)
    rid = {r: i for i, r in enumerate(recs_sorted)}
    home_codes = sorted({home_of_cat[parse_recording(r)["cat"]] for r in recs_sorted})
    hnum = {c: i + 1 for i, c in enumerate(home_codes)}  # numbered by sorted private code
    home_of_rec = [hnum[home_of_cat[parse_recording(r)["cat"]]] for r in recs_sorted]
    cnames = sorted(c for c, v in found.items() if v["rec"] in keep)
    rec_of_clip = [rid[found[c]["rec"]] for c in cnames]
    h = np.array([summary([clips[c][0][:HANDLE], clips[c][0][-HANDLE:]], spec_div) for c in cnames])
    g = np.array([np.mean([summary([recs[r][0][a:b]], spec_div) for a, b in keep[r]], axis=0)
                  for r in recs_sorted])
    if drop_level:
        h, g = np.delete(h, [0, 13], axis=1), np.delete(g, [0, 13], axis=1)
    hs, gs = scale(h, g)
    res = score(hs, gs, rec_of_clip, home_of_rec)
    prim_homes, sec_homes = res.pop("_per_home")
    out = {"counts": cnt, **res}
    if detail:
        out["per_home"] = [{
            "home": k,
            "recordings": home_of_rec.count(k),
            "clips": sum(home_of_rec[r] == k for r in rec_of_clip),
            "gap_pieces": sum(len(keep[r]) for i, r in enumerate(recs_sorted) if home_of_rec[i] == k),
            "different_home_accuracy": prim_homes.get(k),
            "same_home_accuracy": sec_homes.get(k),
        } for k in sorted(set(home_of_rec))]
        out["level_db"] = level(clips, recs, keep, found, cnames, recs_sorted, home_of_rec, rec_of_clip)
    return out


def level(clips, recs, keep, found, cnames, recs_sorted, home_of_rec, rec_of_clip, floor=1e-9):
    """Handle level minus gap level (dB), averaged by recording, home, then homes; jackknife."""
    def ms(segs):
        return float(np.mean(np.concatenate([(s - s.mean()) / 32768.0 for s in segs]) ** 2))
    gap_db = [10 * np.log10(ms([recs[r][0][a:b] for a, b in keep[r]]) + floor) for r in recs_sorted]
    by_rec = defaultdict(list)
    for c, r in zip(cnames, rec_of_clip):
        x = clips[c][0]
        by_rec[r].append(10 * np.log10(ms([x[:HANDLE], x[-HANDLE:]]) + floor) - gap_db[r])
    by_home = defaultdict(list)
    for r, v in by_rec.items():
        by_home[home_of_rec[r]].append(np.mean(v))
    hm = {k: float(np.mean(v)) for k, v in by_home.items()}
    est = float(np.mean(list(hm.values())))
    without = [np.mean([v for k, v in hm.items() if k != d]) for d in sorted(hm)]
    return {"estimate": est, "interval95": jackknife(est, without, clip=False),
            "per_home": [round(hm[k], 2) for k in sorted(hm)]}


def copy_check(clips, recs, found, subset=None):
    inside = above = 0
    for c, v in found.items():
        if subset is not None and v["rec"] not in subset:
            continue
        x, rec = clips[c][0], recs[v["rec"]][0]
        s = v["span"][0]
        for off in (0, len(x) - HANDLE):
            a = s + off
            if a >= 0 and a + HANDLE <= len(rec):
                inside += 1
                above += pearson(x[off: off + HANDLE], rec[a: a + HANDLE]) > R_LOCATE
    total = 2 * sum(1 for v in found.values() if subset is None or v["rec"] in subset)
    return {"handles": total, "inside_recording": inside, "above_r_0.999": above}


def same_cat_pairs(recordings):
    """Recording pairs sharing the cat, and the cat and situation (exploratory counts)."""
    p = [parse_recording(r) for r in sorted(recordings)]
    pairs = [(x, y) for i, x in enumerate(p) for y in p[i + 1:]]
    return {"pairs": len(pairs), "same_cat": sum(x["cat"] == y["cat"] for x, y in pairs),
            "same_cat_and_situation": sum(x["cat"] == y["cat"] and x["sit"] == y["sit"] for x, y in pairs)}


def exploratory(clips, recs, found, home_of_cat):
    """Decided after scoring: counts for #35's next test, and the level without the 1e-9 floor."""
    out = {"all_recordings": same_cat_pairs(recs)}
    for name, margin in (("margin_0.5s", 4000), ("margin_0.25s", 2000)):
        out[name] = same_cat_pairs(eligible(recs, found, margin, 3200)[0])
    keep = eligible(recs, found, 4000, 3200)[0]
    rs = sorted(keep)
    codes = sorted({home_of_cat[parse_recording(r)["cat"]] for r in rs})
    hor = [codes.index(home_of_cat[parse_recording(r)["cat"]]) + 1 for r in rs]
    cn = sorted(c for c, v in found.items() if v["rec"] in keep)
    ri = [rs.index(found[c]["rec"]) for c in cn]
    out["level_db_without_floor"] = level(clips, recs, keep, found, cn, rs, hor, ri, floor=0.0)["estimate"]
    return out


def verdict(primary):
    p, jk = primary["p"], primary["interval95"]
    ok = p <= 0.05 and jk is not None and jk[0] > 0.5
    return "reproduced" if ok else "not reproduced"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("dataset_zip")
    ap.add_argument("extras_zip")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--audit", action="store_true", help="counts only; no feature, similarity or level")
    ap.add_argument("--exploratory", action="store_true", help="checks decided after scoring")
    a = ap.parse_args(argv)
    inputs = {"dataset_md5": md5(a.dataset_zip), "extras_md5": md5(a.extras_zip)}
    if inputs != {"dataset_md5": MD5["dataset"], "extras_md5": MD5["extras"]}:
        raise SystemExit("archive MD5 does not match CatMeows 1.0.2")
    allclips = read_wavs(a.dataset_zip, "dataset")
    recs = read_wavs(a.extras_zip, "sequences")
    names, home_of_cat = admit(sorted(allclips))
    clips = {n: allclips[n] for n in names}
    inputs.update({"clips_in_archive": len(allclips), "admitted_clip_digest": digest(v[1] for v in clips.values()),
                   "recording_digest": digest(v[1] for v in recs.values())})
    admitted = {"clips": len(clips), "cats": len({parse_clip(n)["cat"] for n in names}),
                "homes": len(set(home_of_cat.values())), "recordings": len(recs),
                "recording_sessions": len({parse_recording(r)["session"] for r in recs}),
                "session_code_4_clips": sum(parse_clip(n)["session"][2] == "4" for n in names)}
    found, loc = locate_all(clips, recs)
    settings = {"margin_0.5s": (4000, 3200), "margin_0.25s": (2000, 3200), "editor_1s_0.8s": (8000, 6400)}
    if a.audit:
        aud = {"inputs": inputs, "admitted": admitted, "location": loc}
        for k, (m, pc) in settings.items():
            aud[k] = counts(eligible(recs, found, m, pc)[0], found, home_of_cat)
        aud["int_level_margin_0.5s"] = counts(eligible(recs, found, 4000, 3200, True)[0], found, home_of_cat)
        print(json.dumps(aud, indent=1))
        return aud
    if a.exploratory:
        res = exploratory(clips, recs, found, home_of_cat)
        print(json.dumps(res, indent=1))
        return res
    out = {"run": "2026-12-23-c01-handles-gap-reimpl", "seed": SEED, "permutations": N_PERM,
           "inputs": inputs, "admitted": admitted, "location": loc}
    main_res = run_setting(clips, recs, found, home_of_cat, 4000, 3200, detail=True)
    out["primary_setting"] = main_res
    out["editor_rule_counts"] = counts(eligible(recs, found, 8000, 6400)[0], found, home_of_cat)
    if "blocked" in main_res:
        out["verdict"] = "blocked"
    else:
        keep = eligible(recs, found, 4000, 3200)[0]
        out["copy_check"] = {"all_located": copy_check(clips, recs, found),
                             "eligible": copy_check(clips, recs, found, set(keep))}
        out["margin_0.25s"] = run_setting(clips, recs, found, home_of_cat, 2000, 3200)
        out["without_level"] = run_setting(clips, recs, found, home_of_cat, 4000, 3200, drop_level=True)
        out["spectrum_div_256"] = run_setting(clips, recs, found, home_of_cat, 4000, 3200, spec_div=256.0)
        out["int_scale_loudness"] = run_setting(clips, recs, found, home_of_cat, 4000, 3200, int_level=True)
        prim = main_res["primary"]
        out["verdict"] = verdict(prim)
        out["difference_from_35"] = prim["accuracy"] - PUBLISHED["accuracy"]
        out["numerically_different"] = abs(out["difference_from_35"]) > 0.05
    text = json.dumps(out, indent=1, default=float)
    if a.out:
        with open(a.out, "w") as f:
            f.write(text + "\n")
    print(text)
    return out


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
