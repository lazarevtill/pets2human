"""Self-check for experiments/puppy_whine_room_split.py: a plain-Python recount of acc(A), acc(B) and delta.
Shares no code with the analysis. Uses the equivalent rule (a_i - a_j) . (b_i - b_j) > 0.

    python -m experiments.puppy_whine_room_split_check DATABASE_XLSX
"""

import hashlib
import json
import statistics
import sys
from itertools import combinations

SHA256 = "2efd361b49f942568cc4bc3acd7904f3865ebc45cd17a03b098e8e52fe011d5f"
FEATURES = ["average_dur_wh", "mean_pitch_vr", "std_deviation_vr", "jitter_local", "shimmer_local",
            "mean_harmonics_to_noise", "entropy_mean", "prop_wh_nlp"]
REQUIRED = FEATURES + ["nbr_wh", "dur_wh", "lat_first_wh", "mean_intensity_dB"]
A = [("CONTROL", "PHEROMONE"), ("HARNESS", "BOTH")]
B = [("CONTROL", "HARNESS"), ("PHEROMONE", "BOTH")]


def main(path):
    with open(path, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != SHA256:
            raise ValueError("database.xlsx does not match the frozen SHA-256")
    import openpyxl
    sheet = openpyxl.load_workbook(path, read_only=True, data_only=True).worksheets[0]
    head, *body = list(sheet.iter_rows(values_only=True))
    col = {name: head.index(name) for name in REQUIRED + ["identity", "day", "condition"]}
    rows = [r for r in body if r[col["nbr_wh"]] and all(r[col[n]] is not None for n in REQUIRED)]
    centred = [[0.0] * len(FEATURES) for _ in rows]
    cells = {}
    for i, r in enumerate(rows):
        cells.setdefault((r[col["day"]], r[col["condition"]]), []).append(i)
    for k, name in enumerate(FEATURES):
        for members in cells.values():
            mean = sum(float(rows[i][col[name]]) for i in members) / len(members)
            for i in members:
                centred[i][k] = float(rows[i][col[name]]) - mean
        sd = statistics.pstdev([v[k] for v in centred])
        for v in centred:
            v[k] = max(-3.0, min(3.0, v[k] / sd))
    vec = {(r[col["identity"]], r[col["condition"]]): centred[i] for i, r in enumerate(rows)}

    def stratum(pairs):
        hits = total = 0.0
        for x, y in pairs:
            ids = sorted({p for p, c in vec if c == x} & {p for p, c in vec if c == y})
            for i, j in combinations(ids, 2):
                dot = sum((ai - aj) * (bi - bj) for ai, aj, bi, bj in
                          zip(vec[(i, x)], vec[(j, x)], vec[(i, y)], vec[(j, y)]))
                hits += 1.0 if dot > 0 else 0.5 if dot == 0 else 0.0
                total += 1
        return hits / total, int(total)

    (acc_a, n_a), (acc_b, n_b) = stratum(A), stratum(B)
    return {"rows_eligible": len(rows), "acc_A": round(acc_a, 4), "comparisons_A": n_a,
            "acc_B": round(acc_b, 4), "comparisons_B": n_b, "delta_B_minus_A": round(acc_b - acc_a, 4)}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(json.dumps(main(sys.argv[1]), indent=1))
