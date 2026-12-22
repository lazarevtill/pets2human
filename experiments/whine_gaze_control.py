"""B01 whine against control: do dogs look longer toward the hidden speaker after whines,
dog by dog? Frozen plan: research/runs/2026-12-22-ext-whine-gaze-control.md

    python -m experiments.whine_gaze_control S1_DATA.xlsx   # score once, print aggregate JSON
    python -m experiments.whine_gaze_control --simulate      # minimum detectable effect, no data

S1_DATA.xlsx is S1 Data of 10.1371/journal.pone.0152920 (CC BY 4.0), kept outside Git.
Only sheet 'Behavior' is read; 'Cortisol' is never opened. Dog IDs never leave this script.
"""

import argparse
import hashlib
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict

import numpy as np

SHA256 = "e748b9e3261a9a9332ce536c265b84ccd5bfa5671583995c0277f66c1e36acd7"
SEED, BOOT = 20261222, 10_000
OUTCOMES = ("Look_Speaker", "Prox_fence", "Stress_B")  # Holm family; gaze is primary
CONDITIONS = ("Familiar", "Stranger", "Control")
PUBLISHED_SD = 2.469 * 4  # SE of the paper's whine-control beta times sqrt(16 dogs), in seconds
MDE_DZ = 0.95  # frozen plan: 80% power, normal differences, alpha 0.05/3 (--simulate)
GRID = np.round(np.arange(0.30, 1.31, 0.05), 2)
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}


def read_sheet(path, sheet="Behavior", verify=True):
    """Rows of one worksheet as dicts keyed by the header row. Standard library only."""
    with open(path, "rb") as f:
        raw = f.read()
    if verify and hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("not the pinned S1 Data file")
    with zipfile.ZipFile(path) as z:
        book = ET.fromstring(z.read("xl/workbook.xml"))
        rid = next(s.get(f"{{{NS['r']}}}id") for s in book.find("m:sheets", NS) if s.get("name") == sheet)
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        target = next(r.get("Target") for r in rels if r.get("Id") == rid).lstrip("/")
        target = target if target.startswith("xl/") else "xl/" + target
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            shared = ["".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t"))
                      for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS)]
        grid = []
        for row in ET.fromstring(z.read(target)).find("m:sheetData", NS):
            cells = {}
            for c in row:
                v = c.find("m:v", NS)
                text = None if v is None else v.text
                if c.get("t") == "s":
                    text = shared[int(text)]
                elif c.get("t") == "inlineStr":
                    text = "".join(t.text or "" for t in c.iter(f"{{{NS['m']}}}t"))
                cells[re.match(r"[A-Z]+", c.get("r")).group()] = text
            grid.append(cells)
    header = grid[0]
    return [{header[k]: v for k, v in r.items() if k in header} for r in grid[1:] if any(r.values())]


def by_dog(rows, outcome):
    """{dog: {condition: (session, value)}}; stops unless each dog has all three conditions once."""
    table = defaultdict(dict)
    for r in rows:
        cond, session, value = r["Conditions"].strip(), int(r["Session"]), float(r[outcome])
        if cond not in CONDITIONS or session not in (1, 2, 3) or not value >= 0:
            raise ValueError(f"unexpected row: {cond}, {session}, {outcome}")
        if (cond == "Control") != r["Type"].strip().startswith("Artificial"):
            raise ValueError("Type and Conditions disagree")
        if cond in table[r["ID"]]:
            raise ValueError("a dog has a condition twice")
        table[r["ID"]][cond] = (session, value)
    for dog in table.values():
        if set(dog) != set(CONDITIONS) or sorted(s for s, _ in dog.values()) != [1, 2, 3]:
            raise ValueError("a dog lacks a condition or a session")
    return dict(table)


def contrast(table, a=("Familiar", "Stranger"), b=("Control",), centre=None):
    """Per-dog mean of conditions a minus mean of conditions b, in a fixed dog order.
    centre maps session to a value subtracted first (the session-centred check)."""
    c = centre or {1: 0.0, 2: 0.0, 3: 0.0}
    val = lambda dog, k: dog[k][1] - c[dog[k][0]]
    return np.array([np.mean([val(d, k) for k in a]) - np.mean([val(d, k) for k in b])
                     for _, d in sorted(table.items())])


def sign_flip_p(d):
    """Exact two-sided sign-flip p over all 2^n patterns."""
    d = np.asarray(d, float)
    signs = 1 - 2 * ((np.arange(2 ** len(d))[:, None] >> np.arange(len(d))) & 1)
    return float(np.mean(np.abs(signs @ d) >= abs(d.sum()) - 1e-9))


def sign_flip_p_batch(D, signs):
    """Exact sign-flip p for each column of D (n x k), for the simulation."""
    return np.mean(np.abs(signs @ D) >= np.abs(D.sum(0)) - 1e-9, axis=0)


def slot_p(table):
    """Design check: exact two-sided p when only the control's session is random.
    Each dog's three session values stay fixed; the control falls in each slot with
    probability 1/3 (the whines enter symmetrically). Meet in the middle over 3^n."""
    options = []
    for _, dog in sorted(table.items()):
        v = {s: x for s, x in dog.values()}
        options.append([np.mean([v[t] for t in (1, 2, 3) if t != s]) - v[s] for s in (1, 2, 3)])
    obs = sum(np.mean([dog[k][1] for k in ("Familiar", "Stranger")]) - dog["Control"][1]
              for _, dog in sorted(table.items()))

    def sums(opts):
        out = np.zeros(1)
        for o in opts:
            out = (out[:, None] + np.array(o)[None, :]).ravel()
        return out
    half = len(options) // 2
    a, b = sums(options[:half]), np.sort(sums(options[half:]))
    t = abs(obs) - 1e-9
    hits = (len(b) - np.searchsorted(b, t - a, "left")) + np.searchsorted(b, -t - a, "right")
    return float(hits.sum() / (len(a) * len(b)))


def boot_ci(d, rng, n=BOOT):
    d = np.asarray(d, float)
    means = d[rng.integers(0, len(d), (n, len(d)))].mean(1)
    return [float(x) for x in np.percentile(means, [2.5, 97.5])]


def holm(ps):
    order = np.argsort(ps)
    adj, run = [0.0] * len(ps), 0.0
    for i, j in enumerate(order):
        run = max(run, min(1.0, (len(ps) - i) * ps[j]))
        adj[j] = run
    return adj


def summary(d, rng):
    d = np.asarray(d, float)
    sd = float(d.std(ddof=1))
    return {"n_dogs": len(d), "mean_diff": float(d.mean()), "median_diff": float(np.median(d)),
            "dogs_above_zero": int((d > 0).sum()), "dogs_at_zero": int((d == 0).sum()),
            "sd_diff": sd, "dz": float(d.mean() / sd) if sd > 0 else None,
            "ci95_dog_bootstrap": boot_ci(d, rng), "p_sign_flip": sign_flip_p(d)}


def simulate(sims=2000, n=16):
    """Power of the exact sign-flip test against a standardised mean difference dz."""
    rng = np.random.default_rng(SEED)
    signs = (1 - 2 * ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1)).astype(float)
    out = {"sims_per_point": sims, "n_dogs": n, "grid_dz": GRID.tolist(), "power": {}}
    for shape in ("normal", "t3"):
        ps = []
        for dz in np.concatenate([[0.0], GRID]):
            noise = (rng.standard_normal((n, sims)) if shape == "normal"
                     else rng.standard_t(3, (n, sims)) / np.sqrt(3.0))  # unit variance
            ps.append(np.concatenate([sign_flip_p_batch(dz + noise[:, i:i + 250], signs)
                                      for i in range(0, sims, 250)]))
        for alpha in (0.05, 0.05 / 3):
            power = [float(np.mean(p <= alpha)) for p in ps]
            mde = next((float(g) for g, w in zip(GRID, power[1:]) if w >= 0.80), None)
            out["power"][f"{shape}_alpha_{alpha:.4f}"] = {
                "false_positive": power[0], "by_dz": power[1:], "mde_dz_80": mde,
                "mde_seconds_published_sd": None if mde is None else round(mde * PUBLISHED_SD, 2)}
    return out


def score(path):
    rows = read_sheet(path)
    rng = np.random.default_rng(SEED)
    out = {"input_sha256": SHA256, "rows": len(rows), "outcomes": {}}
    tables = {o: by_dog(rows, o) for o in OUTCOMES}
    if len(tables["Look_Speaker"]) != 16 or len(rows) != 48:
        raise ValueError("expected 16 dogs and 48 rows")
    gaze = tables["Look_Speaker"]
    out["design"] = {"control_session_counts": {s: sum(d["Control"][0] == s for d in gaze.values()) for s in (1, 2, 3)}}
    for o in OUTCOMES:  # descriptive aggregates per condition and session
        t = tables[o]
        out["outcomes"][o] = {
            "by_condition": {c: {"mean": float(np.mean(v)), "sd": float(np.std(v, ddof=1)),
                                 "min": float(np.min(v)), "max": float(np.max(v))}
                             for c in CONDITIONS for v in [[d[c][1] for d in t.values()]]},
            "by_session_mean": {s: float(np.mean([x for d in t.values() for ss, x in d.values() if ss == s]))
                                for s in (1, 2, 3)}}
    # primary: whine mean minus control, Holm over three outcomes
    prim = {o: summary(contrast(tables[o]), rng) for o in OUTCOMES}
    for o, a in zip(OUTCOMES, holm([prim[o]["p_sign_flip"] for o in OUTCOMES])):
        prim[o]["p_holm"] = a
    out["primary"] = prim
    g = prim["Look_Speaker"]
    mde_s = MDE_DZ * PUBLISHED_SD
    if g["p_holm"] <= 0.05:
        verdict = "supported" if g["mean_diff"] > 0 else "contradicted (reversed)"
    elif g["ci95_dog_bootstrap"][1] < mde_s:
        verdict = "not reproduced; effects at or above the detectable size excluded"
    else:
        verdict = "not reproduced; inconclusive"
    out["verdict_gaze"] = verdict
    out["mde_seconds_used"] = round(mde_s, 2)
    # named checks
    checks = {}
    for o in OUTCOMES:
        t = tables[o]
        centre = out["outcomes"][o]["by_session_mean"]
        first = {k: v for k, v in t.items() if v["Control"][0] == 1}
        later = {k: v for k, v in t.items() if v["Control"][0] != 1}
        checks[o] = {"session_centred": summary(contrast(t, centre=centre), rng),
                     "control_slot_exact_p": slot_p(t),
                     "control_first": summary(contrast(first), rng),
                     "control_later": summary(contrast(later), rng)}
    out["checks"] = checks
    # exploratory, labelled as such in the run record
    t = gaze
    d = contrast(t)
    loo = [(float(np.delete(d, i).mean()), sign_flip_p(np.delete(d, i))) for i in range(len(d))]
    out["exploratory"] = {
        "familiar_minus_stranger": summary(contrast(t, ("Familiar",), ("Stranger",)), rng),
        "familiar_minus_control": summary(contrast(t, ("Familiar",)), rng),
        "stranger_minus_control": summary(contrast(t, ("Stranger",)), rng),
        "leave_one_dog_out": {"mean_min": min(m for m, _ in loo), "mean_max": max(m for m, _ in loo),
                              "p_max": max(p for _, p in loo)},
        "mde_seconds_observed_sd": MDE_DZ * g["sd_diff"]}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("xlsx", nargs="?")
    ap.add_argument("--simulate", action="store_true")
    a = ap.parse_args(argv)
    if a.simulate:
        print(json.dumps(simulate(), indent=1))
    elif a.xlsx:
        print(json.dumps(score(a.xlsx), indent=1))
    else:
        ap.error("give S1_DATA.xlsx or --simulate")


if __name__ == "__main__":
    sys.exit(main())
