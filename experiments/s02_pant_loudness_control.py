"""T-40: does a dog's pant identify it better than other sound of the same loudness from the same session?
Plan: research/runs/2026-12-24-t40-loudness-matched-control.md

    python experiments/s02_pant_loudness_control.py DATA_DIR inspect
    python experiments/s02_pant_loudness_control.py DATA_DIR score OUT.json

DATA_DIR holds S02 files 03, 04 and 05 under those short names, outside Git. Features, profiles, pairs, intervals and
permutations are T-40's (s02_pant_identity.py), imported unchanged. The output holds totals only.
"""

import argparse
import csv
import json
import sys
import zipfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import s02_pant_identity as t40  # noqa: E402

MARGIN, GRID, CLOSE, T40_LEAD = 0.2, 0.05, 3.0, 0.110


def level(x):
    return 10 * np.log10(np.mean((x - x.mean()) ** 2) + 1e-9)


def free_starts(busy, total, margin):
    """Starts on a 50 ms grid of half-seconds with no annotation of either layer within `margin`."""
    g = np.arange(int((total - t40.LONGEST) / GRID + 1e-9) + 1) * GRID
    for a, b in busy:
        g = g[~((a < g + t40.LONGEST + margin - 1e-9) & (b > g - margin + 1e-9))]
    return g


def matched(x, start, end, free):
    """The free half-second, cut to the pant's length, whose level is closest; (start, difference in dB)."""
    n = round(end * t40.RATE) - round(start * t40.RATE)
    if not len(free):
        return None, np.inf
    want = level(x[round(start * t40.RATE):round(start * t40.RATE) + n])
    gap = np.array([abs(level(x[round(g * t40.RATE):round(g * t40.RATE) + n]) - want) for g in free])
    k = int(gap.argmin())
    return float(free[k]), float(gap[k])


def sessions(root):
    """(dog, is first session, date, microphone, 16 kHz audio, pants, human, busy) for dogs with two or more sessions."""
    import soundfile as sf
    from scipy.signal import resample_poly
    with open(root / "05", encoding="utf-8-sig", newline="") as stream:
        by_dog = {}
        for r in csv.DictReader(stream, delimiter=";"):
            by_dog.setdefault(r["ID_dog"], []).append(r)
    with zipfile.ZipFile(root / "03") as audio, zipfile.ZipFile(root / "04") as tables:
        wavs = {Path(p).stem: p for p in audio.namelist() if p.endswith(".wav") and not p.startswith("__MACOSX")}
        tabs = {(Path(p).parent.name, Path(p).name.split(".")[0]): p for p in tables.namelist()
                if not p.startswith("__MACOSX") and p.endswith((".Table", ".txt"))}
        for code in sorted((c for c, v in by_dog.items() if len(v) > 1), key=int):
            for k, r in enumerate(sorted(by_dog[code], key=lambda r: int(r["Session"]))):
                stem = Path(r["Audio_file"]).stem
                reviewed = t40.table(tables.read(tabs["SecondLayer", stem]))
                spans = [(float(q["tmin"]), float(q["tmax"])) for q in reviewed]
                busy = spans + [(float(q["Begin Time (s)"]), float(q["End Time (s)"]))
                                for q in t40.table(tables.read(tabs["FirstLayer", stem]))]
                with audio.open(wavs[stem]) as stream:
                    x, rate = sf.read(stream, always_2d=True)
                if rate != 48000:
                    raise ValueError("unexpected rate")
                yield (code, k == 0, r["Recording_date"], r["Microphone"], resample_poly(x.mean(1) * 32768, 1, 3),
                       [s for s, q in zip(spans, reviewed) if (q["tier"].strip(), q["text"].strip()) == ("calls", "Pant")],
                       [s for s, q in zip(spans, reviewed) if q["text"].strip() == "Human"], busy)


def events(root, margin=MARGIN):
    """One row per pant with a close match: dog, first, date, microphone, human overlap, dB gap, match key, three features."""
    rows, pants = [], 0
    for number, (code, first, date, mic, x, spans, human, busy) in enumerate(sessions(root)):
        total = len(x) / t40.RATE
        free = free_starts(busy, total, margin)
        cut = lambda s, e: x[round(s * t40.RATE):round(e * t40.RATE)]
        for s, e, g, n, h in t40.windows(spans, busy, human, total):
            pants += 1
            m, gap = matched(x, s, e, free)
            if gap <= CLOSE:
                size = round(e * t40.RATE) - round(s * t40.RATE)
                other = x[round(m * t40.RATE):round(m * t40.RATE) + size]
                rows.append((code, first, date, mic, h, gap, (number, m),
                             t40.summary(cut(s, e)), t40.summary(other), t40.summary(cut(g, g + n))))
    per = {}
    for r in rows:
        per.setdefault(r[0], [0, 0])[not r[1]] += 1
    dogs = [c for c in sorted(per, key=int) if min(per[c]) >= t40.MIN_EVENTS]
    return [r for r in rows if r[0] in dogs], dogs, pants


def counts(rows, dogs, pants):
    date = {r[0]: r[2] for r in rows}
    dates = [date[c] for c in dogs]
    return {"pants_with_two_sessions": pants, "matched_pants": len(rows), "dogs": len(dogs), "dates": len(set(dates)),
            "pairs": len(dogs) * (len(dogs) - 1) // 2,
            "same_date_pairs": sum(dates[i] == dates[j] for i in range(len(dogs)) for j in range(i)),
            "first_session": sum(r[1] for r in rows), "later": sum(not r[1] for r in rows),
            "distinct_matched_windows": len({r[6] for r in rows}), "median_gap_db": round(float(np.median([r[5] for r in rows])), 3)}


def compare(rows, dogs, control, draws=t40.DRAWS):
    """T-40's evaluation with `control` (8 loudness-matched, 9 T-40's own background) as the second arm."""
    info = {r[0]: (r[2], r[3]) for r in rows}
    mics = [info[c][1] for c in dogs]
    odd = [k for k, m in enumerate(mics) if mics.count(m) == 1]
    out = t40.evaluate({"vocal": np.array([r[7] for r in rows]), "background": np.array([r[control] for r in rows])},
                       np.array([dogs.index(r[0]) for r in rows]), np.array([r[1] for r in rows]),
                       np.array([r[4] for r in rows]), [info[c][0] for c in dogs], odd, draws)
    return {"dogs": out["dogs"], "pairs": out["pairs"], **{new: out["primary"][old] for old, new in
            (("vocal", "pant"), ("background", "control"), ("delta", "pant minus control"))},
            "same date": {k: out["pair_groups"]["same_date"][k] for k in ("pairs", "vocal", "background", "delta")}}


def without_each_date(rows, dogs, control):
    date = {r[0]: r[2] for r in rows}
    out = []
    for d in sorted(set(date.values())):
        keep = [c for c in dogs if date[c] != d]
        r = compare([r for r in rows if r[0] in keep], keep, control)
        out.append({"dogs_left": len(keep), "pant": r["pant"]["pairwise_accuracy"],
                    "pant minus control": r["pant minus control"]["pairwise_accuracy"], "ci95": r["pant minus control"]["ci95"]})
    return sorted(out, key=lambda v: v["pant minus control"])


def verdict(r):
    lo, hi = r["pant minus control"]["ci95"]
    if lo > 0 and r["pant minus control"]["p_one_sided"] <= 0.05:
        return "supported"
    return "contradicted" if hi < T40_LEAD else "inconclusive"


def score(root):
    t40.check(root)
    rows, dogs, pants = events(root)
    main = compare(rows, dogs, 8)
    wide, wide_dogs, wide_pants = events(root, 0.5)
    quiet = [r for r in rows if not r[4]]
    enough = [c for c in dogs if min(sum(r[0] == c and r[1] == f for r in quiet) for f in (True, False)) >= t40.MIN_EVENTS]
    return t40.tidy({"verdict": verdict(main), "counts": counts(rows, dogs, pants), "primary": main, "secondary": {
        "T-40's own background, same pants": compare(rows, dogs, 9),
        "without each date, loudness-matched": without_each_date(rows, dogs, 8),
        "without each date, T-40's background": without_each_date(rows, dogs, 9),
        "0.5 s from any annotation": {"counts": counts(wide, wide_dogs, wide_pants), **compare(wide, wide_dogs, 8)},
        "no human sound in the pant": compare([r for r in quiet if r[0] in enough], enough, 8)}})


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("root", type=Path)
    p.add_argument("step", choices=["inspect", "score"])
    p.add_argument("out", nargs="?")
    a = p.parse_args(argv)
    if a.step == "inspect":
        t40.check(a.root)
        print(json.dumps(t40.tidy({str(m): counts(*events(a.root, m)) for m in (MARGIN, 0.5)}), indent=1))
    elif a.out:
        Path(a.out).write_text(json.dumps(score(a.root), indent=1) + "\n")
    else:
        p.error("OUT.json is required to score")


if __name__ == "__main__":
    main()
