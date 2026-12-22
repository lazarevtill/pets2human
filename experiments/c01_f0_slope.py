"""C01: do food meows rise more than isolation meows within the same cat? Frozen plan:
research/runs/2026-12-22-c01-food-isolation-f0-slope.md

    python -m experiments.c01_f0_slope WAV_DIR

WAV_DIR holds the CatMeows 1.0.2 dataset.zip clips, kept outside Git. The printed JSON is
aggregate only: no file name, cat, owner or session code, F0 track or per-clip value.
"""

import argparse
import json
import wave
from collections import Counter
from itertools import product
from pathlib import Path

from experiments.c01_handle_control import admit, np, peak_db

if np is not None:
    from experiments.cat_identity_one_household import tidy, track

RATE, SEED, DRAWS = 8000, 20261221, 10000
HANDLE, EDGE = 4000, 3200  # C01: 0.5 s documented handles removed; outer 0.4 s is background
GAP_DB, VOICED, MIN_END, SESOI = 20, .5, 3, 1 / 12  # SESOI: one semitone, in octaves


def load(path):
    with wave.open(str(path)) as audio:
        if audio.getparams()[:3] != (1, 2, RATE):
            raise ValueError("expected mono 16-bit 8 kHz audio")
        x = np.frombuffer(audio.readframes(audio.getnframes()), "<i2").astype(float)
    if len(x) - 2 * HANDLE < 400:
        raise ValueError("no usable vocal core between the handles")
    return x[HANDLE:-HANDLE], np.r_[x[:EDGE], x[-EDGE:]]


def measure(core):
    """Voiced-frame fraction, and median log2 F0 of the voiced frames in the last third of the
    core minus that in the first third (NaN with fewer than MIN_END voiced frames at either end)."""
    f0, voiced = track(core)
    centre = np.arange(len(f0)) * 80 + 200
    first, last = voiced & (centre < len(core) / 3), voiced & (centre >= 2 * len(core) / 3)
    if min(first.sum(), last.sum()) < MIN_END:
        return voiced.mean(), np.nan
    return voiced.mean(), np.median(f0[last]) - np.median(f0[first])


def power(x):
    return np.mean((x - x.mean()) ** 2)


def add_noise(core, handles, donor_core):
    """Donor handle audio, repeated to the core's length, at the donor's handle-to-core power ratio."""
    noise = np.resize(handles - handles.mean(), len(core))
    return core + noise * np.sqrt(power(handles) / power(donor_core) * power(core) / power(noise))


def sign_flip(values):
    """Exact one-sided p: share of all 2^H sign patterns whose mean is at least the observed."""
    v = np.asarray(values, float)
    flips = np.array(list(product((1, -1), repeat=len(v)))) @ v / len(v)
    return float(np.mean(flips >= v.mean() - 1e-12))


def contrast(clips, a, b, key):
    """Per cat mean(a) - mean(b), per home the mean of its cats, then the mean over homes."""
    cells = {}
    for c in clips:
        if not np.isnan(c[key]):
            cells.setdefault((c["home"], c["cat"]), {}).setdefault(c["situation"], []).append(c[key])
    homes = {}
    for (home, _), s in sorted(cells.items()):
        if a in s and b in s:
            homes.setdefault(home, []).append(np.mean(s[a]) - np.mean(s[b]))
    v = np.sort([np.mean(d) for d in homes.values()])  # sorted, so the interval can be replayed
    if len(v) == 0:
        return {"cats": 0, "homes": 0}
    draw = np.random.default_rng(SEED).integers(0, len(v), (DRAWS, len(v)))
    drop = [np.delete(v, k).mean() for k in range(len(v))] if len(v) > 1 else [np.nan]
    return {"cats": sum(map(len, homes.values())), "homes": len(v), "estimate": v.mean(),
            "p_one_sided": sign_flip(v), "ci95": np.percentile(v[draw].mean(1), [2.5, 97.5]).tolist(),
            "leave_one_home_out_range": [min(drop), max(drop)], "home_values_sorted": v.tolist()}


def verdict(primary, control):
    low, high = primary["ci95"]
    if high < SESOI:
        return "contradicted"
    if primary["p_one_sided"] <= .05 and low > 0:
        if control.get("homes") and control["p_one_sided"] <= .05 and control["ci95"][0] > 0:
            return "inconclusive"  # isolation background alone reproduces the rise
        return "supported within scope"
    return "inconclusive"


def pseudo_isolation(clips):
    """Each kept F clip of a cat gets the isolation background of the cat's kept I clip at the same
    position (modulo their number), at that clip's handle-to-core power ratio."""
    out = []
    for cat in sorted({c["cat"] for c in clips}):
        food = [c for c in clips if c["cat"] == cat and c["situation"] == "F"]
        alone = [c for c in clips if c["cat"] == cat and c["situation"] == "I"]
        for k, f in enumerate(food):
            donor = alone[k % len(alone)]
            voiced, change = measure(add_noise(f["core"], donor["handles"], donor["core"]))
            out.append({**f, "situation": "P", "voiced": voiced,
                        "change": change if voiced >= VOICED else np.nan})
    return out


def home_mean(clips):
    """Mean over homes of the mean over cats of the clip values (frozen also-reported item 4)."""
    cats, homes = {}, {}
    for c in clips:
        cats.setdefault((c["home"], c["cat"]), []).append(c["change"])
    for (home, _), v in sorted(cats.items()):
        homes.setdefault(home, []).append(np.mean(v))
    return (np.mean([np.mean(v) for v in homes.values()]) if homes else None), len(homes)


def situation_table(clips):
    out = {}
    for s in "BFI":
        group = [c for c in clips if c["situation"] == s]
        kept = [c for c in group if c["kept"]]
        usable = [c["change"] for c in kept if not np.isnan(c["change"])]
        mean, homes = home_mean([c for c in kept if not np.isnan(c["change"])])
        out[s] = {"clips": len(group), "pass_20db": sum(bool(c["gap"] >= GAP_DB) for c in group),
                  "pass_20db_and_voicing": len(kept), "usable_f0_change": len(usable),
                  "mean_voiced_fraction": np.mean([c["voiced"] for c in group]) if group else None,
                  "f0_change_clip_mean": np.mean(usable) if usable else None,
                  "f0_change_clip_median": np.median(usable) if usable else None,
                  "f0_change_home_mean": mean, "homes_with_usable_f0_change": homes}
    return out


def run(folder):
    """Score CatMeows 1.0.2 only: a missing, changed or extra clip stops the run."""
    return evaluate(folder, *admit(folder))


def evaluate(folder, rows, dropped):
    have = Counter((r[3][0], r[1]) for r in rows)
    cats_fi = {cat for cat, s in have if s == "F" and have[cat, "I"]}
    cats_bi = {cat for cat, s in have if s == "B" and have[cat, "I"]}
    clips = []
    for name, situation, home, (cat, _, _) in rows:
        if cat not in cats_fi | cats_bi:
            continue
        core, handles = load(Path(folder) / name)
        voiced, change = measure(core)
        gap = peak_db(core) - peak_db(handles[:EDGE], handles[EDGE:])
        kept = bool(gap >= GAP_DB and voiced >= VOICED)
        clips.append({"situation": situation, "home": home, "cat": cat, "core": core, "handles": handles,
                      "gap": gap, "voiced": voiced, "kept": kept, "change": change if kept else np.nan,
                      "log_duration": np.log(len(core) / RATE) if kept else np.nan})
    fi = [c for c in clips if c["cat"] in cats_fi and c["situation"] in "FI"]
    primary = contrast(fi, "F", "I", "change")
    usable = Counter((c["cat"], c["situation"]) for c in fi if not np.isnan(c["change"]))
    base = [c for c in fi if c["kept"] and usable[c["cat"], "F"] and usable[c["cat"], "I"]]
    control = contrast([c for c in base if c["situation"] == "F"] + pseudo_isolation(base), "F", "P", "change")
    pseudo_n = sum(c["situation"] == "F" for c in base)
    return tidy({
        "admitted": len(rows), "dropped_miscoded_duplicates": dropped,
        "eligible_by_file_name": {"cats_with_F_and_I": len(cats_fi),
                                  "homes": len({r[2] for r in rows if r[3][0] in cats_fi}),
                                  "F_clips": sum(c["situation"] == "F" for c in fi),
                                  "I_clips": sum(c["situation"] == "I" for c in fi),
                                  "cats_with_B_and_I": len(cats_bi),
                                  "homes_B_and_I": len({r[2] for r in rows if r[3][0] in cats_bi})},
        "rules": {"gap_db": GAP_DB, "voiced_fraction": VOICED, "voiced_frames_per_end": MIN_END,
                  "sesoi_octaves": SESOI, "seed": SEED, "bootstrap_draws": DRAWS},
        "verdict": verdict(primary, control) if primary.get("homes") else "blocked: no home left",
        "primary_f0_change_F_minus_I_octaves": primary,
        "noise_control_F_minus_pseudo_I_octaves": {**control, "pseudo_clips_made": pseudo_n},
        "secondary": {
            "log_duration_I_minus_F": contrast(fi, "I", "F", "log_duration"),
            "f0_change_B_minus_I_octaves": contrast(
                [c for c in clips if c["cat"] in cats_bi and c["situation"] in "BI"], "B", "I", "change")},
        "situations_among_F_and_I_cats": situation_table([c for c in clips if c["cat"] in cats_fi])})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/c01_requirements.txt first\n")
    print(json.dumps(run(args.folder), indent=1))
