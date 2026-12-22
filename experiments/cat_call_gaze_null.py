"""B01, cats: is the null gaze response to negative cat calls an informative null?
Frozen plan: research/runs/2026-12-22-ext-cat-call-gaze-null.md (plan commit 59529ac).

    python -m experiments.cat_call_gaze_null DATA_DIR > research/runs/2026-12-22-ext-cat-call-gaze-null.json

DATA_DIR holds data_auditory.csv, data_visual.csv and RAW_auditory.csv from DataverseNL
doi:10.34894/EYN5Y7 v1.0 (CC BY-NC-ND 4.0), kept outside Git. The cat-name column is never kept.
The printed JSON holds aggregates only: no cat, home, recording or name.
"""

import csv
import hashlib
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

SEED, N_BOOT, N_BOOT_LOO = 20261222, 10_000, 2_000
REFERENCE = 1.90  # visual gaze, active postures, negative over positive (Table S8: 1.898)
OFFSET = 1.0  # seconds added before the log, as in the authors' log(x + 1)
PLAN_COMMIT = "59529ac"
SHA256 = {"data_auditory.csv": "8ca027592968145f02aeac523303cc29511d7606dcddad50d79828218f75aadb",
          "data_visual.csv": "ba2baf406129cd96c43089315ee074e21b6cb17baf904434018df29e74a8aff0",
          "RAW_auditory.csv": "87530350908e13ae5c1e2d3f1bb9264eeef46316fe942b57e62505da3f7c6dfc"}
# Category -> (valence, activity), from the article; the table must agree.
AUDITORY = {"hiss": ("neg", "passive"), "yowl": ("neg", "active"),
            "trill": ("pos", "active"), "purr": ("pos", "passive")}
VISUAL = {"arch": ("neg", "active"), "crouch": ("neg", "passive"),
          "approach": ("pos", "active"), "roll": ("pos", "passive")}
KEEP = ("Subject", "Household", "Stim_valence", "Stim_context", "Stim_category", "Stim_version", "Time_att")


def number(text):
    """Decimal comma or point; empty or odd cells become None."""
    try:
        return float(text.strip().replace(",", "."))
    except ValueError:
        return None


def read_rows(path, digest=None):
    """Rows of a semicolon table with only the KEEP columns present in its header."""
    raw = Path(path).read_bytes()
    if digest and hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"{Path(path).name} is not the pinned file")
    lines = csv.reader(raw.decode("utf-8-sig").splitlines(), delimiter=";")
    header = [h.strip() for h in next(lines)]
    keep = [(i, h) for i, h in enumerate(header) if h in KEEP]
    return [{h: row[i].strip() for i, h in keep} for row in lines if row and row[0].strip()]


def trials(rows, design):
    """Eligible trials: numeric gaze in [0, 120]. Stops if a label disagrees with the design."""
    out = []
    for row in rows:
        category = row["Stim_category"].lower()
        if category not in design:
            raise ValueError(f"unknown category {category!r}")
        if (row["Stim_valence"].lower(), row.get("Stim_context", design[category][1]).lower()) != design[category]:
            raise ValueError(f"labels of {category!r} disagree with the article")
        gaze = number(row["Time_att"])
        if gaze is not None and 0 <= gaze <= 120:
            out.append({"cat": row["Subject"], "home": row["Household"], "category": category,
                        "version": row["Stim_version"].lower(), "gaze": gaze})
    return out


def cat_ratios(rows, neg, pos):
    """(cat, home, r) with r = ln((mean gaze to neg + 1) / (mean gaze to pos + 1)); cats lacking a side are left out."""
    by_cat = {}
    for t in rows:
        side = 0 if t["category"] in neg else 1 if t["category"] in pos else None
        if side is not None:
            by_cat.setdefault((t["cat"], t["home"]), ([], []))[side].append(t["gaze"])
    return [(cat, home, float(np.log((np.mean(n) + OFFSET) / (np.mean(p) + OFFSET))))
            for (cat, home), (n, p) in sorted(by_cat.items()) if n and p]


def home_counts(rng, n_homes, draws):
    """How often each home is drawn in each bootstrap replicate (draws x homes)."""
    picks = rng.integers(0, n_homes, size=(draws, n_homes))
    return (picks[:, :, None] == np.arange(n_homes)).sum(axis=1)


def summary(point, boot):
    low, high = np.percentile(boot, [2.5, 97.5])
    return {"ratio": round(float(np.exp(point)), 4), "ci95": [round(float(np.exp(low)), 4), round(float(np.exp(high)), 4)],
            "upper_below_reference": bool(np.exp(high) < REFERENCE), "contains_1": bool(low <= 0 <= high),
            "lower_below_reverse_reference": bool(np.exp(low) < 1 / REFERENCE)}


def home_bootstrap(ratios, draws=N_BOOT, seed=SEED):
    """Cats weighted equally; homes resampled with replacement."""
    homes = sorted({h for _, h, _ in ratios})
    index = np.array([homes.index(h) for _, h, _ in ratios])
    r = np.array([x for _, _, x in ratios])
    total = np.bincount(index, weights=r, minlength=len(homes))
    size = np.bincount(index, minlength=len(homes))
    counts = home_counts(np.random.default_rng(seed), len(homes), draws)
    out = summary(r.mean(), counts @ total / (counts @ size))
    out.update(cats=len(r), homes=len(homes))
    return out


def cat_bootstrap(ratios, draws=N_BOOT, seed=SEED):
    r = np.array([x for _, _, x in ratios])
    picks = np.random.default_rng(seed).integers(0, len(r), size=(draws, len(r)))
    return summary(r.mean(), r[picks].mean(axis=1))


def home_t_interval(ratios):
    """t interval over home means of r (homes weighted equally)."""
    by_home = {}
    for _, h, x in ratios:
        by_home.setdefault(h, []).append(x)
    m = np.array([np.mean(v) for v in by_home.values()])
    half = stats.t.ppf(0.975, len(m) - 1) * m.std(ddof=1) / np.sqrt(len(m))
    return {"ratio": round(float(np.exp(m.mean())), 4),
            "ci95": [round(float(np.exp(m.mean() - half)), 4), round(float(np.exp(m.mean() + half)), 4)],
            "upper_below_reference": bool(np.exp(m.mean() + half) < REFERENCE), "homes": len(m)}


def two_way_bootstrap(rows, neg, pos, draws=N_BOOT, seed=SEED):
    """Resample homes and, within each call type, recordings. Trial weight = home count x recording count."""
    cats = sorted({(t["cat"], t["home"]) for t in rows})
    homes = sorted({h for _, h in cats})
    versions = sorted({(t["category"], t["version"]) for t in rows})
    by_category = {c: [i for i, (cc, _) in enumerate(versions) if cc == c] for c in sorted({c for c, _ in versions})}
    rng = np.random.default_rng(seed)
    hc = home_counts(rng, len(homes), draws)[:, [homes.index(h) for _, h in cats]]  # draws x cats
    vc = np.zeros((draws, len(versions)))
    for idx in by_category.values():
        picks = rng.integers(0, len(idx), size=(draws, len(idx)))
        vc[:, idx] = (picks[:, :, None] == np.arange(len(idx))).sum(axis=1)
    incidence = np.zeros((len(rows), len(cats)))
    for i, t in enumerate(rows):
        incidence[i, cats.index((t["cat"], t["home"]))] = 1
    w = vc[:, [versions.index((t["category"], t["version"])) for t in rows]]  # draws x trials
    gaze = np.array([t["gaze"] for t in rows])
    means = []
    for side in (neg, pos):
        mask = np.array([t["category"] in side for t in rows], dtype=float)
        den = (w * mask) @ incidence
        means.append((((w * mask * gaze) @ incidence) / np.where(den > 0, den, 1), den > 0))
    (n, n_ok), (p, p_ok) = means
    weight = hc * (n_ok & p_ok)
    r = np.log((n + OFFSET) / (p + OFFSET))
    ok = weight.sum(axis=1) > 0
    boot = (weight * r).sum(axis=1)[ok] / weight.sum(axis=1)[ok]
    point = np.mean([x for _, _, x in cat_ratios(rows, neg, pos)])
    out = summary(point, boot)
    out["draws_without_cats"] = int((~ok).sum())
    return out


def exemplar_scores(rows):
    """Recording -> mean of ln(gaze + 1) minus the cat's mean ln(gaze + 1) over its trials."""
    y = {}
    for t in rows:
        y.setdefault(t["cat"], []).append(np.log(t["gaze"] + OFFSET))
    centre = {c: np.mean(v) for c, v in y.items()}
    scores = {}
    for t in rows:
        scores.setdefault((t["category"], t["version"]), []).append(np.log(t["gaze"] + OFFSET) - centre[t["cat"]])
    return {k: float(np.mean(v)) for k, v in scores.items()}


def exemplar_test(scores, group_a, group_b):
    """Exact test: every way to split the recordings of both groups into groups of the same sizes."""
    keys = sorted(k for k in scores if k[0] in group_a | group_b)
    s = np.array([scores[k] for k in keys])
    a = [i for i, k in enumerate(keys) if k[0] in group_a]
    def diff(chosen):
        mask = np.zeros(len(s), bool)
        mask[list(chosen)] = True
        return s[mask].mean() - s[~mask].mean()
    observed = diff(a)
    splits = np.array([diff(c) for c in itertools.combinations(range(len(s)), len(a))])
    return {"recordings": [len(a), len(s) - len(a)], "splits": len(splits),
            "ratio": round(float(np.exp(observed)), 4),
            "p_two_sided": round(float(np.mean(np.abs(splits) >= abs(observed) - 1e-12)), 4),
            "smallest_possible_p": round(2 / len(splits), 4)}


def leave_one_recording_out(rows, neg, pos):
    """Drop one recording of each call type (all combinations); primary again on the rest."""
    versions = {}
    for t in rows:
        versions.setdefault(t["category"], set()).add(t["version"])
    ratios, uppers, cats = [], [], []
    for dropped in itertools.product(*(sorted(v) for _, v in sorted(versions.items()))):
        kept = [t for t in rows if t["version"] not in dropped]
        res = home_bootstrap(cat_ratios(kept, neg, pos), draws=N_BOOT_LOO)
        ratios.append(res["ratio"]), uppers.append(res["ci95"][1]), cats.append(res["cats"])
    return {"sets": len(ratios), "ratio_range": [min(ratios), max(ratios)], "largest_upper": max(uppers),
            "sets_upper_at_or_above_reference": sum(u >= REFERENCE for u in uppers),
            "sets_ratio_above_1": sum(r > 1 for r in ratios), "fewest_cats": min(cats)}


def table_checks(aud, raw, rows_read, vis):
    keyed = {(t["cat"], t["version"]): t["gaze"] for t in raw}
    per_cat = {}
    for t in aud:
        per_cat.setdefault(t["cat"], []).append(t["category"])
    per_version = {}
    for t in aud:
        per_version[(t["category"], t["version"])] = per_version.get((t["category"], t["version"]), 0) + 1
    return {"rows_read": rows_read, "ineligible_rows": rows_read - len(aud), "trials": len(aud), "cats": len(per_cat), "homes": len({t["home"] for t in aud}),
            "recordings": len(per_version), "trials_per_recording": [min(per_version.values()), max(per_version.values())],
            "cats_with_one_trial_per_call_type": sum(sorted(v) == sorted(AUDITORY) for v in per_cat.values()),
            "raw_missing": sum((t["cat"], t["version"]) not in keyed for t in aud),
            "raw_gaze_mismatches": sum(abs(keyed.get((t["cat"], t["version"]), t["gaze"]) - t["gaze"]) > 1e-9 for t in aud),
            "mean_gaze_s": {c: round(float(np.mean([t["gaze"] for t in aud if t["category"] == c])), 2) for c in AUDITORY},
            "share_zero_gaze": round(float(np.mean([t["gaze"] == 0 for t in aud])), 4),
            "visual_trials": len(vis), "visual_cats": len({t["cat"] for t in vis})}


def run(folder):
    folder = Path(folder)
    aud_rows = read_rows(folder / "data_auditory.csv", SHA256["data_auditory.csv"])
    aud = trials(aud_rows, AUDITORY)
    raw = trials(read_rows(folder / "RAW_auditory.csv", SHA256["RAW_auditory.csv"]), AUDITORY)
    vis = trials(read_rows(folder / "data_visual.csv", SHA256["data_visual.csv"]), VISUAL)
    neg, pos = {"hiss", "yowl"}, {"trill", "purr"}
    ratios = cat_ratios(aud, neg, pos)
    primary = home_bootstrap(ratios)
    looked = {c for c in {t["cat"] for t in aud} if any(t["gaze"] > 0 for t in aud if t["cat"] == c)}
    visual_active = home_bootstrap(cat_ratios(vis, {"arch"}, {"approach"}))
    scores = exemplar_scores(aud)
    two_way = two_way_bootstrap(aud, neg, pos)
    out = {
        "plan_commit": PLAN_COMMIT, "seed": SEED, "bootstrap_draws": N_BOOT, "reference_ratio": REFERENCE,
        "offset_s": OFFSET, "inputs_sha256": SHA256,
        "C6_table_checks": table_checks(aud, raw, len(aud_rows), vis),
        "primary": primary,
        "verdict_primary": ("supported within scope: an effect as large as the visual one is excluded"
                            if primary["upper_below_reference"] else
                            "contradicted (falsifier met): the null is uninformative at the visual size"),
        "S1_active_yowl_vs_trill": home_bootstrap(cat_ratios(aud, {"yowl"}, {"trill"})),
        "S1_passive_hiss_vs_purr": home_bootstrap(cat_ratios(aud, {"hiss"}, {"purr"})),
        "S2_exemplars_all": exemplar_test(scores, neg, pos),
        "S2_exemplars_active": exemplar_test(scores, {"yowl"}, {"trill"}),
        "S2_exemplars_passive": exemplar_test(scores, {"hiss"}, {"purr"}),
        "S3_two_way_bootstrap": two_way,
        "C1_visual_active_arch_vs_approach": visual_active,
        "C1_visual_pooled": home_bootstrap(cat_ratios(vis, {"arch", "crouch"}, {"approach", "roll"})),
        "C1_passes": bool(visual_active["ci95"][0] > 1),
        "C2_home_t_interval": home_t_interval(ratios),
        "C3_leave_one_recording_per_type_out": leave_one_recording_out(aud, neg, pos),
        "C4_preregistered_exclusion": home_bootstrap([x for x in ratios if x[0] in looked]),
        "C5_cats_resampled": cat_bootstrap(ratios),
    }
    out["S2_verdict"] = "shown" if out["S2_exemplars_all"]["p_two_sided"] < 0.05 else "not shown"
    out["S3_limits_claim_to_these_recordings"] = not two_way["upper_below_reference"]
    same_measure = visual_active["ratio"]
    out["C1_same_measure_reference"] = {"ratio": same_measure,
                                        "primary_upper_below_it": bool(primary["ci95"][1] < same_measure)}
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(json.dumps(run(sys.argv[1]), indent=1))
