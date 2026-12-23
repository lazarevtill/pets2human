"""T-97: within the same dog, does the change in the authors' `avoid` score go with a change in growl dF?

    python -I experiments/s180_growl_avoidance.py 265_2024_3452_MOESM1_ESM.xlsx > RESULT.json
    python -I experiments/s180_growl_avoidance.py 265_2024_3452_MOESM1_ESM.xlsx --explore > EXPLORE.json

S180 workbook (Pongrácz, Dobos, Zsilák, Faragó and Ferdinandy 2024, ESM 1, CC BY 4.0): sheet `acoust` for the
growl measures, sheet `data` only for each growl's behaviour scores, dog name, trial and stranger sex. Dogs are the
units; nothing is fitted or tuned. Prints aggregates only: never a dog name, dog code, file name or per-dog value.
Plan: research/runs/2026-12-23-s180-growl-avoidance-within-dog.md
"""

import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

if not __package__:  # run as a script under -I, which keeps the repository off sys.path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.growl_sex_label_audit import HEADER, check_digest, read_workbook

SEED = 20261224
DRAWS, BOOT, CHUNK = 100_000, 10_000, 10_000
BOUND = 0.4  # "no link" if the whole interval lies inside (−0.4, 0.4)
BEH = ("avoid", "stand_wag", "stress", "ocont")
AC = {"dF": 2, "pitchm": 1, "cl": 3}  # column index in `acoust`
SOUND, DOG, GROUP, TEST, SEX = 0, 4, 6, 7, 9  # SEX is the second column named g
WOMAN = 2.0
GROUPS = {"m": 15, "f": 18, "g": 23}
DATA_COLS = [f"{c}{k}" for k in "12" for c in ("sound", "name", "trial", "s_gender")] + \
            [f"{b}_{k}" for k in "12" for b in BEH]


# ---------- loading and validation ----------

def growl_scores(rows, wanted):
    """{sound: (name, trial, s_gender, *behaviour)} from `data`, for the sounds in `wanted`; must be constant."""
    head = rows[0]
    missing = [c for c in DATA_COLS if c not in head]
    if missing:
        raise ValueError(f"data sheet lacks columns {missing}")
    col = {c: head.index(c) for c in DATA_COLS}
    seen = {}
    for r in rows[1:]:
        r = r + [None] * (len(head) - len(r))
        for k in "12":
            sound = r[col[f"sound{k}"]]
            if sound not in wanted:
                continue
            v = (r[col[f"name{k}"]], r[col[f"trial{k}"]], r[col[f"s_gender{k}"]], *(r[col[f"{b}_{k}"]] for b in BEH))
            if not isinstance(v[0], str) or not all(isinstance(x, float) for x in v[1:]):
                raise ValueError("a used data value is missing or not numeric")
            if seen.setdefault(sound, v) != v:
                raise ValueError("a growl's dog, trial, stranger sex or behaviour differs between data rows")
    if len(seen) != len(wanted):
        raise ValueError(f"{len(wanted) - len(seen)} acoust growls are absent from the data sheet")
    return seen


def load(sheets, growls=215, dogs=56, groups=GROUPS):
    """Validate both sheets; return one dict per dog with its group, stranger sexes, scores and growl values."""
    rows = sheets["acoust"]
    if rows[0] != HEADER:
        raise ValueError("acoust header differs from the pinned layout")
    body = [r + [None] * (len(HEADER) - len(r)) for r in rows[1:] if len(r) > DOG and r[DOG] not in (None, "")]
    if not all(isinstance(r[i], float) for r in body for i in (*AC.values(), TEST, SEX)):
        raise ValueError("a used acoust value is missing or not numeric")
    sounds = [r[SOUND] for r in body]
    if len(set(sounds)) != len(sounds):
        raise ValueError("a sound name repeats in acoust")
    beh = growl_scores(sheets["data"], set(sounds))
    pairs = {(r[DOG], beh[r[SOUND]][0]) for r in body}
    if len(pairs) != len({d for d, _ in pairs}) or len(pairs) != len({n for _, n in pairs}):
        raise ValueError("dog names and acoust dog codes do not map one to one")
    raw = {}
    for r in body:
        _, trial, s_gender, *scores = beh[r[SOUND]]
        if trial != r[TEST] or s_gender != r[SEX]:
            raise ValueError("data trial or stranger sex differs from acoust")
        d = raw.setdefault(r[DOG], {"group": r[GROUP], 1.0: [], 2.0: []})
        if d["group"] != r[GROUP]:
            raise ValueError("stranger pairing varies within a dog")
        d[r[TEST]].append((r, tuple(scores)))  # KeyError on an encounter code other than 1 or 2
    if len(body) != growls or len(raw) != dogs:
        raise ValueError(f"expected {growls} growls and {dogs} dogs, got {len(body)} and {len(raw)}")
    out = []
    for d in raw.values():
        entry = {"group": d["group"]}
        for t in (1, 2):
            g = d[float(t)]
            if not 1 <= len(g) <= 2 or len({s for _, s in g}) != 1 or len({r[SEX] for r, _ in g}) != 1:
                raise ValueError("an encounter has no growl or more than 2, or its scores or stranger vary")
            entry[t] = {"sex": g[0][0][SEX], **dict(zip(BEH, g[0][1])),
                        **{k: [r[i] for r, _ in g] for k, i in AC.items()}}
        out.append(entry)
    counts = {k: sum(d["group"] == k for d in out) for k in groups}
    if counts != groups:
        raise ValueError(f"pairing groups {counts} differ from {groups}")
    return out


def diffs(dogs):
    """Per dog, encounter 2 − encounter 1: scores directly, growl measures from each encounter's mean."""
    d = {b: np.array([x[2][b] - x[1][b] for x in dogs]) for b in BEH}
    d.update({k: np.array([np.mean(x[2][k]) - np.mean(x[1][k]) for x in dogs]) for k in AC})
    return d


# ---------- estimator ----------

def rho(x, y):
    """Spearman rho along the last axis (average ranks); nan where a row is constant."""
    rx, ry = rankdata(x, axis=-1), rankdata(y, axis=-1)
    rx = rx - rx.mean(-1, keepdims=True)
    ry = ry - ry.mean(-1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        return (rx * ry).sum(-1) / np.sqrt((rx ** 2).sum(-1) * (ry ** 2).sum(-1))


def pooled(x, y, groups):
    return rho(x, y)


def within(x, y, groups):
    """Dog-count-weighted mean of the within-group rhos (columns keep their group under the resampling below)."""
    return sum(np.sum(groups == g) * rho(x[..., groups == g], y[..., groups == g]) for g in np.unique(groups)) / len(groups)


def resample(groups, rng, n, replace):
    """n rows of dog indices; each column draws only from its own group, with or without replacement."""
    idx = np.empty((n, len(groups)), np.intp)
    for g in np.unique(groups):
        j = np.flatnonzero(groups == g)
        idx[:, j] = rng.choice(j, (n, len(j))) if replace else rng.permuted(np.tile(j, (n, 1)), axis=1)
    return idx


def test(x, y, groups, stat=pooled, seed=SEED, draws=DRAWS, boot=BOOT):
    """Observed stat, two-sided within-group permutation p (y shuffled) and stratified dog-bootstrap interval."""
    obs = float(stat(x, y, groups))
    rng, hits = np.random.default_rng(seed), 0
    for start in range(0, draws, CHUNK):
        idx = resample(groups, rng, min(CHUNK, draws - start), False)
        hits += int(np.sum(np.abs(stat(np.broadcast_to(x, idx.shape), y[idx], groups)) >= abs(obs) - 1e-12))
    rng, vals = np.random.default_rng(seed), []
    for start in range(0, boot, CHUNK):
        idx = resample(groups, rng, min(CHUNK, boot - start), True)
        vals.append(stat(x[idx], y[idx], groups))
    vals = np.concatenate(vals)
    ok = np.isfinite(vals)
    return {"rho": obs, "p_perm": (1 + hits) / (1 + draws), "ci95": [float(v) for v in np.percentile(vals[ok], [2.5, 97.5])],
            "dogs": len(x), "boot_undefined": int((~ok).sum())}


def verdict(p, ci, bound=BOUND):
    inside = -bound < ci[0] and ci[1] < bound
    if p < 0.05 and (ci[0] > 0 or ci[1] < 0):
        return "link, smaller than 0.4" if inside else "link"
    return "no link of |rho| >= 0.4" if inside else "inconclusive"


def holm(ps):
    order = sorted(range(len(ps)), key=ps.__getitem__)
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


def boot_ci(f, groups, seed=SEED, draws=BOOT):
    """95% percentile interval of f(index rows), dogs resampled within their group."""
    vals = f(resample(groups, np.random.default_rng(seed), draws, True))
    return [float(v) for v in np.percentile(vals, [2.5, 97.5])]


def variance_ratio(dogs, k):
    """Control 1 on dogs with 2 growls in both encounters: mean(D²) / s², s² = mean((g1 − g2)²) / 2; about 1 if no encounter signal."""
    two = [x for x in dogs if len(x[1][k]) == 2 and len(x[2][k]) == 2]
    d2 = np.array([(np.mean(x[2][k]) - np.mean(x[1][k])) ** 2 for x in two])
    w2 = np.array([((x[1][k][0] - x[1][k][1]) ** 2 + (x[2][k][0] - x[2][k][1]) ** 2) / 2 for x in two])
    groups = np.array([x["group"] for x in two])
    ratio = lambda i: d2[i].mean(-1) / (w2[i].mean(-1) / 2)
    return {"dogs": len(two), "ratio": float(ratio(np.arange(len(two)))), "ci95": boot_ci(ratio, groups),
            "rms_between_encounter_diff": float(np.sqrt(d2.mean())), "rms_within_encounter_gap": float(np.sqrt(w2.mean()))}


# ---------- analysis ----------

def column_audit(dogs):
    """Descriptive, no acoustics: the four scores over all encounters (2 per dog, so not independent)."""
    m = np.array([[x[t][b] for b in BEH] for x in dogs for t in (1, 2)])
    pear, spear = np.corrcoef(m.T), np.corrcoef(rankdata(m, axis=0).T)
    pairs = [(i, j) for i in range(len(BEH)) for j in range(i + 1, len(BEH))]
    return {"encounters": len(m),
            "mean": dict(zip(BEH, m.mean(0).tolist())), "sd": dict(zip(BEH, m.std(0, ddof=1).tolist())),
            "pearson": {f"{BEH[i]}~{BEH[j]}": float(pear[i, j]) for i, j in pairs},
            "spearman": {f"{BEH[i]}~{BEH[j]}": float(spear[i, j]) for i, j in pairs},
            "dogs_with_equal_scores_between_encounters": {b: int(sum(x[1][b] == x[2][b] for x in dogs)) for b in BEH}}


def analyse(dogs):
    D, groups = diffs(dogs), np.array([x["group"] for x in dogs])
    n_growls = {t: sum(len(x[t]["dF"]) for x in dogs) for t in (1, 2)}
    pattern = {}
    for x in dogs:
        key = f"{len(x[1]['dF'])}+{len(x[2]['dF'])}"
        pattern[key] = pattern.get(key, 0) + 1
    res = {"counts": {"dogs": len(dogs), "growls": sum(n_growls.values()), "growls_encounter_1": n_growls[1],
                      "growls_encounter_2": n_growls[2], "groups": {g: int(np.sum(groups == g)) for g in GROUPS},
                      "growls_per_encounter_pattern": dict(sorted(pattern.items())),
                      "tied_values": {k: int(len(v) - len(np.unique(v))) for k, v in D.items()}}}
    p = test(D["avoid"], D["dF"], groups)
    p["verdict_rule"] = verdict(p["p_perm"], p["ci95"])
    p["ci_inside_bound"] = -BOUND < p["ci95"][0] and p["ci95"][1] < BOUND
    res["primary"] = p
    res["verdict"] = p["verdict_rule"]

    mixed = groups == "g"
    flip = np.array([1.0 if x[2]["sex"] == WOMAN else -1.0 for x in dogs])[mixed]  # woman − man
    sec = {"1_pitch_vs_avoid": test(D["avoid"], D["pitchm"], groups),
           "2_length_vs_avoid": test(D["avoid"], D["cl"], groups),
           "3_dF_vs_stress": test(D["stress"], D["dF"], groups),
           "4_dF_vs_stand_wag": test(D["stand_wag"], D["dF"], groups),
           "5_dF_vs_ocont": test(D["ocont"], D["dF"], groups),
           "6_mixed_dogs_woman_minus_man": test(flip * D["avoid"][mixed], flip * D["dF"][mixed], groups[mixed])}
    sec["6_mixed_dogs_woman_minus_man"]["mean_woman_minus_man"] = {
        "avoid": float(np.mean(flip * D["avoid"][mixed])), "dF": float(np.mean(flip * D["dF"][mixed]))}
    for key, adj in zip(sec, holm([v["p_perm"] for v in sec.values()])):
        sec[key]["p_holm_over_6"] = adj
    res["secondaries"] = sec

    loo = np.array([rho(np.delete(D["avoid"], i), np.delete(D["dF"], i)) for i in range(len(dogs))])
    both2 = np.array([len(x[1]["dF"]) == 2 and len(x[2]["dF"]) == 2 for x in dogs])
    order = {}
    for k in ("avoid", "dF"):
        order[k] = {"all": {"mean_2_minus_1": float(D[k].mean()),
                            "ci95": boot_ci(lambda i, v=D[k]: v[i].mean(-1), groups)}}
        for g in GROUPS:
            v = D[k][groups == g]
            order[k][g] = {"mean_2_minus_1": float(v.mean()),
                           "ci95": boot_ci(lambda i, v=v: v[i].mean(-1), np.zeros(len(v)))}
    res["controls"] = {
        "1_encounter_signal": {k: variance_ratio(dogs, k) for k in AC},
        "3_leave_one_dog_out": {"rho_min": float(loo.min()), "rho_max": float(loo.max()),
                                "sign_flips": int(np.sum(np.sign(loo) != np.sign(p["rho"])))},
        "4_two_growls_both_encounters": test(D["avoid"][both2], D["dF"][both2], groups[both2]),
        "5_order": order,
        "6_within_group_rho": {**test(D["avoid"], D["dF"], groups, stat=within),
                               "per_group": {g: float(rho(D["avoid"][groups == g], D["dF"][groups == g])) for g in GROUPS}},
    }
    res["column_audit"] = column_audit(dogs)
    return res


def pearson(x, y, groups):
    x = x - x.mean(-1, keepdims=True)
    y = y - y.mean(-1, keepdims=True)
    return (x * y).sum(-1) / np.sqrt((x ** 2).sum(-1) * (y ** 2).sum(-1))


def explore(dogs):
    """Exploratory, chosen after scoring: how fragile is the bound on the primary interval, and does the rank
    transform matter? Fisher-z interval for Spearman rho (SE sqrt(1.06 / (n − 3))), an unstratified dog
    bootstrap, and Pearson r of the raw differences with the same permutation and bootstrap. Then: is the
    encounter-2 dF drop present both in dogs whose avoid score rose and in dogs whose score fell?"""
    D, groups = diffs(dogs), np.array([x["group"] for x in dogs])
    r, n = float(rho(D["avoid"], D["dF"])), len(dogs)
    half = 1.96 * np.sqrt(1.06 / (n - 3))
    one = np.zeros(n)
    vals = rho(D["avoid"][idx := resample(one, np.random.default_rng(SEED), BOOT, True)], D["dF"][idx])
    rose = D["avoid"] > 0  # no ties at 0 (every dog's two scores differ)
    split = {}
    for name, m in (("avoid_rose", rose), ("avoid_fell", ~rose)):
        v = D["dF"][m]
        split[name] = {"dogs": int(m.sum()), "mean_dF_2_minus_1": float(v.mean()),
                       "ci95": boot_ci(lambda i, v=v: v[i].mean(-1), groups[m]),
                       "groups": {g: int(np.sum(groups[m] == g)) for g in GROUPS}}
    return {"primary_rho": r, "dF_change_by_avoid_direction": split,
            "fisher_z_ci95": [float(np.tanh(np.arctanh(r) - half)), float(np.tanh(np.arctanh(r) + half))],
            "unstratified_bootstrap_ci95": [float(v) for v in np.percentile(vals, [2.5, 97.5])],
            "pearson_raw_differences": test(D["avoid"], D["dF"], groups, stat=pearson)}


def _round(x):
    if isinstance(x, float):
        return round(x, 4)
    if isinstance(x, dict):
        return {k: _round(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_round(v) for v in x]
    return x


def main(argv):
    check_digest(argv[1])
    dogs = load(read_workbook(argv[1]))
    if "--explore" in argv:
        json.dump({"exploratory": "chosen after scoring", "seed": SEED, **_round(explore(dogs))}, sys.stdout, indent=1)
        print()
        return
    res = {"source": "S180 ESM 1, sheets acoust and data", "seed": SEED, "draws": DRAWS, "boot": BOOT,
           "orientation": "encounter 2 minus encounter 1 (secondary 6: woman minus man)", **_round(analyse(dogs))}
    json.dump(res, sys.stdout, indent=1, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main(sys.argv)
