"""Verify the four Zenodo 23806945 inputs without extracting archives."""

import csv
import hashlib
import io
import random
import re
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import soundfile as sf

SEED = 20261221
RATE = 48_000
FRAME = RATE // 50
SPLITS = ("development", "validation", "test")
EXPECTED = [(2, 2, 3, 141), (2, 3, 5, 296), (7, 12, 22, 857)]
MD5 = {
    "03": "655f4ea80ebdc1c2cd5ac0c7eee4b5d3",
    "04": "d6905fd9a6db21afa96b91a3d58a311d",
    "05": "21081dc58e2d158512462b768ec0b2e7",
    "07": "6b4e5ef1655379419db3ac5448d61687",
}


@dataclass
class Session:
    day: str
    dog: int
    wav: str
    pants: list
    humans: list


def members(archive, suffix):
    paths = [p for p in archive.namelist()
             if p.endswith(suffix) and not p.startswith("__MACOSX/")]
    index = {Path(p).stem: p for p in paths}
    if len(paths) != 30 or len(index) != 30:
        raise ValueError("Unexpected number of unique archive members")
    return index


def events(table, frames):
    seen, pants, humans = set(), [], []
    for row in csv.DictReader(io.StringIO(table.decode("utf-8-sig")), delimiter="\t"):
        start, end = (int(Decimal(row[k]) * 1_000_000) for k in ("tmin", "tmax"))
        key = row["tier"], row["text"].strip()
        if not 0 <= start < end or end * RATE > frames * 1_000_000:
            raise ValueError("Annotation outside decoded session")
        event = (start, end)
        if (key, event) in seen:
            raise ValueError("Duplicate annotation")
        seen.add((key, event))
        if key == ("calls", "Pant"):
            pants.append(event)
        elif key == ("noise", "Human"):
            humans.append(event)
    pants.sort()
    if not pants or any(a[1] > b[0] for a, b in zip(pants, pants[1:])):
        raise ValueError("Missing or overlapping pant references")
    return pants, humans


def windows(samples):
    """Unit centered RMS vectors. Dot products give Pearson correlations."""
    frames = samples[:len(samples) // FRAME * FRAME].reshape(-1, FRAME)
    rms = np.sqrt(np.mean(frames ** 2, axis=1))
    chunks = np.lib.stride_tricks.sliding_window_view(rms, 250)[::50]
    centered = chunks - chunks.mean(axis=1, keepdims=True)
    norms = np.linalg.norm(centered, axis=1)
    if (norms == 0).any():
        raise ValueError("Constant envelope needs inspection")
    return centered / norms[:, None]


def decode(archive, path):
    with archive.open(path) as file:
        audio, rate = sf.read(file, always_2d=True)
    if rate != RATE or not np.isfinite(audio).all():
        raise ValueError("Unexpected rate or invalid audio")
    return audio.mean(axis=1)


def audit(root):
    for name, expected in MD5.items():
        with (root / name).open("rb") as file:
            if hashlib.file_digest(file, "md5").hexdigest() != expected:
                raise ValueError(f"Release checksum mismatch on input {name}")

    sessions, fingerprints = [], []
    dates, keys, hashes = {}, set(), set()
    peak = -1.0
    with ZipFile(root / "03") as audio, ZipFile(root / "04") as tables:
        wavs, labels = members(audio, ".wav"), members(tables, ".Table")
        with (root / "05").open(encoding="utf-8-sig", newline="") as file:
            for row in csv.DictReader(file, delimiter=";"):
                dog, number = int(row["ID_dog"]), int(row["Session"])
                day, stem = row["Recording_date"], Path(row["Audio_file"]).stem
                if not re.fullmatch(f"P-{dog:02d}-[GS]-P_{number}", stem):
                    raise ValueError("Session code mismatch")
                if (dog, number) in keys or not day or dates.setdefault(dog, day) != day:
                    raise ValueError("Duplicate session or ambiguous date grouping")
                keys.add((dog, number))
                samples = decode(audio, wavs[stem])
                pants, humans = events(tables.read(labels[stem]), len(samples))
                sessions.append(Session(day, dog, wavs[stem], pants, humans))
                digest = hashlib.sha256(samples).digest()
                if digest in hashes:
                    raise ValueError("Exact repeat")
                hashes.add(digest)
                vectors = windows(samples)
                for previous in fingerprints:
                    peak = max(peak, float((vectors @ previous.T).max()))
                if peak >= 0.995:
                    raise ValueError("Possible reused audio")
                fingerprints.append(vectors)

    days = sorted(set(dates.values()))
    random.Random(SEED).shuffle(days)
    groups = [[s for s in sessions if s.day in subset]
              for subset in (days[:2], days[2:4], days[4:])]
    counts = [(len({s.day for s in g}), len({s.dog for s in g}), len(g),
               sum(len(s.pants) for s in g)) for g in groups]
    if counts != EXPECTED:
        raise ValueError("Unexpected split coverage")
    summary = {"sessions": len(hashes), "windows": sum(map(len, fingerprints)),
               "max_cross_session_r": round(peak, 6)}
    return dict(zip(SPLITS, groups)), summary
