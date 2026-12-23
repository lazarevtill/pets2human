"""Do YAMNet's Meow and Purr classes fire on other cat calls? (T-76 specificity)

    python -m experiments.yamnet_cat_specificity KAPPEL_MAPPED_DIR KAPPEL_UNMAPPED_DIR S79_ZIP YAMNET_DIR SCRATCH_DIR OUT_JSON

Frozen plan: research/runs/2026-12-23-t76-yamnet-cat-specificity.md. The scoring rule is #76's, imported unchanged
from experiments/yamnet_cat_labels.py. KAPPEL_MAPPED_DIR holds the six videos #76 scored (control C0),
KAPPEL_UNMAPPED_DIR the other six (primary), S79_ZIP PeerJ 10.7717/peerj.21292 supplement 12 (secondary),
YAMNET_DIR yamnet.tflite and yamnet_label_list.txt. Decoded audio is deleted at once; raw window scores go to
SCRATCH_DIR (private). OUT_JSON gets class names, counts and scores per item only. Needs macOS afconvert.
S79_ZIP must be "-". This revision cannot decode or score supplement 12.
"""
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

from experiments.yamnet_cat_labels import EXPERT, ORDER, ROWS, THR, Yamnet, decode, digest, expert_row, predict

PLAN_COMMIT = "fe88c68"
UNMAPPED = {"12_cat_trill.mp4": ("trill", "ec2bb86ea427092ffa6eab92d681035c"),
            "1_cat_chatter.mp4": ("chatter", "54825ce08df4bb738a5b69612091832c"),
            "2_cat_chirp.mp4": ("chirp", "9c791a4cb799c648c747b0997639573a"),
            "4_cat_growl.mp4": ("growl", "284bc8a0ccbeb048c6dbe361dfa93e8d"),
            "6_cat_yawn.mp4": ("yawn", "0e455d545cdf7656af47c1a408474602"),
            "10_cat_sneeze.mp4": ("sneeze", "ed034f70ca5e9e16bca5bd265ad6e44c")}
# (named class, qualifying windows, windows) published by #76 for the six mapped videos
C0_EXPECTED = {"8_cat_meow.mp4": ("Meow", 3, 7), "9_cat_purr.mp4": ("Purr", 7, 31), "5_cat_hiss.mp4": ("none", 0, 6),
               "11_cat_spit.mp4": ("none", 0, 6), "7_cat_yowl.mp4": ("Purr", 1, 8),
               "3_cat_copulatory.mp4": ("Meow", 15, 39)}
CAT_FAMILY = {76, 77, 78, 79, 80}  # Cat, Purr, Meow, Hiss, Caterwaul
MP = ("Meow", "Purr")
FAILED = "decode failed"
S79_BLOCKED = ("blocked: no documented basis for the S79 supplement-12 audio "
               "(maintainer preflight and independent check on PR #85)")


def clopper_pearson(k, n, alpha=0.05):
    """Exact two-sided interval for k of n, by bisection on the binomial tails."""
    def tail(p, upper):
        ks = range(k, n + 1) if upper else range(k + 1)
        return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in ks)

    def root(f, rising):
        lo, hi = 0.0, 1.0
        for _ in range(100):
            mid = (lo + hi) / 2
            if (f(mid) < alpha / 2) == rising:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    lower = 0.0 if k == 0 else root(lambda p: tail(p, True), True)
    upper = 1.0 if k == n else root(lambda p: tail(p, False), False)
    return [round(lower, 4), round(upper, 4)]


def item(s, full=None, names=None):
    """#76's named class for one item, plus the plan's robustness views. s: window scores in ORDER + Cat."""
    s = np.asarray(s)
    q = s[s[:, :4].max(1) > THR, :4]
    named = predict(s)
    out = {"named": named, "windows": len(s), "qualifying_windows": len(q),
           "mean_scores_qualifying": {c: round(float(v), 4) for c, v in zip(ORDER, q.mean(0))} if len(q) else None,
           "tie": False, "named_if_tie_went_other_way": named,
           "named_threshold_0.05": predict(s, .05), "named_threshold_0.2": predict(s, .2),
           "named_window_vote": predict(s, rule="vote"),
           "cat_over_threshold": bool(s[:, 4].max() > THR), "max_cat": round(float(s[:, 4].max()), 4),
           "windows_topped_by_named": int((q.argmax(1) == ORDER.index(named)).sum()) if len(q) else 0}
    if len(q):
        m = q.mean(0)
        top = np.flatnonzero(m == m.max())
        out["tie"] = len(top) > 1
        out["named_if_tie_went_other_way"] = ORDER[top[-1]]
    if full is not None:
        mean = np.asarray(full).mean(0)
        order = [i for i in mean.argsort()[::-1] if i not in CAT_FAMILY][:3]
        out["top3_other_classes_mean"] = {names[i]: round(float(mean[i]), 4) for i in order}
    return out


def count_mp(rows, key="named"):
    """Items named Meow or Purr; a decode failure counts as named (worst case, frozen in the plan)."""
    return sum(r.get(key) in MP or r["named"] == FAILED for r in rows)


def verdicts(primary, secondary, purrs):
    p = count_mp(primary)
    cat_heard = sum(bool(r.get("cat_over_threshold")) for r in primary)
    if p > 1:
        pv = "falsifier met: Meow and Purr not specific enough to label calls for Q23"
    elif cat_heard < 3:
        pv = "specificity not contradicted, but uninformative: YAMNet heard a cat on fewer than 3 of 6"
    else:
        pv = "specificity not contradicted (weak, descriptive)"
    if secondary is None:  # S79 arm blocked: a primary failure still blocks Q23, a pass cannot clear it
        return {"primary_named_meow_or_purr": p, "primary_total": len(primary), "primary_cat_heard": cat_heard,
                "primary_verdict": pv, "secondary_verdict": S79_BLOCKED,
                "q23_gate": "blocked: Meow and Purr not shown specific" if p > 1 else "not decided: S79 arm blocked"}
    s = count_mp(secondary)
    sv = "counts against specificity" if s > 2 else "does not contradict specificity"
    k = sum(r["named"] == "Purr" for r in purrs)
    return {"primary_named_meow_or_purr": p, "primary_total": len(primary), "primary_cat_heard": cat_heard,
            "primary_verdict": pv,
            "secondary_named_meow_or_purr": s, "secondary_total": len(secondary), "secondary_verdict": sv,
            "q23_gate": ("weakly cleared for these call types" + ("" if cat_heard >= 3 else " (primary pass uninformative)")
                         if p <= 1 and s <= 2 else "blocked: Meow and Purr not shown specific"),
            "purrs_named_purr": k, "purrs": len(purrs),
            "sensitivity_note": "poor on short stimuli" if k < 2 else "not poor"}


def robustness(primary, secondary, purrs):
    """secondary and purrs are None while the S79 arm is blocked; their keys are then left out."""
    blocked = secondary is None
    secondary, purrs = secondary or [], purrs or []
    heard = lambda rs: [r for r in rs if r.get("cat_over_threshold")]
    out = {}
    for key in ("named_threshold_0.05", "named_threshold_0.2", "named_window_vote", "named_if_tie_went_other_way"):
        out[key] = {"primary_named_meow_or_purr": count_mp(primary, key)}
        if not blocked:
            out[key].update(secondary_named_meow_or_purr=count_mp(secondary, key),
                            purrs_named_purr=sum(r.get(key) == "Purr" for r in purrs))
    rows = primary + secondary
    out["cat_over_threshold"] = {"primary": len(heard(primary))}
    if not blocked:
        out["cat_over_threshold"].update(secondary=len(heard(secondary)), purrs=len(heard(purrs)))
    out["cat_over_threshold"]["named_among_non_target_with_cat"] = sorted(r["named"] for r in heard(rows))
    out["ties"] = [r["item"] for r in rows + purrs if r.get("tie")]
    return out


def run(args):
    mapped, unmapped, s79, yamnet, scratch = map(Path, args[:5])
    if str(s79) != "-":
        raise ValueError(S79_BLOCKED)
    scratch.mkdir(parents=True, exist_ok=True)
    for name, (_, md5) in EXPERT.items():
        assert digest(mapped / name, "md5") == md5, f"{name} digest differs"
    for name, (_, md5) in UNMAPPED.items():
        assert digest(unmapped / name, "md5") == md5, f"{name} digest differs"
    names = (yamnet / "yamnet_label_list.txt").read_text().splitlines()
    assert [names[i] for i in ROWS] == ORDER + ["Cat"], "label list order differs"
    net, raw = Yamnet(yamnet), {}

    def scored(key, path):
        try:
            raw[key] = net(decode(path, scratch), slice(None))
        except (subprocess.CalledProcessError, ValueError, AssertionError, wave.Error):
            return {"item": key, "named": FAILED}
        return {"item": key, **item(raw[key][:, ROWS], raw[key], names)}

    c0 = []
    for name, expected in C0_EXPECTED.items():
        full = net(decode(mapped / name, scratch), slice(None))
        r = expert_row({"file": name, "label": EXPERT[name][0], "scores": full[:, ROWS]})
        observed = (r["prediction"], r["qualifying_windows"], r["windows"])
        c0.append({"file": name, "expected": list(expected), "observed": list(observed)})
    c0_pass = all(r["expected"] == r["observed"] for r in c0)
    primary = [dict(scored(label, unmapped / n), label=label) for n, (label, _) in UNMAPPED.items()]
    v = verdicts(primary, None, None)
    inputs = {"yamnet_sha256": digest(yamnet / "yamnet.tflite"),
              "kappel_unmapped_md5": {n: m for n, (_, m) in UNMAPPED.items()}}
    result = {
        "test": "T-76 specificity", "plan_commit": PLAN_COMMIT, "threshold": THR,
        "inputs": inputs,
        "control_C0_replay_of_76": {"pass": c0_pass, "items": c0},
        "interpretable": c0_pass,
        **v,
        "pooled_non_target": "not computed: " + S79_BLOCKED,
        "decode_failures": [r["item"] for r in primary if r["named"] == FAILED],
        "robustness": robustness(primary, None, None),
        "primary_items": primary, "secondary_items": None, "purr_items": None,
    }
    (scratch / "raw_scores_private.json").write_text(json.dumps({key: s.tolist() for key, s in raw.items()}))
    return result


if __name__ == "__main__":
    if len(sys.argv) != 7:
        sys.exit(__doc__)
    out = run(sys.argv[1:6])
    Path(sys.argv[6]).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in out if not k.endswith("_items") and k != "inputs"}, indent=1))
