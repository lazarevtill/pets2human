"""Growl context recognition by human listeners, with growls, dogs and listeners as units.

Reanalysis of Faragó, Takács, Miklósi and Pongrácz (2017), Royal Society Open Science 4:170134,
figshare 10.6084/m9.figshare.4924565 (answers) and 4924577 (supplementary tables), CC BY 4.0.
Plan: research/runs/2026-12-22-ext-growl-listener-grouping.md. Prints and writes aggregates only.
"""
import argparse
import hashlib
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

SHA256 = {
    "rsos170134_si_003.xlsx": "71a10b5dd6d513f2b1db395139e18f336f4ac835f303ea39cc4d2107c2f63ccd",
    "rsos170134_si_002.docx": "3d371a0ca764d99c4a0a68c0087981c3c54a7bcf382ade652ec21a6e8dd73988",
}
CODES = ("FG", "TS", "PL")  # food guarding, threatening stranger, play: recording situations
NAMES = {"food guarding": 0, "threatening": 1, "play": 2}
LETTER = {"a": 0, "b": 1, "c": 2}
SEED = 20261222
X = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def read_sheet(path, name):
    """Rows of one worksheet as dicts keyed by the header row (stdlib only)."""
    rel = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
    with zipfile.ZipFile(path) as z:
        strings = []
        if "xl/sharedStrings.xml" in z.namelist():
            strings = ["".join(t.text or "" for t in si.iter(X + "t"))
                       for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(X + "si")]
        targets = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        sheet = next(s for s in ET.fromstring(z.read("xl/workbook.xml")).iter(X + "sheet") if s.get("name") == name)
        root = ET.fromstring(z.read("xl/" + targets[sheet.get(rel)].lstrip("/").removeprefix("xl/")))

    def value(c):
        v = c.find(X + "v")
        if v is None:
            return "".join(t.text or "" for t in c.iter(X + "t"))
        return strings[int(v.text)] if c.get("t") == "s" else v.text

    rows = [{re.match(r"[A-Z]+", c.get("r")).group(): value(c) for c in r.iter(X + "c")} for r in root.iter(X + "row")]
    columns = sorted(rows[0], key=lambda k: (len(k), k))
    return [{rows[0][k]: row.get(k, "") for k in columns} for row in rows[1:]]


def read_tables(path):
    """All tables of a .docx as lists of rows of cell text."""
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    return [[["".join(t.text or "" for t in tc.iter(W + "t")).strip() for tc in tr.iter(W + "tc")]
             for tr in tbl.iter(W + "tr")] for tbl in root.iter(W + "tbl")]


def check_digest(path):
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if digest != SHA256[Path(path).name]:
        sys.exit(f"stop: {Path(path).name} digest {digest} does not match the plan")


def load(xlsx, docx, verify=True):
    """Design and answers. Stops on any failed design check from the plan."""
    if verify:
        check_digest(xlsx)
        check_digest(docx)
    tables = read_tables(docx)
    s2 = next(t for t in tables if t[0][:3] == ["Growl ID", "Context", "ID"])
    s3 = next(t for t in tables if t[0][:1] == ["Session"])
    growl_ctx, growl_dog, ctx = {}, {}, None
    for row in s2[1:]:
        ctx = NAMES[row[1]] if row[1] else ctx  # the situation is written once per block
        growl_ctx[row[0]], growl_dog[row[0]] = ctx, int(row[2])
    samples = sorted(growl_ctx)
    dogs = sorted(set(growl_dog.values()))
    sets = {tuple(row[1:8]) for row in s3[2:]}
    assert len(samples) == 24 and len(dogs) == 18 and len(sets) == 20, "Table S2/S3 size"
    assert all(sum(c == k for c in growl_ctx.values()) == 8 for k in range(3)), "8 growls per situation"
    assert all(LETTER[g[0]] == growl_ctx[g] for g in samples), "sample letter against Table S2"

    rows = read_sheet(xlsx, "Context recognition")
    assert len(rows) == 280, "280 rows"
    seq = {}
    for r in rows:
        g, c, a = r["sample"], CODES.index(r["context"]), CODES.index(r["answer"])
        assert c == growl_ctx[g], "context code against Table S2"
        assert int(float(r["correct"])) == (a == c), "correct column"
        seq.setdefault(r["ID"], {})[int(float(r["order"]))] = (g, a)
    assert len(seq) == 40 and all(sorted(v) == list(range(1, 8)) for v in seq.values()), "40 listeners x 7"
    assert all(v[7][0] == v[1][0] for v in seq.values()), "position 7 repeats position 1"
    assert all(tuple(v[k][0] for k in range(1, 8)) in sets for v in seq.values()), "sequence in Table S3"

    listeners = sorted(seq, key=int)
    gi, di = {g: i for i, g in enumerate(samples)}, {d: i for i, d in enumerate(dogs)}
    Y = np.zeros((len(listeners), len(samples), 3))
    for li, lid in enumerate(listeners):
        for k in range(1, 7):
            g, a = seq[lid][k]
            Y[li, gi[g], a] += 1
    return {
        "Y": Y,  # listener x growl x answer counts, positions 1-6
        "ctx": np.array([growl_ctx[g] for g in samples]),
        "dog": np.array([di[growl_dog[g]] for g in samples]),
        "samples": samples,
        "dogs": dogs,
        "repeat": [(seq[lid][1][1], seq[lid][7][1]) for lid in listeners],
    }


def metrics(Y, ctx, dog, lw, dw):
    """All planned metrics for each row of listener weights lw (B, L) and dog weights dw (B, D)."""
    N = np.einsum("bl,lgk->bgk", lw, Y)
    tot = N.sum(-1)
    C = np.eye(3)[ctx]
    with np.errstate(invalid="ignore", divide="ignore"):
        w = dw[:, dog] * (tot > 0)
        share = np.where(tot[..., None] > 0, N / np.maximum(tot, 1e-300)[..., None], 0.0)
        M = np.einsum("bg,bgk,gc->bck", w, share, C) / np.einsum("bg,gc->bc", w, C)[..., None]
        Ac = np.diagonal(M, axis1=1, axis2=2)  # per-situation accuracy
        D = Ac - (M.sum(1) - Ac) / 2  # hit minus mean rate of that answer for the other situations

        ag = ctx < 2
        two = N[:, :, 0] + N[:, :, 1]
        right = np.where(ag, N[:, np.arange(len(ctx)), np.minimum(ctx, 1)], 0.0)
        w2 = dw[:, dog] * (two > 0) * ag
        share2 = np.where(two > 0, right / np.maximum(two, 1e-300), 0.0)
        B2 = [(w2 * share2 * (ctx == c)).sum(1) / (w2 * (ctx == c)).sum(1) for c in (0, 1)]

        D_dog = np.eye(dw.shape[1])[dog] * ag[:, None]  # growl x dog, agonistic growls only
        right_d, two_d = right @ D_dog, two @ D_dog
        wd = dw * (two_d > 0)
        per_dog = (wd * np.where(two_d > 0, right_d / np.maximum(two_d, 1e-300), 0.0)).sum(1) / wd.sum(1)
    return {"A": Ac.mean(1), "A_c": Ac, "D_c": D, "B": (B2[0] + B2[1]) / 2, "per_dog": per_dog}


def weights(rng, draws, n, pool=None):
    """Resampling counts: n units drawn with replacement from `pool` (default all)."""
    pool = np.arange(n) if pool is None else np.asarray(pool)
    out = np.zeros((draws, n))
    out[:, pool] = rng.multinomial(len(pool), np.full(len(pool), 1 / len(pool)), size=draws)
    return out


def interval(x):
    x = np.asarray(x, float)
    keep = ~np.isnan(x).reshape(len(x), -1).any(1)
    lo, hi = np.quantile(x[keep], [0.025, 0.975], axis=0)
    return lo.tolist(), hi.tolist(), int((~keep).sum())


def wilson(k, n, z=1.959963984540054):
    p = k / n
    mid, half = (p + z * z / (2 * n)), z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [(mid - half) / (1 + z * z / n), (mid + half) / (1 + z * z / n)]


def agonistic_dogs(d):
    return sorted(set(d["dog"][d["ctx"] < 2].tolist()))


def score(d, draws=5000, seed=SEED):
    Y, ctx, dog = d["Y"], d["ctx"], d["dog"]
    L, D = Y.shape[0], len(d["dogs"])
    ones_l, ones_d = np.ones((1, L)), np.ones((1, D))
    point = {k: v[0].tolist() if v.ndim > 1 else float(v[0]) for k, v in metrics(Y, ctx, dog, ones_l, ones_d).items()}
    ag = agonistic_dogs(d)
    rng = np.random.default_rng(seed)
    # fixed order of random draws: primary dogs, primary listeners, agonistic dogs, agonistic listeners
    dw1 = weights(rng, draws, D)
    lw1 = weights(rng, draws, L)
    dw2 = weights(rng, draws, D, ag)
    lw2 = weights(rng, draws, L)
    prim = metrics(Y, ctx, dog, lw1, dw1)
    agon = metrics(Y, ctx, dog, lw2, dw2)
    dogs_only = metrics(Y, ctx, dog, np.repeat(ones_l, draws, 0), dw1)
    listeners_only = metrics(Y, ctx, dog, lw1, np.repeat(ones_d, draws, 0))

    def ci(x):
        lo, hi, dropped = interval(x)
        return {"lo": lo, "hi": hi, "discarded_draws": dropped}

    k = int(sum(Y[:, g, ctx[g]].sum() for g in range(len(ctx))))
    n = int(Y.sum())
    per_ctx_pooled = [float(Y[:, ctx == c, c].sum() / Y[:, ctx == c].sum()) for c in range(3)]
    lodo_A = [float(metrics(Y, ctx, dog, ones_l, np.where(np.arange(D) == j, 0.0, 1.0)[None])["A"][0]) for j in range(D)]
    lodo_B = [float(metrics(Y, ctx, dog, ones_l, np.where(np.arange(D) == j, 0.0, 1.0)[None])["B"][0]) for j in ag]

    within = {}
    for j in ag:
        g_fg = [g for g in range(len(ctx)) if dog[g] == j and ctx[g] == 0]
        g_ts = [g for g in range(len(ctx)) if dog[g] == j and ctx[g] == 1]
        if g_fg and g_ts:
            fg_share = [Y[:, g, 0].sum() / Y[:, g, :2].sum() for g in (g_fg[0], g_ts[0])]
            within[str(d["dogs"][j])] = float(fg_share[0] - fg_share[1])

    shares = Y.sum((0, 1)) / n
    agree = sum(a == b for a, b in d["repeat"]) / len(d["repeat"])
    per_growl = {s: {"situation": CODES[ctx[g]], "dog": int(d["dogs"][dog[g]]),
                     "answers": int(Y[:, g].sum()), "correct": int(Y[:, g, ctx[g]].sum())}
                 for g, s in enumerate(d["samples"])}
    return {
        "counts": {"answers": n, "listeners": L, "growls": len(ctx), "dogs": D, "agonistic_dogs": len(ag),
                   "answers_per_growl": sorted(set(Y.sum((0, 2)).astype(int).tolist()))},
        "reproduction": {"pooled_correct": k, "pooled_accuracy": k / n,
                         "pooled_by_situation": dict(zip(CODES, per_ctx_pooled)),
                         "printed": {"overall": 0.63, "FG": 0.60, "TS": 0.50, "PL": 0.81},
                         "answer_shares": dict(zip(CODES, shares.tolist()))},
        "point": point,
        "two_stage": {"A": ci(prim["A"]), "A_c": ci(prim["A_c"]), "D_c": ci(prim["D_c"]),
                      "B": ci(agon["B"]), "per_dog": ci(agon["per_dog"])},
        "width_sources": {"dogs_only_A": ci(dogs_only["A"]), "listeners_only_A": ci(listeners_only["A"]),
                          "answers_wilson": wilson(k, n),
                          "answers_binomial_p_vs_one_third": binomtest(k, n, 1 / 3).pvalue},
        "leave_one_dog_out": {"A": {"min": min(lodo_A), "max": max(lodo_A), "at_or_below_chance": sum(a <= 1 / 3 for a in lodo_A)},
                              "B": {"min": min(lodo_B), "max": max(lodo_B), "at_or_below_chance": sum(b <= 0.5 for b in lodo_B)}},
        "same_dog_fg_minus_ts": within,
        "repeat": {"agreement": agree, "expected_from_answer_shares": float((shares ** 2).sum()), "listeners": len(d["repeat"])},
        "per_growl": per_growl,
        "draws": draws, "seed": seed,
    }


def verdicts(r, guard_passed):
    """Planned decision rules; a failed calibration guard downgrades every positive verdict."""
    two = r["two_stage"]

    def rule(ok, yes, no):
        if not ok:
            return no
        return yes if guard_passed else "inconclusive (calibration guard failed)"

    per = {code: rule(two["A_c"]["lo"][c] > 1 / 3 and two["D_c"]["lo"][c] > 0, "above chance", "not above chance")
           for c, code in enumerate(CODES)}
    return {"primary": rule(two["A"]["lo"] > 1 / 3, "supported", "falsifier met"),
            "per_situation": per,
            "secondary": rule(two["B"]["lo"] > 0.5, "separated beyond the dog", "falsifier met"),
            "calibration_guard_passed": bool(guard_passed)}


def exploratory(d, draws=5000, seed=SEED):
    """Added after scoring, labeled exploratory: B with one factor resampled, and pooled confusion."""
    Y, ctx, dog = d["Y"], d["ctx"], d["dog"]
    L, D = Y.shape[0], len(d["dogs"])
    rng = np.random.default_rng(seed)
    dw, lw = weights(rng, draws, D, agonistic_dogs(d)), weights(rng, draws, L)
    lo_d, hi_d, _ = interval(metrics(Y, ctx, dog, np.ones((draws, L)), dw)["B"])
    lo_l, hi_l, _ = interval(metrics(Y, ctx, dog, lw, np.ones((draws, D)))["B"])
    confusion = {CODES[c]: dict(zip(CODES, Y[:, ctx == c].sum((0, 1)).astype(int).tolist())) for c in range(3)}
    return {"B_dogs_only": [lo_d, hi_d], "B_listeners_only": [lo_l, hi_l],
            "confusion_situation_by_answer": confusion, "draws": draws, "seed": seed}


def simulate_answers(world, rng, d, mu=0.48):
    """Synthetic answers on the real design (who heard which growl); real answers are never used."""
    L, G = d["Y"].shape[:2]
    slots = d["Y"].sum(-1)  # listener x growl: 1 if heard (positions 1-6)
    if world == "N1":
        p = np.full((L, G, 3), 1 / 3)
    elif world == "N2":
        p = np.broadcast_to(rng.dirichlet([1, 1, 1], G), (L, G, 3))
    elif world == "N3":
        p = rng.dirichlet([1, 1, 1], len(d["dogs"]))[d["dog"]][None] * rng.dirichlet([5, 5, 5], L)[:, None]
        p = p / p.sum(-1, keepdims=True)
    elif world == "A1":
        hit = 1 / (1 + np.exp(-(mu + rng.normal(0, 1, G))))
        p = np.where(np.eye(3)[d["ctx"]] == 1, hit[:, None], (1 - hit[:, None]) / 2)
        p = np.broadcast_to(p, (L, G, 3))
    cum = np.cumsum(p, -1)
    a = (rng.random((L, G, 1)) > cum).sum(-1).clip(0, 2)
    return np.eye(3)[a] * slots[..., None]


def calibrate(d, datasets=400, draws=1000, seed=SEED):
    rng = np.random.default_rng(seed)
    L, D = d["Y"].shape[0], len(d["dogs"])
    out = {}
    for world in ("N1", "N2", "N3", "A1"):
        grouped = binom = 0
        acc = []
        for _ in range(datasets):
            Y = simulate_answers(world, rng, d)
            lo = interval(metrics(Y, d["ctx"], d["dog"], weights(rng, draws, L), weights(rng, draws, D))["A"])[0]
            k = int(sum(Y[:, g, d["ctx"][g]].sum() for g in range(len(d["ctx"]))))
            grouped += lo > 1 / 3
            binom += k / Y.sum() > 1 / 3 and binomtest(k, int(Y.sum()), 1 / 3).pvalue < 0.05
            acc.append(k / Y.sum())
        out[world] = {"grouped_lower_bound_above_chance": grouped / datasets,
                      "pooled_binomial_p_below_0.05_above_chance": binom / datasets,
                      "mean_pooled_accuracy": float(np.mean(acc))}
    out["settings"] = {"datasets": datasets, "draws": draws, "seed": seed}
    out["guard_passed"] = all(out[w]["grouped_lower_bound_above_chance"] <= 0.05 for w in ("N1", "N2", "N3"))
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("xlsx")
    parser.add_argument("docx")
    parser.add_argument("--out", required=True)
    parser.add_argument("--simulate", action="store_true", help="synthetic calibration only; no answers scored")
    parser.add_argument("--exploratory", action="store_true", help="checks added after scoring")
    args = parser.parse_args()
    data = load(args.xlsx, args.docx)
    path = Path(args.out)
    result = json.loads(path.read_text()) if path.exists() else {}
    if args.simulate:
        result["synthetic_calibration"] = calibrate(data)
    elif args.exploratory:
        result["exploratory_after_scoring"] = exploratory(data)
    else:
        if "synthetic_calibration" not in result:
            sys.exit("stop: run --simulate first; the plan scores only after the calibration is recorded")
        result["listener_evidence"] = score(data)
        result["verdicts"] = verdicts(result["listener_evidence"], result["synthetic_calibration"]["guard_passed"])
    path.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
    shown = {k: v for k, v in result.items() if k != "listener_evidence"}
    if "listener_evidence" in result:
        shown["listener_evidence"] = {k: v for k, v in result["listener_evidence"].items() if k != "per_growl"}
    print(json.dumps(shown, indent=1))
