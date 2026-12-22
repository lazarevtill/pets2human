"""Does meow length follow elapsed time or the number of calls already made?
Frozen plan: research/runs/2026-12-22-ext-meow-time-vs-count.md

    # Pass the S03 gate before fetch, audit, scoring or self-check.
    python -m experiments.meow_time_vs_count gate WAV_DIR SEQUENCE_DIR
    python -m experiments.meow_time_vs_count fetch WILD_CSV WILD_DIR
    python -m experiments.meow_time_vs_count audit WILD_CSV WILD_DIR INAT_DIR
    python -m experiments.meow_time_vs_count score WILD_CSV WILD_DIR INAT_DIR WAV_DIR SEQUENCE_DIR YAMNET_DIR

WAV_DIR and SEQUENCE_DIR hold CatMeows 1.0.2 clips and uncut recordings (detector validation only).
WILD_CSV is the S11 wild list; `fetch` saves its eligible clips to WILD_DIR under row numbers, with a
private manifest. INAT_DIR holds the iNaturalist manifest, observation pages and sounds. Nothing here
leaves those folders: output is aggregate JSON without file names, uploaders or descriptions.
"""

import argparse
import csv
import hashlib
import json
import re
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

from experiments import cat_call_order as t8

try:
    import numpy as np
except ImportError:  # the offline CI has no third-party packages; filters and verdict still run
    np = None

SR, HOP, WIN, LOW, HIGH = 16000, 160, 400, 300, 4000  # 25 ms frames every 10 ms; band in Hz
ABOVE, MIN_CALL, MIN_GAP, DROP = 10, 15, 10, 15  # dB over floor; frames of 10 ms; dB below own peak
MIN_SECONDS, MIN_CALLS, MIN_UPLOADERS, TOLERANCE = 10, 4, 20, 0.1
MARGIN = float(np.log(1.25)) if np else 0.22314355  # a 25% change from first to last call, as T-8
SEED, RESAMPLES, WORLDS, WORLD_RESAMPLES = 20261222, 10000, 200, 1000
DROPPED_LABELS = {"human", "purr", "hiss"}
LICENCE = re.compile(r"CC0|Public domain|CC BY(-SA|-NC)?( \d\.\d)?")
MULTI = re.compile(r"\b(cats|kittens|kitties|two|three|four|both|pair|fight|fighting|fights|each other"
                   r"|another cat|other cat|mother|mom|litter)\b", re.I)
CAT, VOICE = [76, 78, 80], [*range(19), 24]  # YAMNet Cat, Meow, Caterwaul; speech classes as in PR #21
YAMNET = "4d8b4a53282dc83ef04e3e7dbc4fbc98082e34e44ed798e16c3a0cdd4c584faf"
AGENT = "pets2human-research/0.1 (non-commercial research)"


# ----- eligibility -----

def wild_rows(path):
    """Eligible S11 rows as (row number, row); imitation, purr, hiss, other licences and multi-cat out."""
    keep = []
    with open(path, newline="", encoding="utf-8") as f:
        for n, row in enumerate(csv.DictReader(f)):
            if row["label"] in DROPPED_LABELS or not LICENCE.fullmatch(row["license"].strip()):
                continue
            if MULTI.search(row["title"] + " " + row["evidence"]):
                continue
            keep.append((n, row))
    return keep


def wild_name(n, row):
    return f"{n:03d}{Path(row['url'].split('?')[0]).suffix.lower()}"


S11_SHA256 = "eb3af882c63cabd1c5f25c91a164d3524523456934906ed9cb86b7817771bc84"


def checked_wild_rows(path):
    """Verify the frozen list before using its licences, credits or media URLs."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != S11_SHA256:
        raise ValueError("S11 list differs from the frozen release")
    return wild_rows(path)


def fetch(wild_csv, out):
    """Download eligible clips once, at most one request per second; record status privately."""
    out.mkdir(parents=True, exist_ok=True)
    lines = ["row\tstatus\tbytes\tsha256"]
    for n, row in checked_wild_rows(wild_csv):
        target, status = out / wild_name(n, row), "ok"
        if not target.exists():
            time.sleep(1)
            try:
                request = urllib.request.Request(row["url"], headers={"User-Agent": AGENT})
                with urllib.request.urlopen(request, timeout=60) as reply:
                    kind, body = reply.headers.get("Content-Type", ""), reply.read()
                if kind.startswith(("audio/", "video/webm", "application/ogg")):
                    target.write_bytes(body)
                else:
                    status = "not audio"
            except urllib.error.HTTPError as error:
                status = f"http {error.code}"
            except OSError as error:
                status = f"error {type(error).__name__}"
        data = target.read_bytes() if target.exists() else b""
        lines.append(f"{n}\t{status}\t{len(data)}\t{hashlib.sha256(data).hexdigest() if data else ''}")
    (out / "manifest.tsv").write_text("\n".join(lines) + "\n")
    return Counter(line.split("\t")[1] for line in lines[1:])


INAT_LICENCES = {"cc0", "cc-by", "cc-by-sa", "cc-by-nc", "cc-by-nc-sa"}
INAT_PAGES = {
    "page_001.json": "7e98b724901b6d87278e111136aea1e256dd89fed1060482d42903eb3eec7a69",
    "page_002.json": "da9cbe4ca02f7949f2c00a50973ee1b1023e336f8ee74efd4520fe5f1af22472",
}
INAT_MANIFEST = "01b9f90cf899f1ffd5dfb68eb44b06a15cf48a4a3670c55d8b8cbf12a05c135e"


def observation_metadata(raw):
    """Parse the pinned JSON, deferring description strings until both licences pass.

    Match complete JSON strings, including escaped quotes, so text inside another
    string cannot be mistaken for a field. Each note becomes its byte span.
    """
    strings = re.compile(rb'("description"\s*:\s*)?("[^"\\]*(?:\\.[^"\\]*)*")')

    def defer(match):
        if not match[1]:
            return match[0]
        start, end = match.span(2)
        return match[1] + f"[{start},{end}]".encode()

    return json.loads(strings.sub(defer, raw))["results"]


def licensed_observations(inat_dir, counts):
    """Index sounds by pinned observation. None means exclude the entire observation."""
    pages = {p.name: p for p in (inat_dir / "observations").glob("page_*.json")}
    if pages.keys() != INAT_PAGES.keys():
        raise ValueError("unexpected or missing iNaturalist observation pages")
    observations = {}
    for name, digest in INAT_PAGES.items():
        raw = pages[name].read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("iNaturalist observation page differs from the frozen query")
        for obs in observation_metadata(raw):
            oid = str(obs["id"])
            if oid in observations:
                raise ValueError("duplicate iNaturalist observation")
            sounds = {str(s["id"]): s.get("license_code") for s in obs["sounds"]}
            if obs.get("license_code") not in INAT_LICENCES:
                counts["iNaturalist observations excluded: licence"] += 1
                notes = None
            elif not sounds or not all(code in INAT_LICENCES for code in sounds.values()):
                counts["iNaturalist observations excluded: sound licence"] += 1
                notes = None
            else:
                span = obs.get("description")
                notes = json.loads(raw[span[0]:span[1]]) if span else ""
            observations[oid] = (sounds, notes)
    counts["iNaturalist observations"] = len(observations)
    return observations


def inat_recordings(inat_dir, counts):
    manifest = inat_dir / "sounds_manifest.tsv"
    if hashlib.sha256(manifest.read_bytes()).hexdigest() != INAT_MANIFEST:
        raise ValueError("iNaturalist manifest differs from the frozen query")
    observations = licensed_observations(inat_dir, counts)
    found, seen = [], set()
    with manifest.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            oid, sid = row["observation_id"], row["sound_id"]
            if oid not in observations or sid not in observations[oid][0] or sid in seen:
                raise ValueError("unmatched or duplicate iNaturalist sound")
            seen.add(sid)
            sounds, notes = observations[oid]
            if row["sound_license"] != sounds[sid]:
                raise ValueError("iNaturalist sound licence mismatch")
            if notes is None:
                counts["iNaturalist dropped: licence"] += 1
                continue
            path = inat_dir / "sounds" / Path(row["sound_file"]).name
            if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
                raise ValueError("an iNaturalist sound differs from the manifest")
            if MULTI.search(notes):
                counts["iNaturalist dropped: more than one cat"] += 1
                continue
            found.append({"source": "iNaturalist", "uploader": f"inat:{row['observer_login']}", "path": path})
    if len(seen) != sum(len(sounds) for sounds, _ in observations.values()):
        raise ValueError("incomplete iNaturalist sound manifest")
    counts["iNaturalist sounds"] = len(seen)
    return found


def recordings(wild_csv, wild_dir, inat_dir):
    """All candidate recordings with source and uploader, plus exclusion counts."""
    counts, found = Counter(), []
    rows = checked_wild_rows(wild_csv)
    with (wild_dir / "manifest.tsv").open(newline="", encoding="utf-8") as f:
        entries = list(csv.DictReader(f, delimiter="\t"))
    manifest = {int(r["row"]): r for r in entries}
    if len(manifest) != len(entries) or set(manifest) != {n for n, _ in rows}:
        raise ValueError("S11 manifest must cover each eligible row once")
    status = {n: r["status"] for n, r in manifest.items()}
    freesound_refused = any(status.get(n, "").startswith(("http 401", "http 403"))
                            for n, r in rows if "freesound" in r["page"])
    for n, row in rows:
        platform = "fs" if "freesound" in row["page"] else "wm"
        path = wild_dir / wild_name(n, row)
        if platform == "fs" and freesound_refused:
            counts["S11 dropped: Freesound asked for login"] += 1
        elif status[n] != "ok":
            counts["S11 dropped: not fetched"] += 1
        elif not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != manifest[n]["sha256"]:
            raise ValueError("S11 media missing or different from the fetch manifest")
        else:
            found.append({"source": "S11", "uploader": f"{platform}:{row['artist']}", "path": path})
    counts["S11 eligible rows"] = len(rows)

    found.extend(inat_recordings(inat_dir, counts))

    seen, unique = set(), []
    for rec in found:
        digest = hashlib.sha256(rec["path"].read_bytes()).hexdigest()
        if digest in seen:
            counts["dropped: byte duplicate"] += 1
            continue
        seen.add(digest)
        unique.append(rec)
    return unique, counts


# ----- audio and the call detector -----

def decode(path):
    """Mono (mean of channels) at 16 kHz with PyAV."""
    import av
    parts = []
    with av.open(str(path)) as box:
        stream = box.streams.audio[0]
        resampler = av.AudioResampler(format="fltp", rate=SR)
        for frame in box.decode(stream):
            parts += [f.to_ndarray().mean(0) for f in resampler.resample(frame)]
        parts += [f.to_ndarray().mean(0) for f in resampler.resample(None)]
    return np.concatenate(parts).astype(np.float64) if parts else np.zeros(0)


def frames_db(x):
    """Band power (300-4000 Hz) of 25 ms Hann frames every 10 ms, in dB."""
    if len(x) < WIN:
        return np.zeros(0)
    window, starts = np.hanning(WIN), np.arange(0, len(x) - WIN + 1, HOP)
    band = slice(int(np.ceil(LOW * WIN / SR)), int(HIGH * WIN / SR) + 1)
    out = []
    for block in np.array_split(starts, max(1, len(starts) // 5000)):
        spectrum = np.fft.rfft(x[block[:, None] + np.arange(WIN)] * window, axis=1)[:, band]
        out.append(10 * np.log10((np.abs(spectrum) ** 2).sum(1) + 1e-12))
    return np.concatenate(out)


def detect(db):
    """Calls as (first frame, last frame): floor + 10 dB, gaps under 0.1 s joined, runs under 0.15 s dropped."""
    if not len(db):
        return [], 0.0
    threshold = np.percentile(db, 10) + ABOVE
    edges = np.diff(np.r_[0, (db >= threshold).astype(int), 0])
    runs = [[s, e - 1] for s, e in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1))]
    joined = []
    for run in runs:
        if joined and run[0] - joined[-1][1] - 1 < MIN_GAP:
            joined[-1][1] = run[1]
        else:
            joined.append(run)
    return [(s, e) for s, e in joined if e - s + 1 >= MIN_CALL], threshold


def onset(frame):
    return frame * HOP / SR + WIN / 2 / SR


def calls(db):
    """Per detected call: onset, duration, time within 15 dB of own peak, background, cut by an edge."""
    found, threshold = detect(db)
    rows = []
    for s, e in found:
        core = db[s:e + 1]
        loud = np.flatnonzero(core >= core.max() - DROP)
        near = db[max(0, (s + e) // 2 - 200):(s + e) // 2 + 201]
        quiet = near[near < threshold]
        rows.append({"onset": onset(s), "duration": (e - s + 1) * HOP / SR,
                     "loud": (loud[-1] - loud[0] + 1) * HOP / SR,
                     "background": float(np.median(quiet)) if len(quiet) else np.nan,
                     "cut": s == 0 or e == len(db) - 1, "frames": (s, e)})
    return rows


def series(rows):
    """Index (calls before) and seconds since the first detected onset, for complete calls only."""
    keep = [k for k, r in enumerate(rows) if not r["cut"]]
    first = rows[0]["onset"] if rows else 0.0
    table = {key: np.array([rows[k][key] for k in keep], float) for key in ("duration", "loud", "background")}
    return {"index": np.array(keep, float), "time": np.array([rows[k]["onset"] - first for k in keep]), **table}


# ----- gate 1 on CatMeows uncut audio -----

def tau_b(x, y):
    i, j = np.triu_indices(len(x), 1)
    a, b = np.sign(x[j] - x[i]), np.sign(y[j] - y[i])
    return float((a * b).sum() / np.sqrt((a != 0).sum() * (b != 0).sum()))


def gate(wav_dir, seq_dir):
    """Onset recall within 100 ms and duration agreement against T-8's located clips."""
    t8.require_catmeows(wav_dir)
    t8.require_sequences(seq_dir)
    sessions, _ = t8.admit(p.name for p in Path(wav_dir).glob("*.wav"))
    by_key = {s["key"]: s for s in sessions}
    truth_total, matched, detected_total, near_truth = 0, [], 0, 0
    for path in sorted(Path(seq_dir).glob("*.wav")):
        label, cat, number = t8.SEQUENCE.fullmatch(path.name).groups()
        long, truth = t8.samples(path), []
        for name in by_key[cat, label, number]["names"]:
            clip = t8.samples(Path(wav_dir) / name)
            r, at = t8.locate(clip[t8.HANDLE:-t8.HANDLE], long)
            if r > 0.98:
                truth.append((at / t8.RATE, len(clip) / t8.RATE - 1))
        found = calls(frames_db(decode(path)))
        starts = np.array([c["onset"] for c in found])
        detected_total += len(found)
        truth_total += len(truth)
        for at, length in truth:
            if len(starts) and np.abs(starts - at).min() <= TOLERANCE:
                matched.append((length, found[int(np.abs(starts - at).argmin())]["duration"]))
        near_truth += sum(any(abs(s - at) <= TOLERANCE for at, _ in truth) for s in starts)
    clip_len, det_len = (np.array(v) for v in zip(*matched)) if matched else (np.zeros(0),) * 2
    report = {"located_clips": truth_total, "detected_calls": detected_total, "matched": len(matched),
              "onset_recall": len(matched) / truth_total,
              "duration_tau_b": tau_b(clip_len, det_len) if len(matched) > 2 else None,
              "detected_near_a_clip_share": near_truth / max(detected_total, 1),
              "median_detected_over_clip_duration": float(np.median(det_len / clip_len)) if matched else None}
    report["pass"] = bool(report["onset_recall"] >= 0.70 and (report["duration_tau_b"] or 0) >= 0.50)
    return report


# ----- measurement of the wild recordings -----

def measure(recs, counts):
    """Decode, detect and keep recordings of at least 10 s with at least 4 complete calls."""
    kept = []
    for rec in recs:
        try:
            x = decode(rec["path"])
        except Exception:  # PyAV raises its own error types for broken files
            counts["dropped: does not decode"] += 1
            continue
        if len(x) < MIN_SECONDS * SR:
            counts["dropped: shorter than 10 s"] += 1
            continue
        db = frames_db(x)
        rows = calls(db)
        s = series(rows)
        if len(s["duration"]) < MIN_CALLS:
            counts["dropped: fewer than 4 complete calls"] += 1
            continue
        kept.append({**rec, "rows": rows, **s, "seconds": len(x) / SR})
    return kept


def cat_scored(recs, yamnet_dir):
    """Re-index each recording on the calls YAMNet scores higher for cat than for speech."""
    from ai_edge_litert.interpreter import Interpreter
    model = Path(yamnet_dir) / "yamnet.tflite"
    if hashlib.sha256(model.read_bytes()).hexdigest() != YAMNET:
        raise ValueError("YAMNet model differs from S65")
    net = Interpreter(str(model), num_threads=1)
    net.allocate_tensors()
    i, o = net.get_input_details()[0], net.get_output_details()[0]
    out = []
    for rec in recs:
        x = decode(rec["path"])
        x = x - x.mean()
        x = np.pad(np.clip(x * .9 / (np.quantile(np.abs(x), .9999) + 1e-12), -1, 1), 7800)
        cat, voice = [], []
        for start in range(0, len(x) - 15600 + 1, SR // 10):  # window centred on start / 16000 s
            net.set_tensor(i["index"], x[start:start + 15600].astype(np.float32).reshape(i["shape"]))
            net.invoke()
            score = net.get_tensor(o["index"])[0]
            cat.append(score[CAT].max())
            voice.append(score[VOICE].max())
        cat, voice, centres = np.array(cat), np.array(voice), np.arange(len(cat)) / 10
        rows = []
        for r in rec["rows"]:
            inside = (centres >= r["onset"]) & (centres <= r["onset"] + r["duration"])
            if not inside.any():
                inside = np.abs(centres - r["onset"]).argmin() == np.arange(len(centres))
            if cat[inside].max() > voice[inside].max():
                rows.append(r)
        s = series(rows)
        if len(s["duration"]) >= MIN_CALLS:
            out.append({**rec, "rows": rows, **s})
    return out


# ----- statistics -----

def sums(recs, key, log=True):
    """Per uploader: weighted within-recording cross-products of index, time and the outcome."""
    calls_of = Counter()
    for r in recs:
        calls_of[r["uploader"]] += int(np.isfinite(r[key]).sum())
    table = defaultdict(lambda: np.zeros(5))
    for r in recs:
        ok = np.isfinite(r[key])
        if ok.sum() < 2:
            continue
        y = np.log(r[key][ok]) if log else r[key][ok]
        i, t, y = (v - v.mean() for v in (r["index"][ok], r["time"][ok], y))
        table[r["uploader"]] += np.array([i @ i, i @ t, t @ t, i @ y, t @ y]) / np.sqrt(calls_of[r["uploader"]])
    return np.array([table[u] for u in sorted(table)])


def solve(s):
    """Count slope b and time slope c from summed cross-products (rows or one vector)."""
    s = np.atleast_2d(s)
    det = s[:, 0] * s[:, 2] - s[:, 1] ** 2
    with np.errstate(divide="ignore", invalid="ignore"):
        b = (s[:, 2] * s[:, 3] - s[:, 1] * s[:, 4]) / det
        c = (s[:, 0] * s[:, 4] - s[:, 1] * s[:, 3]) / det
    return b, c


def draws(units, resamples, rng):
    return rng.multinomial(units, np.full(units, 1 / units), size=resamples)


def partial(table, scale, resamples, rng):
    """Count effect b*K and time effect c*T with uploader-bootstrap percentile intervals."""
    b, c = solve(table.sum(0))
    bb, cc = solve(draws(len(table), resamples, rng) @ table)
    ok = np.isfinite(bb) & np.isfinite(cc)
    ci = lambda v: [float(q) for q in np.percentile(v[ok] * 1.0, [2.5, 97.5])]
    return {"uploaders": len(table), "count": float(b[0] * scale[0]), "count_ci95": ci(bb * scale[0]),
            "time": float(c[0] * scale[1]), "time_ci95": ci(cc * scale[1]), "failed_resamples": int((~ok).sum())}


def outcome(fit):
    inside = lambda ci: -MARGIN < ci[0] and ci[1] < MARGIN
    beyond = lambda ci: ci[0] > MARGIN or ci[1] < -MARGIN
    if inside(fit["count_ci95"]) and inside(fit["time_ci95"]):
        return "neither"
    named = [k for k in ("count", "time") if beyond(fit[f"{k}_ci95"])]
    return " and ".join(named) if named else "inconclusive"


def verdict(primary, loud):
    """Frozen rule; a 'carries' outcome also needs the 15 dB check on the same side of zero."""
    result = outcome(primary)
    if result == "neither":
        return "contradicted: neither count nor time carries a 25% trend"
    if result == "inconclusive":
        return "inconclusive"
    for key in result.split(" and "):
        low, high = loud[f"{key}_ci95"]
        if not (low > 0 if primary[key] > 0 else high < 0):
            return "inconclusive: detector artefact not excluded"
    return f"supported within scope: {result} carries the trend"


def tau_a(values):
    i, j = np.triu_indices(len(values), 1)
    return float(np.sign(values[j] - values[i]).mean())


def marginal(recs, resamples, rng):
    """T-8's statistic: tau-a with call order; uploader means by calls - 1, sqrt weights across uploaders."""
    total, weight = Counter(), Counter()
    for r in recs:
        n = len(r["duration"]) - 1
        total[r["uploader"]] += n * tau_a(r["duration"])
        weight[r["uploader"]] += n
    names = sorted(weight)
    v = np.array([total[u] / weight[u] for u in names])
    w = np.sqrt([weight[u] for u in names])
    boot = draws(len(v), resamples, rng)
    est = (boot @ (w * v)) / (boot @ w)
    return {"uploaders": len(v), "tau": float(w @ v / w.sum()),
            "ci95": [float(q) for q in np.percentile(est, [2.5, 97.5])]}


def scales(recs):
    """K = median calls - 1 and T = median span between first and last complete call."""
    return (float(np.median([len(r["duration"]) - 1 for r in recs])),
            float(np.median([r["time"][-1] - r["time"][0] for r in recs])))


def collinearity(recs):
    rs = [np.corrcoef(r["index"], r["time"])[0, 1] for r in recs if len(r["index"]) > 2]
    i = np.concatenate([r["index"] - r["index"].mean() for r in recs])
    t = np.concatenate([r["time"] - r["time"].mean() for r in recs])
    pooled = float(i @ t / np.sqrt((i @ i) * (t @ t)))
    return {"median_within_r": float(np.median(rs)), "pooled_within_r": pooled,
            "share_unexplained_by_the_other": 1 - pooled ** 2}


def calibrate(recs, scale, rng, worlds=WORLDS, resamples=WORLD_RESAMPLES):
    """Shuffled durations with nothing, a count trend or a time trend of 25% planted."""
    table = {}
    for world in ("none", "count", "time"):
        tally = Counter()
        for _ in range(worlds):
            fake = []
            for r in recs:
                y = np.log(rng.permutation(r["duration"]))
                y = y + (MARGIN / scale[0] * r["index"] if world == "count" else 0) \
                      + (MARGIN / scale[1] * r["time"] if world == "time" else 0)
                fake.append({**r, "duration": np.exp(y)})
            tally[outcome(partial(sums(fake, "duration"), scale, resamples, rng))] += 1
        table[world] = {k: v / worlds for k, v in sorted(tally.items())}
    return table


def score(recs, gate_report, counts, yamnet_dir):
    rng = np.random.default_rng(SEED)
    scale = scales(recs)
    report = {"gate": gate_report, "counts": dict(sorted(counts.items())), **size(recs),
              "K_calls": scale[0], "T_seconds": scale[1], "collinearity": collinearity(recs)}
    report["calibration"] = calibrate(recs, scale, np.random.default_rng(SEED))
    primary = partial(sums(recs, "duration"), scale, RESAMPLES, rng)
    loud = partial(sums(recs, "loud"), scale, RESAMPLES, rng)
    report["primary"] = primary | {"percent": percent(primary)}
    report["verdict"] = verdict(primary, loud)
    report["check1_marginal_tau"] = marginal(recs, RESAMPLES, rng)
    report["check2_within_15db_of_peak"] = loud | {"percent": percent(loud), "outcome": outcome(loud)}
    report["check3_background_db"] = partial(sums(recs, "background", log=False), scale, RESAMPLES, rng)
    cats = cat_scored(recs, yamnet_dir)
    report["check4_cat_scored_calls"] = size(cats)
    if len({r["uploader"] for r in cats}) >= 2:
        fit = partial(sums(cats, "duration"), scale, RESAMPLES, rng)
        report["check4_cat_scored_calls"] |= fit | {"percent": percent(fit), "outcome": outcome(fit)}
    for source in ("S11", "iNaturalist"):
        part = [r for r in recs if r["source"] == source]
        if len({r["uploader"] for r in part}) >= 2:
            fit = partial(sums(part, "duration"), scale, RESAMPLES, rng)
            report[f"check5_{source}"] = fit | {"percent": percent(fit)}
    return report


def percent(fit):
    return {k: [float(100 * np.expm1(v)) for v in [fit[k], *fit[f"{k}_ci95"]]] for k in ("count", "time")}


def size(recs):
    by_source, per = Counter(r["source"] for r in recs), Counter()
    for r in recs:
        per[r["uploader"]] += len(r["duration"])
    uploaders = {s: len({r["uploader"] for r in recs if r["source"] == s}) for s in sorted(by_source)}
    return {"recordings": len(recs), "uploaders": len(per), "recordings_by_source": dict(sorted(by_source.items())),
            "uploaders_by_source": uploaders, "complete_calls": sum(per.values()),
            "largest_uploader_share_of_calls": max(per.values(), default=0) / max(1, sum(per.values()))}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=["gate", "fetch", "audit", "score"])
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/meow_time_vs_count_requirements.txt first\n")
    p = args.paths
    if args.step == "gate":
        result = gate(*p)
    elif args.step == "fetch":
        result = fetch(*p)
    else:
        if args.step == "audit":
            recs, counts = recordings(*p[:3])
            kept = measure(recs, counts)
            result = {"counts": dict(sorted(counts.items())), **size(kept),
                      "enough_uploaders": len({r["uploader"] for r in kept}) >= MIN_UPLOADERS}
        else:
            report = gate(p[3], p[4])
            if not report["pass"]:
                result = {"gate": report, "verdict": "blocked: detector failed validation"}
            else:
                recs, counts = recordings(*p[:3])
                kept = measure(recs, counts)
                if len({r["uploader"] for r in kept}) < MIN_UPLOADERS:
                    result = {"gate": report, "counts": dict(sorted(counts.items())), **size(kept),
                              "verdict": "blocked: fewer than 20 eligible uploaders"}
                else:
                    result = score(kept, report, counts, p[5])
    print(json.dumps(json.loads(json.dumps(result), parse_float=lambda v: round(float(v), 5)), indent=1))


if __name__ == "__main__":
    main()
