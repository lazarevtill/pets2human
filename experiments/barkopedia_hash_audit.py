"""Do the Barkopedia dog sets reuse DogSpeak clips, and do their test splits hold dogs out?
Plan: research/runs/2026-12-22-ext-barkopedia-hash-audit.md

    python -m experiments.barkopedia_hash_audit fetch DIR   # file listings and label tables, no audio
    python -m experiments.barkopedia_hash_audit audit DIR   # aggregate counts as JSON
    python -m experiments.barkopedia_hash_audit explore DIR # exploratory, chosen after the audit

DIR stays outside Git. Only published SHA-256 values, sizes and label tables are read.
Printed output is aggregate only; no file name, dog ID or hash appears.
"""

import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from urllib.request import urlopen

from experiments import dogspeak_split_audit as s01

HUB = "https://huggingface.co"
SETS = {  # key: (dataset, pinned revision, pinned listing digest)
    "breed": ("ArlingtonCL2/Barkopedia_DOG_BREED_CLASSIFICATION_DATASET",
              "34eccdb67e05f8499065d0ed19df78d1d0f3f696",
              "9a9c484283854a85a246d0f5e17d5e09160482b730d002b69b5d6524b69df5ec"),
    "age": ("ArlingtonCL2/Barkopedia_DOG_AGE_GROUP_CLASSIFICATION_DATASET",
            "091bac65fe8530e64b76cf5fa89890bd28360da7",
            "3c90191119569c0f6fb8ce672d04751d5811de73163a86a27b4572d4daf33cc4"),
    "individual": ("ArlingtonCL2/Barkopedia_Individual_Dog_Recognition_Dataset",
                   "b6682b12d582c3741907368a5c3ec46c1dee37d6",
                   "189a99654ec40f017024158d5a9ef3062ebd0bcaec5650a3560fc766057d3747"),
}
TABLES = ("train_labels.csv", "validation_labels.csv")
SPLITS, HELD_OUT = ("train", "validation", "test"), ("validation", "test")
MIN_BYTES = 44 + 2 * round(s01.MIN_SECONDS * s01.RATE)  # 0.2 s of 16 kHz 16-bit mono, as in T-6


def tree(dataset, revision):
    """Every file's path, published object ID (SHA-256 for LFS files) and size."""
    url, found = f"{HUB}/api/datasets/{dataset}/tree/{revision}?recursive=true&limit=1000", []
    while url:
        with urlopen(url, timeout=60) as reply:
            found += json.load(reply)
            after = re.search(r'<([^>]+)>; rel="next"', reply.headers.get("Link") or "")
        url = after and after[1]
    return sorted((f["path"], (f.get("lfs") or f)["oid"], f["size"])
                  for f in found if f["type"] == "file")


def blob_id(data):
    """Git's object ID of a small file stored without LFS."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def listing(folder, key):
    dataset, revision, pinned = SETS[key]
    saved = folder / key / "files.csv"
    if not saved.exists():
        saved.parent.mkdir(parents=True, exist_ok=True)
        with saved.open("w", newline="") as stream:
            csv.writer(stream).writerows(tree(dataset, revision))
    with saved.open(newline="") as stream:
        files = [(path, oid, int(size)) for path, oid, size in csv.reader(stream)]
    s01.require_digest(files, pinned)
    return files


def table(folder, key, name, files):
    """A label table, checked against the object ID in the pinned listing."""
    dataset, revision, _ = SETS[key]
    saved = folder / key / name
    if not saved.exists():
        with urlopen(f"{HUB}/datasets/{dataset}/resolve/{revision}/{name}", timeout=60) as reply:
            saved.write_bytes(reply.read())
    raw = saved.read_bytes()
    if blob_id(raw) != {p: o for p, o, _ in files}[name]:
        raise ValueError(f"{key}/{name} differs from the pinned release")
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


def fetch(folder):
    out = {}
    for key in SETS:
        files = listing(folder, key)
        out[key] = {"files": len(files), "tables": {n: len(table(folder, key, n, files))
                                                    for n in TABLES}}
    (folder / "s01").mkdir(parents=True, exist_ok=True)
    out["s01"] = {"metadata_rows": len(s01.metadata(folder / "s01")),
                  "files": len(s01.listing(folder / "s01"))}
    return out


def clips(folder, key):
    """(split, label or None, SHA-256 or None, size) per clip; labels are checked against the tables."""
    files = listing(folder, key)
    out = []
    for path, oid, size in files:
        parts = path.split("/")
        if path.endswith(".wav") and parts[0] in SPLITS:
            out.append((parts[0], parts[1] if len(parts) == 3 else None,
                        oid if len(oid) == 64 else None, size))  # 40 hex digits: Git object, no LFS
    folders = {(p.split("/")[0], p.split("/")[-1][:-4]): p.split("/")[1]
               for p, _, _ in files if p.count("/") == 2}
    for name, split in zip(TABLES, ("train", "validation")):
        rows = table(folder, key, name, files)
        if {(split, r["audio_id"]): list(r.values())[1] for r in rows} != \
                {k: v for k, v in folders.items() if k[0] == split}:
            raise ValueError(f"{key}/{name} disagrees with the label folders")
    return out


def reference(folder):
    """DogSpeak SHA-256 -> set of dog IDs, and each dog's breed."""
    rows = s01.metadata(folder / "s01")
    about = {r["filename"]: r for r in rows}
    sounds = defaultdict(set)
    for name, digest, _ in s01.listing(folder / "s01"):
        if len(digest) == 64:
            sounds[digest].add(about[name]["dog_id"])
    return dict(sounds), {r["dog_id"]: r["breed"] for r in rows}


def matches(items, sounds, min_bytes=MIN_BYTES):
    """Eligible, matched and uniquely mapped clips by split."""
    out = {}
    for split in SPLITS + ("all",):
        eligible = [c for c in items if split in (c[0], "all") and c[2] and c[3] >= min_bytes]
        matched = [c for c in eligible if c[2] in sounds]
        out[split] = {"eligible": len(eligible), "matched": len(matched),
                      "uniquely_mapped": sum(len(sounds[c[2]]) == 1 for c in matched),
                      "matched_share": round(len(matched) / len(eligible), 4) if eligible else None}
    return out


def mapped(items, sounds, min_bytes=MIN_BYTES, each_dog=False):
    """(split, label, dogs) for uniquely mapped clips, or every matched clip if each_dog."""
    return [(split, label, sounds[digest]) for split, label, digest, size in items
            if digest in sounds and size >= min_bytes and (each_dog or len(sounds[digest]) == 1)]


def leakage(rows, min_side=1):
    """Held-out clips whose DogSpeak dog also has training clips; a dog-held-out split gives 0."""
    per = defaultdict(Counter)
    for split, _, dogs in rows:
        for dog in dogs:
            per[dog][split] += 1
    out = {"train_dogs": sum(c["train"] > 0 for c in per.values())}
    for name, parts in (("validation", ("validation",)), ("test", ("test",)), ("held_out", HELD_OUT)):
        shared = {d for d, c in per.items()
                  if c["train"] >= min_side and sum(c[p] for p in parts) >= min_side}
        held = [dogs for split, _, dogs in rows if split in parts]
        hits = sum(bool(dogs & shared) for dogs in held)
        out[name] = {"dogs": sum(any(c[p] for p in parts) for c in per.values()),
                     "shared_dogs": len(shared), "mapped_clips": len(held),
                     "clips_of_shared_dogs": hits,
                     "share": round(hits / len(held), 4) if held else None}
    return out


def agreement(rows, breed_of):
    """Labelled clips whose Barkopedia breed equals the DogSpeak breed of their dog."""
    labelled = [(label, next(iter(dogs))) for _, label, dogs in rows if label is not None]
    same = sum(label == breed_of[dog] for label, dog in labelled)
    return {"labelled_mapped_clips": len(labelled), "same_breed": same,
            "share": round(same / len(labelled), 4) if labelled else None}


def purity(rows):
    """Barkopedia dog numbers spanning several DogSpeak dogs, and the reverse."""
    to_s01, to_bark = defaultdict(set), defaultdict(set)
    for _, label, dogs in rows:
        if label is not None:
            to_s01[label] |= dogs
            for dog in dogs:
                to_bark[dog].add(label)
    return {"numbers_mapped": len(to_s01), "numbers_with_2_plus_dogspeak_dogs":
            sum(len(v) > 1 for v in to_s01.values()), "dogspeak_dogs_mapped": len(to_bark),
            "dogspeak_dogs_with_2_plus_numbers": sum(len(v) > 1 for v in to_bark.values())}


def inside(items):
    """Repeated SHA-256 values within one set, without DogSpeak."""
    groups = defaultdict(list)
    for split, label, digest, size in items:
        if digest and size >= MIN_BYTES:
            groups[digest].append((split, label))
    repeated = [g for g in groups.values() if len(g) > 1]
    return {"repeated_values": len(repeated), "clips_in_them": sum(map(len, repeated)),
            "values_under_2_plus_labels": sum(len({l for _, l in g if l is not None}) > 1
                                              for g in repeated),
            "values_in_train_and_held_out": sum({s for s, _ in g} >= {"train"} and
                                                bool({s for s, _ in g} & set(HELD_OUT))
                                                for g in repeated)}


def verdict(count, leak, agree):
    if count["all"]["matched_share"] < 0.01:
        return "byte-distinct from DogSpeak; leakage not answerable from hashes"
    held = sum(count[s]["matched"] for s in HELD_OUT) / sum(count[s]["eligible"] for s in HELD_OUT)
    if held < 0.01:
        return "reuses DogSpeak; leakage not answerable for the held-out part"
    if agree is not None and agree["share"] < 0.90:
        return "inconclusive: matched labels disagree"
    if leak["held_out"]["shared_dogs"]:
        return "does not hold dogs out; reuses DogSpeak"
    return "holds dogs out on the matched part; reuses DogSpeak"


def audit(folder):
    sounds, breed_of = reference(folder)
    items = {key: clips(folder, key) for key in SETS}
    out = {"dogspeak_sounds": len(sounds), "min_bytes": MIN_BYTES}
    for key, rows in items.items():
        count, unique = matches(rows, sounds), mapped(rows, sounds)
        leak = leakage(unique)
        agree = agreement(unique, breed_of) if key == "breed" else None
        out[key] = {"matches": count, "leakage": leak, "inside": inside(rows),
                    "verdict": verdict(count, leak, agree)}
        if agree:
            out[key]["c1_breed_agreement"] = agree
        if key == "individual":
            out[key]["c2_purity"] = purity(unique)
        out[key]["c4_robustness"] = {
            "a_ambiguous_under_each_dog": leakage(mapped(rows, sounds, each_dog=True)),
            "b_every_non_empty_clip": {"matches": matches(rows, sounds, 45)["all"],
                                       "leakage": leakage(mapped(rows, sounds, 45))},
            "c_at_least_5_clips_each_side": leakage(unique, min_side=5),
            "d_by_dogspeak_breed": {b: leakage([r for r in unique if breed_of[next(iter(r[2]))] == b])
                                    for b in sorted(set(breed_of.values()))}}
    eligible = {k: {c[2] for c in v if c[2] and c[3] >= MIN_BYTES} for k, v in items.items()}
    out["c3_between_sets"] = {f"{a}_and_{b}": len(eligible[a] & eligible[b])
                              for a, b in (("breed", "age"), ("breed", "individual"),
                                           ("age", "individual"))}
    return out


def explore(folder):
    """Exploratory, chosen after the audit had been run: what lies behind the counts."""
    sounds, breed_of = reference(folder)
    items = {key: clips(folder, key) for key in SETS}
    per = defaultdict(Counter)
    for split, _, dogs in mapped(items["breed"], sounds):
        per[next(iter(dogs))][split] += 1
    sizes = Counter(r["dog_id"] for r in s01.metadata(folder / "s01"))
    shared = [d for d, c in per.items() if c["train"] and (c["validation"] or c["test"])]
    ambiguous = [(split, frozenset(sounds[digest])) for split, _, digest, size in items["breed"]
                 if digest in sounds and size >= MIN_BYTES and len(sounds[digest]) > 1]
    numbers = defaultdict(Counter)
    for _, label, dogs in mapped(items["individual"], sounds):
        if label is not None:
            numbers[next(iter(dogs))][label] += 1
    in_breed_training = {c[2] for c in items["breed"] if c[0] == "train" and c[2]}
    return {
        "breed_shared_dogs": [{"breed": breed_of[d], "clips_by_split": dict(per[d]),
                               "dogspeak_clips": sizes[d]} for d in shared],
        "breed_dogs_train_only_held_out_only_any": [
            sum(c["train"] > 0 and c["train"] == sum(c.values()) for c in per.values()),
            sum(c["train"] == 0 for c in per.values()), len(per), len(sizes)],
        "breed_dogs_by_dogspeak_breed": {side: dict(sorted(Counter(
            breed_of[d] for d, c in per.items() if test(c)).items())) for side, test in
            (("train", lambda c: c["train"]), ("held_out", lambda c: c["validation"] + c["test"]))},
        "breed_ambiguous_clips": {"by_split": dict(Counter(s for s, _ in ambiguous)),
                                  "distinct_dog_sets": len({g for _, g in ambiguous}),
                                  "dogs_per_clip": sorted(len(g) for _, g in ambiguous)},
        "breed_unmatched_eligible_by_split": dict(Counter(
            c[0] for c in items["breed"] if c[2] and c[3] >= MIN_BYTES and c[2] not in sounds)),
        "individual_dogspeak_dogs_on_2_plus_numbers_clips": [
            sorted(c.values()) for c in numbers.values() if len(c) > 1],
        "clips_also_in_breed_training_by_split": {key: dict(Counter(
            c[0] for c in items[key] if c[2] and c[3] >= MIN_BYTES and c[2] in in_breed_training))
            for key in ("age", "individual")}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=("fetch", "audit", "explore"))
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    steps = {"fetch": fetch, "audit": audit, "explore": explore}
    print(json.dumps(steps[args.step](args.folder), indent=1))
