"""T-53: does owner-reported howling rise with ancient-breed ancestry, and more than with scent-hound ancestry?

    python -I experiments/darwins_ark_howl_ancestry.py DarwinsArk.zip > RESULT.json

Darwin's Ark (Morrill and coauthors 2022, Zenodo record 6522639, CC0). Members are read inside the zip.
Genotyped dogs with no breed ancestry above 45%, one dog of each related pair dropped. Spearman rank
correlations, a dog bootstrap and permutations: nothing is fitted or tuned. Prints aggregates only:
never a dog ID, kinship pair, per-dog row, or any dogs.csv column other than sex counts.
Plan: research/runs/2026-12-23-t53-darwins-ark-howl-ancestry.md
"""

import csv
import hashlib
import io
import json
import sys
import zipfile

import numpy as np
import scipy
from scipy.stats import mannwhitneyu, rankdata

SEED = 20261223
BOOT, PERM, CHUNK = 5_000, 10_000, 1_000
MAX_PCT, KIN, CARRY, OLD = 0.45, 0.177, 0.05, 7.0
ANCIENT = ("akita", "alaskan malamute", "basenji", "chow chow", "shar pei", "shiba inu",
           "siberian husky", "samoyed", "afghan hound", "saluki")
HOUND = ("beagle", "bloodhound", "basset hound")
LIKERT = "Never|Rarely|Sometimes|Often|Always"
ITEMS = {"17": "DOG howls", "18": "DOG Woo-woo barks", "19": "DOG whines when alone",
         "20": "DOG whines to get attention, food, or toys", "64": "DOG turns in circles before pooping"}
EXPECT = (2155, 101, 1071)  # genotyped dogs, panel breeds, dogs with largest ancestry < 0.45
MIN_KEPT = 500

ZIP_SHA = "560fc0243b34a0454a967ea01f428bc7cc6355db6bf498161f1511470d90e27f"
P = "DarwinsArk/DarwinsArk_20191115_"
MEMBERS = {  # member: (SHA-256, header)
    "breedcalls.csv": ("57ef4fba71e7da49f0fe4357f6c47c0eba5a1c5143cc773036a9662e95723fb2", ["dog", "breed", "pct"]),
    "questions.csv": ("a9392e8120a1955d9dcdce838c1558d26a21c6ea6bebd83cadfd1b56cb3e1168",
                      ["survey", "survey.name", "id", "string", "short", "source", "style", "options", "responses",
                       "question.type", "note", "abbr_text", "negative", "positive"]),
    "answers.csv": ("af26b5858dd8e5d6527b3d7ff12fca32ddd417905f0bc938aa7deaa157abb72f",
                    ["dog", "question", "answer", "option", "time", "age_years", "ans.norm"]),
    "kinship.csv": ("535293ccc2ea44d705dc776418e68cc6b545f5a6791b87310cda9a49a53818a0", ["dog1", "dog2", "kinship"]),
    "dogs.csv": ("5902b3f29eaf8e70818f98b6f9e7405172f412096657a5313dfe3cb6b2aa13bd",
                 ["id", "sex", "sterilized", "birth_date", "flagged_deceased_date", "region", "environ", "origin",
                  "size", "breed1", "breed2", "purebred", "owner_breed", "reg_breed", "regseq_breed", "geno_wgs",
                  "geno_axiom", "geno_lowpass", "other_population", "owner_label", "responses", "response_rate",
                  "mutt", "cand", "conf", "consensus_breed"]),
}


class Stop(Exception):
    """A frozen eligibility check failed: nothing is scored."""


# ---------- loading and validation ----------

def admixed(rows, expect=EXPECT):
    """{dog: {breed: pct}} for dogs whose largest single-breed pct is below 0.45."""
    calls = {}
    for r in rows:
        pct = float(r["pct"])
        if not 0 < pct <= 1:
            raise Stop("a pct lies outside (0, 1]")
        calls.setdefault(r["dog"], {})[r["breed"]] = pct
    breeds = {b for v in calls.values() for b in v}
    if (len(calls), len(breeds)) != expect[:2]:
        raise Stop(f"breedcalls holds {len(calls)} dogs and {len(breeds)} breeds")
    missing = [b for b in ANCIENT + HOUND if b not in breeds]
    if missing:
        raise Stop(f"frozen breeds missing from the panel: {missing}")
    out = {d: v for d, v in calls.items() if max(v.values()) < MAX_PCT}
    if len(out) != expect[2]:
        raise Stop(f"{len(out)} admixed dogs")
    return out


def check_questions(rows):
    got = {r["id"]: (r["string"], r["options"]) for r in rows if r["id"] in ITEMS}
    for q, text in ITEMS.items():
        if got.get(q) != (text, LIKERT):
            raise Stop(f"question {q} differs from the plan")


def earliest(rows):
    """{item: {dog: [code, age, n answers, n distinct codes]}}: earliest non-NA answer by time, ties by file order."""
    opts = LIKERT.split("|")
    best, codes = {q: {} for q in ITEMS}, {}
    for r in rows:
        q = r["question"]
        if q not in ITEMS or r["answer"] == "NA":
            continue
        code = int(r["answer"]) if r["answer"] in {"0", "1", "2", "3", "4"} else None
        if code is None or r["option"] != opts[code]:
            raise Stop(f"question {q}: answer code and option text disagree")
        t = float("inf") if r["time"] == "NA" else float(r["time"])  # shortcut: NA time sorts last; counted below
        age = None if r["age_years"] == "NA" else float(r["age_years"])
        codes.setdefault((q, r["dog"]), set()).add(code)
        cur = best[q].get(r["dog"])
        if cur is None or t < cur[0]:
            best[q][r["dog"]] = [t, code, age, (cur[3] + 1) if cur else 1]
        else:
            cur[3] += 1
    na_time = sum(v[0] == float("inf") for d in best.values() for v in d.values())
    return {q: {d: [v[1], v[2], v[3], len(codes[q, d])] for d, v in m.items()} for q, m in best.items()}, na_time


def related(rows, dogs):
    """Pairs of dogs in `dogs` with KING kinship >= 0.177."""
    pairs, seen = set(), set()
    for r in rows:
        try:
            k = float(r["kinship"])
        except (TypeError, ValueError):
            raise Stop("a kinship value is not numeric") from None
        if not np.isfinite(k):
            raise Stop("a kinship value is not finite")
        a, b = r["dog1"], r["dog2"]
        seen.update((a, b))
        if k >= KIN and a != b and a in dogs and b in dogs:
            pairs.add(frozenset((a, b)))
    return pairs, len(dogs & seen)


def prune(dogs, pairs, seed):
    """Seeded greedy: walk the dogs in a random order; keep one unless it is related to a dog already kept."""
    nbr = {}
    for p in pairs:
        a, b = tuple(p)
        nbr.setdefault(a, set()).add(b)
        nbr.setdefault(b, set()).add(a)
    kept = set()
    for d in np.random.default_rng(seed).permutation(sorted(dogs)):
        if not nbr.get(d, set()) & kept:
            kept.add(d)
    return sorted(kept)


# ---------- estimators ----------

def _rowcorr(x, y):
    x = x - x.mean(axis=-1, keepdims=True)
    y = y - y.mean(axis=-1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        return (x * y).sum(axis=-1) / np.sqrt((x * x).sum(axis=-1) * (y * y).sum(axis=-1))


def spearman(x, y):
    return float(_rowcorr(rankdata(x), rankdata(y)))


def ci(v):
    return [float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))]


def compare(q, a, h, seed=SEED, boot=BOOT, perm=PERM):
    """rho_A, rho_H and D = rho_A - rho_H with paired dog-bootstrap intervals and permutation p for each rho."""
    q, a, h = (np.asarray(v, float) for v in (q, a, h))
    n = len(q)
    out = {"dogs": n, "rho_A": spearman(q, a), "rho_H": spearman(q, h)}
    out["D"] = out["rho_A"] - out["rho_H"]
    rng = np.random.default_rng(seed)
    ra, rh, d = [], [], []
    for start in range(0, boot, CHUNK):
        idx = rng.integers(0, n, (min(CHUNK, boot - start), n))
        rq = rankdata(q[idx], axis=1)
        x, y = _rowcorr(rq, rankdata(a[idx], axis=1)), _rowcorr(rq, rankdata(h[idx], axis=1))
        ra.append(x), rh.append(y), d.append(x - y)
    out["ci_A"], out["ci_H"], out["ci_D"] = ci(np.concatenate(ra)), ci(np.concatenate(rh)), ci(np.concatenate(d))
    rng = np.random.default_rng(seed)
    rq, rka, rkh = rankdata(q), rankdata(a), rankdata(h)
    hits = np.zeros(2)
    for start in range(0, perm, CHUNK):
        s = rng.permuted(np.tile(rq, (min(CHUNK, perm - start), 1)), axis=1)
        hits += [(np.abs(_rowcorr(s, rka)) >= abs(out["rho_A"]) - 1e-12).sum(),
                 (np.abs(_rowcorr(s, rkh)) >= abs(out["rho_H"]) - 1e-12).sum()]
    out["p_A"], out["p_H"] = ((1 + hits) / (1 + perm)).tolist()
    return out


def verdict(ci_a, ci_d):
    """Frozen rule, checked in order."""
    if ci_a[1] < 0.05 or ci_d[1] < 0:
        why = [w for w, c in (("rho_A upper end below 0.05", ci_a[1] < 0.05), ("D upper end below 0", ci_d[1] < 0)) if c]
        return "contradicted", why
    if ci_a[0] > 0 and ci_d[0] > 0:
        return "supported", ["rho_A and D lower ends above 0"]
    return "inconclusive", []


def superiority(q, carrier, seed=SEED, boot=BOOT):
    """Mann-Whitney U of carriers vs non-carriers; P(carrier higher) + 0.5 P(tie) with a dog-bootstrap interval."""
    q, c = np.asarray(q, float), np.asarray(carrier, bool)
    n1, n0 = int(c.sum()), int((~c).sum())
    u = mannwhitneyu(q[c], q[~c], alternative="two-sided")
    rng, ps = np.random.default_rng(seed), []
    for start in range(0, boot, CHUNK):
        idx = rng.integers(0, len(q), (min(CHUNK, boot - start), len(q)))
        r, cc = rankdata(q[idx], axis=1), c[idx]
        m1 = cc.sum(axis=1)
        with np.errstate(invalid="ignore", divide="ignore"):
            ps.append(((r * cc).sum(axis=1) - m1 * (m1 + 1) / 2) / (m1 * (len(q) - m1)))
    return {"carriers": n1, "others": n0, "ps": float(u.statistic / (n1 * n0)), "ci": ci(np.concatenate(ps)),
            "p": float(u.pvalue)}


def age_split(q, a, h, age, seed=SEED, boot=BOOT):
    """rho_A and rho_H within dogs aged >= 7 and < 7; rho_A(older) - rho_A(younger), bootstrap stratified by group."""
    q, a, h, age = (np.asarray(v, float) for v in (q, a, h, age))
    ok = ~np.isnan(age)
    groups = {"older": ok & (age >= OLD), "younger": ok & (age < OLD)}
    out = {k: compare(q[m], a[m], h[m], seed, boot, 0) for k, m in groups.items()}
    for v in out.values():
        v.pop("p_A"), v.pop("p_H")
    rng, diff = np.random.default_rng(seed), []
    o, y = (np.flatnonzero(m) for m in groups.values())
    for _ in range(boot):
        io_, iy = rng.choice(o, len(o)), rng.choice(y, len(y))
        diff.append(spearman(q[io_], a[io_]) - spearman(q[iy], a[iy]))
    out["no_age"] = int((~ok).sum())
    out["rho_A_older_minus_younger"] = out["older"]["rho_A"] - out["younger"]["rho_A"]
    out["ci_diff"] = ci(np.array(diff))
    return out


def holm(ps):
    order = sorted(range(len(ps)), key=ps.__getitem__)
    adj, run = [0.0] * len(ps), 0.0
    for k, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - k) * ps[i]))
        adj[i] = run
    return adj


# ---------- analysis ----------

def ancestry(calls, dogs, breeds):
    return np.array([sum(calls[d].get(b, 0.0) for b in breeds) for d in dogs])


def analyse(calls, ans, pairs, sex, seed=SEED, boot=BOOT, perm=PERM):
    q17 = ans["17"]
    eligible = set(calls) & set(q17)
    kept = prune(eligible, pairs, seed)
    if len(kept) < MIN_KEPT:
        raise Stop(f"only {len(kept)} dogs kept")
    A, H = ancestry(calls, kept, ANCIENT), ancestry(calls, kept, HOUND)
    q = np.array([q17[d][0] for d in kept], float)
    res = {"counts": {"admixed": len(calls), "eligible_q17": len(eligible), "related_pairs": len(pairs),
                      "kept": len(kept)}}
    res["primary"] = compare(q, A, H, seed, boot, perm)
    v, why = verdict(res["primary"]["ci_A"], res["primary"]["ci_D"])
    res["verdict"], res["verdict_reason"] = v, why

    sec, fam = {}, {}
    for item in ("18", "19", "20", "64"):
        ds = [i for i, d in enumerate(kept) if d in ans[item]]
        qi = np.array([ans[item][kept[i]][0] for i in ds], float)
        sec[f"Q{item}"] = compare(qi, A[ds], H[ds], seed, boot, perm)
    fam["Q18 rho_A"], fam["Q18 rho_H"] = sec["Q18"]["p_A"], sec["Q18"]["p_H"]
    sec["carrier_A"], sec["carrier_H"] = superiority(q, A >= CARRY, seed, boot), superiority(q, H >= CARRY, seed, boot)
    fam["carrier A"], fam["carrier H"] = sec["carrier_A"]["p"], sec["carrier_H"]["p"]
    fam["Q64 rho_A"], fam["Q64 rho_H"] = sec["Q64"]["p_A"], sec["Q64"]["p_H"]
    nb = ~((A >= CARRY) & (H >= CARRY))
    sec["without_both_carriers"] = compare(q[nb], A[nb], H[nb], seed, boot, perm)
    sec["ancient_without_chow_chow"] = compare(q, A - ancestry(calls, kept, ("chow chow",)), H, seed, boot, perm)
    age = np.array([np.nan if q17[d][1] is None else q17[d][1] for d in kept])
    sec["age_split_exploratory"] = age_split(q, A, H, age, seed, boot)
    res["secondaries"] = sec
    res["holm"] = dict(zip(fam, holm(list(fam.values()))))

    loo = {"ancient": {b: spearman(q, A - ancestry(calls, kept, (b,))) for b in ANCIENT},
           "hound": {b: spearman(q, H - ancestry(calls, kept, (b,))) for b in HOUND}}
    draws = []
    for s in range(seed + 1, seed + 21):
        k = prune(eligible, pairs, s)
        qa = np.array([q17[d][0] for d in k], float)
        ra, rh = spearman(qa, ancestry(calls, k, ANCIENT)), spearman(qa, ancestry(calls, k, HOUND))
        draws.append((len(k), ra, rh, ra - rh))
    draws = np.array(draws)
    every = sorted(eligible)
    res["controls"] = {
        "leave_one_breed_out": loo,
        "relatives_draws": {"seeds": [seed + 1, seed + 20], "kept_range": [int(draws[:, 0].min()), int(draws[:, 0].max())],
                            **{k: [float(draws[:, i].min()), float(draws[:, i].max())] for i, k in
                               ((1, "rho_A_range"), (2, "rho_H_range"), (3, "D_range"))}},
        "no_pruning": compare(np.array([q17[d][0] for d in every], float), ancestry(calls, every, ANCIENT),
                              ancestry(calls, every, HOUND), seed, boot, perm),
    }
    res["descriptive"] = {
        "q17_counts": dict(zip(LIKERT.split("|"), np.bincount(q.astype(int), minlength=5).tolist())),
        "q17_repeat_dogs": sum(q17[d][2] > 1 for d in kept),
        "q17_repeat_dogs_codes_differ": sum(q17[d][3] > 1 for d in kept),
        "sex": {s: sum(sex.get(d, "missing") == s for d in kept) for s in sorted({sex.get(d, "missing") for d in kept})},
        "age_median": float(np.nanmedian(age)), "age_missing": int(np.isnan(age).sum()),
        "rho_A_H": spearman(A, H),
        "A_median": float(np.median(A)), "H_median": float(np.median(H)),
        "A_carriers": int((A >= CARRY).sum()), "H_carriers": int((H >= CARRY).sum()),
        "both_carriers": int(((A >= CARRY) & (H >= CARRY)).sum()),
    }
    return res


# ---------- zip reader ----------

def _member(z, name):
    sha, header = MEMBERS[name]
    h = hashlib.sha256()
    with z.open(P + name) as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    if h.hexdigest() != sha:
        raise Stop(f"{name} SHA-256 differs from the pin")
    f = io.TextIOWrapper(z.open(P + name), encoding="utf-8", newline="")
    r = csv.DictReader(f)
    if r.fieldnames != header:
        raise Stop(f"{name} header differs")
    return r


def load(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    if h.hexdigest() != ZIP_SHA:
        raise Stop("zip SHA-256 differs from the pin")
    with zipfile.ZipFile(path) as z:
        calls = admixed(_member(z, "breedcalls.csv"))
        check_questions(_member(z, "questions.csv"))
        ans, na_time = earliest(_member(z, "answers.csv"))
        eligible = set(calls) & set(ans["17"])
        pairs, in_kin = related(_member(z, "kinship.csv"), eligible)
        sex = {r["id"]: r["sex"] for r in _member(z, "dogs.csv") if r["id"] in eligible}
    return calls, ans, pairs, sex, {"answers_na_time": na_time, "eligible_in_kinship": in_kin}


def main(argv):
    calls, ans, pairs, sex, audit = load(argv[1])
    res = analyse(calls, ans, pairs, sex)
    res["counts"].update(audit)
    res["setup"] = {"seed": SEED, "boot": BOOT, "perm": PERM, "zip_sha256": ZIP_SHA,
                    "python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__}
    json.dump(res, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main(sys.argv)
