"""Generate synthetic WAV fixtures and evaluate a grouped audio baseline."""

import argparse
import csv
import hashlib
import json
import math
import random
import struct
import wave
from collections import Counter
from pathlib import Path
from statistics import mean

FIELDS = ("path", "label", "pet_id", "session_id", "background_id", "split", "species")
GROUPS = ("pet_id", "session_id", "background_id")
FIXTURE_LABELS = ("synthetic_low", "synthetic_mid", "synthetic_high")
RATE = 8000


def generate(root, *, species="dog"):
    if species not in ("dog", "cat"):
        raise ValueError("species must be dog or cat")
    root.mkdir(parents=True, exist_ok=True)
    manifest = root / "manifest.csv"
    if manifest.exists():
        raise ValueError("fixture manifest already exists")
    records = []
    for group in range(6):
        for category, label in enumerate(FIXTURE_LABELS):
            for replicate in range(2):
                rng = random.Random(group * 100 + category * 10 + replicate)
                pitch = (180, 420, 720)[category] + rng.randint(-25, 25)
                values = [
                    int(6000 * math.sin(2 * math.pi * pitch * i / RATE) + rng.uniform(-800, 800))
                    for i in range(2400)
                ]
                name = f"synthetic-{group}-{category}-{replicate}.wav"
                if (root / name).exists():
                    raise ValueError(f"fixture audio already exists: {name}")
                with wave.open(str(root / name), "wb") as audio:
                    audio.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
                    audio.writeframes(struct.pack(f"<{len(values)}h", *values))
                records.append(
                    (name, label, f"fixture-pet-{group}", f"session-{group}",
                     f"background-{group}", "train" if group < 4 else "test", species)
                )
    with manifest.open("x", encoding="utf-8", newline="") as stream:
        csv.writer(stream).writerows([FIELDS, *records])
    return manifest


def load_manifest(manifest):
    with manifest.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("invalid manifest columns")
        rows = list(reader)
    paths = set()
    split_groups = {split: {key: set() for key in GROUPS} for split in ("train", "test")}
    labels = {"train": set(), "test": set()}
    owners = {}
    species = set()
    for row in rows:
        if set(row) != set(FIELDS) or any(not row[key] or not row[key].strip() for key in FIELDS):
            raise ValueError("missing or invalid manifest field")
        if any(row[key] != row[key].strip() for key in FIELDS):
            raise ValueError("leading or trailing field whitespace")
        species.add(row["species"])
        split = row["split"]
        if split not in split_groups:
            raise ValueError("split must be train or test")
        raw = Path(row["path"])
        path = (manifest.parent / raw).resolve()
        if raw.is_absolute() or not path.is_relative_to(manifest.parent.resolve()):
            raise ValueError("audio paths must stay under the manifest directory")
        if path in paths:
            raise ValueError("duplicate audio path")
        paths.add(path)
        if not path.is_file():
            raise ValueError("missing audio file")
        owner = owners.setdefault(row["session_id"], row["pet_id"])
        if owner != row["pet_id"]:
            raise ValueError("a session cannot belong to multiple pets")
        labels[split].add(row["label"])
        for key in GROUPS:
            split_groups[split][key].add(row[key])
    if species not in ({"dog"}, {"cat"}):
        raise ValueError("one manifest must contain only one species: dog or cat")
    for key in GROUPS:
        if split_groups["train"][key] & split_groups["test"][key]:
            raise ValueError(f"group leakage: {key}")
    if labels["train"] != labels["test"] or len(labels["train"]) < 2:
        raise ValueError("both splits must contain every class, with at least two classes")
    return rows, sorted(labels["train"]), split_groups


def features(path):
    with wave.open(str(path), "rb") as audio:
        n = audio.getnframes()
        rate = audio.getframerate()
        if (audio.getnchannels(), audio.getsampwidth(), audio.getcomptype()) != (1, 2, "NONE"):
            raise ValueError("expected mono 16-bit PCM WAV")
        if not 1000 <= rate <= 192000 or not 32 <= n <= min(rate * 10, 500000):
            raise ValueError("unsupported WAV sample rate or duration")
        raw = audio.readframes(n)
    if len(raw) != 2 * n:
        raise ValueError("truncated audio")
    values = [x[0] / 32768.0 for x in struct.iter_unpack("<h", raw)]
    crossings = sum((a < 0) != (b < 0) for a, b in zip(values, values[1:]))
    vector = (crossings * rate / (n - 1) / 2000, math.sqrt(mean(v * v for v in values)))
    return vector, hashlib.sha256(struct.pack("<I", rate) + raw).digest()


def metrics(truth, predicted, labels):
    counts = Counter(zip(truth, predicted, strict=True))
    f1 = {}
    for label in labels:
        tp = counts[label, label]
        total = sum(counts[label, c] + counts[c, label] for c in labels)
        f1[label] = 2 * tp / total if total else 0.0
    return {
        "macro_f1": mean(f1.values()), "per_class_f1": f1,
        "confusion_actual_rows_predicted_columns":
            [[counts[a, b] for b in labels] for a in labels],
    }


def benchmark(manifest, *, data_kind):
    rows, labels, groups = load_manifest(manifest)
    observations = {"train": [], "test": []}
    audio_splits = {}
    for row in rows:
        vector, fingerprint = features(manifest.parent / row["path"])
        split = row["split"]
        if audio_splits.setdefault(fingerprint, split) != split:
            raise ValueError("audio leakage: identical PCM occurs in both splits")
        observations[split].append((row["label"], vector))
    train, test = observations["train"], observations["test"]
    centers = {}
    for label in labels:
        vectors = [v for name, v in train if name == label]
        centers[label] = tuple(mean(axis) for axis in zip(*vectors, strict=True))
    prediction = [
        min(labels, key=lambda c: sum((a - b) ** 2 for a, b in zip(v, centers[c], strict=True)))
        for _, v in test
    ]
    distribution = Counter(c for c, _ in train)
    majority = min(labels, key=lambda c: -distribution[c])
    truth = [c for c, _ in test]
    return {
        "data_kind": data_kind, "species": rows[0]["species"], "label_order": labels,
        "train_records": len(train), "test_records": len(test),
        "group_counts": {
            split: {key: len(values) for key, values in keys.items()}
            for split, keys in groups.items()
        },
        "nearest_centroid": metrics(truth, prediction, labels),
        "majority": {"predicted_label": majority, **metrics(truth, [majority] * len(test), labels)},
        "limitation": "Fixture scores are not evidence about animals. Supplied group IDs are not independently verified.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    synth = commands.add_parser("generate")
    synth.add_argument("directory", type=Path)
    synth.add_argument("--species", choices=("dog", "cat"), default="dog")
    evaluate = commands.add_parser("benchmark")
    evaluate.add_argument("manifest", type=Path)
    evaluate.add_argument("--data-kind", required=True, choices=["synthetic", "user-supplied"])
    args = parser.parse_args()
    try:
        if args.command == "generate":
            print(generate(args.directory, species=args.species))
        else:
            print(json.dumps(benchmark(args.manifest, data_kind=args.data_kind), indent=2))
    except (ValueError, OSError, wave.Error, EOFError) as error:
        parser.exit(2, f"error: {error}\n")


if __name__ == "__main__":
    main()
