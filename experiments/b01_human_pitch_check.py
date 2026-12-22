"""Self-check of the B01 human-pitch primary result, by the same agent with separately written code.

    python -m experiments.b01_human_pitch_check DIR        # from the repository root
    python -I -c "import sys; sys.path.insert(0, '.'); from pathlib import Path; \
        from experiments.b01_human_pitch_check import main; main(Path(sys.argv[1]))" DIR   # isolated

Shares only the audio reader and 60 Hz filter with b01_human_pitch. Units (bisect on sorted dog
sound ends), the tracker (time-domain correlation, one lag at a time) and the date resampling
(numpy) are rewritten. Prints the primary mean, interval and kept counts.
"""
import bisect
import csv
import io
import json
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np

from experiments.b01_human_pitch import read


def nccf_f0(seg):
    starts = range(0, len(seg) - 1920 + 1, 480)
    out = []
    for s in starts:
        f = seg[s:s + 1920] - seg[s:s + 1920].mean()
        r = np.array([f[:1920 - k] @ f[k:] / max(np.sqrt((f[:1920 - k] @ f[:1920 - k]) * (f[k:] @ f[k:])), 1e-15)
                      for k in range(79, 642)])
        lag = [k for k in range(1, len(r) - 1) if r[k] > r[k - 1] and r[k] >= r[k + 1]]
        if lag and max(r[k] for k in lag) >= 0.45:
            top = max(r[k] for k in lag)
            out.append(48000 / (79 + min(k for k in lag if r[k] >= 0.9 * top)))
    return out


def main(folder):
    meta = list(csv.DictReader(io.StringIO((folder / "05").read_text("utf-8-sig")), delimiter=";"))
    units = []
    with zipfile.ZipFile(folder / "04") as z:
        for m in meta:
            stem = Path(m["Audio_file"]).stem
            name = next(n for n in z.namelist() if "/SecondLayer/" + stem + "." in n and not n.startswith("__"))
            rows = list(csv.DictReader(io.StringIO(z.read(name).decode("utf-8-sig")), delimiter="\t"))
            calls = sorted((float(r["tmin"]), float(r["tmax"])) for r in rows if r["tier"] == "calls")
            ends = sorted(e for _, e in calls)
            for r in rows:
                if r["tier"] != "noise":
                    continue
                a, b = float(r["tmin"]), float(r["tmax"])
                if any(s < b and a < e for s, e in calls):
                    continue
                i = bisect.bisect_right(ends, a)
                cls = "A" if i and a - ends[i - 1] < 2 else "O" if a >= 2 else None
                if cls:
                    units.append((m["ID_dog"], m["Recording_date"], stem, a, b, cls))
    n = defaultdict(lambda: [0, 0])
    for dog, *_, cls in units:
        n[dog][cls == "O"] += 1
    units = [u for u in units if min(n[u[0]]) >= 5]
    kept = []
    with zipfile.ZipFile(folder / "03") as audio:
        for stem in sorted({u[2] for u in units}):
            x = read(audio, stem)
            for u in (u for u in units if u[2] == stem):
                hz = nccf_f0(x[round(u[3] * 48000):round(u[4] * 48000)])
                if len(hz) >= 5:
                    kept.append((*u, float(np.median(hz))))
    ref = {s: np.median([k[6] for k in kept if k[2] == s]) for s in {k[2] for k in kept}}
    diff = {}
    for dog, day in {(k[0], k[1]) for k in kept}:
        v = {c: [12 * np.log2(k[6] / ref[k[2]]) for k in kept if k[0] == dog and k[5] == c] for c in "AO"}
        diff[day, dog] = np.median(v["A"]) - np.median(v["O"])
    days = sorted({d for d, _ in diff})
    rng = np.random.default_rng(20261221)
    boot = [np.mean([v for d in rng.choice(days, len(days)) for (dd, _), v in diff.items() if dd == d])
            for _ in range(10_000)]
    print(json.dumps({"dogs": len(diff), "mean": round(float(np.mean(list(diff.values()))), 4),
                      "interval": [round(float(q), 4) for q in np.percentile(boot, [2.5, 97.5])],
                      "kept": {c: sum(k[5] == c for k in kept) for c in "AO"}}))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
