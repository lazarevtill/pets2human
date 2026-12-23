"""D01: do YAMNet's features find dog pants better than log-mel features of the same second?

Run from the repository root with D01's inputs (files 03, 04, 05, 07) in INPUTS and yamnet.tflite in MODEL_DIR:

  python -m experiments.d01_tagger_features inspect INPUTS MODEL_DIR   # counts only, nothing fitted
  python -m experiments.d01_tagger_features score INPUTS MODEL_DIR > result.json

`--keep DIR` stores features and each fold's scores in a private folder, so that a crash costs one step only.
The plan is research/runs/2026-12-23-d01-tagger-features.md. Output holds aggregates only.
"""

import argparse
import csv
import hashlib
import io
import json
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
import sklearn
from scipy.signal import resample_poly
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score

from experiments import d01_collar_fresh as cf
from experiments import d01_collar_mic as cm
from experiments import d01_learned_frames as lf
from experiments.d01.inputs import FRAME, RATE, SEED, audit, decode, members
from experiments.play_pant_rhythm import LETTER

MODEL_SHA256 = "4d8b4a53282dc83ef04e3e7dbc4fbc98082e34e44ed798e16c3a0cdd4c584faf"
EXPECTED = dict(dogs=17, dates=11, sessions=30, pants=1294)
HOP = 5                       # frames of 20 ms between moments
WIDTH = 48                    # frames in the log-mel window
MIDDLE = slice(19, 30)        # its 11 middle frames
LABEL_AT = 490_000            # microseconds after a moment's start
TAGGER_RATE, TAGGER_WIDTH, TAGGER_HOP = 16_000, 15_600, 1_600
EMBEDDING, WEIGHTS, BIASES = 115, 116, 117   # tensor numbers in the pinned file
MARGIN, CONTROL_AUC, MIN_VOICED, MIN_GROWLS = 0.05, 0.70, 10, 3
ROUNDS = 200


# ---------- features ----------

def scaled(x):
    """#21's level rule: the 99.99th percentile of |x| becomes 0.9."""
    return np.clip(x * 0.9 / np.quantile(np.abs(x), 0.9999), -1, 1)


def moments(n_samples):
    """Number of moments whose windows, 48 frames and 0.975 s, both fit in a 48 kHz session."""
    frames = n_samples // FRAME
    return max(0, min((frames - WIDTH) // HOP, (n_samples // 3 - TAGGER_WIDTH) // TAGGER_HOP) + 1)


def logmel(samples):
    return np.log(lf.spectra(samples) @ lf.mel_filters().T + 1e-12)


def window_features(mel, n):
    """Per moment and band: mean, SD, mean absolute change between frames, mean of the middle frames."""
    w = np.lib.stride_tricks.sliding_window_view(mel, WIDTH, axis=0)[::HOP][:n]   # moment, band, frame
    return np.hstack([w.mean(2), w.std(2), np.abs(np.diff(w, axis=2)).mean(2), w[:, :, MIDDLE].mean(2)])


class Tagger:
    """YAMNet's embedding, and its raw class scores recomputed from it with the released weights."""

    def __init__(self, folder):
        from ai_edge_litert.interpreter import Interpreter
        path = folder / "yamnet.tflite"
        if hashlib.sha256(path.read_bytes()).hexdigest() != MODEL_SHA256:
            raise ValueError("yamnet.tflite is not the pinned file")
        self.names = zipfile.ZipFile(path).read("yamnet_label_list.txt").decode().splitlines()
        self.model = Interpreter(str(path), num_threads=2, experimental_preserve_all_tensors=True)
        self.model.allocate_tensors()
        self.into = self.model.get_input_details()[0]["index"]
        details = {d["index"]: d for d in self.model.get_tensor_details()}
        shapes = [tuple(details[i]["shape"]) for i in (EMBEDDING, WEIGHTS, BIASES)]
        if shapes != [(1, 1, 1, 1024), (521, 1024), (521,)]:
            raise ValueError("The tensor numbers do not match the pinned file")
        self.scale, self.zero = details[EMBEDDING]["quantization"]
        weight_scale, weight_zero = details[WEIGHTS]["quantization"]
        self.weights = (self.model.get_tensor(WEIGHTS).astype(float) - weight_zero) * weight_scale
        self.biases = self.model.get_tensor(BIASES) * details[BIASES]["quantization"][0]

    def embed(self, window):
        self.model.set_tensor(self.into, window.astype(np.float32))
        self.model.invoke()
        return (self.model.get_tensor(EMBEDDING).reshape(-1).astype(np.float32) - self.zero) * self.scale

    def raw(self, embedding, name):
        i = self.names.index(name)
        return embedding @ self.weights[i] + self.biases[i]


def embeddings(tagger, samples, n):
    x = scaled(resample_poly(samples, 1, RATE // TAGGER_RATE))
    return np.array([tagger.embed(x[k * TAGGER_HOP:k * TAGGER_HOP + TAGGER_WIDTH]) for k in range(n)],
                    dtype=np.float32)


# ---------- sessions ----------

def first_pants(table):
    """Pants of the first annotation pass, in microseconds."""
    rows = csv.DictReader(io.StringIO(table.decode("utf-8-sig")), delimiter="\t")
    return [tuple(round(float(r[k]) * 1e6) for k in ("Begin Time (s)", "End Time (s)"))
            for r in rows if LETTER.get(r["Annotation"].strip()) == "Pant"]


def labelled(s, samples, table, first, embedding):
    """One session: every arm's features and every label, one row per moment."""
    n = moments(len(samples))
    if len(embedding) != n:
        raise ValueError("Stored embedding has another length")
    mel = logmel(samples)
    times = np.arange(n) * HOP * cm.STEP + LABEL_AT
    middle = np.arange(n) * HOP + WIDTH // 2
    voiced = cf.dog_sounds(table, cf.VOICED)
    growls = cf.dog_sounds(table, {"Growl"})
    return dict(
        dog=s.dog, day=s.day, tagger=embedding, logmel=window_features(mel, n).astype(np.float32),
        short=short_context(mel)[middle].astype(np.float32),
        pant=cm.inside(times, s.pants), voiced=cm.inside(times, voiced), growl=cm.inside(times, growls),
        first=cm.inside(times, first),
        away=~cm.inside(times, [(a - cm.PAD, b + cm.PAD) for a, b in s.humans]),
        events=dict(pants=len(s.pants), voiced=len(voiced), growls=len(growls)))


def short_context(mel):
    """#44's 80 features from log-mel frames: the frame and its mean over t-5..t+5."""
    total = np.vstack([np.zeros((1, mel.shape[1])), np.cumsum(mel, axis=0)])
    t = np.arange(len(mel))
    lo, hi = np.maximum(t - lf.CONTEXT, 0), np.minimum(t + lf.CONTEXT + 1, len(mel))
    return np.hstack([mel, (total[hi] - total[lo]) / (hi - lo)[:, None]])


def digest(*parts):
    """SHA-256 over arrays and plain values, with this file's own bytes, the model and the package versions."""
    h = hashlib.sha256(Path(__file__).read_bytes())
    for part in (MODEL_SHA256, np.__version__, sklearn.__version__, *parts):
        array = isinstance(part, np.ndarray)
        h.update(repr((part.shape, part.dtype.str) if array else part).encode())
        if array:
            h.update(np.ascontiguousarray(part))
    return h.hexdigest()


def stored(path, key, compute):
    """Read a finished step back from the private folder, or compute and store it. Arrays only, never code.

    The key covers everything the step depends on, so a file left by other data, code or settings is refused."""
    if path is None:
        return compute()
    if not path.exists():
        partial = path.with_suffix(".part.npz")
        np.savez(partial, key=np.array(key), **{f"part{i:02d}": a for i, a in enumerate(compute())})
        partial.replace(path)
    with np.load(path, allow_pickle=False) as saved:
        if str(saved["key"]) != key:
            raise ValueError(f"{path.name} was made with other data, code or settings; use a new folder")
        return [saved[name] for name in sorted(set(saved.files) - {"key"})]


def prepare(inputs, tagger, keep=None):
    splits, report = audit(inputs)
    rows = []
    with zipfile.ZipFile(inputs / "03") as audio, zipfile.ZipFile(inputs / "04") as tables:
        reviewed = members(tables, ".Table")
        first = {name.split(".")[0]: path for name, path in members(tables, ".txt").items()}
        for split, group in splits.items():
            for s in group:
                stem, samples = Path(s.wav).stem, decode(audio, s.wav)
                path = keep and keep / f"embedding-{len(rows):02d}.npz"
                embedding, = stored(path, path and digest("embedding", samples),
                                    lambda: [embeddings(tagger, samples, moments(len(samples)))])
                row = labelled(s, samples, tables.read(reviewed[stem]), first_pants(tables.read(first[stem])),
                               embedding)
                rows.append(dict(row, reserved=split == "test"))
                print(f"session {len(rows)}/{EXPECTED['sessions']}", file=sys.stderr)
    found = dict(dogs=len({r["dog"] for r in rows}), dates=len({r["day"] for r in rows}), sessions=len(rows),
                 pants=sum(r["events"]["pants"] for r in rows))
    if found != EXPECTED:
        raise ValueError("Dogs, dates, sessions or pants differ from the frozen plan")
    return rows, report


def inspect(rows):
    """Shapes, label balance and missing values. Nothing here relates a feature to a label."""
    return dict(
        EXPECTED, moments=sum(len(r["pant"]) for r in rows),
        features={k: rows[0][k].shape[1] for k in ("tagger", "logmel", "short")},
        non_finite=sum(int((~np.isfinite(r[k])).sum()) for r in rows for k in ("tagger", "logmel", "short")),
        constant_tagger_features=int((np.ptp(np.vstack([r["tagger"] for r in rows]), axis=0) == 0).sum()),
        shares={k: float(np.concatenate([r[k] for r in rows]).mean())
                for k in ("pant", "voiced", "growl", "first", "away")},
        sessions_with_one_class={k: sum(not 0 < r[k].sum() < len(r[k]) for r in rows) for k in ("pant", "voiced")},
        events={k: sum(r["events"][k] for r in rows) for k in ("voiced", "growls")})


# ---------- detectors ----------

def centred(x):
    return x - x.mean(axis=0)


def boosted(train):
    model = HistGradientBoostingClassifier(max_iter=ROUNDS, class_weight="balanced", early_stopping=False,
                                           random_state=SEED)
    model.fit(np.vstack([t["x"] for t in train]), np.concatenate([t["y"] for t in train]))
    return lambda rows: model.predict_proba(rows)[:, 1], {}


ARMS = {  # name: label, feature sets side by side, learner
    "tagger": ("pant", ("tagger",), boosted),
    "logmel": ("pant", ("logmel",), boosted),
    "tagger_linear": ("pant", ("tagger",), lf.fit),
    "logmel_linear": ("pant", ("logmel",), lf.fit),
    "voiced_tagger": ("voiced", ("tagger",), boosted),
    "voiced_logmel": ("voiced", ("logmel",), boosted),
    "both": ("pant", ("tagger", "logmel"), boosted),
    "short": ("pant", ("short",), boosted),
}


def held_out(rows, label, sets, fit, keep=None, name=""):
    """Scores of each session from a model trained on the other dates only."""
    data = [dict(day=r["day"], y=r[label], x=centred(np.hstack([r[k] for k in sets]))) for r in rows]
    days, out, warned = sorted({r["day"] for r in rows}), [None] * len(rows), 0
    config = (name, label, sets, fit.__name__, ROUNDS, SEED)
    key = keep and digest(*config, *(part for d in data for part in (d["day"], d["y"], d["x"])))
    for fold, day in enumerate(days):
        tested = [i for i, d in enumerate(data) if d["day"] == day]

        def compute():
            predict, log = fit([d for d in data if d["day"] != day])
            return [predict(data[i]["x"]) for i in tested] + [np.array(log.get("convergence_warnings", 0))]

        *parts, warnings = stored(keep and keep / f"{name}-{fold:02d}.npz", key and f"{key} fold {fold}", compute)
        warned += int(warnings)
        for i, part in zip(tested, parts, strict=True):
            out[i] = part
        print(f"  fold {fold + 1}/{len(days)}", file=sys.stderr)
    return out, warned


def predictions(rows, tagger, keep=None):
    scores, warned = {}, {}
    for name, (label, sets, fit) in ARMS.items():
        print(f"arm {name}", file=sys.stderr)
        scores[name], warned[name] = held_out(rows, label, sets, fit, keep, name)
    scores["pant_class"] = [tagger.raw(r["tagger"], "Pant") for r in rows]
    scores["growl_class"] = [tagger.raw(r["tagger"], "Growling") for r in rows]
    scores["first"] = [r["first"].astype(float) for r in rows]
    return scores, warned


# ---------- scores ----------

def auc(y, score, keep=slice(None)):
    y, score = y[keep], score[keep]
    return float(roc_auc_score(y, score)) if 0 < y.sum() < len(y) else float("nan")


def by_dog(rows, values):
    """Mean over each dog's defined sessions, in order of first appearance; NaN if it has none."""
    dogs = defaultdict(list)
    for r, value in zip(rows, values):
        dogs[r["dog"]] += [value] if np.isfinite(value) else []
    return np.array([np.mean(v) if v else np.nan for v in dogs.values()])


def level(values, days):
    kept = np.isfinite(values)
    return dict(dogs=int(kept.sum()), dates=len(set(days[kept])), **lf.date_summary(values[kept], days[kept]))


def difference(a, b, days):
    kept = np.isfinite(a) & np.isfinite(b)
    return dict(level(a - b, days), dogs_higher=int((a[kept] > b[kept]).sum()))


def verdict(d, d2, passed):
    """The plan's table."""
    if passed and d["ci95"][0] > 0 and d["mean"] >= MARGIN:
        return "supported"
    if passed and d["ci95"][1] < MARGIN and d2["ci95"][1] < MARGIN:
        return "contradicted"
    return "inconclusive"


def summarize(rows, p):
    dogs = list(dict.fromkeys(r["dog"] for r in rows))
    days = np.array([next(r["day"] for r in rows if r["dog"] == d) for d in dogs])
    reserved = np.array([next(r["reserved"] for r in rows if r["dog"] == d) for d in dogs])

    def per_dog(arm, label="pant", keep=None):
        return by_dog(rows, [auc(r[label], q, r[keep] if keep else slice(None)) for r, q in zip(rows, p[arm])])

    def events(kind):
        return np.array([sum(r["events"][kind] for r in rows if r["dog"] == d) for d in dogs])

    a = {arm: per_dog(arm) for arm in ("tagger", "logmel", "tagger_linear", "logmel_linear", "both", "short",
                                       "pant_class", "first")}
    d, d2 = difference(a["tagger"], a["logmel"], days), difference(a["tagger_linear"], a["logmel"], days)

    enough = events("voiced") >= MIN_VOICED
    voiced = {arm: level(np.where(enough, per_dog(f"voiced_{arm}", "voiced"), np.nan), days)
              for arm in ("tagger", "logmel")}
    passed = all(v["mean"] >= CONTROL_AUC for v in voiced.values())

    growl = by_dog(rows, [auc(r["growl"], q, r["growl"] | r["pant"]) for r, q in zip(rows, p["growl_class"])])
    growl = np.where(events("growls") >= MIN_GROWLS, growl, np.nan)
    rolled = {arm: level(by_dog(rows, [auc(np.roll(r["pant"], len(r["pant"]) // 2), q)
                                       for r, q in zip(rows, p[arm])]), days) for arm in ("tagger", "logmel")}

    def table(kept):
        x, x2 = (difference(np.where(kept, a[arm], np.nan), a["logmel"], days) for arm in ("tagger", "tagger_linear"))
        return dict(difference=x, linear_tagger_difference=x2, table_would_say=verdict(x, x2, passed))

    left_out = [table(days != day) for day in sorted(set(days))]
    says = [t["table_would_say"] for t in left_out]
    return dict(
        verdict=verdict(d, d2, passed),
        levels={arm: level(v, days) for arm, v in a.items()},
        primary=d, linear_tagger_minus_boosted_logmel=d2,
        voiced_control=dict(voiced, passed=passed),
        controls=dict(shifted_labels=dict(rolled, passed=all(abs(v["mean"] - 0.5) <= 0.05 for v in rolled.values())),
                      away_from_people=difference(per_dog("tagger", keep="away"), per_dog("logmel", keep="away"), days)),
        secondary=dict(
            linear_both=difference(a["tagger_linear"], a["logmel_linear"], days),
            growl_class_growls_against_pants=level(growl, days),
            both_minus_logmel=difference(a["both"], a["logmel"], days),
            window_minus_short_context=difference(a["logmel"], a["short"], days),
            first_pass_minus={arm: difference(a["first"], a[arm], days) for arm in ("tagger", "logmel", "both")},
            reserved_dogs=table(reserved),
            one_date_out=dict(mean=[min(t["difference"]["mean"] for t in left_out),
                                    max(t["difference"]["mean"] for t in left_out)],
                              table_would_say={v: says.count(v) for v in sorted(set(says))})))


def score(inputs, folder, keep=None):
    tagger = Tagger(folder)
    rows, report = prepare(inputs, tagger, keep)
    p, warned = predictions(rows, tagger, keep)
    return dict(admission=report, data=inspect(rows), **summarize(rows, p), convergence_warnings=warned)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("inspect", "score"))
    parser.add_argument("inputs", type=Path, help="directory with D01 files 03, 04, 05, 07")
    parser.add_argument("model", type=Path, help="directory with yamnet.tflite")
    parser.add_argument("--keep", type=Path, help="private folder for features and fold scores")
    args = parser.parse_args()
    if args.keep:
        args.keep.mkdir(exist_ok=True)
    if args.command == "inspect":
        out = inspect(prepare(args.inputs, Tagger(args.model), args.keep)[0])
    else:
        out = score(args.inputs, args.model, args.keep)
    print(json.dumps(lf.rounded(out), indent=1, allow_nan=False))


if __name__ == "__main__":
    main()
