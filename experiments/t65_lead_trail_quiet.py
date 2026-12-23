"""Do quiet frames before a DogSpeak clip's first near-peak frame match its dog as well as quiet frames after its last?
Plan: research/runs/2026-12-23-t65-lead-trail-quiet.md

    python -I -c "import sys; sys.path.insert(0, '.'); from experiments.t65_lead_trail_quiet import main; main()" STEP ...

    count DIR         label-free frame counts on #83's 2,880 cached clips (the pre-freeze table)
    list DIR          the extra files (positions 31 to 120) as 'name<TAB>release folder' lines, for a
                      private fetch list outside Git
    score DIR EXTRA   the frozen comparison, run once

DIR holds metadata.csv, listing.csv and #83's clips/; EXTRA holds clips/ of positions 31 to 120. Both stay
outside Git. Printed output is aggregate only: no file name, file number or dog ID.
"""

import argparse
import csv
import hashlib
import io
import json
import random
import wave
from collections import Counter, defaultdict
from pathlib import Path

from experiments import dogspeak_split_audit as t6
from experiments import t6_residual_frames as t6r

np = t6.np  # None without experiments/dogspeak_requirements.txt
SEED, MIN_FILES, PER_BAND, CAP = 20261223, 500, 30, 20  # #83's bands, seed, candidates and cap
POSITIONS = 120  # this run's candidates per band: #83's 30, then the next 90 in the same order
MIN_M, MIN_CLIPS, MIN_DOGS = 3, 8, 10
BOOT, PERMS, TIE = 2000, 1000, 1e-9
BANDS = ("R", "N", "F")
ARMS = ("leading", "trailing")
CANDIDATES_SHA256 = "911d8d301b8c08e68b72dd12d83c8eef3038dd0238d16b84747b5a8e9060f0a0"  # #83's fetch
LISTING_SHA256 = "d19d372234c0812fc377a897d5da5e35298da535d242742a63a7c6d2fc2f8c05"  # Hub file listing


def number(name):
    return int(name.split("_", 1)[0])


def bands(rows, excluded):
    """#83's bands from its plan text: {(dog, band): the first POSITIONS files in candidate order}."""
    files = defaultdict(list)
    for r in rows:
        files[r["dog_id"]].append(r["filename"])
    rng, out = random.Random(SEED), {}
    for dog in sorted(d for d, names in files.items() if len(names) >= MIN_FILES):
        ranked, n = sorted(files[dog], key=number), len(files[dog])
        inside = {"R": lambda k: 10 * k < n, "N": lambda k: n <= 10 * k < 2 * n, "F": lambda k: 10 * k >= 9 * n}
        for band in BANDS:
            pool = [f for k, f in enumerate(ranked) if inside[band](k) and f not in excluded]
            rng.shuffle(pool)
            out[dog, band] = pool[:POSITIONS]
    return out


def metadata(folder):
    raw = (folder / "metadata.csv").read_bytes()
    if hashlib.sha256(raw).hexdigest() != t6.METADATA_SHA256:
        raise ValueError("metadata.csv is not the pinned version")
    rows = list(csv.DictReader(raw.decode().splitlines()))
    return rows, bands(rows, {r["filename"] for clips in t6.sample(rows).values() for r in clips})


def fetch_list(folder):
    """Positions 31 to POSITIONS as 'name<TAB>release folder(s)' lines. dog_7 lives in two folders."""
    rows, chosen = metadata(folder)
    dog = {r["filename"]: r["dog_id"] for r in rows}
    return [f"{n}\t{'dog_7a,dog_7b' if dog[n] == 'dog_7' else dog[n]}" for band in chosen.values()
            for n in band[PER_BAND:]]


def published(data, digest):
    """The Hub lists SHA-256 for LFS files and the Git blob SHA-1 for the rest."""
    if len(digest) == 40:
        return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == digest
    return hashlib.sha256(data).hexdigest() == digest


def digest_of(rows):
    """T-6's require_digest hash: sorted, tab-separated rows with LF endings."""
    h = hashlib.sha256()
    for row in sorted(rows):
        h.update(("\t".join(map(str, row)) + "\n").encode())
    return h.hexdigest()


def candidates(folder, extra=None):
    """Rebuild the candidates and check each folder against them and every file against the listing.
    Without extra, only #83's positions 1 to 30. Returns metadata rows, bands, bytes and fetch facts."""
    rows, chosen = metadata(folder)
    if extra is None:
        chosen = {k: v[:PER_BAND] for k, v in chosen.items()}
    raw = (folder / "listing.csv").read_bytes()
    if hashlib.sha256(raw).hexdigest() != LISTING_SHA256:
        raise ValueError("listing.csv is not the pinned version")
    digest = dict(csv.reader(raw.decode().splitlines()))
    data, facts = {}, {}
    for key, source, part in (("cached", folder, slice(0, PER_BAND)), ("extra", extra, slice(PER_BAND, None))):
        if source is None:
            continue
        names = [n for band in chosen.values() for n in band[part]]
        clips = source / "clips"
        if len(names) != len(set(names)) or set(names) != {p.name for p in clips.iterdir()}:
            raise ValueError(f"rebuilt {key} candidates differ from the files in its folder")
        for n in names:
            data[n] = (clips / n).read_bytes()
        if not all(published(data[n], digest[n]) for n in names):
            raise ValueError("a clip differs from its published digest")
        facts[key] = {"files": len(names), "bytes": sum(len(data[n]) for n in names),
                      "sorted_file_sha256_digest": digest_of((n, hashlib.sha256(data[n]).hexdigest()) for n in names)}
    if facts["cached"]["sorted_file_sha256_digest"] != CANDIDATES_SHA256:
        raise ValueError("#83's candidates differ from its fetch")
    return rows, chosen, data, facts


def pcm(data):
    """T-6's reader on bytes: mono 16-bit 16 kHz PCM, or None."""
    try:
        with wave.open(io.BytesIO(data)) as audio:
            if audio.getparams()[:3] != (1, 2, t6.RATE):
                return None
            return audio.readframes(audio.getnframes())
    except (wave.Error, EOFError):
        return None


def usable(names, data):
    """T-6's usability rules over the given candidates: {name: samples} and drops by first failing reason."""
    decoded = {n: pcm(data[n]) for n in names}
    copies = Counter(x for x in decoded.values() if x is not None)
    kept, dropped = {}, Counter()
    for n in names:
        x = decoded[n]
        reason = ("unreadable" if x is None else "too_short" if len(x) < 2 * t6.MIN_SECONDS * t6.RATE
                  else "silent" if not any(x) else "pcm_copy" if copies[x] > 1 else None)
        if reason:
            dropped[reason] += 1
        else:
            kept[n] = np.frombuffer(x, "<i2").astype(float)
    return kept, dict(dropped)


def sides(level, gate=30, gap=t6r.GAP):
    """Quiet frames (#58's masks) before the first and after the last near-peak frame, at least gap steps
    from it, and the near-peak frames. Interior quiet frames are left out."""
    quiet, _ = t6r.masks(level, gate)
    near = np.flatnonzero(level >= level.max() - t6r.NEAR)
    idx = np.flatnonzero(quiet)
    return idx[idx <= near[0] - gap], idx[idx >= near[-1] + gap], near


def nearest(lead, trail):
    """The m = min(len) frames on each side nearest the near-peak run."""
    m = min(len(lead), len(trail))
    return lead[len(lead) - m:], trail[:m]


def summary(c, frames, means_only=False):
    """Mean and SD of the cepstra over the frames, level (mean of c0) dropped: 39 values, or 19 means."""
    f = np.r_[c[frames].mean(0), c[frames].std(0)]
    return f[1:20] if means_only else f[1:]


def admit(chosen, eligible, min_clips, bands=("R", "F"), part=slice(0, POSITIONS)):
    """First CAP eligible clips per band in candidate order, for dogs with min_clips in every listed band."""
    out = {}
    for dog in sorted({d for d, _ in chosen}):
        got = {b: [n for n in chosen[dog, b][part] if n in eligible][:CAP] for b in bands}
        if all(len(v) >= min_clips for v in got.values()):
            out[dog] = got
    return out


def names_of(admitted):
    return [n for got in admitted.values() for clips in got.values() for n in clips]


def zscored(vectors, joint=False):
    """{name: arm x values}, z-scored over all given clips without labels; each arm alone or both together."""
    names = list(vectors)
    x = np.array([vectors[n] for n in names])
    mu, sd = x.mean((0, 1) if joint else 0), x.std((0, 1) if joint else 0)
    return dict(zip(names, (x - mu) / np.where(sd > 0, sd, 1)))


def arrays(admitted, z, band, ref_arm, test_arm):
    dogs = sorted(admitted)
    ref = np.array([np.mean([z[n][ref_arm] for n in admitted[d]["R"]], 0) for d in dogs])
    test = np.array([z[n][test_arm] for d in dogs for n in admitted[d][band]])
    dog = np.array([i for i, d in enumerate(dogs) for _ in admitted[d][band]])
    return ref, test, dog


def shares(test, dog, ref):
    """Dog x dog, upper triangle: share of clip pairings where keeping each clip with its own dog's centroid
    beats the swap. The four-distance rule reduces to (t_i - t_j).(R_i - R_j) > 0."""
    k, proj = len(ref), test @ ref.T
    members = [np.flatnonzero(dog == i) for i in range(k)]
    s = np.zeros((k, k))
    for i in range(k):
        for j in range(i + 1, k):
            u = proj[members[i], i] - proj[members[i], j]
            v = proj[members[j], i] - proj[members[j], j]
            diff = 2 * (u[:, None] - v[None, :])  # the two sides of the distance rule differ by this
            s[i, j] = np.where(np.abs(diff) < TIE, 0.5, diff > 0).mean()
    return s


def accuracy(s, weights):
    """Mean pair share; a pair of distinct original dogs counts w_i * w_j times. weights: draws x dogs."""
    upper = np.triu(np.ones_like(s), 1)
    return (np.einsum("bi,ij,bj->b", weights, s * upper, weights)
            / np.einsum("bi,ij,bj->b", weights, upper, weights))


def draws(k):
    """One generator: the paired dog resample weights first, then the band permutations."""
    rng = np.random.default_rng(SEED)
    weights = rng.multinomial(k, np.full(k, 1 / k), BOOT)
    return weights, [rng.permutation(k) for _ in range(PERMS)]


def rounded(values):
    return [round(float(v), 4) for v in values]


def interval(values):
    return rounded(np.percentile(values, [2.5, 97.5]))


def compare(admitted, z, band, weights, perms=None, arms=((0, 0), (1, 1)), labels=ARMS):
    """Swap scores of two arms on the same clips and dogs, and D = second minus first, paired."""
    out, boots, per_dog, k = {}, [], [], len(admitted)
    ones = np.ones((1, k))
    for label, (ref_arm, test_arm) in zip(labels, arms):
        ref, test, dog = arrays(admitted, z, band, ref_arm, test_arm)
        s = shares(test, dog, ref)
        boot = accuracy(s, weights)
        out[label] = {"acc": round(float(accuracy(s, ones)[0]), 4), "ci95": interval(boot)}
        if perms is not None:
            null = np.array([accuracy(shares(test, p[dog], ref), ones)[0] for p in perms])
            out[label] |= {"null_mean": round(float(null.mean()), 4), "null_range95": interval(null),
                           "p": round(float((1 + (null >= accuracy(s, ones)[0]).sum()) / (1 + len(perms))), 4)}
        boots.append(boot)
        per_dog.append((s + s.T).sum(1) / (k - 1))
    observed = [out[label]["acc"] for label in labels]
    out["D"] = {"value": round(observed[1] - observed[0], 4), "ci95": interval(boots[1] - boots[0])}
    out["per_dog"] = {**{f"{label}_median_min_max": rounded((np.median(v), v.min(), v.max()))
                         for label, v in zip(labels, per_dog)},
                      "dogs_second_above_first": int((per_dog[1] > per_dog[0]).sum()),
                      "median_per_dog_D": round(float(np.median(per_dog[1] - per_dog[0])), 4)}
    return out


def verdict(lead_ci, trail_ci, d_ci):
    """The frozen rule and its named inconclusive sub-cases."""
    if lead_ci[0] > 0.5 and d_ci[1] < 0.05:
        return "channel reading"
    if d_ci[0] > 0 and lead_ci[0] <= 0.5:
        return "tail-leak reading"
    if d_ci[0] > 0:
        return "inconclusive: mixed"
    if lead_ci[0] <= 0.5 and trail_ci[0] <= 0.5:
        return "inconclusive: no match"
    return "inconclusive: unresolved"


def clip_counts(admitted, bands=("R", "F")):
    sizes = [len(admitted[d][b]) for d in admitted for b in bands]
    return {"dogs": len(admitted), "clips": len(names_of(admitted)),
            "clips_per_band_min_median_max": rounded((min(sizes), np.median(sizes), max(sizes))) if sizes else None}


def describe(admitted, split, levels):
    """Item 5: frame counts, levels and distances of the selected frames; no score."""
    n_lead, n_trail, m, below, diff, dist = [], [], [], ([], []), [], ([], [])
    for n in names_of(admitted):
        lead, trail, near = split[n]
        a, b = nearest(lead, trail)
        n_lead.append(len(lead))
        n_trail.append(len(trail))
        m.append(len(a))
        for arm, sel in enumerate((a, b)):
            below[arm].extend(levels[n].max() - levels[n][sel])
        diff.append(levels[n][b].mean() - levels[n][a].mean())
        dist[0].append((near[0] - a).mean())
        dist[1].append((b - near[-1]).mean())

    def spread(v):
        return rounded((np.median(v), np.min(v), np.max(v)))
    return {"leading_frames_median_min_max": spread(n_lead), "trailing_frames_median_min_max": spread(n_trail),
            "m_median_min_max": spread(m),
            "selected_db_below_peak_median": {arm: round(float(np.median(v)), 2) for arm, v in zip(ARMS, below)},
            "per_clip_trailing_minus_leading_mean_db_median": round(float(np.median(diff)), 2),
            "clips_with_louder_trailing_frames": int((np.array(diff) > 0).sum()),
            "selected_mean_steps_from_near_peak_run_median": {arm: round(float(np.median(v)), 2)
                                                              for arm, v in zip(ARMS, dist)}}


def composition_89(chosen, data):
    """Item 6: #89's admission on positions 1 to 30, and where its quiet frames sit; no score."""
    kept, _ = usable([n for band in chosen.values() for n in band[:PER_BAND]], data)
    levels = {n: t6r.frame_levels(x) for n, x in kept.items()}
    eligible = {n for n, level in levels.items()
                if all(mask.sum() >= t6r.MIN_QUIET for mask in t6r.masks(level, 30))}
    admitted = admit(chosen, eligible, t6r.MIN_CLIPS, BANDS, slice(0, PER_BAND))
    where = Counter()
    for n in names_of(admitted):
        lead, trail, _ = sides(levels[n])
        where["leading"] += len(lead)
        where["trailing"] += len(trail)
        where["interior"] += int(t6r.masks(levels[n], 30)[0].sum()) - len(lead) - len(trail)
    total = sum(where.values())
    return {"dogs": len(admitted), "clips": len(names_of(admitted)), "quiet_frames": total,
            "share": {k: round(where[k] / total, 4) for k in ("leading", "interior", "trailing")}}


def analyse(chosen, kept, breed):
    """Every planned number from the usable clips. chosen: {(dog, band): names}; kept: {name: samples}."""
    levels = {n: t6r.frame_levels(x) for n, x in kept.items()}
    split = {key: {n: sides(levels[n], *key) for n in kept} for key in ((30, 5), (40, 5), (30, 10))}
    cep = {}

    def eligible(key, min_m):
        return {n for n, (a, b, _) in split[key].items() if min(len(a), len(b)) >= min_m}

    def vectors(admitted, key=(30, 5), equalise=True, means_only=False):
        out = {}
        for n in names_of(admitted):
            if n not in cep:
                cep[n] = t6r.cepstra(kept[n])
            a, b, _ = split[key][n]
            a, b = nearest(a, b) if equalise else (a, b)
            out[n] = np.array([summary(cep[n], a, means_only), summary(cep[n], b, means_only)])
        return out

    primary = admit(chosen, eligible((30, 5), MIN_M), MIN_CLIPS)
    out = {"primary_admission": {**clip_counts(primary),
                                 "dogs_dropped": len({d for d, _ in chosen}) - len(primary),
                                 "breeds": dict(sorted(Counter(breed[d] for d in primary).items()))}}
    if len(primary) < MIN_DOGS:
        out["verdict"] = "blocked: fewer than 10 eligible dogs"
        return out
    weights, perms = draws(len(primary))
    main = compare(primary, zscored(vectors(primary)), "F", weights, perms)
    out["primary"] = main
    out["verdict"] = verdict(main["leading"]["ci95"], main["trailing"]["ci95"], main["D"]["ci95"])
    out["frames_item5"] = describe(primary, split[30, 5], levels)

    near = admit(chosen, eligible((30, 5), MIN_M), MIN_CLIPS, BANDS)
    out["near_band_item2"] = clip_counts(near, BANDS)
    if len(near) >= MIN_DOGS:
        w, _ = draws(len(near))
        z = zscored(vectors(near))
        out["near_band_item2"] |= {"N": compare(near, z, "N", w), "F": compare(near, z, "F", w)}
    out["unequalised_item3"] = compare(primary, zscored(vectors(primary, equalise=False)), "F", weights)
    for item, key, min_m, min_clips, part in (
            ("gate_40_db_item4", (40, 5), MIN_M, 4, slice(0, POSITIONS)),
            ("gap_10_item7", (30, 10), MIN_M, MIN_CLIPS, slice(0, POSITIONS)),
            ("m_at_least_5_item8", (30, 5), 5, MIN_CLIPS, slice(0, POSITIONS)),
            ("fresh_only_item9", (30, 5), MIN_M, MIN_CLIPS, slice(PER_BAND, POSITIONS))):
        got = admit(chosen, eligible(key, min_m), min_clips, part=part)
        out[item] = clip_counts(got)
        if len(got) >= MIN_DOGS:
            w, _ = draws(len(got))
            out[item] |= compare(got, zscored(vectors(got, key)), "F", w)
    out["means_only_item10"] = compare(primary, zscored(vectors(primary, means_only=True)), "F", weights)
    out["cross_arm_item11"] = compare(primary, zscored(vectors(primary), joint=True), "F", weights,
                                      arms=((1, 0), (0, 1)),
                                      labels=("leading_test_trailing_ref", "trailing_test_leading_ref"))
    return out


def count(folder):
    """Label-free frame-count table on #83's cached clips, used to freeze the bars. No cepstrum or score."""
    _, chosen, data, _ = candidates(folder)
    kept, dropped = usable(list(data), data)
    out = {"candidates": len(data), "dropped": dropped, "usable": len(kept)}
    for gate in (30, 40):
        parts = {n: sides(t6r.frame_levels(x), gate) for n, x in kept.items()}
        lead, trail = (np.array([len(p[i]) for p in parts.values()]) for i in (0, 1))
        m = np.minimum(lead, trail)
        constant = sum(int((np.ptp(kept[n][np.r_[nearest(a, b)][:, None] * 160 + np.arange(400)], 1) == 0).sum())
                       for n, (a, b, _) in parts.items() if min(len(a), len(b)))
        table = {"no_leading": int((lead == 0).sum()), "no_trailing": int((trail == 0).sum()),
                 "median_leading_trailing_m": [float(np.median(v)) for v in (lead, trail, m)],
                 "constant_selected_frames": constant,
                 "clips_with_m_at_least": {k: int((m >= k).sum()) for k in (1, 2, 3, 5, 8, 10, 15, 20)}}
        for minimum in (3, 5, 8, 10):
            ok = {n for n, k in zip(parts, m) if k >= minimum}
            table[f"m_at_least_{minimum}"] = {
                f"clips_per_band_{k}": {"dogs_R_F": len(rf := admit(chosen, ok, k)), "clips_R_F": len(names_of(rf)),
                                        "dogs_R_N_F": len(admit(chosen, ok, k, BANDS))} for k in (4, 5, 6, 8, 10)}
        out[f"gate_{gate}_db"] = table
    return out


def score(folder, extra):
    rows, chosen, data, facts = candidates(folder, extra)
    kept, dropped = usable(list(data), data)
    breed = {r["dog_id"]: r["breed"] for r in rows}
    return {"inputs": facts, "candidates": len(data), "dropped_first_reason": dropped, "usable": len(kept),
            **analyse(chosen, kept, breed), "composition_of_89_quiet_arm_item6": composition_89(chosen, data)}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=["count", "list", "score"])
    parser.add_argument("folder", type=Path)
    parser.add_argument("extra", type=Path, nargs="?")
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/dogspeak_requirements.txt first\n")
    if args.step == "list":
        print("\n".join(fetch_list(args.folder)))
    elif args.step == "count":
        print(json.dumps(count(args.folder), indent=1))
    elif args.extra is None:
        parser.error("score needs EXTRA")
    else:
        print(json.dumps(score(args.folder, args.extra), indent=1))


if __name__ == "__main__":
    main()
