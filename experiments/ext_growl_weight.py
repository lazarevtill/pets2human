"""T-6: does growl formant dispersion predict an unheard dog's body weight? Frozen plan:
research/runs/2026-12-22-ext-growl-formant-weight.md

    python -m experiments.ext_growl_weight WORKBOOK [--out RESULT.json]
    python -m experiments.ext_growl_weight WORKBOOK --describe   # exploratory, added after scoring

WORKBOOK is ESM 1 of 10.1007/s00265-024-03452-9 (Pongracz et al. 2024), kept outside Git.
Only sheet 'acoust' is read. The printed JSON is aggregate only: no rows, dog codes or file names.
Needs experiments/ext_growl_weight_requirements.txt.
"""

import argparse
import hashlib
import json
import re
import zipfile
import xml.etree.ElementTree as ET

import numpy as np
from scipy.stats import spearmanr

SEED, N_BOOT, N_PERM = 20261222, 2000, 2000
SHA256 = "6c270d82459b2aa935a740821af03dc10fde0ed2c48e4087251c124ddf914585"
HEADER = ["sound", "pitchm", "dF", "cl", "dog", "w", "g", "t", "s", "g", "id"]
# Printed in the paper's methods: growl-level mean and SD of f0, dF and length; dog-level weight.
PRINTED = {"pitchm": (122.26, 46.39), "dF": (1113.50, 325.33), "cl": (1.45, 1.23), "w": (18.04, 9.16)}
ARMS = {"dF": ["dF"], "pitch": ["pitchm"], "length": ["cl"], "ridge_all": ["dF", "pitchm", "cl"]}
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def read_sheet(path, name):
    """Rows of one xlsx sheet as lists of strings (None if empty). Standard library only; only the
    shared strings this sheet uses are kept, so text from other sheets is never held."""
    with zipfile.ZipFile(path) as z:
        sheet = next(s for s in ET.fromstring(z.read("xl/workbook.xml")).iter(M + "sheet")
                     if s.get("name") == name)
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        target = next(r.get("Target") for r in rels if r.get("Id") == sheet.get(REL)).lstrip("/")
        target = target if target.startswith("xl/") else "xl/" + target
        rows, needed = [], set()
        for row in ET.fromstring(z.read(target)).iter(M + "row"):
            cells = {}
            for c in row.iter(M + "c"):
                col = 0
                for ch in re.match(r"[A-Z]+", c.get("r")).group():
                    col = col * 26 + ord(ch) - 64
                v = c.find(M + "v")
                if c.get("t") == "inlineStr":
                    cells[col - 1] = "".join(t.text or "" for t in c.iter(M + "t"))
                elif v is not None and c.get("t") == "s":
                    cells[col - 1] = int(v.text)
                    needed.add(int(v.text))
                elif v is not None:
                    cells[col - 1] = v.text
            rows.append(cells)
        strings = {}
        if needed:
            with z.open("xl/sharedStrings.xml") as f:
                i = 0
                for _, el in ET.iterparse(f):
                    if el.tag == M + "si":
                        if i in needed:
                            strings[i] = "".join(t.text or "" for t in el.iter(M + "t"))
                        i += 1
                        el.clear()
    width = max((max(cells) + 1 for cells in rows if cells), default=0)
    # Shared-string cells are the only ints; everything else is text.
    return [[strings[v] if isinstance(v, int) else v for v in map(cells.get, range(width))]
            for cells in rows]


def load(path, verify=True):
    """Growl table and dog table. Stops (raises) on any frozen eligibility check."""
    if verify:
        with open(path, "rb") as f:
            if hashlib.sha256(f.read()).hexdigest() != SHA256:
                raise ValueError("workbook is not the pinned file")
    rows = read_sheet(path, "acoust")
    if rows[0] != HEADER:
        raise ValueError("unexpected acoust header")
    body = [r for r in rows[1:] if r[4] not in (None, "")]  # empty dog cell: footer totals
    dogs = sorted({r[4] for r in body})
    code = {d: i for i, d in enumerate(dogs)}
    num = lambda j: np.array([float(r[j]) for r in body])  # raises on missing or text
    g = {"dog": np.array([code[r[4]] for r in body]), "pitchm": num(1), "dF": num(2), "cl": num(3),
         "w": num(5), "group": np.array([r[6] for r in body]), "test": num(7).astype(int)}
    if verify and (len(body) != 215 or len(dogs) != 56):
        raise ValueError(f"expected 215 growls from 56 dogs, got {len(body)} from {len(dogs)}")
    return g, dog_table(g)


def dog_table(g):
    """One row per dog: weight, test group and the mean of its growls (all, first test, second)."""
    n = int(g["dog"].max()) + 1
    if any(len(set(g[k][g["dog"] == i])) != 1 for k in ("w", "group") for i in range(n)):
        raise ValueError("weight or test group varies within a dog")
    first = np.unique(g["dog"], return_index=True)[1]
    d = {"w": g["w"][first], "group": g["group"][first]}
    for k in ("dF", "pitchm", "cl"):
        d[k] = np.array([g[k][g["dog"] == i].mean() for i in range(n)])
        for t in (1, 2):
            d[f"{k}_t{t}"] = np.array([g[k][(g["dog"] == i) & (g["test"] == t)].mean() for i in range(n)])
    return d


def printed_check(g, d, verify=True):
    """Compare with the paper's printed means and SDs; stop if outside the frozen tolerance."""
    out = {}
    for k, (mean, sd) in PRINTED.items():
        x = d["w"] if k == "w" else g[k]
        obs = (float(x.mean()), float(x.std(ddof=1)), float(x.std(ddof=0)))
        tm, ts = (0.1, 0.1) if k == "w" else (max(0.01 * mean, 0.01), max(0.01 * sd, 0.01))
        ok = abs(obs[0] - mean) <= tm and min(abs(obs[1] - sd), abs(obs[2] - sd)) <= ts
        out[k] = {"printed": [mean, sd], "observed_mean_sd1_sd0": [round(v, 3) for v in obs], "ok": ok}
        if verify and not ok:
            raise ValueError(f"{k} does not match the printed summary: stop at an audit")
    return out


def loo_coefs(X, y, m, alpha=0.0):
    """Leave-one-unit-out fits with multiplicity m (bootstrap copies held out together).
    Features standardized with the training units' weighted mean and SD (n divisor); intercept
    unpenalized; alpha 0 is OLS. Returns raw-scale intercepts (n,) and slopes (n, k)."""
    X = X.reshape(len(y), -1)
    W = m.sum() - m
    sx = (m[:, None] * X).sum(0) - m[:, None] * X
    sy = (m * y).sum() - m * y
    sxx = np.einsum("i,ij,ik->jk", m, X, X) - m[:, None, None] * np.einsum("ij,ik->ijk", X, X)
    sxy = (m[:, None] * X * y[:, None]).sum(0) - (m * y)[:, None] * X
    mu, ybar = sx / W[:, None], sy / W
    S = sxx - W[:, None, None] * np.einsum("ij,ik->ijk", mu, mu)
    Sxy = sxy - W[:, None] * mu * ybar[:, None]
    sd = np.sqrt(np.einsum("ijj->ij", S) / W[:, None])
    Z = S / (sd[:, :, None] * sd[:, None, :]) + alpha * np.eye(X.shape[1])
    b = np.linalg.solve(Z, (Sxy / sd)[..., None])[..., 0] / sd
    return ybar - (mu * b).sum(1), b, ybar


def scores(X, y, m, alpha=0.0, kg=None):
    """Held-out R2 against the training mean, Spearman rho, and R2 on the kg scale."""
    a, b, base = loo_coefs(X, y, m, alpha)
    pred = a + (b * X.reshape(len(y), -1)).sum(1)
    r2 = 1 - (m * (y - pred) ** 2).sum() / (m * (y - base) ** 2).sum()
    out = {"r2": r2, "rho": spearmanr(np.repeat(pred, m.astype(int)), np.repeat(y, m.astype(int))).statistic}
    if kg is not None:
        base_kg = ((m * kg).sum() - m * kg) / (m.sum() - m)
        out["r2_kg"] = 1 - (m * (kg - np.exp(pred)) ** 2).sum() / (m * (kg - base_kg) ** 2).sum()
    return out


def slope(x, y, m):
    xm, ym = (m * x).sum() / m.sum(), (m * y).sum() / m.sum()
    return (m * (x - xm) * (y - ym)).sum() / (m * (x - xm) ** 2).sum()


def ci(values):
    v = np.asarray(values, float)
    v = v[np.isfinite(v)]
    return [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]


def p_upper(null, observed):
    return round((1 + int((np.asarray(null) >= observed).sum())) / (len(null) + 1), 5)


def matrix(d, cols):
    return np.column_stack([d[c] for c in cols])


def analyse(d, g, n_boot=N_BOOT, n_perm=N_PERM, seed=SEED):
    rng = np.random.default_rng(seed)
    n = len(d["w"])
    y, kg, one = np.log(d["w"]), d["w"], np.ones(n)
    boots = rng.integers(0, n, size=(n_boot, n))
    perms = np.array([rng.permutation(n) for _ in range(n_perm)])
    groups = [np.flatnonzero(d["group"] == k) for k in sorted(set(d["group"]))]
    within = []
    for _ in range(n_perm):
        p = np.arange(n)
        for idx in groups:
            p[idx] = rng.permutation(idx)
        within.append(p)

    res, boot_r2 = {"arms": {}}, {}
    for arm, cols in ARMS.items():
        X, alpha = matrix(d, cols), (1.0 if arm == "ridge_all" else 0.0)
        obs = scores(X, y, one, alpha, kg)
        bs = []
        for idx in boots:
            m = np.bincount(idx, minlength=n).astype(float)
            keep = m > 0
            bs.append(scores(X[keep], y[keep], m[keep], alpha, kg[keep]))
        null = [scores(X, y[p], one, alpha)["r2"] for p in perms]
        boot_r2[arm] = np.array([b["r2"] for b in bs])
        res["arms"][arm] = {"features": cols, "alpha": alpha,
                            **{k: round(float(v), 4) for k, v in obs.items()},
                            **{f"{k}_ci95": ci([b[k] for b in bs]) for k in obs},
                            "p_perm_r2": p_upper(null, obs["r2"])}
    for rival in ("pitch", "length", "ridge_all"):
        diff = boot_r2["dF"] - boot_r2[rival]
        res["arms"][rival]["dF_minus_this_r2"] = round(res["arms"]["dF"]["r2"] - res["arms"][rival]["r2"], 4)
        res["arms"][rival]["dF_minus_this_r2_ci95"] = ci(diff)

    b_obs = slope(d["dF"], y, one)
    b_boot = [slope(d["dF"][m > 0], y[m > 0], m[m > 0])
              for m in (np.bincount(i, minlength=n).astype(float) for i in boots)]
    res["slope_log_weight_per_100Hz_dF"] = {"estimate": round(100 * b_obs, 4), "ci95": ci(100 * np.array(b_boot))}

    X = d["dF"][:, None]
    r2 = res["arms"]["dF"]["r2"]
    res["control2_within_group_p"] = p_upper([scores(X, y[p], one)["r2"] for p in within], r2)
    # Control 3: fold model from other dogs' means, applied to each growl of the held-out dog.
    a, b, base = loo_coefs(X, y, one)
    gw = 1 / np.bincount(g["dog"])[g["dog"]]
    yg, pred = y[g["dog"]], a[g["dog"]] + b[g["dog"], 0] * g["dF"]
    res["control3_single_growl_r2"] = round(float(
        1 - (gw * (yg - pred) ** 2).sum() / (gw * (yg - base[g["dog"]]) ** 2).sum()), 4)
    res["control4_one_test"] = {}
    for t in (1, 2):
        Xt = d[f"dF_t{t}"][:, None]
        s = scores(Xt, y, one)
        res["control4_one_test"][f"test{t}"] = {
            "r2": round(float(s["r2"]), 4), "rho": round(float(s["rho"]), 4),
            "p_perm_r2": p_upper([scores(Xt, y[p], one)["r2"] for p in perms], s["r2"])}
    drop = [scores(np.delete(X, i, 0), np.delete(y, i), np.ones(n - 1))["r2"] for i in range(n)]
    res["control5_drop_one_dog_r2"] = [round(float(min(drop)), 4), round(float(max(drop)), 4)]
    return res


def decide(res):
    a = res["arms"]["dF"]
    if a["r2"] > 0 and a["p_perm_r2"] <= 0.05 and a["rho_ci95"][0] > 0:
        verdict = "supported within scope"
    elif a["r2"] <= 0 or a["rho_ci95"][0] <= 0:
        verdict = "contradicted within scope (falsifier met)"
    else:
        verdict = "inconclusive"
    lo, hi = res["slope_log_weight_per_100Hz_dF"]["ci95"]
    direction = "contradicts the classic cue" if lo > 0 else "agrees with the classic cue" if hi < 0 else "unresolved"
    rivals = {}
    for rival in ("pitch", "length"):
        lo, hi = res["arms"][rival]["dF_minus_this_r2_ci95"]
        rivals[rival] = "dF better" if lo > 0 else f"{rival} better" if hi < 0 else "not separated"
    return {"verdict": verdict, "direction": direction, "rivals": rivals}


def repeated_triples(g):
    owners = {}
    for i, t in zip(g["dog"], zip(g["pitchm"], g["dF"], g["cl"])):
        owners.setdefault(t, set()).add(int(i))
    return sum(len(v) > 1 for v in owners.values())


def describe(d):
    """Exploratory, chosen after scoring: plain correlations across dog means, no model fitted."""
    rho = {k: round(float(spearmanr(d[k], d["w"]).statistic), 4) for k in ("dF", "pitchm", "cl")}
    r = float(np.corrcoef(d["dF"], d["pitchm"])[0, 1])
    return {"exploratory": True, "in_sample_spearman_with_weight": rho, "pearson_dF_pitch": round(r, 4)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("workbook")
    ap.add_argument("--out")
    ap.add_argument("--describe", action="store_true", help="exploratory correlations only")
    args = ap.parse_args()
    g, d = load(args.workbook)
    if args.describe:
        return print(json.dumps(describe(d), indent=1))
    out = {"source": "Pongracz et al. 2024, ESM 1, sheet acoust", "sha256": SHA256,
           "growls": int(len(g["dog"])), "dogs": int(len(d["w"])),
           "growls_per_dog": {str(k): int(v) for k, v in zip(*np.unique(np.bincount(g["dog"]), return_counts=True))},
           "dogs_per_test_group": {str(k): int(v) for k, v in zip(*np.unique(d["group"], return_counts=True))},
           "printed_check": printed_check(g, d),
           "acoustic_triples_shared_by_two_dogs": repeated_triples(g),
           "seed": SEED, "n_boot": N_BOOT, "n_perm": N_PERM}
    out.update(analyse(d, g))
    out["decision"] = decide(out)
    text = json.dumps(out, indent=1, ensure_ascii=False)
    print(text)
    if args.out:
        with open(args.out, "w") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
