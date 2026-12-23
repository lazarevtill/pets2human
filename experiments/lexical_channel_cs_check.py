"""T-86 self-check: a second, loop-based computation of the scored point estimates.

    python -I experiments/lexical_channel_cs_check.py DIR

Shares no code with lexical_channel_cs.py. Recomputes the split, the 35 selected pairs, M_S,
M_pooled and M_within on E from the raw files with plain Python. Prints aggregates only.
"""

import csv
import gzip
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict

# Noise IDs from UTA-ACL2/canineLexical (65f3c757). See the MIT notice in lexical_channel_cs.py.
NOISE = {4, 10, 20, 23, 24, 32, 37, 39, 50, 52, 53, 54, 65, 71, 72, 78, 79,
         82, 85, 87, 89, 108, 109, 114, 119, 120, 122, 134, 137}


def side(ws, we, cs, ce):
    """Algorithm 1, written out again: set of 'b', 'a' (before, after) for one pair."""
    if ce <= ws:
        return "b"
    if we <= cs:
        return "a"
    if ws <= cs and ce <= we:
        return ""
    if ws < ce <= we:
        return "b" if (ws - cs) / (ce - cs) >= 0.5 else ""
    if ws <= cs < we:
        return "a" if (ce - we) / (ce - cs) >= 0.5 else ""
    if cs <= ws < we <= ce:
        left, right, mid = ws - cs, ce - we, we - ws
        if mid >= left and mid >= right:
            return ""
        return ("b" if left / (ce - cs) >= 0.3 else "") + ("a" if right / (ce - cs) >= 0.3 else "")
    return ""


def group(name):
    m = re.match(r"^\[([^\]]+)\]_\[[^\]]+\]_\d+_\d+$", name)
    if m:
        return "channel:" + m[1]
    m = re.match(r"^(.+)_video\d+_\d+_\d+$", name)
    return "account:" + m[1] if m else None


def main(folder):
    sent = {}
    for line in open(f"{folder}/activity/train_activity.jsonlines"):
        if line.strip():
            r = json.loads(line)
            sent[r["name"]] = (r["start"], r["clips"], group(r["name"]))
    halves = {}
    # cnt[half][(word, dir)][cls] and per-group versions
    pooled = {"S": defaultdict(Counter), "E": defaultdict(Counter)}
    base = {"S": defaultdict(Counter), "E": defaultdict(Counter)}
    by_g = defaultdict(Counter)        # (group, word, dir) -> class counts, E only
    g_base = defaultdict(Counter)      # (group, dir) -> class counts, E only
    occ_s, grp_s = Counter(), defaultdict(set)
    with gzip.open(f"{folder}/words/word_occurrences.csv.gz", "rt", newline="") as f:
        for r in csv.DictReader(f):
            s = sent.get(r["filename"][:-4])
            if s is None or s[2] is None:
                continue
            start, clips, g = s
            if g not in halves:
                h = hashlib.sha256(f"20261223|{g}".encode()).hexdigest()
                halves[g] = "S" if int(h[:16], 16) % 2 == 0 else "E"
            hv, w = halves[g], r["word"]
            ws, we = start + float(r["start_time"]), start + float(r["end_time"])
            if hv == "S":
                occ_s[w] += 1
                grp_s[w].add(g)
            for c in clips:
                for dr in side(ws, we, c["start"], c["end"]):
                    pooled[hv][(w, dr)][c["class_id"]] += 1
                    base[hv][dr][c["class_id"]] += 1
                    if hv == "E":
                        by_g[(g, w, dr)][c["class_id"]] += 1
                        g_base[(g, dr)][c["class_id"]] += 1

    def cs(half, w, dr, a):
        n = sum(pooled[half][(w, dr)].values())
        if n == 0:
            return None
        return pooled[half][(w, dr)][a] / n - base[half][dr][a] / sum(base[half][dr].values())

    def noisy(w):
        p = [int(x) for x in w.split("-")]
        return sum(x in NOISE for x in p) / len(p) >= 0.5

    best = []
    for w in occ_s:
        if noisy(w) or occ_s[w] < 30 or len(grp_s[w]) < 5:
            continue
        cands = [(cs("S", w, dr, a), -a, dr == "b") for a in range(16) for dr in "ba"]
        cands = [c for c in cands if c[0] is not None]
        if cands:
            v, na, isb = max(cands)
            best.append((-v, w, -na, "b" if isb else "a"))
    best.sort()
    top = best[:35]
    m_s = sum(-v for v, *_ in top) / len(top)
    pooled_e, within_e = [], []
    for _, w, a, dr in top:
        n = A = B = 0.0
        for (g, ww, d2), cnt in by_g.items():
            if ww != w or d2 != dr:
                continue
            k = sum(cnt.values())
            n += k
            A += cnt[a]
            B += k * g_base[(g, dr)][a] / sum(g_base[(g, dr)].values())
        if n:
            pooled_e.append(cs("E", w, dr, a))
            within_e.append((A - B) / n)
    print(json.dumps({
        "groups": Counter(halves.values()), "eligible_words": len(best),
        "selected_words": sorted(w for _, w, _, _ in top),
        "m_s": round(m_s, 4), "m_pooled_e": round(sum(pooled_e) / len(pooled_e), 4),
        "m_within_e": round(sum(within_e) / len(within_e), 4), "evaluable": len(within_e)}))


if __name__ == "__main__":
    main(sys.argv[1])
