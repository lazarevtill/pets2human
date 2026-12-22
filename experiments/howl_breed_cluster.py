"""T-53: does the howl-reply link to wolf-likeness survive when breed, not dog, is the unit?

Reanalysis of Lehoczki et al. 2023 (doi:10.1038/s42003-023-04450-9, CC BY 4.0), Supplementary
Data 1. Rebuilds the notebook's Reply score, checks it against the published Table S1, then
resamples breeds instead of dogs. Plan: research/runs/2026-12-22-ext-howl-breed-cluster.md.
If the gate fails, the breed analyses run on two exploratory outcomes instead (amendment 2).
Planned secondaries 2 and 3 are not here: the session's training guard blocked them.

Run: python -I experiments/howl_breed_cluster.py MOESM3_CSV --out RESULT_JSON
The input's dog-name column never leaves memory; output holds aggregates and breed names only.
"""

import argparse
import hashlib
import json
import platform
import re
import sys

import numpy as np
import pandas as pd
import scipy
from scipy import optimize

MOESM3_SHA256 = "cb965a52ec3904a21fa98a0a899dc3db940b630872819ad9bc93817aef5ec99a"
SEED = 20261222
DRAWS = 5000
PARTS = ("Solo1", "Chorus", "Solo2")
PUBLISHED = {"estimate": 0.042, "t": 3.050, "loglik": 128.064, "lrt_chi2": 8.565}
FIXED = ["intercept", "rd_sc", "age_sc", "rd_sc:age_sc", "female", "neutered", "female:neutered"]
INTERACTION = FIXED.index("rd_sc:age_sc")


# ---------- data ----------

def variety_key(name):
    return re.sub(r"\s+", " ", re.sub(r"\(.*?\)", "", str(name))).strip().lower()


def breed_key(name):
    """Amendment 1: drop the coat variety after a comma, so the three dachshunds are one breed (Table S4)."""
    return variety_key(name).split(",")[0].strip()


def load(path):
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if digest != MOESM3_SHA256:
        sys.exit(f"MOESM3 digest mismatch: {digest}")
    try:
        df = pd.read_csv(path, sep="\t", decimal=",", na_values=["", "NA", "#N/A"], encoding="utf-8")
    except UnicodeDecodeError:
        df = pd.read_csv(path, sep="\t", decimal=",", na_values=["", "NA", "#N/A"], encoding="latin-1")
    df = df[df["root_dist"].notna()].copy()
    df["dog_id"] = pd.factorize(df["dog"])[0]  # names stay in memory only
    df["breed_key"] = df["breed"].map(breed_key)
    df["variety_key"] = df["breed"].map(variety_key)
    return df.drop(columns=["dog"]), digest


def eligibility(df):
    per_dog = df.groupby("dog_id")["part"].agg(list)
    pairs = df[["breed_key", "root_dist"]].drop_duplicates()
    info = {
        "rows": int(len(df)), "dogs": int(df["dog_id"].nunique()), "breeds": int(df["breed_key"].nunique()),
        "dogs_without_3_parts": int(sum(sorted(p) != sorted(PARTS) for p in per_dog)),
        "duplicate_rows": int(df.drop(columns=["dog_id"]).duplicated().sum()),
        "breed_root_one_to_one": bool(len(pairs) == pairs["breed_key"].nunique() == pairs["root_dist"].nunique()),
        "single_dog_breeds": int((df.groupby("breed_key")["dog_id"].nunique() == 1).sum()),
    }
    info["ok"] = (info["rows"], info["dogs"], info["breeds"]) == (204, 68, 28) and info["breed_root_one_to_one"] \
        and info["dogs_without_3_parts"] == 0
    return info


def pca_items(df):
    """The notebook's 18 behaviour variables after its drops and merges."""
    cols = list(df.columns)
    x = df[cols[cols.index("Bark"):cols.index("Yelp") + 1]].copy()
    x = x.drop(columns=["Touch_speaker", "Other", "Urinate", "Defecate"])
    for new, (a, b) in {"Prox_sound": ("Prox_speaker", "Prox_door"), "Orient_sound": ("Orient_speaker", "Orient_door"),
                        "Growl_sum": ("Growl", "Gorwl-howl"), "Whine_sum": ("Whine", "Whine-howl")}.items():
        x[new] = x[a] + x[b]
        x = x.drop(columns=[a, b])
    return x.drop(columns=["Sit", "Explore_speaker", "Whine_sum", "Bark", "Prox_sound"])


# ---------- psych::principal with GPArotation::oblimin ----------

def oblimin(A, eps=1e-5, maxit=1000):
    """GPArotation::GPFoblq with vgQ.oblimin(gam = 0), started at the identity."""
    k = A.shape[1]
    off = 1 - np.eye(k)

    def vgq(L):
        X = (L ** 2) @ off
        return L * X, np.sum(L ** 2 * X) / 4

    T = np.eye(k)
    L = A @ np.linalg.inv(T).T
    Gq, f = vgq(L)
    G = -(L.T @ Gq @ np.linalg.inv(T)).T
    al, converged = 1.0, False
    for _ in range(maxit + 1):
        Gp = G - T @ np.diag(np.sum(T * G, axis=0))
        s = np.sqrt(np.sum(Gp ** 2))
        if s < eps:
            converged = True
            break
        al *= 2
        for _ in range(11):
            X = T - al * Gp
            Tt = X / np.sqrt(np.sum(X ** 2, axis=0))
            L = A @ np.linalg.inv(Tt).T
            Gqt, ft = vgq(L)
            if f - ft > 0.5 * s ** 2 * al:
                break
            al /= 2
        T, f = Tt, ft
        G = -(L.T @ Gqt @ np.linalg.inv(Tt)).T
    return L, T.T @ T, converged


def unrotated(r, nfactors):
    vals, vecs = np.linalg.eigh(r)
    vals, vecs = vals[::-1], vecs[:, ::-1]
    load = (vecs * np.sqrt(np.maximum(vals, np.finfo(float).eps)))[:, :nfactors]
    return load * np.sign(load[np.abs(load).argmax(axis=0), range(nfactors)])


def principal_oblimin(x, nfactors):
    r = np.corrcoef(x, rowvar=False)
    P, Phi, converged = oblimin(unrotated(r, nfactors))
    order = np.argsort(-np.sum(P ** 2, axis=0), kind="stable")
    P, Phi = P[:, order], Phi[np.ix_(order, order)]
    sign = np.sign(P.sum(axis=0))
    sign[sign == 0] = 1
    return r, P * sign, Phi * np.outer(sign, sign), converged


def reply_score(items, candidate):
    x = items.to_numpy(float)
    r, P, Phi, converged = principal_oblimin(x, 6)
    comp = int(np.abs(P[list(items.columns).index("Howl")]).argmax())
    weights = np.linalg.solve(r, P if candidate == "A" else P @ Phi)
    z = (x - x.mean(axis=0)) / x.std(axis=0, ddof=1)
    loads = {c: round(float(v), 3) for c, v in zip(items.columns, P[:, comp]) if abs(v) >= 0.3}
    return (z @ weights)[:, comp], {"component_rank": comp + 1, "loadings_ge_0.3": loads,
                                    "rotation_converged": converged}


# ---------- models ----------

def zscore(v):
    v = np.asarray(v, float)
    return (v - v.mean()) / v.std(ddof=1)


def design(rd, age, female, neutered):
    rd, age, female, neutered = (np.asarray(v, float) for v in (rd, age, female, neutered))
    return np.column_stack([np.ones(len(rd)), rd, age, rd * age, female, neutered, female * neutered])


def ols(X, y):
    return np.linalg.lstsq(X, y, rcond=None)[0]


def ml_random_intercept(X, Y, equal_resid=False):
    """ML estimate for Y[i, k] = X[i] @ b + u_i + e_ik, u ~ N(0, tau2), e_ik ~ N(0, s2_k).

    This is nlme's lme(random = ~1|dog, weights = varIdent(~1|part), method = "ML") when every
    predictor is constant within dog and every dog has all parts. Then GLS is least squares on a
    weighted part mean, w = V^-1 1 / (1' V^-1 1), and Cov(b) = (X'X)^-1 / (1' V^-1 1)."""
    n, k = Y.shape
    XtX_inv = np.linalg.inv(X.T @ X)
    one = np.ones(k)

    def parts(theta):
        tau2 = np.exp(theta[0])
        s2 = np.exp(np.repeat(theta[1], k) if equal_resid else theta[1:])
        V = tau2 + np.diag(s2)
        Vi = np.linalg.inv(V)
        w = Vi @ one
        b = XtX_inv @ X.T @ (Y @ w) / (one @ w)
        R = Y - (X @ b)[:, None]
        ll = -0.5 * (n * k * np.log(2 * np.pi) + n * np.linalg.slogdet(V)[1] + np.einsum("ij,jk,ik->", R, Vi, R))
        return ll, b, V, one @ w

    start = np.log(np.full(2 if equal_resid else k + 1, Y.var() / 2))
    res = optimize.minimize(lambda t: -parts(t)[0], start, method="Nelder-Mead",
                            options={"xatol": 1e-10, "fatol": 1e-12, "maxiter": 20000, "maxfev": 40000})
    res = optimize.minimize(lambda t: -parts(t)[0], res.x, method="BFGS", options={"gtol": 1e-9})
    ll, b, V, s = parts(res.x)
    return {"coef": b, "se": np.sqrt(np.diag(XtX_inv) / s), "loglik": float(ll), "V": V}


def cluster_bootstrap(X, y, groups, rng, draws=DRAWS):
    """Percentile bootstrap of the interaction, resampling whole groups. Rank-deficient draws are redrawn."""
    labels = np.unique(groups)
    members = [np.flatnonzero(groups == g) for g in labels]
    out, discarded = [], 0
    while len(out) < draws:
        idx = np.concatenate([members[i] for i in rng.integers(0, len(labels), len(labels))])
        if np.linalg.matrix_rank(X[idx]) < X.shape[1]:
            discarded += 1
            continue
        out.append(ols(X[idx], y[idx])[INTERACTION])
    out = np.array(out)
    lo, hi = np.percentile(out, [2.5, 97.5])
    return {"low": float(lo), "high": float(hi), "width": float(hi - lo), "discarded": discarded,
            "share_above_0": float(np.mean(out > 0)), "median": float(np.median(out))}


def breed_permutation(breed_rd, breed_of_dog, age_sc, female, neutered, y, mean, sd, observed, rng):
    """Shuffle root distances among breeds; dogs keep breed, age, sex and neuter status."""
    above = absolute = 0
    for _ in range(DRAWS):
        rd = rng.permutation(breed_rd)[breed_of_dog]
        b = ols(design((rd - mean) / sd, age_sc, female, neutered), y)[INTERACTION]
        above += b >= observed
        absolute += abs(b) >= abs(observed)
    return {"one_sided_p": (1 + above) / (DRAWS + 1), "two_sided_p": (1 + absolute) / (DRAWS + 1)}


# Published Table 1 loadings (Attention, Reply, Standing/moving, Avoiding exit, Owner, Agonistic).
TABLE1 = {
    "Hearing": [0.816, -0.190, -0.023, 0.009, 0.058, 0.001], "Orient_sound": [0.814, -0.052, 0.083, 0.269, -0.149, -0.030],
    "Head tilt": [0.618, -0.023, 0.286, 0.126, -0.117, -0.105], "Explore_lab": [-0.544, -0.122, 0.276, 0.415, -0.213, -0.151],
    "Bark-howl": [-0.112, 0.799, 0.053, 0.105, 0.029, 0.105], "Howl": [-0.071, 0.686, 0.069, 0.048, -0.061, 0.416],
    "Yelp": [0.001, 0.668, 0.057, -0.069, 0.200, -0.288], "Moan": [-0.079, 0.665, 0.011, 0.006, -0.209, -0.192],
    "Lie": [0.002, -0.062, -0.854, 0.016, -0.126, -0.029], "Stand": [0.293, 0.259, 0.737, -0.210, 0.027, 0.037],
    "Move": [-0.437, -0.221, 0.563, 0.332, 0.007, -0.076], "Prox_owner": [0.145, 0.234, -0.468, 0.308, 0.234, -0.048],
    "Orient_exit": [-0.255, -0.026, -0.011, -0.814, -0.134, -0.070], "Prox_exit": [0.017, -0.142, 0.358, -0.681, 0.021, -0.035],
    "Touch_owner": [0.005, 0.072, 0.027, 0.075, 0.798, -0.140], "Orient_owner": [-0.127, -0.133, 0.108, 0.033, 0.774, 0.109],
    "Growl_sum": [-0.075, 0.019, 0.099, 0.032, 0.007, 0.765], "Woof": [0.055, -0.037, -0.055, 0.039, -0.040, 0.726]}
TABLE1_CUMULATIVE_VARIANCE = 0.638


def reference_audit(items, starts=50):
    """Exploratory (amendment 2): does the public table reproduce Table 1, and is the rotation unique?"""
    x = items.to_numpy(float)
    cols = list(items.columns)
    r, P, _, _ = principal_oblimin(x, 6)
    T = np.array([TABLE1[c] for c in cols])
    match = [int(np.argmax([abs(np.corrcoef(P[:, k], T[:, j])[0, 1]) for k in range(6)])) for j in range(6)]
    Pm = P[:, match] * np.sign(np.sum(P[:, match] * T, axis=0))
    vals = np.linalg.eigvalsh(r)[::-1]
    A = unrotated(r, 6)
    criteria = set()
    rng = np.random.default_rng(SEED)
    for _ in range(starts):
        L, _, _ = oblimin(A @ np.linalg.qr(rng.normal(size=(6, 6)))[0])
        criteria.add(round(float(np.sum(L ** 2 * ((L ** 2) @ (1 - np.eye(6)))) / 4), 6))
    worst = np.unravel_index(np.abs(Pm - T).argmax(), T.shape)
    # Rotation-free check (after the independent check): any rotation of the rebuilt components stays in
    # span(A), so Table 1 columns outside that span need different data. Rounding to 3 decimals sets the floor.
    Q = np.linalg.qr(A)[0]
    outside = lambda M: float(np.abs(M - Q @ (Q.T @ M)).max())  # noqa: E731
    M = np.linalg.lstsq(A, T, rcond=None)[0]
    return {"max_abs_loading_diff_vs_table1": float(np.abs(Pm - T).max()),
            "worst_cell": [cols[worst[0]], ["Attention", "Reply", "Standing", "Exit", "Owner", "Agonistic"][worst[1]]],
            "reply_loading_diff_max": float(np.abs(Pm[:, 1] - T[:, 1]).max()),
            "eigenvalue_share_six_components_not_comparable_to_table1": float(vals[:6].sum() / len(cols)),
            "pattern_sum_sq_share_rebuilt": float(np.sum(P ** 2) / len(cols)),
            "pattern_sum_sq_share_from_table1_loadings": float(np.sum(T ** 2) / len(cols)),
            "table1_cumulative_variance": TABLE1_CUMULATIVE_VARIANCE,
            "table1_max_residual_outside_rebuilt_span": outside(T),
            "rounding_floor_rebuilt_loadings_to_3_decimals": outside(np.round(P, 3)),
            "best_linear_map_column_norms": [float(v) for v in np.linalg.norm(np.linalg.inv(M).T, axis=0)],
            "random_starts": starts, "distinct_oblimin_optima": len(criteria)}


def breed_analysis(dogs, y, direction, rd_mean, rd_sd):
    """Dog-level least squares; breed and dog bootstraps, leave-one-breed-out, 30 clusters, breed permutation.
    direction = +1 or -1 is the published sign of the interaction on this outcome's scale."""
    if np.isnan(y).any():
        sys.exit("outcome has missing values; stopping")
    X = design(dogs["rd_sc"], dogs["age_sc"], dogs["female"], dogs["neutered"])
    breeds = dogs["breed_key"].to_numpy()
    observed = float(ols(X, y)[INTERACTION])
    lobo = {}
    for g in np.unique(breeds):
        keep = breeds != g
        lobo[g] = {"dogs": int((~keep).sum()), "root_dist": float(dogs.loc[~keep, "root_dist"].iloc[0]),
                   "estimate": float(ols(X[keep], y[keep])[INTERACTION])}
    breed_ci = cluster_bootstrap(X, y, breeds, np.random.default_rng(SEED))
    dog_ci = cluster_bootstrap(X, y, dogs.index.to_numpy(), np.random.default_rng(SEED))
    flips = sum(direction * v["estimate"] <= 0 for v in lobo.values())
    low, high = sorted((direction * breed_ci["low"], direction * breed_ci["high"]))
    if low > 0 and flips == 0:
        verdict = "stands under breed grouping"
    elif high < 0:
        verdict = "reversal"
    else:
        verdict = "not robust to breed grouping"
    varieties = dogs["variety_key"].to_numpy()
    breed_tab = dogs.groupby("breed_key")["root_dist"].first()
    perm = breed_permutation(breed_tab.to_numpy(), pd.Index(breed_tab.index).get_indexer(breeds), dogs["age_sc"],
                             dogs["female"], dogs["neutered"], direction * y, rd_mean, rd_sd, direction * observed,
                             np.random.default_rng(SEED))
    return {
        "published_direction": direction, "dog_mean_ols_estimate": observed,
        "breed_bootstrap": breed_ci, "dog_bootstrap": dog_ci,
        "width_ratio_breed_to_dog": breed_ci["width"] / dog_ci["width"],
        "lobo_sign_flips": flips, "lobo_min": min(v["estimate"] for v in lobo.values()),
        "lobo_max": max(v["estimate"] for v in lobo.values()),
        "decision_rule_reading": verdict,
        "sensitivity_30_clusters": {
            "clusters": int(len(np.unique(varieties))),
            "breed_bootstrap": cluster_bootstrap(X, y, varieties, np.random.default_rng(SEED)),
            "lobo_sign_flips": int(sum(direction * ols(X[varieties != g], y[varieties != g])[INTERACTION] <= 0
                                       for g in np.unique(varieties)))},
        "control_breed_permutation_in_published_direction": perm,
        "leave_one_breed_out": dict(sorted(lobo.items(), key=lambda kv: kv[1]["estimate"])),
    }


# ---------- run ----------

def run(path):
    df, digest = load(path)
    elig = eligibility(df)
    result = {"input_sha256": digest, "seed": SEED, "draws": DRAWS, "eligibility": elig, "published": PUBLISHED}
    if not elig["ok"]:
        result["stopped"] = "eligibility counts differ from the plan"
        return result

    items = pca_items(df)
    result["pca_items"] = list(items.columns)
    df["rd_sc"], df["age_sc"] = zscore(df["root_dist"]), zscore(df["age"])
    df["female"] = (df["sex"] == sorted(df["sex"].unique())[1]).astype(float)
    df["neutered"] = (df["neuter"] == sorted(df["neuter"].unique())[1]).astype(float)
    rd_mean, rd_sd = df["root_dist"].mean(), df["root_dist"].std(ddof=1)

    # Step 1: reference gate against Table S1.
    gate, chosen = {}, None
    for cand in ("A", "B"):
        reply, info = reply_score(items, cand)
        info.update(score_min=float(reply.min()), rows_at_or_below_minus_1=int((reply <= -1).sum()))
        if np.any(reply <= -1):
            gate[cand] = {**info, "passed": False, "error": "reply <= -1, transform undefined"}
            continue
        df["reply_tr"] = (reply + 1) ** -0.25
        wide = df.pivot(index="dog_id", columns="part", values="reply_tr")[list(PARTS)]
        first = df.drop_duplicates("dog_id").set_index("dog_id").loc[wide.index]
        X = design(first["rd_sc"], first["age_sc"], first["female"], first["neutered"])
        full = ml_random_intercept(X, wide.to_numpy())
        reduced = ml_random_intercept(np.delete(X, INTERACTION, axis=1), wide.to_numpy())
        b, se = full["coef"][INTERACTION], full["se"][INTERACTION]
        passed = round(b, 3) == PUBLISHED["estimate"] and abs(b / se - PUBLISHED["t"]) <= 0.02
        gate[cand] = {**info, "estimate": float(b), "se": float(se), "t": float(b / se),
                      "ci_normal": [float(b - 1.96 * se), float(b + 1.96 * se)], "loglik": full["loglik"],
                      "lrt_chi2": 2 * (full["loglik"] - reduced["loglik"]), "passed": bool(passed),
                      "all_coefficients": dict(zip(FIXED, map(float, full["coef"])))}
        if passed:
            chosen = cand
            break
    result["gate"] = gate
    result["confirmatory"] = chosen is not None
    result["reference_audit_exploratory"] = reference_audit(items)

    dogs = df.groupby("dog_id").agg(rd_sc=("rd_sc", "first"), age_sc=("age_sc", "first"),
                                    female=("female", "first"), neutered=("neutered", "first"),
                                    root_dist=("root_dist", "first"), breed_key=("breed_key", "first"),
                                    variety_key=("variety_key", "first"))
    if chosen:
        df["reply_tr"] = (reply_score(items, chosen)[0] + 1) ** -0.25
        y = df.groupby("dog_id")["reply_tr"].agg(lambda v: v.to_numpy().mean()).loc[dogs.index].to_numpy()
        result["primary"] = breed_analysis(dogs, y, +1, rd_mean, rd_sd)
        result["verdict"] = result["primary"]["decision_rule_reading"]
    else:
        # Amendment 2: exploratory outcomes after the gate failed; verdict fixed at inconclusive.
        df["reply_raw"] = reply_score(items, "A")[0]
        df["reply_pct"] = df[["Howl", "Bark-howl", "Moan", "Yelp"]].sum(axis=1)
        for name, col in (("E1_rebuilt_reply_untransformed", "reply_raw"), ("E2_reply_time_percent", "reply_pct")):
            y = df.groupby("dog_id")[col].agg(lambda v: v.to_numpy().mean()).loc[dogs.index].to_numpy()
            result[name] = breed_analysis(dogs, y, -1, rd_mean, rd_sd)
        result["verdict"] = "inconclusive: reference not reproduced; breed analyses exploratory"
    result["not_run"] = {"secondary_2_breed_intercept": "blocked by the session's training guard",
                         "secondary_3_any_reply_held_out_breeds": "blocked by the session's training guard"}
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("moesm3")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    result = run(args.moesm3)
    result["versions"] = {"python": platform.python_version(), "numpy": np.__version__,
                          "scipy": scipy.__version__, "pandas": pd.__version__}
    with open(args.out, "w") as fh:
        json.dump(result, fh, indent=1, default=float)
        fh.write("\n")
    summary = {k: v for k, v in result.items() if k not in ("published", "pca_items")}
    for v in summary.values():
        if isinstance(v, dict):
            v.pop("leave_one_breed_out", None)
    print(json.dumps(summary, indent=1, default=float))


if __name__ == "__main__":
    main()
