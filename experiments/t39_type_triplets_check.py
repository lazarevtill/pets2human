"""Self-check for experiments/t39_type_triplets.py, by the same agent, from the plan text: the
primary point values (V, B, D on duration-matched long triplets) recomputed with a plain loop over
anchors and pair dogs, scipy's z-score and numpy norms, plus a 2,000-draw date bootstrap of V and
V - B with another seed (7) that resamples triplet weights directly. Aggregate output only.

    python -I experiments/t39_type_triplets_check.py DATA_DIR
"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments import s02_sound_type_background as t39  # noqa: E402

np = t39.np


def main(folder):
    from scipy.stats import zscore
    sessions = t39.load(folder)
    with Pool(2) as pool:
        measured = pool.map(t39.features, [(folder / "03", s["member"], s["events"]) for s in sessions], 1)
    ev = [(e[0], s["dog"], s["date"], e[2], m) for s, ms in zip(sessions, measured)
          for e, m in zip(s["events"], ms) if m is not None]
    y = np.array([e[0] for e in ev])
    dog = np.array([e[1] for e in ev])
    date = np.array([e[2] for e in ev])
    length = np.array([e[3] for e in ev])
    feats = {"V": zscore(np.array([e[4][0] for e in ev]), ddof=0),
             "B": zscore(np.array([e[4][1] for e in ev]), ddof=0)}
    for f in feats.values():
        f[np.isnan(f)] = 0  # a constant column
    loglen = np.log(length)
    long_ = ~(length < 0.3)
    dates = sorted(set(date))
    di = {d: i for i, d in enumerate(dates)}
    rows = []  # (type pair, anchor date, pair date, V score, B score, D score)
    for a_type in range(4):
        for b_type in range(4):
            if a_type == b_type:
                continue
            for j in sorted(set(dog[long_])):
                ps = [k for k in np.flatnonzero(long_ & (dog == j) & (y == a_type))]
                ns = [k for k in np.flatnonzero(long_ & (dog == j) & (y == b_type))]
                pairs = [(p, n) for p in ps for n in ns if abs(loglen[p] - loglen[n]) <= 0.1]
                if not pairs:
                    continue
                P, N = np.array(pairs).T
                for a in np.flatnonzero(long_ & (y == a_type) & (dog != j)):
                    s = {}
                    for arm, f in feats.items():
                        dp = np.linalg.norm(f[P] - f[a], axis=1)
                        dn = np.linalg.norm(f[N] - f[a], axis=1)
                        s[arm] = np.where(dp < dn, 1.0, np.where(dp == dn, 0.5, 0.0))
                    dp, dn = np.abs(loglen[P] - loglen[a]), np.abs(loglen[N] - loglen[a])
                    s["D"] = np.where(dp < dn, 1.0, np.where(dp == dn, 0.5, 0.0))
                    rows.append((a_type * 4 + b_type, di[date[a]], di[date[dog == j][0]], len(P),
                                 s["V"].sum(), s["B"].sum(), s["D"].sum()))
    r = np.array(rows, float)
    pair, ad, pd, cnt = r[:, 0].astype(int), r[:, 1].astype(int), r[:, 2].astype(int), r[:, 3]

    def balanced(col, w):
        num = np.bincount(pair, weights=w * r[:, col], minlength=16)
        den = np.bincount(pair, weights=w * cnt, minlength=16)
        return float(np.mean(num[den > 0] / den[den > 0]))

    ones = np.ones(len(r))
    out = {"triplets": int(cnt.sum()),
           "point": {arm: round(balanced(c, ones), 4) for arm, c in (("V", 4), ("B", 5), ("D", 6))}}
    rng = np.random.default_rng(7)
    v, vb = [], []
    for _ in range(2000):
        m = np.bincount(rng.integers(0, len(dates), len(dates)), minlength=len(dates))
        w = m[ad] * m[pd]
        v.append(balanced(4, w))
        vb.append(v[-1] - balanced(5, w))
    out["seed7_V_ci95"] = [round(float(x), 4) for x in np.percentile(v, [2.5, 97.5])]
    out["seed7_V_minus_B_ci95"] = [round(float(x), 4) for x in np.percentile(vb, [2.5, 97.5])]
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
