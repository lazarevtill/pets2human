"""Do dogs keep a recognizable play pant across same-day sessions, beyond background?
Frozen plan: research/runs/2026-12-22-s02-pant-identity-sessions.md

    python -I experiments/s02_pant_identity.py DATA_DIR

DATA_DIR holds S02 (Zenodo 10.5281/zenodo.23806945) files 03, 04 and 05 under those short names,
outside Git. Packages: experiments/d01/requirements.txt. The printed JSON is aggregate only: no
file name, dog code, name, date, feature or per-event output appears.
"""

import argparse
import csv
import hashlib
import io
import json
import os
import zipfile
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
try:
    import numpy as np
except ImportError:  # the offline CI has no third-party packages
    np = None

MD5 = {"03": "655f4ea80ebdc1c2cd5ac0c7eee4b5d3", "04": "d6905fd9a6db21afa96b91a3d58a311d",
       "05": "21081dc58e2d158512462b768ec0b2e7"}
RATE, SEED, DRAWS = 16000, 20261221, 10000
SHORTEST, LONGEST, MARGIN, STEP, MIN_EVENTS = 0.2, 0.5, 0.5, 0.01, 5
LENGTHS = (0.5, 0.3)  # background window, then the fallback for a session without a clean 0.5 s


def summary(x):
    """C01 cepstral summary at 16 kHz: 25 ms Hann frames every 10 ms, 512-point power spectrum,
    20 HTK-mel bands 100-7600 Hz, log(band + 1), DCT-II 0-12. Mean of 1-12 and SD of 0-12; the
    mean of 0 is level and is left out."""
    x = x - x.mean()
    frames = x[np.arange(0, len(x) - 399, 160)[:, None] + np.arange(400)]
    mel = np.linspace(*(2595 * np.log10(1 + np.array([100, 7600]) / 700)), 22)
    edge, freq = 700 * (10 ** (mel / 2595) - 1), np.arange(257)[:, None] * RATE / 512
    bank = np.clip(np.minimum((freq - edge[:-2]) / np.diff(edge)[:-1],
                              (edge[2:] - freq) / np.diff(edge)[1:]), 0, None)
    k, n = np.arange(13)[:, None], np.arange(20)
    dct = np.sqrt(2 / 20) * np.cos(np.pi * k * (2 * n + 1) / 40)
    dct[0] /= np.sqrt(2)
    c = np.log(np.abs(np.fft.rfft(frames * np.hanning(400), 512)) ** 2 @ bank + 1) @ dct.T
    return np.r_[c.mean(0)[1:], c.std(0)]


def clean_starts(busy, total, length):
    """Starts on a 10 ms grid of windows inside the recording with no annotation within MARGIN."""
    starts = np.arange(int((total - length) / STEP + 1e-9) + 1) * STEP
    bad = np.zeros(len(starts), bool)
    for a, b in busy:
        bad |= (starts < b + MARGIN) & (starts + length > a - MARGIN)
    return starts[~bad]


def windows(pants, busy, human, total):
    """Per kept pant: (vocal start, vocal end, background start, background length, human overlap).

    The background is the clean window whose centre is nearest the pant onset (earlier on a tie).
    """
    for length in LENGTHS:
        free = clean_starts(busy, total, length)
        if len(free):
            break
    else:
        return []
    out = []
    for a, b in pants:
        end = min(a + LONGEST, b, total)
        if b - a >= SHORTEST and end - a >= SHORTEST:
            out.append((a, end, free[np.abs(free + length / 2 - a).argmin()], length,
                        any(h0 < end and h1 > a for h0, h1 in human)))
    return out


def tensor(z1, dog1, z2, dog2, n):
    """M[a, c, d]: share of dog a's test events closer to profile c than to profile d (tie 0.5).
    Profiles are the dogs' session-1 means. Also returns the distances to each profile."""
    profile = np.array([z1[dog1 == d].mean(0) for d in range(n)])
    dist = ((z2[:, None] - profile) ** 2).sum(-1)
    closer = (dist[:, :, None] < dist[:, None, :]) + .5 * (dist[:, :, None] == dist[:, None, :])
    return np.array([closer[dog2 == a].mean(0) if (dog2 == a).any() else np.full((n, n), np.nan)
                     for a in range(n)]), dist


def pair_scores(m, perms):
    """Balanced pair accuracy for every pair (upper triangle order) under each profile permutation."""
    a, b = np.triu_indices(len(m), 1)
    pa, pb = perms[:, a], perms[:, b]
    return .5 * (m[a, pa, pb] + m[b, pb, pa])


def bootstrap(pairs, draws):
    """Mean pair accuracy over all pairs of two different dogs in each draw of dogs."""
    n = draws.shape[1]
    full = np.full((n, n), np.nan)
    full[np.triu_indices(n, 1)] = pairs
    full = np.fmin(full, full.T)
    sub = full[draws[:, :, None], draws[:, None, :]]
    use = np.triu(np.ones((n, n), bool), 1) & (draws[:, :, None] != draws[:, None, :]) & ~np.isnan(sub)
    return np.where(use, sub, 0).sum((1, 2)) / use.sum((1, 2))


def verdict(delta_ci, p, same_date_vocal):
    if delta_ci[0] > 0 and p <= .05:
        return ("supported within scope (same day)" if same_date_vocal > .5
                else "recording-day confounding, not identity")
    return "contradicted" if delta_ci[1] <= 0 else "inconclusive"


def evaluate(features, dog, first, human, date, odd=(), draws=DRAWS):
    """features: arm -> (events x 25); dog: index per event; first: session-1 event; human: the
    vocal window overlaps a reviewed Human interval; date: per dog; odd: dogs on another microphone."""
    n = dog.max() + 1
    rng = np.random.default_rng(SEED)
    resample = rng.integers(0, n, (draws, n))
    perms = np.vstack([np.arange(n), rng.random((draws, n)).argsort(1)])  # row 0: the true profiles
    a, b = np.triu_indices(n, 1)
    same = np.array([date[i] == date[j] for i, j in zip(a, b)])
    plain = ~np.isin(a, odd) & ~np.isin(b, odd)
    null, dist, z = {}, {}, {}
    for arm, x in features.items():
        sd = x[first].std(0)
        z[arm] = (x - x[first].mean(0)) / np.where(sd > 0, sd, 1)
        m, dist[arm] = tensor(z[arm][first], dog[first], z[arm][~first], dog[~first], n)
        null[arm] = pair_scores(m, perms)
    null["delta"] = null["vocal"] - null["background"]
    out = {}
    for name, s in null.items():
        boot = bootstrap(s[0], resample)
        out[name] = {"pairwise_accuracy": s[0].mean(), "ci95": np.nanpercentile(boot, [2.5, 97.5]).tolist(),
                     "p_one_sided": np.mean(s.mean(1) >= s[0].mean() - 1e-12)}
    test = dog[~first]
    m, _ = tensor(z["vocal"][first], dog[first], z["vocal"][~first][~human[~first]],
                  test[~human[~first]], n)
    keep = pair_scores(m, perms[:1])[0]
    groups = {"same_date": same, "different_date": ~same, "without_other_microphone_dog": plain}
    return {
        "verdict": verdict(out["delta"]["ci95"], out["delta"]["p_one_sided"],
                           null["vocal"][0][same].mean() if same.any() else np.nan),
        "dogs": int(n), "pairs": len(a), "test_events": int((~first).sum()), "primary": out,
        "pair_groups": {g: {"pairs": int(k.sum()), **{arm: null[arm][0][k].mean() if k.any() else None
                                                      for arm in null}} for g, k in groups.items()},
        "vocal_no_human_overlap": {"test_events_kept": int((~human[~first]).sum()),
                                   "dogs_with_events": int((~np.isnan(m[:, 0, 0])).sum()),
                                   "pairs_scored": int((~np.isnan(keep)).sum()),
                                   "pairwise_accuracy": np.nanmean(keep)},
        "naming_one_of_n_balanced_accuracy": {
            arm: np.mean([(d.argmin(1)[test == k] == k).mean() for k in range(n)]) for arm, d in dist.items()},
        "chance": {"pairwise": .5, "naming": 1 / n}}


def table(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t"))


def check(root):
    for name, digest in MD5.items():
        with open(root / name, "rb") as stream:
            if hashlib.file_digest(stream, "md5").hexdigest() != digest:
                raise ValueError(f"S02 file {name} differs from the pinned release")


def load(root):
    """Events of dogs with two or more sessions, with vocal and background features."""
    import soundfile as sf
    from scipy.signal import resample_poly
    with open(root / "05", encoding="utf-8-sig", newline="") as stream:
        meta = list(csv.DictReader(stream, delimiter=";"))
    sessions = {}
    for r in meta:
        sessions.setdefault(r["ID_dog"], []).append(r)
    rows, counts = [], {"pants": 0, "shorter_than_0.2_s": 0, "without_background": 0,
                        "sessions_on_0.3_s_background": 0, "background_windows": 0}
    with zipfile.ZipFile(root / "03") as audio, zipfile.ZipFile(root / "04") as tables:
        wavs = {Path(p).stem: p for p in audio.namelist() if p.endswith(".wav") and not p.startswith("__MACOSX")}
        tabs = {(Path(p).parent.name, Path(p).name.split(".")[0]): p
                for p in tables.namelist() if not p.startswith("__MACOSX") and p.endswith((".Table", ".txt"))}
        if len(wavs) != 30 or len(tabs) != 60:
            raise ValueError("expected 30 recordings and 2 x 30 annotation tables")
        for code in sorted(sessions, key=int):
            mine = sorted(sessions[code], key=lambda r: int(r["Session"]))
            if len(mine) < 2:
                continue
            if len({r["Recording_date"] for r in mine}) != 1:
                raise ValueError("a dog with more than one recording date")
            for k, r in enumerate(mine):
                stem = Path(r["Audio_file"]).stem
                reviewed = table(tables.read(tabs["SecondLayer", stem]))
                first = table(tables.read(tabs["FirstLayer", stem]))
                with audio.open(wavs[stem]) as stream:
                    x, rate = sf.read(stream, always_2d=True)
                if rate != 48000 or not np.isfinite(x).all():
                    raise ValueError("unexpected rate or invalid audio")
                x = resample_poly(x.mean(1) * 32768, 1, 3)
                spans = [(float(t["tmin"]), float(t["tmax"])) for t in reviewed]
                busy = spans + [(float(t["Begin Time (s)"]), float(t["End Time (s)"])) for t in first]
                pants = [s for s, t in zip(spans, reviewed) if (t["tier"].strip(), t["text"].strip()) == ("calls", "Pant")]
                human = [s for s, t in zip(spans, reviewed) if t["text"].strip() == "Human"]
                kept = windows(pants, busy, human, len(x) / RATE)
                long = sum(e - s >= SHORTEST for s, e in pants)
                counts["pants"] += len(pants)
                counts["shorter_than_0.2_s"] += len(pants) - long
                counts["without_background"] += long - len(kept)
                counts["sessions_on_0.3_s_background"] += any(w[3] < LENGTHS[0] for w in kept)
                counts["background_windows"] += len({w[2] for w in kept})
                cut = lambda s, e: x[round(s * RATE):round(e * RATE)]
                rows += [(code, k == 0, r["Recording_date"], r["Microphone"], h,
                          summary(cut(s, e)), summary(cut(g, g + n))) for s, e, g, n, h in kept]
    counts["dogs_with_two_or_more_sessions"] = sum(len(v) >= 2 for v in sessions.values())
    return rows, counts


def run(root, draws=DRAWS):
    check(root)
    rows, counts = load(root)
    per = {}
    for code, first, *_ in rows:
        per.setdefault(code, [0, 0])[not first] += 1
    dogs = [c for c in sorted(per, key=int) if min(per[c]) >= MIN_EVENTS]
    if len(dogs) < 3:
        raise ValueError("fewer than 3 eligible dogs: blocked")
    rows = [r for r in rows if r[0] in dogs]
    info = {r[0]: (r[2], r[3]) for r in rows}
    mics = [info[c][1] for c in dogs]
    odd = [k for k, m in enumerate(mics) if mics.count(m) == 1]
    result = evaluate({"vocal": np.array([r[5] for r in rows]), "background": np.array([r[6] for r in rows])},
                      np.array([dogs.index(r[0]) for r in rows]), np.array([r[1] for r in rows]),
                      np.array([r[4] for r in rows]), [info[c][0] for c in dogs], odd, draws)
    counts.update({"eligible_dogs": len(dogs),
                   "session_1_events": sum(r[1] for r in rows), "later_session_events": sum(not r[1] for r in rows),
                   "dogs_on_a_microphone_no_other_eligible_dog_used": len(odd),
                   "events_per_eligible_dog_session_1_and_later": sorted((per[c] for c in dogs), reverse=True)})
    return tidy({"counts": counts, **result})


def tidy(x):
    if isinstance(x, dict):
        return {k: tidy(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [tidy(v) for v in x]
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    return round(float(x), 5) if isinstance(x, (float, np.floating)) else int(x) if isinstance(x, np.integer) else x


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/d01/requirements.txt first\n")
    print(json.dumps(run(args.root), indent=1))
