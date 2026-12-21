"""Paired D01 segmentation. Times are integer microseconds, intervals half-open."""

from collections import defaultdict
from zipfile import ZipFile

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

from .inputs import FRAME, RATE, SEED, decode

STEP = 20_000
TOL = 100_000
RULES = ("broadband", "band")
CONDITIONS = ("primary", "shifted", "without_human")


def masks(samples):
    frames = samples[:len(samples) // FRAME * FRAME].reshape(-1, FRAME)
    window = np.hanning(FRAME)
    hz = np.fft.rfftfreq(FRAME, 1 / RATE)
    band = (hz >= 2000) & (hz <= 8000)
    energy = np.empty((len(frames), 2))
    for start in range(0, len(frames), 512):
        batch = frames[start:start + 512]
        centered = batch - batch.mean(axis=1, keepdims=True)
        power = np.abs(np.fft.rfft(centered * window)) ** 2
        energy[start:start + len(batch), 0] = power.sum(axis=1)
        energy[start:start + len(batch), 1] = power[:, band].sum(axis=1)
    for values in energy.T:
        selected = np.zeros(len(frames), dtype=bool)
        selected[np.argsort(-values, kind="stable")[:(len(frames) + 4) // 5]] = True
        yield selected


def intervals(mask):
    edges = np.flatnonzero(np.diff(mask, prepend=False, append=False)).tolist()
    merged = []
    for start, end in zip(edges[::2], edges[1::2]):
        if merged and start - merged[-1][1] <= 2:
            merged[-1] = merged[-1][0], end
        else:
            merged.append((start, end))
    return [(a * STEP, b * STEP) for a, b in merged if b - a >= 3]


def exclude_human(events, humans):
    return [(a, b) for a, b in events
            if not any(a < y + TOL and b > x - TOL for x, y in humans)]


def matches(refs, proposals):
    # Both lists are disjoint internally, so both endpoints are monotone.
    # An early endpoint can never catch up to a later candidate. When both
    # first events match, crossing pairs can be uncrossed without losing a hit.
    i = j = hits = 0
    while i < len(refs) and j < len(proposals):
        a, b = refs[i]
        x, y = proposals[j]
        if a < x - TOL or b < y - TOL:
            i += 1
        elif x < a - TOL or y < b - TOL:
            j += 1
        else:
            i += 1
            j += 1
            hits += 1
    return hits


def graph_recount(refs, proposals):
    # Separate route: no reliance on ordering or the scan's candidate choices.
    left = np.asarray(refs, dtype=np.int64).reshape(-1, 1, 2)
    right = np.asarray(proposals, dtype=np.int64).reshape(1, -1, 2)
    edges = np.max(np.abs(left - right), axis=2) <= 100_000
    pairs = maximum_bipartite_matching(csr_matrix(edges), perm_type="column")
    return int(np.count_nonzero(pairs >= 0))


def counts(refs, proposals):
    hits = matches(refs, proposals)
    if hits != graph_recount(refs, proposals):
        raise ValueError("Match recount failed")
    return hits, len(proposals) - hits, len(refs) - hits


def evaluate(root, sessions):
    # Pool counts within dog, never match across session boundaries.
    totals = defaultdict(lambda: np.zeros((3, 2, 3), dtype=np.int64))
    with ZipFile(root / "03") as audio:
        for s in sessions:
            dog = totals[s.day, s.dog]
            clean = exclude_human(s.pants, s.humans)
            for rule, mask in enumerate(masks(decode(audio, s.wav))):
                raw = intervals(mask)
                shifted = intervals(np.roll(mask, len(mask) // 2))
                dog[0, rule] += counts(s.pants, raw)
                dog[1, rule] += counts(s.pants, shifted)
                dog[2, rule] += counts(clean, exclude_human(raw, s.humans))
    days = [day for day, dog in totals]
    return np.array(days), np.stack(list(totals.values()))


def metrics(counts):
    tp, fp, fn = map(int, counts)
    return dict(tp=tp, fp=fp, fn=fn,
                precision=tp / max(1, tp + fp), recall=tp / max(1, tp + fn),
                f1=2 * tp / max(1, 2 * tp + fp + fn))


def sensitivity(delta, support, groups):
    # Include each tied maximum as a separate omission.
    sizes = groups @ support
    return sorted(float(delta[~g].mean()) for g in groups[sizes == sizes.max()])


def summarize(days, totals):
    tp, fp, fn = totals.transpose(3, 0, 1, 2)
    f1 = 2 * tp / np.maximum(1, 2 * tp + fp + fn)
    deltas = f1[:, :, 1] - f1[:, :, 0]
    primary = deltas[:, 0]
    support = (tp + fn)[:, 0, 0]
    groups = np.unique(days)[:, None] == days
    size = len(groups)
    draw = np.random.default_rng(SEED).integers(size, size=(10_000, size))
    means = (groups @ primary)[draw].sum(axis=1) / groups.sum(axis=1)[draw].sum(axis=1)
    result = {
        "paired_95_interval": np.percentile(means, [2.5, 97.5]).tolist(),
        "omit_largest_dog": sensitivity(primary, support, np.eye(len(days), dtype=bool)),
        "omit_largest_date": sensitivity(primary, support, groups),
        "dogs_with_band_gain": int(np.sum(primary > 0)),
        "dogs_tied": int(np.sum(primary == 0)),
        # No participant codes, recording dates, session rows or file names.
        "dogs": [{name: metrics(row[0, r]) for r, name in enumerate(RULES)}
                 for row in totals[np.argsort(support, kind="stable")]],
    }
    for c, condition in enumerate(CONDITIONS):
        pooled = totals[:, c].sum(axis=0)
        result[condition] = {
            "mean_paired_gain": float(deltas[:, c].mean()),
            **{name: dict(metrics(pooled[r]), mean_dog_f1=float(f1[:, c, r].mean()))
               for r, name in enumerate(RULES)},
        }
    return result
