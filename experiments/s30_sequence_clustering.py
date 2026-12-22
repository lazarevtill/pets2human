"""B01: do dogs that heard the same random S30 sequence make the same first move?
Frozen plan: research/runs/2026-12-22-ext-s30-sequence-clustering.md

    python -m experiments.s30_sequence_clustering --simulate        # power and controls, no data
    python -m experiments.s30_sequence_clustering SUPPLEMENT_DIR    # score the published table
    python -m experiments.s30_sequence_clustering SUPPLEMENT_DIR --exploratory  # added after scoring

SUPPLEMENT_DIR holds supplementary files 1 (CSV), 2 (Praat) and 4 (R script) of
10.1038/s41598-026-46906-y, kept outside Git. The printed JSON is aggregate only.
"""

import argparse
import csv
import hashlib
import re
from pathlib import Path

import numpy as np

from experiments import dog_call_reactions as r

SEED, DRAWS, STUDIES, PERMS, RATE = 20261222, 20_000, 2_000, 999, 0.71
PRAAT_SHA256 = "52d2c8d0d179f07581478e678ae48ed88d64260e1fe073cf44a2b02885af0990"
# Recordings per group from the paper's methods, in the order of r.CALLS (distress, agonistic, play).
NSOUND = {"dog": (10, 10, 10), "chimpanzee": (14, 35, 13), "human": (12, 32, 16), "speech": (12, 14, 12)}
DESIGNS = {  # who shares a label within a group of n dogs
    "A_actual_one_sequence_per_dog": lambda rng, n, k: np.arange(n),
    "B_premise_four_sequences_per_group": lambda rng, n, k: np.arange(n) % 4,
    "C_next_test_first_recording": lambda rng, n, k: rng.integers(0, k, n),
}


def chi2_null(labels, y, perms=None, rng=None):
    """Pearson chi-square of label by move for one group; with perms, one value per within-group shuffle.

    labels are 0..K-1, y is 0/1. A group with only one kind of move gives 0.
    """
    n, a = len(y), int(y.sum())
    ys = y[None, :] if perms is None else rng.permuted(np.tile(y, (perms, 1)), axis=1)
    if a in (0, n):
        return np.zeros(len(ys))
    onehot = np.eye(labels.max() + 1)[labels]
    size, p = onehot.sum(0), a / n
    keep = size > 0
    return (((ys @ onehot)[:, keep] - size[keep] * p) ** 2 / (size[keep] * p * (1 - p))).sum(1)


def perm_test(groups, draws, rng):
    """groups: [(labels, y)]. Sum of chi-squares over groups; labels shuffled within each group."""
    observed = sum(chi2_null(lab, y)[0] for lab, y in groups)
    null = sum(chi2_null(lab, y, draws, rng) for lab, y in groups)
    return {"statistic": float(observed), "p": float((1 + (null >= observed - 1e-9).sum()) / (1 + draws)),
            "distinct_null_values": int(len(np.unique(null.round(9))))}


def simulate(rng, makers, sd, studies=STUDIES, perms=PERMS):
    """Share of simulated studies with p <= 0.05. makers: one function rng -> labels per group."""
    hits = 0
    for _ in range(studies):
        groups = []
        for make in makers:
            labels = np.unique(make(rng), return_inverse=True)[1]
            shift = rng.normal(0, sd, labels.max() + 1)[labels]
            chance = 1 / (1 + np.exp(-(np.log(RATE / (1 - RATE)) + shift)))
            groups.append((labels, (rng.random(len(labels)) < chance).astype(float)))
        hits += perm_test(groups, perms, rng)["p"] <= 0.05
    return hits / studies


def makers(design, sources=r.SOURCES):
    """One label maker per group, with Table 4 group sizes and the paper's recording counts."""
    return [lambda rng, n=n, k=k: DESIGNS[design](rng, n, k)
            for s in sources for n, k in zip(r.GROUPS[s], NSOUND[s])]


def simulation(studies=STUDIES, perms=PERMS):
    out = {}
    for i, design in enumerate(DESIGNS):
        for j, sd in enumerate((0.0, 0.5, 1.0)):
            for m, (subset, sources) in enumerate((("all_12_groups", r.SOURCES), ("dog_calls_only", ("dog",)))):
                rng = np.random.default_rng([SEED, i, j, m])
                out[f"{design} sd_{sd} {subset}"] = simulate(rng, makers(design, sources), sd, studies, perms)
    calib = [v for k, v in out.items() if " sd_0.0 " in k and not k.startswith("A_")]
    out["control_1_calibration_passes"] = all(0.02 <= v <= 0.08 for v in calib)
    out["control_2_positive_control_passes"] = out["B_premise_four_sequences_per_group sd_1.0 all_12_groups"] > 0.10
    return out


def number_test(groups, draws, rng):
    """Exploratory, added after scoring. groups: [(sequence numbers, y)]; a number recurs across groups.

    Each group's own approach rate is removed; statistic = sum over numbers of (O - E)^2 / V.
    Null: moves shuffled within group, so who shares a number across groups is random.
    """
    size = 1 + max(int(x.max()) for x, _ in groups)
    total, var = 0, np.zeros(size)
    for numbers, y in groups:
        onehot, rate = np.eye(size)[numbers], y.mean()
        var += onehot.sum(0) * rate * (1 - rate)
        ys = np.vstack([y, rng.permuted(np.tile(y, (draws, 1)), axis=1)])
        total = total + (ys - rate) @ onehot
    keep = var > 0
    stat = (total[:, keep] ** 2 / var[keep]).sum(1)
    return {"statistic": float(stat[0]), "p": float((stat >= stat[0] - 1e-9).sum() / (1 + draws)),
            "numbers": int(keep.sum())}


def load(folder, verify=True):
    """PR #10's dogs (authors' exclusion applied, files 1 and 4 checked) plus sequence and latency."""
    dogs = r.load(folder, verify)
    praat = next(Path(folder).glob("*MOESM2_ESM.praat")).read_bytes()
    if verify and hashlib.sha256(praat).hexdigest() != PRAAT_SHA256:
        raise ValueError("MOESM2_ESM.praat is not the pinned file")
    cycles = int(re.search(r"integer cycles (\d+)", praat.decode("utf-8")).group(1))
    removed = re.findall(r'filter\(name != "([^"]+)"\)',
                         next(Path(folder).glob("*MOESM4_ESM.rmd")).read_text(encoding="utf-8"))
    text = next(Path(folder).glob("*MOESM1_ESM.csv")).read_text(encoding="utf-8")
    rows = [row for row in csv.DictReader(text.splitlines(), delimiter="\t") if row["name"] not in removed]
    if len(rows) != len(dogs):
        raise ValueError("row count differs from PR #10's loader")
    for dog, row in zip(dogs, rows):
        if row["Context"].split("/")[0].lower() != dog["call"]:
            raise ValueError("rows out of step with PR #10's loader")
        prefix, number = re.fullmatch(r"([a-z]+)(\d+)", row["sound"]).groups()
        if not 1 <= int(number) <= cycles:
            raise ValueError("sequence number outside the script's cycles")
        column = {1: "Approach_latency", 0: "Withdrawal_latency"}.get(dog["approach"])
        value = row[column].replace(",", ".") if column else ""
        dog.update(sequence=row["sound"], prefix=prefix, latency=float(value) if value else None)
    return dogs, cycles


def gate(dogs):
    """Per group: dogs, distinct sequence labels, most dogs sharing one label, distinct label prefixes."""
    out = {}
    for s in r.SOURCES:
        for c in r.CALLS:
            seqs = [d["sequence"] for d in dogs if (d["source"], d["call"]) == (s, c)]
            out[f"{s} {c}"] = {"dogs": len(seqs), "labels": len(set(seqs)),
                               "most_dogs_on_one_label": max((seqs.count(q) for q in set(seqs)), default=0),
                               "prefixes": len({d["prefix"] for d in dogs if (d["source"], d["call"]) == (s, c)})}
    return out


def movers(dogs, sources=r.SOURCES):
    groups = []
    for s in sources:
        for c in r.CALLS:
            moved = [d for d in dogs if (d["source"], d["call"]) == (s, c) and d["approach"] is not None]
            labels = np.unique([d["sequence"] for d in moved], return_inverse=True)[1]
            groups.append((labels, np.array([d["approach"] for d in moved], float)))
    return groups


def run(folder):
    dogs, cycles = load(folder)
    r.require_groups(dogs)
    design = gate(dogs)
    identifiable = any(g["most_dogs_on_one_label"] > 1 for g in design.values())
    primary = perm_test(movers(dogs), DRAWS, np.random.default_rng(SEED))
    secondary = perm_test(movers(dogs, ("dog",)), DRAWS, np.random.default_rng([SEED, 1]))
    if not identifiable:
        verdict = "blocked by design: one dog per sequence, so sequence and dog cannot be told apart"
    else:  # Not expected; power on the observed label structure decides between the last two outcomes.
        fixed = [lambda rng, x=labels: x for labels, _ in movers(dogs)]
        power = simulate(np.random.default_rng([SEED, 2]), fixed, 1.0)
        verdict = ("contradicted" if primary["p"] <= 0.05 else
                   "supported for SD >= 1.0 only" if power >= 0.8 else "inconclusive")
    late = np.array([d["latency"] for d in dogs if d["approach"] is not None and d["latency"] is not None])
    return {
        "dogs": len(dogs), "dogs_that_moved": sum(d["approach"] is not None for d in dogs),
        "script_cycles": cycles, "design_gate": design, "identifiable": identifiable,
        "primary_all_groups": primary, "secondary_dog_calls_only": secondary,
        "control_3_null_has_one_value": primary["distinct_null_values"] == 1,
        "verdict": verdict,
        "first_move_latency_pooled": {
            "n": int(len(late)), "missing": sum(d["approach"] is not None and d["latency"] is None for d in dogs),
            "quartiles_s": [float(q) for q in np.percentile(late, [25, 50, 75])],
            "share_within_5_s": float((late <= 5).mean())}}


def exploratory(folder):
    """Added after scoring: do dogs that share a sequence number across groups move alike?"""
    dogs = load(folder)[0]
    out = {}
    for name, sources in (("all_12_groups", r.SOURCES), ("dog_calls_only", ("dog",))):
        groups = []
        for s in sources:
            for c in r.CALLS:
                moved = [d for d in dogs if (d["source"], d["call"]) == (s, c) and d["approach"] is not None]
                groups.append((np.array([int(re.sub(r"\D", "", d["sequence"])) for d in moved]),
                               np.array([d["approach"] for d in moved], float)))
        out[f"exploratory_number_across_{name}"] = number_test(groups, DRAWS, np.random.default_rng([SEED, 3]))
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path, nargs="?")
    parser.add_argument("--simulate", action="store_true")
    parser.add_argument("--exploratory", action="store_true", help="sequence number shared across groups")
    args = parser.parse_args()
    if not args.simulate and not args.folder:
        parser.error("give SUPPLEMENT_DIR or --simulate")
    if args.exploratory:
        r.show(exploratory(args.folder))
    else:
        r.show(simulation() if args.simulate else run(args.folder))
