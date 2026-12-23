"""D01: does #44's spectral frame detector find pants better on the collar than on the room microphone?

Run from the repository root with D01's inputs (files 03, 04, 05, 07) in INPUTS:

  python -m experiments.d01_collar_fresh fetch INPUTS M1DIR      # a new private folder; rerun resumes
  python -m experiments.d01_collar_learned inspect INPUTS M1DIR  # counts only, nothing fitted
  python -m experiments.d01_collar_learned score INPUTS M1DIR > result.json

`--keep DIR` saves each fold's probabilities in a private folder, so that a crash costs one fold only.
The plan is research/runs/2026-12-23-d01-collar-learned-detector.md. Output holds aggregates only.
Learned after scoring: the M1 files, called "collar" here, are a mix of the room microphones (PR #111).
"""

import argparse
import csv
import hashlib
import io
import json
import pickle
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score

from experiments import d01_collar_fresh as cf
from experiments import d01_collar_mic as cm
from experiments import d01_learned_frames as lf
from experiments.d01.inputs import FRAME, RATE, SEED, audit, decode, members
from experiments.d01.score import STEP, intervals
from experiments.pant_boundary_agreement import above_shift
from experiments.play_pant_rhythm import LETTER

EXPECTED = dict(dogs=17, dates=11, sessions=30)
MARGIN = 0.05
VOICED_AUC, VOICED_EVENTS = 0.70, 10
ROUNDS = 200


# ---------- inputs ----------

def read_collar(folder, dog):
    audio, rate = sf.read(folder / f"P-{dog:02d}-M1.wav", dtype="float32", always_2d=True)
    audio = np.ascontiguousarray(audio[:, 0])
    return audio if rate == RATE else resample_poly(audio, RATE, rate)


def first_pants(table):
    """Pants of the first annotation pass, in microseconds."""
    rows = csv.DictReader(io.StringIO(table.decode("utf-8-sig")), delimiter="\t")
    return [tuple(round(float(r[k]) * 1e6) for k in ("Begin Time (s)", "End Time (s)"))
            for r in rows if LETTER.get(r["Annotation"].strip()) == "Pant"]


def place(collar_env, room_env):
    """#81's onset alignment: lag, room frames [lo, hi) covered by both, share covered, accepted."""
    lag, _, ok = cm.align(collar_env, room_env)
    lo, hi = max(0, -lag), min(len(room_env), len(collar_env) - lag)
    cover = max(0, hi - lo) / len(room_env)
    return lag, lo, hi, cover, ok and cover >= cm.MIN_COVER


def logmel(samples, filters):
    return lf.features(lf.spectra(np.asarray(samples, dtype=np.float64)), filters)


def build(s, room, collar, collar_env, calls, voiced, first, filters):
    """One session: both microphones' features and every label, on the frames both cover."""
    env = cm.onset(cm.rms(room, FRAME))
    lag, lo, hi, cover, ok = place(collar_env, env)
    if not ok:
        raise ValueError("A session failed the alignment or coverage rule")
    times, start, stop = cm.midpoints(lo, hi), lo * STEP, hi * STEP
    pant = cm.inside(times, s.pants)
    near_human = cm.inside(times, [(a - cm.PAD, b + cm.PAD) for a, b in s.humans])
    return dict(
        dog=s.dog, day=s.day, env=env, cover=cover, linear=cf.placed_linear(collar, room),
        room=logmel(room[lo * FRAME:hi * FRAME], filters),
        collar=logmel(collar[(lo + lag) * FRAME:(hi + lag) * FRAME], filters),
        pants=s.pants, pant=pant, voiced=cm.inside(times, voiced), voiced_events=len(voiced),
        first=cm.inside(times, first),
        pant_or_quiet=pant | ~(cm.inside(times, calls) | near_human),
        annotated=times < max(b for _, b in calls),
        clipped=[(max(a, start) - start, min(b, stop) - start)
                 for a, b in s.pants if a < stop and b > start])


def misplaced(i, s, day, collar, collar_env, filters):
    """Session i's labels on the collar audio of another date's dog, at the best lag found there."""
    lag, lo, hi, cover, _ = place(collar_env, s["env"])
    if cover < cm.MIN_COVER:
        return None
    return dict(session=i, day=day, collar=logmel(collar[(lo + lag) * FRAME:(hi + lag) * FRAME], filters),
                pant=cm.inside(cm.midpoints(lo, hi), s["pants"]))


def prepare(inputs, m1dir):
    splits, report = audit(inputs)
    order = cf.ordered_dogs(cm.read_rows(inputs))
    by_dog = defaultdict(list)
    for s in (s for group in splits.values() for s in group):
        by_dog[s.dog].append(s)
    day_of = {dog: by_dog[dog][0].day for dog in order}
    filters, sessions, wrong = lf.mel_filters(), [], []
    with zipfile.ZipFile(inputs / "03") as audio, zipfile.ZipFile(inputs / "04") as tables:
        reviewed = members(tables, ".Table")
        first = {name.split(".")[0]: path for name, path in members(tables, ".txt").items()}
        for dog in order:
            collar = read_collar(m1dir, dog)
            collar_env = cm.onset(cm.rms(collar, FRAME))
            for s in sorted(by_dog[dog], key=lambda s: s.wav):
                stem = Path(s.wav).stem
                table = tables.read(reviewed[stem])
                sessions.append(build(s, decode(audio, s.wav), collar, collar_env, cf.dog_sounds(table),
                                      cf.dog_sounds(table, cf.VOICED), first_pants(tables.read(first[stem])),
                                      filters))
            print(f"dog {len({s['dog'] for s in sessions})}/{len(order)} read", file=sys.stderr)
    found = dict(dogs=len({s["dog"] for s in sessions}), dates=len({s["day"] for s in sessions}),
                 sessions=len(sessions))
    if found != EXPECTED:
        raise ValueError("Dogs, dates or sessions differ from the frozen plan")
    for dog, other in cf.wrong_dog(order, day_of).items():
        collar = read_collar(m1dir, other)
        collar_env = cm.onset(cm.rms(collar, FRAME))
        wrong += [misplaced(i, s, day_of[other], collar, collar_env, filters)
                  for i, s in enumerate(sessions) if s["dog"] == dog]
    wrong = [w for w in wrong if w]
    seen = {d for d in order[:cm.MAX_DOGS] if all(s["linear"] for s in sessions if s["dog"] == d)}
    if cf.SEEN != dict(dogs=len(seen), sessions=sum(s["dog"] in seen for s in sessions),
                       pants=sum(len(s["pants"]) for s in sessions if s["dog"] in seen)):
        raise ValueError("The dogs scored in PR #41 were not recovered")
    return sessions, wrong, dict(reserved=set(order[:cf.RESERVED]), fresh=set(order) - seen), report


def inspect(sessions, wrong):
    """Shapes, label balance and missing values. Nothing here relates a feature to a label."""
    def share(key):
        return float(np.concatenate([s[key] for s in sessions]).mean())

    def without(key):
        return sum(not 0 < s[key].sum() < len(s[key]) for s in sessions)

    return dict(
        dogs=len({s["dog"] for s in sessions}), dates=len({s["day"] for s in sessions}),
        sessions=len(sessions), frames=sum(len(s["pant"]) for s in sessions),
        features_per_microphone=sessions[0]["room"].shape[1], coverage_min=min(s["cover"] for s in sessions),
        non_finite_features=sum(int((~np.isfinite(s[m])).sum()) for s in sessions for m in ("room", "collar")),
        reviewed_pants=sum(len(s["pants"]) for s in sessions),
        voiced_events=sum(s["voiced_events"] for s in sessions),
        frame_shares={k: share(k) for k in ("pant", "voiced", "first", "pant_or_quiet", "annotated")},
        sessions_with_one_class={k: without(k) for k in ("pant", "voiced")},
        wrong_dog_sessions=len(wrong))


# ---------- detectors ----------

def centred(x):
    return x - x.mean(axis=0)


def boosted(train):
    y = np.concatenate([t["y"] for t in train])
    model = HistGradientBoostingClassifier(max_iter=ROUNDS, class_weight="balanced", early_stopping=False,
                                           random_state=SEED)
    model.fit(np.vstack([t["x"] for t in train]), y)
    return lambda rows: model.predict_proba(rows)[:, 1], {"training_frames": len(y)}


ARMS = {  # name: frame label, features of a session, model
    "pant_room": ("pant", lambda s: s["room"], lf.fit),
    "pant_collar": ("pant", lambda s: s["collar"], lf.fit),
    "centred_room": ("pant", lambda s: centred(s["room"]), lf.fit),
    "centred_collar": ("pant", lambda s: centred(s["collar"]), lf.fit),
    "voiced_room": ("voiced", lambda s: s["room"], lf.fit),
    "voiced_collar": ("voiced", lambda s: s["collar"], lf.fit),
    "pant_both": ("pant", lambda s: np.hstack([s["room"], s["collar"]]), lf.fit),
    "boosted_room": ("pant", lambda s: centred(s["room"]), boosted),
    "boosted_collar": ("pant", lambda s: centred(s["collar"]), boosted),
}


def held_out(rows, fit, remember=lambda fold, compute: compute()):
    """Probabilities for each row from a model trained on other dates only. Rows without y never train."""
    out, logs = [None] * len(rows), []
    days = sorted({r["day"] for r in rows})
    for fold, day in enumerate(days):
        tested = [i for i, r in enumerate(rows) if r["day"] == day]

        def compute():
            predict, log = fit([r for r in rows if r["day"] != day and r["y"] is not None])
            return [predict(rows[i]["x"]) for i in tested], log

        parts, log = remember(fold, compute)
        logs.append(log)
        for i, part in zip(tested, parts):
            out[i] = part
        print(f"  fold {fold + 1}/{len(days)}", file=sys.stderr)
    return out, {k: [min(log[k] for log in logs), max(log[k] for log in logs)] for k in logs[0]}


def saver(keep, name, key):
    """Read a finished fold back from the private folder, or compute and store it."""
    def remember(fold, compute):
        path = keep / f"{name}-{fold:02d}.pkl"
        if path.exists():
            saved_key, result = pickle.loads(path.read_bytes())
            if saved_key != key:
                raise ValueError("A saved fold comes from other data")
            return result
        result = compute()
        partial = path.with_suffix(".part")
        partial.write_bytes(pickle.dumps((key, result)))
        partial.replace(path)
        return result
    return remember


def probabilities(sessions, wrong, keep=None):
    """Per arm, one probability array per session; `pant_collar` continues with the misplaced ones."""
    key = hashlib.sha256()
    for s in sessions:
        for part in ("room", "collar", "pant", "voiced"):
            key.update(s[part])
    out, logs = {}, {}
    for name, (label, features, fit) in ARMS.items():
        print(f"arm {name}", file=sys.stderr)
        rows = [dict(day=s["day"], x=features(s), y=s[label]) for s in sessions]
        if name == "pant_collar":
            rows += [dict(day=w["day"], x=w["collar"], y=None) for w in wrong]
        options = dict(remember=saver(keep, name, key.hexdigest())) if keep else {}
        out[name], logs[name] = held_out(rows, fit, **options)
    return out, logs


# ---------- scores ----------

def auc(y, score, keep=slice(None)):
    """Within-session frame AUC, ties one half; NaN when the frames are all of one kind."""
    y, score = y[keep], score[keep]
    return float(roc_auc_score(y, score)) if 0 < y.sum() < len(y) else float("nan")


def by_dog(sessions, values):
    """Mean over each dog's defined sessions, in order of first appearance; NaN if it has none."""
    dogs = defaultdict(list)
    for s, value in zip(sessions, values):
        dogs[s["dog"]] += [value] if np.isfinite(value) else []
    return np.array([np.mean(v) if v else np.nan for v in dogs.values()])


def level(values, days):
    kept = np.isfinite(values)
    return dict(dogs=int(kept.sum()), **lf.date_summary(values[kept], days[kept]))


def contrast(value, base, days, names=("collar", "room")):
    """Both levels and the paired difference, on dogs that have both."""
    kept = np.isfinite(value) & np.isfinite(base)
    value, base, days = value[kept], base[kept], days[kept]
    diff = cm.paired(value, base, days)
    del diff["per_dog_sorted"]
    diff["dogs_higher"] = diff.pop("dogs_collar_higher")
    return dict(dogs=len(value), dates=len(set(days)), **{names[0]: lf.date_summary(value, days),
                names[1]: lf.date_summary(base, days)}, difference=diff)


def verdict(plain, centred_difference, control_passed):
    """The plan's table."""
    lo, hi = plain["ci95"]
    if control_passed and lo > 0 and plain["mean"] >= MARGIN:
        return "supported"
    if control_passed and hi < MARGIN and centred_difference["ci95"][1] < MARGIN:
        return "contradicted"
    return "inconclusive"


def pant_time(sessions, probability):
    """#44's score per dog: top fifth of the frames, shared pant time above shifted copies."""
    dogs = defaultdict(list)
    for s, p in zip(sessions, probability):
        dogs[s["dog"]].append({"reviewed": [(a, b, "Pant") for a, b in s["clipped"]],
                               "first": [(a, b, "Pant") for a, b in intervals(lf.top_fifth(p))],
                               "length": len(p) * STEP})
    return np.array([above_shift(group) for group in dogs.values()])


def summarize(sessions, wrong, cohorts, p):
    dogs = list(dict.fromkeys(s["dog"] for s in sessions))
    day_of = {s["dog"]: s["day"] for s in sessions}
    days = np.array([day_of[d] for d in dogs])

    def per_dog(arm, label="pant", keep=None):
        return by_dog(sessions, [auc(s[label], q, s[keep] if keep else slice(None))
                                 for s, q in zip(sessions, p[arm])])

    def microphones(arm, **options):
        return per_dog(f"{arm}_collar", **options), per_dog(f"{arm}_room", **options)

    plain, middle = microphones("pant"), microphones("centred")
    primary, centred_primary = contrast(*plain, days), contrast(*middle, days)

    events = np.array([sum(s["voiced_events"] for s in sessions if s["dog"] == d) for d in dogs])
    enough = events >= VOICED_EVENTS
    voiced = contrast(*(v[enough] for v in microphones("voiced", label="voiced")), days[enough])
    voiced["events"] = int(events[enough].sum())
    voiced["passed"] = passed = min(voiced[m]["mean"] for m in ("room", "collar")) >= VOICED_AUC

    def table(kept):
        """The frozen table on some of the dogs, with the full cohort's positive control."""
        d, dc = (contrast(*(v[kept] for v in pair), days[kept]) for pair in (plain, middle))
        return dict(d, centred_difference=dc["difference"],
                    table_would_say=verdict(d["difference"], dc["difference"], passed))

    left_out = [table(days != day) for day in sorted(set(days))]

    def spread(values):
        return [min(values), max(values)]

    room, boosted_collar, boosted_room = plain[1], *microphones("boosted")
    linear_room = float(room.mean())
    rolled = {m: level(by_dog(sessions, [auc(np.roll(s["pant"], len(s["pant"]) // 2), q)
                                         for s, q in zip(sessions, p[f"pant_{m}"])]), days)
              for m in ("room", "collar")}
    other = np.full(len(sessions), np.nan)
    for w, q in zip(wrong, p["pant_collar"][len(sessions):]):
        other[w["session"]] = auc(w["pant"], q)
    return dict(
        verdict=verdict(primary["difference"], centred_primary["difference"], passed),
        primary=primary, centred=centred_primary, voiced_control=voiced,
        controls=dict(shifted_labels=rolled,
                      wrong_dog_collar=dict(sessions=len(wrong), **level(by_dog(sessions, other), days))),
        secondary=dict(
            both_minus_room=contrast(per_dog("pant_both"), room, days, ("both", "room")),
            boosted=dict(contrast(boosted_collar, boosted_room, days),
                         room_minus_linear_room=float(boosted_room.mean()) - linear_room,
                         room_minus_centred_linear_room=float(boosted_room.mean() - middle[1].mean()),
                         linear_was_a_limit=bool(boosted_room.mean() - linear_room >= MARGIN)),
            first_annotation_pass=level(by_dog(sessions, [auc(s["pant"], s["first"].astype(float))
                                                          for s in sessions]), days),
            top_fifth_pant_time=contrast(pant_time(sessions, p["pant_collar"]),
                                         pant_time(sessions, p["pant_room"]), days),
            cohorts=dict(
                **{name: table(np.isin(dogs, list(chosen))) for name, chosen in cohorts.items()},
                one_date_out=dict(mean=spread([t["difference"]["mean"] for t in left_out]),
                                  lower=spread([t["difference"]["ci95"][0] for t in left_out]),
                                  upper=spread([t["difference"]["ci95"][1] for t in left_out]),
                                  table_would_say=dict(Counter(t["table_would_say"] for t in left_out)))),
            pant_against_quiet=contrast(*microphones("pant", keep="pant_or_quiet"), days),
            before_annotation_end=contrast(*microphones("pant", keep="annotated"), days)))


def score(inputs, m1dir, keep=None):
    sessions, wrong, cohorts, report = prepare(inputs, m1dir)
    p, logs = probabilities(sessions, wrong, keep)
    return dict(admission=report, data=inspect(sessions, wrong), **summarize(sessions, wrong, cohorts, p),
                fits_min_max_over_folds=logs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("inspect", "score"))
    parser.add_argument("inputs", type=Path, help="directory with D01 files 03, 04, 05, 07")
    parser.add_argument("m1dir", type=Path, help="private folder with the 17 collar WAVs")
    parser.add_argument("--keep", type=Path,
                        help="private folder for fold probabilities; use a new one after changing a detector")
    args = parser.parse_args()
    if args.command == "inspect":
        out = inspect(*prepare(args.inputs, args.m1dir)[:2])
    else:
        if args.keep:
            args.keep.mkdir(exist_ok=True)
        out = score(args.inputs, args.m1dir, args.keep)
    print(json.dumps(lf.rounded(out), indent=1, allow_nan=False))


if __name__ == "__main__":
    main()
