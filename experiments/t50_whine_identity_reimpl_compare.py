"""Exploratory, written after the blind output was committed (9928f73). Compares the blind
reimplementation with #50's loader and normalization (which #82 imports), and recounts input facts.
Needs #50's pinned packages (experiments/puppy_whine_identity_requirements.txt) for openpyxl.

    python -I experiments/t50_whine_identity_reimpl_compare.py DATABASE_XLSX OUT.json

Output is aggregate: counts and maximum differences only.
"""

import json
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import puppy_whine_identity as t50  # noqa: E402
from experiments import t50_whine_identity_reimpl as new  # noqa: E402

np = new.np
RUNS = Path(__file__).resolve().parents[1] / "research" / "runs"
COLUMNS = ["identity", "mother_name", "day", "condition"] + new.FEATURES
# #82's counts (research/runs/2026-12-23-t50-whine-room-split.json on its branch, head c3c2dd3)
PAIRS_82 = {"CONTROL-HARNESS": 595, "CONTROL-PHEROMONE": 595, "CONTROL-BOTH": 561,
            "HARNESS-PHEROMONE": 595, "HARNESS-BOTH": 561, "PHEROMONE-BOTH": 561}
GAPS_82 = {"CONTROL-HARNESS": [18, 11, 6], "CONTROL-PHEROMONE": [19, 10, 6], "CONTROL-BOTH": [12, 14, 8],
           "HARNESS-PHEROMONE": [15, 14, 6], "HARNESS-BOTH": [20, 10, 4], "PHEROMONE-BOTH": [20, 10, 4]}


def same(a, b):
    na, nb = new.number(a), new.number(b)
    if na is not None or nb is not None:
        return na == nb
    return (a in (None, "")) == (b in (None, "")) and (a in (None, "") or str(a).strip() == str(b).strip())


def main(path, out_path):
    import openpyxl
    head_new, rows_new = new.read_xlsx(path)
    sheet = openpyxl.load_workbook(path, read_only=True, data_only=True).worksheets[0]
    head_old, *body = sheet.iter_rows(values_only=True)
    rows_old = [r for r in body if any(v is not None for v in r)]
    cells = mismatched = 0
    for c in COLUMNS:
        i, j = head_new.index(c), list(head_old).index(c)
        for a, b in zip(rows_new, rows_old):
            cells += 1
            mismatched += not same(a[i], b[j])

    # eligibility under each rule, by row position
    col = {h: k for k, h in enumerate(head_new)}
    need = new.FEATURES
    elig_new = [k for k, r in enumerate(rows_new) if (new.number(r[col["nbr_wh"]]) or 0) > 0
                and all(new.number(r[col[f]]) is not None for f in need)]
    hj = list(head_old)
    elig_old = [k for k, r in enumerate(rows_old) if r[hj.index("nbr_wh")]
                and all(r[hj.index(f)] is not None for f in need)]
    dropped = [k for k in range(len(rows_new)) if k not in elig_new]
    present_on_dropped = {f: sum(new.number(rows_new[k][col[f]]) is not None for k in dropped) for f in need}

    # normalization: #50's by_cell, additive and after_behaviour against this run's arrays
    d = t50.load(path)
    recs = new.load(path)
    n, litter, conds = new.structure(recs)
    elig = [r for r in recs if (r["x"]["nbr_wh"] or 0) > 0 and all(r["x"][f] is not None for f in need)]
    day = np.array([r["day"] + 1 for r in elig])
    cond = np.array([r["cond"] for r in elig])
    cell = (day - 1) * 4 + np.array([r["ci"] for r in elig])
    arm = lambda fs: np.column_stack([[r["x"][f] for r in elig] for f in fs])
    old_rows = np.column_stack([d["acoustic"], d["behaviour"], d["intensity"]])
    raw_new = arm(new.ACOUSTIC + new.BEHAVIOUR + new.INTENSITY)
    same_order = bool(np.array_equal(old_rows, raw_new) and np.array_equal(d["day"], day))
    za, zb = new.normalize(arm(new.ACOUSTIC), cell), new.normalize(arm(new.BEHAVIOUR), cell)
    c2 = new.residualize(za, np.column_stack([np.ones(len(elig)), zb]))
    D = np.column_stack([np.ones(len(elig))] + [(day == k).astype(float) for k in (2, 3, 4)]
                        + [(cond == c).astype(float) for c in conds[1:]])
    diffs = {
        "acoustic": t50.by_cell(d["acoustic"], d["day"], d["condition"]) - za,
        "behaviour": t50.by_cell(d["behaviour"], d["day"], d["condition"]) - zb,
        "with_intensity": t50.by_cell(np.column_stack([d["acoustic"], d["intensity"]]), d["day"], d["condition"])
        - new.normalize(arm(new.ACOUSTIC + new.INTENSITY), cell),
        "after_behaviour": t50.after_behaviour(t50.by_cell(d["acoustic"], d["day"], d["condition"]),
                                               t50.by_cell(d["behaviour"], d["day"], d["condition"]))
        - c2 / c2.std(0),
        "additive": t50.additive(d["acoustic"], d["day"], d["condition"])
        - new.normalize(new.residualize(arm(new.ACOUSTIC), D), np.zeros(len(elig), int)),
    }

    # copies (a leakage check): identical acoustic vectors, and equal single values within a puppy
    A = arm(new.ACOUSTIC)
    pid = np.array([r["pid"] for r in elig])
    identical_vectors = sum(np.array_equal(A[a], A[b]) for a, b in combinations(range(len(A)), 2))
    within_equal = {f: int(sum(A[a, k] == A[b, k] for a, b in combinations(range(len(A)), 2) if pid[a] == pid[b]))
                    for k, f in enumerate(new.ACOUSTIC)}
    between_equal = {f: int(sum(A[a, k] == A[b, k] for a, b in combinations(range(len(A)), 2) if pid[a] != pid[b]))
                     for k, f in enumerate(new.ACOUSTIC)}

    # #82's inputs from this loader: puppies with both eligible rows of a condition pair, and their day gaps
    rows_of = {}
    for r in elig:
        rows_of.setdefault(r["pid"], {})[r["cond"]] = r["day"]
    order = ["CONTROL", "HARNESS", "PHEROMONE", "BOTH"]
    pairs, gaps = {}, {}
    for x, y in combinations(order, 2):
        both = [p for p, c in rows_of.items() if x in c and y in c]
        g = [abs(rows_of[p][x] - rows_of[p][y]) for p in both]
        pairs[f"{x}-{y}"] = len(both) * (len(both) - 1) // 2
        gaps[f"{x}-{y}"] = [g.count(k) for k in (1, 2, 3)]

    # V1 (pooled SD) was the one edge reading that moved the score: its interval, p and variance shares
    cen = arm(new.ACOUSTIC).copy()
    for k in np.unique(cell):
        cen[cell == k] -= cen[cell == k].mean(0)
    X1 = new.cube(new.normalize(arm(new.ACOUSTIC), cell, pooled=True), pid, day - 1, n)
    S1, N1, _ = new.pair_tables(X1)
    a1 = new.accuracy(S1, N1)
    rng = np.random.default_rng(new.NULL_SEED)
    groups = [(np.arange(n), k) for k in range(new.DAYS)]
    ge = sum(new.accuracy(*new.pair_tables(new.relabel(X1, groups, new.draw_perms(X1, groups, rng)))[:2]) >= a1
             for _ in range(new.DRAWS))
    brng = np.random.default_rng(new.BOOT_SEED)
    m = np.array([np.bincount(brng.integers(0, n, n), minlength=n) for _ in range(new.BOOTS)], float)
    v1 = dict(acc=a1, ci95=new.interval(new.boot_stat(m, S1, N1)), p=(1 + int(ge)) / (new.DRAWS + 1),
              share_of_pooled_variance=dict(zip(new.ACOUSTIC, ((cen ** 2).sum(0) / (cen ** 2).sum()).round(4).tolist())))

    # every planned number against #50's JSON
    old = json.loads((RUNS / "2026-12-22-ext-puppy-whine-identity.json").read_text())
    mine = json.loads((RUNS / "2026-12-23-t50-whine-identity-reimpl.json").read_text())
    arms = {"primary": ("primary_acoustic", "primary"), "C1": ("C1_behaviour", "C1_behaviour"),
            "C2": ("C2_acoustic_after_behaviour", "C2_after_behaviour"),
            "R1": ("R1_with_intensity", "R1_with_intensity"), "R2": ("R2_additive_removal", "R2_additive_removal")}
    table = {}
    for k, (o, m) in arms.items():
        table[k] = dict(t50=old["arms"][o]["pairwise_accuracy"], new=round(mine[m]["acc"], 4),
                        t50_ci=old["arms"][o]["ci95"], new_ci=[round(v, 4) for v in mine[m]["ci95"]],
                        comparisons_equal=old["arms"][o]["comparisons"] == mine[m]["comparisons"])
    for k, o, m in (("S2", "S2_within_litter", "S2_within_litter"), ("S3", "S3_between_litter", "S3_between_litter")):
        table[k] = dict(t50=old[o]["pairwise_accuracy"], new=round(mine[m]["acc"], 4), t50_ci=old[o]["ci95"],
                        new_ci=[round(v, 4) for v in mine[m]["ci95"]],
                        comparisons_equal=old[o]["comparisons"] == mine[m]["comparisons"])
    table["S1_top1"] = dict(t50=old["arms"]["primary_acoustic"]["top1"], new=round(mine["S1_top1"]["rate"], 4))
    table["C1_difference"] = dict(t50=old["C1_acoustic_minus_behaviour"]["difference"],
                                  new=round(mine["C1_behaviour"]["acoustic_minus_behaviour"], 4),
                                  t50_ci=old["C1_acoustic_minus_behaviour"]["ci95"],
                                  new_ci=[round(v, 4) for v in mine["C1_behaviour"]["difference_ci95"]])
    table["per_fold"] = dict(t50=list(old["per_fold_primary"].values()),
                             new=[round(v, 4) for v in mine["primary"]["per_fold"]])
    for v in table.values():
        if isinstance(v["t50"], float):
            v["abs_diff"] = round(abs(v["t50"] - v["new"]), 4)
        if "t50_ci" in v:
            v["max_ci_bound_diff"] = round(max(abs(a - b) for a, b in zip(v["t50_ci"], v["new_ci"])), 4)

    out = {
        "cells_compared": cells, "cells_mismatched": int(mismatched),
        "rows": [len(rows_new), len(rows_old)],
        "eligible_new_rule": len(elig_new), "eligible_t50_rule": len(elig_old),
        "eligible_sets_equal": elig_new == elig_old,
        "features_present_on_dropped_row": present_on_dropped,
        "eligible_rows_same_values_and_order": same_order,
        "normalized_max_abs_diff": {k: float(np.abs(v).max()) for k, v in diffs.items()},
        "identical_acoustic_vectors": int(identical_vectors),
        "equal_values_within_puppy": within_equal, "equal_values_between_puppies": between_equal,
        "pr82_condition_pair_comparisons": pairs, "pr82_pairs_match": pairs == PAIRS_82,
        "pr82_puppies_by_day_gap": gaps, "pr82_gaps_match": gaps == GAPS_82,
        "V1_pooled_sd_exploratory": v1,
        "against_t50_json": table,
    }
    Path(out_path).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("cells_mismatched", "eligible_sets_equal", "normalized_max_abs_diff",
                                          "pr82_pairs_match", "pr82_gaps_match")}))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
