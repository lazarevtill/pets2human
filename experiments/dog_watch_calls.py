"""In home videos, do dogs call more while they are marked as watching a person?

    python -m experiments.dog_watch_calls tracks TRAIN_ZIP VAL_ZIP PRIVATE_DIR
    python -m experiments.dog_watch_calls licences PRIVATE_DIR OUT_JSON
    python -m experiments.dog_watch_calls fetch PRIVATE_DIR
    python -m experiments.dog_watch_calls threshold FSD_DIR YAMNET_DIR PRIVATE_DIR OUT_JSON
    python -m experiments.dog_watch_calls listen YAMNET_DIR PRIVATE_DIR
    python -m experiments.dog_watch_calls count PRIVATE_DIR OUT_JSON
    python -m experiments.dog_watch_calls score PRIVATE_DIR OUT_JSON
    python -m experiments.dog_watch_calls uploaders PRIVATE_DIR OUT_JSON   # exploratory; needs the private admission record

TRAIN_ZIP and VAL_ZIP are the VidOR annotation archives, FSD_DIR holds the unpacked FSD50K ground truth, YAMNET_DIR
yamnet.tflite. PRIVATE_DIR gets everything tied to single videos and never leaves the machine; OUT_JSON gets aggregates.
`licences` asks Flickr's public oEmbed service for the licence of each video; every later step uses only videos with a
Creative Commons licence there. `threshold` keeps what is already in OUT_JSON. `count` applies the go-or-stop rule and simulates power without relating any call to any watching spell; only `score`
does that. Needs macOS afconvert and experiments/yamnet_cat_labels_requirements.txt.
"""
import csv
import io
import json
import struct
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
import zipfile
import zlib
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from statistics import NormalDist

import numpy as np

from experiments.yamnet_cat_labels import HOP, SR, WIN, Yamnet, decode, windows

SEED, DRAWS = 20261223, 10000
PEOPLE = {"adult", "child", "baby"}
MIN_SECONDS, MIN_VIDEOS = 2, 15
ROWS = [0, 70, 71, 72, 73, 74, 75]  # YAMNet: Speech, then Bark, Yip, Howl, Bow-wow, Growling, Whimper (dog)
THRESHOLDS = [.05, .1, .2, .3, .5]
SPEECH = .5
SAME_UPLOAD = 2_000_000
VIDOR = "https://huggingface.co/datasets/shangxd/vidor/resolve/ada7e5ceebdeccea3840c98a41e67bf74804b77e/"
MIRROR = "https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/ccf1acaff12f3f4a4c10052dddafbb6d22152c9b/clips/eval/"
OFFICIAL = "https://zenodo.org/records/4060432/files/FSD50K.eval_audio.zip?download=1"


# --- annotations ---------------------------------------------------------------------------------------------------

def track(d):
    """Per-frame usable time, watching and dog box area of a one-dog video with a person, else None."""
    kind = {o["tid"]: o["category"] for o in d["subject/objects"]}
    dogs = [t for t, c in kind.items() if c == "dog"]
    if len(dogs) != 1 or not PEOPLE & set(kind.values()):
        return None
    n = d["frame_count"]
    dog, person, watch, area = np.zeros(n, bool), np.zeros(n, bool), np.zeros(n, bool), np.zeros(n)
    for f, boxes in enumerate(d["trajectories"][:n]):
        for b in boxes:
            if b["tid"] == dogs[0]:
                x = b["bbox"]
                dog[f] = True
                area[f] = (x["xmax"] - x["xmin"]) * (x["ymax"] - x["ymin"]) / (d["width"] * d["height"])
            elif kind[b["tid"]] in PEOPLE:
                person[f] = True
    for r in d["relation_instances"]:  # end_fid is exclusive
        if r["predicate"] == "watch" and r["subject_tid"] == dogs[0] and kind[r["object_tid"]] in PEOPLE:
            watch[r["begin_fid"]:r["end_fid"]] = True
    return {"fps": d["fps"], "usable": dog & person, "watch": watch & dog & person, "area": area}


def eligible(t):
    inside, usable = t["watch"].sum() / t["fps"], t["usable"].sum() / t["fps"]
    return bool(inside >= MIN_SECONDS and usable - inside >= MIN_SECONDS)


def seconds(mask, fps, start):
    """Seconds of a frame mask inside each 0.975 s window starting at `start`."""
    total = np.concatenate([[0], np.cumsum(mask)]) / fps
    at = lambda t: np.interp(np.asarray(t) * fps, np.arange(len(total)), total)
    return at(np.asarray(start) + WIN / SR) - at(start)


def onsets(t):
    """Seconds at which a watching spell begins while dog and person were already in view."""
    return (np.flatnonzero(t["watch"][1:] & ~t["watch"][:-1] & t["usable"][:-1]) + 1) / t["fps"]


def label_windows(t, n):
    """For n audio windows: does it count, is it inside, and the mean dog box area over its usable frames."""
    start = np.arange(n) * HOP / SR
    use, watch = seconds(t["usable"], t["fps"], start), seconds(t["watch"], t["fps"], start)
    counts = use >= WIN / SR / 2 - 1e-9
    area = seconds(t["area"] * t["usable"], t["fps"], start) / np.maximum(use, 1e-9)
    return counts, counts & (watch >= use / 2 - 1e-9), area


# --- statistics ----------------------------------------------------------------------------------------------------

def rotated(inside):
    """All rotations of a watching track, one per row; row 0 is the track itself."""
    n = len(inside)
    return np.asarray(inside, float)[(np.arange(n) - np.arange(n)[:, None]) % n]


def differences(values, turns, strata=None):
    """Mean inside minus mean outside for each row of `turns`, pooled over strata holding both kinds of window."""
    values, strata = np.asarray(values, float), np.zeros(turns.shape[1], int) if strata is None else np.asarray(strata)
    top = weight = 0
    for s in np.unique(strata):
        m, v = turns[:, strata == s], values[strata == s]
        n_in = m.sum(1)
        n_out = len(v) - n_in
        w = n_in * n_out / len(v)
        a, b = m @ v / np.maximum(n_in, 1), (v.sum() - m @ v) / np.maximum(n_out, 1)
        top, weight = top + w * (a - b), weight + w
    with np.errstate(invalid="ignore"):
        return np.where(weight > 0, top / np.where(weight > 0, weight, 1), np.nan)


def bootstrap(x, draws=DRAWS, seed=SEED):
    """95% percentile interval of the mean of x over resampled videos."""
    x = np.asarray(x, float)
    means = x[np.random.default_rng(seed).integers(len(x), size=(draws, len(x)))].mean(1)
    return [float(v) for v in np.quantile(means, [.025, .975])]


def contrast(tables, draws=DRAWS, seed=SEED):
    """D, its interval and the rotation p, from one `differences` vector per video."""
    tables = [t for t in tables if not np.isnan(t[0])]
    if len(tables) < 2:
        return {"videos": len(tables)}
    seen = np.array([t[0] for t in tables])
    rng = np.random.default_rng(seed)
    turned = np.nanmean(np.array([t[rng.integers(len(t), size=draws)] for t in tables]), axis=0)
    d = seen.mean()
    return {"videos": len(tables), "D": float(d), "ci95": bootstrap(seen, draws, seed),
            "p": float((1 + (np.abs(turned) >= abs(d) - 1e-12).sum()) / (draws + 1))}


def verdict(r, m):
    """The plan's table, read from the top."""
    if r["ci95"][0] > 0 and r["p"] <= .05:
        return "supported within scope"
    return "contradicted: no increase of that size" if r["ci95"][1] < .4 * m else "inconclusive"


def terciles(x):
    return np.argsort(np.argsort(x, kind="stable"), kind="stable") * 3 // len(x)


def neighbour_correlation(calls):
    """Lag-1 correlation of call windows within videos, pooled."""
    c = [np.asarray(x, float) - np.mean(x) for x in calls]
    return float(sum(x[1:] @ x[:-1] for x in c) / sum(x @ x for x in c))


@lru_cache(maxsize=None)
def chain(n, rho):
    """Matrix that turns n independent normals into a first-order chain with unit variance and correlation rho."""
    lag = np.arange(n)[:, None] - np.arange(n)
    m = np.where(lag >= 0, float(rho) ** np.maximum(lag, 0), 0) * (1 - rho ** 2) ** .5
    m[:, 0] = float(rho) ** np.arange(n)
    return m


def simulate_calls(inside, share, ratio, rho, rng):
    """A clustered call sequence with at least one call, `ratio` times as frequent inside as outside."""
    inside = np.asarray(inside, bool)
    base = share / (1 + (ratio - 1) * inside.mean())
    cut = np.array([NormalDist().inv_cdf(float(np.clip(r, 1e-6, .999))) for r in (base, base * ratio)])[inside.astype(int)]
    while True:  # 16 candidates at a time; the first one with a call is kept
        calls = chain(len(inside), rho) @ rng.standard_normal((len(inside), 16)) < cut[:, None]
        if calls.any():
            return calls[:, calls.any(0).argmax()]


def power(insides, shares, lag1, m, ratios=(1, 1.5, 2), sims=400, draws=1000, seed=SEED):
    """Share of simulated data sets that reach each verdict, with the clustering seen in the real calls."""
    rng, turns = np.random.default_rng(seed), [rotated(w) for w in insides]
    fit = {rho: neighbour_correlation([simulate_calls(w, s, 1, rho, rng) for _ in range(20) for w, s in zip(insides, shares)])
           for rho in (0, .3, .5, .7, .8, .9, .95, .98)}
    rho = min(fit, key=lambda r: abs(fit[r] - lag1))
    out = {"latent_correlation": rho, "simulated_lag1": round(fit[rho], 3)}
    for ratio in ratios:
        seen = [verdict(contrast([differences(simulate_calls(w, s, ratio, rho, rng), t)
                                  for w, s, t in zip(insides, shares, turns)], draws, int(rng.integers(2 ** 31))), m)
                for _ in range(sims)]
        out[f"rate_ratio_{ratio}"] = {v: seen.count(v) / sims for v in sorted(set(seen))}
    return out


# --- files ---------------------------------------------------------------------------------------------------------

class Remote(io.RawIOBase):
    """A seekable read-only file over HTTP range requests."""

    def __init__(self, url):
        self.url, self.at = url, 0
        self.size = int(self.get(0, 0).headers["Content-Range"].split("/")[1])

    def get(self, a, b):
        r = urllib.request.urlopen(urllib.request.Request(self.url, headers={"Range": f"bytes={a}-{b}"}), timeout=120)
        assert r.status == 206, "server ignored the range"
        return r

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.at

    def seek(self, offset, whence=0):
        self.at = offset + (0, self.at, self.size)[whence]
        return self.at

    def readinto(self, buffer):
        end = min(self.at + len(buffer), self.size)
        if end <= self.at:
            return 0
        data = self.get(self.at, end - 1).read()
        buffer[:len(data)] = data
        self.at += len(data)
        return len(data)


def remote_zip(url):
    return zipfile.ZipFile(io.BufferedReader(Remote(url), 1 << 22))


def listed_crcs(url, tail=1 << 22):
    """File stem to CRC-32 from the central directory in the last part of a split ZIP, which zipfile will not open."""
    part = Remote(url)
    part.seek(-tail, 2)
    b, out = part.read(tail), {}
    at = b.index(b"PK\1\2")
    while b[at:at + 4] == b"PK\1\2":
        crc, (name, extra, note) = struct.unpack_from("<I", b, at + 16)[0], struct.unpack_from("<HHH", b, at + 28)
        path = b[at + 46:at + 46 + name].decode()
        if path.endswith(".wav"):
            out[Path(path).stem] = crc
        at += 46 + name + extra + note
    return out


def boxes(b, path):
    """Payloads of the MP4 boxes at `path`."""
    at = 0
    while at + 8 <= len(b):
        size, kind = struct.unpack(">I4s", b[at:at + 8])
        head = 8
        if size == 1:
            size, head = struct.unpack(">Q", b[at + 8:at + 16])[0], 16
        size = size or len(b) - at
        if size < head:
            return
        if kind == path[0]:
            if len(path) == 1:
                yield b[at + head:at + size]
            else:
                yield from boxes(b[at + head:at + size], path[1:])
        at += size


def start_delays(b):
    """Seconds of empty edit before the first sample of each MP4 track, by handler (vide, soun)."""
    out = {}
    for moov in boxes(b, [b"moov"]):
        scale = next(boxes(moov, [b"mvhd"]))
        scale = struct.unpack(">I", scale[20:24] if scale[0] else scale[12:16])[0]
        for trak in boxes(moov, [b"trak"]):
            kind, delay = next(boxes(trak, [b"mdia", b"hdlr"]))[8:12].decode("latin1"), 0
            for e in boxes(trak, [b"edts", b"elst"]):
                step, form = (20, ">Qq") if e[0] else (12, ">Ii")
                for i in range(struct.unpack(">I", e[4:8])[0]):
                    length, media = struct.unpack_from(form, e, 8 + i * step)
                    if media != -1:
                        break
                    delay += length / scale
            out[kind] = delay
    return out


def flv_sound(b):
    """MP3 stream of an FLV file and the first time stamp of each track; some VidOR files named .mp4 are FLV."""
    at, sound, first = int.from_bytes(b[5:9], "big") + 4, [], {}
    while at + 11 < len(b):
        size, stamp = int.from_bytes(b[at + 1:at + 4], "big"), int.from_bytes(b[at + 4:at + 7], "big") + (b[at + 7] << 24)
        if size and b[at] in (8, 9):
            first.setdefault({8: "soun", 9: "vide"}[b[at]], stamp / 1000)
        if size and b[at] == 8:
            assert b[at + 11] >> 4 == 2, "FLV sound is not MP3"
            sound.append(b[at + 12:at + 11 + size])
        at += 11 + size + 4
    return b"".join(sound), first


def make_tracks(train, val, private):
    kept, one_dog, with_person = [], 0, 0
    for archive in (train, val):
        with zipfile.ZipFile(archive) as z:
            for name in sorted(z.namelist()):
                raw = z.read(name) if name.endswith(".json") and "__MACOSX" not in name else b""
                if b'"dog"' not in raw:
                    continue
                d = json.loads(raw)
                one_dog += sum(o["category"] == "dog" for o in d["subject/objects"]) == 1
                t = track(d)
                with_person += t is not None
                if t and eligible(t):
                    kept.append({"id": d["video_id"], "path": d["video_path"], **{k: np.asarray(v).tolist() for k, v in t.items()}})
    Path(private).mkdir(parents=True, exist_ok=True)
    (Path(private) / "tracks.json").write_text(json.dumps(kept))
    return {"one_dog_videos": one_dog, "with_a_person": with_person, "eligible": len(kept),
            "minutes_inside": round(sum(sum(t["watch"]) / t["fps"] for t in kept) / 60, 1),
            "minutes_outside": round(sum((sum(t["usable"]) - sum(t["watch"])) / t["fps"] for t in kept) / 60, 1)}


def short_link(photo):
    """Flickr's short link for a numeric ID; VidOR keeps the Flickr IDs of its videos."""
    digits, n, out = "123456789abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ", int(photo), ""
    while n:
        n, r = divmod(n, 58)
        out = digits[r] + out
    return "https://flic.kr/p/" + out


def public_licence(photo):
    """What Flickr states publicly, without a login: a licence name, "none shown" or "not found"."""
    url = "https://www.flickr.com/services/oembed/?format=json&url=" + urllib.parse.quote(short_link(photo), safe="")
    for wait in (5, 10, 20, None):
        try:
            return json.load(urllib.request.urlopen(url, timeout=60)).get("license") or "none shown"
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return "not found"
            if wait is None:
                raise
            time.sleep(wait)


def licences(private, out):
    """Write each video's public licence to PRIVATE_DIR and the counts to OUT_JSON."""
    private, out = Path(private), Path(out)
    path = private / "licences.json"
    found = json.loads(path.read_text()) if path.exists() else {}
    for t in json.loads((private / "tracks.json").read_text()):
        if t["id"] not in found:
            found[t["id"]] = public_licence(t["id"])
            path.write_text(json.dumps(found))
            time.sleep(.5)
    result = json.loads(out.read_text()) if out.exists() else {}
    result["licences"] = dict(sorted(Counter(found.values()).items()))
    out.write_text(json.dumps(result, indent=1) + "\n")
    return result


ACCEPTED = {f"CC BY{x} 2.0" for x in ("", "-SA", "-NC", "-NC-SA", "-ND", "-NC-ND")}


def load_tracks(private):
    """Only videos with one of the accepted Creative Commons licences; fails if licences were not checked."""
    licence = json.loads((Path(private) / "licences.json").read_text())
    return [{**t, **{k: np.array(t[k]) for k in ("usable", "watch", "area")}, "licence": licence[t["id"]]}
            for t in json.loads((Path(private) / "tracks.json").read_text()) if licence[t["id"]] in ACCEPTED]


def fetch(private):
    """Sound of each eligible video as 16 kHz mono WAV. zipfile checks every CRC; the video is deleted at once."""
    private = Path(private)
    (private / "video").mkdir(exist_ok=True)
    (private / "sound").mkdir(exist_ok=True)
    log = private / "fetch.json"
    done = {k: v for k, v in json.loads(log.read_text()).items() if v["decoded"]} if log.exists() else {}
    wanted = {t["path"]: t["id"] for t in load_tracks(private) if t["id"] not in done}
    for part in ["validation-video.zip"] + [f"training-video-part{i}.zip" for i in range(1, 9)]:
        if not wanted:
            break
        z = remote_zip(VIDOR + part)
        for name in z.namelist():
            key = "/".join(name.split("/")[-2:])
            if key not in wanted or "__MACOSX" in name:
                continue
            vid = wanted.pop(key)
            raw = z.read(name)
            flv = raw[:3] == b"FLV"
            sound, delays = flv_sound(raw) if flv else (raw, start_delays(raw))
            video = private / "video" / f"{vid}.{'mp3' if flv else 'mp4'}"
            video.write_bytes(sound)
            made = subprocess.run(["afconvert", "-f", "WAVE", "-d", f"LEI16@{SR}", "-c", "1", str(video),
                                   str(private / "sound" / f"{vid}.wav")], capture_output=True)
            done[vid] = {"bytes": len(raw), "decoded": made.returncode == 0, "flv": flv, "delays": delays}
            video.unlink()
            log.write_text(json.dumps(done))
    return {"fetched": len(done), "not_found": len(wanted), "megabytes": round(sum(d["bytes"] for d in done.values()) / 1e6),
            "flv_files": sum(d.get("flv", False) for d in done.values()),
            "no_sound_track": sum("soun" not in d["delays"] for d in done.values()),
            "sound_track_but_not_decoded": sum("soun" in d["delays"] and not d["decoded"] for d in done.values())}


def set_threshold(fsd, yamnet, private, out):
    """The plan's rule on 300 FSD50K evaluation clips without an animal label, with recall on Bark or Growling clips."""
    private = Path(private)
    (private / "fsd").mkdir(parents=True, exist_ok=True)
    with open(Path(fsd) / "eval.csv", newline="") as f:
        labels = {r["fname"]: set(r["labels"].split(",")) for r in csv.DictReader(f)}
    plain = sorted((k for k, v in labels.items() if "Animal" not in v), key=int)
    plain = [plain[i] for i in np.random.default_rng(SEED).choice(len(plain), 300, replace=False)]
    dogs = sorted((k for k, v in labels.items() if v & {"Bark", "Growling"}), key=int)
    crc = listed_crcs(OFFICIAL)
    assert set(crc) == set(labels), "official archive and ground truth list different clips"
    net, seen = Yamnet(yamnet), {}
    for name in plain + dogs:
        path = private / "fsd" / f"{name}.wav"
        if not path.exists():
            path.write_bytes(urllib.request.urlopen(f"{MIRROR}{name}.wav", timeout=120).read())
        assert zlib.crc32(path.read_bytes()) == crc[name], "mirror clip differs from the official archive"
        seen[name] = net(decode(path, private), ROWS[1:]).max(1)
    windows_plain = np.concatenate([seen[k] for k in plain])
    flagged = {t: float((windows_plain >= t).mean()) for t in THRESHOLDS}
    result = json.loads(Path(out).read_text()) if Path(out).exists() else {}
    result |= {"seed": SEED, "threshold": {"plain_clips": len(plain), "plain_windows": len(windows_plain), "bark_or_growling_clips": len(dogs),
              "clips_checked_against_official_crc": len(seen),
              "share_of_plain_windows_flagged": {str(t): round(v, 4) for t, v in flagged.items()},
              "share_of_clips_with_a_flag": {k: {str(t): round(float(np.mean([seen[c].max() >= t for c in group])), 4)
                                                 for t in THRESHOLDS}
                                             for k, group in {"Bark or Growling": dogs, "Bark": [c for c in dogs if "Bark" in labels[c]],
                                                              "Growling": [c for c in dogs if "Growling" in labels[c]]}.items()},
              "threshold": next((t for t in THRESHOLDS if flagged[t] <= .01), None)}}
    Path(out).write_text(json.dumps(result, indent=1) + "\n")
    return result


def loudness(x):
    return 20 * np.log10(np.sqrt((windows(x).astype(float) ** 2).mean(1)) + 1e-5)


def listen(yamnet, private):
    """YAMNet scores (columns in ROWS) and loudness for each window of each licensed, decoded video."""
    private = Path(private)
    net, out = Yamnet(yamnet), {}
    for path in sorted(p for t in load_tracks(private) if (p := private / "sound" / f"{t['id']}.wav").exists()):
        with wave.open(str(path)) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768
        if len(x):
            out[path.stem] = np.column_stack([net(x, ROWS), loudness(x)])
    np.savez(private / "scores.npz", **out)
    return {"videos": len(out), "windows": sum(len(v) for v in out.values())}


def load_windows(private):
    """One record per video whose sound was decoded and that has at least one inside and one outside window."""
    scores, delays = np.load(Path(private) / "scores.npz"), json.loads((Path(private) / "fetch.json").read_text())
    out = []
    for t in load_tracks(private):
        if t["id"] not in scores:
            continue
        s, d = scores[t["id"]], delays[t["id"]]["delays"]
        shift = d.get("soun", 0) - d.get("vide", 0)
        counts, inside, area = label_windows(t, len(s))
        if inside.any() and (counts & ~inside).any():
            out.append({"id": int(t["id"]), "licence": t["licence"], "counts": counts, "inside": inside, "area": area, "speech": s[:, 0],
                        "classes": s[:, 1:7], "call": s[:, 1:7].max(1), "db": s[:, 7], "shift": shift,
                        "sound_seconds": len(s) * HOP / SR, "picture_seconds": len(t["usable"]) / t["fps"],
                        "onsets": onsets(t)})
    return out


def with_calls(videos, thr, score=lambda v: v["call"]):
    return [v for v in videos if (score(v)[v["counts"]] >= thr).any()]


def count(private, out):
    """Go or stop, m and power. Watching enters only as each video's track, never next to its calls."""
    private, out = Path(private), Path(out)
    result = json.loads(out.read_text())
    thr, videos = result["threshold"]["threshold"], load_windows(private)
    heard = with_calls(videos, thr)
    calls = [v["call"][v["counts"]] >= thr for v in heard]
    shares = [float(c.mean()) for c in calls]
    tracks = [v["inside"][v["counts"]] for v in heard]
    result["count"] = {
        "videos_with_sound_and_both_kinds_of_window": len(videos), "informative_videos": len(heard),
        "usable_windows": sum(map(len, calls)), "call_windows": int(sum(c.sum() for c in calls)),
        "videos_with_one_call_window": sum(int(c.sum()) == 1 for c in calls),
        "mean_share_of_usable_time_watching": round(float(np.mean([t.mean() for t in tracks])), 4) if heard else None,
        "go": len(heard) >= MIN_VIDEOS,
        "videos_with_sound_shift_over_0.1_s": sum(abs(v["shift"]) > .1 for v in videos),
        "largest_sound_shift_s": round(max(abs(v["shift"]) for v in videos), 3),
        "videos_with_length_mismatch_over_1.5_s": sum(abs(v["sound_seconds"] - v["picture_seconds"]) > 1.5 for v in videos)}
    if result["count"]["go"]:
        m, lag1 = float(np.mean(shares)), neighbour_correlation(calls)
        result["count"].update(m=round(m, 4), pooled_call_share=round(float(np.concatenate(calls).mean()), 4),
                               lag1_correlation=round(lag1, 3))
        result["power"] = power(tracks, shares, lag1, m)
    out.write_text(json.dumps(result, indent=1) + "\n")
    return result


# --- scoring -------------------------------------------------------------------------------------------------------

def compare(videos, value, keep=lambda v: v["counts"], strata=None, drop_silent=False):
    """`contrast` of value(v) between inside and outside windows, over the windows kept in each video."""
    tables = []
    for v in videos:
        k = keep(v)
        inside, x = v["inside"][k], np.asarray(value(v), float)[k]
        if inside.any() and not inside.all() and not (drop_silent and not x.any()):
            tables.append(differences(x, rotated(inside), None if strata is None else strata(v)[k]))
    return contrast(tables)


def call_test(videos, thr, score=lambda v: v["call"], **how):
    """The primary measure and its verdict on videos with at least one kept call window."""
    keep = how.get("keep", lambda v: v["counts"])
    r = compare(videos, lambda v: score(v) >= thr, drop_silent=True, **how)
    shares = [float((score(v)[keep(v)] >= thr).mean()) for v in videos
              if v["inside"][keep(v)].any() and not v["inside"][keep(v)].all() and (score(v)[keep(v)] >= thr).any()]
    if "D" in r:
        r["m"] = float(np.mean(shares))
        r["table_would_say"] = verdict(r, r["m"])
    return r


def area_strata(v):
    """Terciles of dog box area over the windows that count."""
    s = np.zeros(len(v["counts"]), int)
    s[v["counts"]] = terciles(v["area"][v["counts"]])
    return s


def around_onsets(v, thr):
    """Mean call share in the 2 s before and the first 2 s after a spell starts, over spells with both kinds of window."""
    mid = (np.arange(len(v["counts"])) * HOP + WIN / 2) / SR
    pairs = []
    for t0 in v["onsets"]:
        before = v["counts"] & ~v["inside"] & (mid >= t0 - 2) & (mid < t0)
        after = v["inside"] & (mid >= t0) & (mid < t0 + 2)
        if before.any() and after.any():
            pairs.append([np.mean(v["call"][before] >= thr), np.mean(v["call"][after] >= thr)])
    return np.mean(pairs, axis=0) if pairs else None


def rate_ratio(videos, thr, draws=DRAWS, seed=SEED):
    """Calls seen inside over calls expected there from each video's own rate, with a bootstrap over videos."""
    rows = np.array([[(v["call"][v["inside"]] >= thr).sum(), v["inside"].sum() * (v["call"][v["counts"]] >= thr).mean()]
                     for v in videos])
    s = rows[np.random.default_rng(seed).integers(len(rows), size=(draws, len(rows)))].sum(1)
    return {"calls_inside": int(rows[:, 0].sum()), "expected_inside": float(rows[:, 1].sum()),
            "ratio": float(rows[:, 0].sum() / rows[:, 1].sum()), "ci95": np.quantile(s[:, 0] / s[:, 1], [.025, .975]).tolist()}


def one_per_upload(videos):
    """The lowest ID of each run of videos whose neighbouring IDs lie within SAME_UPLOAD."""
    ordered = sorted(videos, key=lambda v: v["id"])
    return [v for i, v in enumerate(ordered) if i == 0 or v["id"] - ordered[i - 1]["id"] > SAME_UPLOAD]


def score(private, out):
    out = Path(out)
    result = json.loads(out.read_text())
    assert result["count"]["go"], "too few informative videos: the plan says stop"
    thr, videos = result["threshold"]["threshold"], load_windows(private)
    heard = with_calls(videos, thr)
    assert len(heard) == result["count"]["informative_videos"]
    primary = call_test(heard, thr)
    primary["verdict"] = primary.pop("table_would_say")
    quiet = lambda v: v["counts"] & (v["speech"] < SPEECH)
    sides = [r for r in (around_onsets(v, thr) for v in heard) if r is not None]
    i = THRESHOLDS.index(thr)
    result["primary"] = primary
    result["secondary"] = {
        "1_speech": {"speech_difference": compare(heard, lambda v: v["speech"] >= SPEECH),
                     "speech_difference_all_videos_with_speech": compare(videos, lambda v: v["speech"] >= SPEECH, drop_silent=True),
                     "calls_without_speech_windows": call_test(heard, thr, keep=quiet)},
        "2_nearness": {"box_area_difference": compare(heard, lambda v: v["area"]),
                       "calls_matched_on_box_area": call_test(heard, thr, strata=area_strata)},
        "3_direction": {"videos": len(sides)},
        "4_loudness_db": {"all_windows": compare(heard, lambda v: v["db"]),
                          "windows_without_a_call": compare(heard, lambda v: v["db"], keep=lambda v: v["counts"] & (v["call"] < thr))},
        "5_rate_ratio": rate_ratio(heard, thr),
        "6_other_thresholds": {**{str(t): call_test(videos, t) for t in THRESHOLDS[max(i - 1, 0):i + 2] if t != thr},
                               "bark_class_only": call_test(videos, thr, lambda v: v["classes"][:, 0])},
        "7_one_video_per_upload_group": call_test(one_per_upload(heard), thr),
        "8_without_no_derivatives_licences": call_test([v for v in heard if "ND" not in v["licence"]], thr)}
    if len(sides) > 1:
        before, after = np.array(sides).T
        result["secondary"]["3_direction"].update(before=float(before.mean()), after=float(after.mean()),
                                                  after_minus_before=float((after - before).mean()), ci95=bootstrap(after - before))
    result = json.loads(json.dumps(result), parse_float=lambda s: round(float(s), 4))
    out.write_text(json.dumps(result, indent=1) + "\n")
    return result


def uploaders(private, out):
    """Exploratory: the primary with its interval drawn over uploaders. PRIVATE_DIR/admission.json maps each video ID to its `author_url`."""
    out = Path(out)
    result, admission = json.loads(out.read_text()), json.loads((Path(private) / "admission.json").read_text())
    thr, videos = result["threshold"]["threshold"], load_windows(private)
    d, by = [], defaultdict(list)
    for v in with_calls(videos, thr):
        call, inside = v["call"][v["counts"]] >= thr, v["inside"][v["counts"]]
        d.append(call[inside].mean() - call[~inside].mean())
        by[admission[str(v["id"])]["author_url"]].append(d[-1])
    assert abs(np.mean(d) - result["primary"]["D"]) < 1e-4
    s = np.array([[sum(x), len(x)] for x in by.values()])
    s = s[np.random.default_rng(SEED).integers(len(s), size=(DRAWS, len(s)))].sum(1)
    everyone = Counter(admission[str(v["id"])]["author_url"] for v in videos)
    result["exploratory_uploaders"] = {
        "licensed_videos": len(videos), "their_uploaders": len(everyone), "most_videos_by_one": max(everyone.values()),
        "videos_with_calls": len(d), "uploaders_with_calls": len(by), "most_videos_with_calls_by_one": max(map(len, by.values())),
        "D": round(float(np.mean(d)), 4), "ci95_over_uploaders": [round(float(x), 4) for x in np.quantile(s[:, 0] / s[:, 1], [.025, .975])]}
    out.write_text(json.dumps(result, indent=1) + "\n")
    return result["exploratory_uploaders"]


if __name__ == "__main__":
    todo = {"tracks": make_tracks, "licences": licences, "fetch": fetch, "threshold": set_threshold, "listen": listen, "count": count, "score": score,
            "uploaders": uploaders}
    if len(sys.argv) < 3 or sys.argv[1] not in todo:
        sys.exit(__doc__)
    print(json.dumps(todo[sys.argv[1]](*sys.argv[2:]), indent=1))
