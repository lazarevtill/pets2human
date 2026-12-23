"""D01: what is in the S02 files named as collar recordings, and PR #81 without the dogs whose collar file repeats the session.

Run from the repository root with D01's inputs in INPUTS and the collar files of `d01_collar_fresh fetch` in M1DIR:

  python -m experiments.d01_same_recording scan INPUTS M1DIR PRIVATE OUT.json      # sound only, no labels
  python -m experiments.d01_same_recording evidence INPUTS M1DIR PRIVATE OUT.json  # copy, clipping, silence or two microphones?
  python -m experiments.d01_same_recording mix INPUTS M1DIR PRIVATE OUT.json       # is the collar file a mix of both other raw files?
  python -m experiments.d01_same_recording raw INPUTS M1DIR PRIVATE OUT.json       # fetches the affected dogs' raw room files
  python -m experiments.d01_same_recording rescore INPUTS M1DIR PRIVATE OUT.json   # #81's scorer, unchanged

The plan is research/runs/2026-12-23-d01-same-recording-audit.md. PRIVATE holds per-session values; OUT.json only totals.
"""

import json
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt, sosfiltfilt

from experiments import d01_collar_fresh as fresh
from experiments import d01_collar_mic as cm
from experiments.d01.inputs import FRAME, RATE, audit, decode

HIGH = butter(4, 300, "hp", fs=RATE, output="sos")
PIECE, REACH, SAME, AFFECTED = 2 * RATE, RATE // 100, 0.99, 0.5
COMMON = -24  # the shift, in samples, at which every copy was found
FLOOR = -85  # dB full scale; 16-bit rounding with dither leaves about -93 above 300 Hz


def compare(a, b):
    """Per 2 s piece of two equally long signals, above 300 Hz: best correlation within 10 ms, its shift, gain and what is left."""
    raw, (a, b) = a, (sosfiltfilt(HIGH, a), sosfiltfilt(HIGH, b))
    rows = []
    for s in range(0, len(a) - PIECE + 1, PIECE):
        x, y = a[s:s + PIECE] - a[s:s + PIECE].mean(), b[s:s + PIECE] - b[s:s + PIECE].mean()
        c = np.fft.irfft(np.fft.rfft(x, 2 * PIECE) * np.conj(np.fft.rfft(y, 2 * PIECE)))
        near = np.concatenate([c[-REACH:], c[:REACH + 1]])
        k, power = int(np.abs(near).argmax()), np.sqrt((x @ x) * (y @ y))
        r = float(near[k] / power) if power > 0 else 0.0
        rows.append((abs(r), k - REACH, float(near[k] / (y @ y)) if power > 0 else 0.0, 10 * np.log10(max(1 - r * r, 1e-12)),
                     10 * np.log10(np.mean(raw[s:s + PIECE] ** 2) + 1e-12), np.mean(np.abs(raw[s:s + PIECE]) > .99)))
    return np.array(rows, dtype=[(n, float) for n in ("r", "shift", "gain", "left_db", "level_db", "clipped")])


def same_pieces(a, b):
    """Pieces in which the two signals agree above 300 Hz, up to gain and a shift within 10 ms."""
    return compare(a, b)["r"] > SAME


def overlap(whole, part):
    """`part` and the stretch of `whole` that #81's onset alignment puts beside it."""
    lag, _, ok = cm.align(cm.onset(cm.rms(whole, FRAME)), cm.onset(cm.rms(part, FRAME)))
    if not ok:
        return None
    lo, hi = max(0, -lag) * FRAME, min(len(part), len(whole) - lag * FRAME)
    return whole[lo + lag * FRAME:hi + lag * FRAME], part[lo:hi]


def load(path, channel=0):
    x, rate = sf.read(path, dtype="float32", always_2d=True)
    x = x.mean(axis=1) if channel is None else x[:, min(channel, x.shape[1] - 1)]
    return np.asarray(x if rate == RATE else resample_poly(x, RATE, rate), dtype=np.float64)


def sessions(inputs):
    by_dog = defaultdict(list)
    for s in (s for group in audit(inputs)[0].values() for s in group):
        by_dog[s.dog].append(s)
    return {dog: sorted(by_dog[dog], key=lambda s: s.wav) for dog in fresh.ordered_dogs(cm.read_rows(inputs))}


def scan(inputs, m1dir, private):
    shares = {}
    with zipfile.ZipFile(inputs / "03") as audio:
        for dog, group in sessions(inputs).items():
            collar = load(m1dir / f"P-{dog:02d}-M1.wav")
            for s in group:
                same = same_pieces(*overlap(collar, decode(audio, s.wav)))
                shares[s.wav] = dict(dog=dog, share=float(same.mean()), pieces=len(same), first=int(same.argmax()) if same.any() else None)
                print(f"{len(shares)}/30", file=sys.stderr)
    (private / "shares.json").write_text(json.dumps(shares))
    hit = [v for v in shares.values() if v["share"] >= AFFECTED]
    return dict(sessions=len(shares), pieces=sum(v["pieces"] for v in shares.values()),
                sessions_without_one_same_piece=sum(v["share"] == 0 for v in shares.values()),
                shares_of_sessions_with_one=sorted((round(v["share"], 3) for v in shares.values() if v["share"] > 0), reverse=True),
                affected_sessions=len(hit), affected_dogs=len({v["dog"] for v in hit}),
                fully_same_dogs=len({v["dog"] for v in hit if v["share"] > 0.9}))


def evidence(inputs, m1dir, private):
    """Aggregates that tell a copy from silence, clipping or two microphones hearing one loud sound."""
    bad, pools = json.loads((private / "shares.json").read_text()), defaultdict(list)
    with zipfile.ZipFile(inputs / "03") as audio:
        for dog, group in sessions(inputs).items():
            collar = load(m1dir / f"P-{dog:02d}-M1.wav")
            for s in group:
                c = compare(*overlap(collar, decode(audio, s.wav))[::-1])
                np.save(private / f"pieces-{Path(s.wav).stem}.npy", c)
                hit, share = c["r"] > SAME, bad[s.wav]["share"]
                pools["same pieces, affected sessions" if share >= AFFECTED else "same pieces, other sessions"].append(c[hit])
                pools["other pieces, affected sessions" if share >= AFFECTED else "other pieces, other sessions"].append(c[~hit])
                print(f"{sum(map(len, pools.values())) // 2}/30", file=sys.stderr)
    return {name: describe(np.concatenate(parts)) for name, parts in pools.items() if sum(map(len, parts))}


def describe(c):
    q = lambda x, *p: [round(float(v), 4) for v in np.quantile(x, p)]
    common = np.abs(c["shift"] - COMMON) <= 1
    return dict(pieces=len(c), share_at_the_copies_shift=round(float(common.mean()), 3),
                r_median_at_that_shift=q(c["r"][common], .5)[0] if common.any() else None, r_median_99th_max=q(c["r"], .5, .99, 1), shifts_in_samples=q(c["shift"], 0, .5, 1),
                gain_5th_50th_95th=q(c["gain"], .05, .5, .95), left_db_median=q(c["left_db"], .5)[0],
                level_db_5th_50th_95th=q(c["level_db"], .05, .5, .95), pieces_with_clipping=int((c["clipped"] > 0).sum()))


def mix(inputs, m1dir, private):
    """For every dog: is the collar file a mix of the raw room files, and is any other sound left? Fetches one dog's room files at a time."""
    members, rows = raw_members(), []
    for dog in sessions(inputs):
        kept = private / f"powers-{dog:02d}.npz"
        if not kept.exists():
            room = [private / f"P-{dog:02d}-{m}.wav" for m in ("M2", "M3") if f"P-{dog:02d}-{m}.WAV" in members]  # three dogs lack one
            fetched = [p for p in room if not p.exists()]
            for p in fetched:
                cm.download(members[p.name.upper()], p)
            np.savez(kept, **powers(m1dir / f"P-{dog:02d}-M1.wav", *room))
            for p in fetched:
                p.unlink()
        rows.append(explained(**np.load(kept)))
        print(f"{len(rows)}/17", file=sys.stderr)
    return dict(dogs=len(rows), pieces=sum(r["pieces"] for r in rows), **{k: sum(r[k] for r in rows) for k in ("pieces_with_other_sound", "of_those_clipped", "of_those_first_in_file")},
                **{k + "_sorted": sorted((round(r[k], 3) if isinstance(r[k], float) else r[k]) for r in rows) for k in rows[0]})


def powers(collar, *room):
    """Per 2 s piece, above 300 Hz: products of the collar file's first channel with every room channel, at the files' common offset."""
    files, state, out, peaks = [sf.SoundFile(p) for p in (collar, *room)], [None] * (1 + len(room)), [], []
    if {f.samplerate for f in files} != {RATE}:
        raise ValueError("Unexpected sampling rate")
    start = 0 if files[0].frames == files[1].frames else offset(collar, room[0])  # equal lengths for every dog but one
    files[0].seek(max(0, start))
    for f in files[1:]:
        f.seek(max(0, -start))
    while True:
        blocks = [f.read(PIECE, dtype="float64", always_2d=True) for f in files]
        if min(map(len, blocks)) < PIECE:
            return dict(p=np.array(out), peaks=np.array(peaks), start=start)
        blocks[0] = blocks[0][:, :1]
        peaks.append(max(np.abs(x).max() for x in blocks))
        for i, x in enumerate(blocks):
            state[i] = np.zeros((len(HIGH), 2, x.shape[1])) if state[i] is None else state[i]
            blocks[i], state[i] = sosfilt(HIGH, x, axis=0, zi=state[i])
        x = np.hstack(blocks)
        out.append(x.T @ x)


def offset(a, b):
    """How many samples later file `a` holds what file `b` holds: #81's onset alignment, then the best match within one second of it."""
    x, y = (sf.read(p, dtype="float32", always_2d=True)[0][:, 0] for p in (a, b))
    coarse = cm.align(cm.onset(cm.rms(x, FRAME)), cm.onset(cm.rms(y, FRAME)))[0] * FRAME
    n, best = 10 * PIECE, (0, 0)
    for s in range(max(0, -coarse), min(len(x) - coarse, len(y)) - n + 1, n):
        u, v = (sosfiltfilt(HIGH, w.astype(float)) for w in (x[s + coarse:s + coarse + n], y[s:s + n]))
        c = np.fft.irfft(np.fft.rfft(u, 2 * n) * np.conj(np.fft.rfft(v, 2 * n)))
        near = np.abs(np.concatenate([c[-RATE:], c[:RATE + 1]]))
        best = max(best, (float(near.max()), coarse + int(near.argmax()) - RATE))
    return best[1]


def explained(p, peaks, start):
    """Best gains in each piece, the level of what they leave, and the first half's median gains tried on the second half."""
    number = np.flatnonzero(p[:, 0, 0] > 0)
    p, peaks = p[number], peaks[number]
    gains = np.array([np.linalg.lstsq(g[1:, 1:], g[1:, 0], rcond=None)[0] for g in p])
    left = lambda w: np.maximum(p[:, 0, 0] - 2 * np.einsum("nj,nj->n", w, p[:, 1:, 0]) + np.einsum("nj,njk,nk->n", w, p[:, 1:, 1:], w), 0)
    db = lambda power: 10 * np.log10(power / PIECE + 1e-15)
    half = len(p) // 2
    own, fixed = db(left(gains)), db(left(np.tile(np.median(gains[:half], axis=0), (len(p), 1))))[half:]
    other = own > FLOOR
    return dict(pieces=len(p), start_offset=int(start), first_gain=float(np.median(gains[:, 0])), other_gains_summed=float(np.median(gains[:, 1:].sum(axis=1))),
                level_db_median=float(np.median(db(p[:, 0, 0]))), left_db_median=float(np.median(own)), left_db_99th=float(np.quantile(own, .99)),
                pieces_with_other_sound=int(other.sum()), of_those_clipped=int((peaks[other] > .97).sum()),
                of_those_first_in_file=int((number[other & (peaks <= .97)] == 0).sum()), later_half_left_db_median=float(np.median(fixed)))


def affected(private, above=AFFECTED):
    return {v["dog"] for v in json.loads((private / "shares.json").read_text()).values() if v["share"] >= above}


def raw_members():
    return {Path(i.filename).name.upper(): i for i in zipfile.ZipFile(cm.Remote()).infolist()
            if "/Audios/" in i.filename and "__MACOSX" not in i.filename}


def raw(inputs, m1dir, private):
    """Compare each session of the affected dogs with the raw file of the microphone in its name (S: M2, G: M3)."""
    members = raw_members()
    out = []
    with zipfile.ZipFile(inputs / "03") as audio:
        for dog, group in sessions(inputs).items():
            if dog not in affected(private):
                continue
            for s in group:
                mic = {"S": "M2", "G": "M3"}[microphone(s.wav)]
                path = private / f"P-{dog:02d}-{mic}.wav"
                if not path.exists():
                    cm.download(members[path.name.upper()], path)
                room = decode(audio, s.wav)
                files = {"raw_room": load(path, None), "collar_channel_1": load(m1dir / f"P-{dog:02d}-M1.wav"),
                         "collar_channel_2": load(m1dir / f"P-{dog:02d}-M1.wav", 1)}
                pairs = {k: overlap(v, room) for k, v in files.items()}
                out.append(dict(microphone=mic, **{f"session_is_{k}": None if p is None else round(float(same_pieces(*p).mean()), 3)
                                                   for k, p in pairs.items()}))
    return ranges(out)


def ranges(rows):
    """Lowest and highest share over the sessions, so that no single session is published."""
    return dict(sessions=len(rows), microphones=sorted({r["microphone"] for r in rows}),
                **{k: [min(r[k] for r in rows), max(r[k] for r in rows)] for k in rows[0] if k != "microphone"})


def microphone(wav):
    """The S (shotgun) or G (cardioid) in a session name such as P-99-S-P_2.wav."""
    found = re.findall(r"-([SG])-", Path(wav).stem)
    if len(found) != 1:
        raise ValueError("No single microphone letter in the session name")
    return found[0]


def rescore(inputs, m1dir, private):
    """Replay #81's scorer, keep each dog's tallies, and summarise them again without the affected dogs."""
    kept, plain_merge, plain_contrast = {}, cm.merge, fresh.contrast_summary
    kept["merged"] = []
    cm.merge = lambda parts: kept["merged"].append(plain_merge(parts)) or kept["merged"][-1]
    fresh.contrast_summary = lambda rows, days: kept.update(contrast=rows) or plain_contrast(rows, days)
    try:
        replay = fresh.score(inputs, m1dir)
    finally:
        cm.merge, fresh.contrast_summary = plain_merge, plain_contrast
    groups = sessions(inputs)
    return recompute(list(groups), {d: g[0].day for d, g in groups.items()}, kept["merged"], kept["contrast"], replay,
                     affected(private), affected(private, .9), {d: len(g) for d, g in groups.items()})


def recompute(order, day, merged, contrast, replay, out, fully, counts):
    merged = dict(zip(order, merged, strict=True))
    new = replay_cohort(order, merged, replay)
    contrast = dict(zip(new, contrast, strict=True))

    def primary(dogs):
        r = fresh.score_difference([merged[d] for d in dogs], [day[d] for d in dogs])
        r["difference"].pop("per_dog_sorted")
        d = r["difference"]
        return {**r, "sessions": sum(counts[x] for x in dogs), "verdict": cm.primary_verdict(d["mean"], d["ci95"], r["dogs"], r["dates"])}

    def local(dogs):
        r = fresh.contrast_summary([contrast[d] for d in dogs], [day[d] for d in dogs])
        r["difference"].pop("per_dog_sorted")
        return r

    clean = lambda dogs, bad=out: [d for d in dogs if d not in bad]
    reserved = [d for d in new if d in order[:fresh.RESERVED]]
    return dict(affected_among_fresh=len(set(new) & out), affected_among_seen=len(out - set(new)),
                fresh_as_published=primary(new), fresh_without_affected=primary(clean(new)),
                fresh_without_fully_same=primary(clean(new, fully)),
                reserved_as_published=primary(reserved), reserved_without_affected=primary(clean(reserved)),
                all_as_published=primary(order), all_without_affected=primary(clean(order)),
                local_contrast_as_published=local(new), local_contrast_without_affected=local(clean(new)))


def replay_cohort(order, merged, replay):
    """#81's 14 fresh dogs, in its order: everyone but #41's three. Found by matching the replay's own per-dog values."""
    value = {d: cm.chance_score(merged[d]["collar"]["frames"][0]) - cm.chance_score(merged[d]["room"]["frames"][0]) for d in order}
    left = list(replay["primary"]["difference"]["per_dog_sorted"])
    new = [d for d in order if any(abs(value[d] - v) < 1e-12 for v in left)]
    if len(new) != len(left):
        raise ValueError("The fresh dogs of PR #81 were not recovered")
    return new


def main():
    command, inputs, m1dir, private, out = sys.argv[1], *map(Path, sys.argv[2:6])
    result = json.loads(out.read_text()) if out.exists() else {}
    result[command] = {"scan": scan, "evidence": evidence, "mix": mix, "raw": raw, "rescore": rescore}[command](inputs, m1dir, private)
    out.write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    main()
