"""T-39: do dog play-sound types beat their own background on dogs from held-out dates?
Frozen plan: research/runs/2026-12-22-s02-sound-type-vs-background.md

    python -I experiments/s02_sound_type_background.py DATA_DIR

DATA_DIR holds the S02 files named in PINS (03 session audio, 04 annotations, 05 metadata),
kept outside Git. The printed JSON is aggregate only: dates and dogs are numbered by event
count and no file name, dog code, name or date appears. Uses 2 processes.
"""
import csv
import hashlib
import io
import json
import sys
import zipfile
from multiprocessing import Pool
from pathlib import Path

if not __package__:  # run as a file under -I: put the repository, not the data, on the path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import c01_handle_control as c01  # noqa: E402

np = c01.np
PINS = {"03": "339465a8754e5ad85356e1221a244135b54d7ada19acf5b7ba908c5aa4c61389",
        "04": "01ba1940480263c3ebf11c692e59e68cbfa63c7b0f5469a0e616e51b7067cdb5",
        "05": "20cab75f0109f846555cb395f4b485fba70c33d3c006b492fc3dbdea8888546e"}
CLASSES = ("Pant", "Growl", "Grunt", "Other")
SEED, RATE, WINDOW, GUARD, REACH, DRAWS, GUESSES = 20261221, 16000, 0.3, 0.05, 5.0, 10_000, 1000
CARDIOID = "Sennheiser ME64 cardioid microphone"


def background(onset, spans):
    """Start of the latest 0.3 s window clear of every span, ending >= GUARD before onset and
    starting no earlier than REACH before onset or the recording start; None if there is none."""
    end, low = onset - GUARD, max(0.0, onset - REACH)
    while end - WINDOW >= low - 1e-9:
        blocking = [s for s, e in spans if s < end and e > end - WINDOW]
        if not blocking:
            return end - WINDOW
        end = min(blocking)  # every window ending after this start overlaps that span
    return None


def events(text):
    """(class, onset, annotated length, background start, touches a human voice) per eligible event,
    and the count of every calls-tier label, from one reviewed (second-layer) table."""
    rows = list(csv.DictReader(io.StringIO(text), delimiter="\t"))
    spans, human, labels, out = [], [], {}, []
    for r in rows:
        start, end, label = float(r["tmin"]), float(r["tmax"]), r["text"].strip()
        if not 0 <= start < end:
            raise ValueError("malformed interval")
        if (label == "Human") != (r["tier"] == "noise") or r["tier"] not in ("calls", "noise"):
            raise ValueError("label on an unexpected tier")
        spans.append((start, end))
        if label == "Human":
            human.append((start, end))
    for r in rows:
        onset, end, label = float(r["tmin"]), float(r["tmax"]), r["text"].strip()
        if r["tier"] != "calls":
            continue
        labels[label] = labels.get(label, 0) + 1
        b = background(onset, spans) if label in CLASSES else None
        if b is not None:
            reach = max(end, onset + WINDOW)
            out.append((CLASSES.index(label), onset, end - onset, b,
                        any(s < reach and e > onset for s, e in human)))
    return out, labels


def audio(raw):
    """Channels averaged, on the 16-bit integer scale C01's features expect, resampled to 16 kHz."""
    from scipy.io import wavfile
    from scipy.signal import resample_poly
    rate, x = wavfile.read(io.BytesIO(raw))
    if rate != 48000:
        raise ValueError("expected 48 kHz session audio")
    scale = 32768.0 if x.dtype.kind == "f" else 2.0 ** (16 - 8 * x.dtype.itemsize)
    return resample_poly(x.reshape(len(x), -1).astype(float).mean(1) * scale, 1, 3)


def features(job):
    """Vocal and background summaries of one session's events; None where the vocal window ends
    after the recording."""
    archive, member, found = job
    with zipfile.ZipFile(archive) as z:
        x = audio(z.read(member))
    cut = lambda t: x[round(t * RATE):round(t * RATE) + round(WINDOW * RATE)]  # noqa: E731
    return [(c01.summary(cut(onset)), c01.summary(cut(b)))
            if round(onset * RATE) + round(WINDOW * RATE) <= len(x) else None
            for _, onset, _, b, _ in found]


def load(folder):
    """Check the pinned files; return one record per session with its eligible events."""
    for name, digest in PINS.items():
        h = hashlib.sha256()
        with open(folder / name, "rb") as stream:
            for block in iter(lambda: stream.read(1 << 20), b""):
                h.update(block)
        if h.hexdigest() != digest:
            raise ValueError(f"file {name} is not the pinned S02 release")
    meta = list(csv.DictReader(io.StringIO((folder / "05").read_text("utf-8-sig")), delimiter=";"))
    with zipfile.ZipFile(folder / "04") as z:
        tables = {Path(n).name.split(".")[0]: z.read(n).decode("utf-8-sig") for n in z.namelist()
                  if "/SecondLayer/" in n and n.endswith(".Table") and "__MACOSX" not in n}
    with zipfile.ZipFile(folder / "03") as z:
        wavs = {Path(n).stem: n for n in z.namelist() if n.endswith(".wav") and "__MACOSX" not in n}
    stems = {Path(m["Audio_file"]).stem for m in meta}
    if len(meta) != 30 or stems != set(tables) or stems != set(wavs):
        raise ValueError("metadata, annotations and audio do not match")
    days = {}
    for m in meta:
        days.setdefault(m["ID_dog"], set()).add(m["Recording_date"])
    if any(len(d) != 1 for d in days.values()):
        raise ValueError("a dog was recorded on more than one date")
    sessions = []
    for m in meta:
        stem = Path(m["Audio_file"]).stem
        found, labels = events(tables[stem])
        sessions.append({"member": wavs[stem], "date": m["Recording_date"], "dog": m["ID_dog"],
                         "cardioid": m["Microphone"] == CARDIOID, "events": found, "labels": labels})
    return sessions


def rank(keys):
    """Number groups 0, 1, ... by descending event count, so no source identifier is kept."""
    keys = list(keys)
    order = sorted(set(keys), key=lambda k: (-keys.count(k), keys.index(k)))
    return np.array([order.index(k) for k in keys])


def interval(values):
    return [round(float(v), 4) for v in np.percentile(values, [2.5, 97.5])]


def table(y, guess, group, groups):
    t = np.zeros((groups, len(CLASSES), len(CLASSES)), int)
    np.add.at(t, (group, y, guess), 1)
    return t


def prior(y, group, groups, rng):
    """Mean pooled macro-F1 of guessing in proportion to the training folds' labels."""
    share = np.empty((len(y), len(CLASSES)))
    for g in range(groups):
        count = np.bincount(y[group != g], minlength=len(CLASSES))
        share[group == g] = count / count.sum()
    edges = share.cumsum(1)[:, :-1]
    return float(np.mean([c01.macro_f1(table(y, (rng.random((len(y), 1)) > edges).sum(1), group,
                                             groups).sum(0)) for _ in range(GUESSES)]))


def detail(t):
    t = t.sum(0)
    total = t.sum(0) + t.sum(1)
    return {"accuracy": round(float(np.trace(t) / t.sum()), 4),
            "per_class_f1": {c: round(float(2 * t[i, i] / max(total[i], 1)), 4)
                             for i, c in enumerate(CLASSES)},
            "confusion_actual_rows_predicted_columns": t.tolist()}


def compare(arms, y, date, base="background"):
    """Leave one date out per arm; one date bootstrap shared by every arm; differences against base."""
    _, group = np.unique(date, return_inverse=True)
    groups = int(group.max()) + 1
    guesses = {a: c01.held_out(x, y, group) for a, x in arms.items()}
    tables = {a: table(y, g, group, groups) for a, g in guesses.items()}
    draw = np.random.default_rng(SEED).integers(0, groups, (DRAWS, groups))
    boot = {a: c01.macro_f1(t[draw].sum(1)) for a, t in tables.items()}
    point = {a: float(c01.macro_f1(t.sum(0))) for a, t in tables.items()}
    out = {"events": len(y), "dates": groups,
           "support": dict(zip(CLASSES, np.bincount(y, minlength=len(CLASSES)).tolist())),
           "label_prior_macro_f1": round(prior(y, group, groups, np.random.default_rng(SEED)), 4)}
    for a in arms:
        out[a] = {"macro_f1": round(point[a], 4), "ci95": interval(boot[a]), **detail(tables[a])}
        if a != base:
            out[f"{a}_minus_{base}"] = {"delta": round(point[a] - point[base], 4),
                                        "ci95": interval(boot[a] - boot[base])}
    return out, guesses


def verdict(vocal_ci, delta_ci, prior_f1):
    if delta_ci[0] > 0 and vocal_ci[0] > prior_f1:
        return "supported within scope"
    return "contradicted" if delta_ci[1] < 0 else "inconclusive"


def analyse(y, date, dog, length, human, cardioid, vocal, back):
    arms = {"vocal": vocal, "background": back}
    primary, guesses = compare(arms, y, date)
    rest = lambda keep: compare({a: x[keep] for a, x in arms.items()}, y[keep], date[keep])[0]  # noqa: E731
    dogs = rank(dog)
    right = {a: g == y for a, g in guesses.items()}
    per_dog = [{"dog": f"D{d + 1:02d}", "events": int((dogs == d).sum()),
                "vocal_correct": int(right["vocal"][dogs == d].sum()),
                "background_correct": int(right["background"][dogs == d].sum())}
               for d in range(dogs.max() + 1)]
    return {
        "verdict": verdict(primary["vocal"]["ci95"], primary["vocal_minus_background"]["ci95"],
                           primary["label_prior_macro_f1"]),
        "background_above_prior": bool(primary["background"]["ci95"][0] > primary["label_prior_macro_f1"]),
        "primary": primary,
        "duration_only": compare({"vocal": vocal, "duration": np.log(length)[:, None]}, y, date,
                                 base="duration")[0],
        "without_human_overlap": rest(~human),
        "shotgun_only": rest(~cardioid),
        "per_dog": per_dog,
        "dogs_vocal_more_correct": sum(d["vocal_correct"] > d["background_correct"] for d in per_dog),
        "dogs_background_more_correct": sum(d["vocal_correct"] < d["background_correct"] for d in per_dog),
        "shorter_than_window": dict(zip(CLASSES, np.bincount(y[length < WINDOW], minlength=len(CLASSES)).tolist())),
    }


def run(folder):
    sessions = load(folder)
    with Pool(2) as pool:
        measured = pool.map(features, [(folder / "03", s["member"], s["events"]) for s in sessions], 1)
    rows = [(e, s, m) for s, ms in zip(sessions, measured) for e, m in zip(s["events"], ms)]
    kept = [(e, s, m) for e, s, m in rows if m is not None]
    y = np.array([e[0] for e, _, _ in kept])
    labels = {}
    for s in sessions:
        for k, v in s["labels"].items():
            labels[k] = labels.get(k, 0) + v
    result = analyse(
        y, rank(s["date"] for _, s, _ in kept), np.array([s["dog"] for _, s, _ in kept]),
        np.array([e[2] for e, _, _ in kept]), np.array([e[4] for e, _, _ in kept]),
        np.array([s["cardioid"] for _, s, _ in kept]),
        np.array([m[0] for _, _, m in kept]), np.array([m[1] for _, _, m in kept]))
    return {"sessions": len(sessions), "dogs": len({s["dog"] for s in sessions}),
            "calls_tier_labels": dict(sorted(labels.items())),
            "eligible_with_clean_background": len(rows),
            "dropped_vocal_window_past_recording_end": len(rows) - len(kept),
            "cardioid_sessions": sum(s["cardioid"] for s in sessions), **result}


if __name__ == "__main__":
    if np is None:
        sys.exit("error: install experiments/c01_requirements.txt first")
    print(json.dumps(run(Path(sys.argv[1])), indent=1))
