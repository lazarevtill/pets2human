"""B01, cats: does the type of cat call played change whether the listening cat approaches?
Frozen plan: research/runs/2026-12-22-ext-cat-call-approach-homes.md.

    python -m experiments.cat_call_approach DATA_AUDITORY_CSV --raw RAW_AUDITORY_CSV     # part B
    python -m experiments.cat_call_approach DATA_AUDITORY_CSV --held-out     # part A, held-out homes
    python -m experiments.cat_call_approach --simulate     # error rates and power on synthetic data

The two CSV files come from DataverseNL doi:10.34894/EYN5Y7 V1 (CC BY-NC-ND 4.0) and stay
outside Git. The CSV reader parses each full row. The loader discards the cat-name field
before analysis. Part B uses only the standard library. Part A fits logistic regressions
using NumPy and scikit-learn (experiments/c01_requirements.txt).
The JSON reports only aggregates and excludes identifiers and names.
"""

import argparse
import csv
import hashlib
import itertools
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

SEED, N_PERM, N_BOOT = 20261222, 10_000, 10_000
WINDOW = 120.0  # seconds; README: "If 120, the cat did not approach"
CALLS = ("hiss", "yowl", "trill", "purr")
POSITIVE = {"trill", "purr"}  # the authors' valence labels; checked against the table
OOS_LIMIT = 60.0  # robustness: drop trials with the cat out of all three videos for 60 s or more
SHA256 = {"data_auditory.csv": "8ca027592968145f02aeac523303cc29511d7606dcddad50d79828218f75aadb",
          "RAW_auditory.csv": "87530350908e13ae5c1e2d3f1bb9264eeef46316fe942b57e62505da3f7c6dfc"}
KEEP = ("Subject", "Household", "Stim_valence", "Stim_category", "Stim_order", "Test_day",
        "Appr_lat", "Time_oos")


def number(text):
    """The table writes decimals with a comma; empty or odd cells become None."""
    try:
        return float(str(text).strip().replace(",", "."))
    except ValueError:
        return None


def read(path):
    """Parse semicolon-delimited rows and return only the analysis columns, excluding Name."""
    with open(path, newline="", encoding="utf-8-sig") as handle:
        return [{k: (row.get(k) or "").strip() for k in KEEP} for row in csv.DictReader(handle, delimiter=";")]


def admit(rows):
    """Eligible trials and the number excluded. approach = first approach before 120 s."""
    trials, excluded = [], 0
    for row in rows:
        lat, order, oos = number(row["Appr_lat"]), number(row["Stim_order"]), number(row["Time_oos"])
        call = row["Stim_category"].lower()
        if (lat is None or not 0 <= lat <= WINDOW or call not in CALLS or order not in (1, 2, 3, 4)
                or not row["Test_day"] or not row["Subject"] or not row["Household"]):
            excluded += 1
            continue
        trials.append({"cat": row["Subject"], "home": row["Household"], "call": call,
                       "valence": row["Stim_valence"].lower(), "order": int(order),
                       "day": row["Test_day"], "y": 1.0 if lat < WINDOW else 0.0, "oos": oos})
    return trials, excluded


def residuals(trials):
    """Approach minus the mean approach of all trials with the same order position and test day."""
    cells = defaultdict(list)
    for t in trials:
        cells[t["order"], t["day"]].append(t["y"])
    return [t["y"] - sum(cells[t["order"], t["day"]]) / len(cells[t["order"], t["day"]]) for t in trials]


def call_stat(r, calls):
    """Sum over call types of (summed residual)^2 / trials: large when call types differ."""
    sums, counts = defaultdict(float), defaultdict(int)
    for value, call in zip(r, calls):
        sums[call] += value
        counts[call] += 1
    return sum(sums[c] ** 2 / counts[c] for c in sums)


def within_cat_test(trials, r, n_perm, rng):
    """Observed call statistic and its p when call labels are shuffled within each cat."""
    calls = [t["call"] for t in trials]
    by_cat = defaultdict(list)
    for i, t in enumerate(trials):
        by_cat[t["cat"]].append(i)
    groups = list(by_cat.values())
    observed = call_stat(r, calls)
    hits = 0
    for _ in range(n_perm):
        shuffled = calls[:]
        for idx in groups:
            labels = [calls[i] for i in idx]
            rng.shuffle(labels)
            for i, label in zip(idx, labels):
                shuffled[i] = label
        hits += call_stat(r, shuffled) >= observed - 1e-12
    return observed, (1 + hits) / (1 + n_perm)


def valence_by_home(trials, r):
    """Per home: mean over its cats of (mean residual on positive calls - on negative calls)."""
    cats = defaultdict(lambda: {"pos": [], "neg": []})
    home_of = {}
    for t, value in zip(trials, r):
        cats[t["cat"]]["pos" if t["call"] in POSITIVE else "neg"].append(value)
        home_of[t["cat"]] = t["home"]
    homes = defaultdict(list)
    for cat, part in cats.items():
        if part["pos"] and part["neg"]:
            homes[home_of[cat]].append(sum(part["pos"]) / len(part["pos"]) - sum(part["neg"]) / len(part["neg"]))
    return [sum(v) / len(v) for _, v in sorted(homes.items())]


def signflip_p(values):
    """Exact two-sided p: share of all sign patterns whose |mean| reaches the observed |mean|."""
    observed = abs(sum(values))
    hits = sum(abs(sum(s * v for s, v in zip(signs, values))) >= observed - 1e-12
               for signs in itertools.product((1, -1), repeat=len(values)))
    return hits / 2 ** len(values)


def percentile_ci(draws):
    draws = sorted(draws)
    return [draws[int(0.025 * (len(draws) - 1))], draws[int(math.ceil(0.975 * (len(draws) - 1)))]]


def home_bootstrap(trials, r, rng, n_boot):
    """Household-bootstrap 95% intervals for each call type's mean residual (approach points)."""
    by_home = defaultdict(list)
    for t, value in zip(trials, r):
        by_home[t["home"]].append((t["call"], value))
    homes = list(by_home.values())
    draws = {c: [] for c in CALLS}
    for _ in range(n_boot):
        pooled = defaultdict(list)
        for home in rng.choices(homes, k=len(homes)):
            for call, value in home:
                pooled[call].append(value)
        for c in CALLS:
            if pooled[c]:
                draws[c].append(sum(pooled[c]) / len(pooled[c]))
    return {c: percentile_ci(d) for c, d in draws.items()}


def rate(trials, key):
    out = defaultdict(lambda: [0, 0])
    for t in trials:
        out[t[key]][0] += int(t["y"])
        out[t[key]][1] += 1
    return {str(k): {"approached": v[0], "trials": v[1]} for k, v in sorted(out.items())}


def test_set(trials, rng, n_perm, adjust=True):
    """Part B1 on one set of trials: call statistic, p and per-call mean residual."""
    if adjust:
        r = residuals(trials)
    else:
        mean = sum(t["y"] for t in trials) / len(trials)
        r = [t["y"] - mean for t in trials]
    stat, p = within_cat_test(trials, r, n_perm, rng)
    per_call = {c: sum(v for t, v in zip(trials, r) if t["call"] == c) / max(1, sum(t["call"] == c for t in trials))
                for c in CALLS}
    return {"trials": len(trials), "cats": len({t["cat"] for t in trials}),
            "homes": len({t["home"] for t in trials}), "statistic": stat, "p": p,
            "mean_residual_by_call": per_call}, r


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out, running = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        out[i] = running
    return out


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def compare(rows, raw_rows):
    """Trials whose home, order, day or approach latency differ between the two tables."""
    def key(row):
        return row["Subject"], row["Stim_category"].lower()
    raw = {key(row): row for row in raw_rows}
    unmatched = differ = 0
    for row in rows:
        other = raw.get(key(row))
        if other is None:
            unmatched += 1
        elif (row["Household"], number(row["Stim_order"]), row["Test_day"], number(row["Appr_lat"])) != \
                (other["Household"], number(other["Stim_order"]), other["Test_day"], number(other["Appr_lat"])):
            differ += 1
    return {"unmatched": unmatched, "differ": differ}


def load(path, raw_path=None):
    """Pinned table only: all rows, eligible trials and the number excluded. Stops on any surprise."""
    for p in [path] + ([raw_path] if raw_path else []):
        if sha256(p) != SHA256[Path(p).name]:
            sys.exit(f"{Path(p).name}: SHA-256 does not match the pinned file")
    rows = read(path)
    trials, excluded = admit(rows)
    if len(trials) < 80:
        sys.exit(f"only {len(trials)} eligible trials; the plan needs 80")
    labels = {(t["call"], t["valence"]) for t in trials}
    if any((t["call"] in POSITIVE) != (t["valence"] == "pos") for t in trials):
        sys.exit(f"valence labels differ from the plan: {sorted(labels)}")
    return rows, trials, excluded


def score(path, raw_path=None):
    rows, trials, excluded = load(path, raw_path)
    rng = random.Random(SEED)
    b1, r = test_set(trials, rng, N_PERM)
    homes = valence_by_home(trials, r)
    b2 = {"homes": len(homes), "mean_pos_minus_neg": sum(homes) / len(homes), "p": signflip_p(homes),
          "ci95": percentile_ci([sum(rng.choices(homes, k=len(homes))) / len(homes) for _ in range(N_BOOT)])}
    b1["p_holm"], b2["p_holm"] = holm([b1["p"], b2["p"]])
    b1["ci95_by_call"] = home_bootstrap(trials, r, rng, N_BOOT)
    unadjusted, _ = test_set(trials, rng, N_PERM, adjust=False)
    visible = [t for t in trials if t["oos"] is not None and t["oos"] < OOS_LIMIT]
    robust, _ = test_set(visible, rng, N_PERM)
    cats_per_home = defaultdict(set)
    for t in trials:
        cats_per_home[t["home"]].add(t["cat"])
    design = defaultdict(lambda: defaultdict(int))
    for t in trials:
        design[t["call"]][f"order {t['order']}, day {t['day']}"] += 1
    out = {
        "input": {"rows": len(rows), "eligible": len(trials), "excluded": excluded,
                  "cats": len({t["cat"] for t in trials}), "homes": len(cats_per_home),
                  "cats_per_home": sorted((len(v) for v in cats_per_home.values()), reverse=True),
                  "cats_with_all_four_calls": sum(
                      {t["call"] for t in trials if t["cat"] == c} == set(CALLS) for c in {t["cat"] for t in trials})},
        "design_call_by_order_and_day": {c: dict(sorted(design[c].items())) for c in CALLS},
        "approach_by_call": rate(trials, "call"), "approach_by_order": rate(trials, "order"),
        "approach_by_day": rate(trials, "day"), "approach_by_valence": rate(trials, "valence"),
        "B1_call_type_within_cat": b1, "B2_valence_homes_as_units": b2,
        "check_unadjusted": unadjusted, f"check_out_of_sight_under_{int(OOS_LIMIT)}s": robust,
        "seed": SEED, "permutations": N_PERM, "bootstrap": N_BOOT,
    }
    if raw_path:
        out["raw_table_agreement"] = compare(rows, read(raw_path))
    return out


# ------------------------------------------------------------------ part A: homes left out of fitting
def one_hot(values, levels):
    import numpy as np
    return (np.asarray(values)[..., None] == np.asarray(levels)).astype(float)


def sklearn_proba(X, y, X_new, **options):
    """The plan's model: scikit-learn LogisticRegression, L2 penalty, C = 1, lbfgs, other defaults."""
    from sklearn.linear_model import LogisticRegression
    return LogisticRegression(C=1.0, solver="lbfgs", **options).fit(X, y).predict_proba(X_new)[:, 1]


def newton_proba(X, y, X_new):
    """Same penalised objective solved for many designs at once; X is (draws, trials, columns)."""
    import numpy as np
    X, X_new = (np.concatenate([np.ones((*a.shape[:-1], 1)), a], axis=-1) for a in (X, X_new))
    penalty = np.eye(X.shape[-1])
    penalty[0, 0] = 0.0  # scikit-learn does not penalise the intercept
    w = np.zeros((len(X), X.shape[-1], 1))
    for _ in range(50):
        p = 1 / (1 + np.exp(-(X @ w)))
        Xt = X.transpose(0, 2, 1)
        step = np.linalg.solve(Xt @ (X * p * (1 - p)) + penalty, Xt @ (p - y[:, None]) + penalty @ w)
        w -= step
        if np.abs(step).max() < 1e-10:
            return (1 / (1 + np.exp(-(X_new @ w))))[..., 0]
    raise RuntimeError("Newton solver did not converge")


def held_out(X, y, homes, proba):
    """Predicted approach for every trial from a model fitted without any trial of its home."""
    import numpy as np
    out = np.empty(X.shape[:-1])
    for home in np.unique(homes):
        held = homes == home
        out[..., held] = proba(X[..., ~held, :], y[~held], X[..., held, :])
    return out


def shuffle_within_cats(calls, cats, n_draws, rng):
    import numpy as np
    draws = np.tile(calls, (n_draws, 1))
    for cat in np.unique(cats):
        idx = np.flatnonzero(cats == cat)
        draws[:, idx] = rng.permuted(draws[:, idx], axis=1)
    return draws


def household_ci(gain, homes, rng, n_boot):
    """95% interval of the mean per-trial gain when whole homes are redrawn; predictions stay fixed."""
    import numpy as np
    _, index = np.unique(homes, return_inverse=True)
    sums, counts = np.bincount(index, gain), np.bincount(index)
    pick = rng.integers(len(sums), size=(n_boot, len(sums)))
    return percentile_ci((sums[pick].sum(1) / counts[pick].sum(1)).tolist())


def log_loss(p, y):
    import numpy as np
    return -np.log(np.where(y == 1, p, 1 - p))


LOSSES = {"log_loss": log_loss, "brier": lambda p, y: (p - y) ** 2}


def verdict(ci, p):
    return "supported within scope" if ci[0] > 0 and p < 0.05 else "not supported"


def score_held_out(trials, n_perm=N_PERM, n_boot=N_BOOT, chunk=500):
    """Part A: does call type improve held-out prediction beyond order and test day?"""
    import numpy as np
    y, homes, cats, calls, days, orders = (
        np.array([t[k] for t in trials]) for k in ("y", "home", "cat", "call", "day", "order"))
    context = np.hstack([one_hot(orders, (1, 2, 3, 4)), one_hot(days, np.unique(days))])
    code = {"call": lambda c: one_hot(c, CALLS),
            "valence": lambda c: one_hot(np.isin(c, sorted(POSITIVE)), (False, True))}

    def full(labels, model):
        extra = code[model](labels)
        return np.concatenate([np.broadcast_to(context, (*extra.shape[:-1], context.shape[-1])), extra], axis=-1)

    base = held_out(context, y, homes, sklearn_proba)
    base_newton = held_out(context[None], y, homes, newton_proba)[0]
    draws = shuffle_within_cats(calls, cats, n_perm, np.random.default_rng(SEED))
    fitted, gap = {}, float(np.abs(base - base_newton).max())
    for model in code:
        scored = held_out(full(calls, model), y, homes, sklearn_proba)
        same = held_out(full(calls[None], model), y, homes, newton_proba)[0]
        gap = max(gap, float(np.abs(scored - same).max()))
        shuffled = np.concatenate([held_out(full(draws[i:i + chunk], model), y, homes, newton_proba)
                                   for i in range(0, n_perm, chunk)])
        fitted[model] = scored, same, shuffled

    def compare_models(model, loss):
        cost, (scored, same, shuffled) = LOSSES[loss], fitted[model]
        gain = cost(base, y) - cost(scored, y)
        null = cost(base_newton, y).mean() - cost(shuffled, y).mean(axis=1)
        # the smaller of the two solvers' values, so solver error can only raise p
        observed = min(gain.mean(), (cost(base_newton, y) - cost(same, y)).mean())
        p = (1 + int((null >= observed - 1e-12).sum())) / (1 + n_perm)
        ci = household_ci(gain, homes, np.random.default_rng(SEED), n_boot)
        return {"baseline": float(cost(base, y).mean()), "with_" + model: float(cost(scored, y).mean()),
                "gain": float(gain.mean()), "ci95": ci, "p": p,
                "shuffled_gain_mean": float(null.mean()), "shuffled_gain_95": percentile_ci(null.tolist())}

    primary = compare_models("call", "log_loss")
    return {"input": {"trials": len(trials), "approached": int(y.sum()), "cats": len(np.unique(cats)),
                      "homes_left_out_one_at_a_time": len(np.unique(homes))},
            "primary_call_type_log_loss": primary, "verdict": verdict(primary["ci95"], primary["p"]),
            "secondary_valence_log_loss": compare_models("valence", "log_loss"),
            "secondary_call_type_brier": compare_models("call", "brier"),
            "largest_probability_gap_between_solvers": gap,
            "seed": SEED, "permutations": n_perm, "bootstrap": n_boot}


# ------------------------------------------------------------------ synthetic checks
HOMES = [2] * 11 + [1] * 2  # 24 cats in 13 homes; the real split is printed by score()


def synthetic(rng, base=0.0, effect=None, cat_sd=1.0, home_sd=0.5, order_slope=-0.3):
    """One synthetic study: each cat hears each call once, in a random order, on one day."""
    effect = effect or {}
    trials = []
    for h, n_cats in enumerate(HOMES):
        home_u = rng.gauss(0, home_sd)
        for k in range(n_cats):
            cat_u = rng.gauss(0, cat_sd)
            for order, call in enumerate(rng.sample(CALLS, 4), start=1):
                logit = base + home_u + cat_u + order_slope * (order - 2.5) + effect.get(call, 0.0)
                y = 1.0 if rng.random() < 1 / (1 + math.exp(-logit)) else 0.0
                trials.append({"cat": f"{h}-{k}", "home": h, "call": call,
                               "valence": "pos" if call in POSITIVE else "neg",
                               "order": order, "day": "1", "y": y, "oos": 0.0})
    return trials


SCENARIOS = {
    "no effect, about half approach": (0.0, {}),
    "no effect, about a quarter approach": (-1.4, {}),
    "hiss odds x0.25, about half approach": (0.2, {"hiss": math.log(0.25)}),
    "hiss odds x0.25, about a quarter approach": (-1.2, {"hiss": math.log(0.25)}),
    "negative calls odds x0.4 against positive": (0.0, {"hiss": -0.46, "yowl": -0.46, "trill": 0.46, "purr": 0.46}),
}


def simulate_one(name, n_sets=1000, n_perm=500):
    base, effect = SCENARIOS[name]
    rng = random.Random(f"{SEED}-{name}")
    b1_hits = b2_hits = b1_holm = b2_holm = 0
    rates = []
    for _ in range(n_sets):
        trials = synthetic(rng, base, effect)
        rates.append(sum(t["y"] for t in trials) / len(trials))
        r = residuals(trials)
        _, p1 = within_cat_test(trials, r, n_perm, rng)
        p2 = signflip_p(valence_by_home(trials, r))
        h1, h2 = holm([p1, p2])
        b1_hits += p1 <= 0.05
        b2_hits += p2 <= 0.05
        b1_holm += h1 <= 0.05
        b2_holm += h2 <= 0.05
    return {"scenario": name, "data_sets": n_sets, "mean_approach_rate": round(sum(rates) / n_sets, 3),
            "B1_p_le_0.05": b1_hits / n_sets, "B1_holm_le_0.05": b1_holm / n_sets,
            "B2_p_le_0.05": b2_hits / n_sets, "B2_holm_le_0.05": b2_holm / n_sets}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv", nargs="?", help="data_auditory.csv from the processed-data archive")
    parser.add_argument("--raw", help="RAW_auditory.csv from the raw-data archive, for the agreement check")
    parser.add_argument("--held-out", action="store_true", help="score part A instead of part B")
    parser.add_argument("--simulate", action="store_true")
    args = parser.parse_args(argv)
    if args.simulate:
        from multiprocessing import Pool
        with Pool(2) as pool:
            print(json.dumps(pool.map(simulate_one, SCENARIOS), indent=1))
    elif args.csv and args.held_out:
        print(json.dumps(score_held_out(load(args.csv, args.raw)[1]), indent=1))
    elif args.csv:
        print(json.dumps(score(args.csv, args.raw), indent=1))
    else:
        parser.error("give the CSV path or --simulate")


if __name__ == "__main__":
    main()
