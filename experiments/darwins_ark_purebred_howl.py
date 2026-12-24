"""T-53: in near-purebred Darwin's Ark dogs, does owner-reported howling follow northern-spitz ancestry more than
scent-hound ancestry?

    python -I experiments/darwins_ark_purebred_howl.py --count DarwinsArk.zip > COUNT.json   # reads no answer
    python -I experiments/darwins_ark_purebred_howl.py DarwinsArk.zip > RESULT.json

Darwin's Ark (Morrill and coauthors 2022, Zenodo record 6522639, CC0). Members are read inside the zip. Genotyped dogs
whose largest breed ancestry is 0.45 or more, relatives of #115's 1,037 dogs dropped, one dog of each related pair
dropped. Spearman rank correlations, bootstraps and permutations: nothing is fitted or tuned. Prints aggregates only:
never a dog ID, kinship pair, per-dog row or owner text. Loading, pruning and the rank estimator are copied from
experiments/darwins_ark_howl_ancestry.py on #115's branch, which stays unchanged.
Plan: research/runs/2026-12-24-t53-darwins-ark-purebred-howl.md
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

SEED, SEED_115 = 20261224, 20261223
BOOT, PERM, CHUNK = 10_000, 10_000, 1_000
CUT, KIN, CARRY, MIN_CARRIERS, MIN_KEPT = 0.45, 0.177, 0.05, 15, 500
SPITZ = ("siberian husky", "alaskan malamute")
HOUND = ("beagle", "bloodhound", "basset hound")
ANCIENT = ("akita", "alaskan malamute", "basenji", "chow chow", "shar pei", "shiba inu",
           "siberian husky", "samoyed", "afghan hound", "saluki")
APRIME = tuple(b for b in ANCIENT if b != "chow chow")
LABEL_TERMS = ANCIENT + HOUND + ("hound", "beagle", "basset", "husky", "malamute")
LABEL_FIELDS = ("breed1", "breed2", "owner_breed")
LIKERT = "Never|Rarely|Sometimes|Often|Always"
ITEMS = {"17": "DOG howls", "64": "DOG turns in circles before pooping"}
EXPECT = (2155, 101, 1071, 1084)  # genotyped dogs, panel breeds, admixed (< 0.45), near-purebred (>= 0.45)
KEPT_115 = 1037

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

def breed_calls(rows, expect=EXPECT):
    """{dog: {breed: pct}} for every genotyped dog, after the frozen panel checks."""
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
    admixed = sum(max(v.values()) < CUT for v in calls.values())
    if (admixed, len(calls) - admixed) != expect[2:]:
        raise Stop(f"{admixed} admixed and {len(calls) - admixed} near-purebred dogs")
    return calls


def check_questions(rows):
    got = {r["id"]: (r["string"], r["options"]) for r in rows if r["id"] in ITEMS}
    for q, text in ITEMS.items():
        if got.get(q) != (text, LIKERT):
            raise Stop(f"question {q} differs from the plan")


def earliest(rows, keep):
    """{item: {dog: [code, age, n answers, n distinct codes]}}: earliest non-NA answer by time, ties by file order.
    Only rows of an item in ITEMS whose dog is in keep[item] are read."""
    opts = LIKERT.split("|")
    best, codes = {q: {} for q in ITEMS}, {}
    for r in rows:
        q = r["question"]
        if q not in ITEMS or r["dog"] not in keep[q] or r["answer"] == "NA":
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
    """Pairs of dogs in `dogs` with KING kinship >= 0.177, and the dogs of `dogs` that appear in the file."""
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
    return pairs, dogs & seen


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


def owner_named(row):
    """Frozen owner-label rule: any owner breed field names a frozen breed, a hound, a husky or a malamute."""
    text = " | ".join((row.get(f) or "").lower() for f in LABEL_FIELDS)
    return any(t in text for t in LABEL_TERMS)


def select(calls, q17, pairs, seed=SEED, kept_115=KEPT_115):
    """Rebuild #115's kept dogs, drop near-purebred dogs related to them, prune pairs inside the rest."""
    admixed = {d for d, v in calls.items() if max(v.values()) < CUT}
    adm = admixed & set(q17)
    kept115 = set(prune(adm, {p for p in pairs if p <= adm}, SEED_115))
    if len(kept115) != kept_115:
        raise Stop(f"#115's kept set rebuilt as {len(kept115)} dogs")
    elig = (set(calls) - admixed) & set(q17)
    rel115 = {d for p in pairs if p & kept115 for d in p & elig}
    base = elig - rel115
    inner = {p for p in pairs if p <= base}
    return {"near_purebred": len(calls) - len(admixed), "eligible_q17": len(elig), "related_to_115": len(rel115),
            "inner_pairs": len(inner), "base": base, "inner": inner, "kept": prune(base, inner, seed)}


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


def _boot(q, x, y, seed, boot):
    """Paired dog-bootstrap rhos of q with x and with y. The same seed and n give the same resamples."""
    rng, rx, ry = np.random.default_rng(seed), [], []
    for start in range(0, boot, CHUNK):
        idx = rng.integers(0, len(q), (min(CHUNK, boot - start), len(q)))
        rq = rankdata(q[idx], axis=1)
        rx.append(_rowcorr(rq, rankdata(x[idx], axis=1))), ry.append(_rowcorr(rq, rankdata(y[idx], axis=1)))
    return np.concatenate(rx), np.concatenate(ry)


def compare(q, x, y, names=("S", "H"), seed=SEED, boot=BOOT, perm=PERM):
    """rho_x, rho_y and D = rho_x - rho_y with paired dog-bootstrap intervals and permutation p for each rho."""
    q, x, y = (np.asarray(v, float) for v in (q, x, y))
    a, b = names
    out = {"dogs": len(q), f"rho_{a}": spearman(q, x), f"rho_{b}": spearman(q, y)}
    out["D"] = out[f"rho_{a}"] - out[f"rho_{b}"]
    rx, ry = _boot(q, x, y, seed, boot)
    out[f"ci_{a}"], out[f"ci_{b}"], out["ci_D"] = ci(rx), ci(ry), ci(rx - ry)
    if perm:
        rng = np.random.default_rng(seed)
        rq, rkx, rky = rankdata(q), rankdata(x), rankdata(y)
        hits = np.zeros(2)
        for start in range(0, perm, CHUNK):
            s = rng.permuted(np.tile(rq, (min(CHUNK, perm - start), 1)), axis=1)
            hits += [(np.abs(_rowcorr(s, rkx)) >= abs(out[f"rho_{a}"]) - 1e-12).sum(),
                     (np.abs(_rowcorr(s, rky)) >= abs(out[f"rho_{b}"]) - 1e-12).sum()]
        out[f"p_{a}"], out[f"p_{b}"] = ((1 + hits) / (1 + perm)).tolist()
    return out


def verdict(ci_s, ci_d):
    """Frozen rule, checked in order."""
    if ci_d[1] < 0:
        return "contradicted"
    if ci_d[0] > 0 and ci_s[0] > 0:
        return "consistent with S75's direction"
    return "inconclusive"


def share(cx, cy):
    """P(x > y) + 0.5 P(x = y) from counts of codes 0..4 (last axis); rows may be stacked."""
    px, py = cx / cx.sum(-1, keepdims=True), cy / cy.sum(-1, keepdims=True)
    return (px * (np.cumsum(py, -1) - py + 0.5 * py)).sum(-1)


def head_to_head(qx, qy, seed=SEED, boot=BOOT):
    """Share of x over y with a bootstrap that resamples each group separately, and a two-sided Mann-Whitney U p."""
    qx, qy = np.asarray(qx, int), np.asarray(qy, int)
    out = {"n_x": len(qx), "n_y": len(qy)}
    if not (len(qx) and len(qy)):
        return out
    cx, cy = np.bincount(qx, minlength=5), np.bincount(qy, minlength=5)
    rng = np.random.default_rng(seed)
    bx, by = rng.multinomial(len(qx), cx / len(qx), boot), rng.multinomial(len(qy), cy / len(qy), boot)
    # Avoid duplicating carrier means that can reveal a small group by subtraction.
    out.update(share=float(share(cx, cy)), ci=ci(share(bx, by)),
               p=float(mannwhitneyu(qx, qy, alternative="two-sided").pvalue))
    return out


def holm(ps):
    order = sorted(range(len(ps)), key=ps.__getitem__)
    adj, run = [0.0] * len(ps), 0.0
    for k, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - k) * ps[i]))
        adj[i] = run
    return adj


def excludes(interval, sign):
    """True if the interval lies wholly on the side of 0 given by sign."""
    return interval[0] > 0 if sign > 0 else interval[1] < 0 if sign < 0 else False


# ---------- analysis ----------

def ancestry(calls, dogs, breeds):
    return np.array([sum(calls[d].get(b, 0.0) for b in breeds) for d in dogs])


def carriers(calls, dogs):
    s, h = ancestry(calls, dogs, SPITZ), ancestry(calls, dogs, HOUND)
    return {"S_0.05": int((s >= CARRY).sum()), "S_0.45": int((s >= CUT).sum()),
            "H_0.05": int((h >= CARRY).sum()), "H_0.45": int((h >= CUT).sum())}


def count(calls, labelled):
    """Pre-scoring count: near-purebred dogs and carriers, before and after the owner-label exclusion. No answers."""
    pure = sorted(d for d, v in calls.items() if max(v.values()) >= CUT)
    rest = [d for d in pure if not labelled.get(d, False)]
    return {"near_purebred": len(pure), "owner_named": len(pure) - len(rest), **carriers(calls, pure),
            "after_owner_label": {"dogs": len(rest), **carriers(calls, rest)}}


def analyse(calls, ans, pairs, in_kin, sex, labelled, seed=SEED, boot=BOOT, perm=PERM):
    q17 = ans["17"]
    sel = select(calls, q17, pairs, seed)
    kept = sel.pop("kept")
    base, inner = sel.pop("base"), sel.pop("inner")
    S, H = ancestry(calls, kept, SPITZ), ancestry(calls, kept, HOUND)
    sel.update(kept=len(kept), kept_not_in_kinship=len(set(kept) - in_kin),
               S_carriers=int((S >= CARRY).sum()), H_carriers=int((H >= CARRY).sum()))
    if len(kept) < MIN_KEPT or min(sel["S_carriers"], sel["H_carriers"]) < MIN_CARRIERS:
        raise Stop(f"not testable: {sel}")
    q = np.array([q17[d][0] for d in kept], float)
    res = {"counts": sel, "primary": compare(q, S, H, seed=seed, boot=boot, perm=perm)}
    pr = res["primary"]
    res["verdict"] = verdict(pr["ci_S"], pr["ci_D"])

    # secondaries
    sec, fam = {}, {}
    sec["ancient_without_chow_chow"] = compare(q, ancestry(calls, kept, APRIME), H, ("Aprime", "H"), seed, boot, perm)
    sec["ancient_without_chow_chow"].pop("p_H")
    fam["Aprime rho"] = sec["ancient_without_chow_chow"]["p_Aprime"]
    cs, ch = S >= CARRY, H >= CARRY
    groups = {"S_only": cs & ~ch, "H_only": ch & ~cs, "neither": ~cs & ~ch, "both": cs & ch}
    h2h = {"S_vs_H": head_to_head(q[groups["S_only"]], q[groups["H_only"]], seed, boot),
           "S_vs_neither": head_to_head(q[groups["S_only"]], q[groups["neither"]], seed, boot),
           "H_vs_neither": head_to_head(q[groups["H_only"]], q[groups["neither"]], seed, boot),
           "both_carriers_left_out": int(groups["both"].sum())}
    sec["carriers_head_to_head"] = h2h
    for k in ("S_vs_H", "S_vs_neither", "H_vs_neither"):
        if "p" in h2h[k]:
            fam[f"{k} U"] = h2h[k]["p"]
    res["secondaries"] = sec

    # controls
    con = {}
    ds = np.array([i for i, d in enumerate(kept) if d in ans["64"]], int)
    q64 = np.array([ans["64"][kept[i]][0] for i in ds], float)
    c64 = compare(q64, S[ds], H[ds], seed=seed, boot=boot, perm=perm)
    b17, b64 = _boot(q[ds], S[ds], H[ds], seed, boot), _boot(q64, S[ds], H[ds], seed, boot)
    c64["Q17_minus_Q64"] = {"dogs": len(ds),
                            "S": spearman(q[ds], S[ds]) - c64["rho_S"], "ci_S": ci(b17[0] - b64[0]),
                            "H": spearman(q[ds], H[ds]) - c64["rho_H"], "ci_H": ci(b17[1] - b64[1])}
    c64["response_style_flags"] = {k: excludes(c64[f"ci_{k}"], np.sign(pr[f"rho_{k}" if k != "D" else "D"]))
                                   for k in ("S", "H", "D")}
    con["Q64"] = c64
    fam["Q64 rho_S"], fam["Q64 rho_H"] = c64["p_S"], c64["p_H"]

    lab = np.array([labelled.get(d, False) for d in kept])
    ol = {"owner_named": int(lab.sum()), "dogs": int((~lab).sum()),
          "S_carriers": int((cs & ~lab).sum()), "H_carriers": int((ch & ~lab).sum())}
    ol["testable"] = min(ol["S_carriers"], ol["H_carriers"]) >= MIN_CARRIERS
    est = compare(q[~lab], S[~lab], H[~lab], seed=seed, boot=boot, perm=perm)
    if ol["testable"]:
        ol["estimate"] = est
        fam["owner-label rho_S"], fam["owner-label rho_H"] = est["p_S"], est["p_H"]
        decisive = excludes(pr["ci_D"], np.sign(pr["D"]))
        ol["D_survives"] = bool(decisive and excludes(est["ci_D"], np.sign(pr["D"]))) if decisive else None
    else:
        ol["descriptive_only_not_interpreted"] = est
    con["owner_label"] = ol

    con["leave_one_breed_out"] = {
        "S_husky_only": spearman(q, ancestry(calls, kept, ("siberian husky",))),
        "S_malamute_only": spearman(q, ancestry(calls, kept, ("alaskan malamute",))),
        **{f"H_without_{b}": spearman(q, H - ancestry(calls, kept, (b,))) for b in HOUND}}
    draws = []
    for s in range(seed + 1, seed + 21):
        k = prune(base, inner, s)
        qa = np.array([q17[d][0] for d in k], float)
        rs, rh = spearman(qa, ancestry(calls, k, SPITZ)), spearman(qa, ancestry(calls, k, HOUND))
        draws.append((len(k), rs, rh, rs - rh))
    draws = np.array(draws)
    con["relatives_draws"] = {"seeds": [seed + 1, seed + 20], "kept_range": [int(draws[:, 0].min()), int(draws[:, 0].max())],
                              **{k: [float(draws[:, i].min()), float(draws[:, i].max())] for i, k in
                                 ((1, "rho_S_range"), (2, "rho_H_range"), (3, "D_range"))}}
    every = sorted(base)
    con["no_pruning"] = compare([q17[d][0] for d in every], ancestry(calls, every, SPITZ),
                                ancestry(calls, every, HOUND), seed=seed, boot=boot, perm=0)
    ik = np.array([d in in_kin for d in kept])
    con["in_kinship_only"] = compare(q[ik], S[ik], H[ik], seed=seed, boot=boot, perm=0)
    res["controls"] = con
    res["holm"] = dict(zip(fam, holm(list(fam.values()))))
    res["qualifiers"] = {
        "carrier_share": (res["verdict"] != "inconclusive" and "ci" in h2h["S_vs_H"]
                          and h2h["S_vs_H"]["ci"][0] <= 0.5 <= h2h["S_vs_H"]["ci"][1]),
        "response_style": [k for k, v in c64["response_style_flags"].items() if v],
        "owner_label_D_survives": ol.get("D_survives") if ol["testable"] else "not testable"}

    age = np.array([np.nan if q17[d][1] is None else q17[d][1] for d in kept])
    largest = [max(calls[d], key=calls[d].get) for d in kept]
    res["descriptive"] = {
        "q17_counts": dict(zip(LIKERT.split("|"), np.bincount(q.astype(int), minlength=5).tolist())),
        "q17_repeat_dogs": sum(q17[d][2] > 1 for d in kept),
        "q17_repeat_dogs_codes_differ": sum(q17[d][3] > 1 for d in kept),
        "sex": {s: sum(sex.get(d, "missing") == s for d in kept) for s in sorted({sex.get(d, "missing") for d in kept})},
        "age_median": float(np.nanmedian(age)), "age_missing": int(np.isnan(age).sum()),
        "rho_S_H": spearman(S, H), **carriers(calls, kept),
        "largest_breed": {b: largest.count(b) for b in SPITZ + HOUND},
        # The complete set of group means can disclose an individual response.
        "carrier_group_counts": {g: int(m.sum()) for g, m in groups.items()},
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


def load(path, count_only=False):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    if h.hexdigest() != ZIP_SHA:
        raise Stop("zip SHA-256 differs from the pin")
    with zipfile.ZipFile(path) as z:
        calls = breed_calls(_member(z, "breedcalls.csv"))
        pure = {d for d, v in calls.items() if max(v.values()) >= CUT}
        sex, labelled = {}, {}
        for r in _member(z, "dogs.csv"):
            if r["id"] in pure:  # owner fields reduced to one flag here; the text is not kept
                sex[r["id"]], labelled[r["id"]] = r["sex"], owner_named(r)
        if count_only:
            return calls, labelled
        check_questions(_member(z, "questions.csv"))
        ans, na_time = earliest(_member(z, "answers.csv"), {"17": set(calls), "64": pure})
        pairs, in_kin = related(_member(z, "kinship.csv"), set(ans["17"]))
    return calls, ans, pairs, in_kin, sex, labelled, {"answers_na_time": na_time}


def main(argv):
    setup = {"seed": SEED, "boot": BOOT, "perm": PERM, "zip_sha256": ZIP_SHA,
             "python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__}
    if argv[1] == "--count":
        res = count(*load(argv[2], count_only=True))
    else:
        calls, ans, pairs, in_kin, sex, labelled, audit = load(argv[1])
        res = analyse(calls, ans, pairs, in_kin, sex, labelled)
        res["counts"].update(audit)
    res["setup"] = setup
    json.dump(res, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main(sys.argv)
