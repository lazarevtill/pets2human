"""How many DogSpeak clips does an open sound tagger hear as non-dog sound, and does that differ by breed?
Plan: research/runs/2026-12-22-dogspeak-yamnet-label-validity.md

    python -m experiments.dogspeak_yamnet DOGSPEAK_DIR MODEL_DIR

DOGSPEAK_DIR is T-6's folder (metadata.csv and clips/). MODEL_DIR holds the files pinned in PINS. Prints aggregate
JSON only: no file name, dog ID, per-clip score or feature. Needs experiments/s02_speech_detectors_requirements.txt.
"""
import hashlib
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import kruskal

from experiments.dogspeak_split_audit import CLIPS, admit

PINS = {"yamnet.tflite": "4d8b4a53282dc83ef04e3e7dbc4fbc98082e34e44ed798e16c3a0cdd4c584faf",
        "ontology.json": "9c685f4403eecc3ca9be37fd7285cf212feaaea6ff7229d3e7ca89e0d1f2d15d"}
SEED, BOOT, PERMS, WINDOW, HOP = 20261221, 10000, 2000, 15600, 7680
DOG = {"Dog", "Bark", "Yip", "Howl", "Bow-wow", "Growling", "Whimper (dog)"}
NEITHER = {"Animal", "Domestic animals, pets", "Silence"}
NON_DOG = ("speech-like", "music", "other animals", "other")
FROZEN = {"dog": "69-75", "speech-like": "0-5", "music": "25,27-28,87,132-276", "other animals": "76-86,88-131",
          "other": "6-24,26,29-66,277-493,495-520", "human voice": "0-34"}  # as listed in the plan


def spans(text):
    return [i for part in text.split(",") for a, _, b in [part.partition("-")] for i in range(int(a), int(b or a) + 1)]


def groups(names, ontology):
    """YAMNet indices per group; a class with two parents goes to the first group that claims it."""
    by_name, by_id = {o["name"]: o for o in ontology}, {o["id"]: o for o in ontology}

    def below(name):
        out, stack = set(), [by_name[name]["id"]]
        while stack:
            node = by_id[stack.pop()]
            out.add(node["name"])
            stack += node["child_ids"]
        return out
    taken, found = DOG | NEITHER, {"dog": DOG}
    for group, members in (("speech-like", below("Speech") | {"Human voice", "Conversation", "Narration, monologue"}),
                           ("music", below("Music")), ("other animals", below("Animal")), ("other", set(names))):
        found[group] = members - taken
        taken = taken | members
    found["human voice"] = below("Human voice")  # check 4 only; overlaps the groups above
    return {group: [i for i, n in enumerate(names) if n in members] for group, members in found.items()}


def windows(x):
    """15,600-sample windows every 7,680 samples; the last one padded with zeros."""
    n = 1 + -(-max(0, len(x) - WINDOW) // HOP)
    x = np.pad(x, (0, (n - 1) * HOP + WINDOW - len(x)))
    return x[np.arange(n)[:, None] * HOP + np.arange(WINDOW)]


def tag(model, x):
    """Window by class scores."""
    into, out = model.get_input_details()[0]["index"], model.get_output_details()[0]["index"]
    scores = []
    for w in windows(x).astype(np.float32):
        model.set_tensor(into, w)
        model.invoke()
        scores.append(model.get_tensor(out)[0].copy())
    return np.array(scores)


def non_dog(top, dog, others):
    """A clip is non-dog if any other group's clip score is strictly above the dog group's."""
    return np.max([top[g] for g in others], 0) > top[dog]


def h_stat(shares, breed):
    if np.ptp(shares) == 0:
        return 0.0
    return float(kruskal(*(shares[breed == b] for b in np.unique(breed))).statistic)


def within(label, other, rng):
    """Labels permuted between whole dogs sharing `other` (the T-6 helper needs scikit-learn, absent here)."""
    out = label.copy()
    for o in np.unique(other):
        out[other == o] = rng.permutation(label[other == o])
    return out


def resample(breed, rng, draws=BOOT):
    """How often each dog is drawn, dogs resampled with replacement within breed."""
    times = np.zeros((draws, len(breed)))
    for b in np.unique(breed):
        dogs = np.flatnonzero(breed == b)
        times[:, dogs] = rng.multinomial(len(dogs), np.full(len(dogs), 1 / len(dogs)), draws)
    return times


def summary(flag, breed, times, nulls, names):
    shares = flag.reshape(-1, CLIPS).mean(1)
    h = h_stat(shares, breed)
    null = np.array([h_stat(shares, p) for p in nulls])
    pick = lambda b: (times[:, breed == b] @ shares[breed == b]) / times[:, breed == b].sum(1)
    interval = lambda a: [round(float(v), 4) for v in np.percentile(a, [2.5, 97.5])]
    return {"share": round(float(flag.mean()), 4), "ci95": interval(times @ shares / times.sum(1)),
            "kruskal_h": round(h, 3), "epsilon_squared": round(h / (len(shares) - 1), 4),
            "breed_p": round(float((1 + (null >= h - 1e-9).sum()) / (1 + len(nulls))), 4),
            "by_breed": {n: {"share": round(float(shares[breed == b].mean()), 4), "ci95": interval(pick(b))}
                         for b, n in enumerate(names)}}


def verdict(share, upper, p):
    if p < 0.05:
        return "candidate channel confound for T-6 (claim supported within scope)"
    if upper < 0.10:
        return "no tagger-visible contamination that could carry breed (claim contradicted within scope)"
    if share >= 0.10:
        return "contamination without a breed link (inconclusive for the confound)"
    return "inconclusive on the amount; no breed link shown"


def main(data, folder):
    from ai_edge_litert.interpreter import Interpreter
    for name, digest in PINS.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"{name} is not the pinned file")
    names = zipfile.ZipFile(folder / "yamnet.tflite").read("yamnet_label_list.txt").decode().splitlines()
    index = groups(names, json.loads((folder / "ontology.json").read_text()))
    if any(index[g] != spans(t) for g, t in FROZEN.items()):
        raise ValueError("class groups differ from the frozen plan")
    rows, _ = admit(data)
    breeds = sorted({r[0] for r in rows})
    breed = np.array([breeds.index(r[0]) for r in rows[::CLIPS]])
    sex = np.array([r[1] for r in rows[::CLIPS]])
    canidae = names.index("Canidae, dogs, wolves")
    index["animals without canidae"] = [i for i in index["other animals"] if i != canidae]
    index["canidae"] = [canidae]
    model = Interpreter(str(folder / "yamnet.tflite"), num_threads=1)
    model.allocate_tensors()
    whole, first, winner, n_windows = {g: [] for g in index}, {g: [] for g in index}, [], 0
    for r in rows:
        s = tag(model, np.frombuffer(r[4], "<i2") / 32768)
        n_windows += len(s)
        for g, idx in index.items():
            whole[g].append(s[:, idx].max())
            first[g].append(s[0, idx].max())
        top = s.max(0)
        winner.append(names[max((i for g in NON_DOG for i in index[g]), key=top.__getitem__)])
    whole, first = ({g: np.array(v) for g, v in d.items()} for d in (whole, first))
    rng = np.random.default_rng(SEED)
    times = resample(breed, rng)
    nulls = [within(breed, sex, np.random.default_rng([SEED, i])) for i in range(PERMS)]
    result = lambda flag: summary(flag, breed, times, nulls, breeds)
    flag = non_dog(whole, "dog", NON_DOG)
    primary = result(flag)
    best_other = np.max([whole[g] for g in NON_DOG], 0)
    shares = np.sort(flag.reshape(-1, CLIPS).mean(1))
    return {
        "dogs": len(breed), "clips": len(rows), "windows": n_windows, "breed_order": breeds,
        "dogs_by_breed": [int((breed == b).sum()) for b in range(len(breeds))],
        "verdict": verdict(primary["share"], primary["ci95"][1], primary["breed_p"]),
        "primary_non_dog": primary,
        "by_group": {g: result(whole[g] > whole["dog"]) for g in NON_DOG},
        "checks": {
            "canidae_counted_as_dog": result(non_dog(whole | {"dog": np.maximum(whole["dog"], whole["canidae"])}, "dog",
                                                     ("speech-like", "music", "animals without canidae", "other"))),
            "any_human_voice": result(whole["human voice"] > whole["dog"]),
            "confident_non_dog_score_at_least_0.5": result(flag & (best_other >= 0.5)),
            "first_window_only": result(non_dog(first, "dog", NON_DOG)),
            "dog_score_below_0.1": result(whole["dog"] < 0.1)},
        "dog_share_min_quartiles_max": [round(float(np.percentile(shares, q)), 4) for q in (0, 25, 50, 75, 100)],
        "dogs_with_share_at_least_half": int((shares >= 0.5).sum()),
        "top_non_dog_winners": dict(Counter(np.array(winner)[flag]).most_common(10))}


if __name__ == "__main__":
    print(json.dumps(main(Path(sys.argv[1]), Path(sys.argv[2])), indent=1))
