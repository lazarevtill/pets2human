"""Technical dry run of the B01 listening pieces on the real S02 files. Nobody listens, every piece is deleted, only totals print.

    python -m experiments.b01_listening_dry_run DIR SCRATCH     DIR as for b01_listening; SCRATCH outside this repository
"""
import csv, json, shutil, sys, tempfile
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.io import wavfile

from experiments import b01_listening as check

root, scratch = map(Path, sys.argv[1:3])

report = {}
for mode, practice in (("reserved", 0), ("practice1", 1), ("practice2", 2)):
    out = Path(tempfile.mkdtemp(dir=scratch)) / "pieces"
    try:
        r = {"counts": check.write_pieces(root, out, practice)}
        keys = {name: {} for name in "AB"}
        with open(out / "key.csv") as f:
            for row in csv.DictReader(f):
                keys[row["listener"]][int(row["number"])] = row
        ids = {name: Counter(row["piece_id"] for row in keys[name].values()) for name in "AB"}
        r["ids_once_each"] = all(set(c.values()) == {1} for c in ids.values()) and ids["A"].keys() == ids["B"].keys()
        same = sum(keys["A"][n]["piece_id"] == keys["B"].get(n, {}).get("piece_id") for n in keys["A"])
        r["same_number_for_both"] = same
        rates, channels, secs, clipped, peaks, size, zero_time = Counter(), Counter(), [], 0, [], 0, True
        for name in "AB":
            files = sorted((out / name).iterdir())
            r[f"files_{name}"] = len(files)
            for path in files:
                rate, x = wavfile.read(path)
                x = x.reshape(len(x), -1)
                rates[rate] += 1
                channels[x.shape[1]] += 1
                secs.append(len(x) / rate)
                clipped += bool((np.abs(x.astype(np.int32)) >= 32767).any())
                peaks.append(np.abs(x).max() / 32767)
                size += path.stat().st_size
                zero_time &= path.stat().st_mtime == 0
        r |= {"sample_rates": dict(rates), "channels": dict(channels), "seconds_min_max": [round(min(secs), 1), round(max(secs), 1)],
              "pieces_with_a_clipped_sample": clipped, "peak_median": round(float(np.median(peaks)), 2), "megabytes": round(size / 1e6),
              "file_times_zeroed": bool(zero_time)}
        if practice == 0:
            for name in "AB":  # mark files with an empty row for every piece: checks that scoring reads the real key, nothing more
                with open(out.parent / f"{name}.csv", "w", newline="") as f:
                    w = csv.writer(f)
                    w.writerows([["piece", "start", "end", "sure"], *[[n, "", "", ""] for n in keys[name]]])
            got = check.score(root, out, {name: out.parent / f"{name}.csv" for name in "AB"})
            r["score_with_empty_marks"] = {"verdict": got["verdict"], "added_voices_ratio": got["added_voices"]["ratio"]}
        report[mode] = r
    finally:
        shutil.rmtree(out.parent)
report["files_left_in_scratch"] = len(list(scratch.iterdir()))
print(json.dumps(report, indent=1))
