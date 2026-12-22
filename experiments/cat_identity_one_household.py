"""Do ten cats sharing one home keep recognizable meows from one month to the next, beyond
the background of the same clips? Plan: research/runs/2026-12-21-cat-identity-one-household.md

    python -m experiments.cat_identity_one_household WAV_DIR

WAV_DIR holds the CatMeows dataset.zip clips, kept outside Git. The printed JSON is
aggregate only: cats are numbered by clip count and no source identifier appears.
"""

import argparse
import json
import os
import re
import wave
from collections import Counter
from functools import partial
from itertools import combinations
from pathlib import Path

from experiments.c01_handle_control import admit as require_catmeows

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
try:
    import numpy as np
    from scipy.stats import t as student
except ImportError:  # the offline CI has no third-party packages; naming and layout still run
    np = None

RATE, SEED, PERMUTATIONS = 8000, 20261221, 20000
HANDLE, EDGE = 4000, 3200  # 0.5 s documented handle; outer 0.4 s kept as background
NAME = re.compile(r"([BFI])_(\w{5})_(?:EU|MC)_([FM])[IN]_(\w{5})_(\d)\d\d\.wav")
CELLS = [("B", 1), ("B", 2), ("B", 3), ("F", 1), ("F", 2), ("F", 3), ("I", 1), ("I", 2), ("I", 3), ("I", 4)]


def admit(names):
    """Return kept (name, situation, cat, sex, home, session) rows and the number dropped.

    A cat lives in one home, so its minority owner code is a filename error (C01 audit).
    """
    rows, owners = [], {}
    for name in sorted(names):
        match = NAME.fullmatch(name)
        if not match:
            raise ValueError("unexpected clip name")
        rows.append((name, *match.groups()[:-1], int(match[5])))
        owners.setdefault(match[2], Counter())[match[4]] += 1
    kept = [r for r in rows if r[4] == owners[r[2]].most_common(1)[0][0]]
    return kept, len(rows) - len(kept)


def matchings(blocks, *, cross_situation=False, group=None):
    """Two cats i, j that both have a block in cell u and in cell v of another session number.

    Blocks are (cat, situation, session). Rows are (i, j, i in u, i in v, j in u, j in v);
    the last four index `blocks`.
    """
    where = {(b[1:], b[0]): k for k, b in enumerate(blocks)}
    cells, cats = sorted({b[1:] for b in blocks}), sorted({b[0] for b in blocks})
    return [(i, j, where[u, i], where[v, i], where[u, j], where[v, j])
            for u, v in combinations(cells, 2)
            if u[1] != v[1] and not (cross_situation and u[0] == v[0])
            for i, j in combinations(cats, 2)
            if all((c, k) in where for c in (u, v) for k in (i, j))
            and (group is None or group[i] == group[j])]


def verdict(p, vocal_ci, delta_ci):
    if p <= .01:
        return "supported within scope"  # passes Holm whatever the other four tests give
    if p <= .05:
        return "decided by Holm across the five tests"
    return "contradicted" if delta_ci[1] < 0 or vocal_ci[1] < .75 else "inconclusive"


def framed(x, size=200):
    return x[np.arange(0, len(x) - size + 1, 80)[:, None] + np.arange(size)]


def summary(*segments):
    """C01 cepstra: 25 ms frames, 20 HTK-mel bands 100-3800 Hz, log(band + 1), DCT-II 0-12.

    Mean of coefficients 1-12 and SD of 0-12. The mean of 0 is recording level: left out.
    """
    mel = np.linspace(*(2595 * np.log10(1 + np.array([100, 3800]) / 700)), 22)
    edge, freq = 700 * (10 ** (mel / 2595) - 1), np.arange(129)[:, None] * RATE / 256
    bank = np.clip(np.minimum((freq - edge[:-2]) / np.diff(edge)[:-1],
                              (edge[2:] - freq) / np.diff(edge)[1:]), 0, None)
    k, n = np.arange(13)[:, None], np.arange(20)
    dct = np.sqrt(2 / 20) * np.cos(np.pi * k * (2 * n + 1) / 40)
    dct[0] /= np.sqrt(2)
    power = [np.abs(np.fft.rfft(framed(s - s.mean()) * np.hanning(200), 256)) ** 2 for s in segments]
    c = np.log(np.concatenate(power) @ bank + 1) @ dct.T
    return np.r_[c.mean(0)[1:], c.std(0)]


def pitch(core):
    """Median, 10-90% spread and last-minus-first-third change of log2 F0 (100-1333 Hz).
    Unlike the spectrum, pitch cannot be changed by how a headset sits."""
    f0, voiced = track(core)
    f0 = f0[voiced] if voiced.sum() > 2 else f0
    third = max(len(f0) // 3, 1)
    return np.r_[np.median(f0), np.subtract(*np.percentile(f0, [90, 10])), f0[-third:].mean() - f0[:third].mean()]


def track(core):
    """Log2 F0 and voicing of each 50 ms frame, every 10 ms (frame k starts at sample 80k).

    Boersma (1993): autocorrelation of Hann frames divided by that of the window, at eighth-
    sample steps; the shortest period within 90% of the best wins. Voiced: peak at least 0.6 and
    energy within 25 dB of the loudest frame.
    """
    f, window = framed(core - core.mean(), 400), np.hanning(400)
    power = np.abs(np.fft.rfft(np.vstack([f, np.ones(400)]) * window, 1024)) ** 2
    r = np.fft.irfft(power, 8192)[:, :642]
    r = r[:-1] / (r[:-1, :1] + 1e-9) / (r[-1] / r[-1, 0])
    left, mid, right = r[:, 47:-2], r[:, 48:-1], r[:, 49:]  # periods of 6 to 80 samples
    peak = (mid >= left) & (mid > right) & (mid >= .9 * mid.max(1, keepdims=True))
    f0 = np.log2(8 * RATE / (48 + np.where(peak.any(1), peak.argmax(1), mid.argmax(1))))
    level = (f ** 2).sum(1)
    return f0, (mid.max(1) >= .6) & (level >= level.max() * 10 ** -2.5)


def read(path):
    with wave.open(str(path)) as audio:
        if audio.getparams()[:3] != (1, 2, RATE):
            raise ValueError("expected mono 16-bit 8 kHz audio")
        x = np.frombuffer(audio.readframes(audio.getnframes()), "<i2").astype(float)
    core = x[HANDLE:-HANDLE]
    if len(core) < 400:
        raise ValueError("no usable vocal core between the handles")
    duration = np.log(len(core) / RATE)
    return {"vocal": np.r_[summary(core), duration], "handles": summary(x[:EDGE], x[-EDGE:]),
            "pitch": np.r_[pitch(core), duration]}


def whitener(clips, cat):
    """Scale and rotate features so that ordinary within-cat variation is about equal in every
    direction. Learned from cats in other homes only; correlations are shrunk halfway to zero."""
    _, cat = np.unique(cat, return_inverse=True)
    centre = np.array([clips[cat == c].mean(0) for c in range(cat.max() + 1)])
    cov = (clips - centre[cat]).T @ (clips - centre[cat]) / (len(clips) - len(centre))
    sd = np.sqrt(np.diag(cov))
    sd[sd < 1e-9] = 1  # a constant feature
    value, vector = np.linalg.eigh(.5 * cov / np.outer(sd, sd) + .5 * np.eye(len(sd)))
    return (vector / np.sqrt(value)) @ vector.T / sd[:, None]


def shuffles(blocks, count, rng):
    """Row 0 is the true order; others permute whole blocks among the cats of the same cell."""
    order, cell = np.tile(np.arange(len(blocks)), (count, 1)), np.array([CELLS.index(b[1:]) for b in blocks])
    for c in np.unique(cell):
        k = np.flatnonzero(cell == c)
        order[1:, k] = k[rng.random((count - 1, len(k))).argsort(1)]
    return order


def correct(means, order, rows):
    """1 where pairing each cat with itself fits better than swapping the two cats, 0.5 if tied."""
    means = means - means.mean(0)
    gram = means @ means.T
    iu, iv, ju, jv = (order[:, k] for k in np.array(rows).T[2:])
    gain = gram[iu, iv] + gram[ju, jv] - gram[iu, jv] - gram[ju, iv]
    return np.where(np.abs(gain) < 1e-9, .5, gain > 0)


def compare(vocal, handles, order, rows):
    """Matching accuracy with each pair of cats weighted equally, permutation p-values (both arms
    use the same shuffles) and delete-one-cat jackknife t intervals."""
    pair = np.array(rows)[:, :2]
    cats, (_, key, size) = np.unique(pair), np.unique(pair, axis=0, return_inverse=True, return_counts=True)
    weight = (1 / size)[key.ravel()]
    drop = np.array([weight * (pair != c).all(1) for c in cats])
    weight, drop = weight / weight.sum(), drop / drop.sum(1, keepdims=True)
    hit = [correct(m, order, rows) for m in (vocal, handles)]
    out = {"cats": len(cats), "cat_pairs": len(size), "matchings": len(rows)}
    for name, h in (("vocal", hit[0]), ("handles", hit[1]), ("delta", hit[0] - hit[1])):
        score, left = h @ weight, drop @ h[0]
        half = student.ppf(.975, len(cats) - 1) * np.sqrt((len(cats) - 1) * left.var())
        ci = np.clip([score[0] - half, score[0] + half], -1 if name == "delta" else 0, 1).tolist()
        out[name] = {"estimate": score[0], "ci95": ci,
                     "p": np.mean(score >= score[0] - 1e-9), "range_dropping_one_cat": [left.min(), left.max()]}
    out["p_primary"] = max(out["vocal"]["p"], out["delta"]["p"])
    out["per_cat_vocal_handles"] = {f"C{c + 1:02d}": [np.average(h[0], weights=weight * (pair == c).any(1))
                                                     for h in hit] for c in cats}
    return out


def naming(z, cat, block, session):
    """Ten-way nearest-centroid naming, leaving out one clip (as usually published) or the whole
    session number. A centroid averages block means. Returns balanced accuracy."""
    owner, out = np.array([cat[block == b][0] for b in range(block.max() + 1)]), {}
    for rule, hidden in (("clip_out", np.eye(len(z), dtype=bool)), ("session_out", session[:, None] == session)):
        guess = np.empty(len(z), int)
        for k, hide in enumerate(hidden):
            use = (block[:, None] == np.arange(len(owner))) & ~hide[:, None]
            seen = use.any(0)
            means = use[:, seen].T @ z / use[:, seen].sum(0)[:, None]
            centre = np.array([means[owner[seen] == c].mean(0) for c in range(cat.max() + 1)])
            guess[k] = ((centre - z[k]) ** 2).sum(1).argmin()
        out[rule] = np.mean([(guess[cat == c] == c).mean() for c in range(cat.max() + 1)])
    return out


def tidy(x):
    if isinstance(x, dict):
        return {k: tidy(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [tidy(v) for v in x]
    return round(float(x), 5) if isinstance(x, (float, np.floating)) else x


def run(folder, *, permutations=PERMUTATIONS):
    """Score CatMeows 1.0.2 only: a missing, changed or extra clip stops the run."""
    require_catmeows(folder)
    return evaluate(folder, permutations=permutations)


def evaluate(folder, *, permutations=PERMUTATIONS):
    rows, dropped = admit(p.name for p in Path(folder).glob("*.wav"))
    shared = Counter(home for _, home in {(r[2], r[4]) for r in rows}).most_common(1)[0][0]
    ours, away = [r for r in rows if r[4] == shared], [r for r in rows if r[4] != shared]
    count = Counter((r[2], r[1], r[5]) for r in ours)
    sizes = {c: [-count[c, *cell] for cell in CELLS] for c in {r[2] for r in ours}}
    names = sorted(sizes, key=lambda c: (sum(sizes[c]), sizes[c]))  # most clips first
    labels = [(names.index(r[2]), r[1], r[5]) for r in ours]
    blocks = sorted(set(labels))
    cat, block = np.array([b[0] for b in labels]), np.array([blocks.index(b) for b in labels])
    clips, z, means = [read(Path(folder) / r[0]) for r in ours + away], {}, {}
    for arm in clips[0]:
        x = np.array([c[arm] for c in clips])
        z[arm] = x[:len(ours)] @ whitener(x[len(ours):], [r[2] for r in away])
        means[arm] = np.array([z[arm][block == b].mean(0) for b in range(len(blocks))])
    order = shuffles(blocks, permutations, np.random.default_rng(SEED))
    score = partial(compare, means["vocal"], means["handles"], order)
    primary, sex = score(matchings(blocks)), {names.index(r[2]): r[3] for r in ours}
    return tidy({
        "dropped_miscoded_duplicates": dropped, "clips": len(ours), "blocks": len(blocks),
        "metric_from": {"clips": len(away), "cats": len({r[2] for r in away}), "homes": len({r[4] for r in away})},
        "clips_per_cat": {f"C{k + 1:02d}": -sum(sizes[c]) for k, c in enumerate(names)},
        "verdict": verdict(primary["p_primary"], primary["vocal"]["ci95"], primary["delta"]["ci95"]),
        "primary_other_session": primary,
        "secondary": {
            "other_session_and_other_situation": score(matchings(blocks, cross_situation=True)),
            "same_sex_pairs_only": score(matchings(blocks, group=sex)),
            "pitch_and_duration_as_vocal_arm": compare(means["pitch"], means["handles"], order, matchings(blocks)),
            "ten_way_naming_balanced_accuracy": {
                arm: naming(z[arm], cat, block, np.array([r[5] for r in ours])) for arm in ("vocal", "handles")}}})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/cat_identity_one_household_requirements.txt first\n")
    print(json.dumps(run(args.folder), indent=1))
