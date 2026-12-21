"""Does a random clip split overstate breed recognition on unheard dogs in DogSpeak?
Plan: research/runs/2026-12-21-dogspeak-split-inflation.md

    python -m experiments.dogspeak_split_audit copies DIR   # byte-identical files, no audio needed
    python -m experiments.dogspeak_split_audit fetch DIR    # sampled clips; see the source gap first
    python -m experiments.dogspeak_split_audit audit DIR    # counts only, no model

DIR stays outside Git. Printed output is aggregate only; no dog or file name appears.
"""

import argparse
import csv
import hashlib
import json
import random
import re
import wave
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median
from urllib.error import HTTPError
from urllib.request import urlopen

REVISION = "34c9047dcff6744700ce772d6acb313884ba8b14"
METADATA_SHA256 = "558bcba08d3fd4f21a89a1e7e8be2937637a5826cf59b37886c914453bb6ef05"
SOURCE = f"https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset/resolve/{REVISION}/"
TREE = ("https://huggingface.co/api/datasets/ArlingtonCL2/DogSpeak_Dataset/tree/"
        f"{REVISION}/dogspeak_released")
SEED, CLIPS, SPARE = 20261221, 20, 6
RATE, MIN_SECONDS = 16000, 0.2
NAME = re.compile(r"(\d+)_[a-z_ ]+_[MF]_(dog_\d+)\.wav")


def sample(rows):
    """Up to CLIPS + SPARE randomly ordered clips for every dog with at least CLIPS."""
    dogs = defaultdict(list)
    for row in rows:
        dogs[row["dog_id"]].append(row)
    rng, chosen = random.Random(SEED), {}
    for dog in sorted(dogs):
        clips = sorted(dogs[dog], key=lambda r: r["filename"])
        rng.shuffle(clips)
        if len(clips) >= CLIPS:
            chosen[dog] = clips[:CLIPS + SPARE]
    return chosen


def metadata(folder):
    folder.mkdir(parents=True, exist_ok=True)
    download("metadata.csv", folder / "metadata.csv")
    raw = (folder / "metadata.csv").read_bytes()
    if hashlib.sha256(raw).hexdigest() != METADATA_SHA256:
        raise ValueError("metadata.csv is not the pinned version")
    return list(csv.DictReader(raw.decode().splitlines()))


def download(remote, target):
    if not target.exists():
        with urlopen(SOURCE + remote, timeout=60) as reply:
            data = reply.read()
        partial = target.with_suffix(".part")
        partial.write_bytes(data)
        partial.rename(target)


def download_clip(name, folder):
    """dog_7 is stored in two folders, and neither metadata nor file name says which."""
    dog = NAME.fullmatch(name)[2]
    for parent in ("dog_7a", "dog_7b") if dog == "dog_7" else (dog,):
        try:
            return download(f"dogspeak_released/{parent}/{name}", folder / "clips" / name)
        except HTTPError as error:
            if error.code != 404 or parent != "dog_7a":
                raise


def fetch(folder):
    (folder / "clips").mkdir(parents=True, exist_ok=True)
    names = [r["filename"] for clips in sample(metadata(folder)).values() for r in clips]
    with ThreadPoolExecutor(24) as pool:
        list(pool.map(lambda n: download_clip(n, folder), names))
    return {"clips_present": len(names)}


def listing(folder):
    """Published SHA-256 and size of every clip, read from the file listing, not the audio."""
    saved = folder / "files.csv"
    if not saved.exists():
        def pages(parent):
            url, found = f"{TREE}/{parent}?limit=1000", []
            while url:
                with urlopen(url, timeout=60) as reply:
                    found += json.load(reply)
                    after = re.search(r'<([^>]+)>; rel="next"', reply.headers.get("Link") or "")
                url = after and after[1]
            # the release holds an empty file, which has only a Git object ID
            return [(f["path"].split("/")[-1], f.get("lfs", f)["oid"], f["size"]) for f in found]
        dogs = {r["dog_id"] for r in metadata(folder)} - {"dog_7"} | {"dog_7a", "dog_7b"}
        with ThreadPoolExecutor(8) as pool:
            files = sorted(f for page in pool.map(pages, sorted(dogs)) for f in page)
        with saved.open("w", newline="") as stream:
            csv.writer(stream).writerows(files)
    with saved.open(newline="") as stream:
        return [(name, digest, int(size)) for name, digest, size in csv.reader(stream)]


def copies(rows, files):
    """Count byte-identical clips of at least MIN_SECONDS and the labels they disagree on."""
    about = {r["filename"]: r for r in rows}
    if about.keys() != {f[0] for f in files} or len(files) != len(rows):
        raise ValueError("file listing and metadata disagree")
    clips, groups = Counter(r["dog_id"] for r in rows), defaultdict(list)
    for name, digest, size in files:
        if size - 44 >= 2 * MIN_SECONDS * RATE:
            groups[digest].append(about[name])
    groups = [g for g in groups.values() if len(g) > 1]
    across = [g for g in groups if len({r["dog_id"] for r in g}) > 1]

    def differ(key):
        return sum(len({r[key] for r in g}) > 1 for g in across)
    return {"clips": len(files), "copied_sounds": len(groups), "clips_in_them": sum(map(len, groups)),
            "copied_sounds_across_dogs": len(across), "clips_across_dogs": sum(map(len, across)),
            "dogs_sharing_a_sound": len({r["dog_id"] for g in across for r in g}),
            "most_dogs_on_one_sound": max((len({r["dog_id"] for r in g}) for g in across), default=0),
            "across_dogs_with_different_breeds": differ("breed"),
            "across_dogs_with_different_sexes": differ("sex"),
            "across_dogs_joining_under_100_and_100_plus_clip_dogs":
                sum(len({clips[r["dog_id"]] < 100 for r in g}) > 1 for g in across)}


def read(path):
    with wave.open(str(path)) as audio:
        if audio.getparams()[:3] != (1, 2, RATE):
            raise ValueError("expected mono 16-bit 16 kHz audio")
        return audio.readframes(audio.getnframes())


def admit(folder):
    """First CLIPS usable clips per dog: long enough, not silent, PCM unique in the sample."""
    chosen = sample(metadata(folder))
    pcm = {r["filename"]: read(folder / "clips" / r["filename"])
           for clips in chosen.values() for r in clips}
    copies, dropped, rows = Counter(pcm.values()), Counter(), []
    for dog, clips in chosen.items():
        good = []
        for r in clips:
            x = pcm[r["filename"]]
            reason = ("too_short" if len(x) < 2 * MIN_SECONDS * RATE else "silent" if not any(x)
                      else "repeated_pcm" if copies[x] > 1 else None)
            if reason:
                dropped[reason] += 1
            else:
                good.append((r["breed"], r["sex"], dog, int(NAME.fullmatch(r["filename"])[1]), x))
        if len(good) < CLIPS:
            dropped["dogs_left_short"] += 1
        else:
            rows += good[:CLIPS]
    return rows, dict(dropped)


def audit(folder):
    rows, dropped = admit(folder)
    seconds = [len(r[4]) / 2 / RATE for r in rows]
    return {"dogs": len(rows) // CLIPS, "clips": len(rows), "dropped": dropped,
            "dogs_by_breed_and_sex": {" / ".join(k): v // CLIPS for k, v in
                                      sorted(Counter(r[:2] for r in rows).items())},
            "seconds_min_median_max": [round(f(seconds), 2) for f in (min, median, max)]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=("fetch", "audit", "copies"))
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    steps = {"fetch": fetch, "audit": audit, "copies": lambda d: copies(metadata(d), listing(d))}
    print(json.dumps(steps[args.step](args.folder), indent=1))
