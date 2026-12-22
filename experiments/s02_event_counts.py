"""Recount the S02 support quoted in the T-6 event-split plan, without reading any audio.

Usage: python -I experiments/s02_event_counts.py DATA_DIR
DATA_DIR holds Zenodo 23806945 files 03, 04 and 05 under those short names. Only archive
member names, the reviewed annotation tables and the metadata are read. Prints aggregate
counts only: no file names, dog codes, names or dates.
"""

import csv
import hashlib
import io
import json
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

DIGESTS = {  # SHA-256 and MD5 pinned in research/runs/2026-12-22-s02-event-split-inflation.md
    "03": ("339465a8754e5ad85356e1221a244135b54d7ada19acf5b7ba908c5aa4c61389",
           "655f4ea80ebdc1c2cd5ac0c7eee4b5d3"),
    "04": ("01ba1940480263c3ebf11c692e59e68cbfa63c7b0f5469a0e616e51b7067cdb5",
           "d6905fd9a6db21afa96b91a3d58a311d"),
    "05": ("20cab75f0109f846555cb395f4b485fba70c33d3c006b492fc3dbdea8888546e",
           "21081dc58e2d158512462b768ec0b2e7"),
}
CLASSES = ("Pant", "Growl", "Grunt", "Other")
WINDOW = Decimal("0.3")


def check_digests(root):
    for name, expected in DIGESTS.items():
        with (root / name).open("rb") as file:
            sha = hashlib.file_digest(file, "sha256")
            file.seek(0)
            md5 = hashlib.file_digest(file, "md5")
        if (sha.hexdigest(), md5.hexdigest()) != expected:
            raise ValueError(f"Checksum mismatch on input {name}")


def members(archive, suffix):
    paths = [p for p in archive.namelist() if p.endswith(suffix) and not p.startswith("__MACOSX/")]
    index = {Path(p).stem: p for p in paths}
    if len(index) != len(paths):
        raise ValueError("Duplicate archive member")
    return index


def count(root):
    with (root / "05").open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file, delimiter=";"))
    meta = {Path(r["Audio_file"]).stem: r for r in rows}
    with ZipFile(root / "03") as audio:
        wavs = members(audio, ".wav")
    labels, events = Counter(), []
    with ZipFile(root / "04") as archive:
        tables = members(archive, ".Table")  # reviewed (second-layer) tables
        if len(meta) != len(rows) or not set(meta) == set(wavs) == set(tables):
            raise ValueError("Recordings, metadata rows and reviewed tables do not match")
        for stem, path in tables.items():
            row = meta[stem]
            text = archive.read(path).decode("utf-8-sig")
            for event in csv.DictReader(io.StringIO(text), delimiter="\t"):
                if event["tier"] != "calls":
                    continue
                label = event["text"].strip()  # also strips a trailing non-breaking space
                labels[label] += 1
                if label in CLASSES:
                    onset, offset = Decimal(event["tmin"]), Decimal(event["tmax"])
                    events.append((label, stem, row["ID_dog"], row["Recording_date"],
                                   offset - onset < WINDOW,
                                   onset + WINDOW > Decimal(row["Total_duration-s"])))

    def spread(subset):
        return {"events": len(subset), "sessions": len({e[1] for e in subset}),
                "dogs": len({e[2] for e in subset}), "dates": len({e[3] for e in subset}),
                "shorter_than_window": sum(e[4] for e in subset)}

    return {
        "inputs": {"wavs": len(wavs), "metadata_rows": len(rows), "reviewed_tables": len(tables)},
        "sessions": len(meta), "dogs": len({r["ID_dog"] for r in rows}),
        "dates": len({r["Recording_date"] for r in rows}),
        "cardioid_sessions": sum("cardioid" in r["Microphone"].lower() for r in rows),
        "calls_labels": dict(labels.most_common()),
        "eligible": spread(events),
        "classes": {c: spread([e for e in events if e[0] == c]) for c in CLASSES},
        "windows_past_end": sum(e[5] for e in events),
    }


def main(argv):
    if len(argv) != 2:
        raise SystemExit(__doc__)
    root = Path(argv[1])
    check_digests(root)
    print(json.dumps(count(root), indent=2))


if __name__ == "__main__":
    main(sys.argv)
