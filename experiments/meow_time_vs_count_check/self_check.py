"""Self-check of the primary fit by a second route, plus exploratory checks decided after scoring.

    python -m experiments.meow_time_vs_count_check.self_check WILD_CSV WILD_DIR INAT_DIR

Same agent as the analyst, so this is a self-check, not an independent replay. Output: aggregate JSON.
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from experiments import meow_time_vs_count as m


def stacked(recs):
    """Weighted least squares on all calls stacked, rows scaled by the root of the 1/sqrt(N) weight."""
    n = Counter()
    for r in recs:
        n[r["uploader"]] += len(r["duration"])
    rows, y = [], []
    for r in recs:
        w, ly = n[r["uploader"]] ** -0.25, np.log(r["duration"])
        rows.append(w * np.c_[r["index"] - r["index"].mean(), r["time"] - r["time"].mean()])
        y.append(w * (ly - ly.mean()))
    return np.linalg.lstsq(np.vstack(rows), np.concatenate(y), rcond=None)[0]


def main(wild_csv, wild_dir, inat_dir):
    recs, counts = m.recordings(Path(wild_csv), Path(wild_dir), Path(inat_dir))
    recs = m.measure(recs, counts)
    k, t = m.scales(recs)
    table = m.sums(recs, "duration")
    b, c = (v[0] for v in m.solve(table.sum(0)))
    rng = np.random.default_rng(m.SEED)
    bb, cc = m.solve(m.draws(len(table), m.RESAMPLES, rng) @ table)
    net = 100 * np.expm1(bb * k + cc * t)
    per = Counter()
    for r in recs:
        per[r["uploader"]] += len(r["duration"])
    rest = [r for r in recs if r["uploader"] != per.most_common(1)[0][0]]
    rest_fit = m.partial(m.sums(rest, "duration"), (k, t), m.RESAMPLES, rng)
    second = stacked(recs)
    return {"recordings": len(recs), "uploaders": len(table),
            "self_check_count_and_time_log_effects": [float(b * k), float(c * t)],
            "second_route_count_and_time_log_effects": [float(second[0] * k), float(second[1] * t)],
            "exploratory_bootstrap_correlation_of_the_two_effects": float(np.corrcoef(bb, cc)[0, 1]),
            "exploratory_net_percent_over_typical_recording": [float(100 * np.expm1(b * k + c * t)),
                                                                *map(float, np.percentile(net, [2.5, 97.5]))],
            "exploratory_without_largest_uploader": rest_fit | {"percent": m.percent(rest_fit)}}


if __name__ == "__main__":
    print(json.dumps(json.loads(json.dumps(main(*sys.argv[1:4])), parse_float=lambda v: round(float(v), 5)), indent=1))
