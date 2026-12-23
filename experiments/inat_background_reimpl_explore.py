"""Exploratory, after scoring: trace the rebuild's differences from #77 by switching readings.

Each variant reruns experiments/inat_background_reimpl.py with some of its steps replaced by
#77's choices, read from #77's code after scoring. Aggregates only.

    python -I experiments/inat_background_reimpl_explore.py CACHE/inaturalist-cats CACHE/S65 --out OUT.json
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inat_background_reimpl as study  # noqa: E402

np = study.np
ORIGINAL = {k: getattr(study, k) for k in ("decode", "yamnet_scores", "cepstra", "loudest", "peak_ncc", "match_scores")}


def mono_77(path, target):
    """#77's decoding: each channel resampled by FFmpeg as float32, then averaged in float64."""
    import av
    with av.open(path) as cont:
        stream = cont.streams.audio[0]
        info = (stream.codec_context.name, stream.codec_context.sample_rate)
        rs = av.AudioResampler(format="fltp", rate=target)
        parts = [o.to_ndarray() for f in cont.decode(stream) for o in rs.resample(f)]
        parts += [o.to_ndarray() for o in rs.resample(None)]
    return np.concatenate(parts, axis=1).mean(0, dtype=float), info


def decode_77(path):
    """D1, D2: #77's decoding; 8 kHz as clip(-1, 1) x 32767, rounded."""
    x8, info = mono_77(path, study.SR8)
    x16, _ = mono_77(path, 16_000)
    return np.round(np.clip(x8, -1, 1) * 32767), x16, info[0], info[1]


def yamnet_clip(x16, model_path):
    """D3: the scaled YAMNet input clipped to [-1, 1]."""
    if study._INTERP is None:
        ORIGINAL["yamnet_scores"](np.zeros(10), model_path)  # loads the interpreter
    it = study._INTERP
    inp, out = it.get_input_details()[0]["index"], it.get_output_details()[0]["index"]
    x = np.clip(x16 * 0.9 / max(np.quantile(np.abs(x16), 0.9999), 1e-9), -1, 1)
    padded = np.concatenate([np.zeros(study.PAD), x, np.zeros(study.PAD)]).astype(np.float32)
    scores = []
    for k in range(x16.size // study.HOP16 + 1):
        it.set_tensor(inp, padded[study.HOP16 * k: study.HOP16 * k + study.WIN])
        it.invoke()
        scores.append(it.get_tensor(out)[0].copy())
    return np.array(scores)


def cepstra_frame_mean(y, idx, variant="hz"):
    """D4: each frame's own mean removed (T-9's summary with each frame as its own segment)."""
    fr = study.frames_of(y)[idx]
    fr = (fr - fr.mean(1, keepdims=True)) * study.HANN
    power = np.abs(np.fft.rfft(fr, study.NFFT, axis=1)) ** 2
    c = np.log(power @ study.BANKS[variant].T + 1.0) @ study.DCT.T
    return np.concatenate([c[:, 1:].mean(0), c.std(0)])


def loudest_raw(y):
    """D5: template not centred."""
    if y.size < study.NEAR_LEN:
        return None
    c = np.concatenate([[0.0], np.cumsum(y * y)])
    return y[int(np.argmax(c[study.NEAR_LEN:] - c[:-study.NEAR_LEN])):][:study.NEAR_LEN]


def peak_cosine(t, x):
    """D5: uncentred normalized cross-correlation; raw window energy; 0 for an all-zero template."""
    if t is None or x.size < t.size or not t.any():
        return 0.0
    L = t.size
    c = np.concatenate([[0.0], np.cumsum(x * x)])
    e = c[L:] - c[:-L]
    keep = e > study.NEAR_DB * e.max()
    if not keep.any():
        return 0.0
    size = 1 << int(np.ceil(np.log2(x.size + L)))
    num = np.fft.irfft(np.fft.rfft(x, size) * np.conj(np.fft.rfft(t, size)), size)[: x.size - L + 1]
    return float((num[keep] / (np.linalg.norm(t) * np.sqrt(e[keep]))).max())


def peak_nan_safe(t_c, x):
    """Fix: a constant template gives no peak instead of NaN (NaN could hide the other direction)."""
    if t_c is not None and not np.linalg.norm(t_c) > 0:
        return None
    return ORIGINAL["peak_ncc"](t_c, x)


def scores_tol(gram, m, order=None):
    """D7: |gain| < 1e-9 counts as a tie."""
    p = np.arange(gram.shape[0]) if order is None else order
    s = gram[p[m["ai"]], p[m["bi"]]] + gram[p[m["aj"]], p[m["bj"]]] - gram[p[m["ai"]], p[m["bj"]]] - gram[p[m["aj"]], p[m["bi"]]]
    return np.where(np.abs(s) < 1e-9, 0.5, (s > 0).astype(float))


READINGS = {
    "decode": {"decode": decode_77},
    "yamnet_clip": {"yamnet_scores": yamnet_clip},
    "frame_mean": {"cepstra": cepstra_frame_mean},
    "near_cosine": {"loudest": loudest_raw, "peak_ncc": peak_cosine},
    "nan_safe": {"peak_ncc": peak_nan_safe},
    "tie_tolerance": {"match_scores": scores_tol},
}
VARIANTS = {
    "as_scored": [],
    "nan_safe": ["nan_safe"],
    "77_decode": ["decode"],
    "77_yamnet_clip": ["yamnet_clip"],
    "77_frame_mean": ["frame_mean"],
    "77_near_cosine": ["near_cosine"],
    "77_all": ["decode", "yamnet_clip", "frame_mean", "near_cosine", "tie_tolerance"],
}


def apply(names):
    for k, f in ORIGINAL.items():
        setattr(study, k, f)
    for n in filter(None, names.split(",")):
        for k, f in READINGS[n].items():
            setattr(study, k, f)


apply(os.environ.get("READINGS", ""))  # worker processes re-import this file and pick up the same readings


def near_copy_trace(cache):
    """Near-copy drops under this rebuild's rule (A11, with and without the NaN guard) and under #77's
    rule as coded: float 8 kHz signal, template not centred, cosine against raw window energy."""
    rows = study.load_manifest(cache)
    first = {}
    for r in sorted(rows, key=lambda r: int(r["sound_id"])):
        first.setdefault(r["sha256"], r)
    recs = []
    for r in first.values():
        day = study.parse_date(r["observed_on"])
        if day is None:
            continue
        path = os.path.join(cache, r["sound_file"])
        try:
            x8 = ORIGINAL["decode"](path)[0]
            xf = mono_77(path, study.SR8)[0]
        except Exception:
            continue
        recs.append(dict(id=int(r["sound_id"]), obs=r["observer_login"], day=day, x8=x8, xf=xf))
    days = {}
    for r in recs:
        days.setdefault(r["obs"], set()).add(r["day"])
    cohort = [r for r in recs if len(days[r["obs"]]) >= 2]
    for r in cohort:
        r["t"] = ORIGINAL["loudest"](r["x8"] - r["x8"].mean())
        c = np.concatenate([[0.0], np.cumsum(r["xf"] ** 2)])
        start = int((c[2000:] - c[:-2000]).argmax()) if r["xf"].size > 2000 else 0
        r["t77"] = r["xf"][start:start + 2000]
    flags = {"rebuild": set(), "rebuild_nan_safe": set(), "77": set()}
    constant, nan_pairs = sum(r["t"] is not None and not np.linalg.norm(r["t"]) > 0 for r in cohort), 0
    for o in sorted(days):
        rs = [r for r in cohort if r["obs"] == o]
        for a in rs:
            for b in rs:
                if a["id"] >= b["id"] or a["day"] == b["day"]:
                    continue
                mine = [p for p in (ORIGINAL["peak_ncc"](a["t"], b["x8"]), ORIGINAL["peak_ncc"](b["t"], a["x8"]))
                        if p is not None]
                nan_pairs += any(np.isnan(mine))
                if mine and max(mine) > study.NEAR_R:
                    flags["rebuild"].add((a["id"], b["id"]))
                if any(p > study.NEAR_R for p in mine if not np.isnan(p)):
                    flags["rebuild_nan_safe"].add((a["id"], b["id"]))
                if max(peak_cosine(a["t77"], b["xf"]), peak_cosine(b["t77"], a["xf"])) > study.NEAR_R:
                    flags["77"].add((a["id"], b["id"]))
    drops = {k: {max(p) for p in v} for k, v in flags.items()}
    return dict(cohort_recordings=len(cohort), constant_templates=constant, pairs_with_nan_peak=nan_pairs,
                pairs_flagged={k: len(v) for k, v in flags.items()}, dropped={k: len(v) for k, v in drops.items()},
                dropped_by_both=len(drops["rebuild"] & drops["77"]),
                dropped_by_rebuild_only=len(drops["rebuild"] - drops["77"]),
                dropped_by_77_only=len(drops["77"] - drops["rebuild"]))


def main():
    cache, yamnet, out = sys.argv[1], sys.argv[2], sys.argv[sys.argv.index("--out") + 1]
    result = {"note": "exploratory, after scoring; readings of #77 taken from its code", "variants": {}}
    for name, readings in VARIANTS.items():
        os.environ["READINGS"] = ",".join(readings)
        apply(os.environ["READINGS"])
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "v.json")
            study.main([cache, yamnet, "--out", path, "--workers", "2"])
            r = json.load(open(path))
        c3 = r["check3_vocal_arm"]
        result["variants"][name] = dict(
            readings=readings, near_copies_dropped=r["near_copies"]["dropped"],
            metric_background=r["background_arm"]["metric_recordings"], metric_vocal=c3["metric_recordings_vocal"],
            scored_recordings=r["background_arm"]["scored_recordings"], observers=r["primary"]["observers"],
            A=r["primary"]["A"], check1=r["check1_discordant"]["A"], check2=r["check2_same_format"]["A"],
            check3_observers=c3["observers"], check3_background=c3.get("background", {}).get("A"),
            check3_vocal=c3.get("vocal", {}).get("A"), check4=r["check4_cosine_auc"]["auc"],
            s3_dropped_eligible=r["sensitivity"]["s3_near_copies_after_eligibility"]["dropped"])
        print(name, json.dumps(result["variants"][name]), flush=True)
    apply("")
    result["near_copy_trace"] = near_copy_trace(cache)
    print("near_copy_trace", json.dumps(result["near_copy_trace"]), flush=True)
    with open(out, "w") as f:
        json.dump(result, f, indent=1)


if __name__ == "__main__":
    main()
