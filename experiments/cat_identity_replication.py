"""Could the van Toor et al. (2025) cat clips support a cross-recording identity test?

Counts file names, sizes and content hashes only. It opens no audio and prints no file name
or cat code.

    curl -o TREE.json "https://api.github.com/repos/aster-droide/feline-age-prediction/git/trees/COMMIT?recursive=1"
    python -m experiments.cat_identity_replication TREE.json

COMMIT is the constant below. Upstream documents the names in perch_extraction/tf_hub.py as
age-cat_id-gender(recordingCount)-context-meowCount. Its consent letter gives each contributor
one number, so the digits of a cat code are read as the contributor and the letters as the cat.
"""
import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict

COMMIT = "3d02295bef1500d2b2500a124596f77010181391"
FOLDER = "dataset/raw_audio/AudioCropped/"
NAME = re.compile(
    r"(?P<age>\d+(?:\.\d+)?)Y(?:-\d+(?:week|wks|month))?-(?P<number>\d{3})(?P<letters>[A-Z]+)"
    r"(?:[-_][MFX](?P<recording>\d*))?(?:[- ].*)?\.wav")


def load(tree):
    """One row per cropped clip. The looped copies repeat these clips and are ignored."""
    if tree.get("truncated"):
        raise ValueError("GitHub truncated the listing; counts would be wrong")
    rows = []
    for item in tree["tree"]:
        if item["type"] != "blob" or not item["path"].startswith(FOLDER):
            continue
        match = NAME.fullmatch(item["path"][len(FOLDER):])
        if not match:
            raise ValueError("a clip name does not follow the documented pattern")
        rows.append({**match.groupdict(), "cat": match["number"] + match["letters"],
                     "path": item["path"], "size": item["size"], "sha": item["sha"]})
    if not rows:
        raise ValueError("no cropped clips in this listing")
    return rows


def audit(rows):
    cats, owners_of = defaultdict(list), defaultdict(set)
    for row in rows:
        cats[row["cat"]].append(row)
        owners_of[row["sha"]].add(row["cat"])
    recordings = {cat: Counter(r["recording"] for r in own if r["recording"])
                  for cat, own in cats.items()}
    repeated = {cat for cat, count in recordings.items() if len(count) > 1}
    # Two letters mark two cats that were not told apart. The paper pools litters under one code.
    pooled = {cat for cat in repeated if len(cat) > 4}
    kittens = {cat for cat in repeated - pooled if all(float(r["age"]) == 0 for r in cats[cat])}
    usable = sorted(repeated - pooled - kittens,
                    key=lambda cat: (-sum(recordings[cat].values()), -len(recordings[cat]), cat))
    contributors = Counter(cats[cat][0]["number"] for cat in usable)
    sizes = sorted(row["size"] for row in rows)
    listing = "\n".join(sorted(f"{r['path']} {r['size']} {r['sha']}" for r in rows))
    return {
        "clips": len(rows),
        "listing_sha256": hashlib.sha256(listing.encode()).hexdigest(),
        "cat_codes": len(cats),
        "contributor_numbers": len({row["number"] for row in rows}),
        "cat_codes_with_10_or_more_clips": sum(len(own) >= 10 for own in cats.values()),
        "clips_without_recording_number": sum(not row["recording"] for row in rows),
        "cat_codes_without_any_recording_number": sum(not count for count in recordings.values()),
        "cat_codes_with_2_or_more_recordings": len(repeated),
        "excluded_unseparated_pairs": len(pooled),
        "excluded_kitten_codes": len(kittens),
        "usable_cats": len(usable),
        "usable_clips": sum(sum(recordings[cat].values()) for cat in usable),
        "usable_recordings": sum(len(recordings[cat]) for cat in usable),
        "usable_contributors": len(contributors),
        "contributors_with_2_or_more_usable_cats": sum(n > 1 for n in contributors.values()),
        "usable_cats_with_2_clips_in_each_of_2_recordings": sum(
            sum(n > 1 for n in recordings[cat].values()) > 1 for cat in usable),
        "usable_cat_table": {f"C{i:02d}": {"clips": sum(recordings[cat].values()),
                                           "recordings": len(recordings[cat])}
                             for i, cat in enumerate(usable, 1)},
        "identical_files_under_two_cat_codes": sum(len(owners) > 1 for owners in owners_of.values()),
        "cat_codes_with_two_ages": sum(len({r["age"] for r in own}) > 1 for own in cats.values()),
        "file_bytes_5_50_95_percent": [sizes[int(q * (len(sizes) - 1))] for q in (.05, .5, .95)],
    }


def main():
    parser = argparse.ArgumentParser(description="Audit from file names, sizes and hashes only.")
    parser.add_argument("tree", help="GitHub tree listing saved as JSON")
    with open(parser.parse_args().tree, encoding="utf-8") as stream:
        tree = json.load(stream)
    if tree["sha"] != COMMIT:
        raise SystemExit(f"listing is not for commit {COMMIT}")
    print(json.dumps(audit(load(tree)), indent=2))


if __name__ == "__main__":
    main()
