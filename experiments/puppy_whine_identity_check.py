"""Self-check: recount the primary pairwise accuracy and top-1 with separate plain-Python code.
It shares no code with experiments.puppy_whine_identity and uses the equivalent rule
(t_i - t_j) . (c_i - c_j) > 0 instead of comparing summed distances.

    python -m experiments.puppy_whine_identity_check DATABASE_XLSX
"""

import json
import statistics
import sys
from collections import defaultdict

FEATURES = ["average_dur_wh", "mean_pitch_vr", "std_deviation_vr", "jitter_local", "shimmer_local",
            "mean_harmonics_to_noise", "entropy_mean", "prop_wh_nlp"]
REQUIRED = FEATURES + ["nbr_wh", "dur_wh", "lat_first_wh", "mean_intensity_dB"]


def recount(path):
    import openpyxl
    sheet = openpyxl.load_workbook(path, read_only=True, data_only=True).worksheets[0]
    head, *body = sheet.iter_rows(values_only=True)
    rows = [dict(zip(head, r)) for r in body]
    rows = [r for r in rows if r["nbr_wh"] and all(r[k] is not None for k in REQUIRED)]
    cells = defaultdict(list)
    for r in rows:
        cells[r["day"], r["condition"]].append(r)
    for f in FEATURES:
        for members in cells.values():
            m = statistics.fmean(r[f] for r in members)
            for r in members:
                r["c_" + f] = r[f] - m
        sd = statistics.pstdev(r["c_" + f] for r in rows)
        for r in rows:
            r["z_" + f] = max(-3.0, min(3.0, r["c_" + f] / sd))
    vec = {(r["identity"], r["day"]): [r["z_" + f] for f in FEATURES] for r in rows}
    correct = total = hits = trials = 0
    for day in sorted({d for _, d in vec}):
        test = {p: v for (p, d), v in vec.items() if d == day}
        cent = {}
        for p in test:
            others = [v for (q, d), v in vec.items() if q == p and d != day]
            if others:
                cent[p] = [sum(col) / len(others) for col in zip(*others)]
        ids = sorted(cent)
        for a in range(len(ids)):
            dists = {q: sum((x - y) ** 2 for x, y in zip(test[ids[a]], cent[q])) for q in ids}
            hits += min(dists, key=dists.get) == ids[a]
            trials += 1
            for b in range(a + 1, len(ids)):
                i, j = ids[a], ids[b]
                dot = sum((ti - tj) * (ci - cj) for ti, tj, ci, cj in zip(test[i], test[j], cent[i], cent[j]))
                correct += 1.0 if dot > 0 else 0.5 if dot == 0 else 0.0
                total += 1
    return {"rows": len(rows), "comparisons": total, "pairwise_accuracy": round(correct / total, 4),
            "top1": round(hits / trials, 4), "top1_trials": trials}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(json.dumps(recount(sys.argv[1])))
