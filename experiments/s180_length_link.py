"""S180: does each dog's share of "larger dog" choices follow how much longer that growl was? (T-99, dogs as units)

    python -I experiments/s180_length_link.py 265_2024_3452_MOESM1_ESM.xlsx > OUT.json

Pongrácz, Dobos, Zsilák, Faragó and Ferdinandy (2024), Behav Ecol Sociobiol 78:37, ESM 1, CC BY 4.0.
Plan: research/runs/2026-12-24-s180-choice-follows-growl-length.md. Prints aggregates only: never dog
names, listener numbers or sound file names.
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # so `python -I` finds the package
from experiments.growl_sex_label_audit import check_digest, read_workbook  # noqa: E402
from experiments.s180_listener_choice import LARGER, WOMAN, audit_mapping, chosen, records, sign_flip_p  # noqa: E402

SEED, DRAWS, SHUFFLES, BAR = 20261224, 10_000, 100_000, 0.4
CUES = ("cl", "pitchm", "dF")  # growl length, mean pitch, formant spacing
EXPECT = dict(mixed=dict(answers=2787, dogs=23, first=12), same_sex=dict(answers=4015, dogs=33))


def dogs(rows, sound, code, value):
    """Per dog: share choosing the growl whose `code` is `value`, its answer-weighted log cue ratios, stratum and pairs.

    The stratum is 1 if that growl was recorded in the first test. Pairs hold (log length ratio, share) per growl pair."""
    per = defaultdict(list)
    for r in rows:
        i = 1 if r[f"{code}1"] == value else 2
        a, b = (sound[r[f"sound{k}"]] for k in (i, 3 - i))
        per[r["name1"]].append((chosen(r) == i, r[f"trial{i}"] == 1, r[f"sound{i}"], r[f"sound{3 - i}"], *(np.log(a[c] / b[c]) for c in CUES)))
    out = []
    for name in sorted(per):
        v = per[name]
        if len({x[1] for x in v}) != 1:
            raise ValueError("a dog falls in both strata")
        pairs = defaultdict(list)
        for x in v:
            pairs[x[2], x[3]].append((x[4], x[0]))
        out.append(dict(share=np.mean([x[0] for x in v]), first=int(v[0][1]), pairs=[tuple(np.mean(p, axis=0)) for p in pairs.values()],
                        **{c: np.mean([x[4 + k] for x in v]) for k, c in enumerate(CUES)}))
    return out


def centred(x, stratum):
    x = np.asarray(x, float)
    return x - np.array([x[stratum == s].mean() for s in stratum])


def rho(x, y):
    a, b = (rankdata(v) for v in (x, y))
    a, b = a - a.mean(), b - b.mean()
    power = np.sqrt((a @ a) * (b @ b))
    return float(a @ b / power) if power > 0 else 0.0


def link(share, cue, stratum, draws=DRAWS, shuffles=SHUFFLES):
    """Spearman correlation after removing each recording-order group's mean, its permutation p and its interval."""
    share, cue, stratum = np.asarray(share, float), np.asarray(cue, float), np.asarray(stratum)
    x, y = centred(cue, stratum), centred(share, stratum)
    observed, rng = rho(x, y), np.random.default_rng(SEED)
    groups = [np.flatnonzero(stratum == s) for s in np.unique(stratum)]
    a, b = rankdata(x), rankdata(y)
    a, b = a - a.mean(), b - b.mean()
    hits = 0
    for _ in range(shuffles):
        order = np.arange(len(y))
        for g in groups:
            order[g] = rng.permutation(g)
        hits += abs(a @ b[order]) >= abs(a @ b) - 1e-9
    boot = []
    for _ in range(draws):
        pick = np.concatenate([rng.choice(g, len(g)) for g in groups])
        boot.append(rho(centred(cue[pick], stratum[pick]), centred(share[pick], stratum[pick])))
    return dict(rho=observed, ci95=np.percentile(boot, [2.5, 97.5]).tolist(), p=(1 + hits) / (1 + shuffles))


def within_dogs(rows):
    """Dogs with four growl pairs: share in the two pairs with the higher length ratio minus share in the other two."""
    diff = []
    for d in rows:
        if len(d["pairs"]) == 4:
            s = [share for _, share in sorted(d["pairs"])]
            diff.append((s[2] + s[3] - s[0] - s[1]) / 2)
    rng = np.random.default_rng(SEED)
    boot = np.mean(np.array(diff)[rng.integers(0, len(diff), (DRAWS, len(diff)))], axis=1)
    return dict(dogs=len(diff), mean=float(np.mean(diff)), ci95=np.percentile(boot, [2.5, 97.5]).tolist(),
                p_sign_flip=sign_flip_p(diff), dogs_above_zero=int(np.sum(np.array(diff) > 0)))


def verdict(r):
    if r["p"] <= .05 and r["rho"] > 0:
        return "supported"
    return "contradicted" if r["ci95"][1] < BAR else "inconclusive"


def holm(p):
    order, out, worst = sorted(p, key=p.get), {}, 0
    for k, name in enumerate(order):
        worst = max(worst, min(1, (len(p) - k) * p[name]))
        out[name] = worst
    return out


def block(rows, **kw):
    column = lambda k: [d[k] for d in rows]  # noqa: E731
    links = {c: link(column("share"), column(c), column("first"), **kw) for c in CUES}
    for c, p in holm({c: r["p"] for c, r in links.items()}).items():
        links[c]["p_holm"] = p
    return dict(dogs=len(rows), recorded_first=sum(column("first")), pairs=sum(len(d["pairs"]) for d in rows), links=links,
                longer_pairs_minus_shorter=within_dogs(rows))


def analyse(sheets, expect=EXPECT, **kw):
    rows = records(sheets, "data")
    sound = {r["sound"]: r for r in records(sheets, "acoust") if r["sound"] is not None}
    mapping = audit_mapping(rows, {k: v["w"] for k, v in sound.items()})
    if any(v for k, v in mapping.items() if not k.startswith("b_rows")):
        raise ValueError("choice mapping fails the parent's checks")
    t = [r for r in rows if r["test"] == "t"]
    mixed = [r for r in t if r["s_gender1"] != r["s_gender2"]]
    same = [r for r in t if r["s_gender1"] == r["s_gender2"]]
    woman, larger = dogs(mixed, sound, "s_gender", WOMAN), dogs(same, sound, "s_size", LARGER)
    got = dict(mixed=dict(answers=len(mixed), dogs=len(woman), first=sum(d["first"] for d in woman)), same_sex=dict(answers=len(same), dogs=len(larger)))
    if got != expect:
        raise ValueError(f"eligible set {got} is not the frozen {expect}")
    out = dict(woman_growl_23_dogs=block(woman, **kw), larger_stranger_growl_33_other_dogs=block(larger, **kw))
    return dict(verdict=verdict(out["woman_growl_23_dogs"]["links"]["cl"]), counts=got, **out)


def rounded(x):
    if isinstance(x, dict):
        return {k: rounded(v) for k, v in x.items()}
    if isinstance(x, list):
        return [rounded(v) for v in x]
    return round(x, 5) if isinstance(x, float) else x


if __name__ == "__main__":
    check_digest(sys.argv[1])
    print(json.dumps(rounded(analyse(read_workbook(sys.argv[1]))), indent=1))
