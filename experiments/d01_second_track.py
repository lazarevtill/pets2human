"""D01: does the recorder's second track (S02's M3) help #81's pant rule, compared with the shotgun (M2)?

Run from the repository root with D01's inputs (files 03, 04, 05, 07) in INPUTS:

  python -m experiments.d01_second_track fetch INPUTS RAW     # a new private folder, about 2 GB; rerun resumes
  python -m experiments.d01_second_track inspect INPUTS RAW   # sound quality and label counts, no scores
  python -m experiments.d01_second_track score INPUTS RAW > result.json

The plan is research/runs/2026-12-24-d01-second-track.md. Output holds aggregates only.
"""

import argparse
import json
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import correlate

from experiments import d01_collar_fresh as fresh
from experiments import d01_collar_mic as cm
from experiments.d01.inputs import FRAME, RATE, audit, decode, members

DOGS = 14                   # dogs with both raw tracks
PIECE = 2 * RATE
CUT = 0.999                 # a session is a cut of the shotgun file, so the two must agree
SILENT, LIVE = -100, 0.9    # dB full scale; share of 2 s pieces in which the second track holds any signal
LOUD, MONO = -65, 0.99      # the second track is one source on two channels; the recorder's own two microphones are not


def raw_members(infos):
    """Dogs with both raw tracks: {dog: {"M2": info, "M3": info}}."""
    found = defaultdict(dict)
    for info in infos:
        m = re.fullmatch(r"[^/]+/P-(\d\d)/Audios/P-\1-(M[23])\.wav", info.filename, re.I)
        if m and found[int(m[1])].setdefault(m[2].upper(), info) is not info:
            raise ValueError("Expected one member per track")
    return {dog: tracks for dog, tracks in sorted(found.items()) if len(tracks) == 2}


def fetch(inputs, out):
    fresh.socket.setdefaulttimeout(60)
    found = raw_members(zipfile.ZipFile(cm.Remote()).infolist())
    out.mkdir(exist_ok=True)
    wanted = {f"P-{dog:02d}-{track}.wav": info for dog, tracks in found.items() for track, info in tracks.items()}
    if {f.name for f in out.iterdir()} - set(wanted):
        raise ValueError("Folder holds other files")
    for i, (name, info) in enumerate(wanted.items(), 1):
        (cm.verified if (out / name).exists() else cm.download)(info, out / name)
        print(f"verified {i}/{len(wanted)}", file=sys.stderr)


def place(whole, part):
    """Sample at which `part` starts in `whole`, and how well the two agree there. `part` is a cut of `whole`."""
    frame, _, _ = cm.align(cm.onset(cm.rms(whole, FRAME)), cm.onset(cm.rms(part, FRAME)))
    level = cm.rms(part, 10 * RATE)
    at = int(np.argmax(level)) * 10 * RATE if len(level) else 0
    probe = part[at:at + 10 * RATE]
    lo = max(0, frame * FRAME + at - 2 * FRAME)
    near = whole[lo:frame * FRAME + at + len(probe) + 2 * FRAME]
    if len(near) < len(probe):
        return None, 0.0
    start = lo + int(np.argmax(np.abs(correlate(near, probe, "valid", "fft")))) - at
    if start < 0 or start + len(part) > len(whole):
        return None, 0.0
    return start, abs(float(np.corrcoef(whole[start:start + len(part)], part)[0, 1]))


def track_quality(stereo):
    """Share of 2 s pieces that hold any signal, and the median left-right correlation of the loud ones."""
    pieces = stereo[:len(stereo) // PIECE * PIECE].reshape(-1, PIECE, 2)
    level = 10 * np.log10(np.mean(pieces[:, :, 0].astype(float) ** 2, axis=1) + 1e-14)
    loud = [float(np.corrcoef(p.T)[0, 1]) for p, v in zip(pieces, level) if v > LOUD]
    return float(np.mean(level > SILENT)), float(np.median(loud)) if loud else 0.0


def usable(info):
    return info["agreement"] >= CUT and info["live"] >= LIVE and info["mono"] >= MONO


def sessions(inputs, raw):
    """Yields (dog, session, shotgun cut, second-track cut, calls, quality) for every session of a dog with both tracks."""
    dogs = {int(p.name[2:4]) for p in raw.iterdir()}
    if len(dogs) != DOGS or len(list(raw.iterdir())) != 2 * DOGS:
        raise ValueError("Fetch is not complete")
    by_dog = defaultdict(list)
    for s in (s for group in audit(inputs)[0].values() for s in group):
        by_dog[s.dog].append(s)
    with zipfile.ZipFile(inputs / "03") as audio, zipfile.ZipFile(inputs / "04") as tables:
        labels = members(tables, ".Table")
        for dog in fresh.ordered_dogs(cm.read_rows(inputs)):
            if dog not in dogs:
                continue
            tracks = {}
            for name in ("M2", "M3"):
                tracks[name], rate = sf.read(raw / f"P-{dog:02d}-{name}.wav", dtype="float32", always_2d=True)
                if rate != RATE:
                    raise ValueError("Unexpected sample rate")
            for s in sorted(by_dog[dog], key=lambda s: s.wav):
                part = decode(audio, s.wav)
                start, agreement = place(tracks["M2"][:, 0], part)
                info, cuts = dict(agreement=agreement, live=0.0, mono=0.0), (None, None)
                if start is not None and start + len(part) <= len(tracks["M3"]):
                    cuts = tuple(t[start:start + len(part)] for t in tracks.values())
                    info["live"], info["mono"] = track_quality(cuts[1])
                    cuts = tuple(np.asarray(c[:, 0], dtype=np.float64) for c in cuts)
                yield dog, s, *cuts, tables.read(labels[Path(s.wav).stem]), info
            print(f"dog {dog} done", file=sys.stderr)


def inspect(inputs, raw):
    """Which sessions can be used, and how many labelled sounds they hold. No label is compared with any sound."""
    rows = [dict(dog=dog, day=s.day, usable=usable(info), pants=len(s.pants), voiced=len(fresh.dog_sounds(table, fresh.VOICED)), **info)
            for dog, s, _, _, table, info in sessions(inputs, raw)]
    kept = [r for r in rows if r["usable"]]
    return dict(sessions=len(rows), usable_sessions=len(kept), dogs=len({r["dog"] for r in kept}), dates=len({r["day"] for r in kept}),
                pants=sum(r["pants"] for r in kept),
                dogs_with_10_voiced=sum(sum(r["voiced"] for r in kept if r["dog"] == d) >= fresh.MIN_PANTS for d in {r["dog"] for r in kept}),
                **{k + "_sorted": sorted(round(r[k], 4) for r in rows) for k in ("agreement", "live", "mono")})


def tallies(seg, s, band):
    """#81's frame counts for one track: detected frames against reviewed pants, all frames and those away from human sounds."""
    n = len(seg) // FRAME
    times = cm.midpoints(0, n)
    det = cm.detected_frames(cm.intervals(list(cm.masks(seg))[band]), n)
    ref, near = cm.inside(times, s.pants), cm.inside(times, [(a - cm.PAD, b + cm.PAD) for a, b in s.humans])
    return np.stack([cm.tally(det, ref, np.ones_like(ref)), cm.tally(det, ref, ~near)])


def compare(dogs, days):
    """dogs: one [second, shotgun] pair of chance-corrected scores per dog."""
    second, shotgun = np.array(dogs).T
    diff = cm.paired(second, shotgun, days)
    diff["dogs_second_higher"] = diff.pop("dogs_collar_higher")
    return dict(dogs=len(dogs), dates=len(set(days)), second_mean=float(second.mean()), second_ci95=cm.date_interval(second, days),
                shotgun_mean=float(shotgun.mean()), shotgun_ci95=cm.date_interval(shotgun, days), difference=diff,
                table=cm.primary_verdict(diff["mean"], diff["ci95"], len(dogs), len(set(days))))


def contrast(rows, days):
    out = fresh.contrast_summary(rows, days)
    if out["dogs"]:
        out["shotgun"], out["second"] = out.pop("room"), out.pop("collar")
        out["difference"]["dogs_second_higher"] = out["difference"].pop("dogs_collar_higher")
        out["events"] = out.pop("pants")
        del out["verdict"]
    return out


def score(inputs, raw):
    found = defaultdict(lambda: dict(frames=[], pant=[], voiced=[]))
    for dog, s, shotgun, second, table, info in sessions(inputs, raw):
        if not usable(info):
            continue
        d, calls = found[dog], fresh.dog_sounds(table)
        d["day"] = s.day
        d["frames"].append([[tallies(seg, s, band) for seg in (second, shotgun)] for band in (0, 1)])
        d["pant"].append(fresh.local_contrast(shotgun, second, 0, s.pants, calls))
        d["voiced"].append(fresh.local_contrast(shotgun, second, 0, fresh.dog_sounds(table, fresh.VOICED), calls))
    order = [d for d in fresh.ordered_dogs(cm.read_rows(inputs)) if d in found]
    reserved = fresh.ordered_dogs(cm.read_rows(inputs))[:fresh.RESERVED]
    days = [found[d]["day"] for d in order]
    # dog, band, track, condition, (detector, rolled detector), (tp, fp, fn)
    frames = np.array([np.sum(found[d]["frames"], axis=0) for d in order])

    def group(band, condition, dogs=order):
        keep = [i for i, d in enumerate(order) if d in dogs]
        return compare([[cm.chance_score(frames[i, band, t, condition]) for t in (0, 1)] for i in keep], [days[i] for i in keep])

    return dict(primary=group(0, 0), high_band=group(1, 0), without_human=group(0, 1), reserved_dogs=group(0, 0, reserved),
                **{f"local_{name}": contrast([np.concatenate(found[d][name]) for d in order], days) for name in ("pant", "voiced")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("fetch", "inspect", "score"))
    parser.add_argument("inputs", type=Path, help="directory with D01 files 03, 04, 05, 07")
    parser.add_argument("raw", type=Path, help="private folder for the raw M2 and M3 files")
    args = parser.parse_args()
    if args.command == "fetch":
        fetch(args.inputs, args.raw)
    else:
        run = dict(inspect=inspect, score=score)[args.command]
        print(json.dumps(cm.rounded(run(args.inputs, args.raw)), indent=1, allow_nan=False))


if __name__ == "__main__":
    main()
