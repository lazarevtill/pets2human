"""D01: are the dog play sounds the reviewer relabelled acoustically intermediate?
Frozen plan: research/runs/2026-12-22-d01-relabel-intermediate.md (amendments 1 and 2 apply)

    python -I experiments/d01_relabel_entropy.py METADATA ANNOTATIONS AUDIO_ZIP > result.json

METADATA is S02 file 05, ANNOTATIONS the unzipped file 04 and AUDIO_ZIP file 03, all kept
outside Git. The printed JSON is aggregate only: no file name, date, dog code or name appears.
Uses 2 processes.
"""

import csv
import hashlib
import io
import json
import sys
import zipfile
from multiprocessing import Pool
from pathlib import Path

if not __package__:  # run as a file under -I: put the repository, not the data, on the path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import c01_handle_control as c01  # noqa: E402
from experiments.d01_relabel_pairs import FIRST, REVIEWED, pairs, table  # noqa: E402
from experiments.play_pant_rhythm import require_release  # noqa: E402

np = c01.np
CLASSES = ("Pant", "Growl", "Grunt", "Other")
AUDIO = "339465a8754e5ad85356e1221a244135b54d7ada19acf5b7ba908c5aa4c61389"  # SHA-256 of file 03
SEED, DRAWS, RATE, SHORT, QUALIFY = 20261221, 10_000, 8000, 0.1, 5
FROZEN = {"pairs": 1554, "relabelled": 234, "qualifying_dogs": 13, "qualifying_dates": 9,
          "qualifying_relabelled": 225}


def paired_events(meta, folder):
    """Per paired reviewed dog event: (session, date, dog, tmin, tmax, class, relabelled, touches Human)."""
    with open(meta, encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter=";"))
    out = []
    for row in rows:
        stem = Path(row["Audio_file"]).stem
        second = table(folder, stem, "SecondLayer")
        human = [(float(t["tmin"]), float(t["tmax"])) for t in second if t["text"] == "Human"]
        reviewed = [(float(t["tmin"]), float(t["tmax"]), t["text"] if t["text"] in REVIEWED else "Other")
                    for t in second if t["text"] != "Human"]
        first = [(float(t["Begin Time (s)"]), float(t["End Time (s)"]), FIRST.get(t["Annotation"], "Other"))
                 for t in table(folder, stem, "FirstLayer") if t["Annotation"] != "L"]
        for i, j in pairs(reviewed, first):
            start, end, label = reviewed[i]
            out.append((stem, row["Recording_date"], row["ID_dog"], start, end, CLASSES.index(label),
                        label != first[j][2], any(s < end and e > start for s, e in human)))
    return out


def audio(raw):
    """Channels averaged on the 16-bit count scale C01's features expect (amendment 2), at 8 kHz."""
    from scipy.io import wavfile
    from scipy.signal import resample_poly
    rate, x = wavfile.read(io.BytesIO(raw))
    if rate != 48000 or x.dtype not in (np.int16, np.int32):
        raise ValueError("expected 16- or 32-bit integer PCM at 48 kHz")
    scale = 2.0 ** (16 - 8 * x.dtype.itemsize)  # full scale / 2**15: 1 for int16, 2**-16 for int32
    return resample_poly(x.reshape(len(x), -1).astype(float).mean(1) * scale, 1, 6)


def segment(x, start, end):
    """The event at 8 kHz; one under 0.1 s gets a 0.1 s window centred on it, kept inside the recording."""
    if end - start >= SHORT:
        return x[round(start * RATE):round(end * RATE)]
    i = round(min(max((start + end - SHORT) / 2, 0.0), len(x) / RATE - SHORT) * RATE)
    return x[i:i + round(SHORT * RATE)]


def features(job):
    """C01 summary (26 numbers), level in dB and truncation flag per event of one session."""
    archive, member, spans = job
    with zipfile.ZipFile(archive) as z:
        x = audio(z.read(member))
    out = []
    for start, end in spans:
        s = segment(x, start, end)
        if len(s) < 200:
            raise ValueError("segment shorter than one C01 frame")
        level = 10 * np.log10(np.mean((s - s.mean()) ** 2) + 1e-9)  # RMS in dB; the floor avoids log 0
        out.append((c01.summary(s), level, end * RATE > len(x) + 1))
    return out


def held_out(x, y, date, train):
    """Leave one date out: fit on the other dates' training rows, probabilities for the held-out date.
    A class missing from a training set gets probability 0."""
    from sklearn.linear_model import LogisticRegression
    p = np.zeros((len(y), len(CLASSES)))
    for d in np.unique(date):
        fit, out = train & (date != d), date == d
        mean, sd = x[fit].mean(0), x[fit].std(0)
        sd[sd == 0] = 1
        model = LogisticRegression(C=1.0, class_weight="balanced", tol=1e-8, max_iter=20000)
        model.fit((x[fit] - mean) / sd, y[fit])
        p[np.ix_(out, model.classes_)] = model.predict_proba((x[out] - mean) / sd)
    return p


def entropy(p):
    """Normalized posterior entropy: 0 when certain, 1 when uniform over the four classes."""
    logs = np.log(np.where(p > 0, p, 1))
    return -(p * logs).sum(1) / np.log(len(CLASSES))


def wins(score, relabelled, stratum, group, groups):
    """Per group: summed wins (relabelled score above agreed, ties 1/2) and pairs over the strata
    that hold both kinds of event; plus the strata used and the events they cover."""
    w, n = np.zeros(groups), np.zeros(groups)
    used = covered_r = covered_a = 0
    for s in np.unique(stratum):
        here = stratum == s
        r, a = score[here & relabelled], score[here & ~relabelled]
        if len(r) and len(a):
            g, = set(group[here])
            w[g] += (r[:, None] > a).sum() + 0.5 * (r[:, None] == a).sum()
            n[g] += len(r) * len(a)
            used, covered_r, covered_a = used + 1, covered_r + len(r), covered_a + len(a)
    return w, n, {"strata": used, "relabelled": covered_r, "agreed": covered_a, "pairs": int(n.sum())}


def interval(values):
    return [round(float(v), 4) for v in np.nanpercentile(values, [2.5, 97.5])]


def ratio(w, n, counts):
    """Point estimate and date-bootstrap interval of sum(w) / sum(n); counts are draws x groups."""
    with np.errstate(invalid="ignore", divide="ignore"):
        boot = counts @ w / (counts @ n)
    return {"point": round(float(w.sum() / n.sum()), 4), "interval": interval(boot),
            "undefined_draws": int(np.isnan(boot).sum())}


def balanced(confusion):
    """Mean recall over the classes present; confusion is (..., true, predicted)."""
    support = confusion.sum(-1)
    recall = np.diagonal(confusion, axis1=-2, axis2=-1) / np.maximum(support, 1)
    return (recall * (support > 0)).sum(-1) / (support > 0).sum(-1)


def verdict(point, low, high, control_low, qualifying):
    if qualifying < 4:
        return "underpowered"
    if low > 0.5 and point >= 0.6:
        return "supported"
    if low <= 0.5 <= high < 0.6 or high < 0.5:
        return "contradicted" if control_low > 0.25 else "inconclusive: insensitive model"
    return "inconclusive"


def draws(groups):
    """DRAWS x groups multiplicities of a with-replacement resample, from a fresh generator."""
    pick = np.random.default_rng(SEED).integers(0, groups, (DRAWS, groups))
    return np.stack([np.bincount(row, minlength=groups) for row in pick])


def score(meta, folder, archive):
    require_release(meta, folder)
    h = hashlib.sha256()
    with open(archive, "rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    if h.hexdigest() != AUDIO:
        raise ValueError("audio archive is not file 03 of the pinned S02 release")
    events = paired_events(meta, folder)
    with zipfile.ZipFile(archive) as z:
        wavs = {Path(n).stem: n for n in z.namelist() if n.endswith(".wav") and "__MACOSX" not in n}
    sessions = sorted({e[0] for e in events})
    with Pool(2) as pool:
        found = pool.map(features, [(archive, wavs[s], [(e[3], e[4]) for e in events if e[0] == s])
                                    for s in sessions])
    by_session = dict(zip(sessions, found))
    feats = [f for s in sessions for f in by_session[s]]
    events = [e for s in sessions for e in events if e[0] == s]  # same order as feats

    x = np.array([f[0] for f in feats])
    level = np.array([f[1] for f in feats])
    truncated = int(sum(f[2] for f in feats))
    date = np.unique([e[1] for e in events], return_inverse=True)[1]
    dog = np.unique([e[2] for e in events], return_inverse=True)[1]
    start, end = np.array([e[3] for e in events]), np.array([e[4] for e in events])
    y = np.array([e[5] for e in events])
    relabelled = np.array([e[6] for e in events])
    human = np.array([e[7] for e in events])
    duration = end - start

    per_dog = np.bincount(dog, weights=relabelled)
    qualifying = per_dog >= QUALIFY
    q_dates = np.unique(date[qualifying[dog]])
    found_counts = {"pairs": len(events), "relabelled": int(relabelled.sum()),
                    "qualifying_dogs": int(qualifying.sum()), "qualifying_dates": len(q_dates),
                    "qualifying_relabelled": int(per_dog[qualifying].sum())}
    if found_counts != FROZEN:
        raise ValueError(f"pairing differs from the frozen counts: {found_counts}")

    p = held_out(x, y, date, ~relabelled)
    h_score = entropy(p)

    # matched AUC: strata = qualifying dog x duration quintile x level quintile, cut over all pairs
    quint = lambda v: np.searchsorted(np.quantile(v, [0.2, 0.4, 0.6, 0.8]), v, side="right")  # noqa: E731
    group = np.searchsorted(q_dates, date)  # index among the 9 qualifying dates
    keep = qualifying[dog]
    counts9 = draws(len(q_dates))
    matched_strata = dog * 25 + quint(duration) * 5 + quint(level)
    w, n, coverage = wins(h_score[keep], relabelled[keep], matched_strata[keep], group[keep], len(q_dates))
    matched = ratio(w, n, counts9)

    lodo = [(w.sum() - w[g]) / (n.sum() - n[g]) for g in range(len(q_dates))]
    no_voice = keep & ~human
    wh, nh, coverage_h = wins(h_score[no_voice], relabelled[no_voice], matched_strata[no_voice],
                              group[no_voice], len(q_dates))
    wc, nc, coverage_c = wins(h_score[keep], relabelled[keep], (dog * 4 + y)[keep], group[keep],
                              len(q_dates))

    # within-dog AUC, unmatched: one stratum per qualifying dog, mean over dogs
    dog_auc, dog_group = [], []
    for d in np.flatnonzero(qualifying):
        here = dog == d
        a, b, _ = wins(h_score[here], relabelled[here], dog[here], np.zeros(here.sum(), int), 1)
        dog_auc.append(a[0] / b[0])
        dog_group.append(group[here][0])
    s_auc = np.bincount(dog_group, weights=dog_auc, minlength=len(q_dates))
    s_n = np.bincount(dog_group, minlength=len(q_dates)).astype(float)
    within = ratio(s_auc, s_n, counts9)

    # positive control: balanced accuracy on held-out agreed events, bootstrap over all 11 dates
    agreed = ~relabelled
    conf = np.zeros((date.max() + 1, len(CLASSES), len(CLASSES)), int)
    np.add.at(conf, (date[agreed], y[agreed], p[agreed].argmax(1)), 1)
    counts11 = draws(len(conf))
    pooled = conf.sum(0)
    boot_ba = balanced(np.tensordot(counts11, conf, 1))
    control = {"balanced_accuracy": round(float(balanced(pooled)), 4), "interval": interval(boot_ba),
               "recall": dict(zip(CLASSES, np.round(np.diagonal(pooled) / pooled.sum(1), 4).tolist())),
               "confusion_true_by_predicted": pooled.tolist(), "chance": 0.25}

    import scipy
    import sklearn
    return {
        "verdict": verdict(matched["point"], *matched["interval"], control["interval"][0],
                           int(qualifying.sum())),
        "rule": "supported if matched AUC interval > 0.5 and point >= 0.6; contradicted if the interval "
                "includes 0.5 with upper < 0.6 or upper < 0.5 (inconclusive if the control's lower "
                "bound <= 0.25); otherwise inconclusive",
        "counts": {**found_counts, "agreed": int(agreed.sum()), "dates": len(conf),
                   "events_padded_to_0.1_s": int((duration < SHORT).sum()),
                   "events_past_recording_end": truncated,
                   "touching_human_voice": {"relabelled": int((human & relabelled & keep).sum()),
                                            "agreed": int((human & agreed & keep).sum())}},
        "matched_auc": {**matched, "coverage": coverage},
        "also_reported": {
            "within_dog_auc_unmatched": {"mean": within["point"], "interval": within["interval"],
                                         "dogs_sorted": sorted(round(float(v), 4) for v in dog_auc)},
            "class_stratified_auc": {**ratio(wc, nc, counts9), "coverage": coverage_c},
            "matched_auc_without_human_overlap": {**ratio(wh, nh, counts9), "coverage": coverage_h},
            "matched_auc_leave_one_date_out": [round(float(min(lodo)), 4), round(float(max(lodo)), 4)],
        },
        "positive_control": control,
        "settings": {"seed": SEED, "draws": DRAWS, "bootstrap": "dates, held-out scores fixed, no refit",
                     "numpy": np.__version__, "scipy": scipy.__version__, "sklearn": sklearn.__version__},
    }


if __name__ == "__main__":
    print(json.dumps(score(*sys.argv[1:4]), indent=1))
