"""Do 13 S40 cats keep a recognizable meow from one recording to another? T-9 on new cats.
Frozen plan: research/runs/2026-12-22-t9-s40-identity-dates.md

    python -I experiments/cat_identity_s40.py XLSX

XLSX is Supplementary Material 2 of Russo, Schild and Knörnschild 2025 (S40), kept outside Git.
Output is aggregate JSON: no cat name, ID, file name, date or per-call value appears.
The parsing check runs first; outside its window nothing else is scored.
"""

import argparse
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
import zipfile
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # python -I leaves the repository off the path
from experiments.s40_meow_order import NAME, REL, ROWS, SHA256, SHEET, X  # noqa: E402

try:
    import numpy as np
    from scipy.stats import t as student
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name.split(".")[0] not in {"numpy", "scipy", "sklearn"}:
        raise
    np = None

SEED, ORDERS, DRAWS, CHUNK = 20261221, 20_000, 10_000, 2_000
PUBLISHED, WINDOW = .632, (.582, .682)  # leave-one-clip-out LDA in the paper's abstract, and the frozen range
MEASUREMENTS = ["duration", "centroid", *(f"MEAN_MFCC_{k:02d}" for k in range(1, 11))]
EXPECTED = {
    "recording": {"calls": 272, "cats": 13, "blocks": 49, "strata": [13, 13, 12, 6, 4, 1], "pairs": 78, "matches": 279},
    "token": {"calls": 272, "cats": 10, "blocks": 27, "pairs": 45, "matches": 68}}


def read(path):
    """File name, cat ID and the 12 measurements of every row of the meow sheet."""
    with zipfile.ZipFile(path) as book:
        targets = {r.get("Id"): r.get("Target") for r in ET.fromstring(book.read("xl/_rels/workbook.xml.rels"))}
        sheets = {s.get("name"): targets[s.get(REL)] for s in ET.fromstring(book.read("xl/workbook.xml")).iter(X + "sheet")}
        strings = ["".join(t.text or "" for t in si.iter(X + "t"))
                   for si in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        sheet = ET.fromstring(book.read("xl/" + sheets[SHEET]))
    table = [{c.get("r").rstrip("0123456789"): strings[int(c.find(X + "v").text)] if c.get("t") == "s"
              else c.find(X + "v").text for c in row.iter(X + "c") if c.find(X + "v") is not None}
             for row in sheet.iter(X + "row")]
    head = ["".join(table[0].get(c, "").split()) for c in "ADEFGHIJKLMNOP"]
    if head[:2] != ["filename", "catID"] or not all(h.startswith(m) for h, m in zip(head[2:], MEASUREMENTS)):
        raise ValueError("unexpected header in the meow sheet")
    rows = [(r["A"], r["D"], [float(r[c]) for c in "EFGHIJKLMNOP"]) for r in table[1:]]  # a gap stops here
    if not np.isfinite([r[2] for r in rows]).all():
        raise ValueError("a measurement is not finite")
    return rows


def admit(rows, probable=False):
    """Cat number, both session keys and measurements of each call; callers marked "probably" only on request."""
    kept = []
    for name, cat, values in rows:
        match = NAME.fullmatch(name)
        if not match:
            raise ValueError("unexpected file name")
        caller, number, _, _, token = match.groups()
        if probable or "wahrscheinlich" not in caller:
            kept.append((cat, int(number), (token[2:], token[:2]), values))  # a token sorts by month, then day
    cats = sorted({k[0] for k in kept})
    return {"cat": np.array([cats.index(k[0]) for k in kept]), "recording": [k[1] for k in kept],
            "token": [k[2] for k in kept], "x": np.array([k[3] for k in kept], float)}


def blocks(calls, session):
    """Blocks (cat, rank) of cats with two or more sessions, and each call's block (-1: not in one)."""
    keys = list(zip(calls["cat"].tolist(), calls[session]))
    order = {c: sorted({s for k, s in keys if k == c}) for c in sorted({k for k, _ in keys})}
    slots = [(c, r) for c, s in order.items() if len(s) > 1 for r in range(len(s))]
    index = {(c, order[c][r]): b for b, (c, r) in enumerate(slots)}
    return slots, np.array([index.get(k, -1) for k in keys])


def counts(calls, session):
    slots, _ = blocks(calls, session)
    size = np.unique([c for c, _ in slots], return_counts=True)[1].tolist()
    shared = [min(a, b) for a, b in combinations(size, 2)]
    return {"calls": len(calls["cat"]), "cats": len(size), "blocks": len(slots),
            "strata": np.unique([r for _, r in slots], return_counts=True)[1].tolist(),
            "pairs": len(shared), "matches": sum(n * (n - 1) // 2 for n in shared)}


def shuffles(slots, count, rng):
    """Row 0 is the true order; others permute whole blocks among the cats of the same rank."""
    order, rank = np.tile(np.arange(len(slots)), (count, 1)), np.array([r for _, r in slots])
    for r in np.unique(rank):
        k = np.flatnonzero(rank == r)
        order[1:, k] = k[rng.random((count - 1, len(k))).argsort(1)]
    return order


def accuracy(calls, slots, block, order, without=None):
    """Matching accuracy of each order: the match is right if (a_i - a_j)' S^-1 (b_i - b_j) > 0.

    S is the pooled within-cat covariance of every cat except i, j and `without`, under that order's
    labels. Matches are averaged within a pair of cats, then pairs equally.
    """
    x, cat, owner = calls["x"], calls["cat"], np.array([c for c, _ in slots])
    n = np.bincount(block[block >= 0], minlength=len(slots))
    total = np.array([x[block == b].sum(0) for b in range(len(slots))])
    square = np.array([x[block == b].T @ x[block == b] for b in range(len(slots))])
    mean = total / n[:, None]

    def scatter(size, total, square):  # sum of squares about the cat's own mean, and its degrees of freedom
        return square - total[..., :, None] * total[..., None, :] / np.asarray(size)[..., None, None], size - 1

    fixed = [scatter(len(v), v.sum(0), v.T @ v) for v in
             (x[cat == c] for c in np.unique(cat) if c not in owner)]  # cats that never move
    eligible = np.unique(owner)
    out = []
    for part in np.array_split(order, max(1, len(order) // CHUNK)):
        own = {c: scatter(*(v[part[:, owner == c]].sum(1) for v in (n, total, square))) for c in eligible}
        keep = [c for c in eligible if c != without]
        s, df = (sum(v[k] for v in [own[c] for c in keep] + fixed) for k in (0, 1))
        pairs = []
        for i, j in combinations(keep, 2):
            ranks = min((owner == i).sum(), (owner == j).sum())
            gap = mean[part[:, owner == i][:, :ranks]] - mean[part[:, owner == j][:, :ranks]]
            metric = (s - own[i][0] - own[j][0]) / np.asarray(df - own[i][1] - own[j][1])[:, None, None]
            gain = gap @ np.linalg.solve(metric, gap.swapaxes(1, 2))
            gain = gain[:, *np.triu_indices(ranks, 1)]
            pairs.append(np.where(np.abs(gain) < 1e-9, .5, gain > 0).mean(1))
        out.append(np.mean(pairs, 0))
    return np.concatenate(out)


def matching(calls, session, orders):
    """The frozen matching test: accuracy, one-sided permutation p and delete-one-cat jackknife."""
    calls = {**calls, "x": (calls["x"] - calls["x"].mean(0)) / calls["x"].std(0)}
    slots, block = blocks(calls, session)
    score = accuracy(calls, slots, block, shuffles(slots, orders, np.random.default_rng(SEED)))
    true = np.arange(len(slots))[None]
    left = np.array([accuracy(calls, slots, block, true, c)[0] for c in sorted({c for c, _ in slots})])
    half = student.ppf(.975, len(left) - 1) * np.sqrt((len(left) - 1) * left.var())
    return {**counts(calls, session), "accuracy": score[0], "p": np.mean(score >= score[0] - 1e-9),
            "ci95": np.clip([score[0] - half, score[0] + half], 0, 1).tolist(),
            "range_dropping_one_cat": [left.min(), left.max()], "null_mean": score[1:].mean()}


def verdict(p, ci):
    if p <= .01 and ci[0] > .5:
        return "supported within scope"
    return "contradicted" if p > .05 and ci[1] < .75 else "inconclusive"


def named(calls, group):
    """Whether LDA names each call's cat after fitting on every call outside that call's group."""
    x, cat, right = calls["x"], calls["cat"], np.zeros(len(calls["cat"]), bool)
    for g in np.unique(group):
        held = group == g
        right[held] = LinearDiscriminantAnalysis().fit(x[~held], cat[~held]).predict(x[held]) == cat[held]
    return right


def naming(calls, session, clip_out):
    """S2 and S2b: mean recall over cats with two or more sessions, one clip or the whole session left out."""
    slots, block = blocks(calls, session)
    session_out = named(calls, np.where(block < 0, block.max() + 1 + np.arange(len(block)), block))
    recall = np.array([[right[calls["cat"] == c].mean() for right in (clip_out, session_out)]
                       for c in sorted({c for c, _ in slots})])
    gap = recall[:, 0] - recall[:, 1]
    draws = gap[np.random.default_rng(SEED).integers(len(gap), size=(DRAWS, len(gap)))].mean(1)
    ci = np.percentile(draws, [2.5, 97.5]).tolist()
    return {"cats": len(gap), "clip_out": recall[:, 0].mean(), "session_out": recall[:, 1].mean(),
            "gap": gap.mean(), "gap_ci95": ci, "inflation": "supported" if ci[0] > 0 else "not supported"}


def score(calls, everything):
    """The frozen order: parsing check, then the primary test, S1, S2 and S2b."""
    published_set = named(everything, np.arange(len(everything["cat"]))).mean()
    report = {"parsing_check": {"calls": len(everything["cat"]), "clip_out_accuracy": published_set,
                                "published": PUBLISHED, "window": WINDOW}}
    if not WINDOW[0] <= published_set <= WINDOW[1]:
        return report | {"verdict": "stopped: the parsing check failed, nothing else was scored"}
    primary, clip_out = matching(calls, "recording", ORDERS), named(calls, np.arange(len(calls["cat"])))
    return report | {"verdict": verdict(primary["p"], primary["ci95"]), "primary_recordings": primary,
                     "s1_days": matching(calls, "token", ORDERS), "s2_naming_recording_out": naming(calls, "recording", clip_out),
                     "s2b_naming_day_out": naming(calls, "token", clip_out)}


def load(path):
    """Eligible calls and all 276, or an error if the file or any frozen count differs from the plan."""
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != SHA256:
        raise ValueError("workbook differs from the pinned S40 supplement")
    rows = read(path)
    if len(rows) != ROWS or len({cat for _, cat, _ in rows}) != 14:
        raise ValueError("the meow sheet does not hold 276 rows of 14 cats")
    calls = admit(rows)
    for session, expected in EXPECTED.items():
        found = counts(calls, session)
        if {k: found[k] for k in expected} != expected:
            raise ValueError(f"{session} counts {found} differ from the frozen plan")
    return calls, admit(rows, probable=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("workbook", type=Path)
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/c01_requirements.txt first\n")
    result = json.dumps(score(*load(args.workbook)), default=float)
    print(json.dumps(json.loads(result, parse_float=lambda v: round(float(v), 5)), indent=1))
