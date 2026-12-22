"""C01 audit: do CatMeows editing batches (zip dates, WAV chunk layout) line up with situation?
Frozen plan: research/runs/2026-12-22-c01-archive-batch-confound.md

    python -I experiments/c01_batch_audit.py DATASET_ZIP WAV_DIR

DATASET_ZIP is CatMeows 1.0.2 dataset.zip and WAV_DIR its extracted clips, both outside Git.
The printed JSON is aggregate only: no file names, cat or owner codes, or timestamps.
"""

import argparse
import hashlib
import json
import struct
import sys
import wave
import zipfile
import zlib
from collections import Counter
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # so `python -I` finds the package
from experiments import c01_handle_control as c01  # noqa: E402

np = c01.np
if np is not None:
    from scipy.stats import rankdata

ZIP_MD5 = "b5fa911bcd6514e39dfef6876f747df4"
SEED, DRAWS, MIN_DATE = 20261221, 10000, 5


def layout(data):
    """Ordered RIFF chunk IDs; TRUNC if a size runs past the end, TAIL for 1-7 stray bytes."""
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise ValueError("not a RIFF WAVE file")
    ids, at = [], 12
    while at + 8 <= len(data):
        size = struct.unpack("<I", data[at + 4:at + 8])[0]
        ids.append(data[at:at + 4].decode("latin-1"))
        at += 8 + size + (size & 1)
    if at > len(data):
        ids.append("TRUNC")
    elif at < len(data):
        ids.append("TAIL")
    return tuple(ids)


def date_clusters(days):
    """Map each date to a cluster id; clusters under MIN_DATE clips merge into the nearest."""
    count = Counter(days)
    clusters = [[d] for d in sorted(count)]
    size = lambda c: sum(count[d] for d in c)  # noqa: E731
    while len(clusters) > 1 and min(map(size, clusters)) < MIN_DATE:
        small = min(clusters, key=lambda c: (size(c), min(c)))
        gap = lambda c: min(abs((a - b).days) for a in small for b in c)  # noqa: E731
        near = min((c for c in clusters if c is not small), key=lambda c: (gap(c), -size(c), min(c)))
        near += small
        clusters.remove(small)
    clusters.sort(key=min)
    return {d: k for k, c in enumerate(clusters) for d in c}


def cmi(a, b, strata):
    """Plug-in I(a; b | strata) in bits, strata weighted by size."""
    _, a = np.unique(a, return_inverse=True)
    _, b = np.unique(b, return_inverse=True)
    _, s = np.unique(strata, return_inverse=True)
    shape = (s.max() + 1, a.max() + 1, b.max() + 1)
    p = np.bincount(np.ravel_multi_index((s, a, b), shape), minlength=np.prod(shape)).reshape(shape)
    p = p / p.sum()
    ps, pa, pb = p.sum((1, 2), keepdims=True), p.sum(2, keepdims=True), p.sum(1, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        terms = np.where(p > 0, p * np.log2(p * ps / (pa * pb)), 0.0)
    return float(terms.sum())


def cramers_v(a, b):
    """Cramer's V of two label vectors; 0 when either has one level."""
    _, a = np.unique(a, return_inverse=True)
    _, b = np.unique(b, return_inverse=True)
    k = min(a.max(), b.max())
    if k == 0:
        return 0.0
    table = np.zeros((a.max() + 1, b.max() + 1))
    np.add.at(table, (a, b), 1)
    n = table.sum()
    expected = table.sum(1, keepdims=True) * table.sum(0) / n
    return float(np.sqrt(((table - expected) ** 2 / expected).sum() / (n * k)))


def home_v(batch, y, home):
    """Per-home V and weight, over homes with at least two situations."""
    out = {}
    for h in np.unique(home):
        m = home == h
        if len(np.unique(y[m])) >= 2:
            out[int(h)] = (cramers_v(batch[m], y[m]), int(m.sum()))
    return out


def weighted(vs):
    v, w = np.array(list(vs.values())).T
    return float((v * w).sum() / w.sum())


def kruskal_h(values, groups):
    """Kruskal-Wallis H with tie correction; 0 for a single group."""
    _, g = np.unique(groups, return_inverse=True)
    if g.max() == 0:
        return 0.0
    r, n = rankdata(values), len(values)
    h = 12 / (n * (n + 1)) * (np.bincount(g, r) ** 2 / np.bincount(g)).sum() - 3 * (n + 1)
    ties = np.unique(values, return_counts=True)[1]
    spread = 1 - (ties ** 3 - ties).sum() / (n ** 3 - n)
    return float(h / spread) if spread > 0 else 0.0


def per_situation_h(values, batch, y):
    return sum(kruskal_h(values[y == s], batch[y == s]) for s in np.unique(y))


def permutation_p(observed, null):
    return round(float((1 + np.sum(np.asarray(null) >= observed - 1e-12)) / (1 + len(null))), 5)


def interval(values):
    return [round(float(v), 4) for v in np.percentile(values, [2.5, 97.5])]


def verdict(batches, p, v):
    if batches < 2 or (p > 0.05 and v < 0.3):
        return "not a situation confound"
    if p <= 0.05 and v >= 0.5:
        return "confound: control batch in every C01 or T-9 rerun"
    return "inconclusive"


def onset_offset(x):
    """Start of the first 25 ms frame within 20 dB of the clip's peak frame, minus 0.5 s."""
    energy = 10 * np.log10((c01.framed(x) ** 2).mean(1) + 1e-9)
    return float(np.argmax(energy >= energy.max() - 20) * 80 / c01.RATE - 0.5)


def read_clip(path):
    with wave.open(str(path)) as audio:
        if audio.getparams()[:3] != (1, 2, c01.RATE):
            raise ValueError("expected mono 16-bit 8 kHz audio")
        x = np.frombuffer(audio.readframes(audio.getnframes()), "<i2").astype(float)
    return c01.peak_db(x[:c01.EDGE], x[-c01.EDGE:]), onset_offset(x)


def load(zip_path, folder):
    """Admitted rows plus zip time and chunk layout, after integrity checks."""
    if hashlib.md5(Path(zip_path).read_bytes()).hexdigest() != ZIP_MD5:
        raise ValueError("dataset.zip differs from CatMeows 1.0.2")
    rows, dropped = c01.admit(folder)
    with zipfile.ZipFile(zip_path) as archive:
        entries = {Path(i.filename).name: i for i in archive.infolist() if i.filename.endswith(".wav")}
    if len(entries) != 440 or not {r[0] for r in rows} <= set(entries):
        raise ValueError("zip entries do not match the admitted clips")
    meta = []
    for r in rows:
        data = (Path(folder) / r[0]).read_bytes()
        if zlib.crc32(data) != entries[r[0]].CRC:
            raise ValueError("extracted clip differs from its zip entry")
        meta.append((datetime(*entries[r[0]].date_time), layout(data)))
    return rows, dropped, meta


def block_batch(batch, block):
    """Majority batch of each block, broadcast to its clips (tie: lowest batch index)."""
    out = batch.copy()
    for b in np.unique(block):
        out[block == b] = np.bincount(batch[block == b]).argmax()
    return out


def audit(rows, meta, levels, draws=DRAWS):
    y = np.array([c01.LABELS.index(r[1]) for r in rows])
    totals = {}
    for _, label, owner, _ in rows:
        totals.setdefault(owner, Counter())[label] += 1
    order = sorted(totals, key=lambda o: (-totals[o].total(), *(-totals[o][c] for c in c01.LABELS)))
    home = np.array([order.index(r[2]) for r in rows])
    block = np.unique([str(r[3]) for r in rows], return_inverse=True)[1]
    cat = np.unique([r[3][0] for r in rows], return_inverse=True)[1]
    session = np.array([int(r[3][2]) for r in rows])

    cluster = date_clusters([t.date() for t, _ in meta])
    layouts = sorted({lay for _, lay in meta}, key=lambda lay: (-sum(m[1] == lay for m in meta), lay))
    keys = sorted({(cluster[t.date()], layouts.index(lay)) for t, lay in meta})
    batch = np.array([keys.index((cluster[t.date()], layouts.index(lay))) for t, lay in meta])
    name = [f"D{d + 1:02d}|L{lay + 1}" for d, lay in keys]

    def draws_of(y_like, strata, k):
        rng = np.random.default_rng([SEED, k])
        return [c01.shuffled_blocks(y_like, strata, block, rng) for _ in range(draws)]

    # primary: I(batch; situation | home), block permutation within homes
    observed = cmi(batch, y, home)
    nulls = draws_of(y, home, 0)
    null_cmi = np.array([cmi(batch, f, home) for f in nulls])
    vs = home_v(batch, y, home)
    v = weighted(vs)
    null_v = np.array([weighted(home_v(batch, f, home)) for f in nulls])
    ids, weights = np.array(list(vs)), np.array([w for _, w in vs.values()])
    pick = np.random.default_rng([SEED, 1]).integers(0, len(ids), (draws, len(ids)))
    vals = np.array([vs[i][0] for i in ids])
    boot_v = (vals[pick] * weights[pick]).sum(1) / weights[pick].sum(1)
    p = permutation_p(observed, null_cmi)

    # (a) conditioned on home and session, permuted within home x session
    hs = home * 10 + session
    obs_a = cmi(batch, y, hs)
    null_a = np.array([cmi(batch, f, hs) for f in draws_of(y, hs, 2)])

    # (b) levels by batch within situation; block batches permuted within home x situation
    bb = block_batch(batch, block)
    hy = home * 3 + y
    level_null = draws_of(bb, hy, 3)
    levels_out = {}
    for j, measure in enumerate(("handle_peak_db", "onset_offset_s")):
        values = levels[:, j]
        obs = per_situation_h(values, bb, y)
        null = np.array([per_situation_h(values, f, y) for f in level_null])
        levels_out[measure] = {
            "sum_h_over_situations": round(obs, 3), "null_mean": round(float(null.mean()), 3),
            "p": permutation_p(obs, null)}

    # (c) zip time order against session digit within cats; situation not used
    seconds = np.array([t.timestamp() for t, _ in meta])
    rho = []
    for c in np.unique(cat):
        m = cat == c
        if len(np.unique(seconds[m])) > 1 and len(np.unique(session[m])) > 1:
            rho.append(np.corrcoef(rankdata(seconds[m]), rankdata(session[m]))[0, 1])
    rho = np.array(rho)
    rho_boot = rho[np.random.default_rng([SEED, 4]).integers(0, len(rho), (draws, len(rho)))].mean(1)

    table = np.zeros((len(keys), 3), int)
    np.add.at(table, (batch, y), 1)
    share = {}
    for h in np.unique(home):
        m = home == h
        share[h] = m.mean() * cmi(batch[m], y[m], np.zeros(m.sum()))
    return {
        "admitted": len(rows), "label_order": c01.LABELS, "blocks": int(block.max() + 1),
        "homes": int(home.max() + 1), "cats": int(cat.max() + 1), "draws": draws, "seed": SEED,
        "calendar_dates": len(set(cluster)), "date_clusters": len(set(cluster.values())),
        "chunk_layouts": {f"L{i + 1}": {"chunks": list(lay), "clips": sum(m[1] == lay for m in meta)}
                          for i, lay in enumerate(layouts)},
        "batches": len(keys),
        "batch_by_situation": {name[i]: dict(zip(c01.LABELS, map(int, table[i]))) for i in range(len(keys))},
        "verdict": verdict(len(keys), p, v),
        "primary": {"cmi_bits": round(observed, 4), "null_mean": round(float(null_cmi.mean()), 4),
                    "null_95th": round(float(np.percentile(null_cmi, 95)), 4), "p": p,
                    "situation_entropy_given_home_bits": round(cmi(y, y, home), 4)},
        "effect_size": {"weighted_cramers_v": round(v, 4), "home_bootstrap_ci95": interval(boot_v),
                        "null_mean_v": round(float(null_v.mean()), 4), "eligible_homes": len(vs)},
        "secondary_a_home_and_session": {"cmi_bits": round(obs_a, 4),
                                         "null_mean": round(float(null_a.mean()), 4),
                                         "p": permutation_p(obs_a, null_a)},
        "secondary_b_levels": {"clips_not_in_block_majority_batch": int((bb != batch).sum()),
                               **levels_out},
        "secondary_c_time_vs_session": {
            "cats_with_both_varying": len(rho), "mean_spearman": round(float(rho.mean()), 4),
            "cat_bootstrap_ci95": interval(rho_boot), "positive": int((rho > 0).sum()),
            "negative": int((rho < 0).sum())},
        "per_home": [{"id": f"H{h + 1:02d}", "clips": int((home == h).sum()),
                      "situations": int(len(np.unique(y[home == h]))),
                      "batches": int(len(np.unique(batch[home == h]))),
                      "cramers_v": round(vs[h][0], 4) if h in vs else None,
                      "cmi_share_bits": round(float(share[h]), 4)} for h in range(home.max() + 1)],
    }


def run(zip_path, folder, draws=DRAWS):
    rows, dropped, meta = load(zip_path, folder)
    levels = np.array([read_clip(Path(folder) / r[0]) for r in rows])
    return {"dropped_miscoded_duplicates": dropped, **audit(rows, meta, levels, draws)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("zip", type=Path)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/c01_requirements.txt first\n")
    print(json.dumps(run(args.zip, args.folder), indent=1))
