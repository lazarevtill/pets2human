"""T-75 exploratory check, written after the single scoring run; not part of the frozen plan.

    python -I experiments/own_name_selection_explore.py XLSX

Experiment 1's habituated paired t is 3.20, but the paper prints 3.34. A random-intercept model
whose cat variance is estimated at zero reduces to the unpaired (pooled) t. This prints both t
values and the correlation of noun 4 and own-name scores among habituated cats, and counts
how many cats left out had equal noun 1 and noun 4 scores or no response to noun 1.
"""

import argparse
import importlib.util
import math
import statistics
from pathlib import Path

spec = importlib.util.spec_from_file_location("own_name_selection", Path(__file__).with_name("own_name_selection.py"))
o = importlib.util.module_from_spec(spec)
spec.loader.exec_module(o)


def compare(xlsx):
    data, out = o.load(xlsx), {}
    for exp in (1, 3, 4):
        hab = [c["y"] for c in data[exp][0] if c["y"][3] < c["y"][0]]
        a, b, n = [y[3] for y in hab], [y[4] for y in hab], len(hab)
        pooled = (statistics.fmean(b) - statistics.fmean(a)) / math.sqrt(
            (statistics.variance(a) + statistics.variance(b)) / n)
        rest = [c["y"] for c in data[exp][0] if not c["y"][3] < c["y"][0]]
        out[f"exp{exp}"] = {"habituated": n, "paired_t": o.paired_t([y - x for x, y in zip(a, b)])[0],
                            "pooled_t": pooled, "corr_noun4_name": statistics.correlation(a, b),
                            "not_habituated": len(rest), "noun1_equals_noun4": sum(y[3] == y[0] for y in rest),
                            "noun1_zero": sum(y[0] == 0 for y in rest)}
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("xlsx")
    o.show(compare(parser.parse_args().xlsx))
