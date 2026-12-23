"""Does the quiet background of iNaturalist dog recordings match the recorder across dates? (T-9, dogs)
Plan: research/runs/2026-12-23-t9-inat-dog-background.md (frozen in a4f0c24, PR #87)

    python -m experiments.inat_dog_background_recorder CACHE_DIR YAMNET_DIR OUT_DIR [--explore]

PR #77's harness (experiments.inat_background_recorder) runs unchanged with four settings swapped: dog classes for
cat classes, this cache's manifest digest and this run's seed. Then named check 5 (a stricter gate) runs on the
same recordings. --explore prints #77's E1 to E3 and its loop recount, with the same settings, from OUT_DIR.
CACHE_DIR is the private cache of experiments.inat_dog_sounds_fetch; OUT_DIR is private and outside Git. The
printed JSON is aggregate only. Nothing is fitted.
"""

import argparse
import json
from multiprocessing import Pool
from pathlib import Path
from unittest import mock

from experiments import inat_background_recorder as harness
from experiments import inat_background_recorder_explore as explore

np = harness.np
DOG = list(range(67, 76))  # Animal, Domestic animals, Dog, Bark, Yip, Howl, Bow-wow, Growling, Whimper (dog)
DOG_ONLY = list(range(69, 76))
SETTINGS = {"CAT": DOG, "CAT_ONLY": DOG_ONLY, "SEED": 20261223,
            "MANIFEST_SHA": "44ae2d37cd07fc9c570fd6ff7d4c1b55c20c1a720f7937c25a88190729ff8c1f"}
PLAN = "research/runs/2026-12-23-t9-inat-dog-background.md"
_cat_load = harness._load


def _init(folder):
    vars(harness).update(SETTINGS)  # spawned workers import the harness afresh, with the cat classes
    _cat_load(folder)


def strict_masks(x8, scores, sound_id):
    """Check 5. #77 checker's stricter gate: dog set and voice at most 0.05 in the frame's own window and at
    most 0.1 in the windows 0.2 s before and after, energy below the 30th percentile. Also the harness's background
    frames, randomly thinned to the same count (seed: run seed + sound ID)."""
    background, _ = harness.masks(x8, scores)
    if len(background) == 0:
        return background, background
    flag = scores[:, [0, 2]].max(1)
    near = np.maximum(np.r_[flag[1:], 0], np.r_[0, flag[:-1]])
    window = np.minimum(np.rint((80 * np.arange(len(background)) + 100) / 1600).astype(int), len(scores) - 1)
    energy = (harness.framed(x8 - x8.mean()) ** 2).sum(1)
    strict = ((flag <= .05) & (near <= .1))[window] & (energy < np.percentile(energy, 30))  # a subset of background
    thinned = np.zeros_like(background)
    rng = np.random.default_rng(SETTINGS["SEED"] + sound_id)
    thinned[rng.choice(np.flatnonzero(background), strict.sum(), replace=False)] = True
    return strict, thinned


def measure_strict(job):
    path, sound_id = job
    try:
        x16 = harness.decode(path, 16000)[0]
        x8 = np.round(np.clip(harness.decode(path, 8000)[0], -1, 1) * 32767)
    except Exception as error:
        return {"error": type(error).__name__}
    strict, thinned = strict_masks(x8, harness.yamnet(x16), sound_id)
    need = harness.NEED["background"]
    return {"frames": int(strict.sum()), "strict": harness.cepstra(x8, strict, need),
            "thinned": harness.cepstra(x8, thinned, need)}


def strict_check(records, metric):
    """Swap test of the harness gate, the thinned harness gate and the stricter gate on the same blocks."""
    arms = ("background", "thinned", "strict")
    W = {a: harness.whitener(np.array([m[a] for m in metric if m.get(a) is not None]),
                             np.zeros(sum(m.get(a) is not None for m in metric))) for a in arms}
    built = {a: harness.blocks(records, a, W[a]) for a in arms}
    both = sorted(set.intersection(*(set(built[a][0]) for a in arms)))
    both = [k for k in both if sum(o == k[0] for o, _ in both) >= 2]
    out = {"recorders": len({o for o, _ in both}), "blocks": len(both)}
    if out["recorders"] < 3:
        return {**out, "estimable": False}
    rng = np.random.default_rng(SETTINGS["SEED"])
    rows, order = harness.matchings(both), harness.shuffles(len(both), rng)
    tests = {a: harness.swap_test(built[a][1][[built[a][0].index(k) for k in both]], rows, order, rng) for a in arms}
    acc = {a: tests[a]["_acc"][0] for a in arms}
    defined = tests["strict"]["_acc"][1]
    for a in arms:
        out[a] = harness.public(tests[a])
    for a in ("thinned", "background"):
        diff = harness.resampled(acc["strict"] - acc[a], defined, harness.bootstrap(defined, rng))
        out[f"strict_minus_{a}"] = {"estimate": tests["strict"]["estimate"] - tests[a]["estimate"],
                                    "ci95": np.nanpercentile(diff, [2.5, 97.5]).tolist()}
    return out


def run(cache, yamnet_dir, out_dir, workers=2):
    cache, out_dir = Path(cache), Path(out_dir)
    with mock.patch.multiple(harness, _load=_init, **SETTINGS):
        result = {**harness.run(cache, yamnet_dir, out_dir, workers), "plan": PLAN}
        rows, _ = harness.admit(cache)
        features = out_dir / "features_strict.json"
        if not features.exists():
            with Pool(workers, initializer=_init, initargs=(str(yamnet_dir),)) as pool:
                measured = pool.map(measure_strict, [(cache / r["sound_file"], int(r["sound_id"])) for r in rows],
                                    chunksize=2)
            features.write_text(json.dumps(measured, default=lambda v: v.tolist()))
        strict = {int(r["sound_id"]): m for r, m in zip(rows, json.loads(features.read_text()))}
        records, metric, copies = explore.load(cache, out_dir)
        for r in records + metric:
            m = strict.get(r.get("id"), {})
            r["strict"], r["thinned"] = (None if m.get(a) is None else np.array(m[a]) for a in ("strict", "thinned"))
        kept = [r for r in records if r["id"] not in copies]
        if "checks" in result:  # absent when the stop rule fired
            result["checks"]["stricter_gate_same_blocks"] = strict_check(kept, metric)
    return harness.tidy(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("cache", type=Path)
    parser.add_argument("yamnet", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--explore", action="store_true")
    a = parser.parse_args()
    if a.explore:
        with mock.patch.multiple(harness, **SETTINGS):
            explore.main(a.cache, a.out)
        return
    result = run(a.cache, a.yamnet, a.out, a.workers)
    (a.out / "result.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
