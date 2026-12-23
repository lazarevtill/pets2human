"""Second route for the T-76 wild-list result, written apart from the main script (self-check, same agent).

    python -m experiments.yamnet_wild_list_check SCRATCH_DIR OUT_JSON

Reads the private per-clip window scores that `experiments.yamnet_wild_list score` saved, redoes the item rule,
the confusion table and kappa with scikit-learn, and redraws the uploader intervals with another seed and more
resamples. It imports nothing from the main script. OUT_JSON gets aggregates only.
"""
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.metrics import cohen_kappa_score, confusion_matrix

CLASSES = ("Meow", "Purr", "Hiss", "Caterwaul")
SEED, DRAWS = 7, 4000


def name(windows, thr=0.1):
    w = np.asarray(windows)[:, :4]
    w = w[w.max(axis=1) > thr]
    return "none" if w.shape[0] == 0 else CLASSES[int(np.argmax(w.mean(axis=0)))]


def interval(groups, stat):
    """95% percentile interval of stat(index array) over uploaders drawn with replacement."""
    keys = sorted(set(groups))
    where = {k: [i for i, g in enumerate(groups) if g == k] for k in keys}
    rng, vals = np.random.default_rng(SEED), []
    for _ in range(DRAWS):
        idx = [i for k in rng.choice(len(keys), len(keys)) for i in where[keys[k]]]
        v = stat(np.array(idx))
        if v == v:
            vals.append(v)
    return [round(float(x), 4) for x in np.percentile(vals, [2.5, 97.5])] if vals else None


def main(scratch, out):
    rows = [r for r in json.loads((Path(scratch) / "scores_private.json").read_text())["items"] if r["cls"]]
    y = np.array([r["cls"] for r in rows])
    p = np.array([name(r["scores"]) for r in rows])
    g = [r["group"] for r in rows]
    labels = list(CLASSES) + ["none"]
    kap = lambda i: cohen_kappa_score(y[i], p[i]) if len(set(y[i]) | set(p[i])) > 1 else np.nan
    res = {"items": len(rows), "uploaders": len(set(g)), "kappa": round(float(cohen_kappa_score(y, p)), 4),
           "kappa_ci95": interval(g, kap), "seed": SEED, "resamples": DRAWS,
           "confusion_rows_label_cols_prediction": dict(zip(CLASSES, confusion_matrix(y, p, labels=labels)[:4].tolist())),
           "column_order": labels, "per_class": {}}
    for c in CLASSES:
        rec = lambda i, c=c: np.mean(p[i][y[i] == c] == c) if (y[i] == c).any() else np.nan
        pre = lambda i, c=c: np.mean(y[i][p[i] == c] == c) if (p[i] == c).any() else np.nan
        whole = np.arange(len(y))
        res["per_class"][c] = {"recall": round(float(rec(whole)), 4), "recall_ci95": interval(g, rec),
                               "precision": None if np.isnan(pre(whole)) else round(float(pre(whole)), 4),
                               "precision_ci95": interval(g, pre)}
    Path(out).write_text(json.dumps(res, indent=1) + "\n")
    return res


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    print(json.dumps(main(*sys.argv[1:]), indent=1))
