"""Does DogSpeak dog identity fade with file-order distance? Near and far bands, no trained model.
Plan: research/runs/2026-12-23-t65-file-band-distance.md

    python -m experiments.dogspeak_file_bands fetch DIR   # the candidate clips, checked against published digests
    python -m experiments.dogspeak_file_bands score DIR   # the frozen comparison, once

Run from the repository root. DIR holds the pinned metadata.csv and stays outside Git. To read the
downloads with an isolated interpreter, run python -I -c "import sys; sys.path.insert(0, '.');
from experiments.dogspeak_file_bands import main; main()" STEP DIR instead. Printed output is
aggregate only; no dog ID, file name or file number appears.
"""

import argparse
import csv
import hashlib
import json
import platform
import random
import re
import time
import wave
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path
from urllib.request import urlopen

from experiments import dogspeak_split_audit as t6  # first: it pins BLAS to one thread

try:
    import numpy as np
except ImportError:  # the offline CI runs the tests without third-party packages
    np = None

SEED, BIG, CANDIDATES, CLIPS = 20261223, 500, 30, 20
RESAMPLES, PERMUTATIONS, CONNECTIONS = 10000, 1000, 3
BANDS = ((0, 1), (1, 2), (9, 10))  # tenths of a dog's file range: reference R, near N, far F


def number(name):
    return int(name.split("_")[0])


def bands(rows):
    """Per dog with at least BIG release files (sorted IDs): CANDIDATES shuffled files of R, N and F,
    each as (file, rank in the dog's release files); T-6's candidate files are excluded."""
    taken = {r["filename"] for clips in t6.sample(rows).values() for r in clips}
    dogs, rng, out = {}, random.Random(SEED), {}
    for r in rows:
        dogs.setdefault(r["dog_id"], []).append(r["filename"])
    for dog in sorted(d for d in dogs if len(dogs[d]) >= BIG):
        files, n = sorted(dogs[dog], key=number), len(dogs[dog])
        out[dog] = []
        for low, high in BANDS:
            band = [(f, k) for k, f in enumerate(files) if low * n <= 10 * k < high * n and f not in taken]
            rng.shuffle(band)
            out[dog].append(band[:CANDIDATES])
    return out


def folders(dog):
    return ("dog_7a", "dog_7b") if dog == "dog_7" else (dog,)


def listing(folder, dogs):
    """Published digest of every file in the dogs' release folders at the pinned revision."""
    saved = folder / "listing.csv"
    if not saved.exists():
        found = []
        for parent in sorted(p for d in dogs for p in folders(d)):
            url = f"{t6.TREE}/{parent}?limit=1000"
            while url:
                with urlopen(url, timeout=60) as reply:
                    found += [(f["path"].split("/")[-1], f.get("lfs", f)["oid"]) for f in json.load(reply)]
                    after = re.search(r'<([^>]+)>; rel="next"', reply.headers.get("Link") or "")
                url = after and after[1]
                time.sleep(0.5)
        with saved.open("w", newline="") as stream:
            csv.writer(stream).writerows(sorted(found))
    with saved.open(newline="") as stream:
        return dict(csv.reader(stream))


def digest(data, published):
    """LFS files publish SHA-256; a plain Git file publishes its blob SHA-1."""
    if len(published) == 40:
        return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
    return hashlib.sha256(data).hexdigest()


def verified(folder, names, published):
    """Check every file against its published digest; return count, bytes and a list digest."""
    total, lines = 0, []
    for name in sorted(names):
        data = (folder / "clips" / name).read_bytes()
        if digest(data, published[name]) != published[name]:
            raise ValueError("a clip differs from the pinned release")
        total += len(data)
        lines.append(f"{name}\t{hashlib.sha256(data).hexdigest()}\n")
    return {"files": len(lines), "bytes": total,
            "sorted_name_sha256_list_sha256": hashlib.sha256("".join(lines).encode()).hexdigest()}


def candidates(folder):
    chosen = bands(t6.metadata(folder))
    return chosen, [f for picks in chosen.values() for band in picks for f, _ in band]


def fetch(folder):
    chosen, names = candidates(folder)
    published = listing(folder, chosen)
    (folder / "clips").mkdir(exist_ok=True)

    def get(name):
        for attempt in range(5):
            try:
                return t6.download_clip(name, folder)
            except OSError:
                if attempt == 4:
                    raise
                time.sleep(5 * (attempt + 1))
    with ThreadPoolExecutor(CONNECTIONS) as pool:
        list(pool.map(get, names))
    return verified(folder, names, published)


def admit(folder):
    """First CLIPS usable clips per band, T-6's rules; a dog short in any band is dropped."""
    chosen, names = candidates(folder)
    check = verified(folder, names, listing(folder, chosen))
    pcm = {}
    for name in names:
        try:
            pcm[name] = t6.read(folder / "clips" / name)
        except (ValueError, wave.Error, EOFError):
            pcm[name] = None
    copies, dropped, kept = Counter(x for x in pcm.values() if x is not None), Counter(), {}
    for dog, picks in chosen.items():
        good = []
        for band in picks:
            usable = []
            for name, rank in band:
                x = pcm[name]
                reason = ("unreadable" if x is None else "too_short" if len(x) < 2 * t6.MIN_SECONDS * t6.RATE
                          else "silent" if not any(x) else "repeated_pcm" if copies[x] > 1 else None)
                if reason:
                    dropped[reason] += 1
                else:
                    usable.append((pcm[name], rank))
            good.append(usable[:CLIPS])
        if min(map(len, good)) < CLIPS:
            dropped["dogs_dropped"] += 1
        else:
            kept[dog] = good
    return kept, dict(dropped), check


def table(ref, test):
    """S[p, e, f] for dog pair p = (i, j), i < j: share of clip pairings judged correctly when dog
    i's test clips come from dog e and dog j's from dog f. Correct means |t_i - R_i|^2 +
    |t_j - R_j|^2 < |t_i - R_j|^2 + |t_j - R_i|^2, i.e. (t_i - t_j).(R_i - R_j) > 0; ties 0.5.
    ref is (dogs, features); test is (dogs, clips, features)."""
    dogs, clips = test.shape[:2]
    out = np.empty((dogs * (dogs - 1) // 2, dogs, dogs))
    for p, (i, j) in enumerate(combinations(range(dogs), 2)):
        u = (test @ (ref[i] - ref[j])).ravel()
        hit = (u[:, None] > u[None, :]) + 0.5 * (u[:, None] == u[None, :])
        out[p] = hit.reshape(dogs, clips, dogs, clips).mean((1, 3))
    return out


def observed(s):
    """Dogs x dogs matrix of each pair's share correct, with each dog's own test band."""
    dogs = s.shape[1]
    a = np.zeros((dogs, dogs))
    for p, (i, j) in enumerate(combinations(range(dogs), 2)):
        a[i, j] = a[j, i] = s[p, i, j]
    return a


def pair_mean(a, weight):
    """Mean of a over pairs of distinct dogs, a pair counted w_i * w_j times; weight is (draws, dogs)."""
    return (np.einsum("bi,ij,bj->b", weight, a, weight)
            / (weight.sum(1) ** 2 - (weight ** 2).sum(1)))


def ci(values):
    return [round(float(v), 4) for v in np.percentile(values, [2.5, 97.5])]


def arm(ref, near, far, weight):
    """acc_N, acc_F and ratio, each with its dog-resampled interval."""
    a = [observed(table(ref, t)) for t in (near, far)]
    point = [pair_mean(x, np.ones((1, len(ref))))[0] for x in a]
    boot = [pair_mean(x, weight) for x in a]
    return {"acc_N": round(float(point[0]), 4), "acc_N_ci95": ci(boot[0]),
            "acc_F": round(float(point[1]), 4), "acc_F_ci95": ci(boot[1]),
            "ratio": round(float((point[1] - .5) / (point[0] - .5)), 4),
            "ratio_ci95": ci((boot[1] - .5) / (boot[0] - .5))}, a


def verdict(primary, locality_ci):
    if primary["acc_N_ci95"][0] <= 0.5:
        return "inconclusive: acc_N not above chance"
    if primary["ratio_ci95"][1] < 0.5:
        return "locality explains much of identity (supported within scope)"
    if primary["ratio_ci95"][0] >= 0.8:
        return ("identity transfers across distant parts of a channel" if locality_ci[0] > 0 else
                "identity transfers across the file range; file order shows no locality here")
    return "inconclusive"


def null(ref, near, far, rng):
    """acc_N and acc_F when whole test bands are permuted among dogs (references fixed)."""
    dogs = len(ref)
    i, j = np.array(list(combinations(range(dogs), 2))).T
    perm = np.array([rng.permutation(dogs) for _ in range(PERMUTATIONS)])
    return [table(ref, t)[np.arange(len(i)), perm[:, i], perm[:, j]].mean(1) for t in (near, far)]


def describe(values):
    return {k: round(float(f(values)), 4) for k, f in (("min", np.min), ("median", np.median), ("max", np.max))}


def score(folder):
    kept, dropped, check = admit(folder)
    if len(kept) < 10:
        return {"dogs": len(kept), "dropped": dropped, "verdict": "blocked: fewer than 10 dogs"}
    clips = [[[x for x, _ in band] for band in kept[d]] for d in kept]
    ranks = np.array([[[k for _, k in band] for band in kept[d]] for d in kept])
    x = np.array([[[t6.features(np.frombuffer(c, "<i2").astype(float)) for c in band] for band in dog]
                  for dog in clips])  # dogs x bands x clips x 41
    z41 = (x - x.mean((0, 1, 2))) / np.where(x.std((0, 1, 2)) > 0, x.std((0, 1, 2)), 1)
    z = z41[..., 1:]  # the mean of cepstrum 0 is level: dropped
    weight = np.random.default_rng(SEED).multinomial(len(kept), np.full(len(kept), 1 / len(kept)), RESAMPLES)

    def bands_of(v):
        return v[:, 0].mean(1), v[:, 1], v[:, 2]
    primary, (a_near, a_far) = arm(*bands_of(z), weight)
    ref = z[:, 0].mean(1)
    dist = [((z[:, b] - ref[:, None]) ** 2).sum(2).mean(1) for b in (1, 2)]
    log_ratio = np.log(dist[1] / dist[0])
    locality = {"mean_log_dF_over_dN": round(float(log_ratio.mean()), 4),
                "ci95": ci(weight @ log_ratio / len(kept)), "dogs_with_dF_above_dN": int((log_ratio > 0).sum())}
    duration = arm(*bands_of(z41[..., -1:]), weight)[0]
    r, n, f = bands_of(z)
    centroid = arm(r, n.mean(1, keepdims=True), f.mean(1, keepdims=True), weight)[0]
    null_n, null_f = null(r, n, f, np.random.default_rng(SEED + 1))
    shuffle = {name: {"null_mean": round(float(v.mean()), 4), "null_range95": ci(v),
                      "p": round(float((1 + (v >= primary[name]).sum()) / (1 + PERMUTATIONS)), 4)}
               for name, v in (("acc_N", null_n), ("acc_F", null_f))}
    per_dog = [a.sum(1) / (len(kept) - 1) for a in (a_near, a_far)]
    median_rank = np.median(ranks, 2)
    return {
        "dogs": len(kept), "clips": int(np.prod(x.shape[:3])), "candidates": check["files"],
        "candidate_bytes": check["bytes"], "candidate_list_sha256": check["sorted_name_sha256_list_sha256"],
        "dropped_among_candidates": dropped, "features": z.shape[-1],
        "verdict": verdict(primary, locality["ci95"]), "primary": primary,
        "control_1_within_dog_distance": locality, "control_2_duration_only": duration,
        "control_3_band_centroids": centroid, "control_4_label_shuffle_null": shuffle,
        "item_5_all_41_features": arm(*bands_of(z41), weight)[0],
        "item_6_release_files_between_band_median_ranks": {
            "R_to_N": describe(median_rank[:, 1] - median_rank[:, 0]),
            "R_to_F": describe(median_rank[:, 2] - median_rank[:, 0])},
        "item_7_per_dog_mean_swap_accuracy": {"near": describe(per_dog[0]), "far": describe(per_dog[1]),
                                              "dogs_lower_in_far": int((per_dog[1] < per_dog[0]).sum())},
        "runtime": {"python": platform.python_version(), "numpy": np.__version__}}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=("fetch", "score"))
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.step == "score" and np is None:
        parser.exit(2, "error: install experiments/dogspeak_requirements.txt first\n")
    print(json.dumps((fetch if args.step == "fetch" else score)(args.folder), indent=1))


if __name__ == "__main__":
    main()
