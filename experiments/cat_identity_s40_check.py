"""Checker's exploratory attempts to explain away the S40 result (PR #33). Run after the frozen score was public.

Written from the plan text without the author's code. Prints aggregates only: no name, ID, date or row.
  python -I experiments/cat_identity_s40_check.py XLSX > research/runs/2026-12-22-t9-s40-identity-dates-check.json
"""
import hashlib, json, re, sys, zipfile
import xml.etree.ElementTree as ET
from itertools import combinations

import numpy as np
from scipy.stats import t as student

SHA = "96e9ce58d7835f2e4c18eecbc4f7a479f9a4fd82e6092f05393cf5714d93d45c"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
ORDERS, SIMS, SIM_ORDERS = 1000, 200, 99
DUR, CEN, MFCC = [0], [1], list(range(2, 12))


def load(path):
    with open(path, "rb") as f:
        assert hashlib.sha256(f.read()).hexdigest() == SHA, "unexpected workbook"
    z = zipfile.ZipFile(path)
    text = ["".join(t.text or "" for t in si.iter(NS + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    rows = []
    for r in list(ET.fromstring(z.read("xl/worksheets/sheet1.xml")).find(NS + "sheetData"))[1:]:
        cells = {re.sub(r"\d", "", c.get("r")): (c.get("t"), c.find(NS + "v").text) for c in r if c.find(NS + "v") is not None}
        rows.append({k: text[int(v)] if t == "s" else float(v) for k, (t, v) in cells.items()})
    rows = [r for r in rows if "wahrscheinlich" not in r["A"].lower()]
    assert len(rows) == 272
    names = [r["A"] for r in rows]
    day = [re.search(r"_(\d\d)(\d\d)_BP_", n) for n in names]
    band = [re.search(r"_BP_([\d,]+)\.wav$", n)[1].replace(",", "") for n in names]  # LLHH, read as low and high limit
    return dict(X=np.array([[r[c] for c in "EFGHIJKLMNOP"] for r in rows]), cat=np.array([int(r["D"]) for r in rows]),
                male=np.array([r["C"].strip().lower() == "male" for r in rows]),
                rec=np.array([int(re.match(r"[^\d_]+_?(\d{3,4})_", n)[1]) for n in names]),
                day=np.array([int(m[2]) * 100 + int(m[1]) for m in day]), band=np.array(band))


class Match:
    """The frozen matching statistic. `ok(k, p, q)` limits which rank pairs of eligible cat k may be used."""

    def __init__(self, X, cat, ses, ok=None):
        Z = (X - X.mean(0)) / X.std(0)
        ranks = {c: list(np.unique(ses[cat == c])) for c in np.unique(cat)}
        self.cats = [c for c in ranks if len(ranks[c]) > 1]
        C, R, D = len(self.cats), max(map(len, ranks.values())), Z.shape[1]
        self.n, self.sm, self.sq = np.zeros((R, C)), np.zeros((R, C, D)), np.zeros((R, C, D, D))
        self.W0 = np.zeros((D, D))
        for c in ranks:
            if c not in self.cats:
                d = Z[cat == c] - Z[cat == c].mean(0)
                self.W0 += d.T @ d
                continue
            for r, s in enumerate(ranks[c]):
                z, k = Z[(cat == c) & (ses == s)], self.cats.index(c)
                self.n[r, k], self.sm[r, k], self.sq[r, k] = len(z), z.sum(0), z.T @ z
        self.have = self.n > 0
        self.i, self.j = np.array(list(combinations(range(C), 2))).T
        both = np.zeros((R, R, C), bool)
        for p, q in combinations(range(R), 2):
            both[p, q] = [self.have[p, k] and self.have[q, k] and (ok is None or ok(k, p, q)) for k in range(C)]
        self.use = (both[:, :, self.i] & both[:, :, self.j]).transpose(2, 0, 1)

    def pairs(self, perms, keep=None):
        """Share of correct matches: one row per shuffle, one column per scored pair of cats."""
        g = np.arange(len(self.n))[None, :, None]
        n, sm, sq = self.n[g, perms], self.sm[g, perms], self.sq[g, perms]
        nc = n.sum(1)
        mc = sm.sum(1) / nc[..., None]
        W = sq.sum(1) - nc[..., None, None] * mc[..., :, None] * mc[..., None, :]
        keep = np.ones(self.n.shape[1], bool) if keep is None else keep
        s = keep[self.i] & keep[self.j] & self.use.any((1, 2))
        i, j, use = self.i[s], self.j[s], self.use[s]
        inv = np.linalg.inv((self.W0 + W[:, keep].sum(1))[:, None] - W[:, i] - W[:, j])
        m = sm / np.maximum(n, 1)[..., None]
        a = (m[:, :, i] - m[:, :, j]).transpose(0, 2, 1, 3)
        v = a @ inv @ a.transpose(0, 1, 3, 2)
        return (np.where(v == 0, 0.5, v > 0) * use).sum((2, 3)) / use.sum((1, 2)), i, j

    def true(self):
        return np.tile(np.arange(self.n.shape[1]), (1, len(self.n), 1))

    def null(self, rng, orders):
        perms = np.repeat(self.true(), orders, 0)
        for perm in perms:
            for r, h in enumerate(self.have):
                perm[r, h] = rng.permutation(np.flatnonzero(h))
        return np.concatenate([self.pairs(b)[0].mean(1) for b in np.array_split(perms, max(1, orders // 100))])

    def summary(self, orders=ORDERS, seed=33):
        rows, i, j = self.pairs(self.true())
        acc, null = rows.mean(), self.null(np.random.default_rng(seed), orders - 1)
        cats = np.union1d(i, j)
        jack = np.array([self.pairs(self.true(), np.arange(self.n.shape[1]) != k)[0].mean() for k in cats])
        c = len(jack)
        half = student.ppf(0.975, c - 1) * np.sqrt((c - 1) / c * ((jack - jack.mean()) ** 2).sum())
        return dict(accuracy=acc, low=max(0, acc - half), high=min(1, acc + half), cats=c, pairs=len(i),
                    matches=int(self.use.sum()), p=(1 + int((null >= acc - 1e-12).sum())) / orders, null_mean=null.mean())


def remove(X, cat, cov):
    """Subtract the pooled within-cat linear effect of the covariates."""
    def within(a):
        return a - np.array([a[cat == c].mean(0) for c in cat])
    return X - (cov - cov.mean(0)) @ np.linalg.lstsq(within(cov), within(X), rcond=None)[0]


def same_day_group(d, orders=ORDERS, seed=33):
    """Cats recorded on one day with interleaved recording numbers: same day and recorder, probably the same place."""
    X, cat, rec, day = d["X"], d["cat"], d["rec"], d["day"]
    recs = sorted({(a, r, c) for a, r, c in zip(day, rec, cat)})
    mean = {k: X[(day == k[0]) & (rec == k[1]) & (cat == k[2])].mean(0) for k in recs}
    groups = []
    for a in sorted({k[0] for k in recs}):
        g = [k for k in recs if k[0] == a]
        runs = 1 + sum(x[2] != y[2] for x, y in zip(g, g[1:]))
        if runs > len({k[2] for k in g}):  # some cat returns after another cat was recorded
            groups.append(g)

    def score(label):
        new = np.array([label.get((a, r, c), c) for a, r, c in zip(day, rec, cat)])
        W = {}
        for c in np.unique(new):
            z = X[new == c] - X[new == c].mean(0)
            W[c] = z.T @ z
        hits = {}
        for g in groups:
            by = {}
            for k in g:
                by.setdefault(label[k], []).append(mean[k])
            for ci, cj in combinations(sorted(by), 2):
                inv = np.linalg.inv(sum(W[c] for c in W if c not in (ci, cj)))
                for a, b in combinations(by[ci], 2):
                    for u, v in combinations(by[cj], 2):
                        hits.setdefault((ci, cj), []).extend([(a - u) @ inv @ (b - v) > 0, (a - v) @ inv @ (b - u) > 0])
        return np.mean([np.mean(v) for v in hits.values()]), hits

    true = {k: k[2] for g in groups for k in g}
    acc, hits = score(true)
    rng, null = np.random.default_rng(seed), []
    for _ in range(orders - 1):
        label = {}
        for g in groups:
            label.update(zip(g, rng.permutation([k[2] for k in g])))
        null.append(score(label)[0])
    return dict(accuracy=acc, days=len(groups), cats=len({c for p in hits for c in p}), recordings=len(true),
                pairs=len(hits), pairs_all_correct=sum(all(v) for v in hits.values()),
                p=(1 + sum(x >= acc - 1e-12 for x in null)) / orders, null_mean=np.mean(null))


def simulate(d, level, seed=33):
    """No cat effect: each recording (or each cat-day) gets its own random offset on the real layout of calls."""
    cat, rec = d["cat"], d["rec"]
    unit = np.unique(np.c_[cat, d[level]], axis=0, return_inverse=True)[1].ravel()
    rng, acc, p = np.random.default_rng(seed), [], []
    for _ in range(SIMS):
        X = rng.normal(size=(len(cat), 12)) + rng.normal(size=(unit.max() + 1, 12))[unit]
        m = Match(X, cat, rec)
        acc.append(m.pairs(m.true())[0].mean())
        p.append((1 + (m.null(rng, SIM_ORDERS) >= acc[-1] - 1e-12).sum()) / (SIM_ORDERS + 1))
    return dict(datasets=SIMS, mean_accuracy=np.mean(acc), share_p_01=np.mean(np.array(p) <= 0.01), share_p_05=np.mean(np.array(p) <= 0.05))


def main(path):
    d = load(path)
    X, cat, rec, day, band = (d[k] for k in ("X", "cat", "rec", "day", "band"))
    out = {"label": "exploratory, chosen by the checker after the frozen score was known"}

    def put(name, *a, **k):
        out[name] = Match(*a, **k).summary()
        print(name, file=sys.stderr, flush=True)

    base = Match(X, cat, rec)
    order = {c: np.unique(rec[cat == c]) for c in base.cats}
    at = lambda v, k, p: set(v[(cat == base.cats[k]) & (rec == order[base.cats[k]][p])])
    put("all_12", X, cat, rec)
    for name, cols in {"duration_only": DUR, "centroid_only": CEN, "mfcc_only": MFCC, "mfcc_1_only": [2], "no_mfcc_1": DUR + CEN + MFCC[1:],
                       "no_centroid_no_mfcc_1": DUR + MFCC[1:], "mfcc_2_to_10": MFCC[1:]}.items():
        put(name, X[:, cols], cat, rec)
    put("mfcc_2_to_10_minus_length_centroid_mfcc_1", remove(X[:, 3:], cat, X[:, :3]), cat, rec)
    limits = np.array([[int(b[:-2]), int(b[-2:])] for b in band], float)
    put("filter_limits_removed", remove(X, cat, limits), cat, rec)
    put("different_day_tokens", X, cat, rec, lambda k, p, q: not at(day, k, p) & at(day, k, q))
    put("same_day_token", X, cat, rec, lambda k, p, q: bool(at(day, k, p) & at(day, k, q)))
    put("no_shared_filter_setting", X, cat, rec, lambda k, p, q: not at(band, k, p) & at(band, k, q))
    put("different_day_and_no_shared_filter", X, cat, rec, lambda k, p, q: not (at(day, k, p) & at(day, k, q) or at(band, k, p) & at(band, k, q)))
    put("male_cats_only", X[d["male"]], cat[d["male"]], rec[d["male"]])
    row, i, j = base.pairs(base.true())
    ease = [row[0, (i == k) | (j == k)].mean() for k in range(len(base.cats))]
    easy = np.isin(cat, [base.cats[k] for k in np.argsort(ease)[-3:]])
    put("without_three_easiest_cats", X[~easy], cat[~easy], rec[~easy])
    out["same_day_interleaved_cats"] = same_day_group(d)
    out["simulated_recording_offsets_only"] = simulate(d, "rec")
    out["simulated_day_offsets_only"] = simulate(d, "day")
    print(json.dumps(json.loads(json.dumps(out, default=float), parse_float=lambda v: round(float(v), 5)), indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
