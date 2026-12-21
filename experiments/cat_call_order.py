"""Do successive meows of one session share a direction of change in duration?
Frozen plan: research/runs/2026-12-21-cat-call-order.md

    python -m experiments.cat_call_order WAV_DIR SEQUENCE_DIR [--audit]

WAV_DIR holds the CatMeows dataset.zip clips, SEQUENCE_DIR the uncut recordings from
extras.zip (its "sequences" folder); both stay outside Git. --audit prints counts and the
time-order check only and relates no acoustic measure to call order. Output is aggregate
JSON: households are numbered by amount of data and no source identifier appears.
"""

import argparse
import hashlib
import json
import re
import wave
from collections import Counter, defaultdict
from pathlib import Path

from experiments.c01_handle_control import admit as require_catmeows

try:
    import numpy as np
except ImportError:  # the offline CI has no third-party packages; naming and verdict still run
    np = None

RATE, HANDLE, EDGE = 8000, 4000, 3200  # 0.5 s documented handle; outer 0.4 s is background
MIN_CALLS, DROP_DB, GAP_DB = 3, 15, 20
FIRST_STEP = 0.05 / 5  # strictest Holm step in a family of five primary tests
MARGIN = 0.25  # tau of a 25% change, the published low-to-high difference in kitten calls
NAME = re.compile(r"([BFI])_(\w{5})_(?:EU|MC)_(?:FI|FN|MI|MN)_(\w{5})_(\d)(\d\d)\.wav")
SEQUENCE = re.compile(r"([BFI])_(\w{5})_(?:EU|MC)_(?:FI|FN|MI|MN)_\w{5}_(\d)SEQ\d\.wav")
# In one session the uncut audio shows that the last four numbers were given to earlier calls.
LATE_SESSION, LATE = ("I", 20, 21), {18: 7.5, 19: 15.5, 20: 16.5, 21: 17.5}


def admit(names):
    """Group clips into sessions in time order; drop a cat's minority-owner clip."""
    parsed = []
    for name in sorted(names):
        match = NAME.fullmatch(name)
        if not match:
            raise ValueError("unexpected clip name")
        parsed.append((name, *match.groups()))
    owners = defaultdict(Counter)
    for _, _, cat, owner, _, _ in parsed:
        owners[cat][owner] += 1
    home = {cat: count.most_common(1)[0][0] for cat, count in owners.items()}
    groups = defaultdict(dict)
    for name, label, cat, owner, session, number in parsed:
        if owner == home[cat]:
            groups[cat, label, session][int(number)] = name
    sessions = []
    for (cat, label, session), clips in sorted(groups.items()):
        late = LATE if (label, len(clips), max(clips)) == LATE_SESSION else {}
        order = sorted(clips, key=lambda n: late.get(n, n))
        sessions.append({"cat": cat, "home": home[cat], "label": label,
                         "key": (cat, label, session), "names": [clips[n] for n in order]})
    return sessions, len(parsed) - sum(len(s["names"]) for s in sessions)


def verdict(primary, loud, verified):
    """Holm across five tests: p <= 0.01 always survives, p > 0.05 never does."""
    if primary["p"] > 0.05:
        low, high = primary["ci95"] or (-1, 1)
        return "no shared change of 25%" if -MARGIN < low and high < MARGIN else "inconclusive"
    sign = primary["estimate"]
    if loud["p"] > 0.05 or loud["estimate"] * sign <= 0 or verified["estimate"] * sign <= 0:
        return "inconclusive: cutting, noise or numbering not excluded"
    return "supported within scope" if primary["p"] <= FIRST_STEP else "supported only if Holm passes"


def power(x):
    """Mean square of 25 ms frames every 10 ms."""
    x = x - x.mean()
    return (x[np.arange(0, len(x) - 199, 80)[:, None] + np.arange(200)] ** 2).mean(1)


def samples(path):
    with wave.open(str(path)) as audio:
        if audio.getparams()[:3] != (1, 2, RATE):
            raise ValueError("expected mono 16-bit 8 kHz audio")
        return np.frombuffer(audio.readframes(audio.getnframes()), "<i2").astype(float)


def measure(x):
    """Core duration; time within 15 dB of the call's own peak; background level; peak gap."""
    core, edge = power(x[HANDLE:-HANDLE]), np.r_[power(x[:EDGE]), power(x[-EDGE:])]
    loud = np.flatnonzero(core >= core.max() * 10 ** (-DROP_DB / 10))
    return {"duration": len(x) / RATE - 1, "loud": 0.01 * (loud[-1] - loud[0]) + 0.025,
            "background": 10 * np.log10(np.median(edge) + 1),
            "gap": 10 * np.log10((core.max() + 1e-9) / (edge.max() + 1e-9))}


def locate(clip, uncut):
    """Best normalized cross-correlation of a call core with an uncut recording."""
    t = clip - clip.mean()
    if len(uncut) < len(t):
        return 0.0, 0
    size = 2 ** int(np.ceil(np.log2(len(uncut) + len(t))))
    cross = np.fft.irfft(np.fft.rfft(uncut, size) * np.conj(np.fft.rfft(t, size)), size)
    cross = cross[:len(uncut) - len(t) + 1]
    one, two = (np.cumsum(np.r_[0, uncut ** k]) for k in (1, 2))
    n = len(t)
    spread = two[n:] - two[:-n] - (one[n:] - one[:-n]) ** 2 / n
    r = cross / np.sqrt(np.maximum(spread, 1) * (t @ t))
    return float(r.max()), int(r.argmax())


def tau(values):
    """Kendall tau-a of value with call order: (later longer - later shorter) / pairs."""
    i, j = np.triu_indices(len(values), 1)
    return float(np.sign(values[j] - values[i]).mean())


def log_slope(values):
    """Least-squares change of log(value) from the first to the last call."""
    x = np.linspace(-0.5, 0.5, len(values))
    return float(x @ np.log(values) / (x @ x))


def flip_test(x, w):
    """Weighted mean, exact two-sided sign-flip p, and the interval that inverts that test."""
    x, w = np.asarray(x, float), np.asarray(w, float)
    k = len(x)
    if not k:
        return None
    signs = 1 - 2 * ((np.arange(2 ** (k - 1))[:, None] >> np.arange(k)) & 1).astype(np.int8)
    a, b, flip_a, flip_b = w @ x, w.sum(), signs @ (w * x), signs @ w
    with np.errstate(divide="ignore", invalid="ignore"):
        ends = np.stack([(a - flip_a) / (b - flip_b), (a + flip_a) / (b + flip_b)])
    fixed = np.abs(flip_b) > b - 1e-9  # these flips never exclude any value
    low, high = np.where(fixed, -np.inf, ends.min(0)), np.where(fixed, np.inf, ends.max(0))
    cut = int(0.05 * len(low) + 1e-9)
    ci = [float(np.sort(low)[cut]), float(np.sort(high)[-1 - cut])]
    return {"units": k, "estimate": float(a / b), "p": float((np.abs(flip_a) >= abs(a) - 1e-9).mean()),
            "ci95": ci if np.isfinite(ci).all() else None}


def unit_values(sessions, key, unit="home", statistic=tau):
    """Per household (or cat): session statistics averaged with weight calls - 1."""
    total, weight = Counter(), Counter()
    for s in sessions:
        if len(s[key]) >= MIN_CALLS:
            total[s[unit]] += (len(s[key]) - 1) * statistic(s[key])
            weight[s[unit]] += len(s[key]) - 1
    return {u: (total[u] / weight[u], weight[u]) for u in sorted(weight)}


def trend(sessions, key, **options):
    values = unit_values(sessions, key, **options).values()
    return flip_test([v for v, _ in values], np.sqrt([n for _, n in values]))


def contrast(sessions, key):
    """Isolation minus home situations inside each household that has both."""
    away = unit_values([s for s in sessions if s["label"] == "I"], key)
    near = unit_values([s for s in sessions if s["label"] != "I"], key)
    both = sorted(set(away) & set(near))
    return flip_test([away[h][0] - near[h][0] for h in both],
                     [(1 / away[h][1] + 1 / near[h][1]) ** -0.5 for h in both])


def score(sessions, uncut):
    """Primary test, negative control and four checks. `uncut` holds one entry per sequence file."""
    result = {"primary_duration": trend(sessions, "duration"),
              "control_background_level": trend(sessions, "background"),
              "check_time_within_15db_of_peak": trend(sessions, "loud"),
              "check_order_verified_in_uncut_audio": trend(uncut, "duration"),
              "check_isolation_minus_home": contrast(sessions, "duration"),
              "check_cats_as_units": trend(sessions, "duration", unit="cat")}
    slope = trend(sessions, "duration", statistic=log_slope)
    result["descriptive_first_to_last_percent"] = {
        "estimate": float(100 * np.expm1(slope["estimate"])),
        "ci95": slope["ci95"] and [float(100 * np.expm1(v)) for v in slope["ci95"]]}
    result["verdict"] = verdict(result["primary_duration"], result["check_time_within_15db_of_peak"],
                                result["check_order_verified_in_uncut_audio"])
    return result


def size(sessions, key="names"):
    kept = [s for s in sessions if len(s[key]) >= MIN_CALLS]
    return {"calls": sum(len(s[key]) for s in kept), "sessions": len(kept),
            "sessions_by_situation": dict(sorted(Counter(s["label"] for s in kept).items())),
            "cats": len({s["cat"] for s in kept}), "households": len({s["home"] for s in kept})}


def require_sequences(folder):
    """Refuse anything but the 30 uncut recordings of the pinned extras.zip."""
    digest = hashlib.sha256()
    for path in sorted(Path(folder).glob("*.wav")):
        digest.update(path.name.encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest())
    if digest.hexdigest() != "e17332249ca343af9fc1aa3b6fea28ba4d4c864269fe16e041da593f53bc7223":
        raise ValueError("uncut recordings differ from CatMeows 1.0.2 extras.zip")


def run(folder, sequences, audit=False):
    require_catmeows(folder)
    require_sequences(sequences)
    return evaluate(folder, sequences, audit)


def evaluate(folder, sequences, audit=False):
    sessions, dropped = admit(p.name for p in Path(folder).glob("*.wav"))
    audio = {name: samples(Path(folder) / name) for s in sessions for name in s["names"]}
    by_key, uncut, ordered = {s["key"]: s for s in sessions}, [], [0, 0]
    for path in sorted(Path(sequences).glob("*.wav")):
        label, cat, number = SEQUENCE.fullmatch(path.name).groups()
        session, long = by_key[cat, label, number], samples(path)
        hits = [(name, *locate(audio[name][HANDLE:-HANDLE], long)) for name in session["names"]]
        found = [(name, at) for name, r, at in hits if r > 0.98]
        ordered[0] += sum(b[1] > a[1] for a, b in zip(found, found[1:]))
        ordered[1] += max(len(found) - 1, 0)
        uncut.append({**session, "names": [name for name, _ in found]})
    if ordered[0] != ordered[1]:
        raise ValueError("call order disagrees with the uncut audio")
    report = {"clips_admitted": len(audio), "clips_dropped": dropped, "eligible": size(sessions),
              "order_steps_confirmed_in_uncut_audio": ordered, "eligible_uncut": size(uncut)}
    if audit:
        return report
    values = {name: measure(x) for name, x in audio.items()}
    for s in sessions + uncut:
        table = {k: np.array([values[n][k] for n in s["names"]])
                 for k in ("duration", "loud", "background", "gap")}
        s.update(table, loud=table["loud"][table["gap"] >= GAP_DB])
    report["eligible_loud"] = size(sessions, "loud")
    homes = sorted(unit_values(sessions, "duration").values(), key=lambda v: -v[1])
    report["households_calls_minus_sessions_and_tau"] = homes
    return report | score(sessions, uncut)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path)
    parser.add_argument("sequences", type=Path)
    parser.add_argument("--audit", action="store_true", help="counts and order check only")
    args = parser.parse_args()
    if np is None:
        parser.exit(2, "error: install experiments/cat_call_order_requirements.txt first\n")
    result = run(args.folder, args.sequences, args.audit)
    print(json.dumps(json.loads(json.dumps(result), parse_float=lambda v: round(float(v), 5)), indent=1))
