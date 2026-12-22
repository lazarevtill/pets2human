"""T-73: among café cats, is surprise at a moved voice larger for the owner's voice than for a
familiar cat's call? Frozen plan: research/runs/2026-12-22-ext-owner-voice-cafe.md

    python -m experiments.owner_voice_cafe SUPPLEMENT_DIR

SUPPLEMENT_DIR holds S1-S3 Tables (s001-s003 .docx) and S1-S4 Data (s008-s011 .csv) of
10.1371/journal.pone.0257611, kept outside Git. Standard library only. The script runs the frozen
audit A1-A7. It never keeps the rating or latency columns, so it cannot score the question.
The primary statistic is implemented below and tested on synthetic data only. The JSON is
aggregate only: no cat codes, ages or rows.
"""

import argparse
import csv
import hashlib
import io
import json
import random
import statistics
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path

SEED, N_BOOT = 20261222, 10_000
SHA256 = {
    "s001.docx": "c2cfc6b7ee37408fe935ce678eb4a9b73f910216e15b73ca505b3b188b0b89d5",
    "s002.docx": "1db67c7cbe0fd67a56c7aeaa0c891af22fa70a0367c9c6b8d462ed6e6ea8d28c",
    "s003.docx": "918beae908030f396e352d5b403fef7c009a97f2e4e487a09b3d608adbddd324",
    "s008.csv": "1451d8fd41f691f6739ef86d57308e427aa6a8a015c14cfa72a3e7f810b47d8b",
    "s009.csv": "5bc1b5114cc1c62f68026f8f15e499b66ff1840f06ae5322e1b0812857fa1e68",
    "s010.csv": "5c681e1fc121013efc9a6122d17e22fe8667ec3e102994d962df5ecdf96cf8ce",
    "s011.csv": "6aaa94ee1eac1b88e55870ca3978a9e99df0f4396243dd65aa4852c58995249d",
}
# experiment -> (subject table, rating file); S2 Data holds Experiment 3 and S3 Data Experiment 2
FILES = {1: ("s001.docx", "s008.csv"), 2: ("s002.docx", "s010.csv"), 3: ("s003.docx", "s009.csv")}
# Paper, Analysis sections: cats, stated clip total, and clips per (sound, position)
PAPER = {1: (50, 82, {"same/same": 20, "diff/same": 22, "same/diff": 21, "diff/diff": 19}),
         2: (45, 82, {"same/same": 21, "diff/same": 21, "same/diff": 21, "diff/diff": 19}),
         3: (47, 83, {"same/same": 22, "diff/same": 21, "same/diff": 20, "diff/diff": 21})}
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _read(folder, name, verify):
    raw = next(Path(folder).glob("*" + name)).read_bytes()
    if verify and hashlib.sha256(raw).hexdigest() != SHA256[name]:
        raise ValueError(f"{name} is not the pinned file")
    return raw


def subject_table(raw):
    """First table of a subject .docx: id, housing or café letter, experiments joined, error note."""
    root = ET.fromstring(zipfile.ZipFile(io.BytesIO(raw)).read("word/document.xml"))
    rows = [["".join(t.text or "" for t in c.iter(W + "t")).strip() for c in r.findall(W + "tc")]
            for r in next(root.iter(W + "tbl")).findall(W + "tr")][1:]
    return [{"id": r[0].lower(), "home": r[3], "joined": set(r[4].replace(" ", "").split(",")),
             "error": r[5]} for r in rows]  # age and sex are not kept


def design_rows(raw, cat_col, keep):
    """CSV rows reduced to design columns; the outcome column is dropped on read."""
    rows = csv.DictReader(raw.decode("utf-8-sig").splitlines())
    return [{k: row[k].strip().lower() for k in keep} | {"cat": row[cat_col].strip().lower()}
            for row in rows]


def trials(rows):
    """cat -> {order: (sound, majority position)}; robust to one mislabeled rater row."""
    out = {}
    for (cat, order), labels in _group(rows, lambda r: (r["cat"], r["order"])).items():
        sound = Counter(r["sound"] for r in labels).most_common(1)[0][0]
        position = Counter(r["position"] for r in labels).most_common(1)[0][0]
        out.setdefault(cat, {})[order] = (sound, position)
    return out


def _group(rows, key):
    out = {}
    for row in rows:
        out.setdefault(key(row), []).append(row)
    return out


def eligible(cat_trials):
    """Same-sound cat with both a same-place and a new-place trial."""
    labels = list(cat_trials.values())
    return (len(labels) == 2 and {s for s, _ in labels} == {"same"}
            and {p for _, p in labels} == {"same", "diff"})


def best_renumbering(table, one_trial_ids):
    """Map rating IDs in numeric order onto table rows with one row dropped; score trial loss.
    Returns (fewest mismatches, dropped rows that reach it, mapping at the first such row)."""
    ids = sorted(one_trial_ids, key=lambda i: int(i[1:]))
    best = None
    for drop in range(len(table)):
        kept = [row for k, row in enumerate(table) if k != drop]
        miss = sum(bool(row["error"]) != one_trial_ids[i] for row, i in zip(kept, ids))
        if best is None or miss < best[0]:
            best = [miss, [drop], dict(zip(ids, kept))]
        elif miss == best[0]:
            best[1].append(drop)
    return tuple(best)


def audit(folder, verify=True):
    tables = {e: subject_table(_read(folder, t, verify)) for e, (t, _) in FILES.items()}
    ratings = {e: design_rows(_read(folder, r, verify), "catID", ("ID", "sound", "position", "order"))
               for e, (_, r) in FILES.items()}
    latency = design_rows(_read(folder, "s011.csv", verify), "n", ("exp", "sound", "location", "order"))
    out = {}
    for e in FILES:
        rows, table = ratings[e], tables[e]
        tr = trials(rows)
        clips = Counter(f"{s}/{p}" for t in tr.values() for s, p in t.values())
        cats_paper, total_paper, clips_paper = PAPER[e]
        clip_keys = _group(rows, lambda r: (r["cat"], r["sound"], r["position"]))
        one = {c: len(t) == 1 for c, t in tr.items()}
        same_name = [c for c in one if c in {row["id"] for row in table}]
        by_id = {row["id"]: row for row in table}
        homes = Counter(row["home"] for row in table)
        lat_raw = {r["cat"] for r in latency if r["exp"] == f"exp{e}"}
        # the latency file codes Experiments 2 and 3 as the rating code plus a constant suffix
        suffix = {c[-2:] for c in lat_raw}
        lat_ids = {c[:-2] for c in lat_raw} if len(suffix) == 1 and not lat_raw & set(tr) else lat_raw
        entry = {
            "A1_cats": len(tr), "A1_cats_paper": cats_paper, "A1_trials_by_order": sum(map(len, tr.values())),
            "A1_clips_by_sound_position": len(clip_keys), "A1_clips_paper_stated": total_paper,
            "A1_clips_paper_sum_of_conditions": sum(clips_paper.values()), "A1_trials_by_sound_position": dict(sorted(clips.items())),
            "A1_trials_by_sound_position_paper": clips_paper, "A1_rater_rows": len(rows),
            "A1_raters": len({r["ID"] for r in rows}), "A1_table_rows": len(table),
            "A2_table_home_values": dict(sorted(homes.items())),
            "A2_cafe_letter_given": all(len(h) == 1 for h in homes),
            "A3_one_trial_cats_in_ratings": sum(one.values()),
            "A3_table_cats_with_error_note": sum(bool(row["error"]) for row in table),
            "A3_rating_ids_found_in_table": len(same_name),
            "A3_same_name_trial_loss_agreement": sum(bool(by_id[c]["error"]) == one[c] for c in same_name),
            "A5_rater_rows_per_clip": dict(sorted(Counter(str(len(v)) for v in clip_keys.values()).items())),
            "A5_cats_with_two_clips_under_one_order": sum(
                len({k[1:] for k in clip_keys if k[0] == c}) == 2 and len(t) == 1 for c, t in tr.items()),
            "A6_eligible_cats": sum(eligible(t) for t in tr.values()),
            "A7_latency_rows": sum(r["exp"] == f"exp{e}" for r in latency), "A7_latency_cats": len(lat_ids),
            "A7_latency_codes_match_ratings_as_written": len(lat_raw & set(tr)),
            "A7_latency_code_suffix_stripped": lat_ids is not lat_raw,
            "A7_latency_cats_missing_from_ratings": len(lat_ids - set(tr)),
            "A7_rated_cats_missing_from_latency": len(set(tr) - lat_ids),
        }
        renum = best_renumbering(table, one) if len(table) == len(one) + 1 else None
        if renum:
            miss, drops, mapping = renum
            entry["A3_renumbered_mismatches"], entry["A3_renumbered_ties"] = miss, len(drops)
            # corroboration: the dropped row should sit where the one cat with latency but no
            # ratings falls when all codes are put in numeric order
            codes = sorted(set(tr) | lat_ids, key=lambda i: int(i[1:]))
            gap = [k for k, c in enumerate(codes) if c not in tr]
            entry["A3_dropped_row_is_latency_only_cat"] = len(codes) == len(table) and gap == drops
            elig = Counter(mapping[c]["home"] for c, t in tr.items() if eligible(t))
            entry["A6_eligible_by_home_inferred"] = dict(sorted(elig.items()))
        if entry["A2_cafe_letter_given"]:
            entry["A6_eligible_by_cafe"] = dict(sorted(Counter(
                by_id.get(c, {"home": "not in table"})["home"] for c, t in tr.items() if eligible(t)).items()))
        for other in FILES:
            if other != e:
                entry[f"A4_table_cats_listing_exp{other}"] = sum(str(other) in row["joined"] for row in table)
        out[f"exp{e}"] = entry
    shared = sorted({row["home"] for row in tables[2] if "1" in row["joined"]})
    out["A4_cafes_in_exp2_with_cats_from_exp1"] = len(shared)
    # five Experiment 1 cafés, from the paper
    out["A4_max_cafes_in_union"] = 5 + len({row["home"] for row in tables[2]}) - len(shared)
    out["A4_cross_experiment_id"] = any({r["id"] for r in tables[1]} & {r["id"] for r in tables[2]})
    blocked = not out["exp1"]["A2_cafe_letter_given"]
    out["primary"] = ("blocked: Experiment 1 names no café per cat (stop rule); ratings and "
                      "latencies not read") if blocked else "not run by this script"
    return out


def primary(cats, seed=SEED, n_boot=N_BOOT):
    """cats: (experiment 1 or 2, café, new-place minus same-place rating). Café-cluster bootstrap
    over the union of cafés; a drawn café brings its cats from both experiments."""
    def diff(sample):
        a = [d for e, _, d in sample if e == 1]
        b = [d for e, _, d in sample if e == 2]
        return statistics.fmean(a) - statistics.fmean(b) if a and b else None

    by_cafe = _group(cats, lambda c: c[1])
    cafes, rng, boots = sorted(by_cafe), random.Random(seed), []
    while len(boots) < n_boot:
        d = diff([c for k in rng.choices(cafes, k=len(cafes)) for c in by_cafe[k]])
        if d is not None:  # redraw resamples missing one experiment
            boots.append(d)
    boots.sort()
    return {"difference": diff(cats), "ci95": [boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot) - 1]],
            "cats": {e: sum(c[0] == e for c in cats) for e in (1, 2)}, "cafes": len(cafes)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder")
    args = parser.parse_args()
    json.dump(audit(args.folder), sys.stdout, indent=1, ensure_ascii=False)
    print()
