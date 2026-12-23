"""B01, cats: does gaze at a played call follow the call's length, within each valence?
Frozen plan: research/runs/2026-12-23-b01-gaze-call-length.md.

    python -m experiments.cat_gaze_call_length --power   # primary and S1 power
    python -I experiments/cat_gaze_call_length.py TABLE_DIR AUDIO_DIR > research/runs/2026-12-23-b01-gaze-call-length.json

TABLE_DIR holds data_auditory.csv and validation_auditory.csv from DataverseNL doi:10.34894/EYN5Y7 v1.0
(CC BY-NC-ND 4.0). AUDIO_DIR holds the 12 files of PeerJ supplement 12 (CC BY 4.0). Both stay outside Git.
The printed JSON holds aggregates only: no cat, home, recording, file name or per-file value.
"""

import hashlib
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

if __package__ in (None, ""):  # run as a file with -I: make the repository importable
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.cat_call_gaze_null import AUDITORY, OFFSET, exemplar_scores, home_counts, read_rows, trials  # noqa: E402

SEED, N_BOOT, N_POWER = 20261223, 10_000, 4_000
FRAME_S, DB_BELOW, DB_ALT = 0.010, 30.0, (20.0, 40.0)
VALENCE = {c: v for c, (v, _) in AUDITORY.items()}
TABLE_SHA256 = {"data_auditory.csv": "8ca027592968145f02aeac523303cc29511d7606dcddad50d79828218f75aadb"}
RATINGS_SHA256 = "c0c792783fbb5e82be6098211d65005113e155cd971e11edc1e202ac38789a2b"  # validation_auditory.csv
AUDIO_SET_SHA256 = "914f2ed880bdb0fc5fe7753d22722caf74aa887824fcbec265b96b9e4cc3a41d"  # sorted file digests, concatenated
AUDIO_SUFFIXES = {".wav", ".mp3", ".flac", ".ogg", ".aif", ".aiff"}


# ---------- statistics (no data needed) ----------

def strat_rho(x, y, strata):
    """Mean over strata of the Spearman rho of x and y inside each stratum (ranks taken within the stratum)."""
    x, y, strata = np.asarray(x, float), np.asarray(y, float), np.asarray(strata)
    out = []
    for s in sorted(set(strata.tolist())):
        m = strata == s
        out.append(stats.spearmanr(x[m], y[m])[0])
    return float(np.mean(out))


def _stratum_rhos(x, y):
    """Spearman rho of y with every ordering of x inside one stratum (all len(x)! permutations)."""
    rx, ry = stats.rankdata(x), stats.rankdata(y)
    perms = np.array(list(itertools.permutations(rx)))
    a = perms - perms.mean(axis=1, keepdims=True)
    b = ry - ry.mean()
    return (a @ b) / (np.sqrt((a ** 2).sum(axis=1)) * np.sqrt((b ** 2).sum()))


def null_values(x, y, strata):
    """Statistic under every within-stratum permutation of x: product of the stratum factorials, all values."""
    x, y, strata = np.asarray(x, float), np.asarray(y, float), np.asarray(strata)
    total = np.zeros(1)
    keys = sorted(set(strata.tolist()))
    for s in keys:
        m = strata == s
        total = np.add.outer(total, _stratum_rhos(x[m], y[m])).ravel()
    return total / len(keys)


def exact_test(x, y, strata):
    """Observed stratified rho and its exact two-sided p over all within-stratum permutations of x."""
    observed = strat_rho(x, y, strata)
    null = null_values(x, y, strata)
    return {"rho": round(observed, 4), "permutations": int(null.size),
            "p_two_sided": round(float(np.mean(np.abs(null) >= abs(observed) - 1e-9)), 4),
            "smallest_possible_p": round(float(np.mean(np.abs(null) >= np.abs(null).max() - 1e-9)), 6)}


def power(r_values=(0.3, 0.5, 0.7, 0.9), sims=N_POWER, seed=SEED, per_stratum=6, strata=2, alpha=0.05):
    """Synthetic only: share of exact within-stratum tests with p <= alpha when the latent within-stratum
    correlation of length and score is r (bivariate normal)."""
    rng = np.random.default_rng(seed)
    labels = np.repeat(np.arange(strata), per_stratum)
    base = np.tile(np.arange(per_stratum, dtype=float), strata)
    null = np.abs(null_values(base, base, labels))
    crit = float(np.min([v for v in np.unique(null) if np.mean(null >= v - 1e-9) <= alpha]))
    out = {"per_stratum": per_stratum, "strata": strata, "alpha": alpha, "sims": sims,
           "smallest_rho_with_p_at_most_alpha": round(crit, 4), "power": {}}
    for r in r_values:
        cov = [[1, r], [r, 1]]
        hits = 0
        for _ in range(sims):
            xy = rng.multivariate_normal([0, 0], cov, size=len(labels))
            hits += abs(strat_rho(xy[:, 0], xy[:, 1], labels)) >= crit - 1e-9
        out["power"][str(r)] = round(hits / sims, 3)
    return out


# ---------- audio measures ----------

def frame_db(samples, rate):
    """dBFS of the RMS of consecutive 10 ms frames of the mono mix (a last partial frame is dropped)."""
    x = np.asarray(samples, float)
    if x.ndim == 2:
        x = x.mean(axis=1)
    hop = int(round(rate * FRAME_S))
    n = len(x) // hop
    if n == 0:
        raise ValueError("file shorter than one frame")
    rms = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(axis=1))
    return 20 * np.log10(np.maximum(rms, 1e-12))


def measures(samples, rate):
    """File length (s), active length (s) at each threshold below the loudest frame, RMS level of active frames (dBFS)."""
    db = frame_db(samples, rate)
    x = np.asarray(samples, float)
    out = {"file_s": len(x) / rate}
    for below in (DB_BELOW, *DB_ALT):
        out[f"active_s_{int(below)}"] = float(np.sum(db >= db.max() - below) * FRAME_S)
    active = db >= db.max() - DB_BELOW
    out["level_db"] = float(10 * np.log10(np.mean(10 ** (db[active] / 10))))
    return out


def version_of(name):
    """Stim_version from a file name: exactly one category word and exactly one digit 1-3 (as its own digit run)."""
    stem = Path(name).stem.lower()
    cats = [c for c in AUDITORY if c in stem]
    runs = "".join(ch if ch.isdigit() else " " for ch in stem).split()
    digits = [d for d in runs if d in {"1", "2", "3"}]
    if len(cats) != 1 or len(digits) != 1:
        return None
    return cats[0] + digits[0]


def audio_table(folder):
    """version -> measures for every audio file; stops unless the files map one-to-one onto the 12 versions."""
    import soundfile as sf

    files = sorted(p for p in Path(folder).rglob("*") if p.suffix.lower() in AUDIO_SUFFIXES and not p.name.startswith("."))
    mapped = {}
    for p in files:
        v = version_of(p.name)
        if v is None or v in mapped:
            raise ValueError("audio files do not map one-to-one onto Stim_version")
        samples, rate = sf.read(p, always_2d=False)
        mapped[v] = measures(samples, rate) | {"sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                                               "rate": rate, "channels": 1 if np.ndim(samples) == 1 else samples.shape[1]}
    want = {c + d for c in AUDITORY for d in "123"}
    if set(mapped) != want:
        raise ValueError(f"expected the 12 versions, got {len(mapped)} files")
    return mapped


# ---------- expert ratings ----------

def intensity_by_version(path, versions):
    """Mean expert intensity per Stim_version, or None with a reason if the rating IDs do not map one-to-one."""
    import csv
    text = Path(path).read_bytes().decode("utf-8-sig")
    rows = list(csv.DictReader(text.splitlines(), delimiter=";"))
    rows = [{k.strip(): (v or "").strip() for k, v in r.items()} for r in rows if any((v or "").strip() for v in r.values())]
    by_id = {}
    for r in rows:
        by_id.setdefault((r["category"].lower(), r["ID"].lower()), []).append(float(r["intensity"].replace(",", ".")))
    out = {}
    for (cat, rid), vals in by_id.items():
        # ID = first letter of the category plus 1, 2 or 3 (e.g. 'H2' -> 'hiss2')
        v = cat + rid[1:] if len(rid) == 2 and rid[0] == cat[:1] and rid[1] in "123" else None
        if v is None or v in out or v not in versions:
            return None, "rating IDs do not name the Stim_version"
        out[v] = (float(np.mean(vals)), len(vals))
    if set(out) != set(versions):
        return None, f"{len(out)} rated stimuli map to versions, 12 needed"
    return out, None


# ---------- outcome ----------

def scores_and_trials(table_dir):
    """Trials and #72's S2 recording scores, keyed by normalised Stim_version (e.g. 'hiss1')."""
    rows = trials(read_rows(Path(table_dir) / "data_auditory.csv", TABLE_SHA256["data_auditory.csv"]), AUDITORY)
    return rows, version_scores(rows)


def version_scores(rows):
    out = {}
    for (category, version), s in exemplar_scores(rows).items():
        v = version_of(version)
        if v is None or not v.startswith(category) or v in out:
            raise ValueError("Stim_version labels do not map one-to-one onto category plus 1, 2 or 3")
        out[v] = s
    return out


def raw_scores(rows):
    """Recording -> mean ln(gaze + 1), cats not centred (control C4)."""
    out = {}
    for t in rows:
        out.setdefault(version_of(t["version"]), []).append(np.log(t["gaze"] + OFFSET))
    return {k: float(np.mean(v)) for k, v in out.items()}


def home_bootstrap(rows, x_by_version, draws=N_BOOT, seed=SEED):
    """Homes resampled; trial z-scores fixed (a cat's centre does not change when its home is redrawn)."""
    centre = {}
    for t in rows:
        centre.setdefault(t["cat"], []).append(np.log(t["gaze"] + OFFSET))
    centre = {c: np.mean(v) for c, v in centre.items()}
    versions = sorted(x_by_version)
    homes = sorted({t["home"] for t in rows})
    z = np.array([np.log(t["gaze"] + OFFSET) - centre[t["cat"]] for t in rows])
    rec = np.zeros((len(rows), len(versions)))
    hom = np.zeros((len(rows), len(homes)))
    for i, t in enumerate(rows):
        rec[i, versions.index(version_of(t["version"]))] = 1
        hom[i, homes.index(t["home"])] = 1
    counts = home_counts(np.random.default_rng(seed), len(homes), draws)  # draws x homes
    w = counts @ hom.T  # draws x trials
    den = w @ rec
    ok = (den > 0).all(axis=1)
    s = (w * z) @ rec / np.where(den > 0, den, 1)
    x = np.array([x_by_version[v] for v in versions])
    strata = np.array([VALENCE[v[:-1]] for v in versions])
    boot = np.array([strat_rho(x, s[i], strata) for i in np.flatnonzero(ok)])
    low, high = np.percentile(boot, [2.5, 97.5])
    return {"ci95": [round(float(low), 4), round(float(high), 4)], "draws": draws,
            "draws_dropped_missing_recording": int((~ok).sum()), "share_above_0": round(float(np.mean(boot > 0)), 4)}


def leave_one_home_out(rows, x_by_version):
    versions = sorted(x_by_version)
    strata = [VALENCE[v[:-1]] for v in versions]
    vals = []
    for h in sorted({t["home"] for t in rows}):
        s = version_scores([t for t in rows if t["home"] != h])
        if set(s) != set(versions):
            continue
        vals.append(strat_rho([x_by_version[v] for v in versions], [s[v] for v in versions], strata))
    return {"sets": len(vals), "rho_range": [round(min(vals), 4), round(max(vals), 4)], "sets_rho_above_0": sum(v > 0 for v in vals)}


def hiss_purr_overlap(audio, scores):
    """Exploratory: hiss/purr score ratio among files whose active lengths overlap (None if they do not)."""
    length = {v: audio[v]["active_s_30"] for v in audio}
    hiss = [v for v in length if v.startswith("hiss")]
    purr = [v for v in length if v.startswith("purr")]
    h = [v for v in hiss if length[v] >= min(length[p] for p in purr)]
    q = [v for v in purr if length[v] <= max(length[x] for x in hiss)]
    out = {"hiss_files_at_least_shortest_purr": len(h), "purr_files_at_most_longest_hiss": len(q),
           "ratio_all": round(float(np.exp(np.mean([scores[v] for v in hiss]) - np.mean([scores[v] for v in purr]))), 4)}
    if h and q:
        out["ratio_overlap"] = round(float(np.exp(np.mean([scores[v] for v in h]) - np.mean([scores[v] for v in q]))), 4)
    return out


def require_sha256(label, got, want):
    """Stop on a digest mismatch, as the frozen plan says."""
    if got != want:
        raise ValueError(f"{label} is not the pinned input (SHA-256 {got[:12]}..., want {want[:12]}...)")


def verdict(test):
    if test["p_two_sided"] <= 0.05:
        return "supported: length is a plausible explanation" if test["rho"] > 0 else "counts against the length explanation"
    return "not shown"


def run(table_dir, audio_dir):
    ratings_path = Path(table_dir) / "validation_auditory.csv"
    if ratings_path.exists():
        require_sha256(ratings_path.name, hashlib.sha256(ratings_path.read_bytes()).hexdigest(), RATINGS_SHA256)
    rows, sc = scores_and_trials(table_dir)
    audio = audio_table(audio_dir)
    versions = sorted(audio)
    audio_digest = hashlib.sha256("".join(sorted(audio[v]["sha256"] for v in versions)).encode()).hexdigest()
    require_sha256("the audio file set", audio_digest, AUDIO_SET_SHA256)
    if set(sc) != set(versions):
        raise ValueError("the trial table and the audio files name different recordings")
    y = [sc[v] for v in versions]
    val = [VALENCE[v[:-1]] for v in versions]
    cat = [v[:-1] for v in versions]
    act = {v: float(np.log(audio[v][f"active_s_{int(DB_BELOW)}"])) for v in versions}
    xs = [act[v] for v in versions]
    primary = exact_test(xs, y, val)
    short, long_ = {"hiss", "trill"}, {"purr", "yowl"}
    pairs = [(a, b) for a in versions if a[:-1] in short for b in versions if b[:-1] in long_]
    per_type = {c: round(float(np.mean([audio[v][f"active_s_{int(DB_BELOW)}"] for v in versions if v[:-1] == c])), 3)
                for c in sorted(AUDITORY)}
    out = {
        "plan_seed": SEED, "bootstrap_draws": N_BOOT, "frame_s": FRAME_S, "db_below_peak": DB_BELOW,
        "inputs_sha256": TABLE_SHA256 | {"audio_files_sorted_digest": audio_digest},
        "counts": {"trials": len(rows), "cats": len({t["cat"] for t in rows}), "homes": len({t["home"] for t in rows}),
                   "recordings": len(versions), "audio_rates": sorted({audio[v]["rate"] for v in versions}),
                   "audio_channels": sorted({audio[v]["channels"] for v in versions}),
                   "distinct_audio_digests": len({audio[v]["sha256"] for v in versions})},
        "primary_within_valence_active_length": primary,
        "verdict_primary": verdict(primary),
        "S1_within_call_type": exact_test(xs, y, cat),
        "S2_file_length": exact_test([np.log(audio[v]["file_s"]) for v in versions], y, val),
        "S4_home_bootstrap_of_primary_rho": home_bootstrap(rows, act),
        "C1_measure_reproduces_paper_order": {
            "mean_active_s_per_call_type": per_type,
            "short_type_file_shorter_pairs": [sum(audio[a]["active_s_30"] < audio[b]["active_s_30"] for a, b in pairs), len(pairs)],
            "holds": bool(np.mean([act[v] for v in versions if v[:-1] in short]) < np.mean([act[v] for v in versions if v[:-1] in long_])),
            "active_not_longer_than_file": all(audio[v]["active_s_30"] <= audio[v]["file_s"] + FRAME_S for v in versions)},
        "C2_threshold": {f"{int(b)}_db": exact_test([np.log(audio[v][f"active_s_{int(b)}"]) for v in versions], y, val) for b in DB_ALT},
        "C3_level": {"level_vs_score": exact_test([audio[v]["level_db"] for v in versions], y, val),
                     "level_vs_active_length_rho": round(strat_rho([audio[v]["level_db"] for v in versions], xs, val), 4),
                     "level_range_db": round(float(np.ptp([audio[v]["level_db"] for v in versions])), 2)},
        "C4_uncentred_outcome": exact_test(xs, [raw_scores(rows)[v] for v in versions], val),
        "C5_leave_one_home_out": leave_one_home_out(rows, act),
        "descriptive_pooled_spearman_12": round(float(stats.spearmanr(xs, y)[0]), 4),
        "exploratory_hiss_purr_length_overlap": hiss_purr_overlap(audio, sc),
    }
    intensity, reason = intensity_by_version(ratings_path, versions) if ratings_path.exists() else (None, "file missing")
    if intensity is None:
        out["S3_expert_intensity"] = {"run": False, "reason": reason}
    else:
        out["S3_expert_intensity"] = exact_test([intensity[v][0] for v in versions], y, val) | {
            "run": True, "raters_per_stimulus": sorted({intensity[v][1] for v in versions}),
            "sha256": hashlib.sha256(ratings_path.read_bytes()).hexdigest()}
    return out


if __name__ == "__main__":
    if sys.argv[1:] == ["--power"]:
        print(json.dumps({"primary": power(), "S1_within_call_type": power(per_stratum=3, strata=4)}, indent=1))
    elif len(sys.argv) == 3:
        print(json.dumps(run(sys.argv[1], sys.argv[2]), indent=1))
    else:
        sys.exit(__doc__)
