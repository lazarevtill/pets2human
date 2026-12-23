"""Fetch the open-licence iNaturalist dog sounds of #70's frozen query, for T-9's recorder background test on dogs.

    python -m experiments.inat_dog_sounds_fetch CACHE_DIR    # from the repository root

Query (as #70): taxon 47144 without dingo 924041, sounds=true, created_d2=2026-12-22, read with #70's fetch_inat.
Writes CACHE_DIR/observations/page_NNN.json (raw API replies), CACHE_DIR/sounds/<sound id>.<ext> and the private
CACHE_DIR/sounds_manifest.tsv in the column layout experiments.inat_background_recorder reads. Only sounds with a
file and their own CC0, CC BY, CC BY-NC, CC BY-SA or CC BY-NC-SA licence are fetched, about 1 per second. A file
already in sounds/ is kept (a rerun resumes); a file the server refuses is left out of the manifest and counted.
Only the sound file, its licence and credit, the recorder account and observed_on are kept; no descriptions.
The cache is private (logins, dates, file IDs): nothing from it goes into Git.
"""

import csv
import hashlib
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

from experiments.archive_dog_audit import fetch_inat

OPEN = {"cc0", "cc-by", "cc-by-nc", "cc-by-sa", "cc-by-nc-sa"}
COLUMNS = ["sound_file", "bytes", "sha256", "sound_id", "sound_license", "sound_attribution", "observation_id",
           "observer_login", "observed_on", "source_url"]


def eligible(observations):
    """One row per open-licence sound with an https file; a sound on several observations keeps the first."""
    rows, seen = [], set()
    for o in observations:
        for s in o.get("sounds") or []:
            sid, url = int(s["id"]), s.get("file_url") or ""
            if s.get("license_code") not in OPEN or urlparse(url).scheme != "https" or sid in seen:
                continue
            seen.add(sid)
            ext = re.fullmatch(r".*\.([a-z0-9]{1,5})", urlparse(url).path.lower())
            rows.append({"sound_file": f"sounds/{sid}.{ext.group(1) if ext else 'bin'}", "url": url,
                         "sound_id": sid, "sound_license": s["license_code"],
                         "sound_attribution": s.get("attribution") or "", "observation_id": int(o["id"]),
                         "observer_login": (o.get("user") or {}).get("login") or "",
                         "observed_on": o.get("observed_on") or "",
                         "source_url": f"https://www.inaturalist.org/observations/{int(o['id'])}"})
    return rows


def main(cache):
    cache = Path(cache)
    (cache / "observations").mkdir(parents=True, exist_ok=True)
    (cache / "sounds").mkdir(exist_ok=True)
    pages = []

    def save(body):
        pages.append(body)
        (cache / "observations" / f"page_{len(pages):03d}.json").write_bytes(body)

    observations, _ = fetch_inat(save)
    rows, missing = eligible(observations), []
    for r in rows:
        path = cache / r["sound_file"]
        if not path.exists():
            got = subprocess.run(["curl", "-fsSL", "--retry", "5", "--proto", "=https", "--proto-redir", "=https",
                                  "--max-time", "600", "-o", str(path), r["url"]])
            time.sleep(1.0)
            if got.returncode or not path.exists() or not path.stat().st_size:  # curl 8.14 with --retry exits 0 on 403
                path.unlink(missing_ok=True)
                missing.append(r)
                continue
        data = path.read_bytes()
        r["bytes"], r["sha256"] = len(data), hashlib.sha256(data).hexdigest()
    with open(cache / "sounds_manifest.tsv", "w", newline="") as f:
        w = csv.DictWriter(f, COLUMNS, delimiter="\t", extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(sorted((r for r in rows if r not in missing), key=lambda r: r["sound_id"]))
    print(f"{len(observations)} observations; {len(rows)} open-licence sounds, {len(missing)} refused")


if __name__ == "__main__":
    main(sys.argv[1])
