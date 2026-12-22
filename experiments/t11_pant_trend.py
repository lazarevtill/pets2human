"""T-11: within a play session, does a dog's pant time rise more than its voiced sounds?

Usage: python -m experiments.t11_pant_trend DIR
DIR holds files 04 (annotations zip) and 05 (metadata csv) of Zenodo 23806945. No sound is read.
Frozen plan: research/runs/2026-12-22-t11-pant-trend-session.md. The printed JSON holds
aggregates only: no file names, dog codes, dates or per-session rows.
"""

import csv
import hashlib
import io
import json
import random
import sys
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from experiments import b01_human_response as b01

SEED = 20261221
SKIP, BLOCK, STOPPED = 60.0, 30.0, 60.0  # s: dropped start, block length, early stop of labels
VOICED = {"Growl", "Grunt", "Bark/yelp", "Moan", "Whine"}
MEASURES = ("pant", "voiced", "human")
DRAWS, MIN_DOGS = 100_000, 8


def session_end(duration, last):
    """The annotator stopped at the last label if it ends more than STOPPED s before the recording."""
    return (last, True) if last < duration - STOPPED else (duration, False)


def load(root, layer="second"):
    """Per session: date, dog, analysed end, whether it was cut, and (start, end, label) events."""
    for name, digest in b01.MD5.items():
        if hashlib.md5((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"file {name} is not the pinned release")
    folder, suffix = {"second": ("SecondLayer", ".Table"), "first": ("FirstLayer", ".txt")}[layer]
    sessions = []
    with ZipFile(root / "04") as tables:
        paths = {Path(p).name.split(".")[0]: p for p in tables.namelist()
                 if f"/{folder}/" in p and p.endswith(suffix) and not p.startswith("__MACOSX")}
        meta = list(csv.DictReader(io.StringIO((root / "05").read_text("utf-8-sig")), delimiter=";"))
        if {Path(m["Audio_file"]).stem for m in meta} != set(paths) or len(meta) != 30:
            raise ValueError("metadata and annotation tables do not match")
        for m in meta:
            duration, events = float(m["Total_duration-s"]), []
            text = tables.read(paths[Path(m["Audio_file"]).stem]).decode("utf-8-sig")
            for row in csv.DictReader(io.StringIO(text), delimiter="\t"):
                if layer == "second":
                    label, start, end = row["text"].strip(), row["tmin"], row["tmax"]
                    if (label == "Human") != (row["tier"] == "noise"):
                        raise ValueError("label on an unexpected tier")
                else:
                    label = b01.LETTERS[(row["Annotation"] or "").strip()]
                    start, end = row["Begin Time (s)"], row["End Time (s)"]
                start, end = float(start), float(end)
                if not 0 <= start < end or start >= duration + 0.1:
                    raise ValueError("annotation outside its session")
                events.append((start, end, label))
            end, cut = session_end(duration, max(e for _, e, _ in events))
            sessions.append({"day": m["Recording_date"], "dog": m["ID_dog"], "end": end, "cut": cut,
                             "events": events})
    return sessions


def union(intervals):
    out = []
    for s, e in sorted(intervals):
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return out


def covered(intervals, a, b):
    return sum(max(0.0, min(e, b) - max(s, a)) for s, e in intervals)


def blocks(events, end, block=BLOCK):
    """(pant occupancy, voiced onsets per second, human share) per block from SKIP to end.

    Full blocks, plus a final partial block of at least half a block.
    """
    edges, a = [], SKIP
    while a + block <= end:
        edges.append((a, a + block))
        a += block
    if end - a >= block / 2:
        edges.append((a, end))
    pant = union((s, e) for s, e, k in events if k == "Pant")
    human = union((s, e) for s, e, k in events if k == "Human")
    onsets = [s for s, _, k in events if k in VOICED]
    return [(covered(pant, a, b) / (b - a), sum(a <= s < b for s in onsets) / (b - a),
             covered(human, a, b) / (b - a)) for a, b in edges]


def tau_b(y):
    """Kendall tau-b of y against 1, 2, ...; 0 when y is constant (no trend)."""
    y = np.asarray(y, float)
    signs = np.sign(y[None, :] - y[:, None])[np.triu_indices(len(y), 1)]
    tied = int((signs == 0).sum())
    return 0.0 if tied == signs.size else float(signs.sum() / np.sqrt(signs.size * (signs.size - tied)))


def per_dog(sessions, block=BLOCK):
    """Per (date, dog): mean tau of each measure over its sessions with 3+ blocks; and counts."""
    taus, counts = defaultdict(list), defaultdict(int)
    for s in sessions:
        rows = blocks(s["events"], s["end"], block)
        if len(rows) < 3:
            counts["sessions_dropped_under_3_blocks"] += 1
            continue
        counts["sessions"] += 1
        counts["blocks"] += len(rows)
        columns = list(zip(*rows))
        for name, column in zip(MEASURES, columns):
            counts[f"constant_{name}_sessions"] += len(set(column)) == 1
        taus[s["day"], s["dog"]].append([tau_b(c) for c in columns])
    return {key: np.mean(v, axis=0) for key, v in taus.items()}, dict(counts)


def sign_flip(values, draws=DRAWS):
    """Two-sided sign-flip p over dogs: exact up to 16 dogs, else `draws` random patterns."""
    v = np.asarray(values, float)
    n, observed = len(v), abs(v.mean()) - 1e-12
    if n <= 16:
        signs = 1 - 2 * ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1)
        return float(np.mean(np.abs(signs @ v) / n >= observed))
    signs = np.random.default_rng(SEED).choice([-1.0, 1.0], size=(draws, n))
    return float((1 + np.sum(np.abs(signs @ v) / n >= observed)) / (1 + draws))


def summary(values):
    """Dog mean, sign-flip p and the 95% date-resample interval of {(date, dog): value}."""
    return {"dogs": len(values), "dates": len({day for day, _ in values}),
            "mean": b01.mean(values.values()), "interval": b01.interval(values),
            "p": sign_flip(list(values.values())),
            "dogs_above_0": sum(v > 0 for v in values.values()),
            "dogs_below_0": sum(v < 0 for v in values.values())}


def analyse(sessions, block=BLOCK):
    dogs, counts = per_dog(sessions, block)
    counts["sessions_cut_at_last_label"] = sum(s["cut"] for s in sessions)
    if len(dogs) < MIN_DOGS:
        return {"counts": counts, "stopped": f"fewer than {MIN_DOGS} dogs"}
    out = {name: summary({k: float(v[i]) for k, v in dogs.items()}) for i, name in enumerate(MEASURES)}
    out["difference"] = summary({k: float(v[0] - v[1]) for k, v in dogs.items()})
    return {"counts": counts, **out}


def verdict(result):
    pant, diff, human = result["pant"], result["difference"], result["human"]
    if pant["interval"][0] > 0 and diff["interval"][0] > 0 and diff["p"] <= 0.05:
        call = "supported within scope"
    elif pant["interval"][0] <= 0 or diff["interval"][1] <= 0:
        call = "contradicted at this scale"
    else:
        call = "inconclusive"
    rival = np.sign(human["mean"]) == np.sign(pant["mean"]) != 0
    excludes = human["interval"][0] > 0 or human["interval"][1] < 0
    return {"verdict": call, "human_trend_live_rival": bool(rival),
            "human_interval_excludes_0": bool(excludes)}


def reserved(sessions):
    """Sessions on the seven dates that earlier S02 runs reserved."""
    days = sorted({s["day"] for s in sessions})
    random.Random(SEED).shuffle(days)
    return [s for s in sessions if s["day"] in days[4:]]


def main(root):
    second = load(root)
    result = analyse(second)
    report = {"decision": verdict(result) if "stopped" not in result else result["stopped"],
              "main_reviewed_layer_30s": result,
              "sensitivity_first_layer_30s": analyse(load(root, "first")),
              "sensitivity_reviewed_layer_20s": analyse(second, 20.0),
              "reserved_dates_only_30s": analyse(reserved(second))}
    print(json.dumps(json.loads(json.dumps(report), parse_float=lambda x: round(float(x), 4)), indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
