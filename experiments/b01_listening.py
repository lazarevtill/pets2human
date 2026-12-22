"""Prepare and score the blinded B01 listening check. Nobody may listen before the conditions in
research/runs/2026-12-21-b01-listening-plan.md are met, and pieces made for a technical check are deleted unheard.
That record defines every rule used here.

    python -m experiments.b01_listening places DIR                    count test voices and pieces; reads labels only
    python -m experiments.b01_listening pieces DIR OUT [practice1|practice2]     data steward: write the sound pieces
    python -m experiments.b01_listening score DIR OUT A.csv B.csv      analyst: once, after both listeners finished

DIR holds files 03 (recordings, only for pieces), 04 and 05 of Zenodo 23806945. OUT must lie outside this repository.
OUT/A and OUT/B go to the listeners. OUT/key.csv must not. A mark file has the columns piece, start, end, sure
(yes or no), in seconds from the start of the piece. A piece without a voice gets one row with only its number.
"""

import csv
import hashlib
import io
import json
import os
import random
import shutil
import sys
import tempfile
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

from experiments import b01_human_response as b01
from experiments import b01_listening_power as power

SHA_03 = "339465a8754e5ad85356e1221a244135b54d7ada19acf5b7ba908c5aa4c61389"
SEED = 20261221
CORE, MARGIN = 200, 20  # 100 ms steps: 20 s that count, 2 s to hear on each side
VOICES, REPEATS, PRACTICE = 48, 24, 20
SHORTEST, LONGEST = 3, 15  # steps; length of a test voice
AGREE = .7
MIN_PAIRS = 24
FIELDS = "listener number kind session first core_start core_end voice_start voice_end place level_db frames rate piece_id pair_id".split()


def load(root, practice=False):
    """Reserved (or practice) sessions with both label layers, cut after the last reviewed label."""
    rows = list(csv.DictReader(io.StringIO((root / "05").read_text("utf-8-sig")), delimiter=";"))
    out = []
    for row, second, first, end in zip(rows, b01.load(root), b01.load(root, "first"), power.last_labels(root), strict=True):
        out.append({**second, "stem": Path(row["Audio_file"]).stem, "n": min(second["n"], end),
                    "any_human": second["human"] | first["human"], "any_dog": second["dog_bits"] | first["dog_bits"]})
    days = sorted({s["day"] for s in out})
    random.Random(SEED).shuffle(days)
    return [s for s in out if (s["day"] in days[:4]) == practice]


def runs(bits):
    """Stretches of set bits as (first step, step after the last)."""
    while bits:
        start = (bits & -bits).bit_length() - 1
        rest = bits >> start
        length = (~rest & rest + 1).bit_length() - 1
        yield start, start + length
        bits ^= (1 << length) - 1 << start


def fits(bits, length):
    """Steps at which `length` set steps in a row begin, all within one core."""
    out = bits
    for j in range(1, length):
        out &= bits >> j
    return [k for start, end in runs(out) for k in range(start, end) if k // CORE == (k + length - 1) // CORE]


def added_voices(sessions, rng):
    """Up to VOICES copied voices, taken from the dogs in turn. Each is placed twice in its own recording."""
    waiting = defaultdict(list)
    for i, s in enumerate(sessions):
        whole = (1 << s["n"]) - 1
        calm = whole & ~b01.around(s["any_human"], -5, 5)
        places = {"dog": s["dog_bits"] & calm, "quiet": calm & ~power.closed(s["dog_bits"]) & ~s["any_dog"]}
        clear = ~b01.around(s["any_dog"], -1, 1)
        for start, end in runs(s["human"] & whole):
            length = end - start
            if SHORTEST <= length <= LONGEST and not (1 << end) - (1 << start) & ~clear:
                options = {name: fits(bits, length) for name, bits in places.items()}
                if all(options.values()):
                    waiting[s["dog"]].append((i, start, end, options))
    for voices in waiting.values():
        rng.shuffle(voices)
    out = []
    while len(out) < 2 * VOICES and any(waiting.values()):
        for dog in rng.sample(sorted(waiting), len(waiting)):
            if waiting[dog] and len(out) < 2 * VOICES:
                i, start, end, options = waiting[dog].pop()
                out += [{"pair_id": len(out) // 2 + 1, "session": i, "voice": (start, end), "at": rng.choice(options[place]), "place": place,
                         "level_db": -6 * (len(out) // 2 % 2)} for place in ("dog", "quiet")]
    return out


def layout(sessions, practice=0):
    """Every piece once, unnumbered: main pieces, altered copies and unaltered repeats."""
    rng = random.Random(SEED + practice)
    main = [{"kind": "main", "session": i, "core": (k, min(k + CORE, s["n"]))}
            for i, s in enumerate(sessions) for k in range(0, s["n"], CORE)]
    if practice:
        # The second round must not reuse pieces of the first.
        random.Random(SEED).shuffle(main)
        return main[PRACTICE * (practice - 1):PRACTICE * practice]
    added = []
    for v in added_voices(sessions, rng):
        k = v["at"] // CORE * CORE
        added.append({"kind": "added", "core": (k, min(k + CORE, sessions[v["session"]]["n"])), **v})
    return main + added + [{**p, "kind": "repeat"} for p in rng.sample(main, min(REPEATS, len(main)))]


def piece_numbers(size, practice):
    return {name: random.Random(f"{SEED}{name}{practice}").sample(range(1, size + 1), size) for name in "AB"}


def planned_row(p, stem, piece_id):
    """All private key fields known from labels alone, before rendering audio or reading marks."""
    start, end = p["core"]
    voice = p.get("at", "")
    return {"kind": p["kind"], "session": stem, "first": max(0, start - MARGIN),
            "core_start": start, "core_end": end, "voice_start": voice,
            "voice_end": voice + p["voice"][1] - p["voice"][0] if p["kind"] == "added" else "",
            "place": p.get("place", ""), "level_db": p.get("level_db", ""),
            "piece_id": piece_id, "pair_id": p.get("pair_id", "")}


def matches_plan(keys, sessions, practice):
    """Check both complete assignments, including copies that could later be excluded."""
    pieces = layout(sessions, practice)
    if any(len(keys[name]) != len(pieces) for name in "AB"):
        return False
    numbers = piece_numbers(len(pieces), practice)
    for i, piece in enumerate(pieces):
        expected = planned_row(piece, sessions[piece["session"]]["stem"], i + 1)
        for name in "AB":
            row = keys[name].get(numbers[name][i])
            if row is None or any(row[k] != v for k, v in expected.items()):
                return False
    return True


def recording(archive, stem):
    """Samples by channel as floats, by one factor for the whole session: its loudest sample is at 0.45 of full scale.
    A voice from the same session added on top then stays below 0.9, so no piece clips and clipping marks no altered piece."""
    import numpy as np
    from scipy.io import wavfile
    name, = [n for n in archive.namelist() if n.endswith(f"/{stem}.wav") and "__MACOSX" not in n]
    rate, x = wavfile.read(io.BytesIO(archive.read(name)))
    x = x.astype(np.float32).reshape(len(x), -1)
    x -= x.mean(0)
    return rate, x * .45 / np.abs(x).max()


def render(rate, x, piece):
    """Samples of one piece, and the step at which it starts."""
    import numpy as np
    first = max(0, piece["core"][0] - MARGIN)
    at = lambda step: round(step * rate / 10)
    out = x[at(first):at(piece["core"][1] + MARGIN)].copy()
    if piece["kind"] == "added":
        start, end = piece["voice"]
        voice = x[at(start):at(end)]
        edge = np.minimum(np.arange(len(voice)), np.arange(len(voice))[::-1]) / max(1, rate // 50)
        begin = at(piece["at"]) - at(first)
        out[begin:begin + len(voice)] += voice * np.minimum(1, edge)[:, None] * 10 ** (piece["level_db"] / 20)
    return (np.clip(out, -1, 1) * 32767).astype(np.int16), first


def write_pieces(root, out, practice=0):
    from scipy.io import wavfile
    if Path(__file__).resolve().parents[1] in (out.resolve(), *out.resolve().parents):
        raise ValueError("write the pieces outside the repository")
    if hashlib.sha256((root / "03").read_bytes()).hexdigest() != SHA_03:
        raise ValueError("file 03 is not the pinned release")
    sessions = load(root, bool(practice))
    pieces = layout(sessions, practice)
    numbers = piece_numbers(len(pieces), practice)
    for name in "AB":
        (out / name).mkdir(parents=True)  # stops if pieces were already written here
    rows = []
    with ZipFile(root / "03") as archive, tempfile.TemporaryDirectory(dir=out) as draft:
        for i, s in enumerate(sessions):
            mine = [k for k, p in enumerate(pieces) if p["session"] == i]
            rate, x = recording(archive, s["stem"]) if mine else (0, None)
            for k in mine:
                p = pieces[k]
                sound, _ = render(rate, x, p)
                row = planned_row(p, s["stem"], k + 1)
                for name in "AB":
                    wavfile.write(Path(draft) / f"{name}{numbers[name][k]:03}.wav", rate, sound)
                    rows.append({**row, "listener": name, "number": numbers[name][k], "frames": len(sound), "rate": rate})
        # Pieces were drafted session by session. Neither the order of saving nor a file time may show that.
        for path in sorted(Path(draft).iterdir()):
            final = out / path.name[0] / path.name[1:]
            shutil.copyfile(path, final)
            os.utime(final, (0, 0))
    with open(out / "key.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda r: (r["listener"], r["number"])))
    return count(pieces)


def count(pieces):
    """Totals only."""
    out = {kind: sum(p["kind"] == kind for p in pieces) for kind in ("main", "added", "repeat")}
    out["minutes_to_hear"] = round(sum(p["core"][1] - p["core"][0] + 2 * MARGIN for p in pieces) / 600)
    out["added_quieter"] = sum(p.get("level_db") == -6 for p in pieces)
    return out


def read_marks(path, key):
    """{piece number: [(start, end, sure)]} in session seconds. Every piece needs a row."""
    marks = {number: None for number in key}
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f, strict=True)
        if rows.fieldnames != ["piece", "start", "end", "sure"]:
            raise ValueError(f"{path.name}: expected piece,start,end,sure")
        for row in rows:
            if None in row or None in row.values():
                raise ValueError(f"{path.name}: expected four fields at line {rows.line_num}")
            number = int(row["piece"])
            if number not in marks:
                raise ValueError(f"{path.name}: unknown piece {number}")
            empty = not (row["start"] or row["end"] or row["sure"])
            if marks[number] is not None and (empty or not marks[number]):
                raise ValueError(f"{path.name}: empty row must stand alone for piece {number}")
            if marks[number] is None:
                marks[number] = []
            if empty:
                continue
            start, end = float(row["start"]), float(row["end"])
            # Use the exact rendered length, including the available margins on short end pieces.
            first = key[number]["first"] / 10
            duration = key[number]["frames"] / key[number]["rate"]
            if not 0 <= start < end <= duration or row["sure"] not in ("yes", "no"):
                raise ValueError(f"{path.name}: bad mark in piece {number}")
            marks[number].append((start + first, end + first, row["sure"] == "yes"))
    missing = [n for n, m in marks.items() if m is None]
    if missing:
        raise ValueError(f"{path.name}: no row for {len(missing)} pieces, such as {missing[0]}")
    return marks


def union(marks):
    out = []
    for start, end in sorted(marks):
        if out and start <= out[-1][1]:
            out[-1] = out[-1][0], max(end, out[-1][1])
        else:
            out.append((start, end))
    return out


def both(a, b):
    """Stretches of at least 0.1 s marked in both lists."""
    found = [(max(p[0], q[0]), min(p[1], q[1])) for p in union(a) for q in union(b)]
    return [(s, e) for s, e in found if e - s >= .1 - 1e-9]


def tally(sessions, voices, during, outside):
    """main_number of the voices, split by where they start; None if it cannot be calculated."""
    dates = {s["day"]: [0, 0, 0, 0] for s in sessions}
    paired = []
    for s in sessions:
        counts = [0, 0, 0, 0]
        for start, end in voices[s["stem"]]:
            step = int(round(start * 10, 6))
            if step >= s["n"]:
                continue
            place = 0 if during(s) >> step & 1 else 2 if outside(s) >> step & 1 else None
            if place is not None:
                near = b01.audible([(max(0, start - .2), end + .2)], s["n"])
                counts[place] += bool(near & s["human"])
                counts[place + 1] += 1
        for i, value in enumerate(counts):
            dates[s["day"]][i] += value
        if counts[1] and counts[3]:
            paired.append(counts[2] / counts[3] - counts[0] / counts[1])
    rows = list(dates.values())
    totals = [sum(column) for column in zip(*rows)]
    try:
        number = power.main_number(rows)
    except ZeroDivisionError:  # no voice in one of the places once a date is left out
        number = None
    return {"contained_during": totals[0], "voices_during": totals[1], "contained_outside": totals[2],
            "voices_outside": totals[3], "main_number": number and [round(x, 4) for x in number],
            "session_diagnostic": {"paired": len(paired), "omitted": len(sessions) - len(paired),
                                   "outside_minus_during": round(sum(paired) / len(paired), 4) if paired else None}}, number


def overlap(pairs):
    """Twice the shared time over the sum of both times, in 100 ms steps; None if nobody marked anything."""
    pairs = list(pairs)
    total = sum(a.bit_count() + b.bit_count() for a, b in pairs)
    return 2 * sum((a & b).bit_count() for a, b in pairs) / total if total else None


def read_key(path):
    """Match the two permutations by private piece ID, even for identical insertion times."""
    keys = {"A": {}, "B": {}}
    pieces = defaultdict(dict)
    with open(path, newline="") as f:
        rows = csv.DictReader(f)
        if rows.fieldnames != FIELDS:
            raise ValueError("expected a key with exact durations, piece IDs and donor-pair IDs")
        for row in rows:
            if None in row or None in row.values():
                raise ValueError("incomplete or oversized key row")
            for k in FIELDS:
                if k not in ("listener", "kind", "session", "place") and row[k]:
                    row[k] = int(row[k])
            name, number, piece = row["listener"], row["number"], row["piece_id"]
            if name not in keys or any(not row[k] or row[k] <= 0 for k in ("piece_id", "number", "frames", "rate")):
                raise ValueError("invalid listener, piece or duration")
            if number in keys[name] or name in pieces[piece]:
                raise ValueError("duplicate listener number or piece ID")
            pieces[piece][name] = number
            keys[name][number] = row
    if not pieces:
        raise ValueError("empty key")
    added, pairs = [], defaultdict(dict)
    for numbers in pieces.values():
        if set(numbers) != {"A", "B"}:
            raise ValueError("missing listener for piece")
        row, other = (keys[name][numbers[name]] for name in "AB")
        if any(row[k] != other[k] for k in FIELDS if k not in ("listener", "number")):
            raise ValueError("inconsistent piece metadata")
        pair, place = row["pair_id"], row["place"]
        if row["kind"] in ("main", "repeat"):
            if pair != "" or place:
                raise ValueError("unexpected donor on unaltered piece")
            continue
        if (row["kind"] != "added" or not pair or pair < 1 or place not in ("dog", "quiet")
                or place in pairs[pair] or row["level_db"] not in (0, -6)):
            raise ValueError("invalid donor placement")
        start, end = row["voice_start"], row["voice_end"]
        if (start == "" or end == "" or not row["core_start"] <= start < end <= row["core_end"]
                or not SHORTEST <= end - start <= LONGEST):
            raise ValueError("invalid donor time")
        pairs[pair][place] = (row["session"], row["level_db"], end - start)
        added.append((numbers, row))
    if any(len(pair) != 2 or pair["dog"] != pair["quiet"] for pair in pairs.values()):
        raise ValueError("incomplete or inconsistent donor pair")
    return keys, added


def heard_ratio(added, marks, original):
    """Compare the same eligible donors in both conditions. No quiet hits means H is undefined."""
    hits = {"dog": set(), "quiet": set()}
    triggers = {"dog": 0, "quiet": 0}
    donors, excluded = set(), set()
    for numbers, row in added:
        donor, place = row["pair_id"], row["place"]
        donors.add(donor)

        def touching(name, number):
            return [sure for start, end, sure in marks[name][number]
                    if start * 10 < row["voice_end"] and end * 10 > row["voice_start"]]

        if any(touching(name, original[name][row["session"], row["core_start"]]) for name in "AB"):
            triggers[place] += 1  # even an unsure mark on the original excludes both placements
            excluded.add(donor)
        elif all(any(touching(name, numbers[name])) for name in "AB"):
            hits[place].add(donor)
    total = len(donors - excluded)
    dog, quiet = (len(hits[place] - excluded) for place in ("dog", "quiet"))
    return {"heard_in_dog_sounds": dog, "of": total, "heard_in_quiet": quiet, "of_quiet": total,
            "excluded_by_condition": triggers, "excluded_pairs": len(excluded), "complete_pairs": total,
            "ratio": min(1, dog / quiet) if quiet else None}


def b01_again(sessions):
    """B01's calculation, unchanged; None if too few of its cues are left."""
    try:
        return b01.estimate(sessions, draws=1000)[1]
    except ZeroDivisionError:
        return None


def score(root, out, files):
    keys, added = read_key(out / "key.csv")
    practice = not added
    sessions = load(root, practice)
    rounds = (1, 2) if practice else (0,)
    if not any(matches_plan(keys, sessions, round_) for round_ in rounds):
        raise ValueError("key does not match the complete planned assignment")
    marks = {name: read_marks(path, keys[name]) for name, path in files.items()}

    def timeline(name, keep):
        """Marks per session from the main pieces that start in the 20 s that count."""
        lines = defaultdict(list)
        for number, row in keys[name].items():
            if row["kind"] == "main":
                lines[row["session"]] += [(a, b) for a, b, sure in marks[name][number]
                                          if keep(sure) and row["core_start"] <= round(a * 10, 6) < row["core_end"]]
        return lines

    certain, all_marks = ({name: timeline(name, keep) for name in "AB"} for keep in (bool, lambda sure: True))
    closed = lambda s: power.closed(s["dog_bits"])
    outside = lambda s: (1 << s["n"]) - 1 & ~closed(s)
    bits = lambda name, s: b01.audible(union(certain[name][s["stem"]]), s["n"])
    agreement = {place: overlap((bits("A", s) & where(s), bits("B", s) & where(s)) for s in sessions)
                 for place, where in (("during", closed), ("outside", outside))}
    passed = all(x is not None and x >= AGREE for x in agreement.values())
    report = {"marks_sha256": {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in files.items()},
              "agreement": agreement, "agreement_passed": passed}
    if practice:
        return report

    original = {name: {(r["session"], r["core_start"]): n for n, r in keys[name].items() if r["kind"] == "main"} for name in "AB"}
    heard = heard_ratio(added, marks, original)

    def voices(a, b, join=both):
        return {s["stem"]: join(a[s["stem"]], b[s["stem"]]) for s in sessions}
    agreed = voices(certain["A"], certain["B"])
    main, number = tally(sessions, agreed, closed, outside)
    pants, pants_number = tally(sessions, agreed, lambda s: power.closed(s["pant"]), outside)
    counts = power.shortfall([{**s, "dog_bits": closed(s)} for s in sessions])
    limit = power.limits(counts)[1]
    calibrated = heard["complete_pairs"] >= MIN_PAIRS and heard["ratio"] is not None
    report["calibration_passed"] = calibrated
    verdict = power.verdict(*number, heard["ratio"], limit) if passed and calibrated and number else "inconclusive"
    if verdict == "supported" and not (pants_number and pants_number[0] > 0):
        verdict = "inconclusive"
    either = lambda a, b: union(a + b)
    levels = {f"{level} dB": heard_ratio([x for x in added if x[1]["level_db"] == level], marks, original)
              for level in (0, -6)}
    again = {name: overlap((b01.audible([m[:2] for m in marks[name][n] if m[2]], 10 ** 5),
                            b01.audible([m[:2] for m in marks[name][original[name][r["session"], r["core_start"]]] if m[2]], 10 ** 5))
                           for n, r in keys[name].items() if r["kind"] == "repeat") for name in "AB"}
    unheard = [0, 0]
    for s in sessions:
        found = b01.around(bits("A", s) | bits("B", s), -2, 2)
        for start, end in runs(s["human"] & (1 << s["n"]) - 1):
            unheard[not closed(s) >> start & 1] += not (1 << end) - (1 << start) & found
    report |= {"verdict": verdict, "limit": round(limit, 4), "main": main, "added_voices": heard, "pants_only": pants,
               "cannot_change_the_verdict": {
                   "marked_by_either": tally(sessions, voices(certain["A"], certain["B"], either), closed, outside)[0],
                   "unsure_counted": tally(sessions, voices(all_marks["A"], all_marks["B"]), closed, outside)[0],
                   "listener_A": tally(sessions, voices(certain["A"], certain["A"]), closed, outside)[0],
                   "listener_B": tally(sessions, voices(certain["B"], certain["B"]), closed, outside)[0],
                   "gaps_not_closed": tally(sessions, agreed, lambda s: s["dog_bits"], lambda s: ~s["dog_bits"])[0],
                   "added_voices_by_level": levels, "agreement_with_own_repeats": again,
                   "published_voices_nobody_heard": {"during": unheard[0], "outside": unheard[1]}}}
    if passed:
        relabeled = [{**s, "human": b01.audible(agreed[s["stem"]], s["n"])} for s in sessions]
        report["b01_on_these_sessions"] = {"published_voices": b01_again(sessions), "listeners_voices": b01_again(relabeled)}
    return report


def main(command, root, *rest):
    root = Path(root)
    if command == "places":
        result = count(layout(load(root)))
    elif command == "pieces":
        practice = {"practice1": 1, "practice2": 2}[rest[1]] if len(rest) > 1 else 0
        result = write_pieces(root, Path(rest[0]), practice)
    elif command == "score":
        result = score(root, Path(rest[0]), {"A": Path(rest[1]), "B": Path(rest[2])})
    else:
        raise SystemExit(__doc__)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
