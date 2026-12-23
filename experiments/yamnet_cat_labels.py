"""Do YAMNet's cat call classes agree with the call type a person names? (T-76)

    python -m experiments.yamnet_cat_labels INAT_DIR KAPPEL_DIR BEH_WAV YAMNET_DIR SCRATCH_DIR OUT_JSON
    python -m experiments.yamnet_cat_labels explore KAPPEL_DIR BEH_WAV YAMNET_DIR SCRATCH_DIR OUT_JSON

The second form, run after the first, adds exploratory checks chosen after the results were seen: what YAMNet
hears in the expert excerpts across all 521 classes, per-class recall intervals, and ties in the saved scores.

INAT_DIR holds observations/page_*.json, sounds/ and sounds_manifest.tsv from the frozen iNaturalist query.
KAPPEL_DIR holds the six ethogram videos named in EXPERT, BEH_WAV the BEH 3829 supplement, YAMNET_DIR
yamnet.tflite. Decoded audio is deleted at once; per-item scores with IDs go to SCRATCH_DIR (private).
OUT_JSON gets aggregates only. Needs macOS afconvert and the pinned requirements file.
"""
import csv
import hashlib
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR, WIN, HOP, THR, SEED, BOOT = 16000, 15600, 7680, 0.1, 20261222, 2000
ORDER = ["Meow", "Purr", "Hiss", "Caterwaul"]
ROWS = [78, 77, 79, 80, 76]  # YAMNet rows (from 0) for ORDER, then the generic Cat class
WORDS = {c: re.compile("|".join(p)) for c, p in {
    "Meow": [r"me+o+w+(s|ed|ing|ings)?", r"mia+o+u?w?(s|ed|ing)?", r"miau+s?", r"mew(s|ed|ing|l|ls|led|ling)?"],
    "Purr": [r"pu+r{2,}(s|ed|ing)?"],
    "Hiss": [r"hi+s{2,}(es|ed|ing)?", r"spit(s|ting)?"],
    "Caterwaul": [r"yowl(s|ed|ing)?", r"caterwaul(s|ed|ing)?", r"howl(s|ed|ing)?", r"wail(s|ed|ing)?"],
    "Other": [r"growl(s|ed|ing)?", r"snarl(s|ed|ing)?", r"trill(s|ed|ing)?", r"chirp(s|ed|ing|y)?",
              r"chirrup(s|ed|ing)?", r"chatter(s|ed|ing)?"]}.items()}
CC = {"cc0", "cc-by", "cc-by-nc", "cc-by-sa", "cc-by-nc-sa", "cc-by-nd", "cc-by-nc-nd"}
EXPERT = {"8_cat_meow.mp4": ("Meow", "92c78d0cccc3b9317241114d03b8bd7a"),
          "9_cat_purr.mp4": ("Purr", "258fc5af5ae3887c7593058ad7237243"),
          "5_cat_hiss.mp4": ("Hiss", "03a7e76aa99d81cc7eac43ebede141be"),
          "11_cat_spit.mp4": ("Hiss", "535ea94bb155c13a04a93ee10d1f502f"),
          "7_cat_yowl.mp4": ("Caterwaul", "98a07a12755f9ec9c6f133347e333733"),
          "3_cat_copulatory.mp4": ("Caterwaul", "f8e05ae93721175e1e601282b474af83")}
BEH_MD5 = "02c72fb8bfb7810677b0b5ee213c506a"
YAMNET_SHA256 = "4d8b4a53282dc83ef04e3e7dbc4fbc98082e34e44ed798e16c3a0cdd4c584faf"


def categories(text):
    """Call categories named in a description, by the frozen whole-word patterns."""
    words = re.findall(r"[a-z]+", (text or "").lower())
    return {c for c, pattern in WORDS.items() for w in words if pattern.fullmatch(w)}


def label(text):
    """The one mapped call type a description names, or None."""
    found = categories(text)
    return found.pop() if len(found) == 1 and found <= set(ORDER) else None


def windows(x):
    """0.975 s windows every 0.48 s; zeros pad the end so the last samples are covered."""
    n = 1 + max(0, -(-(len(x) - WIN) // HOP))
    x = np.pad(np.asarray(x, np.float32), (0, (n - 1) * HOP + WIN - len(x)))
    return np.lib.stride_tricks.sliding_window_view(x, WIN)[::HOP]


def predict(scores, thr=THR, rule="mean"):
    """Item call type from window scores (columns in ORDER): mean or vote over windows where a call class exceeds thr."""
    q = np.asarray(scores)[:, :4]
    q = q[q.max(1) > thr]
    if not len(q):
        return "none"
    if rule == "vote":  # ties go to the earlier class in ORDER
        return ORDER[np.bincount(q.argmax(1), minlength=4).argmax()]
    return ORDER[q.mean(0).argmax()]


def kappa(a, b):
    """Unweighted Cohen's kappa; nan when chance agreement is 1."""
    labels = sorted(set(a) | set(b))
    m = np.zeros((len(labels),) * 2)
    for x, y in zip(a, b):
        m[labels.index(x), labels.index(y)] += 1
    n = m.sum()
    po, pe = np.trace(m) / n, m.sum(1) @ m.sum(0) / n ** 2
    return float("nan") if pe == 1 else float((po - pe) / (1 - pe))


def accuracy(a, b):
    return float(np.mean(np.asarray(a) == np.asarray(b)))


def bootstrap(groups, a, b, stat, n=BOOT, seed=SEED):
    """95% percentile interval of stat(a, b) over observers resampled with replacement; also the undefined count."""
    groups, a, b = np.asarray(groups), np.asarray(a), np.asarray(b)
    members = [np.flatnonzero(groups == g) for g in np.unique(groups)]
    rng = np.random.default_rng(seed)
    vals = np.array([stat(a[ix], b[ix]) for ix in (
        np.concatenate([members[i] for i in rng.integers(len(members), size=len(members))]) for _ in range(n))])
    ok = vals[~np.isnan(vals)]
    ci = [round(float(v), 4) for v in np.quantile(ok, [.025, .975])] if len(ok) else None
    return ci, int(np.isnan(vals).sum())


def summary(human, pred, groups, seed=SEED):
    """Kappa, accuracy, recall, confusion and the majority baseline, with observer-bootstrap intervals."""
    human, pred = np.asarray(human), np.asarray(pred)
    k_ci, k_undef = bootstrap(groups, human, pred, kappa, seed=seed)
    support = {c: int((human == c).sum()) for c in ORDER}
    present = [c for c in ORDER if support[c]]
    recall = {c: float(np.mean(pred[human == c] == c)) for c in present}
    major = max(present, key=lambda c: support[c])
    return {
        "items": len(human), "observers": len(set(groups)),
        "kappa": round(kappa(human, pred), 4), "kappa_ci95": k_ci, "kappa_undefined_resamples": k_undef,
        "accuracy": round(accuracy(human, pred), 4), "accuracy_ci95": bootstrap(groups, human, pred, accuracy, seed=seed)[0],
        "coverage": round(float(np.mean(pred != "none")), 4),
        "support": support,
        "recall": {c: round(r, 4) if support[c] >= 5 else None for c, r in recall.items()},
        "correct": {c: int((pred[human == c] == c).sum()) for c in present},
        "macro_recall": round(float(np.mean(list(recall.values()))), 4),
        "confusion": {c: {p: int(((human == c) & (pred == p)).sum()) for p in ORDER + ["none"]} for c in ORDER},
        "majority_baseline": {"class": major, "accuracy": round(support[major] / len(human), 4),
                              "macro_recall": round(1 / len(present), 4), "kappa": 0.0},
    }


def verdict(s):
    if s["items"] < 20 or s["observers"] < 10:
        return "inconclusive: too few items or observers"
    if s["kappa_ci95"] is None:
        return "inconclusive: kappa undefined"
    k, (lo, hi) = s["kappa"], s["kappa_ci95"]
    if k >= .4 and lo > 0:
        return "supported within scope"
    return "contradicted (falsifier met)" if hi < .4 else "inconclusive, falsifier met"


def digest(path, kind="sha256"):
    h = hashlib.new(kind)
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def decode(path, scratch):
    """16 kHz mono samples in -1..1 via afconvert; the WAV copy is deleted at once."""
    out, link = Path(scratch) / "decoded.wav", Path(scratch) / "link.aac"
    with open(path, "rb") as f:
        adts = f.read(2) in (b"\xff\xf1", b"\xff\xf9")
    if adts:  # AAC streams saved as .mp3: afconvert picks its parser from the extension
        link.unlink(missing_ok=True)
        link.symlink_to(Path(path).resolve())
    try:
        subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@16000", "-c", "1", str(link if adts else path), str(out)],
                       check=True, capture_output=True)
    finally:
        link.unlink(missing_ok=True)
    try:
        with wave.open(str(out)) as w:
            assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (SR, 1, 2)
            x = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768
    finally:
        out.unlink(missing_ok=True)
    if not len(x):
        raise ValueError("no samples")
    return x.astype(np.float32)


class Yamnet:
    def __init__(self, folder):
        from ai_edge_litert.interpreter import Interpreter
        model = Path(folder) / "yamnet.tflite"
        assert digest(model) == YAMNET_SHA256, "yamnet.tflite digest differs"
        self.net = Interpreter(str(model), num_threads=2)
        self.net.allocate_tensors()
        self.i, self.o = self.net.get_input_details()[0], self.net.get_output_details()[0]

    def __call__(self, x, rows=ROWS):
        """Scores of the four call classes and Cat (or of `rows`) for each window."""
        out = []
        for w in windows(x):
            self.net.set_tensor(self.i["index"], w.reshape(self.i["shape"]))
            self.net.invoke()
            out.append(self.net.get_tensor(self.o["index"])[0][rows])
        return np.array(out)


def inat_items(folder):
    """Eligible observations as (observation id, observer, label, sound paths) and the eligibility counts."""
    folder = Path(folder)
    obs = sorted((r for p in sorted(folder.glob("observations/page_*.json")) for r in json.load(open(p))["results"]),
                 key=lambda r: r["id"])
    with open(folder / "sounds_manifest.tsv", newline="") as f:
        sha = {int(r["sound_id"]): r["sha256"] for r in csv.DictReader(f, delimiter="\t")}
    paths = {int(p.stem): p for p in (folder / "sounds").iterdir()}
    first = {}  # sound SHA-256 to the lowest observation that holds it
    for r in obs:
        for s in r["sounds"]:
            first.setdefault(sha[s["id"]], r["id"])
    counts = {"observations": len(obs), "no_cc_licence": 0, "shared_sound_dropped": 0, "no_description": 0,
              "no_call_word": 0, "several_or_unmapped_call_types": 0, "eligible": 0}
    items = []
    for r in obs:
        if r["license_code"] not in CC:
            counts["no_cc_licence"] += 1
        elif any(first[sha[s["id"]]] != r["id"] for s in r["sounds"]):
            counts["shared_sound_dropped"] += 1
        elif not (r.get("description") or "").strip():
            counts["no_description"] += 1
        elif not categories(r["description"]):
            counts["no_call_word"] += 1
        elif not label(r["description"]):
            counts["several_or_unmapped_call_types"] += 1
        else:
            counts["eligible"] += 1
            files = [paths[s["id"]] for s in r["sounds"]]
            for s, p in zip(r["sounds"], files):
                assert digest(p) == sha[s["id"]], f"digest differs for sound {s['id']}"
            items.append((r["id"], r["user"]["id"], label(r["description"]), files))
    return items, counts


def score(args):
    inat, kappel, beh, yamnet, scratch = map(Path, args[:5])
    scratch.mkdir(parents=True, exist_ok=True)
    for name, (_, md5) in EXPERT.items():
        assert digest(kappel / name, "md5") == md5, f"{name} digest differs"
    assert digest(beh, "md5") == BEH_MD5, "BEH 3829 digest differs"
    net = Yamnet(yamnet)
    items, counts = inat_items(inat)
    scored, failed = [], 0
    for oid, user, lab, files in items:
        frames = []
        for p in files:
            try:
                frames.append(net(decode(p, scratch)))
            except (subprocess.CalledProcessError, ValueError, AssertionError, wave.Error):
                failed += 1
        if frames:
            scored.append({"observation": oid, "observer": user, "label": lab, "scores": np.vstack(frames).tolist()})
    counts.update(sound_decode_failures=failed, items_without_audio=len(items) - len(scored))
    if counts["items_without_audio"] > .1 * len(items):
        sys.exit(f"{counts['items_without_audio']} of {len(items)} items failed to decode: use the PyAV fallback")
    experts = [{"file": n, "label": lab, "scores": net(decode(kappel / n, scratch)).tolist()} for n, (lab, _) in EXPERT.items()]
    experts.append({"file": "BEH 3829 Audio file.wav", "label": "Meow", "scores": net(decode(beh, scratch)).tolist()})
    private = {"counts": counts, "inat": scored, "experts": experts}
    (scratch / "scores_private.json").write_text(json.dumps(private))
    return private


def expert_row(e, thr=THR):
    s = np.asarray(e["scores"])
    q = s[s[:, :4].max(1) > thr, :4]
    return {"file": e["file"], "label": e["label"], "prediction": predict(s, thr), "windows": len(s),
            "qualifying_windows": len(q),
            "qualifying_top_class_matches": round(float(np.mean(np.array(ORDER)[q.argmax(1)] == e["label"])), 4) if len(q) else None,
            "mean_scores_qualifying": {c: round(float(v), 4) for c, v in zip(ORDER, q.mean(0))} if len(q) else None,
            "max_cat_score": round(float(s[:, 4].max()), 4)}


def analyse(private):
    inat = private["inat"]
    human = [r["label"] for r in inat]
    groups = [r["observer"] for r in inat]
    scores = [np.asarray(r["scores"]) for r in inat]
    pred = [predict(s) for s in scores]
    primary = summary(human, pred, groups)
    robust = {f"threshold_{t}": summary(human, [predict(s, t) for s in scores], groups) for t in (.05, .2)}
    robust["window_vote"] = summary(human, [predict(s, rule="vote") for s in scores], groups)
    first = {}
    for i, r in enumerate(inat):  # rows are in observation order, so this keeps each observer's lowest number
        first.setdefault(r["observer"], i)
    keep = sorted(first.values())
    robust["one_per_observer"] = summary([human[i] for i in keep], [pred[i] for i in keep], [groups[i] for i in keep])
    top = max(set(groups), key=groups.count)
    keep = [i for i, g in enumerate(groups) if g != top]
    robust["largest_observer_left_out"] = dict(summary([human[i] for i in keep], [pred[i] for i in keep],
                                                       [groups[i] for i in keep]), left_out_items=len(inat) - len(keep))
    keep = [i for i, p in enumerate(pred) if p != "none"]
    robust["covered_items_only"] = summary([human[i] for i in keep], [pred[i] for i in keep], [groups[i] for i in keep])
    cat = np.array([s[:, 4].max() > THR for s in scores])
    return {
        "test": "T-76", "plan_commit": "f022aa5", "seed": SEED, "bootstrap_resamples": BOOT, "threshold": THR,
        "eligibility": private["counts"], "primary": primary, "verdict": verdict(primary),
        "generic_cat_class_over_threshold": {"items": int(cat.sum()), "share": round(float(cat.mean()), 4),
                                             "share_among_none": round(float(cat[np.array(pred) == "none"].mean()), 4)
                                             if "none" in pred else None},
        "robustness": robust,
        "experts": [expert_row(e) for e in private["experts"]],
    }


def explore(args):
    kappel, beh, yamnet, scratch, out = map(Path, args)
    private, result = json.loads((scratch / "scores_private.json").read_text()), json.loads(out.read_text())
    names = (yamnet / "yamnet_label_list.txt").read_text().splitlines()
    net, top = Yamnet(yamnet), {}
    for name, path in [*((n, kappel / n) for n in EXPERT), ("BEH 3829 Audio file.wav", beh)]:
        s = net(decode(path, scratch), slice(None))
        top[name] = {"top3_mean": {names[i]: round(float(s[:, i].mean()), 4) for i in s.mean(0).argsort()[::-1][:3]},
                     "max_hiss": round(float(s[:, 79].max()), 4), "max_caterwaul": round(float(s[:, 80].max()), 4)}
    inat = private["inat"]
    human, groups = np.array([r["label"] for r in inat]), [r["observer"] for r in inat]
    pred = np.array([predict(np.asarray(r["scores"])) for r in inat])
    recall = {c: bootstrap(groups, human, pred, lambda a, b, c=c: np.mean(b[a == c] == c) if (a == c).any() else np.nan)
              for c in ORDER if (human == c).sum() >= 5}
    ties = 0
    for r in inat:
        s = np.asarray(r["scores"])[:, :4]
        q = np.sort(s[s.max(1) > THR].mean(0)) if (s.max(1) > THR).any() else None
        ties += q is not None and q[-1] == q[-2]
    result["exploratory"] = {"expert_all_classes": top, "recall_ci95_observer_bootstrap": {c: v[0] for c, v in recall.items()},
                             "inat_items_decided_by_a_tie": int(ties),
                             "inat_windows": {"total": len(w := np.vstack([r["scores"] for r in inat])),
                                              "over_threshold": dict(zip(ORDER + ["Cat"], (w > THR).sum(0).tolist())),
                                              "max": dict(zip(ORDER + ["Cat"], w.max(0).round(4).tolist()))},
                             "note": "Chosen after the results were seen. Scores are quantized to steps of 1/256, so "
                                     "exact ties can occur; argmax then takes the earlier class in ORDER."}
    out.write_text(json.dumps(result, indent=1) + "\n")
    return result["exploratory"]


if __name__ == "__main__":
    if len(sys.argv) == 7 and sys.argv[1] == "explore":
        print(json.dumps(explore(sys.argv[2:]), indent=1))
        sys.exit()
    if len(sys.argv) != 7:
        sys.exit(__doc__)
    result = analyse(score(sys.argv[1:6]))
    Path(sys.argv[6]).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps({k: result[k] for k in ("eligibility", "primary", "verdict")}, indent=1))
