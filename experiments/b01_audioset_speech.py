"""B01: in web videos, does speech start after a dog's call more often than speech had ended before one?

    python -m experiments.b01_audioset_speech power LABEL_DIR     # eligible-clip counts, synthetic outcomes
    python -m experiments.b01_audioset_speech rehearse LABEL_DIR  # evaluation file, decides nothing
    python -m experiments.b01_audioset_speech score LABEL_DIR     # training file, once

Google's AudioSet temporally-strong labels (Hershey et al. 2021), CC BY 4.0. Labels only, no audio or video.
Plan: research/runs/2026-12-23-b01-speech-after-dog-call-audioset.md. No model is fitted.
Prints aggregates only: never a video or clip ID. All times are whole milliseconds.
"""

import argparse
import csv
import hashlib
import json
import platform
from collections import namedtuple
from pathlib import Path

import numpy as np

SEED = 20261223
DRAWS = 10_000
SWAPS = 1_000
LENGTH = 10_000  # ms, one excerpt
CALL_GAP, SPEECH_GAP = 500, 250
NEVER = 10**9  # padding: such an interval is never active, never starts and never ends in a window
TRAIN, EVAL, NAMES = "audioset_train_strong.tsv", "audioset_eval_strong.tsv", "mid_to_display_name.tsv"
SHA256 = {TRAIN: "29e4646c847c0285cde744cf884843de1fbb647fc24762eb2b244628d276c92b",
          EVAL: "ffda064647a3e7c7eb473d5fcde944f4800c5ce3a7c1f3dfcf131b95dcd30f60",
          NAMES: "6aeaa2144223933eab75566ca478366ad80e59f381611e308cbe536913d7ddf7"}

CALLS = {"Bark": "bark", "Bow-wow": "bark", "Yip": "yip", "Howl": "howl", "Growling": "growl",
         "Whimper (dog)": "whimper"}
DOG_EVIDENCE = {"Dog", "Bark", "Bow-wow", "Yip", "Whimper (dog)", "Pant (dog)"}
ANY_DOG = DOG_EVIDENCE | {"Howl", "Growling"}
BIRD = dict.fromkeys(["Chirp, tweet", "Caw", "Coo", "Hoot", "Bird vocalization, bird call, bird song"], "bird")
LOUD = dict.fromkeys(["Thunder", "Car passing by", "Vehicle horn, car horn, honking, toot", "Train horn", "Aircraft",
                      "Fixed-wing aircraft, airplane", "Helicopter", "Creak", "Splash, splatter"], "loud")
SPEECH = ["Speech", "Male speech, man speaking", "Female speech, woman speaking", "Child speech, kid speaking",
          "Conversation", "Narration, monologue", "Shout", "Yell", "Whispering", "Children shouting"]
LAUGHTER = ["Laughter", "Belly laugh", "Baby laughter", "Giggle", "Chuckle, chortle"]
EDITED = {"Narration, monologue", "Music", "Speech synthesizer"}
USED = ANY_DOG | set(BIRD) | set(LOUD) | set(SPEECH) | set(LAUGHTER) | EDITED

# One row per call bout (clip, s, e, kind); A, B are clip x interval arrays of joined speech starts and ends.
Layout = namedtuple("Layout", "n clip s e kind A B")


def check_digest(path, sha):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != sha:
        raise SystemExit(f"{Path(path).name}: SHA-256 differs from the frozen plan")


def load(folder, name):
    """{segment: {label name: [(start, end)], "span": [first start, last end]}}, for the labels used here."""
    names = dict(line.split("\t") for line in (Path(folder) / NAMES).read_text(encoding="utf-8").splitlines())
    if USED - set(names.values()):
        raise SystemExit(f"labels missing from {NAMES}: {sorted(USED - set(names.values()))}")
    clips = {}
    with open(Path(folder) / name, newline="", encoding="utf-8") as fh:
        rows = csv.reader(fh, delimiter="\t")
        if next(rows) != ["segment_id", "start_time_seconds", "end_time_seconds", "label"]:
            raise SystemExit(f"{name}: unexpected columns")
        for seg, a, b, mid in rows:
            a, b, label = round(float(a) * 1000), round(float(b) * 1000), names[mid]
            ev = clips.setdefault(seg, {"span": [a, b]})
            ev["span"] = [min(a, ev["span"][0]), max(b, ev["span"][1])]
            if label in USED:
                ev.setdefault(label, []).append((a, b))
    return clips


def video(seg):
    return seg.rsplit("_", 1)[0]


def check_videos(clips, other=()):
    """One clip per video, and no video in both files."""
    vids = {video(c) for c in clips}
    if len(vids) != len(clips):
        raise SystemExit(f"{len(clips) - len(vids)} clips share a video with another clip")
    if vids & {video(c) for c in other}:
        raise SystemExit(f"{len(vids & {video(c) for c in other})} videos are in both files")


def join(intervals, gap):
    """Merge (start, end, kind) intervals no more than `gap` apart: [start, end, {kinds}]."""
    out = []
    for a, b, k in sorted(intervals):
        if out and a - out[-1][1] <= gap:
            out[-1][1] = max(out[-1][1], b)
            out[-1][2].add(k)
        else:
            out.append([a, b, {k}])
    return out


def dog_clips(clips):
    return [ev for ev in clips.values() if DOG_EVIDENCE & ev.keys() and CALLS.keys() & ev.keys()]


def other_clips(clips, kinds):
    return [ev for ev in clips.values() if kinds.keys() & ev.keys() and not ANY_DOG & ev.keys()]


def layout(evs, kinds, voice=SPEECH):
    bouts = [(i, a, b, k.pop() if len(k) == 1 else "mixed") for i, ev in enumerate(evs)
             for a, b, k in join([(*iv, k) for m, k in kinds.items() for iv in ev.get(m, ())], CALL_GAP)]
    tracks = [join([(*iv, 0) for m in voice for iv in ev.get(m, ())], SPEECH_GAP) for ev in evs]
    A = np.full((len(evs), max([1, *map(len, tracks)])), NEVER)
    B = A.copy()
    for i, t in enumerate(tracks):
        for j, (a, b, _) in enumerate(t):
            A[i, j], B[i, j] = a, b
    clip, s, e, kind = zip(*bouts)
    return Layout(len(evs), np.array(clip), np.array(s), np.array(e), np.array(kind), A, B)


def eligible(L, reach=2000):
    """Bouts usable after their end and before their start. Speech touching the boundary counts as active in both."""
    a, b = L.A[L.clip], L.B[L.clip]

    def quiet(t):
        return ~((a <= t[:, None]) & (b >= t[:, None])).any(1)

    return (L.e <= LENGTH - reach) & quiet(L.e), (L.s >= reach) & quiet(L.s)


def hits(L, lo=0, hi=2000):
    """Speech starts in (e + lo, e + hi]; speech ends in [s - hi, s - lo)."""
    a, b, s, e = L.A[L.clip], L.B[L.clip], L.s[:, None], L.e[:, None]
    return ((a > e + lo) & (a <= e + hi)).any(1), ((b >= s - hi) & (b < s - lo)).any(1)


def table(L, reach=2000, lo=0, hi=None, keep=True, both=False):
    """Per clip: share of eligible bouts with the outcome and whether it has any, after then before."""
    oks = [ok & keep for ok in eligible(L, reach)]
    if both:
        oks = [oks[0] & oks[1]] * 2
    cols = []
    for ok, hit in zip(oks, hits(L, lo, hi or reach)):
        n = np.bincount(L.clip, ok, L.n)
        cols += [np.bincount(L.clip, ok & hit, L.n) / np.maximum(n, 1), n > 0]
    return np.column_stack(cols).astype(float)


def lean(t):
    """I = (F - B) / (F + B) from summed table columns (last axis)."""
    with np.errstate(invalid="ignore", divide="ignore"):
        F, B = t[..., 0] / t[..., 1], t[..., 2] / t[..., 3]
        return (F - B) / (F + B)


def resample(M, rng, draws=DRAWS):
    """Column sums over resampled whole clips, among clips with an eligible bout in some direction."""
    M = M[M[:, 1::2].any(1)]
    return np.stack([M[rng.integers(len(M), size=len(M))].sum(0) for _ in range(draws)])


def describe(value, x):
    x = np.asarray(x)
    fin = x[np.isfinite(x)]
    out = {"value": round(float(value), 4) if np.isfinite(value) else None,
           "ci": [round(float(v), 4) for v in np.percentile(fin, [2.5, 97.5])] if len(fin) else None}
    if len(fin) < len(x):
        out["draws_without_value"] = int(len(x) - len(fin))
    return out


def side(M, x):
    t = M.sum(0)
    with np.errstate(invalid="ignore", divide="ignore"):
        F, B = t[0] / t[1], t[2] / t[3]
    return {"clips_after": int(t[1]), "clips_before": int(t[3]),
            "F": round(float(F), 4) if t[1] else None, "B": round(float(B), 4) if t[3] else None,
            "I": describe(lean(t), x)}


def compare(Md, Mb, draws=DRAWS, name="bird"):
    """Dog lean, baseline lean and D, with clips resampled within each group."""
    rng = np.random.default_rng(SEED)
    xd, xb = lean(resample(Md, rng, draws)), lean(resample(Mb, rng, draws))
    return {"dog": side(Md, xd), name: side(Mb, xb), "D": describe(lean(Md.sum(0)) - lean(Mb.sum(0)), xd - xb)}


def verdict(dog_ci, d, d_ci):
    if dog_ci[0] > 0 and d_ci[0] > 0 and d >= 0.10:
        return "supported"
    return "contradicted" if d_ci[1] < 0.10 else "inconclusive"


def donors(rng, n):
    """A random other clip for each clip: one long cycle, so no clip keeps its own track."""
    order, donor = rng.permutation(n), np.empty(n, int)
    donor[order] = np.roll(order, 1)
    return donor


def swap_control(L, swaps=SWAPS):
    """Give each clip the speech track of another random clip of its group; eligibility is recomputed."""
    rng, real, null = np.random.default_rng(SEED), lean(table(L).sum(0)), []
    for _ in range(swaps):
        donor = donors(rng, L.n)
        null.append(lean(table(L._replace(A=L.A[donor], B=L.B[donor])).sum(0)))
    null = np.array(null)
    return {"swaps": swaps, "real_I": round(float(real), 4), "null_mean": round(float(null.mean()), 4),
            "null_95": [round(float(v), 4) for v in np.percentile(null, [2.5, 97.5])],
            "share_of_null_at_or_above_real": round(float((null >= real).mean()), 4)}


def counts(L):
    after, before = eligible(L)
    voiced = (L.A[:, 0] < NEVER)
    any_ok = np.unique(L.clip[after | before])
    both = np.unique(L.clip[after & before])
    return {"clips_with_the_sound": L.n, "bouts": len(L.s), "eligible_bouts_after": int(after.sum()),
            "eligible_bouts_before": int(before.sum()), "clips_eligible_either": len(any_ok),
            "of_which_with_speech": int(voiced[any_ok].sum()), "clips_with_a_bout_eligible_both": len(both),
            "of_which_with_speech_": int(voiced[both].sum())}


def analyse(clips, draws=DRAWS, swaps=SWAPS):
    dogs, birds, loud = dog_clips(clips), other_clips(clips, BIRD), other_clips(clips, LOUD)
    D, B, N = layout(dogs, CALLS), layout(birds, BIRD), layout(loud, LOUD)
    out = {"counts": {"dog": counts(D), "bird": counts(B), "loud": counts(N)}}
    out["primary"] = p = compare(table(D), table(B), draws)
    p["verdict"] = verdict(p["dog"]["I"]["ci"], lean(table(D).sum(0)) - lean(table(B).sum(0)), p["D"]["ci"])
    out["control_swapped_speech"] = {"dog": swap_control(D, swaps), "bird": swap_control(B, swaps)}

    kinds = ["bark", "yip", "howl", "growl", "whimper"]
    soft = np.isin(D.kind, ["growl", "whimper"])
    M = np.hstack([table(D, keep=D.kind == k) for k in kinds] + [table(D, keep=soft)])
    x = resample(M, np.random.default_rng(SEED), draws)
    parts = {k: slice(4 * i, 4 * i + 4) for i, k in enumerate([*kinds, "growl_or_whimper"])}
    s1 = {k: side(M[:, c], lean(x[:, c])) for k, c in parts.items()}
    g, k = parts["growl_or_whimper"], parts["bark"]
    s1["growl_or_whimper_minus_bark"] = describe(lean(M[:, g].sum(0)) - lean(M[:, k].sum(0)),
                                                 lean(x[:, g]) - lean(x[:, k]))

    def clip_filter(evs, L, ok):
        return np.array([ok(ev) for ev in evs])[L.clip]

    def whole(ev):
        return ev["span"][0] <= 100 and ev["span"][1] >= LENGTH - 100

    def unedited(ev):
        return not EDITED & ev.keys()

    def filtered(ok):
        return compare(table(D, keep=clip_filter(dogs, D, ok)), table(B, keep=clip_filter(birds, B, ok)), draws)

    def profile(L):
        t = [table(L, 3000, k, k + 250).sum(0) for k in range(0, 3000, 250)]
        return {"clips_after": int(t[0][1]), "clips_before": int(t[0][3]),
                "speech_starts_after": [round(float(v[0] / v[1]), 4) for v in t],
                "speech_ends_before": [round(float(v[2] / v[3]), 4) for v in t]}

    out["secondary"] = {
        "1_call_type": s1,
        "2_loud_bystanders": compare(table(D), table(N), draws, "loud"),
        "3_laughter": compare(table(layout(dogs, CALLS, LAUGHTER)), table(layout(birds, BIRD, LAUGHTER)), draws),
        "4_window_1s": compare(table(D, 1000), table(B, 1000), draws),
        "4_window_3s": compare(table(D, 3000), table(B, 3000), draws),
        "4_window_2s_without_first_0.2s": compare(table(D, lo=200), table(B, lo=200), draws),
        "5_same_bouts": compare(table(D, both=True), table(B, both=True), draws),
        "6_whole_clips": filtered(whole),
        "7_unedited": filtered(unedited),
        "8_time_profile_0.25s_bins": {"dog": profile(D), "bird": profile(B)},
    }
    return out


def calibrate(clips, rates=(0.0, 0.05, 0.1, 0.2, 0.3, 0.5), repeats=100):
    """What reply rate makes what lean? Swapped speech plus a planted 1 s reply, 0.2-1.5 s after a share of bouts."""
    rng, evs, out = np.random.default_rng(SEED), dog_clips(clips), []
    calls = [[b for _, b, _ in join([(*iv, 0) for m in CALLS for iv in ev.get(m, ())], CALL_GAP)] for ev in evs]
    voices = [[iv for m in SPEECH for iv in ev.get(m, ())] for ev in evs]
    for rate in rates:
        sums = np.zeros(4)
        for _ in range(repeats):
            made = []
            for i, j in enumerate(donors(rng, len(evs))):
                starts = [e + int(rng.integers(200, 1500)) for e in calls[i] if rng.random() < rate]
                replies = [(a, min(a + 1000, LENGTH)) for a in starts if a < LENGTH]
                made.append({**{m: evs[i][m] for m in CALLS if m in evs[i]}, "Speech": voices[j] + replies})
            sums += table(layout(made, CALLS)).sum(0)
        out.append({"reply_rate": rate, "F": round(sums[0] / sums[1], 4), "B": round(sums[2] / sums[3], 4),
                    "I": round(float(lean(sums)), 4)})
    return out


def power(clips, sims=400, draws=1000, levels=(0.05, 0.10, 0.15, 0.20, 0.25), planted=np.arange(0, 0.55, 0.05)):
    """Chance of each verdict for planted D. Real eligible clips, synthetic outcomes; no real outcome is read.

    Outcomes fall only in clips with speech. All bouts of a clip share one outcome per direction, the least
    informative case. The mean of F and B is `level` in both groups and birdsong has no lean.
    """
    rng = np.random.default_rng(SEED)
    groups = []
    for L in (layout(dog_clips(clips), CALLS), layout(other_clips(clips, BIRD), BIRD)):
        has = np.column_stack([np.bincount(L.clip, ok, L.n) > 0 for ok in eligible(L)])
        some = has.any(1)
        has, voiced = has[some], L.A[some, 0] < NEVER
        W = rng.multinomial(len(has), np.full(len(has), 1 / len(has)), size=draws).astype(float)
        groups.append((has, voiced, W))

    def simulate(group, level, tilt):
        """Lean per simulation (sims) and per bootstrap draw and simulation (draws x sims)."""
        has, voiced, W = group
        rates = level * np.array([1 + tilt, 1 - tilt]) / (has & voiced[:, None]).sum(0) * has.sum(0)
        one, all_draws = [], []
        for ok, rate in zip(has.T, rates):
            hit = ((rng.random((len(ok), sims)) < rate) & (ok & voiced)[:, None]).astype(float)
            one += [hit.sum(0), np.full(sims, ok.sum())]
            all_draws += [W @ hit, np.repeat((W @ ok)[:, None], sims, 1)]
        return lean(np.stack(one, -1)), lean(np.stack(all_draws, -1))

    out = {"simulations_per_cell": sims, "draws": draws, "eligible_clips": {
        n: {"after": int(h[:, 0].sum()), "before": int(h[:, 1].sum()), "with_speech": int(v.sum())}
        for n, (h, v, _) in zip(("dog", "bird"), groups)}, "by_level": {}}
    for level in levels:
        cells, (w, y) = [], simulate(groups[1], level, 0.0)
        for d in planted:
            v, x = simulate(groups[0], level, d)
            dog, diff = (np.percentile(z, [2.5, 97.5], axis=0).T for z in (x, x - y))
            calls = [verdict(*row) for row in zip(dog, v - w, diff)]
            seen = {"D_interval_above_0": int((diff[:, 0] > 0).sum()),
                    **{k: calls.count(k) for k in ("supported", "contradicted", "inconclusive")}}
            cells.append({"planted_D": round(float(d), 2), **{k: round(n / sims, 3) for k, n in seen.items()}})
        hit = [c["supported"] for c in cells]
        first = next((i for i, h in enumerate(hit) if h >= 0.8), None)
        out["by_level"][str(level)] = {
            "D_supported_80pct": None if first is None else round(float(np.interp(
                0.8, hit[first - 1:first + 1], planted[first - 1:first + 1])), 3), "cells": cells}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("mode", choices=["power", "rehearse", "score"])
    ap.add_argument("label_dir")
    a = ap.parse_args(argv)
    for name, sha in SHA256.items():
        check_digest(Path(a.label_dir) / name, sha)
    name, other = (EVAL, TRAIN) if a.mode == "rehearse" else (TRAIN, EVAL)
    clips = load(a.label_dir, name)
    check_videos(clips, load(a.label_dir, other))
    result = power(clips) if a.mode == "power" else analyse(clips)
    if a.mode == "rehearse":
        result["calibration_reply_rate_to_lean"] = calibrate(clips)
    print(json.dumps({"mode": a.mode, "file": name, "sha256": SHA256[name], "clips": len(clips), **result,
                      "settings": {"seed": SEED, "draws": DRAWS, "swaps": SWAPS},
                      "environment": {"python": platform.python_version(), "numpy": np.__version__}}, indent=1))


if __name__ == "__main__":
    main()
