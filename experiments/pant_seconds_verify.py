"""Compare the published D01 audit with the independent reconstruction.

python -m experiments.pant_seconds_verify RESULT.json CHECK.json
"""
import json
import sys
from math import isclose
from pathlib import Path


def match(first, second, field):
    if not isclose(first, second, rel_tol=0, abs_tol=5.01e-9):
        raise ValueError(f"recount differs for {field}")


def verify(result, check):
    for name, key in (("explored", "descriptive"), ("primary", "primary")):
        a, b = result[name], check[key]
        for field in ("dates", "dogs"):
            match(a[field], b[field], field)
        for target in "MAFSER":
            x, y = a["targets"][target], b["targets"][target]
            counts, totals = x["confusion"], y["counts"]
            match(x["dogs"], y["dogs"], "eligible dogs")
            match(x["seconds"], totals["n"], "eligible seconds")
            match(sum(counts.values()), totals["n"], "confusion total")
            match(counts["tp"], totals["aligned"], "aligned overlap")
            match(counts["tp"] + counts["fp"], totals["first"], "first count")
            match(counts["tp"] + counts["fn"], totals["reviewed"], "reviewed count")
            match(x["aligned"]["mean"], y["f1"]["aligned"], "aligned F1")
            for mode in "LPDVY":
                c = x["controls"][mode]
                match(c["shared"], totals[mode], "control overlap")
                match(c["f1"], y["f1"][mode], "control F1")
                match(c["gain"]["mean"], y["lift"][mode], "paired difference")
        majority = a["targets"]["M"]
        for metric, code in ((majority["aligned"], "M_f1"), (majority["controls"]["L"]["gain"], "M_lift")):
            match(metric["draws"], b["M_draws"], "draw count")
            for field, other in (("ci95", "ci"), ("omit_date", "deletion")):
                for u, v in zip(metric[field], b[code][other], strict=True):
                    match(u, v, field)
        for field, expected in zip(("aligned", "gain"), b["M_without_largest"], strict=True):
            match(a["omit_longest"][field], expected, "longest dog omitted")
        rows = sorted([r["seconds"], r["tp"] + r["fp"], r["tp"] + r["fn"], r["tp"]] for r in a["M_by_dog"])
        if rows != [r[:4] for r in b["M_rows"]]:
            raise ValueError("recount differs for per-dog counts")
    if result["primary_verdict"] != check["primary"]["M_verdict"]:
        raise ValueError("recount differs for primary verdict")


if __name__ == "__main__":
    verify(*(json.loads(Path(name).read_text()) for name in sys.argv[1:]))
    print("All 30 paired means in each cohort, primary counts, intervals and sensitivity checks agree.")
