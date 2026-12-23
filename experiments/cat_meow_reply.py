"""B01, cats: does the call type a cat hears change whether it meows back?
Frozen plan: research/runs/2026-12-23-b01-cat-meow-reply.md (plan commit afbea17).

    python -I experiments/cat_meow_reply.py DATA_DIR > research/runs/2026-12-23-b01-cat-meow-reply.json

DATA_DIR holds data_auditory.csv, data_visual.csv, RAW_auditory.csv and RAW_visual.csv from DataverseNL
doi:10.34894/EYN5Y7 v1.0 (CC BY-NC-ND 4.0), kept outside Git. Only listed columns are kept; the cat-name
column is dropped as each line is parsed. The printed JSON holds aggregates only: no cat, home, recording
or name, and no per-home or per-recording value. No model is fitted.
"""

import csv
import hashlib
import itertools
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import stats

SEED, N_BOOT, N_MC = 20261223, 2_000, 100_000
PLAN_COMMIT = "afbea17"
MIN_MEOWING_CATS, BAND, ALPHA = 6, 0.15, 0.05
TYPES = ("hiss", "yowl", "trill", "purr")  # axis order of every count array
NEG, POS = (0, 1), (2, 3)
VALENCE = {"hiss": "neg", "yowl": "neg", "trill": "pos", "purr": "pos"}  # from the article
POSTURES = ("arch", "crouch", "approach", "roll")
SHA256 = {"data_auditory.csv": "8ca027592968145f02aeac523303cc29511d7606dcddad50d79828218f75aadb",
          "data_visual.csv": "ba2baf406129cd96c43089315ee074e21b6cb17baf904434018df29e74a8aff0",
          "RAW_auditory.csv": "87530350908e13ae5c1e2d3f1bb9264eeef46316fe942b57e62505da3f7c6dfc",
          "RAW_visual.csv": "a2ee82c3477ab23de56d157757c9a835abb2c79cf0cf0ca0629bfcdf16abe7b3"}
KEEP = ("Subject", "Household", "Stim_valence", "Stim_category", "Stim_version", "Stim_order", "Test_day",
        "Meow", "Purr", "Hiss", "Yowl", "Trill")
EPS = 1e-12


def read_rows(path, digest=None):
    """Rows of a semicolon table, keeping only KEEP columns; blank rows are skipped."""
    raw = Path(path).read_bytes()
    if digest and hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"{Path(path).name} is not the pinned file")
    lines = csv.reader(raw.decode("utf-8-sig").splitlines(), delimiter=";")
    keep = [(i, h.strip()) for i, h in enumerate(next(lines)) if h.strip() in KEEP]
    return [{h: row[i].strip() if i < len(row) else "" for i, h in keep} for row in lines if row and row[0].strip()]


def count(text):
    """Non-negative integer cell (decimal comma or point); empty or NA -> None; anything else stops the run."""
    if text.upper() in ("", "NA", "NAN"):
        return None
    value = float(text.replace(",", "."))
    if value < 0 or value != int(value):
        raise ValueError(f"not a count: {text!r}")
    return int(value)


def presence(text):
    """1 if the cat made the sound at least once (value above 0), else 0; empty or NA -> None (amendment 1)."""
    value = count(text)
    return None if value is None else int(value > 0)


def value_tally(rows, column):
    """How many cells are above 1, and the distinct values, for one processed column."""
    values = [count(r[column]) for r in rows]
    return {"cells_above_1": sum(v is not None and v > 1 for v in values),
            "distinct_values": sorted({v for v in values if v is not None})}


def auditory_cats(rows):
    """Eligible cats: one trial per call type with Meow coded (Purr may be missing). Returns (cats, n_left_out)."""
    by_cat = {}
    for row in rows:
        category = row["Stim_category"].lower()
        if category not in VALENCE:
            raise ValueError(f"unknown call type {category!r}")
        if row["Stim_valence"].lower() != VALENCE[category]:
            raise ValueError(f"valence of {category!r} disagrees with the article")
        by_cat.setdefault((row["Subject"], row["Household"]), []).append(row)
    cats, left_out = [], 0
    for (cat, home), trials in sorted(by_cat.items()):
        kinds = [t["Stim_category"].lower() for t in trials]
        meow = [presence(t["Meow"]) for t in trials]
        purr = [presence(t["Purr"]) for t in trials]
        if sorted(kinds) != sorted(TYPES) or None in meow:
            left_out += 1
            continue
        order = [kinds.index(k) for k in TYPES]
        cats.append({"cat": cat, "home": home,
                     "meow": [meow[i] for i in order], "purr": [purr[i] for i in order],
                     "trial_keys": [trial_key(trials[i]) for i in order],
                     "version": [trials[i]["Stim_version"].lower() for i in order],
                     "stim_order": [trials[i]["Stim_order"] for i in order],
                     "day": [trials[i]["Test_day"] for i in order]})
    return cats, left_out


def exact_null(values, avail):
    """Exact null distribution of the four column counts when each cat's labels are permuted over its own
    available trials: a cat with k ones puts them on each k-subset of its available types with equal chance."""
    n = len(values)
    dist = np.zeros((n + 1,) * 4)
    dist[0, 0, 0, 0] = 1.0
    for row, ok in zip(values, avail):
        cols = np.flatnonzero(ok)
        places = list(itertools.combinations(cols, int(np.asarray(row)[cols].sum())))
        new = np.zeros_like(dist)
        for chosen in places:
            dst = tuple(slice(1, None) if j in chosen else slice(None) for j in range(4))
            src = tuple(slice(None, -1) if j in chosen else slice(None) for j in range(4))
            new[dst] += dist[src]
        dist = new / len(places)
    return dist


def spread(counts, n_per_type):
    """S = sum over used types of (share - mean share)^2; counts[j] may be a number or a broadcastable array."""
    shares = [counts[j] / n_per_type[j] for j in range(4) if n_per_type[j] > 0]
    mean = sum(shares) / len(shares)
    return sum((x - mean) ** 2 for x in shares)


def type_test(values, avail):
    """Exact within-cat permutation p for the across-type spread S, plus S and the observed counts."""
    values, avail = np.asarray(values), np.asarray(avail, bool)
    n_per_type = avail.sum(axis=0)
    observed = (values * avail).sum(axis=0)
    dist = exact_null(values, avail)
    grid = np.ogrid[tuple(slice(0, k) for k in dist.shape)]
    s_obs = float(spread(observed.astype(float), n_per_type))
    p = float(dist[np.broadcast_to(spread(grid, n_per_type), dist.shape) >= s_obs - EPS].sum())
    return {"p": p, "S": s_obs, "counts": observed.tolist(), "n_per_type": n_per_type.tolist(), "dist": dist}


def contrast_p(dist, n, weights, observed, two_sided):
    """Exact p for a linear contrast of the shares (counts / n) under a complete-cat null distribution."""
    grid = np.ogrid[tuple(slice(0, k) for k in dist.shape)]
    stat = np.broadcast_to(sum(w * grid[j] / n for j, w in enumerate(weights)), dist.shape)
    obs = sum(w * c / n for w, c in zip(weights, observed))
    hit = np.abs(stat) >= abs(obs) - EPS if two_sided else stat >= obs - EPS
    return float(obs), float(dist[hit].sum())


def valence_diffs(values, avail):
    """Per cat: mean over available negative trials minus mean over available positive trials."""
    values, avail = np.asarray(values, float), np.asarray(avail, bool)
    neg = (values[:, NEG] * avail[:, NEG]).sum(1) / avail[:, NEG].sum(1)
    pos = (values[:, POS] * avail[:, POS]).sum(1) / avail[:, POS].sum(1)
    return neg - pos


def home_bootstrap(diffs, home_idx, seed=SEED, draws=N_BOOT):
    """Percentile 95% interval of the cat-weighted mean, homes drawn with replacement."""
    rng = np.random.default_rng(seed)
    n_homes = int(home_idx.max()) + 1
    picks = rng.integers(0, n_homes, size=(draws, n_homes))
    weights = (picks[:, :, None] == np.arange(n_homes)).sum(axis=1)[:, home_idx]
    boot = weights @ diffs / weights.sum(axis=1)
    return [round(float(x), 4) for x in np.percentile(boot, [2.5, 97.5])]


def home_sign_flip(diffs, home_idx):
    """Exact sign flip with all cats of a home sharing a sign. Returns (two-sided p, one-sided p for > 0)."""
    n_homes = int(home_idx.max()) + 1
    signs = ((np.arange(2 ** n_homes)[:, None] >> np.arange(n_homes)) & 1) * 2 - 1
    stat = (signs[:, home_idx] * diffs).mean(axis=1)
    obs = diffs.mean()
    return float(np.mean(np.abs(stat) >= abs(obs) - EPS)), float(np.mean(stat >= obs - EPS))


def sig(x):
    """Six significant digits, so tiny p-values do not print as 0."""
    return float(f"{x:.6g}")


def index(labels):
    """Dense integer codes for labels, in sorted order."""
    names = sorted(set(labels))
    return np.array([names.index(x) for x in labels])


def monte_carlo_p(values, s_obs, seed=SEED, draws=N_MC):
    """Self-check route: Monte Carlo within-cat permutations of complete rows."""
    rng = np.random.default_rng(seed)
    values = np.asarray(values, np.int8)
    perm = rng.permuted(np.broadcast_to(values, (draws,) + values.shape).copy(), axis=2)
    s = spread(perm.sum(axis=1).T.astype(float), [len(values)] * 4)
    return float((1 + np.sum(s >= s_obs - EPS)) / (1 + draws))


def cochran_q(values):
    values = np.asarray(values, float)
    k, cols, rows = values.shape[1], values.sum(0), values.sum(1)
    total, denom = values.sum(), k * values.sum() - (rows ** 2).sum()
    if denom == 0:
        return None, None
    q = (k - 1) * (k * (cols ** 2).sum() - total ** 2) / denom
    return round(float(q), 4), sig(float(stats.chi2.sf(q, k - 1)))


def verdict(p, loo_ps, delta_ci, meowing_cats, yowl_top, p_without_yowl):
    if meowing_cats < MIN_MEOWING_CATS:
        return "inconclusive (too few meowing cats)"
    if p <= ALPHA and all(x <= ALPHA for x in loo_ps):
        if yowl_top and p_without_yowl > ALPHA:
            return "supported, but not separable from the played yowl being coded as a meow"
        return "supported: call type changes meowing"
    if p > ALPHA and -BAND < delta_ci[0] and delta_ci[1] < BAND:
        return "contradicted within scope"
    return "inconclusive"


def visual_by_cat(rows, cats, column):
    """Per eligible cat: list of 0/1 codes over its visual trials with a known posture."""
    wanted = {(c["cat"], c["home"]) for c in cats}
    out = {}
    for row in rows:
        if row["Stim_category"].lower() not in POSTURES or (row["Subject"], row["Household"]) not in wanted:
            continue
        value = presence(row[column])
        if value is not None:
            out.setdefault((row["Subject"], row["Household"]), []).append(value)
    return out


def trial_key(row):
    """Trial identity within one modality. Never emit the key or join on an unknown field."""
    fields = ("Subject", "Household", "Stim_category", "Stim_version", "Test_day", "Stim_order")
    values = tuple(row.get(field, "").strip() for field in fields)
    if any(v.lower() in ("", "na", "nan") for v in values):
        return None
    return values


def raw_by_trial(processed, raw):
    """Only complete keys appearing exactly once on each side can identify a trial."""
    left = Counter(map(trial_key, processed))
    right = Counter(map(trial_key, raw))
    return {key: row for row in raw if (key := trial_key(row)) is not None and left[key] == right[key] == 1}


def raw_presence(rows, column):
    """Keep a missing match or observation distinct from an observed zero."""
    cells = [[presence(row.get(column, "")) if row is not None else None for row in trials] for trials in rows]
    if any(None in trials for trials in cells):
        return None
    return np.array(cells)


def raw_agreement(processed, raw):
    """Compare presence and count only for a unique trial of the same cat and stimulus."""
    lookup = raw_by_trial(processed, raw)
    out = {}
    for column in ("Meow", "Purr"):
        matched = mismatched = unmatched = above_one = equal = 0
        for row in processed:
            p = presence(row[column])
            hit = lookup.get(trial_key(row))
            if p is None:
                continue
            if hit is None or count(hit.get(column, "")) is None:
                unmatched += 1
                continue
            r = count(hit[column])
            matched += 1
            mismatched += int(p != (r > 0))
            above_one += int(r > 1)
            equal += int(count(row[column]) == r)
        out[column] = {"matched_trials": matched, "mismatches": mismatched, "unmatched": unmatched,
                       "raw_count_above_1": above_one, "processed_equals_raw_count": equal}
    return out


def main(data_dir):
    d = Path(data_dir)
    aud = read_rows(d / "data_auditory.csv", SHA256["data_auditory.csv"])
    vis = read_rows(d / "data_visual.csv", SHA256["data_visual.csv"])
    raw_aud = read_rows(d / "RAW_auditory.csv", SHA256["RAW_auditory.csv"])
    raw_vis = read_rows(d / "RAW_visual.csv", SHA256["RAW_visual.csv"])
    cats, left_out = auditory_cats(aud)
    n = len(cats)
    meow = np.array([c["meow"] for c in cats])
    full = np.ones_like(meow, bool)
    homes = index([c["home"] for c in cats])
    versions = np.array([c["version"] for c in cats])
    meowing_cats = int((meow.sum(1) > 0).sum())
    stopped = meowing_cats < MIN_MEOWING_CATS
    out = {"plan_commit": PLAN_COMMIT, "seed": SEED, "inputs_sha256": SHA256,
           "counts": {"auditory_rows": len(aud), "eligible_cats": n, "cats_left_out": left_out,
                      "homes": int(homes.max()) + 1, "recordings": int(len(set(versions.ravel()))),
                      "cats_per_recording_range": [int(min(np.sum(versions == v) for v in set(versions.ravel()))),
                                                   int(max(np.sum(versions == v) for v in set(versions.ravel())))],
                      "meowing_cats": meowing_cats, "auditory_trials_with_meow": int(meow.sum()),
                      # 3 and 4 pooled; with the meow-trial total the split is still derivable, but no cat is named
                      "cats_by_number_of_meow_trials_0_1_2_3plus": (np.bincount(meow.sum(1), minlength=5)[:4]
                                                                    + [0, 0, 0, int((meow.sum(1) == 4).sum())]).tolist()},
           "stop_rule_met": stopped}

    # Primary
    primary = type_test(meow, full)
    dist = primary.pop("dist")
    diffs = valence_diffs(meow, full)
    delta_obs, delta_p = contrast_p(dist, n, (0.5, 0.5, -0.5, -0.5), primary["counts"], two_sided=True)
    delta_ci = home_bootstrap(diffs, homes)
    loo = [type_test(meow[homes != h], full[homes != h])["p"] for h in range(homes.max() + 1)]
    shares = [c / n for c in primary["counts"]]
    yowl_top = shares[1] >= max(shares)
    no_yowl = full.copy()
    no_yowl[:, 1] = False
    p_without_yowl = type_test(meow, no_yowl)["p"]
    q, q_p = cochran_q(meow)
    out["primary"] = {
        "meow_cats_by_type": dict(zip(TYPES, primary["counts"])), "n_per_type": n,
        "S": sig(primary["S"]), "exact_p": sig(primary["p"]),
        "cochran_q_reference": {"Q": q, "chi2_3df_p": q_p},
        "delta_neg_minus_pos": round(float(diffs.mean()), 4), "delta_exact_p_two_sided": sig(delta_p),
        "delta_ci95_home_bootstrap": delta_ci,
        "leave_one_home_out": {"p_min": sig(min(loo)), "p_max": sig(max(loo)),
                               "sets_with_p_le_0.05": sum(x <= ALPHA for x in loo), "sets": len(loo)},
        "yowl_highest_share": bool(yowl_top), "exact_p_without_yowl": sig(p_without_yowl),
        "verdict": verdict(primary["p"], loo, delta_ci, meowing_cats, yowl_top, p_without_yowl),
        "tests_descriptive_only": stopped,
        "self_check_monte_carlo_p": sig(monte_carlo_p(meow, primary["S"]))}
    assert abs(delta_obs - diffs.mean()) < 1e-9

    # (a) sound trials against silent picture trials
    vis_meow = visual_by_cat(vis, cats, "Meow")
    keys = [(c["cat"], c["home"]) for c in cats]
    has_vis = np.array([k in vis_meow for k in keys])
    a = np.array([meow[i].mean() - np.mean(vis_meow[k]) for i, k in enumerate(keys) if k in vis_meow])
    a_homes = index([c["home"] for c, ok in zip(cats, has_vis) if ok])
    sec_a = {"cats": int(has_vis.sum()), "visual_trials": int(sum(len(vis_meow[k]) for k in keys if k in vis_meow)),
             "visual_trials_with_meow": int(sum(sum(vis_meow[k]) for k in keys if k in vis_meow)),
             "mean_auditory_minus_visual": round(float(a.mean()), 4)}
    if not stopped:
        two, _ = home_sign_flip(a, a_homes)
        sec_a.update({"ci95_home_bootstrap": home_bootstrap(a, a_homes), "exact_home_sign_flip_p_two_sided": sig(two)})
    out["a_sound_vs_picture"] = sec_a

    # (b) purr leakage audit, on eligible cats with Purr coded in all four sound trials
    pcats = [c for c in cats if None not in c["purr"]]
    purr = np.array([c["purr"] for c in pcats])
    pkeys = [(c["cat"], c["home"]) for c in pcats]
    purr_test = type_test(purr, np.ones_like(purr, bool))
    purr_dist = purr_test.pop("dist")
    d_purr, b1_p = contrast_p(purr_dist, len(pcats), (-1 / 3, -1 / 3, -1 / 3, 1), purr_test["counts"], two_sided=False)
    vis_purr = visual_by_cat(vis, pcats, "Purr")
    b2 = np.array([purr[i, 3] - np.mean(vis_purr[k]) for i, k in enumerate(pkeys) if k in vis_purr])
    b2_homes = index([k[1] for k in pkeys if k in vis_purr])
    _, b2_p = home_sign_flip(b2, b2_homes)
    vis_purr_trials = [v for k in pkeys if k in vis_purr for v in vis_purr[k]]
    present = b1_p <= ALPHA and d_purr > 0 and b2.mean() > 0
    raw_lookup = raw_by_trial(aud, raw_aud)
    matched = [[raw_lookup.get(k) for k in c["trial_keys"]] for c in cats]
    b4 = {"trials_without_raw_row": sum(row is None for trials in matched for row in trials)}
    for j, code in enumerate(TYPES):
        column = code.capitalize()
        codes = raw_presence(matched, column)
        if codes is None:
            b4[column] = {"status": "unavailable: incomplete trial matches or missing codes"}
            continue
        test = type_test(codes, full)
        weights = tuple(1.0 if i == j else -1 / 3 for i in range(4))
        diff, p_one = contrast_p(test.pop("dist"), n, weights, test["counts"], two_sided=False)
        b4[column] = {"trials_with_code_by_type_played": dict(zip(TYPES, test["counts"])),
                      "same_type_minus_other_types": round(diff, 4), "exact_p_one_sided": sig(p_one)}
    out["b_purr_leakage"] = {
        "cats": len(pcats), "purr_cats_by_type": dict(zip(TYPES, purr_test["counts"])),
        "b1_purr_trial_minus_other_auditory": round(d_purr, 4), "b1_exact_p_one_sided": sig(b1_p),
        "b2_cats": len(b2), "b2_purr_trial_minus_visual_mean": round(float(b2.mean()), 4),
        "b2_ci95_home_bootstrap": home_bootstrap(b2, b2_homes), "b2_exact_home_sign_flip_p_one_sided": sig(b2_p),
        "b3_visual_trials_with_purr": [int(sum(vis_purr_trials)), len(vis_purr_trials)],
        "b3_non_purr_auditory_trials_with_purr": [int(purr[:, :3].sum()), int(purr[:, :3].size)],
        "reading": "leakage pattern present" if present else "not detected",
        "b4_raw_codes_descriptive": b4}

    # (c) balance
    # positions after 4 are pooled with 4 so no single trial's outcome is shown
    orders = np.array([[o if count(o) is None or count(o) < 4 else "4+" for o in c["stim_order"]] for c in cats])
    days = np.array([c["day"] for c in cats])
    aud_days = {(c["cat"], c["home"], dd) for c in cats for dd in c["day"]}
    vis_days = {(r["Subject"], r["Household"], r["Test_day"]) for r in vis
                if (r["Subject"], r["Household"]) in set(keys) and r["Stim_category"].lower() in POSTURES}
    out["c_balance"] = {
        "type_by_stim_order": {t: {o: int(np.sum(orders[:, j] == o)) for o in sorted(set(orders.ravel()))}
                               for j, t in enumerate(TYPES)},
        "type_by_test_day": {t: {x: int(np.sum(days[:, j] == x)) for x in sorted(set(days.ravel()))}
                             for j, t in enumerate(TYPES)},
        "meow_by_stim_order": {o: [int(meow[orders == o].sum()), int(np.sum(orders == o))] for o in sorted(set(orders.ravel()))},
        "meow_by_test_day": {x: [int(meow[days == x].sum()), int(np.sum(days == x))] for x in sorted(set(days.ravel()))},
        "cat_days_auditory": len(aud_days), "cat_days_visual": len(vis_days),
        "cat_days_with_both": len(aud_days & vis_days)}

    # (d) raw against processed, and amendment 1 tallies and sensitivity line
    out["d_raw_vs_processed"] = {"auditory": raw_agreement(aud, raw_aud), "visual": raw_agreement(vis, raw_vis)}
    out["amendment_1_value_tally"] = {f"{name}_{column}": value_tally(rows, column)
                                      for name, rows in (("auditory", aud), ("visual", vis)) for column in ("Meow", "Purr")}
    raw_meow = raw_presence(matched, "Meow")
    if raw_meow is None:
        out["amendment_1_raw_presence_sensitivity"] = {
            "status": "unavailable: incomplete trial matches or missing meow codes"}
    else:
        raw_primary = type_test(raw_meow, full)
        raw_diffs = valence_diffs(raw_meow, full)
        out["amendment_1_raw_presence_sensitivity"] = {
            "trials_differing_from_processed": int((raw_meow != meow).sum()),
            "meow_cats_by_type": dict(zip(TYPES, raw_primary["counts"])), "exact_p": sig(raw_primary["p"]),
            "delta_neg_minus_pos": round(float(raw_diffs.mean()), 4), "delta_ci95_home_bootstrap": home_bootstrap(raw_diffs, homes)}

    # (e) one recording left out
    ps, deltas = [], []
    for v in sorted(set(versions.ravel())):
        keep = versions != v
        ps.append(type_test(meow, keep)["p"])
        deltas.append(float(valence_diffs(meow, keep).mean()))
    out["e_one_recording_left_out"] = {"sets": len(ps), "p_min": sig(min(ps)), "p_max": sig(max(ps)),
                                       "sets_with_p_le_0.05": sum(x <= ALPHA for x in ps),
                                       "delta_min": round(min(deltas), 4), "delta_max": round(max(deltas), 4),
                                       "descriptive_only": stopped}
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(json.dumps(main(sys.argv[1]), indent=2))
