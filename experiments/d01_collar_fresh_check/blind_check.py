"""Blind independent scorer for the D01 collar versus room plan (14 unscored dogs).

Written by a separate Claude agent from the frozen plan alone, before it saw any result.
Unchanged since its one scoring run except this docstring. Run from the repository root:

  python experiments/d01_collar_fresh_check/blind_check.py selftest
  python experiments/d01_collar_fresh_check/blind_check.py score INPUTS M1DIR

Prints aggregates only: no dog codes, dates, file names or per-session values.
"""
import csv
import io
import json
import sys
import zipfile
from decimal import Decimal
from pathlib import Path

import numpy as np
import scipy.fft as fft
import soundfile as sf
from scipy.signal import resample_poly, sosfiltfilt
from scipy.stats import rankdata

sys.path.insert(0, ".")  # the check checkout is the working directory
from experiments.d01.inputs import RATE, audit, decode, members
from experiments.d01.score import intervals, masks
from experiments.d01_collar_mic import (SOS, Remote, collar_members, dog_order, list_digest,
                                        onset, read_rows, verified)

ORDER_SHA = "2b5158e752bd8d9be4f053ae452f94ba46930e1dd05c885037057e59c2b4fa3f"
N = 960          # samples per 20 ms frame
US = 20_000      # microseconds per frame
SEC = 1_000_000


# ---------- alignment ----------

def env(x):
    n = len(x) // N
    return np.array([np.sqrt(np.dot(f, f) / N) for f in np.asarray(x[:n * N], float).reshape(n, N)])


def locate(long, short):
    """Lag L with short[f] ~ long[f + L], and best / best peak further than 50 frames away."""
    a, b = long - long.mean(), short - short.mean()
    size = fft.next_fast_len(len(a) + len(b))
    c = fft.irfft(fft.rfft(a, size) * np.conj(fft.rfft(b, size)), size)
    lags = np.arange(-(len(b) - 1), len(a))
    c = c[lags % size]
    k = int(c.argmax())
    far = max(c[:max(0, k - 50)].max(initial=-np.inf), c[k + 51:].max(initial=-np.inf))
    ok = bool(c[k] > 0 and c[k] >= 2 * far)
    return int(lags[k]), (float(c[k] / far) if far > 0 else float("inf")), ok


def stretch(m, n, lag):
    lo, hi = max(0, -lag), min(n, m - lag)
    return lo, hi, max(0, hi - lo) / n


def place(collar_env, room_env, feature):
    lag, ratio, ok = locate(feature(collar_env), feature(room_env))
    lo, hi, cover = stretch(len(collar_env), len(room_env), lag)
    return dict(lag=lag, ratio=ratio, peak_ok=ok, lo=lo, hi=hi, cover=cover, ok=ok and cover >= 0.9)


def halves_agree(collar_env, room_env, lag):
    h = len(room_env) // 2
    first = locate(onset(collar_env), onset(room_env[:h]))[0]
    second = locate(onset(collar_env), onset(room_env[h:]))[0] - h
    return abs(first - lag) <= 2 and abs(second - lag) <= 2


# ---------- frames ----------

def label(mid, events):
    """Frame midpoints inside any half-open interval."""
    out = np.zeros(len(mid), bool)
    for a, b in events:
        out[np.searchsorted(mid, a, "left"):np.searchsorted(mid, b, "left")] = True
    return out


def confusion(det, ref):
    tp = int((det & ref).sum())
    return np.array([tp, int(det.sum()) - tp, int(ref.sum()) - tp])


def f1(c):
    return 2 * c[0] / (2 * c[0] + c[1] + c[2])


def chance_corrected(raw, shifted):
    return (f1(raw) - f1(shifted)) / (1 - f1(shifted))


def detect(mask):
    out = np.zeros(len(mask), bool)
    for a, b in intervals(mask):
        out[a // US:b // US] = True
    return out


def auc(x, y):
    """P(x > y) + 0.5 P(x = y)."""
    r = rankdata(np.concatenate([x, y]))[:len(x)].sum()
    return (r - len(x) * (len(x) + 1) / 2) / (len(x) * len(y))


def local_pairs(mid, pants, calls, lo_t, hi_t, closed=True):
    """Index sets (inside, flank) of eligible pants wholly inside the stretch."""
    free = ~label(mid, calls)
    for a, b in pants:
        if a < lo_t or b > hi_t:
            continue
        inside = (mid >= a) & (mid < b)
        before = (mid >= a - SEC) & (mid < a) if closed else (mid > a - SEC) & (mid < a)
        after = (mid >= b) & (mid <= b + SEC) if closed else (mid > b) & (mid < b + SEC)
        flank = (before | after) & free
        if inside.sum() >= 5 and flank.sum() >= 5:
            yield inside, flank


# ---------- uncertainty and verdicts ----------

def boot(values, days, by_date_mean=False):
    values, days = np.asarray(values, float), np.asarray(days)
    names = np.unique(days)
    totals = np.array([values[days == d].sum() for d in names])
    sizes = np.array([(days == d).sum() for d in names], float)
    if by_date_mean:
        totals, sizes = totals / sizes, np.ones(len(names))
    pick = np.random.default_rng(20261221).integers(len(names), size=(10_000, len(names)))
    return np.percentile(totals[pick].sum(1) / sizes[pick].sum(1), [2.5, 97.5]).tolist()


def primary_reading(d, days, wrong):
    ci, mean = boot(d, days), float(np.mean(d))
    if len(d) < 6 or len(set(days)) < 4:
        v = "inconclusive (too few)"
    elif wrong > 1:
        v = "inconclusive (alignment not specific)"
    elif ci[0] > 0 and mean >= 0.10:
        v = "supported"
    else:
        v = "contradicted" if ci[1] < 0.10 else "inconclusive"
    return v


def local_reading(mean, ci):
    if mean >= 0.05 and ci[0] > 0:
        return "stands out more on the collar"
    return "no useful collar gain" if ci[1] < 0.05 else "inconclusive"


def compare(dogs, key, wrong):
    """dogs: list of dicts with day and key -> {room, collar} pairs."""
    if not dogs:
        return dict(dogs=0)
    room = np.array([d[key]["room"] for d in dogs])
    collar = np.array([d[key]["collar"] for d in dogs])
    days, diff = [d["day"] for d in dogs], collar - room
    left = [diff[np.array(days) != g].mean() for g in set(days) if len(set(days)) > 1]
    out = dict(dogs=len(dogs), dates=len(set(days)), room=room.mean(), collar=collar.mean(),
               diff=diff.mean(), ci=boot(diff, days), ci_equal_dates=boot(diff, days, True),
               collar_higher=int((diff > 0).sum()), sorted_diffs=sorted(diff.tolist()),
               leave_one_date_out=[min(left), max(left)] if left else None,
               room_ci=boot(room, days), collar_ci=boot(collar, days))
    out["verdict"] = (local_reading(out["diff"], out["ci"]) if key.startswith("local")
                      else primary_reading(diff, days, wrong))
    return out


# ---------- main pass ----------

def collar_audio(m1, dog):
    x, rate = sf.read(m1 / f"P-{dog:02d}-M1.wav", always_2d=True)
    x = np.ascontiguousarray(x[:, 0])
    return x if rate == RATE else resample_poly(x, RATE, rate)


def calls_of(table):
    rows = list(csv.DictReader(io.StringIO(table.decode("utf-8-sig")), delimiter="\t"))
    return [tuple(int(Decimal(r[k]) * SEC) for k in ("tmin", "tmax")) for r in rows if r["tier"] == "calls"]


SCORES = ("score", "score_roll_before_cleanup", "score_no_cleanup")


def session_result(room, collar, s, calls, p):
    lo, hi, lag = p["lo"], p["hi"], p["lag"]
    mid = np.arange(lo, hi) * US + US // 2
    ref = label(mid, s.pants)
    res = dict(ref=int(ref.sum()), frames=hi - lo)
    segs = dict(room=room[lo * N:hi * N], collar=collar[(lo + lag) * N:(hi + lag) * N])
    pairs = {k: list(local_pairs(mid, s.pants, calls, lo * US, hi * US, k == "local"))
             for k in ("local", "local_open_edges")}
    dets = {}
    for mic, seg in segs.items():
        assert len(seg) == (hi - lo) * N
        mask = next(masks(seg))
        det = dets[mic] = detect(mask)
        half = len(det) // 2
        res[mic] = dict(
            score=np.array([confusion(det, ref), confusion(np.roll(det, half), ref)]),
            score_roll_before_cleanup=np.array([confusion(det, ref), confusion(detect(np.roll(mask, half)), ref)]),
            score_no_cleanup=np.array([confusion(mask, ref), confusion(np.roll(mask, half), ref)]))
        level = env(sosfiltfilt(SOS, seg))
        for k, idx in pairs.items():
            res[mic][k] = [auc(level[i], level[f]) for i, f in idx]
    res["both"] = int((dets["room"] & dets["collar"]).sum())
    res["det"] = [int(dets[m].sum()) for m in ("room", "collar")]
    return res


def pool(parts, day):
    dog = dict(day=day)
    for k in SCORES:
        dog[k] = {m: chance_corrected(*sum(p[m][k] for p in parts)) for m in ("room", "collar")}
    dog["counts"] = {m: sum(p[m]["score"] for p in parts) for m in ("room", "collar")}
    for k in ("local", "local_open_edges"):
        v = {m: sum((p[m][k] for p in parts), []) for m in ("room", "collar")}
        dog[k + "_n"] = len(v["room"])
        dog[k] = {m: float(np.mean(x)) if x else np.nan for m, x in v.items()}
    for k in ("ref", "frames", "both"):
        dog[k] = sum(p[k] for p in parts)
    dog["det"] = np.sum([p["det"] for p in parts], axis=0)
    return dog


def brief(values):
    return dict(min=float(min(values)), median=float(np.median(values)), max=float(max(values)))


def score(inputs, m1):
    files = sorted(m1.iterdir())
    if len(files) != 17:
        raise SystemExit(f"{len(files)} of 17 collar files")
    order = dog_order(read_rows(inputs))
    if len(order) != 17 or list_digest(order) != ORDER_SHA:
        raise SystemExit("dog list differs from the plan")
    infos = collar_members(zipfile.ZipFile(Remote()).infolist())
    if {f.name for f in files} != {f"P-{d:02d}-M1.wav" for d in order}:
        raise SystemExit("unexpected collar file set")
    for d in order:
        verified(infos[d], m1 / f"P-{d:02d}-M1.wav")
    print("17 collar files match size and CRC-32", file=sys.stderr)
    splits, admission = audit(inputs)
    sessions = sorted((s for g in splits.values() for s in g), key=lambda s: (order.index(s.dog), s.wav))
    day = {s.dog: s.day for s in sessions}
    print("admission passed", file=sys.stderr)

    cenv = {d: env(collar_audio(m1, d)) for d in order}
    with zipfile.ZipFile(inputs / "03") as audio:
        renv = [env(decode(audio, s.wav)) for s in sessions]
    linear = [place(cenv[s.dog], r, lambda e: e) for s, r in zip(sessions, renv)]
    new = [place(cenv[s.dog], r, onset) for s, r in zip(sessions, renv)]

    def passing(places, dogs):
        return [d for d in dogs if all(p["ok"] for s, p in zip(sessions, places) if s.dog == d)]

    def size(dogs):
        own = [s for s in sessions if s.dog in dogs]
        return dict(dogs=len(dogs), sessions=len(own), pants=sum(len(s.pants) for s in own),
                    dates=len({s.day for s in own}))

    seen = passing(linear, order[:13])
    if (size(seen)["dogs"], size(seen)["sessions"], size(seen)["pants"]) != (3, 4, 218):
        raise SystemExit(f"seen dogs differ from the plan: {size(seen)}")
    fresh = [d for d in order if d not in seen]
    kept = passing(new, fresh)

    wrong = []
    for s, r in zip(sessions, renv):
        i = order.index(s.dog)
        other = next(d for d in order[i + 1:] + order[:i] if day[d] != s.day)
        wrong.append(place(cenv[other], r, onset))
    n_wrong = sum(w["peak_ok"] for w in wrong)
    halves = [halves_agree(cenv[s.dog], r, p["lag"]) if p["ok"] else None
              for s, r, p in zip(sessions, renv, new)]
    print("alignment done", file=sys.stderr)

    dogs = {}
    with zipfile.ZipFile(inputs / "03") as audio, zipfile.ZipFile(inputs / "04") as tables:
        tab = members(tables, ".Table")
        for d in passing(new, order):
            collar = collar_audio(m1, d)
            parts = [session_result(decode(audio, s.wav), collar, s,
                                    calls_of(tables.read(tab[Path(s.wav).stem])), p)
                     for s, p in zip(sessions, new) if s.dog == d]
            dogs[d] = pool(parts, day[d])
            print(f"scored {len(dogs)}", file=sys.stderr)

    main = [dogs[d] for d in kept]
    consistent = [d for d in kept if all(h for s, h in zip(sessions, halves) if s.dog == d)]
    ok10 = lambda k: [x for x in main if x[k + "_n"] >= 10]
    is_fresh = [s.dog in fresh for s in sessions]
    out = dict(
        admission=admission,
        cohort=dict(seen=size(seen), fresh_before_alignment=size(fresh), fresh_kept=size(kept),
                    fresh_dropped=len(fresh) - len(kept)),
        alignment=dict(
            accepted_peak_rule=sum(p["peak_ok"] for p in new), accepted_with_coverage=sum(p["ok"] for p in new),
            ratio_all_30=brief([p["ratio"] for p in new]), coverage_min_all_30=min(p["cover"] for p in new),
            ratio_fresh=brief([p["ratio"] for p, f in zip(new, is_fresh) if f]),
            coverage_min_fresh=min(p["cover"] for p, f in zip(new, is_fresh) if f),
            wrong_dog_accepted=n_wrong, wrong_dog_accepted_with_coverage=sum(w["ok"] for w in wrong),
            wrong_dog_ratio=brief([w["ratio"] for w in wrong]),
            accepted_with_consistent_halves=sum(h is True for h in halves),
            fresh_kept_dogs_all_consistent=len(consistent)),
        primary=compare(main, "score", n_wrong),
        primary_f1={m: dict(f1=np.mean([f1(x["counts"][m][0]) for x in main]),
                            f1_shift=np.mean([f1(x["counts"][m][1]) for x in main]),
                            tp_fp_fn=sum(x["counts"][m][0] for x in main).tolist()) for m in ("room", "collar")},
        primary_reserved=compare([dogs[d] for d in kept if d in order[:12]], "score", n_wrong),
        primary_half_consistent=compare([dogs[d] for d in consistent], "score", n_wrong),
        primary_all_aligned=compare(list(dogs.values()), "score", n_wrong),
        alternatives={k: compare(main, k, n_wrong) for k in SCORES[1:]},
        local=dict(compare(ok10("local"), "local", n_wrong), pants=sum(x["local_n"] for x in ok10("local")),
                   eligible_pants_before_dog_minimum=sum(x["local_n"] for x in main)),
        local_open_edges=dict(compare(ok10("local_open_edges"), "local_open_edges", n_wrong),
                              pants=sum(x["local_open_edges_n"] for x in ok10("local_open_edges"))),
        context=dict(mean_pant_share_of_frames=np.mean([x["ref"] / x["frames"] for x in main]),
                     mean_share_of_room_detections_also_on_collar=np.mean([x["both"] / x["det"][0] for x in main]),
                     detected_share=[np.mean([x["det"][i] / x["frames"] for x in main]) for i in (0, 1)]))
    print(json.dumps(rounded(out), indent=1))


def rounded(v):
    if isinstance(v, dict):
        return {k: rounded(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [rounded(x) for x in v]
    if isinstance(v, (float, np.floating)):
        return round(float(v), 6)
    return int(v) if isinstance(v, np.integer) else v


def selftest():
    rng = np.random.default_rng(1)
    long = np.exp(rng.normal(size=5000).cumsum() * 0.05 + rng.normal(size=5000))
    short = 3 * long[700:1900] * np.exp(rng.normal(size=1200) * 0.2)
    for start, piece, lag in ((700, short, 700), (0, np.concatenate([rng.random(40), long[:900]]), -40)):
        p = place(long, piece, onset)
        a, b = onset(long), onset(piece)
        a, b = a - a.mean(), b - b.mean()
        c = np.correlate(a, b, "full")
        at = np.arange(len(c)) - len(b) + 1
        far = c[abs(at - at[c.argmax()]) > 50].max()
        assert p["lag"] == lag == at[c.argmax()] and p["ok"] and np.isclose(p["ratio"], c.max() / far)
    assert halves_agree(long, short, 700) and not halves_agree(long, short, 703)
    assert not place(long, rng.random(1200), onset)["peak_ok"]
    assert stretch(1000, 500, 600) == (0, 400, 0.8) and stretch(1000, 500, -100) == (100, 500, 0.8)
    x, y = rng.integers(0, 6, 30), rng.integers(0, 6, 40)
    assert np.isclose(auc(x, y), np.mean([(i > j) + 0.5 * (i == j) for i in x for j in y]))
    mid = np.arange(10, 400) * US + US // 2
    ev = [(210_000, 1_000_001), (900_000, 1_310_000), (5_000_000, 5_000_001)]
    assert (label(mid, ev) == [any(a <= t < b for a, b in ev) for t in mid]).all()
    pant, other = (2_000_000, 3_000_000), (3_200_000, 3_400_000)
    (i, f), = local_pairs(mid, [pant, (100_000, 900_000)], [pant, other], 200_000, 8_000_000)
    assert i.sum() == 50 and f.sum() == 50 + 40
    det, ref = np.array([1, 1, 0, 0, 1], bool), np.array([1, 0, 1, 0, 1], bool)
    assert confusion(det, ref).tolist() == [2, 1, 1] and np.isclose(f1([2, 1, 1]), 2 / 3)
    v, d = rng.normal(size=9), list("aabbbcdde")
    pick = np.random.default_rng(20261221).integers(5, size=(10_000, 5))
    means = [np.concatenate([v[np.array(d) == "abcde"[k]] for k in row]).mean() for row in pick]
    assert np.allclose(boot(v, d), np.percentile(means, [2.5, 97.5]))
    day9 = list("abcdefabc")
    assert primary_reading(np.full(9, .2), day9, 0) == "supported"
    assert primary_reading(np.full(9, .05), day9, 0) == "contradicted"
    assert primary_reading(np.full(9, .05), day9, 2).startswith("inconclusive")
    assert primary_reading(np.full(5, .05), day9[:5], 0).startswith("inconclusive")
    # whole session path: pants as loud noise bursts, irregularly spaced, in both microphones
    starts = [3, 5, 9, 14, 17, 25, 31, 38, 40, 51]
    amp = np.full(60, .01); amp[starts] = .5
    far_audio = rng.normal(size=90 * RATE) * .01
    sig = rng.normal(size=60 * RATE) * np.repeat(amp, RATE)
    far_audio[10 * RATE:70 * RATE] += sig
    class S: pants = [(k * SEC, (k + 1) * SEC) for k in starts]
    p = place(env(far_audio), env(sig), onset)
    r = session_result(sig, far_audio, S, S.pants, p)
    g = pool([r], "a")
    assert p["lag"] == 500 and p["ok"] and g["local_n"] == 10
    assert min(g["local"].values()) == 1 and min(g["score"].values()) > .8
    print("selftest ok")


if __name__ == "__main__":
    selftest() if sys.argv[1] == "selftest" else score(Path(sys.argv[2]), Path(sys.argv[3]))
