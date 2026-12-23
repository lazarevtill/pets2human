"""Exploratory checks for the B01 meow-reply run, decided after scoring (not part of the frozen plan).

    python -I experiments/cat_meow_reply_explore.py DATA_DIR > research/runs/2026-12-23-b01-cat-meow-reply-exploratory.json

X1: within cat, meow share on the second test day minus the first (sound and picture trials together),
exact home sign flip and home bootstrap. X2: do the cats that meow in sound trials also meow in picture
trials? Cats as units, Fisher exact test (homes ignored). X3: does the picture type change meowing, within cat?
The frozen primary test and valence contrast applied to the four silent postures (arch, crouch negative;
approach, roll positive), as a check that meowing can respond to a stimulus in this protocol. Aggregates only.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # our own code folder, not the data folder

import json  # noqa: E402

import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

import cat_meow_reply as m  # noqa: E402


def meow_trials(data_dir):
    """(cat, home, day, meow, 'sound' or 'picture') for primary-eligible cats, plus the visual rows and cat keys."""
    d = Path(data_dir)
    aud = m.read_rows(d / "data_auditory.csv", m.SHA256["data_auditory.csv"])
    vis = m.read_rows(d / "data_visual.csv", m.SHA256["data_visual.csv"])
    cats, _ = m.auditory_cats(aud)
    keys = {(c["cat"], c["home"]) for c in cats}
    trials = [(r["Subject"], r["Household"], r["Test_day"], m.presence(r["Meow"]), kind)
              for kind, rows, known in (("sound", aud, m.VALENCE), ("picture", vis, m.POSTURES)) for r in rows
              if (r["Subject"], r["Household"]) in keys and r["Stim_category"].lower() in known]
    return [t for t in trials if t[3] is not None], vis, keys


def any_meow(trials):
    """Per cat (cat, home): did it meow in any sound trial, and in any picture trial (1 or 0)."""
    out = {}
    for cat, home, _, meow, kind in trials:
        out.setdefault((cat, home), {"sound": 0, "picture": 0})[kind] |= meow
    return out


def main(data_dir):
    trials, vis, keys = meow_trials(data_dir)

    # X1: day 2 minus day 1, cats with trials on both days
    by_cat = {}
    for cat, home, day, meow, _ in trials:
        by_cat.setdefault((cat, home), {}).setdefault(day, []).append(meow)
    both = [(k, v) for k, v in sorted(by_cat.items()) if "1" in v and "2" in v]
    diffs = np.array([np.mean(v["2"]) - np.mean(v["1"]) for _, v in both])
    homes = m.index([k[1] for k, _ in both])
    two, _ = m.home_sign_flip(diffs, homes)
    x1 = {"cats": len(both), "homes": int(homes.max()) + 1,
          "day1_trials_with_meow": [int(sum(sum(v["1"]) for _, v in both)), int(sum(len(v["1"]) for _, v in both))],
          "day2_trials_with_meow": [int(sum(sum(v["2"]) for _, v in both)), int(sum(len(v["2"]) for _, v in both))],
          "mean_day2_minus_day1": round(float(diffs.mean()), 4), "ci95_home_bootstrap": m.home_bootstrap(diffs, homes),
          "exact_home_sign_flip_p_two_sided": m.sig(two)}

    # X2: cats meowing in any sound trial against cats meowing in any picture trial
    per_cat = any_meow(trials)
    table = [[sum(v["sound"] == s and v["picture"] == p for v in per_cat.values()) for p in (1, 0)] for s in (1, 0)]
    odds, p = stats.fisher_exact(table)
    x2 = {"cats": len(per_cat), "sound_yes_picture_yes_no": table[0], "sound_no_picture_yes_no": table[1],
          "odds_ratio": None if not np.isfinite(odds) else round(float(odds), 3), "fisher_p_two_sided": m.sig(p)}
    # X3: within-cat test across the four pictures, cats with one trial of each posture
    pics = {}
    for r in vis:
        kind = r["Stim_category"].lower()
        if (r["Subject"], r["Household"]) in keys and kind in m.POSTURES:
            pics.setdefault((r["Subject"], r["Household"]), {}).setdefault(kind, []).append(m.presence(r["Meow"]))
    ok = [(k, v) for k, v in sorted(pics.items())
          if all(len(v.get(t, [])) == 1 and v[t][0] is not None for t in m.POSTURES)]
    values = np.array([[v[t][0] for t in m.POSTURES] for _, v in ok])  # arch, crouch, approach, roll
    test = m.type_test(values, np.ones_like(values, bool))
    test.pop("dist")
    diffs = m.valence_diffs(values, np.ones_like(values, bool))
    vhomes = m.index([k[1] for k, _ in ok])
    x3 = {"cats": len(ok), "meow_cats_by_posture": dict(zip(m.POSTURES, test["counts"])),
          "exact_p": m.sig(test["p"]), "delta_neg_minus_pos": round(float(diffs.mean()), 4),
          "delta_ci95_home_bootstrap": m.home_bootstrap(diffs, vhomes)}
    return {"exploratory": True, "decided_after_scoring": True, "X1_day2_minus_day1": x1,
            "X2_sound_vs_picture_meowers": x2, "X3_picture_type_within_cat": x3}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(json.dumps(main(sys.argv[1]), indent=2))
