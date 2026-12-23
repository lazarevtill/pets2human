"""T-50 blind reimplementation: puppy whine identity across four days.

Written only from the frozen plan text of PR #50 (commit 19b16fb). Frozen plan of this run:
research/runs/2026-12-23-t50-whine-identity-reimpl.md. Reads the S68 table with a standard-library
XLSX reader. Output is aggregate JSON: no mother names, puppy codes, file names, dates or row values.

    python -I experiments/t50_whine_identity_reimpl.py DATABASE_XLSX OUT.json
"""

import hashlib
import json
import math
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

import numpy as np

SHA256 = "2efd361b49f942568cc4bc3acd7904f3865ebc45cd17a03b098e8e52fe011d5f"
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
T = f"{{{NS['m']}}}t"

ACOUSTIC = ["average_dur_wh", "mean_pitch_vr", "std_deviation_vr", "jitter_local", "shimmer_local",
            "mean_harmonics_to_noise", "entropy_mean", "prop_wh_nlp"]
BEHAVIOUR = ["nbr_wh", "dur_wh", "lat_first_wh"]
INTENSITY = ["mean_intensity_dB"]
FEATURES = ACOUSTIC + BEHAVIOUR + INTENSITY
DAYS = 4
NULL_SEED, BOOT_SEED, LITTER_NULL_SEED = 20261222, 20261223, 20261224
DRAWS, BOOTS = 1000, 2000


# ---------- reading ----------

def _col(ref):
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group(0):
        n = n * 26 + ord(ch) - 64
    return n - 1


def read_xlsx(path):
    """Header and data rows of the first sheet; cells are str, float or None."""
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        shared = []
        if "xl/sharedStrings.xml" in names:
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
                shared.append("".join(t.text or "" for t in si.iter(T)))
        first = ET.fromstring(z.read("xl/workbook.xml")).find("m:sheets", NS).findall("m:sheet", NS)[0]
        rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        target = rels[first.get(REL)].lstrip("/")
        sheet = ET.fromstring(z.read(target if target.startswith("xl/") else "xl/" + target))
    grid = []
    for row in sheet.find("m:sheetData", NS).findall("m:row", NS):
        cells = {}
        for c in row.findall("m:c", NS):
            kind, v = c.get("t"), c.find("m:v", NS)
            if kind == "inlineStr":
                val = "".join(x.text or "" for x in c.iter(T))
            elif v is None or v.text is None:
                val = None
            elif kind == "s":
                val = shared[int(v.text)]
            elif kind in ("str", "e"):
                val = v.text
            else:
                val = float(v.text)
            cells[_col(c.get("r"))] = val
        grid.append(cells)
    width = max((max(r) + 1 for r in grid if r), default=0)
    table = [[r.get(k) for k in range(width)] for r in grid]
    header = [str(h).strip() if h is not None else "" for h in table[0]]
    return header, [r for r in table[1:] if any(x not in (None, "") for x in r)]


def number(x):
    """A finite float, or None when the cell is missing (empty, NA, other text, nan, inf)."""
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 16), b""):
            h.update(b)
    return h.hexdigest()


def load(path):
    """Numbered puppies, litters, days, conditions and raw features. Private codes stay in memory."""
    if sha256(path) != SHA256:
        raise SystemExit("database.xlsx SHA-256 mismatch")
    header, rows = read_xlsx(path)
    col = {h: k for k, h in enumerate(header)}
    recs = []
    for r in rows:
        day = number(r[col["day"]])
        if day not in (1.0, 2.0, 3.0, 4.0):
            raise SystemExit("day outside 1 to 4")
        recs.append(dict(puppy=str(r[col["identity"]]).strip(), mother=str(r[col["mother_name"]]).strip(),
                         day=int(day) - 1, cond=str(r[col["condition"]]).strip(),
                         x={f: number(r[col[f]]) for f in FEATURES}))
    return recs


def structure(recs):
    """Number litters (size, largest first; ties by sorted name) and puppies (litter, then code)."""
    mothers = {}
    for r in recs:
        mothers.setdefault(r["mother"], set()).add(r["puppy"])
    order = sorted(mothers, key=lambda m: (-len(mothers[m]), m))
    puppies = [p for m in order for p in sorted(mothers[m])]
    if len(set(puppies)) != len(puppies):
        raise SystemExit("a puppy appears in two litters")
    pid = {p: k for k, p in enumerate(puppies)}
    litter = np.array([order.index(next(m for m in order if p in mothers[m])) for p in puppies])
    conds = sorted({r["cond"] for r in recs})
    if len(conds) != 4:
        raise SystemExit("expected 4 conditions")
    seen = np.zeros((len(puppies), DAYS), int)
    for r in recs:
        r["pid"] = pid[r["puppy"]]
        r["ci"] = conds.index(r["cond"])
        seen[r["pid"], r["day"]] += 1
    if not (seen == 1).all():
        raise SystemExit("each puppy needs exactly one row per day")
    return len(puppies), litter, conds


# ---------- normalization ----------

def normalize(raw, cell, ddof=0, pooled=False, clip=3.0, rescale=False, cell_mean=None):
    """Centre within cell, divide by the SD of centred values (per feature or pooled), clip, maybe rescale."""
    c = raw.copy()
    for k in np.unique(cell):
        mu = raw[cell == k].mean(0) if cell_mean is None else cell_mean[k]
        c[cell == k] -= mu
    sd = c.std(ddof=ddof) if pooled else c.std(0, ddof=ddof)
    z = c / sd
    if clip is not None:
        z = np.clip(z, -clip, clip)
    if rescale:
        z = z / z.std(0, ddof=ddof)
    return z


def residualize(y, design):
    """Columns of y minus their least-squares fit on design (label-free linear residuals)."""
    beta = np.linalg.lstsq(design, y, rcond=None)[0]
    return y - design @ beta


# ---------- scoring ----------

def cube(z, pid, day, n):
    """Puppy x day x feature array; NaN where the row is not eligible."""
    X = np.full((n, DAYS, z.shape[1]), np.nan)
    X[pid, day] = z
    return X


def fold_parts(X, d, min_rows=2):
    """Test vectors, centroids, the scored puppies and their distance matrix for held-out day d."""
    other = np.delete(X, d, axis=1)
    have = (~np.isnan(other[:, :, 0])).sum(1)
    C = np.nanmean(other, axis=1)  # every puppy has >= 2 eligible days (checked in run)
    test = X[:, d]
    scored = np.flatnonzero(~np.isnan(test[:, 0]) & (have >= min_rows))
    t, c = test[scored], C[scored]
    M = ((t[:, None, :] - c[None, :, :]) ** 2).sum(-1)  # M[a, b] = D(t_a, c_b)
    return scored, M, C, have


def swap_outcomes(M, tol=0.0):
    """Outcome matrix for all scored pairs: 1, 0.5 on a tie, 0."""
    diag = np.diag(M)
    L, R = diag[:, None] + diag[None, :], M + M.T
    tie = (L == R) if tol == 0 else (np.abs(L - R) <= tol * (L + R))
    return np.where(tie, 0.5, (L < R).astype(float)), tie


def pair_tables(X, tol=0.0, min_rows=2):
    """Per fold: S (outcome) and N (count) matrices over puppies, i < j only, plus tie count."""
    n = X.shape[0]
    S, N, ties = np.zeros((DAYS, n, n)), np.zeros((DAYS, n, n)), 0
    for d in range(DAYS):
        scored, M, _, _ = fold_parts(X, d, min_rows)
        O, tie = swap_outcomes(M, tol)
        iu = np.triu_indices(len(scored), 1)
        a, b = scored[iu[0]], scored[iu[1]]
        lo, hi = np.minimum(a, b), np.maximum(a, b)
        S[d, lo, hi], N[d, lo, hi] = O[iu], 1
        ties += int(tie[iu].sum())
    return S, N, ties


def accuracy(S, N, mask=None):
    m = np.ones(S.shape[-2:], bool) if mask is None else mask
    return float((S * m).sum() / (N * m).sum())


def top1(X, all_candidates=False):
    """Credit (1/k for a k-way tie that includes the true puppy) and row count over folds."""
    credit = rows = chance = 0.0
    for d in range(DAYS):
        scored, M, C, have = fold_parts(X, d)
        if all_candidates:
            cand = np.flatnonzero(have >= 2)
            t = X[scored, d]
            M = ((t[:, None, :] - C[cand][None, :, :]) ** 2).sum(-1)
        else:
            cand = scored
        for a, p in enumerate(scored):
            best = M[a].min()
            tied = M[a] == best
            hit = tied[np.flatnonzero(cand == p)[0]]
            got = 1.0 / tied.sum() if hit else 0.0
            credit += got
            rows += 1
            chance += 1.0 / len(cand)
    return credit, rows, chance / rows


def draw_perms(X, groups, rng):
    """One permutation per (group, day), in the given order, of that group's eligible rows."""
    return [rng.permutation(int((~np.isnan(X[members, d, 0])).sum())) for members, d in groups]


def relabel(X, groups, perms):
    """Row of puppy idx[k] goes to puppy idx[perm[k]] within each (group, day)."""
    Y = X.copy()
    for (members, d), perm in zip(groups, perms):
        idx = members[~np.isnan(X[members, d, 0])]
        Y[idx[perm], d] = X[idx, d]
    return Y


def boot_stat(m, S, N):
    """Bootstrap statistics for multiplicity rows m (draws x puppies), each fold x pair weighted once."""
    s, k = S.sum(0), N.sum(0)
    return np.einsum("bi,ij,bj->b", m, s, m) / np.einsum("bi,ij,bj->b", m, k, m)


def boot_stat_pairs(m, S, N):
    """V8: each puppy pair weighted once, using its mean over folds."""
    k = N.sum(0)
    a = np.divide(S.sum(0), k, out=np.zeros_like(k), where=k > 0)
    return np.einsum("bi,ij,bj->b", m, a, m) / np.einsum("bi,ij,bj->b", m, (k > 0).astype(float), m)


def interval(x):
    lo, hi = np.percentile(x, [2.5, 97.5])
    return [float(lo), float(hi)]


def verdict(p, lo, hi):
    if p < 0.05 and lo > 0.5:
        return "supported within scope"
    return "contradicted" if hi < 0.6 else "inconclusive"


# ---------- run ----------

def run(path):
    recs = load(path)
    n, litter, conds = structure(recs)
    elig = [r for r in recs if r["x"]["nbr_wh"] is not None and r["x"]["nbr_wh"] > 0
            and all(r["x"][f] is not None for f in FEATURES)]
    pid = np.array([r["pid"] for r in elig])
    day = np.array([r["day"] for r in elig])
    ci = np.array([r["ci"] for r in elig])
    cell = day * 4 + ci
    raw = {f: np.array([r["x"][f] for r in elig]) for f in FEATURES}
    arm = lambda fs: np.column_stack([raw[f] for f in fs])

    def cell_means_all(fs):  # V10: cell means over every row with the feature present
        out = {}
        for k in np.unique(cell):
            d, c = divmod(k, 4)
            out[k] = np.array([np.mean([r["x"][f] for r in recs if r["day"] == d and r["ci"] == c
                                        and r["x"][f] is not None]) for f in fs])
        return out

    z = {"acoustic": normalize(arm(ACOUSTIC), cell), "behaviour": normalize(arm(BEHAVIOUR), cell),
         "intensity": normalize(arm(ACOUSTIC + INTENSITY), cell)}
    B = np.column_stack([np.ones(len(elig)), z["behaviour"]])
    c2 = residualize(z["acoustic"], B)
    z["after_behaviour"] = c2 / c2.std(0)
    D = np.column_stack([np.ones(len(elig))] + [(day == k).astype(float) for k in (1, 2, 3)]
                        + [(ci == k).astype(float) for k in (1, 2, 3)])
    z["additive"] = normalize(residualize(arm(ACOUSTIC), D), np.zeros(len(elig), int))
    X = {k: cube(v, pid, day, n) for k, v in z.items()}
    if np.bincount(pid, minlength=n).min() < 3:
        raise SystemExit("a puppy has fewer than 3 eligible days")

    same = litter[:, None] == litter[None, :]
    masks = {"all": None, "within": same, "between": ~same}
    obs, tables = {}, {}
    for k, Xk in X.items():
        S, N, ties = pair_tables(Xk)
        tables[k] = (S, N)
        obs[k] = dict(acc=accuracy(S, N), ties=ties, comparisons=int(N.sum()))
    S, N = tables["acoustic"]
    for name in ("within", "between"):
        obs[name] = dict(acc=accuracy(S, N, masks[name]), comparisons=int((N * masks[name]).sum()))
    credit, rows, chance = top1(X["acoustic"])

    # null: within-day relabellings, the same draws for every arm
    rng = np.random.default_rng(NULL_SEED)
    by_day = [(np.arange(n), d) for d in range(DAYS)]
    ge = {k: 0 for k in list(X) + ["between", "top1"]}
    null_primary = []
    for _ in range(DRAWS):
        perms = draw_perms(X["acoustic"], by_day, rng)
        for k, Xk in X.items():
            Y = relabel(Xk, by_day, perms)
            Sn, Nn, _ = pair_tables(Y)
            a = accuracy(Sn, Nn)
            ge[k] += a >= obs[k]["acc"]
            if k == "acoustic":
                null_primary.append(a)
                ge["between"] += accuracy(Sn, Nn, masks["between"]) >= obs["between"]["acc"]
                ge["top1"] += top1(Y)[0] >= credit
    pval = {k: (1 + v) / (DRAWS + 1) for k, v in ge.items()}

    # S2 null: within litter and day
    rng2 = np.random.default_rng(LITTER_NULL_SEED)
    groups = [(np.flatnonzero(litter == L), d) for L in range(litter.max() + 1) for d in range(DAYS)]
    ge_w = 0
    for _ in range(DRAWS):
        Sn, Nn, _ = pair_tables(relabel(X["acoustic"], groups, draw_perms(X["acoustic"], groups, rng2)))
        ge_w += accuracy(Sn, Nn, masks["within"]) >= obs["within"]["acc"]
    pval["within"] = (1 + ge_w) / (DRAWS + 1)

    # bootstrap over puppies, the same draws for every arm
    brng = np.random.default_rng(BOOT_SEED)
    m = np.array([np.bincount(brng.integers(0, n, n), minlength=n) for _ in range(BOOTS)], float)
    boot = {k: boot_stat(m, *tables[k]) for k in X}
    for name in ("within", "between"):
        boot[name] = boot_stat(m, S * masks[name], N * masks[name])

    def block(k, p_key=None):
        lo, hi = interval(boot[k])
        return dict(obs[k], ci95=[lo, hi], p=pval[p_key or k], verdict_rule=verdict(pval[p_key or k], lo, hi))

    per_fold = [float(S[d].sum() / N[d].sum()) for d in range(DAYS)]
    lsizes = np.bincount(litter)
    per_litter = {f"L{L + 1}": dict(size=int(lsizes[L]), acc=accuracy(S, N, same & (litter[:, None] == L)))
                  for L in range(len(lsizes)) if lsizes[L] > 1}

    # edge readings, primary statistic only (V9 on top-1)
    def acc_with(**kw):
        Xv = cube(normalize(arm(ACOUSTIC), cell, **kw), pid, day, n)
        Sv, Nv, _ = pair_tables(Xv)
        return accuracy(Sv, Nv)
    S5, N5, ties5 = pair_tables(X["acoustic"], tol=1e-9)
    S6, N6, _ = pair_tables(X["acoustic"], min_rows=3)
    v9 = top1(X["acoustic"], all_candidates=True)
    Xb10 = cube(normalize(arm(BEHAVIOUR), cell, cell_mean=cell_means_all(BEHAVIOUR)), pid, day, n)
    edge = {
        "V1_pooled_sd": acc_with(pooled=True),
        "V2_ddof1": acc_with(ddof=1),
        "V3_no_clip": acc_with(clip=None),
        "V4_clip_then_rescale": acc_with(rescale=True),
        "V5_tolerance_ties": dict(acc=accuracy(S5, N5), ties=ties5),
        "V6_three_row_centroids_only": dict(acc=accuracy(S6, N6), comparisons=int(N6.sum())),
        "V7_mean_of_fold_accuracies": float(np.mean(per_fold)),
        "V8_pair_weighted_bootstrap_ci95": interval(boot_stat_pairs(m, S, N)),
        "V9_top1_all_candidates": dict(credit=v9[0], rows=v9[1], rate=v9[0] / v9[1], chance=v9[2]),
        "V10_cell_means_all_rows": acc_with(cell_mean=cell_means_all(ACOUSTIC)),
        "V10_behaviour_arm_exploratory": accuracy(*pair_tables(Xb10)[:2]),
    }

    lo, hi = interval(boot["acoustic"])
    primary = dict(obs["acoustic"], ci95=[lo, hi], p=pval["acoustic"], per_fold=per_fold,
                   per_fold_comparisons=[int(N[d].sum()) for d in range(DAYS)],
                   null_mean=float(np.mean(null_primary)), null_max=float(np.max(null_primary)),
                   verdict=verdict(pval["acoustic"], lo, hi))
    within = block("within")
    c2 = block("after_behaviour")
    out = {
        "input": dict(sha256=SHA256, rows=len(recs), eligible_rows=len(elig), puppies=n,
                      litters=int(litter.max() + 1), litter_sizes=sorted(lsizes.tolist(), reverse=True),
                      eligible_rows_per_day=np.bincount(day, minlength=DAYS).tolist(),
                      eligible_cells_day_by_condition=np.bincount(cell, minlength=16).reshape(4, 4).tolist(),
                      condition_order=conds,
                      puppies_by_eligible_days=np.bincount(np.bincount(pid, minlength=n), minlength=5).tolist()),
        "seeds": dict(null=NULL_SEED, bootstrap=BOOT_SEED, litter_null=LITTER_NULL_SEED, draws=DRAWS, boots=BOOTS),
        "primary": primary,
        "S1_top1": dict(credit=credit, rows=rows, rate=credit / rows, chance=chance, p=pval["top1"]),
        "S2_within_litter": dict(within, per_litter=per_litter),
        "S3_between_litter": block("between"),
        "C1_behaviour": dict(block("behaviour"),
                             acoustic_minus_behaviour=obs["acoustic"]["acc"] - obs["behaviour"]["acc"],
                             difference_ci95=interval(boot["acoustic"] - boot["behaviour"])),
        "C2_after_behaviour": c2,
        "R1_with_intensity": block("intensity"),
        "R2_additive_removal": block("additive"),
        "wording": dict(
            individual_not_only_litter=within["p"] < 0.05 and within["ci95"][0] > 0.5,
            arousal_linked_not_excluded=c2["p"] >= 0.05),
        "edge_readings": edge,
    }
    return out


def main(argv):
    if len(argv) != 3:
        raise SystemExit(__doc__)
    out = run(argv[1])
    with open(argv[2], "w") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    p = out["primary"]
    print(f"eligible {out['input']['eligible_rows']} rows, {out['input']['puppies']} puppies, "
          f"{p['comparisons']} comparisons; pairwise {p['acc']:.4f} {p['ci95']}, p {p['p']:.4f}: {p['verdict']}")


if __name__ == "__main__":
    main(sys.argv)
