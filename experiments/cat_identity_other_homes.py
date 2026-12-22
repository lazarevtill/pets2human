"""Do the CatMeows cats outside T-9's ten-cat home keep a recognizable meow across sessions, beyond
the background of the same clips? T-9's harness with the cohorts swapped.
Plan: research/runs/2026-12-22-t9-identity-other-homes.md

    python -m experiments.cat_identity_other_homes WAV_DIR

WAV_DIR holds the CatMeows dataset.zip clips, kept outside Git. The printed JSON is aggregate only:
cats are numbered by clip count and no source identifier appears.
"""

import argparse
import json
import wave
from collections import Counter
from pathlib import Path

from experiments import cat_identity_one_household as t9
from experiments.c01_handle_control import admit as require_catmeows

np = t9.np
MIN_CATS, LOUD, ECHO = 5, 2000, .9  # stop rule; shared-audio audit: loudest 0.25 s, Pearson r > 0.90


def verdict(p, vocal_ci, delta_ci):
    if p <= .01 and delta_ci[0] > 0:
        return "supported within scope"
    if p > .05 and (vocal_ci[1] < .75 or delta_ci[1] < 0):
        return "contradicted"
    return "inconclusive"


def wording(primary, pitch):
    """The plan's limits on wording, or None."""
    if primary["vocal"]["p"] <= .01 and primary["delta"]["ci95"][0] <= 0:
        return "cat plus home, not voice"
    if verdict(primary["p_primary"], primary["vocal"]["ci95"], primary["delta"]["ci95"]).startswith("supported") \
            and pitch["vocal"]["p"] > .05:
        return "cat plus headset or home, not voice"
    return None


def cohorts(rows):
    """Split admitted rows: test cats live outside the home with the most cats and have clips under at
    least two session numbers; that home is the metric cohort. Returns (test, metric, unused)."""
    shared = Counter(home for _, home in {(r[2], r[4]) for r in rows}).most_common(1)[0][0]
    sessions = {}
    for r in rows:
        sessions.setdefault(r[2], set()).add(r[5])
    away = [r for r in rows if r[4] != shared]
    return ([r for r in away if len(sessions[r[2]]) >= 2], [r for r in rows if r[4] == shared],
            [r for r in away if len(sessions[r[2]]) < 2])


def samples(path):
    with wave.open(str(path)) as audio:
        return np.frombuffer(audio.readframes(audio.getnframes()), "<i2").astype(float)


def echoes(signals, session):
    """T-9's pre-score audit: does the loudest 0.25 s of a clip reappear (Pearson r > 0.90 at some
    lag) in a clip from another session number? Counts directed comparisons and matches."""
    n = 1 << (max(map(len, signals)) + LOUD).bit_length()
    spectra = np.array([np.fft.rfft(x, n) for x in signals])
    windows = []
    for y in signals:  # centred energy of every LOUD-sample window
        s1, s2 = (np.convolve(v, np.ones(LOUD), "valid") for v in (y, y * y))
        windows.append(np.sqrt(np.maximum(s2 - s1 * s1 / LOUD, 1e-12)))
    compared = matched = 0
    for a, x in enumerate(signals):
        k = np.convolve(x * x, np.ones(LOUD), "valid").argmax()
        q = x[k:k + LOUD] - x[k:k + LOUD].mean()
        q /= np.linalg.norm(q) + 1e-12
        other = np.flatnonzero(session != session[a])
        lagged = np.fft.irfft(spectra[other] * np.conj(np.fft.rfft(q, n)), n)  # sum_t y[t + lag] q[t]
        for b, row in zip(other, lagged):
            compared += 1
            matched += bool((row[:len(windows[b])] / windows[b]).max() > ECHO)
    return {"comparisons": compared, "matches": matched}


def run(folder, *, permutations=t9.PERMUTATIONS):
    """Score CatMeows 1.0.2 only: a missing, changed or extra clip stops the run."""
    require_catmeows(folder)
    return evaluate(folder, permutations=permutations)


def evaluate(folder, *, permutations=t9.PERMUTATIONS):
    rows, dropped = t9.admit(p.name for p in Path(folder).glob("*.wav"))
    ours, metric, unused = cohorts(rows)
    count = Counter((r[2], r[1], r[5]) for r in ours)
    sizes = {c: [-count[c, *cell] for cell in t9.CELLS] for c in {r[2] for r in ours}}
    names = sorted(sizes, key=lambda c: (sum(sizes[c]), sizes[c]))  # most clips first, as in T-9
    out = {"dropped_miscoded_duplicates": dropped,
           "test": {"clips": len(ours), "cats": len(names), "homes": len({r[4] for r in ours})},
           "metric_from": {"clips": len(metric), "cats": len({r[2] for r in metric}), "homes": 1},
           "not_used_single_session": {"clips": len(unused), "cats": len({r[2] for r in unused})}}
    if len(names) < MIN_CATS:
        return t9.tidy({**out, "verdict": "stopped: underpowered, fewer than 5 test cats"})
    labels = [(names.index(r[2]), r[1], r[5]) for r in ours]
    blocks = sorted(set(labels))
    block = np.array([blocks.index(b) for b in labels])
    out["clips_per_cat"] = {f"C{k + 1:02d}": -sum(sizes[c]) for k, c in enumerate(names)}
    out["blocks"] = len(blocks)
    clips, means = [t9.read(Path(folder) / r[0]) for r in ours + metric], {}  # read() checks format and length
    out["shared_audio_audit"] = echoes([samples(Path(folder) / r[0]) for r in ours], np.array([r[5] for r in ours]))
    if out["shared_audio_audit"]["matches"]:
        return t9.tidy({**out, "verdict": "stopped: audio shared between sessions"})
    for arm in clips[0]:
        x = np.array([c[arm] for c in clips])
        z = x[:len(ours)] @ t9.whitener(x[len(ours):], [r[2] for r in metric])
        means[arm] = np.array([z[block == b].mean(0) for b in range(len(blocks))])
    order = t9.shuffles(blocks, permutations, np.random.default_rng(t9.SEED))
    primary = t9.compare(means["vocal"], means["handles"], order, t9.matchings(blocks))
    pitch = t9.compare(means["pitch"], means["handles"], order, t9.matchings(blocks))
    return t9.tidy({
        **out, "verdict": verdict(primary["p_primary"], primary["vocal"]["ci95"], primary["delta"]["ci95"]),
        "wording_limit": wording(primary, pitch), "primary_other_session": primary,
        "secondary": {
            "other_session_and_other_situation": t9.compare(means["vocal"], means["handles"], order,
                                                            t9.matchings(blocks, cross_situation=True)),
            "pitch_and_duration_as_vocal_arm": pitch}})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/cat_identity_one_household_requirements.txt first\n")
    print(json.dumps(run(args.folder), indent=1))
