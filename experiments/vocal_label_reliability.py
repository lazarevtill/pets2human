"""Do two observers agree less on dog and cat calls than on other behaviour in the same study? (S427)

    python -m experiments.vocal_label_reliability score TABLE.json     # once, after both extractions are merged

TABLE.json is a list of {"doi", "species", "codes": [{"name", "kind", "statistic", "value"}]}. `kind` is "vocal" for a
code made only of calls, "other" for a behaviour without calls and "mixed" for the rest, which is not used.
Standard library only.
"""
import json
import random
import statistics
import sys

SEED, DRAWS, OTHERS = 20261224, 10000, 3


def gap(study, only=None):
    """Chance that a vocal code has the higher agreement than another code of the same study and statistic (ties count
    half), minus 1/2. None with fewer than OTHERS other codes to compare with. `only`: one statistic."""
    parts = []
    for s in sorted({c["statistic"] for c in study["codes"]} if only is None else {only}):
        vocal, other = ([c["value"] for c in study["codes"] if c["statistic"] == s and c["kind"] == k]
                        for k in ("vocal", "other"))
        if vocal and len(other) >= OTHERS:
            parts.append(sum((v > o) + 0.5 * (v == o) for v in vocal for o in other) / (len(vocal) * len(other)) - 0.5)
    return statistics.fmean(parts) if parts else None


def summary(x):
    rng, n, mean = random.Random(SEED), len(x), statistics.fmean(x)
    boot = sorted(statistics.fmean(rng.choices(x, k=n)) for _ in range(DRAWS))
    flips = sum(abs(sum(v if rng.random() < 0.5 else -v for v in x)) / n >= abs(mean) - 1e-12 for _ in range(DRAWS))
    return {"studies": n, "mean": mean, "ci": [boot[int(0.025 * DRAWS)], boot[int(0.975 * DRAWS) - 1]],
            "above_zero": sum(v > 1e-9 for v in x), "below_zero": sum(v < -1e-9 for v in x),
            "p": (1 + flips) / (1 + DRAWS)}


def verdict(s):
    lo, hi = s["ci"]
    if s["studies"] < 10:
        return "too few studies"
    return "calls agree less" if hi < 0 else "calls agree more" if lo > 0 else "inconclusive"


def levels(studies, kind, statistic):
    """The study's median agreement for this kind of code, then quartiles over studies."""
    x = [statistics.median(v) for s in studies
         if (v := [c["value"] for c in s["codes"] if c["kind"] == kind and c["statistic"] == statistic])]
    return {"studies": len(x), "median": statistics.median(x) if x else None,
            "quartiles": statistics.quantiles(x, n=4)[::2] if len(x) > 3 else None}


def score(studies):
    pairs = [(s, g) for s in studies if (g := gap(s)) is not None]
    out = {"primary": summary([g for _, g in pairs])}
    out["verdict"] = verdict(out["primary"])
    for species in ("dog", "cat"):
        x = [g for s, g in pairs if s["species"] == species]
        out[f"only_{species}"] = summary(x) if len(x) > 4 else {"studies": len(x)}
    for stat in ("kappa", "icc", "correlation", "percent"):
        x = [g for s in studies if (g := gap(s, stat)) is not None]
        out[f"only_{stat}"] = summary(x) if len(x) > 4 else {"studies": len(x)}
    out["levels"] = {stat: {k: levels(studies, k, stat) for k in ("vocal", "other")}
                     for stat in ("kappa", "icc", "correlation", "percent")}
    return out


if __name__ == "__main__":
    print(json.dumps(score(json.load(open(sys.argv[2], encoding="utf-8"))), indent=1))
