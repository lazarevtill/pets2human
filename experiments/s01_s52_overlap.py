"""Do DogSpeak (S01) and CATVD (S52) share recordings? A metadata-only ordered-duration screen.
Plan: research/runs/2026-12-22-s01-s52-overlap-screen.md

    python -I experiments/s01_s52_overlap.py S01_DIR S52_DIR [PRIVATE_DIR]

S01_DIR holds DogSpeak's metadata.csv and files.csv (see dogspeak_split_audit); S52_DIR holds CATVD's
barkunit_metadata.tsv. No audio is read. Printed output is aggregate only; flagged pairs, if any, are
written to PRIVATE_DIR, which stays outside Git.
"""

import csv
import hashlib
import json
import math
import sys
import time
from collections import Counter, defaultdict
from itertools import islice
from pathlib import Path

if __package__ in (None, ""):  # run as a file under -I, which keeps the repository off sys.path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.dogspeak_split_audit import LISTING_SHA256, METADATA_SHA256, NAME, require_digest

try:
    import numpy as np
except ImportError:
    np = None

S52_REVISION = "39195df8ac43a69aa741e8b05d94c1449f5ab325"
S52_SHA256 = "5ca7ff2e0f88a7b4de5c6c6703526a5cdea46b4bdac115520517bfd85a98e4bb"
BREEDS = {"husky": "husky", "shiba inu": "shiba_inu", "chihuahua": "chihuahua",
          "german shepherd": "german_shepherd", "pitbull": "pitbull"}  # frozen in the plan
SEQUENCES = ("barkseq", "bark_unit")
SEED, SHUFFLES, GRAM, LONG, SHORT, CHECK_K = 20261221, 1000, 8, 10, 5, 6
GRID_US, TOLERANCE_US, MIN_ON_GRID = 16000, 500, 0.90
HASH = 0x9E3779B97F4A7C15


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def number(text):
    return int(text.rsplit("_", 1)[1])


def load_s01(folder):
    """DogSpeak: {dog: (breed, durations in 16 ms units, file-number order)} and audit counts."""
    raw = (folder / "metadata.csv").read_bytes()
    if sha256(raw) != METADATA_SHA256:
        raise ValueError("metadata.csv is not the pinned S01 version")
    about = {r["filename"]: r for r in csv.DictReader(raw.decode().splitlines())}
    with (folder / "files.csv").open(newline="") as stream:
        files = [(name, digest, int(size)) for name, digest, size in csv.reader(stream)]
    require_digest(files, LISTING_SHA256)
    if about.keys() != {f[0] for f in files} or len(files) != len(about):
        raise ValueError("S01 listing and metadata disagree")
    clips, breed, empty = defaultdict(list), {}, 0
    for name, _, size in files:
        if size <= 44:  # shorter than a WAV header: no samples
            empty += 1
            continue
        row = about[name]
        if breed.setdefault(row["dog_id"], row["breed"]) != row["breed"]:
            raise ValueError("an S01 dog has two breeds")
        clips[row["dog_id"]].append((int(NAME.fullmatch(name)[1]), (size - 44) // 2))
    samples = np.array([s for c in clips.values() for _, s in c])
    off = samples % 256
    dogs = {dog: (breed[dog], np.array([(s + 128) // 256 for _, s in sorted(c)]))
            for dog, c in clips.items()}
    return dogs, {"clips": len(files), "clips_without_samples": empty,
                  "share_on_16ms_grid": round(float(np.mean(np.minimum(off, 256 - off) <= 8)), 4)}


def microseconds(text):
    return round(float(text) * 1e6)


def load_s52(folder):
    """CATVD: {dog: (breed, {sequence: microseconds in release order})} and audit counts."""
    raw = (folder / "barkunit_metadata.tsv").read_bytes()
    if sha256(raw) != S52_SHA256:
        raise ValueError("barkunit_metadata.tsv is not the pinned S52 version")
    units, seqs, breed, starts = defaultdict(list), defaultdict(dict), {}, defaultdict(list)
    for row in csv.DictReader(raw.decode().splitlines(), delimiter="\t"):
        dog, seq = row["dog_id"], number(row["barkseq_id"])
        if breed.setdefault(dog, row["breed"]) != row["breed"]:
            raise ValueError("an S52 dog has two breeds")
        units[dog].append((seq, number(row["bark_unit_id"]), microseconds(row["barkunit_duration_seconds"])))
        starts[seq].append((number(row["bark_unit_id"]), float(row["sub_bark_start_seconds"])))
        if row["barkseq_duration_seconds"]:
            us = microseconds(row["barkseq_duration_seconds"])
            if seqs[dog].setdefault(seq, us) != us:
                raise ValueError("an S52 barkseq has two durations")
    steps = [b[1] >= a[1] for s in map(sorted, starts.values()) for a, b in zip(s, s[1:])]
    dogs = {dog: (breed[dog], {"barkseq": np.array([us for _, us in sorted(seqs[dog].items())], np.int64),
                               "bark_unit": np.array([us for *_, us in sorted(units[dog])], np.int64)})
            for dog in units}
    return dogs, {"rows": sum(map(len, units.values())), "barkseqs": len(starts),
                  "barkseqs_with_duration": sum(map(len, seqs.values())),
                  "unit_number_order_agrees_with_start_time": round(float(np.mean(steps)), 4)}


def on_grid(us):
    off = np.asarray(us) % GRID_US
    return np.minimum(off, GRID_US - off) <= TOLERANCE_US


def to_units(us):
    """Microseconds to whole 16 ms units, rounded half up."""
    return (np.asarray(us, np.int64) + GRID_US // 2) // GRID_US


def grams(x):
    """Hashed windows of 1, 2, 3, ... consecutive values of x (uint64 polynomial; overflow wraps)."""
    x = np.asarray(x).astype(np.uint64)
    h = x
    for k in range(1, len(x) + 1):
        yield h
        h = h[:-1] * np.uint64(HASH) + x[k:]


def windows(x, k):
    return next(islice(grams(x), k - 1, None), np.empty(0, np.uint64))


def longest_run(a, b):
    """The most consecutive values that a and b share in the same order."""
    k = 0
    for ha, hb in zip(grams(a), grams(b)):
        if not np.isin(ha, hb).any():
            break
        k += 1
    return k


def log_bound(a, b, k):
    """Log of an upper bound on P(longest run >= k) when b is reordered at random: the expected number
    of matching windows, (m - k + 1) * sum_i prod_t c(a[i + t]) / (m - t), by Markov's inequality."""
    n, m = len(a), len(b)
    if k <= 0:
        return 0.0
    if k > min(n, m):
        return -math.inf
    c = np.bincount(b, minlength=int(max(a.max(), b.max())) + 1)[a]
    zeros = np.r_[0, np.cumsum(c == 0)]
    logs = np.r_[0.0, np.cumsum(np.log(np.maximum(c, 1)))]
    keep = zeros[k:] == zeros[:-k]
    if not keep.any():
        return -math.inf
    terms = (logs[k:] - logs[:-k])[keep] - np.log(m - np.arange(k)).sum()
    return min(0.0, math.log(m - k + 1) + float(np.logaddexp.reduce(terms)))


def table(group, k):
    """Sorted distinct windows of length k over up to 64 sequences, each with a bitmask of holders."""
    codes = [np.unique(windows(a, k)) for a in group]
    code = np.concatenate(codes)
    if not len(code):
        return code, code
    bit = np.repeat(np.uint64(1) << np.arange(len(group), dtype=np.uint64), [len(c) for c in codes])
    order = np.argsort(code, kind="stable")
    code, bit = code[order], bit[order]
    first = np.flatnonzero(np.r_[True, code[1:] != code[:-1]])
    return code[first], np.bitwise_or.reduceat(bit, first)


def null_runs(group, b, rng, tables):
    """Longest common run between each sequence of group and each of SHUFFLES reorderings of b.
    tables caches table(group, k) for k = 1, 2, ... across calls with the same group."""
    if len(group) > 64:
        raise ValueError("a bitmask holds at most 64 sequences")
    bits = np.uint64(1) << np.arange(len(group), dtype=np.uint64)
    out = np.zeros((SHUFFLES, len(group)), np.int64)
    for s in range(SHUFFLES):
        for k, h in enumerate(grams(rng.permutation(b)), 1):
            if len(tables) < k:
                tables.append(table(group, k))
            code, mask = tables[k - 1]
            if not len(code):
                break
            i = np.minimum(np.searchsorted(code, h), len(code) - 1)
            hit = np.bitwise_or.reduce(mask[i[code[i] == h]])
            if not hit:
                break
            out[s, (hit & bits) != 0] = k
    return out


def verdict(runs, log_fw):
    runs, log_fw = np.asarray(runs), np.asarray(log_fw)
    if ((runs >= LONG) & (log_fw < math.log(0.001))).any():
        return "overlap indicated"
    if not (log_fw < math.log(0.05)).any() and runs.max(initial=0) <= SHORT:
        return "no ordered overlap found"
    return "inconclusive"


def wilson(k, n, z=1.959964):
    if not n:
        return [0.0, 1.0]
    p, d = k / n, 1 + z * z / n
    centre, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, centre - half), 4), round(min(1.0, centre + half), 4)]


def compare(dogs01, dogs52, sequences=SEQUENCES):
    """Every S01 dog against every S52 dog on each sequence. dogs01: {dog: (breed, units)};
    dogs52: {dog: (breed, {sequence: units})}. Returns one record per test and the null check."""
    groups = defaultdict(list)
    for dog in sorted(dogs01, key=number):
        groups[BREEDS.get(dogs01[dog][0])].append(dog)
    tests, check = [], np.zeros((CHECK_K, 2))
    for name in sequences:
        q = SEQUENCES.index(name)
        cache, grams01 = defaultdict(list), {d: np.unique(windows(a, GRAM)) for d, (_, a) in dogs01.items()}
        for e in sorted(dogs52, key=number):
            breed, b = dogs52[e][0], dogs52[e][1][name]
            same, b8 = groups.get(breed, []), np.unique(windows(b, GRAM))
            null = (null_runs([dogs01[d][1] for d in same], b, np.random.default_rng([SEED, q, number(e)]),
                              cache[breed]) if same else None)
            for d, (_, a) in dogs01.items():
                run = longest_run(a, b)
                test = {"s01": d, "s52": e, "sequence": name, "same_breed": d in same, "run": run,
                        "shared_8grams": len(np.intersect1d(grams01[d], b8, assume_unique=True)),
                        "log_p": log_bound(a, b, run)}
                if test["same_breed"]:
                    i = same.index(d)
                    test["monte_carlo_p"] = (1 + int((null[:, i] >= run).sum())) / (SHUFFLES + 1)
                    for k in range(1, CHECK_K + 1):
                        check[k - 1] += (int((null[:, i] >= k).sum()), SHUFFLES * math.exp(log_bound(a, b, k)))
                tests.append(test)
    return tests, check


def longest_run_values(a, b, run):
    """Distinct values in one shared window of the longest length."""
    if not run:
        return 0
    wa = windows(a, run)
    i = int(np.flatnonzero(np.isin(wa, windows(b, run)))[0])
    return len(set(a[i:i + run].tolist()))


def summary(tests, dogs01, dogs52, same):
    """Aggregate counts for the same-breed (same=True) or different-breed family of tests."""
    family = [t for t in tests if t["same_breed"] == same]
    if not family:
        return {"tests": 0}
    log_t = math.log(len(family))
    log_fw = np.array([min(0.0, t["log_p"] + log_t) for t in family])
    runs = np.array([t["run"] for t in family])
    flagged = log_fw < math.log(0.05)
    top = family[int(runs.argmax())]
    a, b = dogs01[top["s01"]][1], dogs52[top["s52"]][1][top["sequence"]]
    s01_dogs = {t["s01"] for t in family}
    s52_dogs = {t["s52"] for t in family}
    out = {"tests": len(family), "pairs": len({(t["s01"], t["s52"]) for t in family}),
           "verdict_rule": verdict(runs, log_fw),
           "longest_run": int(runs.max()), "distinct_values_in_longest_run": longest_run_values(a, b, top["run"]),
           "tests_by_run_10_means_10_plus": {str(k): int(v) for k, v in sorted(Counter(np.minimum(runs, LONG).tolist()).items())},
           "tests_with_run_10_plus_and_family_p_below_0.001": int(((runs >= LONG) & (log_fw < math.log(0.001))).sum()),
           "tests_with_family_p_below_0.05": int(flagged.sum()),
           "smallest_log10_family_p": round(float(log_fw.min()) / math.log(10), 3),
           "tests_with_a_shared_8gram": sum(t["shared_8grams"] > 0 for t in family),
           "most_shared_8grams_in_one_test": max(t["shared_8grams"] for t in family)}
    for side, dogs in (("s01", s01_dogs), ("s52", s52_dogs)):
        k = len({t[side] for t, f in zip(family, flagged) if f})
        out[f"{side}_dogs_in_a_flagged_test"] = {"dogs": k, "of": len(dogs), "wilson95": wilson(k, len(dogs))}
    by_sequence = {}
    for name in SEQUENCES:
        part = [i for i, t in enumerate(family) if t["sequence"] == name]
        if part:
            by_sequence[name] = {"tests": len(part), "longest_run": int(runs[part].max()),
                                 "tests_with_family_p_below_0.05": int(flagged[part].sum())}
    out["by_sequence"] = by_sequence
    if same:
        mc = np.array([t["monte_carlo_p"] for t in family])
        out["monte_carlo"] = {"smallest_p": round(float(mc.min()), 5), "tests_with_p_at_floor": int((mc == mc.min()).sum())}
        by_breed = defaultdict(list)
        for i, t in enumerate(family):
            by_breed[dogs52[t["s52"]][0]].append(i)
        out["by_breed"] = {k: {"tests": len(v), "longest_run": int(runs[v].max()),
                               "tests_with_family_p_below_0.05": int(flagged[v].sum())}
                           for k, v in sorted(by_breed.items())}
    return out


def screen(s01_dir, s52_dir, private=None):
    start = time.process_time()
    dogs01, audit01 = load_s01(s01_dir)
    raw52, audit52 = load_s52(s52_dir)
    grid = {name: round(float(np.mean(on_grid(np.concatenate([s[name] for _, s in raw52.values()])))), 4)
            for name in SEQUENCES}
    passed = tuple(name for name in SEQUENCES if grid[name] >= MIN_ON_GRID)
    result = {"s01": {"dogs": len(dogs01), **audit01}, "s52": {"dogs": len(raw52), **audit52},
              "s52_share_on_16ms_grid": grid, "sequences_compared": list(passed)}
    if not passed:
        result["verdict"] = "blocked: no CATVD sequence passes the 16 ms grid check"
        return result
    dogs52 = {d: (breed, {n: to_units(s[n]) for n in SEQUENCES}) for d, (breed, s) in raw52.items()}
    tests, check = compare(dogs01, dogs52, passed)
    same = summary(tests, dogs01, dogs52, True)
    result.update({"verdict": same.pop("verdict_rule"), "same_breed": same,
                   "different_breed_control": summary(tests, dogs01, dogs52, False),
                   "null_check_shuffles_reaching_k_observed_vs_bound": {
                       str(k + 1): [int(o), round(float(e), 1)] for k, (o, e) in enumerate(check)},
                   "cpu_seconds": round(time.process_time() - start, 1)})
    if private:
        size = Counter(t["same_breed"] for t in tests)
        private.mkdir(parents=True, exist_ok=True)
        with (private / "flagged_pairs.tsv").open("w", newline="") as stream:
            out = csv.writer(stream, delimiter="\t")
            out.writerow(["s01_dog", "s52_dog", "sequence", "same_breed", "run", "shared_8grams", "log_p"])
            out.writerows([t["s01"], t["s52"], t["sequence"], t["same_breed"], t["run"], t["shared_8grams"],
                           round(t["log_p"], 3)] for t in tests if t["log_p"] < math.log(0.05 / size[t["same_breed"]]))
    return result


if __name__ == "__main__":
    if np is None:
        sys.exit("error: install numpy (experiments/dogspeak_requirements.txt) first")
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    print(json.dumps(screen(*map(Path, sys.argv[1:])), indent=1))
