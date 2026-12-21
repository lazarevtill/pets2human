"""B01: is a human vocalization more likely just after a dog call than at matched moments?

Usage: python -m experiments.b01_human_response DIR
DIR holds files 04 (annotations zip) and 05 (metadata csv) of Zenodo 23806945.

Time is cut into 100 ms steps. A session is two integers used as bit sets: bit k is set
when the dog (or a human) is audible in step k. Definitions are in the run record,
research/runs/2026-12-21-b01-play-human-response.md.
"""

import csv
import hashlib
import io
import json
import math
import random
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from zipfile import ZipFile

MD5 = {"04": "d6905fd9a6db21afa96b91a3d58a311d", "05": "21081dc58e2d158512462b768ec0b2e7"}
SEED = 20261221
QUIET = 10  # steps of silence required from both parties before a moment
GAP = 2  # steps after the cue step in which a human start is too early to be a response
HORIZON = 20  # last step of the response window
LEAD = HORIZON + 1  # placebo moments: their whole window ends before the call starts
BLOCK = 300  # matched moments share the cue's 30 s block of the session
MIN_POOL = 10  # matched moments needed to keep a cue
MIN_CUES = 5  # cues needed for a dog to enter the equal-dog mean
AGES = [(11, 20), (21, 40), (41, 80), (81, 160)]  # steps since the last human sound
MARGIN = 0.05  # smallest gain of interest
VOCAL = {"Pant", "Growl", "Grunt", "Bark/yelp", "Moan", "Whine", "Cough/woof", "Other"}
LETTERS = {"A": "Growl", "B": "Whine", "C": "Bark/yelp", "D": "Moan", "E": "Pant",
           "F": "Cough/woof", "G": "Howl", "H": "Grunt", "I": "Other", "J": "Sneeze",
           "K": "Shake", "L": "Human", "": "Unlabelled"}


def audible(events, n):
    """Bit set of the steps touched by any (start, end) in seconds."""
    bits = 0
    for start, end in events:
        # Rounding first stops 1.1 * 10 = 11.000000000000002 from touching an extra step.
        first, last = int(round(start * 10, 6)), min(n, math.ceil(round(end * 10, 6)))
        bits |= (1 << max(last, first + 1)) - (1 << first)
    return bits & ((1 << n) - 1)


def around(bits, low, high):
    """Steps k that have a set bit anywhere in k+low..k+high."""
    out = 0
    for j in range(low, high + 1):
        out |= bits >> j if j >= 0 else bits << -j
    return out


@lru_cache(maxsize=None)
def layers(human, n, horizon):
    """Eligible steps split by time since the last human sound, and the outcome steps."""
    valid = (1 << max(QUIET, n - 2 * HORIZON)) - (1 << QUIET)  # same steps for every horizon
    eligible = valid & ~around(human, -QUIET, GAP)
    strata = []
    for low, high in AGES:
        strata.append(eligible & around(human, -high, -low))
        eligible &= ~strata[-1]
    # What remains: silent for more than 16 s, or no human sound in the session yet.
    before_first = (human & -human) - 1 if human else -1
    strata += [eligible & ~before_first, eligible & before_first]
    return strata, around(human, GAP + 1, horizon)


def matched(dog, strata, only=-1, lead=0, block=BLOCK):
    """Yield (cue step, bit set of matched no-call steps) for each usable cue."""
    quiet = ~around(dog, -QUIET, -1)
    calls = dog & quiet & only
    for stratum in strata:
        still = stratum & quiet & ~dog
        cues = (calls >> lead) & still if lead else calls & stratum
        while cues:
            k = (cues & -cues).bit_length() - 1
            cues &= cues - 1
            start = k - k % block
            pool = still & ((1 << start + block) - (1 << start)) & ~(1 << k)
            if pool.bit_count() >= MIN_POOL:
                yield k, pool


def run(sessions, calls=None, horizon=HORIZON, **options):
    """Per dog: [cues, answered cues, summed matched rate]. calls: "pant" or "other" cues."""
    dogs = defaultdict(lambda: [0, 0, 0.0])
    for s in sessions:
        strata, answered = layers(s["human"], s["n"], horizon)
        only = {None: -1, "pant": s["pant"], "other": ~s["pant"]}[calls]
        total = dogs[s["day"], s["dog"]]
        for k, pool in matched(s["dog_bits"], strata, only, **options):
            total[0] += 1
            total[1] += answered >> k & 1
            total[2] += (pool & answered).bit_count() / pool.bit_count()
    return {key: row for key, row in dogs.items() if row[0]}


def gains(dogs):
    return {key: (y - m) / c for key, (c, y, m) in dogs.items() if c >= MIN_CUES}


def mean(values):
    values = list(values)
    return sum(values) / len(values)


def slide(sessions, rng):
    """Move each dog track around its own session, which breaks the alignment."""
    out = []
    for s in sessions:
        n, r = s["n"], rng.randint(100, s["n"] - 100)
        turn = {key: (s[key] << r | s[key] >> (n - r)) & ((1 << n) - 1)
                for key in ("dog_bits", "pant")}
        out.append({**s, **turn})
    return out


def interval(values, draws=10_000):
    """Percentile interval over whole recording dates, all of a date's dogs together."""
    dates = defaultdict(list)
    for (day, _), value in sorted(values.items()):
        dates[day].append(value)
    dates, rng = list(dates.values()), random.Random(SEED)
    means = sorted(mean(v for date in rng.choices(dates, k=len(dates)) for v in date)
                   for _ in range(draws))
    return [means[int(draws * 0.025)], means[int(draws * 0.975) - 1]]


def describe(values):
    return {"dogs": len(values), "dates": len({day for day, _ in values}),
            "gain": mean(values.values()), "interval": interval(values)}


def estimate(sessions, draws=200, **options):
    """Gains per dog, less the mean gain of the same dog when its track is slid.

    A call hides the moments just after it from its own comparison pool, so the raw gain is
    above zero even without any response. Sliding measures that offset.
    """
    dogs, rng = run(sessions, **options), random.Random(SEED)
    raw = gains(dogs)
    slid = [run(slide(sessions, rng), **options) for _ in range(draws)]
    offset = {}
    for key in raw:
        cues, answered, expected = map(sum, zip(*(d[key] for d in slid if key in d)))
        offset[key] = (answered - expected) / cues
    values = {key: raw[key] - offset[key] for key in raw}
    null = [mean(gains(d).values()) for d in slid]
    return values, {
        "cues": sum(row[0] for row in dogs.values()), **describe(values),
        "answered_rate": mean(dogs[key][1] / dogs[key][0] for key in raw),
        "matched_rate": mean(dogs[key][2] / dogs[key][0] for key in raw),
        "offset_removed": mean(offset.values()),
        "p_one_sided": (1 + sum(x >= mean(raw.values()) for x in null)) / (1 + draws)}


def omit_largest(values, dogs):
    """Smallest gain left after dropping the dog, then the date, with most cues (all ties)."""
    out = {}
    for name, group in (("dog", lambda key: key), ("date", lambda key: key[0])):
        sizes = defaultdict(int)
        for key in values:
            sizes[group(key)] += dogs[key][0]
        out[name] = min(mean(v for key, v in values.items() if group(key) != g)
                        for g, size in sizes.items() if size == max(sizes.values()))
    return out


def contrast(values, before):
    """Gain at the call minus gain before it, per dog. Shared activity raises both."""
    return describe({key: values[key] - before[key] for key in values if key in before})


def verdict(primary, versus_before, omitted):
    lows = primary["interval"][0], versus_before["interval"][0], *omitted.values()
    if min(lows) > 0 and primary["p_one_sided"] < 0.025:
        return "supported within scope"
    return "contradicted" if primary["interval"][1] < MARGIN else "inconclusive"


def load(root, layer="second"):
    for name, digest in MD5.items():
        if hashlib.md5((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"file {name} is not the pinned release")
    folder, suffix = {"second": ("SecondLayer", ".Table"), "first": ("FirstLayer", ".txt")}[layer]
    sessions = []
    with ZipFile(root / "04") as tables:
        paths = {Path(p).name.split(".")[0]: p for p in tables.namelist()
                 if f"/{folder}/" in p and p.endswith(suffix) and not p.startswith("__MACOSX")}
        meta = list(csv.DictReader(io.StringIO((root / "05").read_text("utf-8-sig")),
                                   delimiter=";"))
        if {Path(m["Audio_file"]).stem for m in meta} != set(paths) or len(meta) != 30:
            raise ValueError("metadata and annotation tables do not match")
        for m in meta:
            n = int(round(float(m["Total_duration-s"]) * 10, 6))
            tracks = defaultdict(list)
            text = tables.read(paths[Path(m["Audio_file"]).stem]).decode("utf-8-sig")
            for row in csv.DictReader(io.StringIO(text), delimiter="\t"):
                if layer == "second":
                    label, start, end = row["text"].strip(), row["tmin"], row["tmax"]
                    if (label == "Human") != (row["tier"] == "noise"):
                        raise ValueError("label on an unexpected tier")
                else:
                    label = LETTERS[(row["Annotation"] or "").strip()]
                    start, end = row["Begin Time (s)"], row["End Time (s)"]
                start, end = float(start), float(end)
                if not 0 <= start < end or start * 10 >= n + 1:
                    raise ValueError("annotation outside its session")
                tracks[label].append((start, end))
            sessions.append({
                "day": m["Recording_date"], "dog": m["ID_dog"], "n": n,
                "human": audible(tracks["Human"], n), "pant": audible(tracks["Pant"], n),
                "dog_bits": audible([e for label in VOCAL for e in tracks[label]], n)})
    return sessions


def main(root):
    sessions = load(root)
    dogs = run(sessions)
    values, primary = estimate(sessions, draws=1000)
    before, placebo = estimate(sessions, draws=1000, lead=LEAD)
    versus_before, omitted = contrast(values, before), omit_largest(values, dogs)
    report = {
        "verdict": verdict(primary, versus_before, omitted),
        "primary": primary,
        "before_call_placebo": placebo,
        "call_minus_placebo": versus_before,
        "omit_largest": omitted,
        "sensitivity": {
            "window_to_1.1_s": estimate(sessions, horizon=10)[1],
            "window_to_4.1_s": estimate(sessions, horizon=40)[1],
            "blocks_of_60_s": estimate(sessions, block=600)[1],
            "pant_cues": estimate(sessions, calls="pant")[1],
            "other_call_cues": estimate(sessions, calls="other")[1],
            "first_annotation_layer": estimate(load(root, "first"))[1]},
        # No dog codes, dates or session rows: sorted by number of cues.
        "dogs": [{"cues": c, "answered": y, "expected_from_matched": m}
                 for c, y, m in sorted(dogs.values())]}
    print(json.dumps(json.loads(json.dumps(report), parse_float=lambda x: round(float(x), 4)),
                     indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
