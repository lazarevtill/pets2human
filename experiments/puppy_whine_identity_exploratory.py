"""Exploratory checks for the puppy whine identity run, chosen AFTER the primary result was seen.
They cannot change the verdict. Plan and results: research/runs/2026-12-22-ext-puppy-whine-identity.md

    python -m experiments.puppy_whine_identity_exploratory DATABASE_XLSX

E1  each acoustic feature alone
E2  analyst pitch settings: how often they repeat per puppy, how well they match alone,
    and the acoustic match after removing their linear part
E3  litter-cluster bootstrap of the primary accuracy, and within-litter accuracy per litter
E4  exact duplicate acoustic rows
E5  the acoustic match after removing the linear part of body weight (rows with a weight)
Aggregate output only.
"""

import json
import sys

from experiments import puppy_whine_identity as study

np = study.np


def main(path, draws=study.NULL_DRAWS, boot=study.BOOT_DRAWS):
    d = study.load(path, extra=["pitch_setting_min", "pitch_setting_max", "weight"])
    puppy, day, cond, litter = d["puppy"], d["day"], d["condition"], d["litter"]
    n = puppy.max() + 1
    rng = np.random.default_rng([study.SEED, 2])
    nulls = study.shuffles(puppy, day, draws, rng)
    acoustic = study.by_cell(d["acoustic"], day, cond)

    def match(x, rows=None, with_p=False):
        rows = np.ones(len(puppy), bool) if rows is None else rows
        acc = study.accuracy(*study.score(x[rows], puppy[rows], day[rows], n)[:2])
        if not with_p:
            return round(float(acc), 4)
        null = [study.accuracy(*study.score(x[rows], p[rows], day[rows], n)[:2]) for p in nulls]
        return {"pairwise_accuracy": round(float(acc), 4), "p": round(study.pvalue(acc, null), 4)}

    out = {"note": "exploratory, chosen after the primary result; cannot change the verdict"}
    out["E1_single_feature"] = {name: match(acoustic[:, [k]]) for k, name in enumerate(study.ACOUSTIC)}

    settings = d["extra"][:, :2]
    per_puppy = [{tuple(r) for r in settings[puppy == p]} for p in range(n)]
    norm_settings = study.by_cell(settings, day, cond)
    out["E2_pitch_settings"] = {
        "puppies_with_one_setting_pair_on_all_days": sum(len(s) == 1 for s in per_puppy),
        "distinct_setting_pairs_in_table": len({tuple(r) for r in settings}),
        "settings_alone": match(norm_settings),
        "acoustic_after_settings": match(study.after_behaviour(acoustic, norm_settings), with_p=True)}

    s, c, _, _ = study.score(acoustic, puppy, day, n)
    sym_s, sym_c = s + s.T, c + c.T
    lit = np.array([litter[puppy == p][0] for p in range(n)])
    accs = []
    for _ in range(boot):
        pick = np.bincount(rng.integers(0, lit.max() + 1, lit.max() + 1), minlength=lit.max() + 1)
        w = pick[lit].astype(float)
        accs.append((w @ sym_s @ w) / (w @ sym_c @ w))
    within = [round(float(sym_s[np.ix_(lit == k, lit == k)].sum() / sym_c[np.ix_(lit == k, lit == k)].sum()), 4)
              for k in range(lit.max() + 1) if (lit == k).sum() > 1]
    out["E3_litter_cluster"] = {"primary_ci95_litters_resampled": study.ci(np.array(accs)),
                                "within_litter_accuracy_per_litter": within}

    raw = d["acoustic"]
    out["E4_duplicates"] = {
        "identical_acoustic_rows": int(len(raw) - len({tuple(r) for r in raw})),
        "same_puppy_value_repeats_per_feature": {
            name: int(sum(len(raw[puppy == p, k]) - len(set(raw[puppy == p, k])) for p in range(n)))
            for k, name in enumerate(study.ACOUSTIC)}}

    weight = d["extra"][:, 2]
    rows = ~np.isnan(weight)
    w_norm = study.by_cell(weight[rows][:, None], day[rows], cond[rows])
    acoustic_w = study.by_cell(d["acoustic"][rows], day[rows], cond[rows])
    same, after = np.full_like(acoustic, np.nan), np.full_like(acoustic, np.nan)
    same[rows], after[rows] = acoustic_w, study.after_behaviour(acoustic_w, w_norm)
    out["E5_body_weight"] = {"rows_with_weight": int(rows.sum()),
                             "acoustic_same_rows": match(same, rows, True),
                             "acoustic_after_weight": match(after, rows, True)}
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(json.dumps(main(sys.argv[1]), indent=1))
