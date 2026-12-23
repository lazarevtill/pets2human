"""Do YAMNet's cat call classes agree with the call type uploaders named on the S11 wild list? (T-76)

    python -m experiments.yamnet_wild_list fetch WILD_CSV CLIP_DIR
    python -m experiments.yamnet_wild_list audit WILD_CSV CLIP_DIR
    python -m experiments.yamnet_wild_list sources WILD_CSV CLIP_DIR SOURCES_TSV
    python -m experiments.yamnet_wild_list score WILD_CSV CLIP_DIR YAMNET_DIR SCRATCH_DIR OUT_JSON [SOURCES_TSV]

WILD_CSV is S11's benchmark/wild_labels.csv at commit ca63738b. `fetch` downloads the listed Freesound previews and
Commons originals with curl into CLIP_DIR, one file per list row (named by row number), and writes a private
manifest.tsv (row, status, bytes, SHA-256). `audit` prints the eligibility funnel and a decode-only check, no scores.
`score` runs YAMNet once with T-76's frozen rule (#76) and writes aggregates only to OUT_JSON; per-item scores go to
SCRATCH_DIR, which stays private. `sources` (added after the independent check) checks each fetched copy's licence on
its source page and writes a private SOURCES_TSV (row, platform, status); given that file, `score` uses only the rows
whose status is "admitted". Needs the pinned packages in experiments/meow_time_vs_count_requirements.txt
(ai-edge-litert, av, numpy) and macOS afconvert for the decoder check.
"""
import csv
import hashlib
import json
import re
import subprocess
import sys
import time
import urllib.parse
from collections import Counter
from pathlib import Path

import numpy as np

from experiments import meow_time_vs_count as t8w
from experiments import yamnet_cat_labels as t76

SR = t76.SR
# Frozen from the label names and S11's README alone (plan commit).
MAPPED = {"meow": "Meow", "F": "Meow", "I": "Meow", "B": "Meow", "out": "Meow", "wants_attention": "Meow",
          "greet": "Meow", "purr": "Purr", "hiss": "Hiss", "yowl": "Caterwaul"}
SIDE = ("human", "heat", "chirp")  # not in the primary; described apart
AGENT = "pets2human-research/0.1 (non-commercial research)"
MEDIA = ("audio/", "video/", "application/ogg")
SEED = 20261223  # frozen in plan b95986a; the first run (000a9c8) used #76's default 20261222 by mistake
# Source check, added after the independent check. A Commons copy is admitted only if its file page shows a licence or
# waiver from the creator, either as the uploader's own work or as an external licence Commons has reviewed.
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
PAGE_LICENCE = re.compile(r"cc0|cc-by(-sa|-nc)?-\d\.\d")  # the page's machine-readable licence code
CREATOR_PD = {"PD-self", "PD-user"}  # public-domain waivers by the uploader as author; PD-author also needs a review
FLAGS = re.compile(r"review needed|changed licen|deletion|copyright violation|missing permission|without a (licen|source)",
                   re.I)
REVIEWED = re.compile(r"reviewed (licen|by)", re.I)


def platform(row):
    return "commons" if "wikimedia.org" in row["page"] else "freesound"


def rows(wild_csv):
    """(row number, row, uploader, label) for every list row whose licence is allowed; checks the pinned list."""
    path = Path(wild_csv)
    if hashlib.sha256(path.read_bytes()).hexdigest() != t8w.S11_SHA256:
        raise ValueError("S11 list differs from the pinned release")
    out = []
    with open(path, newline="", encoding="utf-8") as f:
        for n, row in enumerate(csv.DictReader(f)):
            assert row["label"] in MAPPED or row["label"] in SIDE, row["label"]
            if t8w.LICENCE.fullmatch(row["license"].strip()):
                out.append((n, row, platform(row) + "|" + row["artist"].strip().casefold(), row["label"]))
    return out


def fetch(wild_csv, out):
    """curl each allowed clip once (1 s apart on Freesound, 10 s on Commons); private manifest of status and digests."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    lines = ["row\tstatus\tbytes\tsha256"]
    for n, row, _, _ in rows(wild_csv):
        target, status = out / t8w.wild_name(n, row), "ok"
        if not target.exists():
            time.sleep(10 if platform(row) == "commons" else 1)  # Commons answered HTTP 429 at 5 s
            r = subprocess.run(["curl", "-fsSL", "--retry", "5", "--retry-delay", "30", "-A", AGENT, "-w", "%{content_type}",
                                "-o", str(target), row["url"].split("?")[0]], capture_output=True, text=True)
            if r.returncode or not r.stdout.startswith(MEDIA):
                status = f"curl {r.returncode}" if r.returncode else "not audio"
                target.unlink(missing_ok=True)
        data = target.read_bytes() if target.exists() else b""
        lines.append(f"{n}\t{status}\t{len(data)}\t{hashlib.sha256(data).hexdigest() if data else ''}")
    (out / "manifest.tsv").write_text("\n".join(lines) + "\n")
    return Counter(line.split("\t")[1] for line in lines[1:])


def items(wild_csv, clip_dir, sources_tsv=None):
    """Every fetched, digest-checked, first-of-its-bytes clip as dicts, and the eligibility counts.

    With sources_tsv, rows whose source check did not admit them are dropped before their file is read."""
    clip_dir = Path(clip_dir)
    with open(clip_dir / "manifest.tsv", newline="") as f:
        manifest = {int(r["row"]): r for r in csv.DictReader(f, delimiter="\t")}
    admitted = None
    if sources_tsv:
        with open(sources_tsv, newline="") as f:
            admitted = {int(r["row"]) for r in csv.DictReader(f, delimiter="\t") if r["status"] == "admitted"}
    counts = Counter(list_rows=sum(1 for _ in open(wild_csv, encoding="utf-8")) - 1)
    kept, seen = [], set()
    for n, row, group, lab in rows(wild_csv):
        counts["allowed_licence"] += 1
        if admitted is not None and n not in admitted:
            counts["source_not_verified"] += 1
            continue
        m, path = manifest.get(n), clip_dir / t8w.wild_name(n, row)
        if not m or m["status"] != "ok" or not path.exists():
            counts["not_fetched"] += 1
            continue
        assert t76.digest(path) == m["sha256"], f"digest differs for row {n}"
        if m["sha256"] in seen:
            counts["byte_duplicate"] += 1
            continue
        seen.add(m["sha256"])
        kept.append({"row": n, "path": path, "group": group, "label": lab, "cls": MAPPED.get(lab),
                     "clear": row["clarity"] == "clear", "platform": platform(row)})
    counts["fetched_unique"] = len(kept)
    return kept, dict(counts)


def commons_status(page, row, sha1, size):
    """'admitted', or why a Commons copy is excluded, from its file page's API record (imageinfo and categories)."""
    info = (page.get("imageinfo") or [None])[0]
    if not info:
        return "excluded: file page missing"
    if (info["sha1"], info["size"]) != (sha1, size):
        return "excluded: bytes differ from the current file"
    meta = {k: v.get("value", "") for k, v in info.get("extmetadata", {}).items()}
    cats = {c["title"].removeprefix("Category:") for c in page.get("categories", [])}
    if meta.get("LicenseShortName") != row["license"].strip():
        return "excluded: page licence differs from the list"
    if any(FLAGS.search(c) for c in cats):
        return "excluded: open review or licence problem on the page"
    code = meta.get("License", "")
    if not (PAGE_LICENCE.fullmatch(code) or (code == "pd" and cats & (CREATOR_PD | {"PD-author"}))):
        return "excluded: no licence or waiver from the creator"
    own = "Self-published work" in cats or "own work" in meta.get("Credit", "").lower() or bool(cats & CREATOR_PD)
    if own or any(REVIEWED.search(c) for c in cats):
        return "admitted"
    return "excluded: not own work and licence not reviewed"


def sources(wild_csv, clip_dir, out_tsv):
    """Check every fetched copy at its source; write the private SOURCES_TSV and return counts by platform and arm.

    Commons: one API record per file page (current SHA-1 and size, licence fields, categories). Freesound: its pages
    and API could not be read here (HTTP 403 on 2026-12-23; the API needs a key), so no copy can be verified."""
    kept, _ = items(wild_csv, clip_dir)
    listed = {n: row for n, row, _, _ in rows(wild_csv)}
    title = lambda row: urllib.parse.unquote(row["page"].split("/wiki/", 1)[1]).replace("_", " ")
    commons = {title(listed[it["row"]]): it for it in kept if it["platform"] == "commons"}
    pages, names = {}, sorted(commons)
    for i in range(0, len(names), 25):
        q = urllib.parse.urlencode({"action": "query", "format": "json", "formatversion": "2", "prop": "imageinfo|categories",
                                    "iiprop": "sha1|size|extmetadata", "cllimit": "max", "titles": "|".join(names[i:i + 25]),
                                    "iiextmetadatafilter": "License|LicenseShortName|Credit"})
        r = subprocess.run(["curl", "-fsSL", "--retry", "5", "--retry-delay", "30", "-A", AGENT, f"{COMMONS_API}?{q}"],
                           capture_output=True, text=True, check=True)
        d = json.loads(r.stdout)
        assert "continue" not in d, "category list was cut; query fewer titles"
        back = {x["to"]: x["from"] for x in d["query"].get("normalized", [])}
        pages.update({back.get(p["title"], p["title"]): p for p in d["query"]["pages"]})
        time.sleep(5)
    lines, counts = ["row\tplatform\tstatus"], Counter()
    for it in kept:
        if it["platform"] == "commons":
            name = title(listed[it["row"]])
            status = commons_status(pages.get(name, {}), listed[it["row"]], t76.digest(it["path"], "sha1"),
                                    it["path"].stat().st_size)
        else:
            status = "excluded: licence not verifiable at the source"
        lines.append(f"{it['row']}\t{it['platform']}\t{status}")
        counts[(it["platform"], it["cls"] or it["label"], status)] += 1
    Path(out_tsv).write_text("\n".join(lines) + "\n")
    return counts


def audit(wild_csv, clip_dir):
    """Eligibility funnel and a decode-only pass (PyAV): counts and durations, no YAMNet."""
    kept, counts = items(wild_csv, clip_dir)
    seconds, failed = {}, Counter()
    for it in kept:
        try:
            x = t8w.decode(it["path"])
            assert len(x)
            seconds.setdefault(it["cls"] or it["label"], []).append(len(x) / SR)
        except Exception:  # any decode error drops the clip; counted by arm
            failed[it["cls"] or it["label"]] += 1
    return {"counts": counts, "decode_failures": dict(failed),
            "by_arm": {k: {"clips": len(v), "uploaders": len({i["group"] for i in kept if (i["cls"] or i["label"]) == k}),
                           "median_s": round(float(np.median(v)), 1), "max_s": round(float(np.max(v)), 1),
                           "total_s": round(float(np.sum(v)))} for k, v in sorted(seconds.items())}}


def score(wild_csv, clip_dir, yamnet_dir, scratch, sources_tsv=None):
    """YAMNet window scores (Meow, Purr, Hiss, Caterwaul, Cat) per clip: whole file, first 30 s, and via afconvert."""
    scratch = Path(scratch)
    scratch.mkdir(parents=True, exist_ok=True)
    kept, counts = items(wild_csv, clip_dir, sources_tsv)
    net, out, failed = t76.Yamnet(yamnet_dir), [], Counter()
    for it in kept:
        try:
            x = t8w.decode(it["path"])
            assert len(x)
        except Exception:  # any decode error drops the clip; counted by arm
            failed[it["cls"] or it["label"]] += 1
            continue
        try:  # the decoder check: #76's route, where afconvert can read the file
            af = net(t76.decode(it["path"], scratch)).tolist()
        except Exception:  # afconvert cannot read Ogg or WebM
            af = None
        out.append({**{k: v for k, v in it.items() if k != "path"}, "scores": net(x).tolist(),
                    "scores_30s": net(x[:30 * SR]).tolist(), "scores_afconvert": af})
    counts.update(decode_failures=dict(failed), scored=len(out))
    private = {"counts": counts, "items": out}
    (scratch / "scores_private.json").write_text(json.dumps(private))
    return private


def gates(human, pred, groups, bar):
    """Per-class recall and precision with uploader intervals; usable if both lower ends clear their bars."""
    human, pred, out = np.asarray(human), np.asarray(pred), {}
    for c in t76.ORDER:
        recall = lambda a, b, c=c: np.mean(b[a == c] == c) if (a == c).any() else np.nan
        precision = lambda a, b, c=c: np.mean(a[b == c] == c) if (b == c).any() else np.nan
        (r_ci, r_undef), (p_ci, p_undef) = (t76.bootstrap(groups, human, pred, f, seed=SEED) for f in (recall, precision))
        share = float(np.mean(human == c))
        out[c] = {"items": int((human == c).sum()), "predicted": int((pred == c).sum()),
                  "recall": round(float(recall(human, pred)), 4) if (human == c).any() else None, "recall_ci95": r_ci,
                  "precision": round(float(precision(human, pred)), 4) if (pred == c).any() else None,
                  "precision_ci95": p_ci, "undefined_resamples": {"recall": r_undef, "precision": p_undef},
                  "recall_bar": round(bar, 4), "precision_bar": round(share, 4),
                  "usable": bool(r_ci and p_ci and r_ci[0] > bar and p_ci[0] > share)}
    return out


def summarise(rows, key="scores", **kw):
    if not rows:
        return None
    human, groups = [r["cls"] for r in rows], [r["group"] for r in rows]
    return t76.summary(human, [t76.predict(np.asarray(r[key]), **kw) for r in rows], groups, seed=SEED)


def ties(scores, thr=t76.THR):
    s = np.asarray(scores)[:, :4]
    q = s[s.max(1) > thr]
    return bool(len(q)) and (lambda m: m[-1] == m[-2])(np.sort(q.mean(0)))


def agreement(human, pred, groups):
    """Kappa with its uploader interval, for label sets other than the four call classes."""
    ci, undefined = t76.bootstrap(groups, human, pred, t76.kappa, seed=SEED)
    return {"items": len(human), "uploaders": len(set(groups)), "kappa": round(t76.kappa(human, pred), 4),
            "kappa_ci95": ci, "kappa_undefined_resamples": undefined}


def analyse(private):
    every = private["items"]
    prim = [r for r in every if r["cls"]]
    human, groups = [r["cls"] for r in prim], [r["group"] for r in prim]
    pred = [t76.predict(np.asarray(r["scores"])) for r in prim]
    primary = t76.summary(human, pred, groups, seed=SEED)
    robust = {f"threshold_{t}": summarise(prim, thr=t) for t in (.05, .2)}
    robust["window_vote"] = summarise(prim, rule="vote")
    first = {}
    for i, r in enumerate(prim):  # rows are in list order, so this keeps each uploader's first row
        first.setdefault(r["group"], i)
    robust["one_per_uploader"] = summarise([prim[i] for i in sorted(first.values())])
    top = max(set(groups), key=groups.count)
    robust["largest_uploader_left_out"] = dict(summarise([r for r in prim if r["group"] != top]),
                                               left_out_items=groups.count(top))
    robust["covered_items_only"] = summarise([r for r, p in zip(prim, pred) if p != "none"])
    robust["clear_only"] = summarise([r for r in prim if r["clear"]])
    robust["first_30_s"] = summarise(prim, key="scores_30s")
    for p in ("freesound", "commons"):
        robust[f"platform_{p}"] = summarise([r for r in prim if r["platform"] == p])
    both = [r for r in prim if r["scores_afconvert"] is not None]
    same = [t76.predict(np.asarray(r["scores"])) == t76.predict(np.asarray(r["scores_afconvert"])) for r in both]
    robust["decoder_afconvert"] = {"items": len(both), "same_prediction": int(sum(same)),
                                   "pyav": summarise(both), "afconvert": summarise(both, key="scores_afconvert")}
    robust["meow_and_purr_only"] = summarise([r for r in prim if r["cls"] in ("Meow", "Purr")])
    cat = np.array([np.asarray(r["scores"])[:, 4].max() > t76.THR for r in prim])
    none = np.array(pred) == "none"
    keep = [i for i, h in enumerate(human) if h != "Purr"]
    side = {}
    for lab in SIDE:
        rs = [r for r in every if r["label"] == lab]
        side[lab] = {"items": len(rs), "uploaders": len({r["group"] for r in rs}),
                     "predictions": dict(Counter(t76.predict(np.asarray(r["scores"])) for r in rs)),
                     "generic_cat_over_threshold": int(sum(np.asarray(r["scores"])[:, 4].max() > t76.THR for r in rs))}
    return {
        "test": "T-76 wild list", "seed": SEED, "bootstrap_resamples": t76.BOOT, "threshold": t76.THR,
        "note": "'observers' in each summary means uploaders (platform plus uploader name).",
        "eligibility": private["counts"], "primary": primary, "verdict": t76.verdict(primary),
        "class_gates": gates(human, pred, groups, primary["majority_baseline"]["accuracy"]),
        "items_decided_by_a_tie": int(sum(ties(r["scores"]) for r in prim)),
        "windows": int(sum(len(r["scores"]) for r in prim)),
        "generic_cat_class_over_threshold": {"items": int(cat.sum()), "share": round(float(cat.mean()), 4),
                                             "share_among_none": round(float(cat[none].mean()), 4) if none.any() else None},
        "robustness": robust, "side_arms": side,
        "exploratory_after_check": {  # the independent check's rival: is the agreement Purr against the rest?
            "note": "Proposed by the independent check after results were seen. Not part of the frozen test.",
            "without_purr_items": agreement([human[i] for i in keep], [pred[i] for i in keep], [groups[i] for i in keep]),
            "purr_other_call_none": agreement([h if h == "Purr" else "other call" for h in human],
                                              [p if p in ("Purr", "none") else "other call" for p in pred], groups),
        },
    }


def auroc(labels, c, s):
    """Rank AUROC of per-clip scores s for clips labelled c against the other clips (ties count half)."""
    pos, neg = s[labels == c], s[labels != c]
    if not len(pos) or not len(neg):
        return np.nan
    return float(((pos[:, None] > neg[None]).sum() + .5 * (pos[:, None] == neg[None]).sum()) / (len(pos) * len(neg)))


def explore(wild_csv, clip_dir, yamnet_dir, scratch, out):
    """Exploratory checks chosen after the results were seen; added to OUT_JSON under 'exploratory'."""
    private, result = json.loads((Path(scratch) / "scores_private.json").read_text()), json.loads(Path(out).read_text())
    prim = [r for r in private["items"] if r["cls"]]
    human, groups = np.array([r["cls"] for r in prim]), [r["group"] for r in prim]
    pred = np.array([t76.predict(np.asarray(r["scores"])) for r in prim])
    peak = np.array([np.asarray(r["scores"])[:, :4].max(0) for r in prim])  # per-clip max of each call class
    ranking = {}
    for j, c in enumerate(t76.ORDER):
        s = peak[:, j]
        ci, _ = t76.bootstrap(groups, human, np.arange(len(s)), lambda a, i, c=c, s=s: auroc(a, c, s[i]))
        ranking[c] = {"auroc_max_window": round(auroc(human, c, s), 4), "auroc_ci95": ci,
                      "median_max_in_class": round(float(np.median(s[human == c])), 4),
                      "median_max_other": round(float(np.median(s[human != c])), 4),
                      "clips_with_a_window_won_by_it": int(sum(
                          ((q := np.asarray(r["scores"])[:, :4])[q.max(1) > t76.THR].argmax(1) == j).any()
                          for r, h in zip(prim, human) if h == c))}
    bar = result["primary"]["majority_baseline"]["accuracy"]
    recall = lambda a, b: np.mean(b[a == "Meow"] == "Meow")
    lows = [t76.bootstrap(groups, human, pred, recall, seed=s)[0][0] for s in range(20261224, 20261244)]
    names = (Path(yamnet_dir) / "yamnet_label_list.txt").read_text().splitlines()
    net, kept = t76.Yamnet(yamnet_dir), {it["row"]: it for it in items(wild_csv, clip_dir)[0]}
    heard = {}
    for c in ("Hiss", "Caterwaul"):
        top = Counter()
        for r in (r for r in prim if r["cls"] == c):
            s = net(t8w.decode(kept[r["row"]]["path"]), slice(None)).mean(0)
            top.update(names[i] for i in s.argsort()[::-1][:3])
        heard[c] = dict(top.most_common(8))
    result["exploratory"] = {
        "note": "Chosen after the results were seen. Not part of the frozen test.",
        "max_window_ranking": ranking,
        "meow_recall_lower_bound_other_seeds": {"seeds": "20261224 to 20261243", "min": min(lows), "max": max(lows),
                                                "below_bar": int(sum(v <= bar for v in lows)), "bar": round(bar, 4)},
        "top3_classes_by_clip_mean_counted_over_clips": heard,
    }
    Path(out).write_text(json.dumps(result, indent=1) + "\n")
    return result["exploratory"]


if __name__ == "__main__":
    mode, args = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("", [])
    if mode == "explore" and len(args) == 5:
        print(json.dumps(explore(*args), indent=1))
        sys.exit()
    if mode == "fetch" and len(args) == 2:
        print(dict(fetch(*args)))
    elif mode == "audit" and len(args) == 2:
        print(json.dumps(audit(*args), indent=1))
    elif mode == "sources" and len(args) == 3:
        print(json.dumps(sorted([*k, v] for k, v in sources(*args).items()), indent=1))
    elif mode == "score" and len(args) in (5, 6):
        result = analyse(score(*args[:4], *args[5:]))
        Path(args[4]).write_text(json.dumps(result, indent=1) + "\n")
        print(json.dumps({k: result[k] for k in ("eligibility", "primary", "verdict", "class_gates")}, indent=1))
    else:
        sys.exit(__doc__)
