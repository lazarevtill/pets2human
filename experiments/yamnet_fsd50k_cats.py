"""Do YAMNet's Meow and Purr classes agree with FSD50K's listener-checked cat labels, uploaders as units? (T-76)

    python -m experiments.yamnet_fsd50k_cats select FSD_DIR WILD_CSV PRIVATE_DIR OUT_JSON
    python -m experiments.yamnet_fsd50k_cats fetch PRIVATE_DIR OUT_JSON
    python -m experiments.yamnet_fsd50k_cats listen YAMNET_DIR PRIVATE_DIR
    python -m experiments.yamnet_fsd50k_cats score PRIVATE_DIR OUT_JSON
    python -m experiments.yamnet_fsd50k_cats explore FSD_DIR PRIVATE_DIR OUT_JSON
    python -m experiments.yamnet_fsd50k_cats length PRIVATE_DIR OUT_JSON

FSD_DIR holds the unpacked FSD50K.ground_truth and FSD50K.metadata (S412), WILD_CSV is S11's wild_labels.csv (only its
Freesound IDs and licence column are read), YAMNET_DIR yamnet.tflite (S65). PRIVATE_DIR gets the clips, the draw and
everything tied to one clip or uploader, and never leaves the machine. OUT_JSON gets aggregates only. `select` uses
labels and metadata alone. Only the pinned CC0 and BY draw is enabled. `fetch` downloads the drawn clips and keeps a clip only if its CRC-32 matches the official
archive; `listen` runs the tagger and prints no score; `score` applies #76's frozen rule once.
`explore` adds checks chosen after the score was seen. `length`, added after the independent check, scores clip length
alone as a rival namer; it reads clip sizes from the official archive's central directory and fetches no audio.
Needs macOS afconvert and experiments/yamnet_cat_labels_requirements.txt.
"""
import csv
import http.client
import json
import re
import struct
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave
import zlib
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path

import numpy as np

from experiments import yamnet_cat_labels as t76
from experiments.meow_time_vs_count import S11_SHA256

SEED, CAP, BOOT, THR = 20261223, 5, t76.BOOT, t76.THR
CC0, BY = "http://creativecommons.org/publicdomain/zero/1.0/", "http://creativecommons.org/licenses/by/3.0/"
NC, SAMPLING = "http://creativecommons.org/licenses/by-nc/3.0/", "http://creativecommons.org/licenses/sampling+/1.0/"
FAMILY = {CC0: "CC0", BY: "CC BY", NC: "CC BY-NC", SAMPLING: "Sampling+"}
PRIMARY = {CC0, BY}
RIP = re.compile(r"\b(youtube|tv|television|films?|movies?|rip|ripped|recorded from)\b", re.I)  # frozen in the plan
CALLS = {"Meow", "Purr", "Hiss", "Growling"}  # the cat call classes in the FSD50K vocabulary
PP_MID = {"Meow": "/m/07qrkrw", "Purr": "/m/02yds9"}
# arm: (call kinds, licences); every arm also drops S11 IDs and rip-regex hits, then draws at most CAP clips per uploader
ARMS = {"primary": ({"Meow", "Purr"}, PRIMARY),
        "meow_and_purr": ({"Meow+Purr"}, PRIMARY), "hiss_only": ({"Hiss"}, PRIMARY), "no_call_label": ({"none"}, PRIMARY)}
# Fetch method from PR #112 (experiments/yamnet_dog_calls.py on branch yamnet-dog-calls-fsd50k, 0a42d81), which credits #110.
MIRROR = "https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/ccf1acaff12f3f4a4c10052dddafbb6d22152c9b/clips/"
OFFICIAL = "https://zenodo.org/records/4060432/files/FSD50K.{}_audio.zip?download=1"


# --- which clips (labels and metadata only) ---

def kind(labels):
    """None unless Cat without Dog or Bark; else the cat call labels joined by '+', or 'none'."""
    if "Cat" not in labels or labels & {"Dog", "Bark"}:
        return None
    return "+".join(sorted(labels & CALLS)) or "none"


def draw(ids, who, per=CAP, seed=SEED):
    """At most `per` random clips of each uploader; uploaders and clips taken in sorted order (as #112's draw)."""
    rng, own = np.random.default_rng(seed), {}
    for i in sorted(ids, key=int):
        own.setdefault(who[i], []).append(i)
    return sorted((own[n][j] for n in sorted(own) for j in rng.choice(len(own[n]), min(per, len(own[n])), replace=False)),
                  key=int)


def s11_ids(wild_csv):
    """Freesound sound ID to the licence S11's list records; the list must be the pinned release."""
    path = Path(wild_csv)
    if sha256(path.read_bytes()).hexdigest() != S11_SHA256:
        raise ValueError("S11 list differs from the pinned release")
    with open(path, newline="", encoding="utf-8") as f:
        return {m.group(1): r["license"].strip() for r in csv.DictReader(f)
                if (m := re.search(r"freesound\.org/.*/sounds/(\d+)", r["page"]))}


def load(fsd):
    clips, fsd = {}, Path(fsd)
    pp = json.loads((fsd / "FSD50K.metadata/pp_pnp_ratings_FSD50K.json").read_text())
    for part in ("dev", "eval"):
        info = json.loads((fsd / f"FSD50K.metadata/{part}_clips_info_FSD50K.json").read_text())
        with open(fsd / f"FSD50K.ground_truth/{part}.csv", newline="") as f:
            for r in csv.DictReader(f):
                m, k = info[r["fname"]], kind(set(r["labels"].split(",")))
                if k is None:
                    continue
                rating = pp.get(r["fname"], {}).get(PP_MID.get(k), [])
                clips[r["fname"]] = {"kind": k, "who": m["uploader"], "licence": m["license"], "part": part,
                                     "title": m["title"], "rip": bool(RIP.search(" ".join([m["title"], m["description"], *m["tags"]]))),
                                     "pp": 1.0 in rating and .5 not in rating}  # predominant, never rated PNP
    return clips


# Recounted from the pinned release metadata and S11 exclusions. Includes all four
# retained draws and their clip metadata. The earlier mixed-licence draw is on hold.
DRAW_SHA256 = "fb7c1b0170b261e4ec88f7af0e7bc3150bed0c3dbca5f94e6db58e425aef6b2c"


def check_draw(manifest):
    if any(c.get("licence") not in PRIMARY for c in manifest["clips"].values()):
        raise ValueError("Only CC0 and CC BY clips are eligible")
    raw = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
    if sha256(raw).hexdigest() != DRAW_SHA256:
        raise ValueError("Draw differs from the pinned selection. Check the inputs and use a fresh private folder.")


def checked_manifest(private):
    manifest = json.loads((private / "manifest.json").read_text())
    check_draw(manifest)
    return manifest


def select(fsd, wild_csv, private, out):
    private = Path(private)
    private.mkdir(parents=True, exist_ok=True)
    clips, s11 = load(fsd), s11_ids(wild_csv)
    who = {i: c["who"] for i, c in clips.items()}
    arms, funnel = {}, {}
    for arm, (kinds, licences) in ARMS.items():
        pool = [i for i, c in clips.items() if c["kind"] in kinds]
        lic = [i for i in pool if clips[i]["licence"] in licences]
        new = [i for i in lic if i not in s11]
        ok = [i for i in new if not clips[i]["rip"]]
        arms[arm] = draw(ok, who)
        funnel[arm] = {"cat_clips_of_these_kinds": len(pool), "licence_allowed": len(lic), "not_on_s11_list": len(new),
                       "no_rip_hit": len(ok), "uploaders": len({who[i] for i in ok}), "drawn": len(arms[arm]),
                       "drawn_by_kind": dict(Counter(clips[i]["kind"] for i in arms[arm])),
                       "drawn_by_licence": dict(Counter(FAMILY[clips[i]["licence"]] for i in arms[arm])),
                       "drawn_eval_part": sum(clips[i]["part"] == "eval" for i in arms[arm]),
                       "drawn_pp": sum(clips[i]["pp"] for i in arms[arm])}
    inside = sorted((i for i in s11 if i in clips), key=int)
    family = {"CC0": "CC0", "CC BY": "CC BY", "CC BY-NC": "CC BY-NC"}
    audit = {"s11_freesound_ids": len(s11), "in_fsd50k_cat_clips": len(inside),
             "by_kind": dict(Counter(clips[i]["kind"] for i in inside)),
             "licence_pairs_s11_vs_fsd50k": dict(Counter(f"{s11[i]} | {FAMILY[clips[i]['licence']]}" for i in inside)),
             "family_matches": sum(family.get(re.sub(r" \d\.\d$", "", s11[i])) == FAMILY[clips[i]["licence"]] for i in inside)}
    ids = sorted({i for v in arms.values() for i in v}, key=int)
    manifest = {"arms": arms, "s11_uploaders": sorted({who[i] for i in inside}),
                "clips": {i: {k: clips[i][k] for k in ("kind", "who", "part", "licence", "pp")} for i in ids}}
    check_draw(manifest)
    (private / "manifest.json").write_text(json.dumps(manifest))
    with open(private / "credits.tsv", "w", newline="") as f:  # attribution kept privately: ID, uploader, licence, title
        csv.writer(f, delimiter="\t").writerows([("fsd50k_id", "uploader", "licence", "title"),
                                                 *((i, who[i], clips[i]["licence"], clips[i]["title"]) for i in ids)])
    result = {"test": "T-76 FSD50K cats", "seed": SEED, "cap_per_uploader": CAP, "eligibility": funnel,
              "s11_licence_audit": audit, "clips_to_fetch": len(ids)}
    Path(out).write_text(json.dumps(result, indent=1) + "\n")
    return result


# --- sound (fetch method from PR #112) ---

def tail(url, n=1 << 23):
    """The last n bytes of a file over HTTP."""
    with urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes=-{n}"}), timeout=120) as r:
        assert r.status == 206, "server ignored the range"
        return r.read()


def listed_crcs(b, field=16):
    """File stem to CRC-32 from the central directory at the end of the last part of a split ZIP.
    field=24 gives the uncompressed size instead."""
    out, at = {}, b.index(b"PK\1\2")
    while b[at:at + 4] == b"PK\1\2":
        crc, (name, extra, note) = struct.unpack_from("<I", b, at + field)[0], struct.unpack_from("<HHH", b, at + 28)
        path = b[at + 46:at + 46 + name].decode()
        if path.endswith(".wav"):
            out[Path(path).stem] = crc
        at += 46 + name + extra + note
    return out


def patiently(call, tries=6):
    for n in range(tries):
        try:
            return call()
        except (urllib.error.URLError, http.client.HTTPException, TimeoutError, ConnectionError) as e:
            if getattr(e, "code", None) in (401, 403, 404) or n == tries - 1:
                raise
            wait = getattr(e, "headers", None) and e.headers.get("Retry-After")
            time.sleep(int(wait) if wait and wait.isdigit() else 5 * 2 ** n)


def fetch(private, out):
    """Download each drawn clip from the mirror; keep it only if its CRC-32 matches the official Zenodo archive."""
    private = Path(private)
    manifest = checked_manifest(private)
    (private / "clips").mkdir(exist_ok=True)
    clips = manifest["clips"]
    crcs = {part: listed_crcs(patiently(lambda: tail(OFFICIAL.format(part)))) for part in ("dev", "eval")}

    def get(i):
        """Seconds of sound, or None if the clip is unavailable or differs from the official archive."""
        path, part = private / "clips" / f"{i}.wav", clips[i]["part"]
        if not path.exists():
            try:
                data = patiently(lambda: urllib.request.urlopen(f"{MIRROR}{part}/{i}.wav", timeout=120).read())
            except urllib.error.URLError:
                return None
            if zlib.crc32(data) != crcs[part].get(i):
                return None
            path.write_bytes(data)
        data = path.read_bytes()
        if zlib.crc32(data) != crcs[part].get(i):
            raise ValueError("Stored clip differs from the release")
        with wave.open(str(path)) as w:
            return w.getnframes() / w.getframerate(), sha256(data).hexdigest()

    ids = sorted(clips, key=int)
    with ThreadPoolExecutor(4) as workers:
        verified = {i: pair for i, pair in zip(ids, workers.map(get, ids)) if pair is not None}
    good = sorted(verified, key=int)
    seconds = {i: pair[0] for i, pair in verified.items()}
    (private / "verified.json").write_text(json.dumps({i: pair[1] for i, pair in verified.items()}))
    (private / "fetched.json").write_text(json.dumps({i: seconds[i] for i in good}))
    result = json.loads(Path(out).read_text())
    result["fetch"] = {"clips_drawn": len(ids), "clips_matching_the_official_crc": len(good),
                       "minutes": round(sum(seconds[i] for i in good) / 60, 1),
                       "by_arm": {a: {"drawn": len(v), "usable": sum(i in seconds for i in v)}
                                  for a, v in manifest["arms"].items()}}
    Path(out).write_text(json.dumps(result, indent=1) + "\n")
    return result["fetch"]


def listen(yamnet, private):
    """Window scores of Meow, Purr, Hiss, Caterwaul and Cat for every usable clip, kept private. Prints counts only."""
    private = Path(private)
    manifest = checked_manifest(private)
    fetched = json.loads((private / "fetched.json").read_text())
    verified = json.loads((private / "verified.json").read_text())
    if fetched.keys() != verified.keys() or not fetched.keys() <= manifest["clips"].keys():
        raise ValueError("Fetched clips do not match the verified draw")
    seen, failed = {}, 0
    net = t76.Yamnet(yamnet)
    for i in fetched:
        path = private / "clips" / f"{i}.wav"
        if sha256(path.read_bytes()).hexdigest() != verified[i]:
            raise ValueError("Stored clip changed after verification")
        try:
            seen[i] = net(t76.decode(path, private)).astype(float).tolist()
        except (subprocess.CalledProcessError, ValueError, AssertionError, wave.Error):
            failed += 1
    (private / "scores.json").write_text(json.dumps(seen))
    return {"clips_scored": len(seen), "not_decoded": failed}


# --- statistics; the uploader is the unit ---

def boot(groups, a, b, stat):
    return t76.bootstrap(groups, a, b, stat, BOOT, SEED)  # seed passed on purpose: #76's default is 20261222


def summary(human, pred, groups):
    """#76's summary for two listener classes, with the uploader bootstrap at this test's seed."""
    human, pred = np.asarray(human), np.asarray(pred)
    support = {c: int((human == c).sum()) for c in ("Meow", "Purr")}
    present = [c for c in support if support[c]]
    k, (k_ci, k_undef) = t76.kappa(human, pred), boot(groups, human, pred, t76.kappa)
    major = max(present, key=support.get)
    return {"clips": len(human), "uploaders": len(set(groups)),
            "kappa": None if np.isnan(k) else round(k, 4), "kappa_ci95": k_ci, "kappa_undefined_resamples": k_undef,
            "accuracy": round(t76.accuracy(human, pred), 4), "accuracy_ci95": boot(groups, human, pred, t76.accuracy)[0],
            "coverage": round(float(np.mean(pred != "none")), 4), "support": support,
            "recall": {c: round(float(np.mean(pred[human == c] == c)), 4) for c in present},
            "recall_ci95": {c: boot(groups, human, pred, lambda a, b, c=c: np.mean(b[a == c] == c) if (a == c).any()
                                    else np.nan)[0] for c in present},
            "macro_recall": round(float(np.mean([np.mean(pred[human == c] == c) for c in present])), 4),
            "confusion": {c: {p: int(((human == c) & (pred == p)).sum()) for p in t76.ORDER + ["none"]} for c in present},
            "majority_baseline": {"class": major, "accuracy": round(support[major] / len(human), 4),
                                  "macro_recall": round(1 / len(present), 4), "kappa": 0.0}}


def verdict(s):
    return t76.verdict({**s, "items": s["clips"], "observers": s["uploaders"]})  # #76's rule, unchanged


def names(ids, seen, thr=THR, rule="mean"):
    return np.array([t76.predict(np.asarray(seen[i]), thr, rule) for i in ids])


def cat_share(ids, seen, pred):
    cat = np.array([np.max(np.asarray(seen[i])[:, 4]) > THR for i in ids])
    none = pred == "none"
    return {"clips": int(cat.sum()), "share": round(float(cat.mean()), 4),
            "share_among_none": round(float(cat[none].mean()), 4) if none.any() else None}


def described(ids, seen, clips):
    """Named classes on clips with no Meow-or-Purr listener label, and how often Meow or Purr is named."""
    if not ids:
        return {"clips": 0}
    pred, groups = names(ids, seen), [clips[i]["who"] for i in ids]
    hit = np.isin(pred, ["Meow", "Purr"])
    ci = t76.bootstrap(groups, hit, hit, lambda a, b: float(np.mean(a)), BOOT, SEED)[0] if len(set(groups)) > 1 else None
    return {"clips": len(ids), "uploaders": len(set(groups)), "named": dict(Counter(pred.tolist())),
            "meow_or_purr_named": int(hit.sum()), "share": round(float(hit.mean()), 4), "share_ci95": ci,
            "generic_cat_over_threshold": cat_share(ids, seen, pred)}


def analyse(manifest, seen, fetched):
    clips, arms = manifest["clips"], manifest["arms"]
    drawn = arms["primary"]
    ids = [i for i in drawn if i in seen]
    lost = len(drawn) - len(ids)
    if lost > .1 * len(drawn):
        return {"verdict": f"blocked: {lost} of {len(drawn)} primary clips unavailable, failed the CRC or did not decode"}
    human, groups, pred = [clips[i]["kind"] for i in ids], [clips[i]["who"] for i in ids], names(ids, seen)

    def part(keep, p=pred):
        keep = np.asarray(keep, bool)
        if not keep.any():
            return {"clips": 0}
        return summary(np.asarray(human)[keep], p[keep], np.asarray(groups)[keep])

    primary = summary(human, pred, groups)
    lowest = {}
    for n, g in enumerate(groups):  # ids are sorted, so this keeps each uploader's lowest-numbered drawn clip
        lowest.setdefault(g, n)
    top = Counter(groups).most_common(1)[0][0]
    robust = {f"threshold_{t}": part(np.ones(len(ids)), names(ids, seen, t)) for t in (.05, .2)}
    robust["window_vote"] = part(np.ones(len(ids)), names(ids, seen, rule="vote"))
    robust["one_per_uploader"] = part(np.isin(np.arange(len(ids)), list(lowest.values())))
    robust["largest_uploader_left_out"] = part([g != top for g in groups])
    robust["covered_clips_only"] = part(pred != "none")
    robust["development_part"] = part([clips[i]["part"] == "dev" for i in ids])
    robust["evaluation_part"] = part([clips[i]["part"] == "eval" for i in ids])
    robust["predominant_label_only"] = part([clips[i]["pp"] for i in ids])
    robust["s11_uploaders_excluded"] = part([g not in manifest["s11_uploaders"] for g in groups])
    ties = 0
    for i in ids:
        s = np.asarray(seen[i])[:, :4]
        q = np.sort(s[s.max(1) > THR].mean(0)) if (s.max(1) > THR).any() else None
        ties += q is not None and q[-1] == q[-2]
    return {"plan_commit": "aadfb52", "primary": primary, "verdict": verdict(primary),
            "primary_clips_lost": lost, "primary_seconds": round(sum(fetched[i] for i in ids), 1),
            "primary_decided_by_a_tie": int(ties),
            "generic_cat_class_over_threshold": cat_share(ids, seen, pred), "robustness": robust,
            "descriptive": {a: described([i for i in arms[a] if i in seen], seen, clips)
                            for a in ("meow_and_purr", "hiss_only", "no_call_label")}}


def score(private, out):
    private, out = Path(private), Path(out)
    load_json = lambda n: json.loads((private / n).read_text())  # noqa: E731
    result = json.loads(out.read_text()) | analyse(checked_manifest(private), load_json("scores.json"),
                                                   load_json("fetched.json"))
    out.write_text(json.dumps(result, indent=1) + "\n")
    return {k: result[k] for k in ("primary", "verdict") if k in result}


# --- exploratory, chosen after the score was seen ---

def flip_ties(s):
    """#76's mean rule, except that an exact tie goes to the later tied class in ORDER."""
    q = np.asarray(s)[:, :4]
    q = q[q.max(1) > THR]
    if not len(q):
        return "none"
    m = q.mean(0)
    return t76.ORDER[np.flatnonzero(m == m.max())[-1]]


def explore(fsd, private, out):
    """Ties decided the other way; and, for clips with no Meow-or-Purr listener label, whether their own text
    (title, description, tags) names a call with #76's word patterns: a missing label or a tagger error."""
    private, out = Path(private), Path(out)
    manifest = checked_manifest(private)
    seen = json.loads((private / "scores.json").read_text())
    clips, arms = manifest["clips"], manifest["arms"]
    ids = [i for i in arms["primary"] if i in seen]
    flipped = summary([clips[i]["kind"] for i in ids], np.array([flip_ties(seen[i]) for i in ids]),
                      [clips[i]["who"] for i in ids])
    text = {}
    for part in ("dev", "eval"):
        info = json.loads((Path(fsd) / f"FSD50K.metadata/{part}_clips_info_FSD50K.json").read_text())
        text |= {i: " ".join([info[i]["title"], info[i]["description"], *info[i]["tags"]]) for i in clips if i in info}
    words = {}
    for a in ("hiss_only", "no_call_label"):
        a_ids = [i for i in arms[a] if i in seen]
        named = np.isin(names(a_ids, seen), ["Meow", "Purr"])
        said = np.array([bool(t76.categories(text[i]) & {"Meow", "Purr"}) for i in a_ids])
        words[a] = {"clips": len(a_ids), "text_names_meow_or_purr": int(said.sum()),
                    "yamnet_meow_or_purr_and_text_too": int((named & said).sum()),
                    "yamnet_meow_or_purr_text_not": int((named & ~said).sum()),
                    "yamnet_other_and_text_names_meow_or_purr": int((~named & said).sum()),
                    "development_part": sum(clips[i]["part"] == "dev" for i in a_ids)}
    result = json.loads(out.read_text())
    result["exploratory"] = {
        "note": "Chosen after the score was seen; cannot change the verdict.",
        "ties_go_to_the_later_class": {k: flipped[k] for k in ("kappa", "kappa_ci95", "accuracy", "recall")},
        "call_words_in_clip_text": words}
    out.write_text(json.dumps(result, indent=1) + "\n")
    return result["exploratory"]


# --- after the independent check: clip length alone as a rival namer; no audio ---

def central_directory(url):
    """A ZIP's central directory and end records alone, by two HTTP range reads, so no file data is fetched."""
    end = patiently(lambda: tail(url, 1 << 16))
    at = end.rindex(b"PK\5\6")
    if end[at - 20:at - 16] == b"PK\6\7":  # ZIP64 end records sit between the directory and the classic one
        at = end.rindex(b"PK\6\6", 0, at - 20)
        size = struct.unpack_from("<Q", end, at + 40)[0]
    else:
        size = struct.unpack_from("<I", end, at + 12)[0]
    if size > 1 << 26:
        raise ValueError("Central directory larger than expected")
    b = patiently(lambda: tail(url, size + len(end) - at))
    if b[:4] != b"PK\1\2":
        raise ValueError("Range did not start at the central directory")
    return b


def length(private, out):
    """The checker's rival: name Purr when a primary clip is longer than the pooled median, else Meow. Also the
    length thirds. Seconds = (bytes - 44) / 88,200: FSD50K clips are 16-bit 44.1 kHz mono WAV with a 44-byte header."""
    private, out = Path(private), Path(out)
    manifest = checked_manifest(private)
    clips, ids = manifest["clips"], manifest["arms"]["primary"]
    directory = {part: central_directory(OFFICIAL.format(part)) for part in ("dev", "eval")}
    size = {part: listed_crcs(b, 24) for part, b in directory.items()}
    secs = np.array([(size[clips[i]["part"]][i] - 44) / 88200 for i in ids])
    human, groups = np.array([clips[i]["kind"] for i in ids]), np.array([clips[i]["who"] for i in ids])
    rule = np.where(secs > np.median(secs), "Purr", "Meow")
    cuts = np.quantile(secs, [1 / 3, 2 / 3])
    third = np.digitize(secs, cuts)
    keys = ("kappa", "kappa_ci95", "accuracy", "recall", "support")
    result = json.loads(out.read_text())
    result["after_independent_check"] = {
        "note": "Added after the independent check of 2026-12-23; exploratory; cannot change the verdict. "
                "No audio fetched. robustness.with_nc_and_sampling_plus and the matching eligibility and fetch "
                "entries are historical and on hold: that arm was disabled in 22d2b3f.",
        "central_directory_sha256": {p: sha256(b).hexdigest() for p, b in directory.items()},
        "primary_seconds_from_sizes": round(float(secs.sum()), 1),
        "median_seconds": {"pooled": round(float(np.median(secs)), 2),
                           **{c: round(float(np.median(secs[human == c])), 2) for c in ("Meow", "Purr")}},
        "length_rule": {k: v for k, v in summary(human, rule, groups).items() if k in keys},
        "third_cuts_seconds": [round(float(c), 2) for c in cuts],
        "thirds": [{"clips": int((third == t).sum()), "uploaders": len(set(groups[third == t])),
                    "support": {c: int(((third == t) & (human == c)).sum()) for c in ("Meow", "Purr")},
                    "length_rule_kappa": None if np.isnan(k := t76.kappa(human[third == t], rule[third == t]))
                    else round(k, 4)} for t in range(3)]}
    out.write_text(json.dumps(result, indent=1) + "\n")
    return result["after_independent_check"]


if __name__ == "__main__":
    step = {"select": (select, 4), "fetch": (fetch, 2), "listen": (listen, 2), "score": (score, 2),
            "explore": (explore, 3), "length": (length, 2)}.get(
        sys.argv[1] if len(sys.argv) > 1 else "")
    if not step or len(sys.argv) != step[1] + 2:
        sys.exit(__doc__)
    print(json.dumps(step[0](*sys.argv[2:]), indent=1))
