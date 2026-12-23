"""Self-check by a second route (same agent as the analyst, not independent). macOS only.

    python -I experiments/cat_gaze_call_length_check.py TABLE_DIR AUDIO_DIR

Second decoder (macOS CoreAudio `afconvert` to 16-bit WAV, read with the stdlib `wave` module), its own frame
code, recording scores with pandas, and Monte Carlo and brute-force permutation tests. Decoded copies go to a
temporary folder that is deleted. Prints aggregates only.
"""
import itertools
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import cat_gaze_call_length as h  # noqa: E402  (only to compare the two routes' measures)

table, audio = Path(sys.argv[1]), Path(sys.argv[2])


def coreaudio_measures(mp3, tmp):
    out = Path(tmp) / (mp3.stem + ".wav")
    subprocess.run(["/usr/bin/afconvert", "-f", "WAVE", "-d", "LEI16", str(mp3), str(out)], check=True)
    with wave.open(str(out)) as w:
        rate, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        x = np.frombuffer(w.readframes(n), dtype="<i2").astype(float).reshape(-1, ch).mean(axis=1) / 32768
    hop = rate // 100
    frames = [x[i:i + hop] for i in range(0, len(x) - hop + 1, hop)]
    level = np.array([10 * np.log10(max(np.mean(f ** 2), 1e-24)) for f in frames])
    return {"file_s": len(x) / rate, "active_s": 0.01 * int(np.sum(level >= level.max() - 30))}


with tempfile.TemporaryDirectory() as tmp:
    second = {f.stem.lower(): coreaudio_measures(f, tmp) for f in sorted(audio.glob("*.mp3"))}
first = h.audio_table(audio)
versions = sorted(first)
assert sorted(second) == versions, "file names differ between routes"

a = pd.read_csv(table / "data_auditory.csv", sep=";", encoding="utf-8-sig",
                usecols=["Subject", "Household", "Stim_version", "Time_att"])
a["y"] = np.log(a.Time_att.astype(str).str.replace(",", ".").astype(float) + 1)
a["z"] = a.y - a.groupby("Subject").y.transform("mean")
score = a.groupby(a.Stim_version.str.lower()).z.mean()

x = np.log([second[v]["active_s"] for v in versions])
y = score.loc[versions].to_numpy()
neg = np.array([v.startswith(("hiss", "yowl")) for v in versions])


def rho_w(xx):
    return np.mean([stats.spearmanr(xx[m], y[m])[0] for m in (neg, ~neg)])


obs = rho_w(x)
rng = np.random.default_rng(1)  # a different seed on purpose
null = []
for _ in range(20_000):
    xx = x.copy()
    for m in (neg, ~neg):
        xx[m] = rng.permutation(xx[m])
    null.append(rho_w(xx))
print("primary rho_w (CoreAudio lengths)", round(float(obs), 4),
      "Monte Carlo p", round(float(np.mean(np.abs(null) >= abs(obs) - 1e-9)), 4), "draws 20000")

types = [[i for i, v in enumerate(versions) if v.startswith(c)] for c in ("hiss", "purr", "trill", "yowl")]
obs1 = np.mean([stats.spearmanr(x[t], y[t])[0] for t in types])
count = total = 0
for arrangement in itertools.product(*(itertools.permutations(t) for t in types)):
    r = np.mean([stats.spearmanr(x[list(p)], y[t])[0] for p, t in zip(arrangement, types)])
    count += abs(r) >= abs(obs1) - 1e-9
    total += 1
print("S1 within call type", round(float(obs1), 4), "exact p", round(count / total, 4), "arrangements", total)

d_file = max(abs(first[v]["file_s"] - second[v]["file_s"]) for v in versions)
d_act = max(abs(first[v]["active_s_30"] - second[v]["active_s"]) for v in versions)
print("largest file-length difference between decoders, s", round(d_file, 4))
print("largest active-length difference between decoders, s", round(d_act, 4))
print("same active-length order within valence", all(
    np.array_equal(stats.rankdata([first[v]["active_s_30"] for v in versions if m(v)]),
                   stats.rankdata([second[v]["active_s"] for v in versions if m(v)]))
    for m in (lambda v: v.startswith(("hiss", "yowl")), lambda v: v.startswith(("purr", "trill")))))
