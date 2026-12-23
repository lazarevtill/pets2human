"""T-86 exploratory checks added after the independent check (not part of the frozen plan).

    python -I experiments/lexical_channel_cs_after_check.py DIR OUT.json

1. Split draws: the primary, unchanged, with 20 other salts for the channel split hash.
2. Concentration: top-5 share and effective number of groups (1 / sum p^2) of joined occurrences.
3. Frequency rank of the 35 selected words among non-noisy words, against the paper's
   "200 words with the highest occurrence counts".
4. Videos inside S: each S channel's videos split by hash into A and B; the top 35 picked on A
   with the plan's rule, scored on B with B's own channel base rates. E is not touched.
The scored harness is imported unchanged. Aggregate output only.
"""

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))  # our own module, not the data folder
import lexical_channel_cs as t  # noqa: E402

SPLIT_SALTS = range(1, 21)
VIDEO_SALTS = range(1, 6)


def split_cfg(base, side):
    """A setup() config whose S and E halves are given per sentence ('S', 'E' or '');
    groups keep base's group keys, and E's strata are its groups (channel base rates)."""
    gkey = [p[1] for p in base["parsed"]]
    s_groups = sorted({gkey[i] for i in np.flatnonzero(side == "S")})
    e_groups = sorted({gkey[i] for i in np.flatnonzero(side == "E")})
    si = {k: i for i, k in enumerate(s_groups)}
    ei = {k: i for i, k in enumerate(e_groups)}
    sent_grp = np.array([si[k] if h == "S" else ei[k] if h == "E" else -1
                         for k, h in zip(gkey, side)])
    return {**base, "sent_half": side, "sent_grp": sent_grp,
            "sent_strat": np.where(side == "E", sent_grp, -1),
            "n_s": len(s_groups), "n_e": len(e_groups), "n_strata": len(e_groups)}


def with_occ(d, cfg):
    occ_half = cfg["sent_half"][d["occ_sent"]]
    return {**cfg, "occ_s": np.flatnonzero(occ_half == "S"), "occ_e": np.flatnonzero(occ_half == "E")}


def concentration(d, cfg, half):
    occ = cfg["occ_s"] if half == "S" else cfg["occ_e"]
    c = np.sort(np.bincount(cfg["sent_grp"][d["occ_sent"][occ]]))[::-1]
    p = c / c.sum()
    return {"groups_with_words": int((c > 0).sum()), "top5_share": round(float(p[:5].sum()), 3),
            "effective_groups": round(float(1 / (p ** 2).sum()), 1)}


def score(d, cfg):
    """The primary's selection, evaluation, bootstrap and rule on any config."""
    sel = t.select(d, cfg)
    top = sel["top"]
    words, dirs, classes = sel["eligible"][top], sel["dir"][top], sel["cls"][top]
    n, a, b, ga, gt = t.evaluate(d, cfg, words, dirs, classes, t.e_pairs(d, cfg))
    m_w, m_p, k = t.means(n.sum(1), a.sum(1), b.sum(1), ga.sum(1), gt.sum(1))
    ci = t.bootstrap(n, a, b, ga, gt)
    r = m_w / m_p
    return {"groups_s": cfg["n_s"], "groups_e": cfg["n_e"], "eligible_words": int(len(sel["eligible"])),
            "evaluable_pairs": k, "m_s": round(float(sel["cs_s"][top][n.sum(1) > 0].mean()), 4),
            "m_pooled_e": round(float(m_p), 4), "m_within_e": round(float(m_w), 4),
            "bootstrap": ci, "verdict_rule_applied": t.verdict(k, ci["m_within"], r, ci["r"]),
            "concentration_s": concentration(d, cfg, "S"),
            "concentration_e": concentration(d, cfg, "E")}, sel


def channel_split(d, base, salt):
    side = np.array(["" if k is None or kind not in ("channel", "account") else t.half(k, salt)
                     for kind, k, _ in base["parsed"]])
    return with_occ(d, split_cfg(base, side))


def video_split(d, base, salt):
    in_s = base["sent_half"] == "S"
    side = np.array([t.half(p[2], salt) if s else "" for p, s in zip(base["parsed"], in_s)])
    return with_occ(d, split_cfg(base, side))


def summary(runs):
    get = lambda k: [r[k] for r in runs]
    verdicts = {}
    for r in runs:
        verdicts[r["verdict_rule_applied"]] = verdicts.get(r["verdict_rule_applied"], 0) + 1
    rng = lambda x: [round(min(x), 4), round(float(np.median(x)), 4), round(max(x), 4)]
    return {"draws": len(runs), "verdicts": verdicts,
            "m_s_min_median_max": rng(get("m_s")),
            "m_pooled_e_min_median_max": rng(get("m_pooled_e")),
            "m_within_e_min_median_max": rng(get("m_within_e")),
            "m_within_upper_min_median_max": rng([r["bootstrap"]["m_within"][1] for r in runs]),
            "draws_with_m_within_lower_above_0": sum(r["bootstrap"]["m_within"][0] > 0 for r in runs),
            "draws_with_m_within_lower_above_bar": sum(r["bootstrap"]["m_within"][0] > t.BAR for r in runs)}


def frequency_ranks(d, sel):
    noisy = np.array([t.is_noisy(w) for w in d["words"]])
    count = np.bincount(d["occ_word"], minlength=len(d["words"]))  # all joined occurrences
    clean = [i for i in np.argsort(-count, kind="stable") if not noisy[i]]
    rank = {int(w): k + 1 for k, w in enumerate(clean)}
    chosen = [rank[int(w)] for w in sel["eligible"][sel["top"]]]
    top200 = set(clean[:200])
    return {"rule": "non-noisy words ranked by all joined occurrences, ties by first appearance",
            "selected_ranks_sorted": sorted(chosen),
            "selected_in_top35": sum(r <= 35 for r in chosen),
            "selected_median_rank": float(np.median(chosen)),
            "selected_outside_top200": sum(r > 200 for r in chosen),
            "top200_that_are_eligible": len(top200 & set(sel["eligible"].tolist()))}


def main(folder, out):
    d = t.load(folder)
    base = t.setup(d)
    primary, sel = score(d, channel_split(d, base, t.SEED))
    scored = t.run(d)[0]
    assert all(primary[k] == scored[k] for k in ("m_s", "m_pooled_e", "m_within_e", "bootstrap")), \
        "split_cfg does not reproduce the scored primary"
    splits = {}
    for salt in SPLIT_SALTS:
        splits[str(salt)] = score(d, channel_split(d, base, salt))[0]
        print("split", salt, json.dumps(splits[str(salt)]), flush=True)
    videos = {}
    for salt in VIDEO_SALTS:
        videos[str(salt)] = score(d, video_split(d, base, salt))[0]
        print("video", salt, json.dumps(videos[str(salt)]), flush=True)
    res = {
        "exploratory": True,
        "primary_reproduced": True,
        "primary_concentration": {"S": primary["concentration_s"], "E": primary["concentration_e"]},
        "split_salts": {"note": "salt replaces 20261223 in the split hash only; bootstrap seed unchanged",
                        "summary": summary(list(splits.values())), "runs": splits},
        "frequency_rank_of_selected": frequency_ranks(d, sel),
        "videos_within_S": {"note": "S channels only; A plays S and B plays E; E untouched",
                            "summary": summary(list(videos.values())), "runs": videos},
    }
    Path(out).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:3])
