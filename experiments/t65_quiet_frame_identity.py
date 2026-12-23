"""Do quiet non-bark frames carry DogSpeak dog identity across the file range as well as bark frames do?
Plan: research/runs/2026-12-23-t65-quiet-frame-identity.md

    python -I -c "import sys; sys.path.insert(0, '.'); from experiments.t65_quiet_frame_identity import main; main()" DIR

DIR holds metadata.csv, listing.csv and clips/ outside Git (the 2,880 clips of PR #83's bands).
No model is fitted. Output is aggregate only: no dog ID, file name, file number or per-clip value.
"""

import argparse
import csv
import hashlib
import json
import random
import wave
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from experiments import dogspeak_split_audit as t6
from experiments import t6_residual_frames as t58

np = t6.np  # None without experiments/dogspeak_requirements.txt
LISTING_SHA256 = "d19d372234c0812fc377a897d5da5e35298da535d242742a63a7c6d2fc2f8c05"
MIN_ROWS, CANDIDATES, CAP, MIN_FRAMES = 500, 30, 20, 10
GATES = {"primary_gate_30_db": (30, 8), "sensitivity_gate_40_db": (40, 4)}  # gate dB, clips per band
BAND_SEED, BOOT_SEED, NULL_SEED, BOOTS, PERMS = 20261223, 20261223, 20261224, 10000, 1000
BANDS = "RNF"
TIE = 1e-9


def number(row):
    return int(t6.NAME.fullmatch(row["filename"])[1])


def bands(rows, excluded):
    """#83's frozen bands, rebuilt from its plan text: (dog, band, row) for the first 30 per band."""
    dogs = defaultdict(list)
    for row in rows:
        dogs[row["dog_id"]].append(row)
    rng, out = random.Random(BAND_SEED), []
    for dog in sorted(d for d, v in dogs.items() if len(v) >= MIN_ROWS):
        files = sorted(dogs[dog], key=number)
        n = len(files)
        for band, keep in zip(BANDS, (lambda k: 10 * k < n, lambda k: n <= 10 * k < 2 * n,
                                      lambda k: 10 * k >= 9 * n)):
            pool = [r for k, r in enumerate(files) if keep(k) and r["filename"] not in excluded]
            rng.shuffle(pool)
            out += [(dog, band, r) for r in pool[:CANDIDATES]]
    return out


def published_digest(data, oid):
    """The Hub lists LFS files by SHA-256 and the rest by Git blob SHA-1."""
    if len(oid) == 64:
        return hashlib.sha256(data).hexdigest()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def load(folder, names):
    """Bytes of every candidate, checked against the pinned listing; stops on any mismatch."""
    raw = (folder / "listing.csv").read_bytes()
    if hashlib.sha256(raw).hexdigest() != LISTING_SHA256:
        raise ValueError("listing.csv is not the pinned listing")
    oid = dict(csv.reader(raw.decode().splitlines()))
    if set(names) != {p.name for p in (folder / "clips").iterdir()}:
        raise ValueError("the rebuilt candidates differ from the cached clips")
    data = {n: (folder / "clips" / n).read_bytes() for n in names}
    if any(published_digest(d, oid[n]) != oid[n] for n, d in data.items()):
        raise ValueError("a clip differs from its published digest")
    return data


def pcm(path):
    try:
        return t6.read(path)
    except (EOFError, wave.Error, ValueError):  # empty or not mono 16-bit 16 kHz
        return None


def admit(candidates, audio, gate, min_clips):
    """First CAP eligible clips per band, for dogs with min_clips in every band.
    Eligible: T-6 usable and at least MIN_FRAMES quiet and loud frames. Returns (clips, drops, dropped dogs)."""
    copies = Counter(x for x in audio.values() if x is not None)
    drops, found = Counter(), defaultdict(list)
    for dog, band, row in candidates:
        x = audio[row["filename"]]
        reason = ("unreadable" if x is None else "too_short" if len(x) < 2 * t6.MIN_SECONDS * t6.RATE
                  else "silent" if not any(x) else "repeated_pcm" if copies[x] > 1 else None)
        if reason is None:
            samples = np.frombuffer(x, "<i2").astype(float)
            level = t58.frame_levels(samples)
            quiet, loud = t58.masks(level, gate)
            reason = ("few_quiet" if quiet.sum() < MIN_FRAMES else
                      "few_loud" if loud.sum() < MIN_FRAMES else None)
        if reason:
            drops[reason] += 1
        else:
            found[dog, band].append({"dog": dog, "band": band, "breed": row["breed"], "x": samples,
                                     "quiet": quiet, "loud": loud, "level": level})
    dogs = sorted({c[0] for c in candidates})
    kept = [d for d in dogs if all(len(found[d, b]) >= min_clips for b in BANDS)]
    return [c for d in kept for b in BANDS for c in found[d, b][:CAP]], dict(drops), len(dogs) - len(kept)


def zscore(x):
    sd = x.std(0)
    return (x - x.mean(0)) / np.where(sd > 0, sd, 1)


def features(clips):
    """z-scored arms over all clips: quiet and loud (39, c0 mean dropped), both kept (40), whole clip (40)."""
    arms = t58.arm_features([(None,) * 6 + (c["x"], c["quiet"], c["loud"]) for c in clips])
    whole = np.array([t6.features(c["x"]) for c in clips])
    return {"quiet": zscore(arms[:, 0, 1:]), "loud": zscore(arms[:, 1, 1:]),
            "quiet_level_kept": zscore(arms[:, 0]), "loud_level_kept": zscore(arms[:, 1]),
            "whole_clip": zscore(whole[:, 1:])}


def pair_shares(ref, tests):
    """Dog x dog share of clip pairings that the T-9 swap rule gets right, ties half.
    |a-Ri|^2 + |b-Rj|^2 < |a-Rj|^2 + |b-Ri|^2 is the same as 2 (a - b).(Ri - Rj) > 0."""
    dogs = len(ref)
    share = np.zeros((dogs, dogs))
    for i, j in combinations(range(dogs), 2):
        d = ref[i] - ref[j]
        gain = 2 * ((tests[i] @ d)[:, None] - (tests[j] @ d)[None, :])
        share[i, j] = share[j, i] = np.where(np.abs(gain) < TIE, 0.5, gain > 0).mean()
    return share


def weighted(share, w):
    """Mean pair share with each pair of distinct original dogs counted w_i * w_j times; w is (..., dogs)."""
    w = np.asarray(w, float)
    pairs = (w.sum(-1) ** 2 - (w ** 2).sum(-1)) / 2
    return np.einsum("...i,ij,...j->...", w, share, w) / 2 / pairs


def ratio(a, b):
    return (a - 0.5) / (b - 0.5)


def interval(values):
    return [round(float(v), 4) for v in np.percentile(values, [2.5, 97.5])]


def summary(value, boot):
    return {"value": round(float(value), 4), "ci95": interval(boot)}


def verdict(q_f_ci, loud_f_ci):
    """The frozen rule. Q_F means nothing unless the loud arm beats chance in the far band."""
    if loud_f_ci[0] <= 0.5:
        return "inconclusive"
    if q_f_ci[0] >= 0.8:
        return "supported: channel reading"
    if q_f_ci[1] < 0.5:
        return "contradicted: channel reading falsified"
    return "inconclusive"


def swap(z, dog, band, dogs):
    """Reference centroids and test clips by dog and band, then the pair shares for N and F."""
    ref = np.array([z[(dog == i) & (band == "R")].mean(0) for i in range(dogs)])
    tests = {b: [z[(dog == i) & (band == b)] for i in range(dogs)] for b in "NF"}
    return ref, tests, {b: pair_shares(ref, tests[b]) for b in "NF"}


def compare(clips, arms, null=()):
    """Swap accuracies for the named arms on these clips, with dog-bootstrap intervals and Q ratios."""
    names = sorted({c["dog"] for c in clips})
    dog = np.array([names.index(c["dog"]) for c in clips])
    band = np.array([c["band"] for c in clips])
    feats, dogs = features(clips), len(names)
    w = np.random.default_rng(BOOT_SEED).multinomial(dogs, np.full(dogs, 1 / dogs), BOOTS)
    out, acc, boot, per_dog = {}, {}, {}, {}
    swaps = {a: swap(feats[a], dog, band, dogs) for a in arms}
    for a in arms:
        shares = swaps[a][2]
        for b in "NF":
            acc[a, b], boot[a, b] = weighted(shares[b], np.ones(dogs)), weighted(shares[b], w)
        per_dog[a] = shares["F"].sum(1) / (dogs - 1)
        out[a] = {f"acc_{b}": summary(acc[a, b], boot[a, b]) for b in "NF"}
        out[a]["far_over_near"] = summary(ratio(acc[a, "F"], acc[a, "N"]), ratio(boot[a, "F"], boot[a, "N"]))
    if null:
        rng = np.random.default_rng(NULL_SEED)
        draws = {(a, b): np.empty(PERMS) for a in null for b in "NF"}
        for p in range(PERMS):
            order = rng.permutation(dogs)  # whole test bands move between dogs; centroids stay
            for a in null:
                ref, tests, _ = swaps[a]
                for b in "NF":
                    draws[a, b][p] = weighted(pair_shares(ref, [tests[b][k] for k in order]), np.ones(dogs))
        for (a, b), d in draws.items():
            out[a][f"null_{b}"] = {"mean": round(float(d.mean()), 4), "range95": interval(d),
                                   "p": round(float((1 + (d >= acc[a, b]).sum()) / (1 + PERMS)), 4)}
    return out, acc, boot, per_dog


def describe(clips, drops, dropped):
    per_band = [sum(c["dog"] == d and c["band"] == b for c in clips)
                for d in sorted({c["dog"] for c in clips}) for b in BANDS]
    q = [int(c["quiet"].sum()) for c in clips]
    lo = [int(c["loud"].sum()) for c in clips]
    below = [float(c["level"].max() - np.median(c["level"][c["quiet"]])) for c in clips]
    breeds = Counter({c["dog"]: c["breed"] for c in clips}.values())
    span = (lambda v: [int(min(v)), float(np.median(v)), int(max(v))]) if clips else (lambda v: None)
    return {"dogs": len(breeds), "dogs_dropped": dropped, "clips": len(clips),
            "drops_over_all_candidates": drops, "dogs_by_breed": dict(sorted(breeds.items())),
            "clips_per_dog_band_min_median_max": span(per_band),
            "quiet_frames_per_clip_min_median_max": span(q), "loud_frames_per_clip_min_median_max": span(lo),
            "median_quiet_db_below_peak": round(float(np.median(below)), 1) if clips else None}


def quiet_vs_loud(out, acc, boot, quiet="quiet", loud="loud"):
    """Q_F and Q_N: the quiet arm's score above chance as a share of the loud arm's, per band."""
    for b in "NF":
        out[f"Q_{b}"] = summary(ratio(acc[quiet, b], acc[loud, b]), ratio(boot[quiet, b], boot[loud, b]))
    out["verdict_rule_if_applied"] = verdict(out["Q_F"]["ci95"], out[loud]["acc_F"]["ci95"])
    return out


def run(folder):
    rows = t6.metadata(folder)  # checks the pinned digest
    excluded = {r["filename"] for v in t6.sample(rows).values() for r in v}
    candidates = bands(rows, excluded)
    names = [r["filename"] for _, _, r in candidates]
    data = load(folder, names)
    digest = hashlib.sha256()
    for n in sorted(names):
        digest.update(f"{n}\t{hashlib.sha256(data[n]).hexdigest()}\n".encode())
    audio = {n: pcm(folder / "clips" / n) for n in names}
    result = {"inputs": {"metadata_sha256": t6.METADATA_SHA256, "listing_sha256": LISTING_SHA256,
                         "candidates": len(names), "candidate_dogs": len({c[0] for c in candidates}),
                         "clip_bytes": sum(map(len, data.values())),
                         "sorted_name_sha256_list_sha256": digest.hexdigest()}}
    for key, (gate, min_clips) in GATES.items():
        clips, drops, dropped = admit(candidates, audio, gate, min_clips)
        part = describe(clips, drops, dropped)
        part["min_clips_per_band"], part["stop_rule_passed"] = min_clips, part["dogs"] >= 10
        result[key] = part
        if not part["stop_rule_passed"]:
            part["status"] = "blocked: fewer than 10 dogs"
            continue
        primary = key == "primary_gate_30_db"
        arms = ("quiet", "loud", "quiet_level_kept", "loud_level_kept", "whole_clip") if primary else ("quiet", "loud")
        out, acc, boot, per_dog = compare(clips, arms, null=("quiet", "loud") if primary else ())
        part["scores"] = quiet_vs_loud({a: out[a] for a in ("quiet", "loud")}, acc, boot)
        part["scores"]["per_dog_far_quiet_below_loud"] = int((per_dog["quiet"] < per_dog["loud"]).sum())
        part["scores"]["per_dog_far_min_median_max"] = {
            a: [round(float(f(per_dog[a])), 4) for f in (np.min, np.median, np.max)] for a in ("quiet", "loud")}
        if primary:
            result["verdict"] = part["scores"]["verdict_rule_if_applied"]
            part["robustness_level_kept"] = quiet_vs_loud(
                {a: out[a] for a in ("quiet_level_kept", "loud_level_kept")}, acc, boot,
                "quiet_level_kept", "loud_level_kept")
            part["bridge_whole_clip"] = out["whole_clip"]
            fixed = [c for d in sorted({c["dog"] for c in clips}) for b in BANDS
                     for c in [c for c in clips if c["dog"] == d and c["band"] == b][:min_clips]]
            out8, acc8, boot8, _ = compare(fixed, ("quiet", "loud"))
            part["robustness_fixed_8_per_band"] = quiet_vs_loud(out8, acc8, boot8)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install numpy (experiments/dogspeak_requirements.txt) first\n")
    print(json.dumps(run(args.folder), indent=1))


if __name__ == "__main__":
    main()
