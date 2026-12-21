"""Independent blind check of C01 (Part A pipeline, Part B homes-needed, Part C amendment).
Written from PLAN.md only, by a second agent that saw no code or results of the first.
Published with two edits: the clip folder is the first argument, and out.json goes to the working directory.
Run: python -I experiments/c01_homes_check/blind_check.py WAV_DIR"""
import glob, json, os, sys, time, warnings
from collections import Counter, defaultdict
import numpy as np
from scipy import stats, fft
from scipy.io import wavfile
from scipy.signal.windows import hann
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import f1_score

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
WAV = sys.argv[1]
SEED = 20261221
CLASSES = ['B', 'F', 'I']
warnings.filterwarnings('ignore', category=wavfile.WavFileWarning)

# ---------- metadata + eligibility ----------
files = sorted(glob.glob(os.path.join(WAV, '*.wav')))
meta = []
for f in files:
    sit, cat, breed, sex, owner, code = os.path.basename(f)[:-4].split('_')
    meta.append(dict(f=f, sit=sit, cat=cat, owner=owner, session=code[0]))
owners_by_cat = defaultdict(Counter)
for m in meta:
    owners_by_cat[m['cat']][m['owner']] += 1
dropped = [m for m in meta if owners_by_cat[m['cat']][m['owner']] < max(owners_by_cat[m['cat']].values())]
assert len(dropped) == 1, len(dropped)
meta = [m for m in meta if m not in dropped]
cat_home = {m['cat']: m['owner'] for m in meta}
assert all(cat_home[m['cat']] == m['owner'] for m in meta)  # cats nested in households
n_clips, n_cats, n_homes = len(meta), len({m['cat'] for m in meta}), len({m['owner'] for m in meta})
assert (n_clips, n_cats, n_homes) == (439, 21, 11), (n_clips, n_cats, n_homes)

# household numbering: clips desc, then B, F, I counts desc
hc = defaultdict(Counter)
for m in meta:
    hc[m['owner']][m['sit']] += 1
order = sorted(hc, key=lambda o: (-sum(hc[o].values()), -hc[o]['B'], -hc[o]['F'], -hc[o]['I'], o))
ties = len({(sum(hc[o].values()), hc[o]['B'], hc[o]['F'], hc[o]['I']) for o in order}) < len(order)
hid = {o: i for i, o in enumerate(order)}
H = np.array([hid[m['owner']] for m in meta])
y = np.array([CLASSES.index(m['sit']) for m in meta])
cats = np.array([m['cat'] for m in meta])

# ---------- features ----------
SR, NFFT, WIN, HOP = 8000, 256, 200, 80
w = hann(WIN, sym=True)
mel = lambda f: 2595 * np.log10(1 + f / 700)
imel = lambda m: 700 * (10 ** (m / 2595) - 1)
edges = imel(np.linspace(mel(100), mel(3800), 22))
fb_hz = np.arange(NFFT // 2 + 1) * SR / NFFT
FB = np.zeros((20, fb_hz.size))
for j in range(20):
    lo, c, hi = edges[j], edges[j + 1], edges[j + 2]
    FB[j] = np.maximum(0, np.minimum((fb_hz - lo) / (c - lo), (hi - fb_hz) / (hi - c)))  # peak 1, unnormalized


def frames_cep(seg):
    seg = seg.astype(np.float64)
    seg = seg - seg.mean()
    nf = 1 + (len(seg) - WIN) // HOP
    assert nf >= 1
    idx = np.arange(WIN)[None, :] + HOP * np.arange(nf)[:, None]
    P = np.abs(np.fft.rfft(seg[idx] * w, n=NFFT)) ** 2
    return fft.dct(np.log(P @ FB.T + 1), type=2, norm='ortho', axis=1)[:, :13]


def stat(C):
    return np.concatenate([C.mean(0), C.std(0)])


Xv, Xh, read_check = [], [], []
for m in meta:
    sr, x = wavfile.read(m['f'])
    assert sr == SR and x.ndim == 1 and x.dtype == np.int16
    a, b4 = int(0.5 * SR), int(0.4 * SR)
    core = x[a:len(x) - a]
    Xv.append(np.append(stat(frames_cep(core)), np.log(len(core) / SR)))
    # handles: two segments, each mean-subtracted; frames pooled from both
    Xh.append(stat(np.vstack([frames_cep(x[:b4]), frames_cep(x[len(x) - b4:])])))
Xv, Xh = np.array(Xv), np.array(Xh)


def cat_center(X):
    X = X.copy()
    for c in np.unique(cats):
        X[cats == c] -= X[cats == c].mean(0)
    return X


VERSIONS = {'v1_frozen': (Xv, Xh), 'v2_cat_mean_removed': (cat_center(Xv), cat_center(Xh))}


# ---------- model ----------
def fit_predict(Xtr, ytr, Xte):
    cnt = np.bincount(ytr, minlength=3)
    assert (cnt > 0).all()
    sw = (len(ytr) / (3 * cnt))[ytr]
    sc = StandardScaler().fit(Xtr)
    clf = LogisticRegression(C=1.0, penalty='l2', solver='lbfgs', max_iter=20000, tol=1e-10)
    clf.fit(sc.transform(Xtr), ytr, sample_weight=sw)
    return clf.predict(sc.transform(Xte))


def loho(X, homes):
    """Leave-one-household-out over the given homes; returns predictions for clips in those homes."""
    mask = np.isin(H, homes)
    pred = np.full(len(y), -1)
    for h in homes:
        tr, te = mask & (H != h), H == h
        pred[te] = fit_predict(X[tr], y[tr], X[te])
    return pred


# ---------- power ----------
ALPHA, POW = 0.05, 0.80


def power(n, delta, sd):
    df = n - 1
    tc = stats.t.ppf(1 - ALPHA / 2, df)
    nc = delta * np.sqrt(n) / sd
    lower = stats.nct.cdf(-tc, df, nc)
    return stats.nct.sf(tc, df, nc) + (0.0 if np.isnan(lower) else lower)  # scipy nct.cdf is NaN deep in the tail


def homes_needed(delta, sd, nmax=100000):
    if not np.isfinite(sd) or sd <= 0:
        return None
    n = 2
    while power(n, delta, sd) < POW:
        n = n * 2 if n < 64 else n + 1 if n < 4096 else int(n * 1.01) + 1
        if n > nmax:
            return None
    lo = max(2, n // 2)
    while lo < n:  # smallest n with power >= 0.8
        mid = (lo + n) // 2
        if power(mid, delta, sd) >= POW:
            n = mid
        else:
            lo = mid + 1
    return int(n)


def min_detectable(n, sd):
    from scipy.optimize import brentq
    return brentq(lambda dl: power(n, dl, sd) - POW, 1e-9, 5 * sd)  # nct is NaN for huge nc; 5 SD is far above the n>=11 answer


def sd_ci(sd, df):
    return sd * np.sqrt(df / stats.chi2.ppf(0.975, df)), sd * np.sqrt(df / stats.chi2.ppf(0.025, df))


def primary(d, delta=0.10):
    n = len(d)
    sd = d.std(ddof=1)
    lo, hi = sd_ci(sd, n - 1)
    nn = homes_needed(delta, sd)
    n_lo, n_hi = homes_needed(delta, lo), homes_needed(delta, hi)  # small SD -> few homes

    def verdict(k):
        if n_lo > k:
            return 'Contradicted'
        if n_hi <= k:
            return 'Supported'
        return 'Inconclusive'
    return dict(n_homes=n, sd=sd, sd_ci95=[lo, hi], homes_needed=nn, homes_needed_ci95=[n_lo, n_hi],
                verdict_16_homes_enough=verdict(16), verdict_34_homes_enough=verdict(34))


def resample_power(d, n, delta=0.10, draws=20000):
    rng = np.random.default_rng(SEED)  # fresh stream per (version, n)
    ds = d - d.mean() + delta
    S = ds[rng.integers(0, len(ds), size=(draws, n))]
    p = stats.ttest_1samp(S, 0.0, axis=1).pvalue
    return float(np.mean(np.nan_to_num(p, nan=1.0) < ALPHA))


def pitman_morgan(x, y_):
    u, v = x + y_, x - y_
    r = np.corrcoef(u, v)[0, 1]
    n = len(x)
    t = r * np.sqrt(n - 2) / np.sqrt(1 - r ** 2)
    return dict(r_sum_diff=r, t=t, df=n - 2, p_two_sided=2 * stats.t.sf(abs(t), n - 2),
                var_ratio_v1_over_v2=x.var(ddof=1) / y_.var(ddof=1))


# ---------- run ----------
homes_all = list(range(n_homes))
clips_h = np.bincount(H, minlength=n_homes)
out = dict(data=dict(clips=n_clips, cats=n_cats, households=n_homes, dropped_clips=1,
                     session4_clips=sum(m['session'] == '4' for m in meta),
                     labels={c: int((y == i).sum()) for i, c in enumerate(CLASSES)},
                     household_order_had_full_ties=ties,
                     cats_single_situation=int(sum(len(set(y[cats == c])) == 1 for c in np.unique(cats))),
                     clips_of_single_situation_cats=int(sum((cats == c).sum() for c in np.unique(cats) if len(set(y[cats == c])) == 1)),
                     feature_dims=dict(vocal=Xv.shape[1], handles=Xh.shape[1])),
           versions={})
dvec = {}
for name, (XV, XH) in VERSIONS.items():
    pv, ph = loho(XV, homes_all), loho(XH, homes_all)
    cv = np.bincount(H, weights=(pv == y), minlength=n_homes).astype(int)
    ch = np.bincount(H, weights=(ph == y), minlength=n_homes).astype(int)
    va, ba = cv / clips_h, ch / clips_h
    d = va - ba
    dvec[name] = d
    tci = stats.t.interval(0.95, n_homes - 1, loc=d.mean(), scale=d.std(ddof=1) / np.sqrt(n_homes))
    per_home = [dict(home=f'H{h + 1:02d}', clips=int(clips_h[h]),
                     **{c: int((y[H == h] == i).sum()) for i, c in enumerate(CLASSES)},
                     vocal_correct=int(cv[h]), handles_correct=int(ch[h]), d=float(d[h])) for h in homes_all]
    # jackknife: drop home h entirely, LOHO on the other 10, mean d over those 10
    jk = []
    for h in homes_all:
        rest = [k for k in homes_all if k != h]
        qv, qh = loho(XV, rest), loho(XH, rest)
        acc = lambda q: np.array([(q[H == k] == y[H == k]).mean() for k in rest])
        jk.append(float((acc(qv) - acc(qh)).mean()))
    jk = np.array(jk)
    jk_spread = (n_homes - 1) * jk.std(ddof=1)
    # Part B check 2: unlimited-clips spread
    noise = np.mean((va * (1 - va) + ba * (1 - ba)) / clips_h)
    var_true = d.var(ddof=1) - noise
    sd_true = float(np.sqrt(var_true)) if var_true > 0 else 0.0
    big = clips_h >= 10
    sd = d.std(ddof=1)
    out['versions'][name] = dict(
        per_home=per_home,
        pooled=dict(macro_f1_vocal=f1_score(y, pv, average='macro'), macro_f1_handles=f1_score(y, ph, average='macro'),
                    macro_f1_delta=f1_score(y, pv, average='macro') - f1_score(y, ph, average='macro'),
                    accuracy_vocal=float((pv == y).mean()), accuracy_handles=float((ph == y).mean())),
        mean_per_home_accuracy=dict(vocal=float(va.mean()), handles=float(ba.mean())),
        d=dict(mean=float(d.mean()), t_ci95=[float(tci[0]), float(tci[1])], sd=float(sd)),
        primary=primary(d),
        jackknife=dict(means=[float(v) for v in jk], spread=float(jk_spread), ratio_to_plain_sd=float(jk_spread / sd),
                       homes_needed_at_spread=homes_needed(0.10, jk_spread)),
        checkB1=dict(homes_needed={str(dl): homes_needed(dl, sd) for dl in (0.05, 0.15, 0.20)},
                     min_detectable_advantage={str(k): float(min_detectable(k, sd)) for k in (11, 16, 34)}),
        checkB2=dict(var_d=float(d.var(ddof=1)), mean_clip_noise_var=float(noise), var_unlimited_clips=float(var_true),
                     sd_unlimited_clips=sd_true, homes_needed_at_that_sd=homes_needed(0.10, sd_true)),
        checkB3=dict(resample_power={str(k): resample_power(d, k) for k in (16, 34)}, draws=20000, seed=SEED,
                     nct_power_for_comparison={str(k): float(power(k, 0.10, sd)) for k in (16, 34)}),
        checkB4=dict(homes_dropped=[f'H{h + 1:02d}' for h in homes_all if not big[h]], **primary(d[big])),
    )
    if name == 'v2_cat_mean_removed':
        p = out['versions'][name]['pooled']
        out['versions'][name]['matches_published_0455_0407'] = bool(
            round(p['macro_f1_vocal'], 3) == 0.455 and round(p['macro_f1_handles'], 3) == 0.407)
# data check: the dropped clip vs other clips of the same cat (best lag, Pearson r on the overlap)
from scipy.signal import correlate
_, xd = wavfile.read(dropped[0]['f']); xd = xd.astype(float)
best = (-1, 0)
for m in meta:
    if m['cat'] != dropped[0]['cat']:
        continue
    _, xo = wavfile.read(m['f']); xo = xo.astype(float)
    lag = int(np.argmax(correlate(xo - xo.mean(), xd - xd.mean(), method='fft'))) - (len(xd) - 1)
    a0, b0 = max(0, lag), max(0, -lag)
    k = min(len(xo) - a0, len(xd) - b0)
    if k > SR // 4:
        r = np.corrcoef(xo[a0:a0 + k], xd[b0:b0 + k])[0, 1]
        best = max(best, (r, lag / SR))
out['data']['dropped_clip_best_match'] = dict(r=float(best[0]), lag_s=float(best[1]))
out['pitman_morgan_v1_vs_v2'] = pitman_morgan(dvec['v1_frozen'], dvec['v2_cat_mean_removed'])
out['runtime_s'] = time.time() - T0
out['env'] = dict(python=sys.version.split()[0], numpy=np.__version__, scipy=__import__('scipy').__version__,
                  sklearn=__import__('sklearn').__version__)

# self-checks
assert abs(power(10 ** 6, 0.0, 1.0) - ALPHA) < 1e-3
assert homes_needed(0.5, 1.0) in (33, 34)  # textbook: d=0.5, 80%, two-sided 0.05 -> 34 (nct)


def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        return round(float(o), 6)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


with open('out.json', 'w') as fh:
    json.dump(clean(out), fh, indent=1)
print(json.dumps(clean({k: v for k, v in out.items() if k != 'versions'}), indent=1))
for name, v in out['versions'].items():
    print(name, json.dumps(clean({k: v[k] for k in v if k != 'per_home'}), indent=1))
    for r in v['per_home']:
        print(r)
