"""Exploratory checks decided after the scored run (not in the frozen plan). Aggregates only.

    python -I experiments/cat_gaze_call_length_explore.py TABLE_DIR AUDIO_DIR > research/runs/2026-12-23-b01-gaze-call-length-exploratory.json

E1. Negative against positive within a length-reversed pair: hiss against trill (hiss is the longer call) and
    yowl against purr (purr is the longer call), per-cat ratio with the household bootstrap of PR #72.
E2. Why file length and active length differ: within-valence rho between them, and the share of each file that
    is active, by call type.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import cat_call_gaze_null as g  # noqa: E402
from experiments import cat_gaze_call_length as h  # noqa: E402

rows, _ = h.scores_and_trials(sys.argv[1])
audio = h.audio_table(sys.argv[2])
versions = sorted(audio)
mean_len = {c: float(np.mean([audio[v]["active_s_30"] for v in versions if v.startswith(c)])) for c in g.AUDITORY}
out = {"note": "exploratory, decided after the scored run", "seed": h.SEED, "draws": h.N_BOOT}
for neg, pos in (("hiss", "trill"), ("yowl", "purr")):
    res = g.home_bootstrap(g.cat_ratios(rows, {neg}, {pos}), draws=h.N_BOOT, seed=h.SEED)
    out[f"E1_{neg}_over_{pos}"] = {"gaze_ratio": res["ratio"], "ci95": res["ci95"], "cats": res["cats"],
                                   "homes": res["homes"], "active_length_ratio": round(mean_len[neg] / mean_len[pos], 3)}
val = [h.VALENCE[v[:-1]] for v in versions]
out["E2_file_vs_active_length_rho_within_valence"] = round(
    h.strat_rho([audio[v]["file_s"] for v in versions], [audio[v]["active_s_30"] for v in versions], val), 4)
out["E2_mean_active_share_of_file"] = {c: round(float(np.mean([audio[v]["active_s_30"] / audio[v]["file_s"]
                                                              for v in versions if v.startswith(c)])), 3)
                                       for c in sorted(g.AUDITORY)}
out["E2_mean_file_s_per_call_type"] = {c: round(float(np.mean([audio[v]["file_s"] for v in versions if v.startswith(c)])), 3)
                                       for c in sorted(g.AUDITORY)}
print(json.dumps(out, indent=1))
