"""Do the 0.4 s handles of a clip match the call-free audio of their own uncut recording?
Frozen plan: research/runs/2026-12-22-c01-handles-vs-gap-background.md

    python -m experiments.c01_handles_gap WAV_DIR SEQUENCE_DIR [--audit]

WAV_DIR holds the CatMeows dataset.zip clips, SEQUENCE_DIR the "sequences" folder of extras.zip;
both stay outside Git. --audit prints eligibility counts only and computes no feature. Output is
aggregate JSON: homes are numbered by amount of data and no source identifier appears.
"""

import argparse
import json
from collections import Counter
from pathlib import Path

# np comes from C01's module: its features need scikit-learn installed too, or np is None there
from experiments.c01_handle_control import EDGE, SEED, admit as require_catmeows, np, summary
from experiments.cat_call_order import (HANDLE, RATE, SEQUENCE, admit, locate, power,
                                        require_sequences, samples)

LOCATED, LOUD_DB, LOW_PERCENTILE, MIN_PIECES = 0.999, 10, 20, 3
STEP, WINDOW = 80, 200  # cat_call_order.power: 25 ms frames every 10 ms
RULES = {"frozen_0.5s_0.4s": (0.5, 0.4), "sensitivity_0.25s_0.4s": (0.25, 0.4),
         "editor_1s_0.8s": (1.0, 0.8)}
PERMUTATIONS = 20000
T975 = {2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447}  # Student t, 0.975, by H - 1


def loud_frames(x):
    """Frames more than 10 dB above the recording's 20th-percentile frame level."""
    level = 10 * np.log10(power(x) + 1e-9)
    return level > np.percentile(level, LOW_PERCENTILE) + LOUD_DB


def gap_pieces(loud, spans, margin, piece):
    """Sample ranges of 0.4 s pieces whose frames are `margin` s clear of loud frames and spans.

    Frame f has the window [80f, 80f + 200) and stands for samples [80f, 80f + 80)."""
    m, size = int(margin * RATE), int(piece * RATE)
    start = np.arange(len(loud)) * STEP
    bad = np.zeros(len(loud), bool)
    for f in np.flatnonzero(loud):
        bad |= np.abs(start - start[f]) < m + WINDOW
    for a, b in spans:
        bad |= (start + WINDOW > a - m) & (start < b + m)
    pieces, edges = [], np.flatnonzero(np.diff(np.r_[1, bad.astype(int), 1]))
    for first, stop in zip(edges[::2], edges[1::2]):  # runs of kept frames
        for k in range((stop - first) * STEP // size):
            pieces.append((first * STEP + k * size, first * STEP + (k + 1) * size))
    return pieces


def recordings(folder, sequences):
    """Locate each session clip in its uncut recording; no features are computed here."""
    sessions, _ = admit(p.name for p in Path(folder).glob("*.wav"))
    by_key, out, seen = {s["key"]: s for s in sessions}, [], Counter()
    for path in sorted(Path(sequences).glob("*.wav")):
        label, cat, number = SEQUENCE.fullmatch(path.name).groups()
        session, x = by_key[cat, label, number], samples(path)
        clips = []
        for name in session["names"]:
            clip = samples(Path(folder) / name)
            r, at = locate(clip[HANDLE:-HANDLE], x)
            if r > LOCATED:
                clips.append({"x": clip, "start": at - HANDLE})
                seen[name] += 1
        out.append({"home": session["home"], "cat": cat, "label": label, "x": x, "clips": clips,
                    "spans": [(c["start"], c["start"] + len(c["x"])) for c in clips],
                    "loud": loud_frames(x)})
    if any(n > 1 for n in seen.values()):
        raise ValueError("a clip was located in two recordings")
    return out


def eligible(recs, margin, piece):
    kept = []
    for rec in recs:
        pieces = gap_pieces(rec["loud"], rec["spans"], margin, piece)
        if rec["clips"] and len(pieces) >= MIN_PIECES:
            kept.append({**rec, "pieces": pieces})
    return kept


def counts(kept):
    per_home = Counter(r["home"] for r in kept)
    return {"recordings": len(kept), "clips": sum(len(r["clips"]) for r in kept),
            "cats": len({r["cat"] for r in kept}), "homes": len(per_home),
            "recordings_per_home": sorted(per_home.values()),
            "gap_pieces": sum(len(r["pieces"]) for r in kept),
            "situations": dict(sorted(Counter(r["label"] for r in kept).items()))}


def pair_table(h, rec, g):
    """S[A, B, a, b]: swap accuracy of clips in A against clips in B when A gets gap a, B gap b."""
    p = h @ g.T
    d = p[:, :, None] - p[:, None, :]  # d[i, a, b] = h_i . (g_a - g_b)
    n = len(g)
    table = np.zeros((n, n, n, n))
    for a in range(n):
        for b in range(n):
            if a != b:
                one, two = d[rec == a][:, None], d[rec == b][None, :]
                table[a, b] = ((one > two) + 0.5 * (one == two)).mean((0, 1))
    return table


def aggregate(m, home, mask):
    """Recording pairs -> recordings -> homes (equal weights). Returns overall and per home."""
    with np.errstate(invalid="ignore", divide="ignore"):
        per_rec = np.where(mask.any(1), (m * mask).sum(1) / mask.sum(1), np.nan)
    per_home = {int(h): float(np.nanmean(per_rec[home == h])) for h in np.unique(home)
                if np.isfinite(per_rec[home == h]).any()}
    return (float(np.mean(list(per_home.values()))) if per_home else float("nan")), per_home


def jackknife(value, home, units):
    """value(keep), keep a mask over recordings; delete-one-home 95% t interval, or None
    below 3 contributing homes. Returns the interval and the leave-one-home-out range."""
    if len(units) < 3:
        return None, None
    left = np.array([value(home != u) for u in units])
    half = T975[len(units) - 1] * np.sqrt((len(units) - 1) * left.var())
    estimate = value(np.ones(len(home), bool))
    return [estimate - half, estimate + half], [float(left.min()), float(left.max())]


def swap_test(h, rec, g, home, permutations=PERMUTATIONS, seed=SEED):
    """Both strata, gap vectors shuffled among recordings, home jackknife."""
    table = pair_table(h, rec, g)
    row, col = np.arange(len(g))[:, None], np.arange(len(g))[None, :]
    observed = table[row, col, row, col]
    rng = np.random.default_rng(seed)
    draws = [rng.permutation(len(g)) for _ in range(permutations)]
    out = {}
    for name, mask in (("different_homes", home[:, None] != home[None, :]),
                       ("same_home", (home[:, None] == home[None, :]) & (row != col))):
        estimate, per_home = aggregate(observed, home, mask)
        if not per_home:
            out[name] = None
            continue
        null = np.array([aggregate(table[row, col, d[:, None], d[None, :]], home, mask)[0]
                         for d in draws])
        ci, loo = jackknife(lambda keep: aggregate(observed, home, mask & keep[:, None] & keep)[0],
                            home, list(per_home))
        out[name] = {"homes": len(per_home), "accuracy": estimate,
                     "ci95": ci and [max(0.0, ci[0]), min(1.0, ci[1])],
                     "leave_one_home_out_range": loo,
                     "p": float((1 + np.sum(null >= estimate - 1e-12)) / (1 + permutations)),
                     "null_mean": float(null.mean()), "per_home": per_home}
    return out


def verdict(primary):
    p, (low, high) = primary["p"], primary["ci95"]
    if p <= 0.05 and low > 0.5:
        return "handles represent the recording background"
    if p > 0.05 and high < 0.75:
        return "handles mostly reflect the codec or noise floor; C01, T-9 and PR #26 background controls are weak"
    return "inconclusive"


def db(*segments):
    return 10 * np.log10(np.mean(np.concatenate([s - s.mean() for s in segments]) ** 2) + 1e-9)


def copy_check(recs):
    """Is each handle the same audio as the recording at the located position?"""
    inside = copies = 0
    for rec in recs:
        for c in rec["clips"]:
            for offset in (0, len(c["x"]) - EDGE):
                at = c["start"] + offset
                if 0 <= at and at + EDGE <= len(rec["x"]):
                    inside += 1
                    with np.errstate(invalid="ignore", divide="ignore"):
                        r = np.corrcoef(c["x"][offset:offset + EDGE], rec["x"][at:at + EDGE])[0, 1]
                    copies += bool(r > LOCATED)
    return {"handles": 2 * sum(len(r["clips"]) for r in recs), "inside_recording": inside,
            "copies_r_above_0.999": copies}


def score(kept, permutations=PERMUTATIONS, columns=slice(None)):
    """Features, scaling on the handles, swap test, level description."""
    homes = sorted({r["home"] for r in kept},
                   key=lambda o: (-sum(len(r["clips"]) for r in kept if r["home"] == o), o))
    home = np.array([homes.index(r["home"]) for r in kept])
    rec = np.concatenate([[k] * len(r["clips"]) for k, r in enumerate(kept)])
    h = np.array([summary(c["x"][:EDGE], c["x"][-EDGE:]) for r in kept for c in r["clips"]])
    g = np.array([np.mean([summary(r["x"][a:b]) for a, b in r["pieces"]], 0) for r in kept])
    h, g = h[:, columns], g[:, columns]
    mean, sd = h.mean(0), h.std(0)
    sd[sd == 0] = 1
    result = swap_test((h - mean) / sd, rec, (g - mean) / sd, home, permutations)

    level = np.array([db(c["x"][:EDGE], c["x"][-EDGE:]) for r in kept for c in r["clips"]])
    per_rec = np.array([level[rec == k].mean() - db(*(r["x"][a:b] for a, b in r["pieces"]))
                        for k, r in enumerate(kept)])

    def level_mean(keep):
        return float(np.mean([per_rec[keep & (home == x)].mean() for x in np.unique(home[keep])]))

    ci, loo = jackknife(level_mean, home, list(range(len(homes))))
    result["level_handle_minus_gap_db"] = {"estimate": level_mean(np.ones(len(kept), bool)),
                                           "ci95": ci, "leave_one_home_out_range": loo}
    result["homes"] = [{"id": f"H{x + 1}", "recordings": int(np.sum(home == x)),
                        "clips": int(sum(len(kept[k]["clips"]) for k in np.flatnonzero(home == x))),
                        "gap_pieces": int(sum(len(kept[k]["pieces"]) for k in np.flatnonzero(home == x)))}
                       for x in range(len(homes))]
    for name in ("different_homes", "same_home"):
        per_home = result[name].pop("per_home") if result[name] else {}
        for x, row in enumerate(result["homes"]):
            row[f"{name}_accuracy"] = per_home.get(x)
    return result


def run(folder, sequences, audit=False, permutations=PERMUTATIONS):
    require_catmeows(folder)
    require_sequences(sequences)
    return evaluate(folder, sequences, audit, permutations)


def evaluate(folder, sequences, audit=False, permutations=PERMUTATIONS):
    recs = recordings(folder, sequences)
    kept = {name: eligible(recs, *rule) for name, rule in RULES.items()}
    report = {"recordings": len(recs), "clips_located": sum(len(r["clips"]) for r in recs),
              "loud_frame_share_median": float(np.median([r["loud"].mean() for r in recs])),
              "eligibility": {name: counts(k) for name, k in kept.items()}}
    if len({r["home"] for r in kept["frozen_0.5s_0.4s"]}) < 3:
        return report | {"verdict": "blocked: fewer than 3 eligible homes"}
    if audit:
        return report
    report["handle_copy_check"] = {"all_located": copy_check(recs),
                                   "eligible": copy_check(kept["frozen_0.5s_0.4s"])}
    primary = score(kept["frozen_0.5s_0.4s"], permutations)
    report["primary_different_homes"] = primary.pop("different_homes")
    report["secondary_same_home"] = primary.pop("same_home")
    report |= primary
    sensitivity = score(kept["sensitivity_0.25s_0.4s"], permutations)
    report["sensitivity_margin_0.25s"] = {k: sensitivity[k] for k in
                                          ("different_homes", "same_home", "level_handle_minus_gap_db")}
    report["verdict"] = verdict(report["primary_different_homes"])
    return report


def exploratory(folder, sequences, permutations=PERMUTATIONS):
    """Decided after scoring: the swap without the mean of coefficient 0 (T-9's 25 handle
    features), and how close in-recording handles that are not exact copies come."""
    require_catmeows(folder)
    require_sequences(sequences)
    recs = recordings(folder, sequences)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = np.array([np.corrcoef(c["x"][o:o + EDGE], rec["x"][c["start"] + o:c["start"] + o + EDGE])[0, 1]
                      for rec in recs for c in rec["clips"] for o in (0, len(c["x"]) - EDGE)
                      if 0 <= c["start"] + o and c["start"] + o + EDGE <= len(rec["x"])])
    near = r[~(r > LOCATED)]
    level_free = score(eligible(recs, *RULES["frozen_0.5s_0.4s"]), permutations, slice(1, None))
    return {"handles_not_exact_copies": {"count": len(near),
                                         "r_percentiles_10_50_90": np.percentile(near, [10, 50, 90]).tolist()},
            "without_level_different_homes": level_free["different_homes"],
            "without_level_same_home": level_free["same_home"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("sequences", type=Path)
    parser.add_argument("--audit", action="store_true", help="eligibility counts only")
    parser.add_argument("--exploratory", action="store_true", help="checks decided after scoring")
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/c01_requirements.txt first\n")
    if args.exploratory:
        result = exploratory(args.folder, args.sequences)
    else:
        result = run(args.folder, args.sequences, args.audit)
    print(json.dumps(json.loads(json.dumps(result), parse_float=lambda v: round(float(v), 5)), indent=1))
