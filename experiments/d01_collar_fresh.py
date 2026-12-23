"""D01: collar versus room microphone on the 14 dogs PR #41 did not score.

Run from the repository root with D01's inputs (files 03, 04, 05, 07) in INPUTS:

  python -m experiments.d01_collar_fresh fetch INPUTS M1DIR   # a new private folder; rerun resumes
  python -m experiments.d01_collar_fresh score INPUTS M1DIR > result.json
  python -m experiments.d01_collar_fresh control INPUTS M1DIR   # exploratory, after scoring

The plan is research/runs/2026-12-23-d01-collar-fresh-dogs.md. Output holds aggregates only.
"""

import argparse
import csv
import io
import json
import socket
import sys
import zipfile
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, sosfiltfilt

from experiments import d01_collar_mic as cm
from experiments.d01.inputs import FRAME, RATE, audit, decode, members

DOGS_SHA256 = "2b5158e752bd8d9be4f053ae452f94ba46930e1dd05c885037057e59c2b4fa3f"
SEEN = dict(dogs=3, sessions=4, pants=218)  # what PR #41 scored
RESERVED = 12                               # D01's reserved dogs lead the ordered list
FLANK = 1_000_000                           # microseconds beside a pant in the local contrast
MIN_FRAMES, MIN_PANTS = 5, 10
HALF_TOLERANCE = 2                          # frames
MAX_WRONG = 1
VOICED = {"Growl", "Grunt", "Bark/yelp", "Whine", "Moan", "Cough/woof"}  # exploratory control only


def ordered_dogs(rows):
    order = cm.dog_order(rows)
    if cm.list_digest(order) != DOGS_SHA256:
        raise ValueError("Dog list differs from the frozen plan")
    return order


def fetch(inputs, out):
    socket.setdefaulttimeout(60)  # a stalled range request otherwise hangs forever
    order = ordered_dogs(cm.read_rows(inputs))
    found = cm.collar_members(zipfile.ZipFile(cm.Remote()).infolist())
    out.mkdir(exist_ok=True)
    if {f.name for f in out.iterdir()} - {f"P-{dog:02d}-M1.wav" for dog in order}:
        raise ValueError("Folder holds other files")
    for i, dog in enumerate(order, 1):
        path = out / f"P-{dog:02d}-M1.wav"
        (cm.verified if path.exists() else cm.download)(found[dog], path)
        print(f"verified {i}/{len(order)}", file=sys.stderr)


def dog_sounds(table, labels=None):
    """Intervals on the calls tier: every label, or only the given ones."""
    rows = csv.DictReader(io.StringIO(table.decode("utf-8-sig")), delimiter="\t")
    return [tuple(int(Decimal(r[k]) * 1_000_000) for k in ("tmin", "tmax"))
            for r in rows if r["tier"] == "calls" and (labels is None or r["text"].strip() in labels)]


def wrong_dog(order, day_of):
    """For each dog, the next one in the cyclic list recorded on another date."""
    return {dog: next(d for d in order[i + 1:] + order[:i] if day_of[d] != day_of[dog])
            for i, dog in enumerate(order)}


def placed_linear(collar, room):
    """PR #41's acceptance: linear envelopes, peak rule and coverage."""
    collar_env, room_env = cm.rms(collar, FRAME), cm.rms(room, FRAME)
    lag, _, ok = cm.align(collar_env, room_env)
    covered = min(len(room_env), len(collar_env) - lag) - max(0, -lag)
    return ok and covered / len(room_env) >= cm.MIN_COVER


def halves_agree(collar_env, room_env, lag):
    middle = len(room_env) // 2
    return all(abs(cm.align(collar_env, part)[0] - start - lag) <= HALF_TOLERANCE
               for start, part in ((0, room_env[:middle]), (middle, room_env[middle:])))


def auc(inside, flank):
    return float(np.mean(np.sign(inside[:, None] - flank[None]) / 2 + 0.5))


def local_contrast(room, collar, lag, pants, calls):
    """Rows of (room, collar) AUCs: 2-8 kHz energy inside a pant against the second beside it."""
    lo, hi = max(0, -lag), min(len(room) // FRAME, len(collar) // FRAME - lag)
    times = cm.midpoints(lo, hi)
    quiet = ~cm.inside(times, calls)
    energy = [cm.rms(sosfiltfilt(cm.SOS, np.asarray(seg, dtype=np.float64)), FRAME)
              for seg in (room[lo * FRAME:hi * FRAME], collar[(lo + lag) * FRAME:(hi + lag) * FRAME])]
    rows = []
    for a, b in pants:
        if a < lo * cm.STEP or b > hi * cm.STEP:
            continue
        inside = (times >= a) & (times < b)
        flank = (times >= a - FLANK) & (times < b + FLANK) & ~inside & quiet
        if min(inside.sum(), flank.sum()) >= MIN_FRAMES:
            rows.append([auc(e[inside], e[flank]) for e in energy])
    return np.array(rows).reshape(-1, 2)


def contrast_verdict(diff):
    if diff["mean"] >= 0.05 and diff["ci95"][0] > 0:
        return "pants stand out more on the collar"
    return "no useful collar gain" if diff["ci95"][1] < 0.05 else "inconclusive"


def contrast_summary(rows, days):
    kept = [(r.mean(axis=0), day, len(r)) for r, day in zip(rows, days) if len(r) >= MIN_PANTS]
    if not kept:
        return dict(dogs=0)
    means, kept_days = np.array([k[0] for k in kept]), [k[1] for k in kept]
    diff = cm.paired(means[:, 1], means[:, 0], kept_days)
    return dict(dogs=len(kept), dates=len(set(kept_days)), pants=sum(k[2] for k in kept),
                **{mic: dict(mean_auc=float(means[:, i].mean()), ci95=cm.date_interval(means[:, i], kept_days))
                   for i, mic in enumerate(("room", "collar"))},
                difference=diff, verdict=contrast_verdict(diff))


def score_difference(dogs, days):
    if not dogs:
        return dict(dogs=0)
    per = {mic: [cm.chance_score(d[mic]["frames"][0]) for d in dogs] for mic in ("room", "collar")}
    return dict(dogs=len(dogs), dates=len(set(days)),
                **{f"{mic}_mean_score": float(np.mean(v)) for mic, v in per.items()},
                difference=cm.paired(per["collar"], per["room"], days))


def score(inputs, m1dir):
    splits, report = audit(inputs)
    order = ordered_dogs(cm.read_rows(inputs))
    by_dog = defaultdict(list)
    for s in (s for group in splits.values() for s in group):
        by_dog[s.dog].append(s)
    day_of = {dog: by_dog[dog][0].day for dog in order}
    collar_envs, room_envs, records = {}, defaultdict(list), {}
    with zipfile.ZipFile(inputs / "03") as audio, zipfile.ZipFile(inputs / "04") as tables:
        labels = members(tables, ".Table")
        for place, dog in enumerate(order):
            collar, rate = sf.read(m1dir / f"P-{dog:02d}-M1.wav", dtype="float32", always_2d=True)
            collar = np.ascontiguousarray(collar[:, 0])
            if rate != RATE:
                collar = resample_poly(collar, RATE, rate)
            collar_envs[dog] = cm.onset(cm.rms(collar, FRAME))
            infos, parts, contrasts, halves, linear = [], [], [], [], []
            for s in sorted(by_dog[dog], key=lambda s: s.wav):
                room = decode(audio, s.wav)
                calls = dog_sounds(tables.read(labels[Path(s.wav).stem]))
                info, part = cm.session_parts(room, collar, s, calls, cm.onset)
                linear.append(placed_linear(collar, room))
                room_envs[dog].append(cm.onset(cm.rms(room, FRAME)))
                infos.append(info)
                parts.append(part)
                if part is not None:
                    halves.append(halves_agree(collar_envs[dog], room_envs[dog][-1], info["lag"]))
                    contrasts.append(local_contrast(room, collar, info["lag"], s.pants, calls))
            records[dog] = dict(
                seen=place < cm.MAX_DOGS and all(linear), infos=infos, halves=halves,
                pants=sum(len(s.pants) for s in by_dog[dog]), kept=all(p is not None for p in parts),
                contrasts=contrasts, parts=parts)
            print(f"dog {place + 1}/{len(order)} done", file=sys.stderr)

    seen = [d for d in order if records[d]["seen"]]
    if SEEN != dict(dogs=len(seen), sessions=sum(len(records[d]["infos"]) for d in seen),
                    pants=sum(records[d]["pants"] for d in seen)):
        raise ValueError("The dogs scored in PR #41 were not recovered")
    partner = wrong_dog(order, day_of)
    wrong = [cm.align(collar_envs[partner[dog]], env)[1:] for dog in order for env in room_envs[dog]]
    infos = [i for d in order for i in records[d]["infos"]]
    ratios = [min(i["ratio"], 1e9) for i in infos]
    checks = dict(
        sessions=len(infos), sessions_accepted=sum(i["aligned"] and i["cover"] >= cm.MIN_COVER for i in infos),
        peak_ratio_min=float(min(ratios)), peak_ratio_median=float(np.median(ratios)),
        coverage_min=float(min(i["cover"] for i in infos)),
        accepted_sessions_with_consistent_halves=sum(sum(records[d]["halves"]) for d in order),
        wrong_dog_sessions=len(wrong), wrong_dog_accepted=sum(ok for _, ok in wrong),
        wrong_dog_peak_ratio_max=float(max(r for r, _ in wrong)))

    merged = {d: cm.merge(records[d]["parts"]) for d in order if records[d]["kept"]}
    fresh = [d for d in merged if d not in seen]

    def group(dogs):
        return score_difference([merged[d] for d in dogs], [day_of[d] for d in dogs])

    days = [day_of[d] for d in fresh]
    result = cm.summarize([merged[d] for d in fresh], days, dict(
        fresh_dogs_dropped=len(order) - len(seen) - len(fresh),
        sessions=sum(len(records[d]["infos"]) for d in fresh),
        reference_pants=sum(records[d]["pants"] for d in fresh)))
    if checks["wrong_dog_accepted"] > MAX_WRONG:
        result["primary"]["verdict"] = "inconclusive (alignment not specific)"
    result["local_contrast"] = contrast_summary(
        [np.concatenate(records[d]["contrasts"]) for d in fresh], days)
    result["sensitivity"] = dict(
        reserved_only=group([d for d in fresh if d in order[:RESERVED]]),
        consistent_halves_only=group([d for d in fresh if all(records[d]["halves"])]),
        all_aligned_including_seen=group(list(merged)))
    return dict(admission=report, alignment=checks, **result)


def control(inputs, m1dir):
    """Exploratory, added after scoring: can the local contrast see a dog sound at all? All 17 dogs."""
    splits, _ = audit(inputs)
    sessions = defaultdict(list)
    for s in (s for group in splits.values() for s in group):
        sessions[s.dog].append(s)
    rows, days = dict(pant=[], voiced=[]), []
    with zipfile.ZipFile(inputs / "03") as audio, zipfile.ZipFile(inputs / "04") as tables:
        labels = members(tables, ".Table")
        for dog in ordered_dogs(cm.read_rows(inputs)):
            collar = sf.read(m1dir / f"P-{dog:02d}-M1.wav", dtype="float32", always_2d=True)[0][:, 0]
            found = dict(pant=[], voiced=[])
            for s in sessions[dog]:
                room, table = decode(audio, s.wav), tables.read(labels[Path(s.wav).stem])
                lag = cm.align(cm.onset(cm.rms(collar, FRAME)), cm.onset(cm.rms(room, FRAME)))[0]
                for name, events in (("pant", s.pants), ("voiced", dog_sounds(table, VOICED))):
                    found[name].append(local_contrast(room, collar, lag, events, dog_sounds(table)))
            days.append(sessions[dog][0].day)
            for name in rows:
                rows[name].append(np.concatenate(found[name]))
    both = [i for i in range(len(days)) if all(len(rows[name][i]) >= MIN_PANTS for name in rows)]
    out = {name: contrast_summary([rows[name][i] for i in both], [days[i] for i in both]) for name in rows}
    for block in out.values():
        block["events"] = block.pop("pants")
        del block["verdict"]
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("fetch", "score", "control"))
    parser.add_argument("inputs", type=Path, help="directory with D01 files 03, 04, 05, 07")
    parser.add_argument("m1dir", type=Path, help="private folder for the collar WAVs")
    args = parser.parse_args()
    if args.command == "fetch":
        fetch(args.inputs, args.m1dir)
    else:
        run = score if args.command == "score" else control
        print(json.dumps(cm.rounded(run(args.inputs, args.m1dir)), indent=1, allow_nan=False))


if __name__ == "__main__":
    main()
