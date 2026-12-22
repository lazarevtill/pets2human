"""Self-check of T-39, written from the frozen plan text after the scored run, by the same agent.

    python -I experiments/s02_sound_type_background_check.py DATA_DIR

Separate code for the window rule (1 ms grid search), the C01 cepstra (rewritten from C01's
documented recipe), the classifier (scikit-learn pipeline, LeaveOneGroupOut) and the metric
(sklearn f1_score). Same data, same agent: a replay, not an independent check or replication.
Prints aggregate numbers only.
"""
import csv
import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
from scipy.fft import dct
from scipy.io import wavfile
from scipy.signal import resample_poly
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import LeaveOneGroupOut, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CLASSES = ["Pant", "Growl", "Grunt", "Other"]


def clean_start(onset, spans):
    for end in np.arange(round((onset - .05) * 1000), -1, -1) / 1000:
        if end - .3 < max(0, onset - 5) - 1e-9:
            return None
        if not any(s < end and e > end - .3 for s, e in spans):
            return end - .3
    return None


def cepstra(x):
    x = x - x.mean()
    frames = np.lib.stride_tricks.sliding_window_view(x, 200)[::80]
    power = np.abs(np.fft.rfft(frames * np.hanning(200), 256)) ** 2
    mel = lambda f: 2595 * np.log10(1 + f / 700)  # noqa: E731
    edges = 700 * (10 ** (np.linspace(mel(100), mel(3800), 22) / 2595) - 1)
    bins = np.arange(129) * 8000 / 256  # C01's 8 kHz bin spacing, applied unchanged to 16 kHz audio
    bank = np.array([np.clip(np.minimum((bins - lo) / (mid - lo), (hi - bins) / (hi - mid)), 0, None)
                     for lo, mid, hi in zip(edges, edges[1:], edges[2:])]).T
    c = dct(np.log(power @ bank + 1), type=2, norm="ortho", axis=1)[:, :13]
    return np.r_[c.mean(0), c.std(0)]


def main(folder):
    meta = list(csv.DictReader(io.StringIO((folder / "05").read_text("utf-8-sig")), delimiter=";"))
    notes, wavs = zipfile.ZipFile(folder / "04"), zipfile.ZipFile(folder / "03")
    y, day, xv, xb = [], [], [], []
    for m in meta:
        stem = Path(m["Audio_file"]).stem
        name, = [n for n in notes.namelist() if f"SecondLayer/{stem}.Table" in n and "MACOSX" not in n]
        rows = list(csv.DictReader(io.StringIO(notes.read(name).decode("utf-8-sig")), delimiter="\t"))
        spans = [(float(r["tmin"]), float(r["tmax"])) for r in rows]
        wav, = [n for n in wavs.namelist() if n.endswith(f"/{stem}.wav") and "MACOSX" not in n]
        rate, a = wavfile.read(io.BytesIO(wavs.read(wav)))
        a = a.astype(float) * (32768 if a.dtype.kind == "f" else 1 / 2 ** (8 * a.dtype.itemsize - 16))
        a = resample_poly(a.mean(1) if a.ndim == 2 else a, 1, 3)
        for r in rows:
            label, onset = r["text"].strip(), float(r["tmin"])
            if r["tier"] != "calls" or label not in CLASSES:
                continue
            b = clean_start(onset, spans)
            if b is None:
                continue
            i, j = round(onset * 16000), round(b * 16000)
            y.append(CLASSES.index(label)), day.append(m["Recording_date"])
            xv.append(cepstra(a[i:i + 4800])), xb.append(cepstra(a[j:j + 4800]))
    y, day = np.array(y), np.array(day)
    out = {"events": len(y), "support": np.bincount(y).tolist(), "dates": len(set(day))}
    model = make_pipeline(StandardScaler(), LogisticRegression(C=1, class_weight="balanced", tol=1e-8, max_iter=20000))
    guess = {k: cross_val_predict(model, np.array(x), y, groups=day, cv=LeaveOneGroupOut())
             for k, x in (("vocal", xv), ("background", xb))}
    for k, g in guess.items():
        out[k] = round(f1_score(y, g, average="macro", labels=range(4)), 4)
    dates = np.unique(day)
    rng, deltas = np.random.default_rng(7), []
    for _ in range(2000):  # a different seed and fewer draws than the plan, only to see the scale
        pick = np.concatenate([np.flatnonzero(day == d) for d in rng.choice(dates, len(dates))])
        deltas.append(f1_score(y[pick], guess["vocal"][pick], average="macro", labels=range(4))
                      - f1_score(y[pick], guess["background"][pick], average="macro", labels=range(4)))
    out["delta"] = round(out["vocal"] - out["background"], 4)
    out["delta_ci95_seed7_2000"] = [round(v, 4) for v in np.percentile(deltas, [2.5, 97.5])]
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
