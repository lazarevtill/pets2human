"""Exploratory, chosen after the scored run: does the trailing advantage stay when each side keeps its frames
farthest from the near-peak run, or its quietest frames? Same clips, dogs and resample weights as the primary.
Added after the independent check: label-free counts of how the selected frames sit at the clip edges.
Plan: research/runs/2026-12-23-t65-lead-trail-quiet.md#exploratory-chosen-after-the-scores-were-seen

    python -I -c "import sys; sys.path.insert(0, '.'); from experiments.t65_lead_trail_quiet_explore import main; main()" DIR EXTRA
"""

import argparse
import json
from pathlib import Path

from experiments import t65_lead_trail_quiet as t
from experiments import t6_residual_frames as t6r

np = t.np


def pick(lead, trail, level, how):
    """m frames per side: nearest the near-peak run (the primary), farthest from it, or the quietest."""
    m = min(len(lead), len(trail))
    if how == "farthest":
        return lead[:m], trail[len(trail) - m:]
    if how == "quietest":
        return tuple(np.sort(side[np.argsort(level[side], kind="stable")[:m]]) for side in (lead, trail))
    return t.nearest(lead, trail)


def edges(chosen, split, levels, names, edge=3):
    """Label-free, no score: clips whose selected leading frames include one of the first `edge` frames, clips whose
    selected trailing frames include one of the last `edge`, clips with a frame above the 30 dB gate before some or
    all selected leading frames, and the dogs that stay eligible when `edge` frames are cut from each clip end."""
    start = end = before_some = before_all = 0
    for n in names:
        level, (lead, trail, _) = levels[n], split[n]
        a, b = t.nearest(lead, trail)
        above = np.flatnonzero(level > level.max() - 30)
        start += int(a.min() < edge)
        end += int(b.max() >= len(level) - edge)
        before_some += int((above < a.max()).any())
        before_all += int((above < a.min()).any())
    inner = {n for n, (a, b, _) in split.items()
             if min((a >= edge).sum(), (b < len(levels[n]) - edge).sum()) >= t.MIN_M}
    return {"clips": len(names), "edge_frames": edge, "selected_leading_touches_clip_start": start,
            "selected_trailing_touches_clip_end": end,
            "above_gate_frame_before_selected_leading": {"some": before_some, "all": before_all},
            "dogs_eligible_without_edge_frames": {f"clips_per_band_{k}": len(t.admit(chosen, inner, k)) for k in (8, 4)}}


def run(folder, extra):
    _, chosen, data, _ = t.candidates(folder, extra)
    kept, _ = t.usable(list(data), data)
    levels = {n: t6r.frame_levels(x) for n, x in kept.items()}
    split = {n: t.sides(levels[n]) for n in kept}
    primary = t.admit(chosen, {n for n, (a, b, _) in split.items() if min(len(a), len(b)) >= t.MIN_M}, t.MIN_CLIPS)
    weights, _ = t.draws(len(primary))
    names = t.names_of(primary)
    cep = {n: t6r.cepstra(kept[n]) for n in names}
    out = {"dogs": len(primary), "clips": len(names)}
    for how in ("nearest", "farthest", "quietest"):
        vectors, below, diff = {}, ([], []), []
        for n in names:
            sel = pick(*split[n][:2], levels[n], how)
            vectors[n] = np.array([t.summary(cep[n], s) for s in sel])
            for arm, s in enumerate(sel):
                below[arm].extend(levels[n].max() - levels[n][s])
            diff.append(levels[n][sel[1]].mean() - levels[n][sel[0]].mean())
        out[how] = {**t.compare(primary, t.zscored(vectors), "F", weights),
                    "selected_db_below_peak_median": {arm: round(float(np.median(v)), 2) for arm, v in zip(t.ARMS, below)},
                    "per_clip_trailing_minus_leading_mean_db_median": round(float(np.median(diff)), 2)}
    out["clip_edges_after_check"] = edges(chosen, split, levels, names)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("extra", type=Path)
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/dogspeak_requirements.txt first\n")
    print(json.dumps(run(args.folder, args.extra), indent=1))


if __name__ == "__main__":
    main()
