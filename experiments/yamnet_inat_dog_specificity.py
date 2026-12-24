"""Does YAMNet name Meow or Purr on iNaturalist dog recordings, with observer accounts as units? (T-76)
Plan: research/runs/2026-12-24-t76-yamnet-inat-dog-specificity.md (frozen in 5951466, PR #123)

    python -m experiments.yamnet_inat_dog_specificity listen DOG_DIR CAT_DIR YAMNET_DIR PRIVATE_DIR
    python -m experiments.yamnet_inat_dog_specificity score DOG_DIR CAT_DIR PRIVATE_DIR OUT_JSON

DOG_DIR and CAT_DIR hold sounds_manifest.tsv, sounds/ and observations/page_*.json of S316 and S88. YAMNET_DIR holds
yamnet.tflite (S65). PRIVATE_DIR gets per-file window scores and never leaves the machine; OUT_JSON gets aggregates
only. `listen` runs the tagger and prints counts only; `score` applies #76's frozen rule once. Nothing is fitted.
Needs macOS afconvert and experiments/yamnet_cat_labels_requirements.txt.
"""
import csv
import json
import re
import subprocess
import sys
import warnings
import wave
from collections import Counter
from pathlib import Path

import numpy as np

from experiments import yamnet_cat_labels as t76

SEED, CAP, BOOT, BAR, THR = 20261224, 5, 10000, 0.10, t76.THR
MANIFEST_SHA256 = {"dog": "44ae2d37cd07fc9c570fd6ff7d4c1b55c20c1a720f7937c25a88190729ff8c1f",
                   "cat": "01b9f90cf899f1ffd5dfb68eb44b06a15cf48a4a3670c55d8b8cbf12a05c135e"}
DOG_CLASSES = ["Bark", "Yip", "Howl", "Bow-wow", "Growling", "Whimper (dog)"]
ROWS = t76.ROWS + list(range(70, 76))  # columns: Meow, Purr, Hiss, Caterwaul, Cat, then DOG_CLASSES
MEOW_RECALL, MEOW_OR_PURR_HIT = 118 / 147, 195 / 227  # #114 at 63c2f32: primary confusion matrix
CAT_WORDS = [t76.WORDS["Meow"], t76.WORDS["Purr"], re.compile(r"cats?|kittens?|kitty|kitties")]


# --- which files ---

def dedup(rows):
    """{species: manifest rows} -> kept rows and counts. Within a species a repeated SHA-256 is kept once, under the
    lowest observation ID (then sound ID); a SHA-256 found in both species is dropped from both."""
    kept, counts = {}, {}
    for sp, rs in rows.items():
        first = {}
        for r in sorted(rs, key=lambda r: (int(r["observation_id"]), int(r["sound_id"]))):
            first.setdefault(r["sha256"], r)
        kept[sp] = first
        counts[sp] = {"files": len(rs), "accounts": len({r["observer_login"] for r in rs}),
                      "repeated_files_dropped": len(rs) - len(first)}
    shared = set.intersection(*(set(k) for k in kept.values()))
    for sp in kept:
        kept[sp] = sorted((r for h, r in kept[sp].items() if h not in shared), key=lambda r: int(r["sound_id"]))
        counts[sp].update(in_both_species_dropped=len(shared), eligible=len(kept[sp]),
                          eligible_accounts=len({r["observer_login"] for r in kept[sp]}))
    return kept, counts


def draw(rows, per=CAP, seed=SEED):
    """Sound IDs of at most `per` random files per account; accounts sorted, files in sound-ID order (as #114)."""
    rng, own = np.random.default_rng(seed), {}
    for r in sorted(rows, key=lambda r: int(r["sound_id"])):
        own.setdefault(r["observer_login"], []).append(r["sound_id"])
    return {own[a][j] for a in sorted(own) for j in rng.choice(len(own[a]), min(per, len(own[a])), replace=False)}


def eligible(dog_dir, cat_dir):
    rows = {}
    for sp, folder in (("dog", Path(dog_dir)), ("cat", Path(cat_dir))):
        if t76.digest(folder / "sounds_manifest.tsv") != MANIFEST_SHA256[sp]:
            raise SystemExit(f"{sp} sounds_manifest.tsv differs from the pinned query")
        with open(folder / "sounds_manifest.tsv", newline="") as f:
            rows[sp] = list(csv.DictReader(f, delimiter="\t"))
        for r in rows[sp]:
            if t76.digest(folder / r["sound_file"]) != r["sha256"]:
                raise SystemExit(f"a {sp} sound differs from its pinned digest")
            r["path"] = folder / r["sound_file"]
    return dedup(rows)


# --- tagger (private) ---

def listen(dog_dir, cat_dir, yamnet, private):
    """Window scores (columns as ROWS) and seconds of every eligible file, kept private. Prints counts only."""
    private = Path(private)
    private.mkdir(parents=True, exist_ok=True)
    kept, counts = eligible(dog_dir, cat_dir)
    net, out = t76.Yamnet(yamnet), {"scores": {}, "failed": {}}
    for sp, rs in kept.items():
        out["scores"][sp], out["failed"][sp] = {}, []
        for r in rs:
            try:
                x = t76.decode(r["path"], private)
            except (subprocess.CalledProcessError, ValueError, AssertionError, wave.Error):
                out["failed"][sp].append(r["sound_id"])
                continue
            out["scores"][sp][r["sound_id"]] = {"seconds": len(x) / t76.SR, "scores": net(x, ROWS).tolist()}
    (private / "scores.json").write_text(json.dumps(out))
    return {sp: {**counts[sp], "scored": len(out["scores"][sp]), "not_decoded": len(out["failed"][sp])} for sp in kept}


# --- per file ---

def features(s):
    """What #76's rule and the rival checks read from one file's window scores (columns as ROWS)."""
    s = np.asarray(s)
    q = s[:, :4]
    name = t76.predict(s)
    qual = q[q.max(1) > THR]
    m = np.sort(qual.mean(0)) if len(qual) else None
    return {"name": name, "hit": name in ("Meow", "Purr"), "any_call": name != "none",
            "tie": bool(m is not None and m[-1] == m[-2]),
            "cat_generic": bool(s[:, 4].max() > THR), "max_meow_or_purr": float(s[:, :2].max()),
            "windows": len(s), "window_hits": int(((q.max(1) > THR) & (q.argmax(1) < 2)).sum()),
            "dog_heard": bool(s[:, 5:11].max() > THR),
            "dog_classes": [bool(v) for v in s[:, 5:11].max(0) > THR]}


# --- statistics; the account is the unit ---

def ci(v):
    """95% percentile interval; resamples where the statistic is undefined (nan) are left out."""
    return [round(float(x), 4) for x in np.nanquantile(v, [.025, .975])]


def rate(groups, num, den=None, seed=SEED, n=BOOT):
    """Observer-weighted (mean of account shares) and pooled rate of num/den, each with a 95% percentile interval
    over accounts resampled with replacement."""
    num = np.asarray(num, float)
    den = np.ones_like(num) if den is None else np.asarray(den, float)
    keys = sorted(set(groups))
    if not keys:
        return {"accounts": 0}
    g = np.searchsorted(keys, groups)
    N, D = np.bincount(g, num, len(keys)), np.bincount(g, den, len(keys))
    pick = np.random.default_rng(seed).integers(len(keys), size=(n, len(keys)))
    return {"accounts": len(keys), "files": len(num), "hits": int(round(num.sum())), "trials": int(round(den.sum())),
            "observer_weighted": round(float((N / D).mean()), 4), "ci95": ci((N / D)[pick].mean(1)),
            "pooled": round(float(N.sum() / D.sum()), 4), "pooled_ci95": ci(N[pick].sum(1) / D[pick].sum(1))}


def joint(dog_groups, dog_hit, dog_score, cat_groups, cat_hit, cat_score, seed=SEED, n=BOOT):
    """Cat-minus-dog observer-weighted naming difference and the cat-versus-dog AUROC of a file score, resampling
    the union of accounts, so an account with both species keeps both."""
    keys = sorted(set(dog_groups) | set(cat_groups))
    gd, gc = np.searchsorted(keys, dog_groups), np.searchsorted(keys, cat_groups)
    share = lambda g, h: np.bincount(g, np.asarray(h, float), len(keys)) / np.bincount(g, None, len(keys))  # noqa: E731
    with np.errstate(invalid="ignore"):
        sd, sc = share(gd, dog_hit), share(gc, cat_hit)  # nan for an account without that species
    ds, cs = np.asarray(dog_score, float), np.asarray(cat_score, float)
    M = (cs[:, None] > ds[None, :]) + .5 * (cs[:, None] == ds[None, :])
    pick = np.random.default_rng(seed).integers(len(keys), size=(n, len(keys)))
    w = np.array([np.bincount(p, None, len(keys)) for p in pick])
    wc, wd = w[:, gc], w[:, gd]
    with np.errstate(invalid="ignore", divide="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)  # a resample without one species is undefined
        diff = np.nanmean(sc[pick], 1) - np.nanmean(sd[pick], 1)
        auc = ((wc @ M) * wd).sum(1) / (wc.sum(1) * wd.sum(1))
    return {"accounts_in_union": len(keys), "accounts_with_both": int((~np.isnan(sd) & ~np.isnan(sc)).sum()),
            "cat_minus_dog": round(float(np.nanmean(sc) - np.nanmean(sd)), 4), "cat_minus_dog_ci95": ci(diff),
            "auroc_cat_vs_dog": round(float(M.mean()), 4), "auroc_ci95": ci(auc),
            "undefined_resamples": int(np.isnan(auc).sum())}


def verdict(r):
    if r["accounts"] < 100:
        return "inconclusive: too few accounts"
    lo, hi = r["ci95"]
    if hi <= BAR:
        return "specific within scope"
    return "not specific (falsifier met)" if lo >= BAR else "inconclusive"


def lr(recall, r):
    """Positive likelihood ratio recall / pooled false rate; the interval carries the dog rate's interval only."""
    lo, hi = r["pooled_ci95"]
    f = lambda v: None if v == 0 else round(recall / v, 2)  # noqa: E731
    return {"recall_from_114": round(recall, 4), "dog_rate": r["pooled"], "lr_plus": f(r["pooled"]),
            "lr_plus_ci95": [f(hi), f(lo)]}


def cat_words(dog_dir):
    """Observation ID -> True / False if its CC-licensed description names a cat word; None if not screenable.
    Descriptions are read in memory only."""
    out = {}
    for p in sorted(Path(dog_dir).glob("observations/page_*.json")):
        for o in json.loads(p.read_text())["results"]:
            if o.get("license_code") not in t76.CC:
                out[str(o["id"])] = None
                continue
            words = re.findall(r"[a-z]+", (o.get("description") or "").lower())
            out[str(o["id"])] = any(pat.fullmatch(w) for w in words for pat in CAT_WORDS)
    return out


def analyse(kept, counts, seen, failed, words, cat_accounts):
    rows = {sp: {r["sound_id"]: r for r in rs} for sp, rs in kept.items()}
    drawn = {sp: draw(kept[sp]) for sp in kept}
    lost = {sp: len(drawn[sp] & set(failed[sp])) for sp in kept}
    if lost["dog"] > .1 * len(drawn["dog"]):
        return {"verdict": f"blocked: {lost['dog']} of {len(drawn['dog'])} drawn dog files did not decode"}
    feats = {sp: {i: features(v["scores"]) for i, v in seen[sp].items()} for sp in kept}
    secs = {sp: {i: v["seconds"] for i, v in seen[sp].items()} for sp in kept}

    def part(sp, ids, key="hit"):
        return rate([rows[sp][i]["observer_login"] for i in ids], [feats[sp][i][key] for i in ids])

    ids = {sp: sorted((i for i in drawn[sp] if i in feats[sp]), key=int) for sp in kept}
    d = ids["dog"]
    acct = [rows["dog"][i]["observer_login"] for i in d]
    f = [feats["dog"][i] for i in d]
    primary = part("dog", d)
    meow = rate(acct, [x["name"] == "Meow" for x in f])
    either = joint(acct, [x["hit"] for x in f], [x["max_meow_or_purr"] for x in f],
                   [rows["cat"][i]["observer_login"] for i in ids["cat"]], [feats["cat"][i]["hit"] for i in ids["cat"]],
                   [feats["cat"][i]["max_meow_or_purr"] for i in ids["cat"]])
    # R1: thirds of the drawn dog files by duration; the cuts read durations only
    s = np.array([secs["dog"][i] for i in d])
    cuts = np.quantile(s, [1 / 3, 2 / 3])
    third = np.digitize(s, cuts)
    thirds = [{"seconds_range": [round(float(s[third == t].min()), 1), round(float(s[third == t].max()), 1)],
               "median_windows": float(np.median([f[k]["windows"] for k in np.flatnonzero(third == t)])),
               **part("dog", [d[k] for k in np.flatnonzero(third == t)])} for t in range(3)]
    # R5: drop files whose CC-licensed observation description names a cat word
    screen = [words.get(rows["dog"][i]["observation_id"]) for i in d]
    # R6: accounts that also posted any S88 cat sound
    both = [rows["dog"][i]["observer_login"] in cat_accounts for i in d]
    heard = [x["dog_heard"] for x in f]
    hit = np.array([x["hit"] for x in f])
    dc = np.array([x["dog_classes"] for x in f]).reshape(-1, 6)
    return {
        "test": "T-76 iNaturalist dog specificity", "plan_commit": "5951466", "seed": SEED, "cap_per_account": CAP,
        "bootstrap_resamples": BOOT, "threshold": THR, "bar": BAR,
        "eligibility": {sp: counts[sp] | {
            "drawn": len(drawn[sp]), "drawn_not_decoded": lost[sp], "drawn_scored": len(ids[sp]),
            "eligible_not_decoded": len(failed[sp])} for sp in kept},
        "primary": primary, "verdict": verdict(primary),
        "named_on_drawn_dog_files": dict(Counter(x["name"] for x in f)),
        "dog_files_decided_by_a_tie": sum(x["tie"] for x in f),
        "dog_meow_named": meow, "dog_purr_named": rate(acct, [x["name"] == "Purr" for x in f]),
        "dog_seconds": {"total": round(float(s.sum()), 1), "median": round(float(np.median(s)), 2)},
        "secondary": {
            "cat_reference_meow_or_purr": part("cat", ids["cat"]),
            "cat_named": dict(Counter(feats["cat"][i]["name"] for i in ids["cat"])),
            "joint_cat_dog": either,
            "per_window": rate(acct, [x["window_hits"] for x in f], [x["windows"] for x in f]),
            "baselines": {"perfect_specificity": 0.0, "meow": lr(MEOW_RECALL, meow),
                          "meow_or_purr": lr(MEOW_OR_PURR_HIT, primary)}},
        "rival_checks": {
            "R1_length_thirds": {"cuts_seconds": [round(float(c), 2) for c in cuts], "thirds": thirds},
            "R2_all_eligible_dog_files": part("dog", sorted(feats["dog"], key=int)),
            "R3_any_cat_call_named": part("dog", d, "any_call"),
            "R4_generic_cat_over_threshold": part("dog", d, "cat_generic"),
            "R5_cat_words_dropped": {"screened": sum(v is not None for v in screen),
                                     "not_screenable": sum(v is None for v in screen),
                                     "dropped": sum(v is True for v in screen),
                                     **part("dog", [i for i, v in zip(d, screen) if v is not True])},
            "R6_accounts_with_cat_sounds": {"yes": part("dog", [i for i, b in zip(d, both) if b]),
                                            "no": part("dog", [i for i, b in zip(d, both) if not b])}},
        "exploratory": {
            "note": "E1, named in the plan as exploratory.",
            "E1_dog_call_heard": {"yes": part("dog", [i for i, h in zip(d, heard) if h]),
                                  "no": part("dog", [i for i, h in zip(d, heard) if not h])},
            "E1_dog_class_over_threshold": {
                "false_named_files": int(hit.sum()),
                "among_false_named": dict(zip(DOG_CLASSES, dc[hit].sum(0).tolist())),
                "other_files": int((~hit).sum()),
                "among_other": dict(zip(DOG_CLASSES, dc[~hit].sum(0).tolist()))}},
    }


def score(dog_dir, cat_dir, private, out):
    kept, counts = eligible(dog_dir, cat_dir)
    with open(Path(cat_dir) / "sounds_manifest.tsv", newline="") as f:  # R6 counts every S88 account, as planned
        cat_accounts = {r["observer_login"] for r in csv.DictReader(f, delimiter="\t")}
    data = json.loads((Path(private) / "scores.json").read_text())
    result = analyse(kept, counts, data["scores"], data["failed"], cat_words(dog_dir), cat_accounts)
    Path(out).write_text(json.dumps(result, indent=1) + "\n")
    return {k: result[k] for k in ("primary", "verdict") if k in result}


if __name__ == "__main__":
    step = {"listen": (listen, 4), "score": (score, 4)}.get(sys.argv[1] if len(sys.argv) > 1 else "")
    if not step or len(sys.argv) != step[1] + 2:
        sys.exit(__doc__)
    print(json.dumps(step[0](*sys.argv[2:]), indent=1))
