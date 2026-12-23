"""D01: collar (S02 M1) versus room microphone for pant time and single breaths.

Run from the repository root with D01's inputs (files 03, 04, 05, 07) in INPUTS:

  python -m experiments.d01_collar_mic fetch INPUTS M1DIR   # a new private folder; rerun resumes
  python -m experiments.d01_collar_mic score INPUTS M1DIR > result.json
  python -m experiments.d01_collar_mic alignment INPUTS M1DIR   # exploratory, after scoring

The plan is research/runs/2026-12-22-d01-collar-mic-pants.md. Output holds aggregates only.
"""

import argparse
import csv
import hashlib
import io
import json
import random
import re
import struct
import sys
import urllib.request
import zipfile
import zlib
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, correlate, resample_poly, sosfiltfilt

from experiments.d01.inputs import FRAME, RATE, SEED, audit, decode, members
from experiments.d01.score import STEP, counts, intervals, masks

RAW = "https://zenodo.org/api/records/23806945/files/02%20Raw%20recordings.zip/content"
RAW_SIZE = 43_391_278_265
MAX_DOGS, MAX_BYTES = 13, 1_800_000_000
DOGS_SHA256 = "a7fd1a40fb420f07429bef82ba878217b1d725ddf2f04c81813e242e4872d978"
FAR = 50                      # frames: "outside +/-1 s" of the best lag
MIN_COVER = 0.9
PAD = 1_000_000               # microseconds around Human intervals in (c)
ENV = RATE // 100             # 10 ms envelope frames for breaths
WIN = 150                     # 1.5 s windows
LAGS = range(10, 51)          # 0.10-0.50 s
SOS = butter(4, [2000, 8000], btype="bandpass", fs=RATE, output="sos")
DRAWS = 10_000


# ---------- dog list ----------

def dog_order(rows):
    """D01 date allocation: reserved dates (shuffled order) first, then explored ones."""
    dates = {}
    for row in rows:
        dates.setdefault(int(row["ID_dog"]), row["Recording_date"])
    days = sorted(set(dates.values()))
    random.Random(SEED).shuffle(days)
    return [dog for day in days[4:] + days[:4]
            for dog in sorted(d for d, v in dates.items() if v == day)]


def list_digest(dogs):
    return hashlib.sha256(",".join(f"P-{d:02d}" for d in dogs).encode()).hexdigest()


def read_rows(inputs):
    with (inputs / "05").open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file, delimiter=";"))


# ---------- range download ----------

def get(start, end):
    req = urllib.request.Request(RAW, headers={"Range": f"bytes={start}-{end - 1}"})
    with urllib.request.urlopen(req) as response:
        data = response.read()
    if len(data) != end - start:
        raise ValueError("Short range read")
    return data


class Remote:
    """Seekable read-only view of the raw archive, enough for zipfile's directory reader."""

    def __init__(self):
        self.pos = 0

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = (offset, self.pos + offset, RAW_SIZE + offset)[whence]
        return self.pos

    def read(self, n=-1):
        end = RAW_SIZE if n < 0 else min(RAW_SIZE, self.pos + n)
        data = get(self.pos, end) if end > self.pos else b""
        self.pos += len(data)
        return data


def collar_members(infos):
    found = defaultdict(list)
    for info in infos:
        m = re.fullmatch(r"[^/]+/P-(\d\d)/Audios/P-\1-M1\.wav", info.filename, re.I)
        if m:
            found[int(m.group(1))].append(info)
    if any(len(v) != 1 for v in found.values()):
        raise ValueError("Expected one M1 member per dog")
    return {dog: v[0] for dog, v in found.items()}


def write_member(chunks, info, path):
    """Inflate raw member data into path; delete it unless size and CRC-32 match."""
    inflate = zlib.decompressobj(-15) if info.compress_type == zipfile.ZIP_DEFLATED else None
    if inflate is None and info.compress_type != zipfile.ZIP_STORED:
        raise ValueError("Unsupported compression")
    crc = size = 0
    try:
        with path.open("xb") as out:
            for chunk in [*chunks, b""]:
                data = (inflate.decompress(chunk) if chunk else inflate.flush()) if inflate else chunk
                out.write(data)
                crc, size = zlib.crc32(data, crc), size + len(data)
        if crc != info.CRC or size != info.file_size:
            raise ValueError("CRC-32 or size mismatch")
    except BaseException:
        path.unlink(missing_ok=True)
        raise


def verified(info, path):
    """An earlier, interrupted fetch left only complete members; check them again."""
    with path.open("rb") as file:
        crc = 0
        while block := file.read(1 << 24):
            crc = zlib.crc32(block, crc)
    if crc != info.CRC or path.stat().st_size != info.file_size:
        raise ValueError("Existing copy fails its CRC-32")


def download(info, path):
    head = get(info.header_offset, info.header_offset + 30)
    if head[:4] != b"PK\x03\x04":
        raise ValueError("Bad local header")
    start = info.header_offset + 30 + sum(struct.unpack("<HH", head[26:30]))
    req = urllib.request.Request(
        RAW, headers={"Range": f"bytes={start}-{start + info.compress_size - 1}"})
    with urllib.request.urlopen(req) as response:
        write_member(iter(lambda: response.read(1 << 20), b""), info, path)


def fetch(inputs, out):
    if hashlib.md5((inputs / "05").read_bytes()).hexdigest() != "21081dc58e2d158512462b768ec0b2e7":
        raise ValueError("Metadata checksum mismatch")
    found = collar_members(zipfile.ZipFile(Remote()).infolist())
    picked, total = [], 0
    for dog in dog_order(read_rows(inputs)):
        size = found[dog].file_size
        if len(picked) == MAX_DOGS or total + size > MAX_BYTES:
            break
        picked.append(dog)
        total += size
    if list_digest(picked) != DOGS_SHA256:
        raise ValueError("Dog list differs from the frozen plan")
    out.mkdir(exist_ok=True)  # resume only into this run's own folder
    if {f.name for f in out.iterdir()} - {f"P-{dog:02d}-M1.wav" for dog in picked}:
        raise ValueError("Folder holds other files")
    for dog in picked:
        path = out / f"P-{dog:02d}-M1.wav"
        verified(found[dog], path) if path.exists() else download(found[dog], path)
        print(f"verified {len(list(out.iterdir()))}/{len(picked)}", file=sys.stderr)


# ---------- signal helpers ----------

def rms(x, frame):
    n = len(x) // frame * frame
    return np.sqrt(np.mean(np.square(x[:n].reshape(-1, frame), dtype=np.float64), axis=1))


def align(collar_env, room_env):
    """Lag L (frames) with room frame f at collar frame f + L, its peak ratio, and acceptance."""
    c = correlate(collar_env - collar_env.mean(), room_env - room_env.mean(), "full", "fft")
    lags = np.arange(len(c)) - (len(room_env) - 1)
    best = int(np.argmax(c))
    second = c[np.abs(lags - lags[best]) > FAR].max()
    ratio = float(c[best] / second) if second > 0 else float("inf")
    return int(lags[best]), ratio, bool(c[best] > 0 and c[best] >= 2 * second)


def midpoints(lo, hi):
    return (np.arange(lo, hi) + 0.5) * STEP


def inside(times, events):
    """Times inside any half-open interval; events may overlap."""
    hit = np.zeros(len(times), bool)
    for a, b in events:
        hit |= (times >= a) & (times < b)
    return hit


def detected_frames(ivs, n):
    mask = np.zeros(n, bool)
    for a, b in ivs:
        mask[a // STEP:b // STEP] = True
    return mask


def tally(det, ref, keep):
    shifted = np.roll(det, len(det) // 2)
    return np.array([[np.sum(d & ref & keep), np.sum(d & ~ref & keep), np.sum(~d & ref & keep)]
                     for d in (det, shifted)])


def f1(c):
    tp, fp, fn = c
    return 2 * tp / max(1, 2 * tp + fp + fn)


def chance_score(pair):
    """(F1 - F1_shift) / (1 - F1_shift) from pooled [raw, shifted] TP/FP/FN."""
    raw, shifted = f1(pair[0]), f1(pair[1])
    return (raw - shifted) / (1 - shifted) if shifted < 1 else 0.0


def periodicity(windows):
    """Highest local maximum of the normalized autocorrelation at 0.10-0.50 s, or -1."""
    x = windows - windows.mean(axis=1, keepdims=True)
    energy = np.einsum("ij,ij->i", x, x)
    r = np.stack([np.einsum("ij,ij->i", x[:, :WIN - k], x[:, k:]) for k in range(9, 52)], 1)
    r = r / np.where(energy > 0, energy, 1)[:, None]
    mid = r[:, 1:-1]
    peak = (mid >= r[:, :-2]) & (mid >= r[:, 2:]) & (energy > 0)[:, None]
    value = np.where(peak, mid, -np.inf).max(axis=1)
    lag = np.array(LAGS)[np.argmax(np.where(peak, mid, -np.inf), axis=1)]
    return np.where(np.isfinite(value), value, -1.0), np.where(np.isfinite(value), lag, 0)


def window_starts(pants, annotated, lo_t, hi_t):
    """Pant windows tiled inside each pant; unannotated windows on a grid from lo_t."""
    span = WIN * ENV * 1_000_000 // RATE
    pant = [a + k * span for a, b in pants if a >= lo_t
            for k in range((min(b, hi_t) - a) // span)]
    grid = range(lo_t, hi_t - span + 1, span)
    free = [t for t in grid if not any(x < t + span and y > t for x, y in annotated)]
    return pant, free, span


# ---------- scoring ----------

def annotations(table):
    rows = csv.DictReader(io.StringIO(table.decode("utf-8-sig")), delimiter="\t")
    return [tuple(int(Decimal(r[k]) * 1_000_000) for k in ("tmin", "tmax")) for r in rows]


def session_parts(room, collar, s, annotated, envelope=lambda e: e):
    """Per microphone: frame tallies for both conditions, boundary counts, breath windows."""
    n = len(room) // FRAME
    lag, ratio, ok = align(envelope(rms(collar, FRAME)), envelope(rms(room, FRAME)))
    lo, hi = max(0, -lag), min(n, len(collar) // FRAME - lag)
    cover = max(0, hi - lo) / n
    info = dict(ratio=ratio, aligned=ok, cover=cover, lag=lag)
    if not ok or cover < MIN_COVER:
        return info, None
    lo_t, hi_t = lo * STEP, hi * STEP
    times = midpoints(lo, hi)
    ref = inside(times, s.pants)
    near = inside(times, [(a - PAD, b + PAD) for a, b in s.humans])
    refs = [p for p in s.pants if p[0] >= lo_t and p[1] <= hi_t]
    pant_t, free_t, span = window_starts(s.pants, annotated, lo_t, hi_t)
    away = [not any(x - PAD < t + span and y + PAD > t for x, y in s.humans)
            for t in pant_t + free_t]
    out = {}
    for mic, seg in (("room", room[lo * FRAME:hi * FRAME]),
                     ("collar", collar[(lo + lag) * FRAME:(hi + lag) * FRAME])):
        seg = np.asarray(seg, dtype=np.float64)
        ivs = intervals(next(masks(seg)))
        det = detected_frames(ivs, hi - lo)
        env = rms(sosfiltfilt(SOS, seg), ENV)
        starts = [(t - lo_t) * RATE // (ENV * 1_000_000) for t in pant_t + free_t]
        value, lag_k = periodicity(np.array([env[i:i + WIN] for i in starts]).reshape(-1, WIN))
        out[mic] = dict(
            frames=np.stack([tally(det, ref, np.ones_like(ref)), tally(det, ref, ~near)]),
            boundary=np.array(counts(refs, [(a + lo_t, b + lo_t) for a, b in ivs])),
            value=value, lag=lag_k)
    out["is_pant"] = np.arange(len(pant_t) + len(free_t)) < len(pant_t)
    out["away"] = np.array(away, bool)
    return info, out


def merge(parts):
    """Pool one dog's sessions: sum counts, concatenate windows."""
    out = {key: np.concatenate([p[key] for p in parts]) for key in ("is_pant", "away")}
    for mic in ("room", "collar"):
        out[mic] = {key: sum(p[mic][key] for p in parts) for key in ("frames", "boundary")}
        out[mic].update({key: np.concatenate([p[mic][key] for p in parts]) for key in ("value", "lag")})
    return out


def date_interval(values, days):
    values = np.asarray(values, float)
    groups = np.unique(days)[:, None] == np.asarray(days)
    draw = np.random.default_rng(SEED).integers(len(groups), size=(DRAWS, len(groups)))
    means = (groups @ values)[draw].sum(axis=1) / groups.sum(axis=1)[draw].sum(axis=1)
    return [float(x) for x in np.percentile(means, [2.5, 97.5])]


def paired(collar, room, days):
    d, days = np.asarray(collar, float) - np.asarray(room, float), np.asarray(days)
    leave_out = [float(d[days != g].mean()) for g in np.unique(days) if np.any(days != g)]
    return dict(mean=float(d.mean()), ci95=date_interval(d, days),
                one_date_out=[min(leave_out), max(leave_out)] if leave_out else None,
                dogs_collar_higher=int(np.sum(d > 0)), dogs_tied=int(np.sum(d == 0)),
                per_dog_sorted=sorted(float(x) for x in d))


def primary_verdict(mean, ci, dogs, dates):
    if dogs < 6 or dates < 4:
        return "inconclusive (too few aligned dogs)"
    if ci[0] > 0 and mean >= 0.10:
        return "supported"
    return "contradicted" if ci[1] < 0.10 else "inconclusive"


def breath_verdict(collar_shares, diff, collar_ci):
    shares = np.asarray(collar_shares)
    if np.sum(shares >= 0.5) > len(shares) / 2 and diff["mean"] >= 0.20 and diff["ci95"][0] > 0:
        return "recoverable"
    return "not recoverable" if collar_ci[1] < 0.25 else "inconclusive"


def breath_summary(dogs, days, keep_key):
    """(b) on dogs with >=1 pant window and >=20 unannotated windows after the keep filter."""
    rows, kept_days, rates = [], [], {"room": [], "collar": []}
    for dog, day in zip(dogs, days):
        keep = dog["away"] if keep_key else np.ones_like(dog["away"])
        pant, free = dog["is_pant"] & keep, ~dog["is_pant"] & keep
        if pant.sum() < 1 or free.sum() < 20:
            continue
        row = {}
        for mic in ("room", "collar"):
            value, lag = dog[mic]["value"], dog[mic]["lag"]
            passed = pant & (value > np.percentile(value[free], 95))
            row[mic] = passed.sum() / pant.sum()
            rates[mic].append(100 / lag[passed])
        rows.append(row)
        kept_days.append(day)
    if not rows:
        return dict(dogs=0)
    result = dict(dogs=len(rows), dates=len(set(kept_days)))
    for mic in ("room", "collar"):
        shares = [r[mic] for r in rows]
        pooled = np.concatenate(rates[mic])
        medians = [float(np.median(r)) for r in rates[mic] if len(r)]
        result[mic] = dict(mean_share=float(np.mean(shares)), ci95=date_interval(shares, kept_days),
                           dogs_share_at_least_half=int(np.sum(np.array(shares) >= 0.5)),
                           passing_windows=int(len(pooled)),
                           median_rate_hz=float(np.median(pooled)) if len(pooled) else None,
                           median_of_dog_median_rates_hz=float(np.median(medians)) if medians else None)
    diff = paired([r["collar"] for r in rows], [r["room"] for r in rows], kept_days)
    result["difference"] = diff
    result["verdict"] = breath_verdict([r["collar"] for r in rows], diff, result["collar"]["ci95"])
    return result


def summarize(dogs, days, alignment):
    out = {"dogs": len(dogs), "dates": len(set(days)), **alignment}
    for c, condition in enumerate(("primary", "without_human")):
        per = {mic: [chance_score(dog[mic]["frames"][c]) for dog in dogs] for mic in ("room", "collar")}
        block = {mic: dict(mean_score=float(np.mean(per[mic])),
                           mean_f1=float(np.mean([f1(d[mic]["frames"][c][0]) for d in dogs])),
                           mean_f1_shift=float(np.mean([f1(d[mic]["frames"][c][1]) for d in dogs])),
                           frames=dict(zip(("tp", "fp", "fn"), map(int, sum(
                               d[mic]["frames"][c][0] for d in dogs)))))
                 for mic in ("room", "collar")}
        block["difference"] = paired(per["collar"], per["room"], days)
        diff = block["difference"]
        block["verdict"] = primary_verdict(diff["mean"], diff["ci95"], len(dogs), len(set(days)))
        block["breaths"] = breath_summary(dogs, days, c == 1)
        out[condition] = block
    boundary = {mic: [f1(d[mic]["boundary"]) for d in dogs] for mic in ("room", "collar")}
    out["boundary_100ms"] = {
        **{mic: dict(mean_dog_f1=float(np.mean(boundary[mic])),
                     **dict(zip(("tp", "fp", "fn"), map(int, sum(d[mic]["boundary"] for d in dogs)))))
           for mic in ("room", "collar")},
        "difference": paired(boundary["collar"], boundary["room"], days)}
    return out


def score(inputs, m1dir):
    splits, report = audit(inputs)
    print("D01 admission passed", file=sys.stderr)
    order = dog_order(read_rows(inputs))[:MAX_DOGS]
    if list_digest(order) != DOGS_SHA256:
        raise ValueError("Dog list differs from the frozen plan")
    by_dog = defaultdict(list)
    for s in (s for group in splits.values() for s in group):
        by_dog[s.dog].append(s)
    dogs, days, infos, dropped, sessions, pants = [], [], [], 0, 0, 0
    with zipfile.ZipFile(inputs / "03") as audio, zipfile.ZipFile(inputs / "04") as tables:
        labels = members(tables, ".Table")
        for dog in order:
            collar, rate = sf.read(m1dir / f"P-{dog:02d}-M1.wav", dtype="float32", always_2d=True)
            collar = np.ascontiguousarray(collar[:, 0])
            if rate != RATE:
                collar = resample_poly(collar, RATE, rate)
            parts = []
            for s in sorted(by_dog[dog], key=lambda s: s.wav):
                annotated = annotations(tables.read(labels[Path(s.wav).stem]))
                info, part = session_parts(decode(audio, s.wav), collar, s, annotated)
                infos.append(info)
                parts.append(part)
            print(f"dog {len(dogs) + dropped + 1}/{len(order)} done", file=sys.stderr)
            if any(part is None for part in parts):
                dropped += 1
                continue
            dogs.append(merge(parts))
            days.append(by_dog[dog][0].day)
            sessions += len(parts)
            pants += sum(len(s.pants) for s in by_dog[dog])
    ratios = np.minimum([i["ratio"] for i in infos], 1e9)  # inf when no positive rival peak
    alignment = dict(sessions=sessions, reference_pants=pants, dogs_dropped=dropped,
                     sessions_failing_alignment=sum(not i["aligned"] for i in infos),
                     session_peak_ratio_min=float(ratios.min()),
                     session_peak_ratio_median=float(np.median(ratios)),
                     coverage_min=float(min(i["cover"] for i in infos)))
    return {"admission": report, **summarize(dogs, days, alignment)}


def onset(envelope):
    """Rises of the log envelope: a common feature for synchronizing two microphones."""
    level = np.log10(envelope + 1e-6)
    return np.maximum(np.diff(level, prepend=level[0]), 0)


ENVELOPES = {"linear (frozen)": lambda e: e, "log": lambda e: np.log10(e + 1e-6), "onset": onset}


def alignment_check(inputs, m1dir):
    """Exploratory, added after scoring: alignment only, no labels or detector output."""
    splits, _ = audit(inputs)
    by_dog = defaultdict(list)
    for s in (s for group in splits.values() for s in group):
        by_dog[s.dog].append(s)
    found = defaultdict(list)
    with zipfile.ZipFile(inputs / "03") as audio:
        for dog in dog_order(read_rows(inputs))[:MAX_DOGS]:
            collar, _ = sf.read(m1dir / f"P-{dog:02d}-M1.wav", dtype="float32", always_2d=True)
            collar = rms(np.ascontiguousarray(collar[:, 0]), FRAME)
            for s in by_dog[dog]:
                room = rms(decode(audio, s.wav), FRAME)
                for name, feature in ENVELOPES.items():
                    lag, ratio, ok = align(feature(collar), feature(room))
                    cover = (min(len(room), len(collar) - lag) - max(0, -lag)) / len(room)
                    found[name].append((dog, lag, min(ratio, 1e9), ok and cover >= MIN_COVER))
    out = {}
    for name, rows in found.items():
        same = [abs(r[1] - o[1]) <= 1 for r, o in zip(rows, found["onset"])]
        out[name] = dict(sessions_accepted=sum(r[3] for r in rows),
                         dogs_with_all_sessions_accepted=len({r[0] for r in rows}) - len({r[0] for r in rows if not r[3]}),
                         median_peak_ratio=float(np.median([r[2] for r in rows])),
                         lag_within_one_frame_of_onset=sum(same),
                         accepted_and_within_one_frame_of_onset=sum(a and r[3] for a, r in zip(same, rows)))
    return dict(sessions=len(found["onset"]), **out)


def rounded(value):
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, list):
        return [rounded(v) for v in value]
    return round(value, 6) if isinstance(value, float) else value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("fetch", "score", "alignment"))
    parser.add_argument("inputs", type=Path, help="directory with D01 files 03, 04, 05, 07")
    parser.add_argument("m1dir", type=Path, help="private folder for the collar WAVs")
    args = parser.parse_args()
    if args.command == "fetch":
        fetch(args.inputs, args.m1dir)
    elif args.command == "alignment":
        print(json.dumps(rounded(alignment_check(args.inputs, args.m1dir)), indent=1))
    else:
        print(json.dumps(rounded(score(args.inputs, args.m1dir)), indent=1, allow_nan=False))


if __name__ == "__main__":
    main()
