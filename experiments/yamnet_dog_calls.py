"""Does YAMNet find and name dog barks and growls on FSD50K's independent recorders? (T-112)

    python -m experiments.yamnet_dog_calls fetch FSD_DIR PRIVATE_DIR OUT_JSON
    python -m experiments.yamnet_dog_calls listen YAMNET_DIR PRIVATE_DIR
    python -m experiments.yamnet_dog_calls score PRIVATE_DIR OUT_JSON

FSD_DIR holds the unpacked FSD50K.ground_truth and FSD50K.metadata, YAMNET_DIR yamnet.tflite. PRIVATE_DIR gets the clips
and everything tied to a single clip or uploader and never leaves the machine; OUT_JSON gets aggregates. `fetch` draws the
groups from labels alone, downloads them and reports sizes. `listen` runs the tagger and prints no score. `score` applies
the frozen rule. Needs macOS afconvert and experiments/yamnet_cat_labels_requirements.txt.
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
from pathlib import Path

import numpy as np

from experiments.yamnet_cat_labels import SR, Yamnet, decode, windows

SEED, DRAWS, CAP, UPLOADERS, BAR, MIN_GROWLERS = 20261223, 10000, 10, 300, .75, 20
THRESHOLDS = [.05, .1, .2, .3, .5]
ROWS = [70, 71, 72, 73, 74, 75]  # YAMNet: Bark, Yip, Howl, Bow-wow, Growling, Whimper (dog)
BARK, GROWL = [0, 1, 3], 4  # positions in ROWS
MIRROR = "https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/ccf1acaff12f3f4a4c10052dddafbb6d22152c9b/clips/"
OFFICIAL = "https://zenodo.org/records/4060432/files/FSD50K.{}_audio.zip?download=1"
LICENCES = {"http://creativecommons.org/publicdomain/zero/1.0/": "CC0 1.0", "http://creativecommons.org/licenses/by/3.0/": "CC BY 3.0",
            "http://creativecommons.org/licenses/by-nc/3.0/": "CC BY-NC 3.0",
            "http://creativecommons.org/licenses/sampling+/1.0/": "CC Sampling+ 1.0"}
RULES = {"bark": lambda x: {"Dog", "Bark"} <= x and "Growling" not in x,
         "growl": lambda x: {"Dog", "Growling"} <= x and "Bark" not in x,
         "other animal": lambda x: "Animal" in x and not x & {"Dog", "Growling"},
         "cat": lambda x: "Cat" in x and not x & {"Dog", "Growling"},
         "human voice": lambda x: "Human_voice" in x and "Animal" not in x,
         "no animal, no voice": lambda x: not x & {"Animal", "Human_voice"}}
ONE_EACH = {"other animal": UPLOADERS, "cat": None, "human voice": UPLOADERS, "no animal, no voice": UPLOADERS}
CALL_WORDS = {"howl": "howl", "whine": "whin|whimper", "other": "bark|growl|yelp|yip"}


# --- which clips ---

def call_in_title(title):
    """"howl" or "whine" if a word in the title starts that way and none names another call, else None."""
    found = {k for k, p in CALL_WORDS.items() if re.search(f"(?<![a-z])({p})", title.lower())}
    return found.pop() if len(found) == 1 and found != {"other"} else None


def group_of(clip):
    """Every group a clip belongs to, from its labels, licence and (only for howls and whines) title."""
    if clip["licence"] not in LICENCES:
        return []
    found = [g for g, rule in RULES.items() if rule(clip["labels"])]
    if "Dog" in clip["labels"] and not clip["labels"] & {"Bark", "Growling"} and call_in_title(clip["title"]):
        found.append(call_in_title(clip["title"]))
    return found


def draw(ids, who, per, uploaders=None, seed=SEED):
    """At most `per` random clips of each uploader, or of each of `uploaders` random uploaders."""
    rng, own = np.random.default_rng(seed), {}
    for i in sorted(ids, key=int):
        own.setdefault(who[i], []).append(i)
    names = sorted(own)
    if uploaders and len(names) > uploaders:
        names = [names[i] for i in rng.choice(len(names), uploaders, replace=False)]
    return sorted((own[n][i] for n in names for i in rng.choice(len(own[n]), min(per, len(own[n])), replace=False)), key=int)


def load_clips(fsd):
    clips = {}
    for part in ("dev", "eval"):
        info = json.loads((Path(fsd) / f"FSD50K.metadata/{part}_clips_info_FSD50K.json").read_text())
        with open(Path(fsd) / f"FSD50K.ground_truth/{part}.csv", newline="") as f:
            for r in csv.DictReader(f):
                m = info[r["fname"]]
                clips[r["fname"]] = {"labels": set(r["labels"].split(",")), "who": m["uploader"], "title": m["title"],
                                     "licence": m["license"], "part": part}
    return clips


# --- sound ---

def tail(url, n=1 << 23):
    """The last n bytes of a file over HTTP."""
    with urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes=-{n}"}), timeout=120) as r:
        assert r.status == 206, "server ignored the range"
        return r.read()


def listed_crcs(b):
    """File stem to CRC-32 from the end of the last part of a split ZIP, which zipfile will not open (from PR #110)."""
    out, at = {}, b.index(b"PK\1\2")
    while b[at:at + 4] == b"PK\1\2":
        crc, (name, extra, note) = struct.unpack_from("<I", b, at + 16)[0], struct.unpack_from("<HHH", b, at + 28)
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


def fetch(fsd, private, out):
    """Draw the groups, download each clip and keep it only if it matches the official archive."""
    private = Path(private)
    (private / "clips").mkdir(parents=True, exist_ok=True)
    clips = load_clips(fsd)
    who = {i: c["who"] for i, c in clips.items()}
    pool = {g: [] for g in [*RULES, "howl", "whine"]}
    for i, c in clips.items():
        for g in group_of(c):
            pool[g].append(i)
    drawn = {g: draw(ids, who, 1, ONE_EACH[g]) if g in ONE_EACH else draw(ids, who, CAP) for g, ids in pool.items()}
    crcs = {}
    for part in ("dev", "eval"):
        crcs[part] = listed_crcs(patiently(lambda: tail(OFFICIAL.format(part))))
        assert set(crcs[part]) == {i for i, c in clips.items() if c["part"] == part}, "archive and ground truth differ"

    def get(i):
        """Seconds of sound, or None if the bytes differ from the official archive."""
        path, part = private / "clips" / f"{i}.wav", clips[i]["part"]
        if not path.exists():
            data = patiently(lambda: urllib.request.urlopen(f"{MIRROR}{part}/{i}.wav", timeout=120).read())
            if zlib.crc32(data) != crcs[part][i]:
                return None
            path.write_bytes(data)
        assert zlib.crc32(path.read_bytes()) == crcs[part][i], "stored clip damaged"
        with wave.open(str(path)) as w:
            return w.getnframes() / w.getframerate()

    ids = sorted({i for v in drawn.values() for i in v}, key=int)
    with ThreadPoolExecutor(4) as workers:
        seconds = dict(zip(ids, workers.map(get, ids)))
    good = {i for i in ids if seconds[i] is not None}
    (private / "manifest.json").write_text(json.dumps(
        {"groups": {g: [i for i in v if i in good] for g, v in drawn.items()},
         "clips": {i: {"who": who[i], "part": clips[i]["part"]} for i in sorted(good, key=int)},
         "largest": {g: Counter(who[i] for i in sorted(pool[g], key=int)).most_common(1)[0][0] for g in ("bark", "growl")}}))

    def about(v):
        return {"clips": len(v), "uploaders": len({who[i] for i in v}), "minutes": round(sum(seconds[i] for i in v) / 60, 1),
                "licences": dict(sorted(Counter(LICENCES[clips[i]["licence"]] for i in v).items())),
                "development_clips": sum(clips[i]["part"] == "dev" for i in v), "under_2_s": sum(seconds[i] < 2 for i in v)}

    result = {"seed": SEED, "inputs": {
        "clips_drawn": len(ids), "clips_matching_the_official_crc": len(good), "all": about(good),
        "groups": {g: {"clips_that_fit": len(pool[g]), "uploaders_that_fit": len({who[i] for i in pool[g]}),
                       **about([i for i in v if i in good])} for g, v in drawn.items()},
        "uploaders_with_barks_and_growls": len({who[i] for i in drawn["bark"]} & {who[i] for i in drawn["growl"]})}}
    Path(out).write_text(json.dumps(result, indent=1) + "\n")
    return result


def centroid(x):
    """Spectral centroid in Hz of the loudest window (32 ms Hann frames, magnitudes summed); nan for silence."""
    w = windows(x).astype(float)
    w = w[(w ** 2).mean(1).argmax()]
    m = np.abs(np.fft.rfft(w[:len(w) // 512 * 512].reshape(-1, 512) * np.hanning(512))).sum(0)
    return float(m @ np.fft.rfftfreq(512, 1 / SR) / m.sum()) if m.sum() else float("nan")


def listen(yamnet, private):
    """Window scores, length and centroid of every clip, kept private. Prints counts only."""
    private, net = Path(private), Yamnet(yamnet)
    seen, failed = {}, 0
    for i in json.loads((private / "manifest.json").read_text())["clips"]:
        try:
            x = decode(private / "clips" / f"{i}.wav", private)
        except (subprocess.CalledProcessError, ValueError):
            failed += 1
            continue
        seen[i] = {"scores": net(x, ROWS).astype(float).tolist(), "seconds": len(x) / SR, "centroid": centroid(x)}
    (private / "scores.json").write_text(json.dumps(seen))
    return {"clips": len(seen), "not_decoded": failed}


# --- statistics; the uploader is the unit ---

def table(values, kinds, who):
    """Uploaders x (bark, growl): the mean value over an uploader's clips of that kind, nan where there are none."""
    names, cells = sorted(set(who)), {}
    for v, k, w in zip(values, kinds, who):
        cells.setdefault((w, k), []).append(v)
    return np.array([[np.mean(cells.get((n, k), [np.nan])) for k in ("bark", "growl")] for n in names]).reshape(-1, 2)


def weights(n, draws=DRAWS, seed=SEED):
    """Row 0 takes each uploader once; every other row is one bootstrap draw of n uploaders."""
    return np.vstack([np.ones(n), np.random.default_rng(seed).multinomial(n, np.full(n, 1 / n), size=draws)])


def averages(t, w):
    """Mean of each column of t over its uploaders, for each row of w."""
    seen = ~np.isnan(t)
    with np.errstate(invalid="ignore"):
        return (w @ np.where(seen, t, 0)) / (w @ seen)


def area(t, w):
    """Chance that a growl uploader's value is above a bark uploader's, ties half, for each row of w."""
    b, g = ~np.isnan(t[:, 0]), ~np.isnan(t[:, 1])
    bark, growl = t[b, 0], t[g, 1][:, None]
    above = (growl > bark) + .5 * (growl == bark)
    with np.errstate(invalid="ignore"):
        return ((w[:, g] @ above) * w[:, b]).sum(1) / (w[:, g].sum(1) * w[:, b].sum(1))


def summary(x):
    """Estimate (row 0) and 95% percentile interval over the draws in which it is defined."""
    ok = x[1:][~np.isnan(x[1:])]
    return {"estimate": round(float(x[0]), 4) if not np.isnan(x[0]) else None,
            "ci95": [round(float(v), 4) for v in np.quantile(ok, [.025, .975])] if len(ok) else None}


def named(scores):
    """"growl" where the growl score is above the bark score, else "bark"."""
    scores = np.asarray(scores)
    return np.where(scores[:, GROWL] > scores[:, BARK].max(1), "growl", "bark")


def naming(scores, kinds, who, draws=DRAWS):
    """Balanced accuracy with the two recalls behind it."""
    if len(set(kinds)) < 2:
        return {"clips": len(kinds), "note": "one kind only"}
    t = table(named(scores) == np.asarray(kinds), kinds, who)
    a = averages(t, weights(len(t), draws))
    have = (~np.isnan(t)).sum(0)
    return {"clips": len(kinds), "bark_uploaders": int(have[0]), "growl_uploaders": int(have[1]),
            "balanced_accuracy": summary(a.mean(1)), "barks_named_right": summary(a[:, 0]), "growls_named_right": summary(a[:, 1])}


def verdict(growlers, ci):
    if growlers < MIN_GROWLERS:
        return f"stopped: {growlers} growl uploaders with usable sound"
    return "supported within scope" if ci[0] > BAR else "contradicted" if ci[1] < BAR else "inconclusive"


def runs(flags):
    """Unbroken runs of flagged windows: one run is one alarm."""
    f = np.r_[False, np.asarray(flags, bool)]
    return int((f[1:] & ~f[:-1]).sum())


def alarms(clips, draws=DRAWS):
    """Any dog-call score over clips of different uploaders: clips flagged, alarms per minute, windows flagged."""
    call = [np.max(c["scores"], 1) for c in clips]
    w = weights(len(clips), draws)
    minutes, n = w @ [c["seconds"] / 60 for c in clips], w @ [len(c) for c in call]
    return {"clips": len(clips), "minutes": round(float(minutes[0]), 1), "windows": int(n[0]), "at": {
        str(t): {"clips_flagged": summary(w @ [float(c.max() >= t) for c in call] / len(clips)),
                 "alarms": sum(runs(c >= t) for c in call),
                 "alarms_per_minute": summary(w @ [runs(c >= t) for c in call] / minutes),
                 "windows_flagged": summary(w @ [int((c >= t).sum()) for c in call] / n)} for t in THRESHOLDS}}


def analyse(manifest, seen, draws=DRAWS):
    groups = {g: [i for i in v if i in seen] for g, v in manifest["groups"].items()}
    clips, who = manifest["clips"], lambda ids: np.array([manifest["clips"][i]["who"] for i in ids])
    ids = groups["bark"] + groups["growl"]
    kinds, names = np.array(["bark"] * len(groups["bark"]) + ["growl"] * len(groups["growl"])), who(ids)
    top = np.array([np.max(seen[i]["scores"], 0) for i in ids])
    bark, growl, call = top[:, BARK].max(1), top[:, GROWL], top.max(1)

    def part(keep):
        keep = np.asarray(keep, bool)
        return naming(top[keep], kinds[keep], names[keep], draws)

    primary = part(np.ones(len(ids)))
    result = {"primary": primary, "verdict": verdict(primary["growl_uploaders"], primary["balanced_accuracy"]["ci95"])}
    if primary["growl_uploaders"] < MIN_GROWLERS:
        return {"verdict": result["verdict"]}
    w = weights(len(set(names)), draws)
    bright = np.array([seen[i]["centroid"] for i in ids])
    heard = ~np.isnan(bright)
    wh = weights(len(set(names[heard])), draws)
    tagger, simple = (area(table(v[heard], kinds[heard], names[heard]), wh) for v in (growl - bark, -bright))
    result["1_simple_baseline"] = {"silent_clips_left_out": int((~heard).sum()), "area_tagger": summary(tagger),
                                   "area_low_centroid": summary(simple), "difference": summary(tagger - simple)}

    def found(v):
        a = averages(table(v, kinds, names), w)
        return {"bark": summary(a[:, 0]), "growl": summary(a[:, 1])}

    result["2_clips_with_a_call_found"] = {str(t): found(call >= t) for t in THRESHOLDS}
    result["3_false_alarms"] = {g: alarms([seen[i] for i in groups[g]], draws) for g in ONE_EACH}
    sure = np.maximum(bark, growl) >= .1
    result["4_named_only_from_0.1"] = {"share_named": found(sure), **part(sure)}
    seconds = np.array([seen[i]["seconds"] for i in ids])
    result["5_clip_length"] = {"under_2_s": part(seconds < 2), "from_2_s": part(seconds >= 2)}
    split = np.array([clips[i]["part"] for i in ids])
    result["6_split"] = {"development": part(split == "dev"), "evaluation": part(split == "eval")}
    result["7_howls_and_whines"] = {}
    for g, row in (("howl", 2), ("whine", 5)):
        s = np.array([np.max(seen[i]["scores"], 0) for i in groups[g]])
        wins = s[:, row] > np.delete(s, row, 1).max(1)
        own = table(wins, ["bark"] * len(wins), who(groups[g]))[:, 0]
        result["7_howls_and_whines"][g] = {"clips": len(wins), "uploaders": len(own), "clips_won": int(wins.sum()),
                                           "uploader_average": round(float(own.mean()), 4),
                                           "clips_with_a_call_at_0.05": int((s.max(1) >= .05).sum())}
    result["8_without_largest_uploader"] = part([manifest["largest"][k] != n for k, n in zip(kinds, names)])
    result["ties_named_bark"] = {k: {"clips": int((kinds == k).sum()), "equal_scores": int(((bark == growl) & (kinds == k)).sum()),
                                     "both_scores_zero": int(((bark == 0) & (growl == 0) & (kinds == k)).sum())}
                                 for k in ("bark", "growl")}
    # Added after the score: only the evaluation part is labelled exhaustively, so an unlabelled dog is unlikely there.
    result["exploratory_false_alarms_in_evaluation_clips"] = {
        g: alarms([seen[i] for i in groups[g] if clips[i]["part"] == "eval"], draws) for g in ONE_EACH}
    return result


def score(private, out):
    private, out = Path(private), Path(out)
    seen = json.loads((private / "scores.json").read_text())
    result = json.loads(out.read_text()) | analyse(json.loads((private / "manifest.json").read_text()), seen)
    out.write_text(json.dumps(result, indent=1) + "\n")
    return result


if __name__ == "__main__":
    step = {"fetch": (fetch, 3), "listen": (listen, 2), "score": (score, 2)}.get(sys.argv[1] if len(sys.argv) > 1 else "")
    if not step or len(sys.argv) != step[1] + 2:
        sys.exit(__doc__)
    print(json.dumps(step[0](*sys.argv[2:]), indent=1))
