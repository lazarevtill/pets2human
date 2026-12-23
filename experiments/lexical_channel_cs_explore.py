"""T-86 exploratory checks, chosen after the scored run (not part of the frozen plan).

    python -I experiments/lexical_channel_cs_explore.py DIR OUT.json

1. Where did the selection value come from? Within-channel CS of the 35 selected pairs on the
   selection half S itself (in-sample), against their pooled CS on S.
2. Channel concentration: the largest single-channel share of each word's S occurrences, for
   the 35 selected words and for the other eligible words.
3. The account `video` field: does it carry the video number of the sentence name?
Aggregate output only.
"""

import gzip
import csv
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))  # our own module, not the data folder
import lexical_channel_cs as t  # noqa: E402


def main(folder, out):
    d = t.load(folder)
    cfg = t.setup(d)
    sel = t.select(d, cfg)
    top = sel["top"]
    words, dirs, classes = sel["eligible"][top], sel["dir"][top], sel["cls"][top]
    swapped = t.setup(d, swap=True)  # its E half is the primary's S half
    n, a, b, ga, gt = t.evaluate(d, swapped, words, dirs, classes, t.e_pairs(d, swapped))
    m_w, m_p, k = t.means(n.sum(1), a.sum(1), b.sum(1), ga.sum(1), gt.sum(1))
    ci = t.bootstrap(n, a, b, ga, gt)
    occ = cfg["occ_s"]
    grp = cfg["sent_grp"][d["occ_sent"][occ]]
    wrd = d["occ_word"][occ]
    top_share = {}
    for w in sel["eligible"]:
        g = grp[wrd == w]
        top_share[int(w)] = np.bincount(g).max() / len(g)
    chosen = [top_share[int(w)] for w in words]
    rest = [v for w, v in top_share.items() if w not in set(words.tolist())]
    q = lambda x: [round(float(v), 3) for v in np.percentile(x, [25, 50, 75])]
    acc = re.compile(r"^(.+)_video(\d+)_(\d+)_(\d+)$")
    same = total = 0
    for name, field in zip(d["names"], d["video_field"]):
        m = None if name.startswith("[") else acc.match(name)
        if m:
            total += 1
            same += field == f"video{m[2]}.mp4"
    with gzip.open(Path(folder) / "words/word_occurrences.csv.gz", "rt", newline="") as f:
        distinct_all = len({r["word"] for r in csv.DictReader(f)})
    res = {
        "exploratory": True,
        "in_sample_on_S": {"m_pooled_s": round(float(m_p), 4), "m_within_s": round(float(m_w), 4),
                           "share_within": round(float(m_w / m_p), 3), "pairs": k,
                           "bootstrap_over_S_groups": ci},
        "largest_channel_share_of_S_occurrences": {
            "selected_35_quartiles": q(chosen),
            "other_eligible_quartiles": q(rest), "other_eligible_words": len(rest),
            "selected_with_share_over_half": int(sum(v > 0.5 for v in chosen)),
            "other_with_share_over_half": int(sum(v > 0.5 for v in rest))},
        "account_video_field_equals_video_number": f"{same}/{total}",
        "distinct_words_all_rows": distinct_all,
    }
    Path(out).write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res))


if __name__ == "__main__":
    main(*sys.argv[1:3])
