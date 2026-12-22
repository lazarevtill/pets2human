"""B01 · within the same dogs, do dog grunts draw more reactions than human calls, against the
noise just before? Frozen plan: research/runs/2026-12-22-ext-s51-grunt-vs-human.md

    python -m experiments.s51_grunt_vs_human SUPPLEMENT_DIR

SUPPLEMENT_DIR holds supplementary files 2 (XLSX) and 3 (R script) of 10.1007/s10071-026-02074-0,
kept outside Git. Standard library only. The name column is dropped when the sheet is read, and the
printed JSON is aggregate only.
"""

import argparse
import hashlib
import json
import random
import re
import statistics
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

SEED, DRAWS = 20261222, 10_000
SHA256 = {"MOESM2_ESM.xlsx": "783c6be48d055cb6b0460e8ee68ed581cc9c0f34c8a4d3cf132f48508bbf7604",
          "MOESM3_ESM.txt": "15dba0f3fa60eb048ab8a358819084ecc195720eccaf860f7d2fd4fb2a00ab87"}
TYPES = ("dog", "hum", "chimp", "music")
CODERS = ("aggr", "reaction", "reaction_F", "reaction_Sz")  # agreed, then coders 1, 2, 3
EXPECTED = {"dog": 108, "hum": 108, "chimp": 108, "music": 107}  # eligible trials, frozen plan
DOGS = 36
CODE = {"0": 0, "1": 1}
_M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
_P = "{http://schemas.openxmlformats.org/package/2006/relationships}"


def read_sheet(path, sheet, drop=("Dog name",)):
    """Rows of one worksheet as dicts keyed by the header row; `drop` columns are never kept."""
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            shared = ["".join(t.text or "" for t in si.iter(_M + "t"))
                      for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(_M + "si")]
        rels = {r.get("Id"): r.get("Target")
                for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels")).iter(_P + "Relationship")}
        target = next((rels[s.get(_R + "id")] for s in ET.fromstring(z.read("xl/workbook.xml")).iter(_M + "sheet")
                       if s.get("name") == sheet), None)
        if target is None:
            raise ValueError(f"no sheet {sheet!r}")
        target = target.lstrip("/")
        grid = []
        for row in ET.fromstring(z.read(target if target.startswith("xl/") else "xl/" + target)).iter(_M + "row"):
            cells = {}
            for c in row.iter(_M + "c"):
                letters = re.match(r"[A-Z]+", c.get("r")).group()
                col = sum(26 ** i * (ord(ch) - 64) for i, ch in enumerate(reversed(letters))) - 1
                v, kind = c.find(_M + "v"), c.get("t")
                if kind == "inlineStr":
                    cells[col] = "".join(t.text or "" for t in c.iter(_M + "t"))
                elif v is not None:
                    cells[col] = shared[int(v.text)] if kind == "s" else v.text
            grid.append(cells)
    header = grid[0]
    keep = {i: name for i, name in header.items() if name not in drop}
    return [{name: (cells.get(i) or None) for i, name in keep.items()} for cells in grid[1:]]


def trials(rows):
    """Each test sound with the h2 noise just before it, blocks 1-3, both with an agreed code."""
    rows = [r for r in rows if r.get("ID")]
    out = []
    for before, test in zip(rows, rows[1:]):
        if test["hab2"] != "TestSound" or "4" in (before["block"], test["block"]):
            continue
        if (before["ID"], before["hab2"], before["species"]) != (test["ID"], "h2", test["species"]):
            continue
        if int(before["sound_order"]) != int(test["sound_order"]) - 1:
            continue
        if before["aggr"] not in CODE or test["aggr"] not in CODE:
            continue
        if any(before[c] not in CODE or test[c] not in CODE for c in CODERS):
            raise ValueError("a coder's mark is missing on an eligible trial")
        out.append({"dog": test["ID"], "type": test["species"], "block": test["block"],
                    **{c: (CODE[before[c]], CODE[test[c]]) for c in CODERS}})
    return out


def require_counts(found):
    counts = Counter(t["type"] for t in found)
    dogs = {k: len({t["dog"] for t in found if t["type"] == k}) for k in TYPES}
    if dict(counts) != EXPECTED or set(dogs.values()) != {DOGS}:
        raise ValueError(f"eligible trials {dict(counts)} or dogs {dogs} differ from the frozen plan")


def load(folder):
    paths = {}
    for suffix, digest in SHA256.items():
        path = next(Path(folder).glob("*" + suffix), None)
        if path is None or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"{suffix} is missing or not the pinned file")
        paths[suffix] = path
    if "filter(block != 4)" not in paths["MOESM3_ESM.txt"].read_text(encoding="utf-8"):
        raise ValueError("the authors' script no longer drops block 4")
    found = trials(read_sheet(paths["MOESM2_ESM.xlsx"], "GoodData_corr"))
    require_counts(found)
    return found


def shares(found, coder="aggr", kind="joint", block=None):
    """Per dog and type, the share of eligible trials with the outcome.
    joint: reaction to the test sound and none to the noise (primary).
    conditional: reaction to the test sound, among trials with no reaction to the noise.
    noise: reaction to the noise (baseline check)."""
    per = {}
    for t in found:
        noise, test = t[coder]
        if (block and t["block"] != block) or (kind == "conditional" and noise):
            continue
        value = {"joint": int(test == 1 and noise == 0), "conditional": test, "noise": noise}[kind]
        per.setdefault(t["dog"], {}).setdefault(t["type"], []).append(value)
    return {d: {k: sum(v) / len(v) for k, v in types.items()} for d, types in per.items()}


def differences(per_dog, first, others):
    """first minus the mean of others, for dogs that have every type involved."""
    return [s[first] - sum(s[o] for o in others) / len(others)
            for s in per_dog.values() if all(k in s for k in (first, *others))]


def paired(diffs, draws=DRAWS, seed=SEED):
    """Mean difference over dogs, two-sided sign-flip p and percentile dog-bootstrap 95% interval."""
    n, mean = len(diffs), statistics.fmean(diffs)
    rng = random.Random(seed)
    boot = sorted(statistics.fmean(rng.choices(diffs, k=n)) for _ in range(draws))
    rng = random.Random(seed)
    extreme = sum(abs(sum(x if rng.random() < 0.5 else -x for x in diffs)) / n >= abs(mean) - 1e-12
                  for _ in range(draws))
    return {"dogs": n, "D": mean, "ci95": [boot[round(0.025 * (draws - 1))], boot[round(0.975 * (draws - 1))]],
            "p_two_sided": (1 + extreme) / (draws + 1)}


def holm(ps):
    order, adjusted, running = sorted(range(len(ps)), key=ps.__getitem__), [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        adjusted[i] = running
    return adjusted


def verdict(result):
    lo, hi = result["ci95"]
    if result["p_two_sided"] <= 0.05 and lo > 0:
        return "supported within scope, for these recordings"
    if result["p_two_sided"] <= 0.05 and hi < 0:
        return "contradicted"
    return "inconclusive, falsifier met"


def control_reading(primary_verdict, control):
    lo, hi = control["ci95"]
    if lo > 0 or hi < 0:
        return "control interval excludes 0: dogs also separate two non-dog vocalizations; not specific to conspecific calls"
    if primary_verdict.startswith("supported"):
        return "control interval contains 0: the period-or-team rival is weakened, for overall reactivity only"
    return "control interval contains 0"


def analyse(found):
    agreed = shares(found)
    primary = paired(differences(agreed, "dog", ("hum",)))
    control = paired(differences(agreed, "chimp", ("hum",)))
    secondary = {
        "1_dog_minus_mean_of_human_and_chimp": paired(differences(agreed, "dog", ("hum", "chimp"))),
        "2_dog_minus_violin": paired(differences(agreed, "dog", ("music",))),
        "3_block_1_only": paired(differences(shares(found, block="1"), "dog", ("hum",))),
        **{f"{4 + i}_coder_{i + 1}_alone": paired(differences(shares(found, coder=c), "dog", ("hum",)))
           for i, c in enumerate(CODERS[1:])},
        "7_conditional_on_no_noise_reaction": paired(differences(shares(found, kind="conditional"), "dog", ("hum",))),
    }
    for result, p in zip(secondary.values(), holm([r["p_two_sided"] for r in secondary.values()])):
        result["p_holm"] = p
    diffs = differences(agreed, "dog", ("hum",))
    leave_one_out = [statistics.fmean(diffs[:i] + diffs[i + 1:]) for i in range(len(diffs))]
    labels = {(0, 0): "no_no", (0, 1): "no_yes", (1, 0): "yes_no", (1, 1): "yes_yes"}  # noise, test
    found_verdict = verdict(primary)
    return {
        "source": "S51, supplementary files 2 and 3 of 10.1007/s10071-026-02074-0, CC BY 4.0",
        "eligible_trials": dict(Counter(t["type"] for t in found)),
        "dogs_with_codes": len({t["dog"] for t in found}),
        "trials_by_noise_then_test_reaction": {k: {labels[key]: n for key, n in sorted(Counter(
            t["aggr"] for t in found if t["type"] == k).items())} for k in TYPES},
        "mean_joint_share_per_type": {k: statistics.fmean(s[k] for s in agreed.values() if k in s) for k in TYPES},
        "primary_dog_minus_human": primary,
        "verdict": found_verdict,
        "control_chimp_minus_human": control,
        "control_reading": control_reading(found_verdict, control),
        "secondary_holm_family": secondary,
        "baseline_noise_reaction_dog_minus_human": paired(differences(shares(found, kind="noise"), "dog", ("hum",))),
        "leave_one_dog_out_D_range": [min(leave_one_out), max(leave_one_out)],
        "per_dog_primary_differences": {f"{v:+.3f}": n for v, n in sorted(Counter(round(d, 3) for d in diffs).items())},
        "seed": SEED, "draws": DRAWS,
    }


def rounded(x):
    if isinstance(x, float):
        return round(x, 4)
    if isinstance(x, dict):
        return {k: rounded(v) for k, v in x.items()}
    if isinstance(x, list):
        return [rounded(v) for v in x]
    return x


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("supplement_dir")
    print(json.dumps(rounded(analyse(load(parser.parse_args(argv).supplement_dir))), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
