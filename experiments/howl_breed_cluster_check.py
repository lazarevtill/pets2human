"""T-53 self-check by a second route, same data: normal equations, sandwich standard errors and
a separately written breed bootstrap (own generator, seed 99). Shares only the loading and the
score code with experiments/howl_breed_cluster.py.

Run: python -I experiments/howl_breed_cluster_check.py MOESM3_CSV
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import howl_breed_cluster as h  # noqa: E402


def main(path):
    df, _ = h.load(path)
    items = h.pca_items(df)
    z = lambda v: (v - v.mean()) / v.std(ddof=1)  # noqa: E731
    df["rd"], df["ag"] = z(df["root_dist"]), z(df["age"])
    df["fe"] = (df["sex"] == sorted(df["sex"].unique())[1]) * 1.0
    df["nt"] = (df["neuter"] == sorted(df["neuter"].unique())[1]) * 1.0
    df["E1"] = h.reply_score(items, "A")[0]
    df["E2"] = df[["Howl", "Bark-howl", "Moan", "Yelp"]].sum(axis=1)
    d = df.groupby("dog_id").agg(rd=("rd", "first"), ag=("ag", "first"), fe=("fe", "first"), nt=("nt", "first"),
                                 br=("breed_key", "first"), E1=("E1", "mean"), E2=("E2", "mean"))
    X = np.column_stack([np.ones(len(d)), d.rd, d.ag, d.rd * d.ag, d.fe, d.nt, d.fe * d.nt])
    n, k = X.shape
    XtXi = np.linalg.inv(X.T @ X)
    groups = list(d.reset_index().groupby("br").indices.values())
    for out in ("E1", "E2"):
        y = d[out].to_numpy()
        b = XtXi @ X.T @ y
        e = y - X @ b
        hc1 = XtXi @ (X.T * e ** 2) @ X @ XtXi * n / (n - k)
        meat = sum(np.outer(X[g].T @ e[g], X[g].T @ e[g]) for g in groups)
        cr1 = XtXi @ meat @ XtXi * len(groups) / (len(groups) - 1) * (n - 1) / (n - k)
        rng = np.random.default_rng(99)
        boot = []
        for _ in range(5000):
            idx = np.concatenate([groups[i] for i in rng.choice(len(groups), len(groups))])
            boot.append(np.linalg.solve(X[idx].T @ X[idx], X[idx].T @ y[idx])[3])
        lo, hi = np.percentile(boot, [2.5, 97.5])
        print(f"{out}: interaction {b[3]:.4f}; dog HC1 SE {np.sqrt(hc1[3, 3]):.4f}; breed CR1 SE "
              f"{np.sqrt(cr1[3, 3]):.4f} (ratio {np.sqrt(cr1[3, 3] / hc1[3, 3]):.2f}); breed bootstrap {lo:.4f} to {hi:.4f}")
    top3 = np.sort(d.E2.to_numpy())[::-1][:3].sum() / d.E2.sum()
    print(f"dogs with no reply time: {(d.E2 == 0).mean():.3f}; three highest dogs' share of reply time: {top3:.3f}")


if __name__ == "__main__":
    main(sys.argv[1])
