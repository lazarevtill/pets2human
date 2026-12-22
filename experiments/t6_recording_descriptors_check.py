"""Self-check for the T-6 recording-descriptor run: a second descriptor route and a recount.

    python -m experiments.t6_recording_descriptors_check DIR

Recomputes the six descriptors on the same clips by another route (integer samples, sliding
windows, amplitude rather than power) and prints only aggregate differences, the share of each
descriptor's variance that lies between dogs, and macro-F1 recounted from the published confusions.
"""

import json
import sys
from pathlib import Path

from experiments import dogspeak_split_audit as t6
from experiments import t6_recording_descriptors as run

np = t6.np
RECORD = Path(__file__).parents[1] / "research/runs/2026-12-22-t6-recording-descriptors.json"


def second_route(pcm):
    n = np.frombuffer(pcm, "<i2").astype(np.int64)
    amp = np.abs(n)
    windows = np.lib.stride_tricks.sliding_window_view(n, 400)[::160]
    frame_rms = np.sqrt((windows ** 2).mean(1)) / 32768
    level = 20 * np.log10(max(np.sqrt((n ** 2).mean()) / 32768, 1 / 32768))
    peak = 20 * np.log10(max(amp.max() / 32768, 1 / 32768))
    quiet = np.percentile(20 * np.log10(np.maximum(frame_rms, 1 / 32768)), 10)
    return [level, peak, peak - level, (amp >= 32736).mean(), n.sum() / len(n) / 32768, peak - quiet]


def between_dog_share(values, dog):
    """Between-dog sum of squares over the total, per column."""
    means = np.array([values[dog == d].mean(0) for d in dog])
    return ((means - values.mean(0)) ** 2).sum(0) / ((values - values.mean(0)) ** 2).sum(0)


def main(folder):
    rows, _ = t6.admit(folder)
    first = np.array([run.descriptors(np.frombuffer(r[4], "<i2").astype(float)) for r in rows])
    second = np.array([second_route(r[4]) for r in rows])
    dog = np.array([r[2] for r in rows])
    published = json.loads(RECORD.read_text())["arms"]
    recount = {arm: round(float(np.mean(run.per_class_f1(np.array(
        a["dog_held_out_mean_confusion_actual_rows_predicted_columns"])))), 4)
        for arm, a in published.items()}
    names = ["rms_dbfs", "peak_dbfs", "crest_db", "clipped_share", "dc_offset", "dynamic_range_db"]
    return {"clips": len(rows),
            "max_abs_difference_between_routes": dict(zip(names, map(float, np.abs(first - second).max(0)))),
            "between_dog_share_of_variance": dict(zip(names, np.round(between_dog_share(first, dog), 3).tolist())),
            "clips_with_any_clipped_sample": int((first[:, 3] > 0).sum()),
            "macro_f1_of_published_mean_confusion": recount}


if __name__ == "__main__":
    print(json.dumps(main(Path(sys.argv[1])), indent=1))
