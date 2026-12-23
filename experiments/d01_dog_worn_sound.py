"""D01: is the composite videos' own sound worn by the dog, and are pants easier to find in it?

Run from the repository root (macOS, for afconvert) with D01's inputs (files 03, 04, 05, 07) in INPUTS and the
17 M1 files of experiments.d01_collar_fresh in M1DIR. WORK is a private folder outside Git.

  python -m experiments.d01_dog_worn_sound fetch INPUTS M1DIR WORK     # 3.7 GB of video; rerun resumes
  python -m experiments.d01_dog_worn_sound eligible INPUTS M1DIR WORK  # sound only; writes WORK/cohort.json
  python -m experiments.d01_dog_worn_sound worn INPUTS M1DIR WORK      # step 1; writes WORK/worn.json
  python -m experiments.d01_dog_worn_sound score INPUTS M1DIR WORK     # step 2; refuses unless step 1 passed

The plan is research/runs/2026-12-23-d01-dog-worn-sound.md. Printed output holds aggregates only.
"""

import argparse
import json
import socket
import subprocess
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfiltfilt

from experiments import d01_collar_fresh as fresh
from experiments import d01_collar_mic as cm
from experiments.d01.inputs import FRAME, RATE, audit, decode, members

SPLIT = dict(own_recording=8, room_mix=7, not_aligned=2)  # the frozen plan's table
BAND = butter(4, [300, 8000], btype="bandpass", fs=RATE, output="sos")
PIECE = 2 * RATE
MIN_SOUNDS, MIN_WORN = 5, 3.0
WORN = "worn by the dog"


def load(path, channels=slice(None)):
    audio, rate = sf.read(path, dtype="float32", always_2d=True)
    audio = audio[:, channels].mean(axis=1, dtype=np.float64)
    return audio if rate == RATE else resample_poly(audio, RATE, rate)


def load_m1(m1dir, dog):
    return load(m1dir / f"P-{dog:02d}-M1.wav", [0])  # #81 read the first channel


def onset(audio):
    return cm.onset(cm.rms(audio, FRAME))


def fetch(inputs, m1dir, work):
    socket.setdefaulttimeout(60)
    found = {Path(i.filename).name: i for i in zipfile.ZipFile(cm.Remote()).infolist()
             if not i.filename.startswith("__MACOSX")}
    work.mkdir(exist_ok=True)
    for dog in fresh.ordered_dogs(cm.read_rows(inputs)):
        sound = work / f"P-{dog:02d}-video.wav"
        if sound.exists():
            continue
        video, part = work / f"P-{dog:02d}.mp4", work / "part.wav"
        cm.download(found[f"P-{dog:02d}_synchronized_video.mp4"], video)
        try:
            subprocess.run(["afconvert", "-f", "WAVE", "-d", f"LEI16@{RATE}", video, part], check=True)
            part.rename(sound)
        finally:
            video.unlink()
    return dict(sounds=len(list(work.glob("P-*-video.wav"))))


# ---------- which dogs, from sound only ----------

def one_shift_share(m1, video):
    """Share of 2 s pieces whose best shift within 20 ms is the commonest one; None if not aligned."""
    lag, _, ok = cm.align(onset(m1), onset(video))
    if not ok:
        return None
    lo, hi = max(0, -lag) * FRAME, min(len(video), len(m1) - lag * FRAME)
    a, b = sosfiltfilt(BAND, m1[lo + lag * FRAME:hi + lag * FRAME]), sosfiltfilt(BAND, video[lo:hi])
    shifts = []
    for i in range(0, len(a) - PIECE + 1, PIECE):
        c = np.fft.irfft(np.fft.rfft(a[i:i + PIECE], 2 * PIECE) * np.conj(np.fft.rfft(b[i:i + PIECE], 2 * PIECE)))
        shifts.append(int(np.abs(np.concatenate([c[-FRAME:], c[:FRAME + 1]])).argmax()))
    return float(np.mean(np.abs(np.array(shifts) - np.bincount(shifts).argmax()) <= 1))


def eligible(inputs, m1dir, work):
    shares = {}
    for dog in fresh.ordered_dogs(cm.read_rows(inputs)):
        shares[dog] = one_shift_share(load_m1(m1dir, dog), load(work / f"P-{dog:02d}-video.wav"))
        print(f"compared {len(shares)}/17", file=sys.stderr)
    own = {dog: s for dog, s in shares.items() if s is not None and s < 0.5}
    mix = [s for s in shares.values() if s is not None and s >= 0.5]
    split = dict(own_recording=len(own), room_mix=len(mix), not_aligned=len(shares) - len(own) - len(mix))
    if split != SPLIT:
        raise ValueError(f"The split differs from the frozen plan: {split}")
    (work / "cohort.json").write_text(json.dumps(list(own)))  # dog codes: private
    return dict(split, own_recording_share_range=[min(own.values()), max(own.values())],
                room_mix_share_range=[min(mix), max(mix)])


def cohort(inputs, work):
    """Yield each cohort dog with its date, video sound and (session, room sound, annotation table) list."""
    by_dog = defaultdict(list)
    for s in (s for group in audit(inputs)[0].values() for s in group):
        by_dog[s.dog].append(s)
    with zipfile.ZipFile(inputs / "03") as audio, zipfile.ZipFile(inputs / "04") as tables:
        labels = members(tables, ".Table")
        for dog in json.loads((work / "cohort.json").read_text()):
            yield dog, by_dog[dog][0].day, load(work / f"P-{dog:02d}-video.wav"), [
                (s, decode(audio, s.wav), tables.read(labels[Path(s.wav).stem]))
                for s in sorted(by_dog[dog], key=lambda s: s.wav)]


# ---------- step 1 ----------

def gains(room, video, voiced, humans):
    """Video minus room level (dB) of each voiced and each human sound; None if the session is not placed."""
    lag, _, ok = cm.align(onset(video), onset(room))
    lo, hi = max(0, -lag), min(len(room) // FRAME, len(video) // FRAME - lag)
    if not ok or hi - lo < cm.MIN_COVER * (len(room) // FRAME):
        return None
    power = [np.square(sosfiltfilt(BAND, x)) for x in
             (room[lo * FRAME:hi * FRAME], video[(lo + lag) * FRAME:(hi + lag) * FRAME])]
    out = []
    for sounds, others in ((voiced, humans), (humans, voiced)):
        spans = [(a * RATE // 1_000_000 - lo * FRAME, b * RATE // 1_000_000 - lo * FRAME) for a, b in sounds
                 if not any(a < y and b > x for x, y in others)]
        out.append([float(10 * np.log10(power[1][i:j].mean() / power[0][i:j].mean()))
                    for i, j in spans if i >= 0 and j <= len(power[0])])
    return out


def worn_summary(dogs, days):
    """dogs: per dog, one gains() result per session. A dog leaves if any of its sessions was not placed."""
    placed = [([sum(kind, []) for kind in zip(*sessions)], day)
              for sessions, day in zip(dogs, days) if None not in sessions]
    kept = [(kinds, day) for kinds, day in placed if min(map(len, kinds)) >= MIN_SOUNDS]
    out = dict(dogs=len(kept), dates=len({day for _, day in kept}), dogs_not_placed=len(dogs) - len(placed),
               dogs_with_too_few_sounds=len(placed) - len(kept), verdict="not shown to be " + WORN)
    if not kept:
        return out
    dog, human = ([float(np.mean(kinds[k])) for kinds, _ in kept] for k in (0, 1))
    w = cm.paired(dog, human, [day for _, day in kept])
    out.update(voiced_sounds=sum(len(k[0]) for k, _ in kept), human_sounds=sum(len(k[1]) for k, _ in kept),
               voiced_gain_db=float(np.mean(dog)), human_gain_db=float(np.mean(human)), w_db=w["mean"],
               ci95=w["ci95"], one_date_out=w["one_date_out"], dogs_above_zero=w["dogs_collar_higher"])
    if out["dogs"] >= 6 and out["dates"] >= 4 and w["mean"] >= MIN_WORN and w["ci95"][0] > 0:
        out["verdict"] = WORN
    return out


def worn(inputs, m1dir, work):
    dogs, days = [], []
    for _, day, video, sessions in cohort(inputs, work):
        dogs.append([gains(room, video, fresh.dog_sounds(table, fresh.VOICED), s.humans)
                     for s, room, table in sessions])
        days.append(day)
    result = worn_summary(dogs, days)
    (work / "worn.json").write_text(json.dumps(result))
    return result


# ---------- step 2 ----------

def score(inputs, m1dir, work):
    step1 = work / "worn.json"
    if not step1.exists() or json.loads(step1.read_text())["verdict"] != WORN:
        raise ValueError("Step 1 has not shown that the recording is worn by the dog")
    records, envelopes, rooms, day_of = {}, {}, {}, {}
    for dog, day, video, sessions in cohort(inputs, work):
        m1, r = load_m1(m1dir, dog), defaultdict(list)
        envelopes[dog], rooms[dog], day_of[dog] = onset(video), [onset(room) for _, room, _ in sessions], day
        for (s, room, table), env in zip(sessions, rooms[dog]):
            calls = fresh.dog_sounds(table)
            info, part = cm.session_parts(room, video, s, calls, cm.onset)
            r["infos"].append(info)
            r["video"].append(part)
            if part is None:
                continue
            r["m1"].append(cm.session_parts(room, m1, s, calls, cm.onset)[1])
            r["halves"].append(fresh.halves_agree(envelopes[dog], env, info["lag"]))
            for name, sounds in (("pants", s.pants), ("voiced", fresh.dog_sounds(table, fresh.VOICED))):
                r[name].append(fresh.local_contrast(room, video, info["lag"], sounds, calls))
        r["pant_count"] = sum(len(s.pants) for s, _, _ in sessions)
        records[dog] = r
        print(f"scored {len(records)}", file=sys.stderr)
    kept = [dog for dog, r in records.items() if all(p is not None for p in r["video"])]
    days = [day_of[dog] for dog in kept]
    infos = [i for r in records.values() for i in r["infos"]]
    partner = fresh.wrong_dog(list(records), day_of)
    wrong = [cm.align(envelopes[partner[dog]], env)[1:] for dog in records for env in rooms[dog]]
    result = cm.summarize([cm.merge(records[dog]["video"]) for dog in kept], days, dict(
        dogs_not_placed=len(records) - len(kept), sessions=sum(len(records[dog]["infos"]) for dog in kept),
        reference_pants=sum(records[dog]["pant_count"] for dog in kept),
        peak_ratio_min=min(i["ratio"] for i in infos), coverage_min=float(min(i["cover"] for i in infos)),
        sessions_with_consistent_halves=sum(sum(r["halves"]) for r in records.values()),
        wrong_dog_sessions=len(wrong), wrong_dog_accepted=sum(ok for _, ok in wrong),
        wrong_dog_peak_ratio_max=max(ratio for ratio, _ in wrong)))
    del result["boundary_100ms"], result["primary"]["breaths"], result["without_human"]["breaths"]  # not in the plan
    if result["wrong_dog_accepted"] > fresh.MAX_WRONG:
        result["primary"]["verdict"] = "inconclusive (alignment not specific)"
    steady = [dog for dog in kept if all(records[dog]["halves"])]
    result["consistent_halves_only"] = fresh.score_difference(
        [cm.merge(records[dog]["video"]) for dog in steady], [day_of[dog] for dog in steady])
    result["m1_same_dogs"] = fresh.score_difference([cm.merge(records[dog]["m1"]) for dog in kept], days)
    result["local_contrast"] = {name: fresh.contrast_summary(
        [np.concatenate(records[dog][name]) for dog in kept], days) for name in ("pants", "voiced")}
    return result


def public(result):
    """No per-dog values. In #81's helpers "collar" names the second recording, whatever it is."""
    text = json.dumps(cm.rounded(result), allow_nan=False).replace("collar", "second_mic")
    return json.loads(text, object_hook=lambda d: {k: v for k, v in d.items() if k != "per_dog_sorted"})


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("fetch", "eligible", "worn", "score"))
    parser.add_argument("inputs", type=Path, help="directory with D01 files 03, 04, 05, 07")
    parser.add_argument("m1dir", type=Path, help="private folder with the 17 M1 files")
    parser.add_argument("work", type=Path, help="private folder for the videos' sound and the cohort list")
    args = parser.parse_args()
    run = dict(fetch=fetch, eligible=eligible, worn=worn, score=score)[args.command]
    print(json.dumps(public(run(args.inputs, args.m1dir, args.work)), indent=1))


if __name__ == "__main__":
    main()
