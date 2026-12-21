"""Independent replay of the frozen B01 plan. Plain per-step lists, no bit tricks."""
import csv, io, os, random, zipfile
from collections import defaultdict

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
CALLS = {'Pant', 'Growl', 'Grunt', 'Bark/yelp', 'Moan', 'Whine', 'Cough/woof', 'Other'}
LETTER = dict(A='Growl', B='Whine', C='Bark/yelp', D='Moan', E='Pant', F='Cough/woof',
              G='Howl', H='Grunt', I='Other', J='Sneeze', K='Shake', L='Human')

def load(layer=2):
    meta = {}
    with open(os.path.join(ROOT, '05'), encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter=';'):
            meta[os.path.splitext(r['Audio_file'])[0]] = (r['ID_dog'], r['Recording_date'], float(r['Total_duration-s'].replace(',', '.')))
    out = {}
    z = zipfile.ZipFile(os.path.join(ROOT, '04'))
    sub, ext = ('SecondLayer/', '.Table') if layer == 2 else ('FirstLayer/', '.txt')
    for n in z.namelist():
        if n.startswith('__MACOSX') or sub not in n or not n.endswith(ext):
            continue
        rows = []
        for r in csv.DictReader(io.StringIO(z.read(n).decode('utf-8-sig')), delimiter='\t'):
            if layer == 2:
                rows.append((float(r['tmin']), float(r['tmax']), r['text'].strip()))
            else:
                rows.append((float(r['Begin Time (s)']), float(r['End Time (s)']), LETTER.get(r['Annotation'].strip())))
        stem = os.path.basename(n).split('.Table')[0]
        dog, date, dur = meta[stem]
        out[stem] = dict(dog=dog, date=date, dur=dur, rows=sorted(rows))
    assert len(out) == 30 == len(meta)
    # anonymous numbers, stable order; re-ranked by cue count when reported
    return [out[k] for k in sorted(out)]

def steps(rows, n):
    occ = [0] * n
    for a, b, *_ in rows:
        for j in range(round(a * 1e6) // 100000, (round(b * 1e6) - 1) // 100000 + 1):
            if 0 <= j < n:
                occ[j] = 1
    return occ

def prepare(sessions, sil=10, gap=2, end=20, block=300, calls=CALLS, human=None, dur_of=None):
    """Fixed per-session facts. H-part never moves; dog part is rotated by `slide`."""
    P = []
    for s in sessions:
        n = int(-(-s['dur'] * 10 // 1))
        hrows = [r for r in s['rows'] if r[2] == 'Human']
        drows = [r for r in s['rows'] if r[2] in CALLS]
        h, d = steps(hrows, n), steps(drows, n)
        cell, out = [None] * n, [0] * n
        last = None
        for k in range(n):
            if h[k]:
                last = k
            if k < 10 or k > n - 40:   # at least 40 steps from the end
                continue
            if any(h[k - sil:k + gap + 1]) or k - sil < 0:
                continue
            if last is None: c = 'none'
            else:
                q = k - last
                c = 20 if q <= 20 else 40 if q <= 40 else 80 if q <= 80 else 160 if q <= 160 else 999
            cell[k] = (k // block, c)
            out[k] = 1 if any(h[k + gap + 1:k + end + 1]) else 0
        # dog state on the circle: 0 not eligible, 1 candidate (silent), 2 onset
        st = [0] * n
        for k in range(n):
            if not any(d[(k - j) % n] for j in range(1, sil + 1)):
                st[k] = 2 if d[k] else 1
        P.append(dict(n=n, h=h, d=d, cell=cell, out=out, st=st, dog=s['dog'], date=s['date'],
                      hs=[k for k in range(n) if cell[k] is not None]))
    return P

def score(p, shift=0, back=0, keep=None, mincand=10):
    """[(outcome, matched rate, original step of onset)] for one session, dog track slid by `shift`.
    back=0: cue is the onset step. back=21: cue sits 21 steps before an onset."""
    n, st, cell, out = p['n'], p['st'], p['cell'], p['out']
    tot, hit = defaultdict(int), defaultdict(int)
    cues = []
    for k in p['hs']:
        j = k - shift            # negative indices wrap, which is the circle we want
        s = st[j]
        if not s: continue
        if back:
            is_cue = s == 1 and st[(j + back) % n] == 2 and k + back < n
        else:
            is_cue = s == 2
        if is_cue:
            cues.append((k, (j + back) % n))
        elif s == 1:
            tot[cell[k]] += 1; hit[cell[k]] += out[k]
    res = []
    for k, o in cues:
        c = cell[k]
        if tot[c] >= mincand and (keep is None or keep(p, o)):
            res.append((out[k], hit[c] / tot[c], o))
    return res

def per_dog(P, shifts=None, **kw):
    g = defaultdict(list)
    for i, p in enumerate(P):
        g[p['dog']] += score(p, shifts[i] if shifts else 0, **kw)
    return g

def gain(L): return sum(a - b for a, b, _ in L) / len(L)

def analyse(P, back=0, nslide=1000, nboot=10000, seed=20261221, mincues=5, **kw):
    rng = random.Random(seed)
    obs = {d: L for d, L in per_dog(P, back=back, **kw).items() if len(L) >= mincues}
    raw = {d: gain(L) for d, L in obs.items()}
    date = {p['dog']: p['date'] for p in P}
    sl, slide_means = defaultdict(list), []
    for _ in range(nslide):
        g = per_dog(P, [rng.randrange(p['n']) for p in P], back=back, **kw)
        v = [(d, gain(g[d])) for d in obs if g[d]]
        for d, x in v: sl[d].append(x)
        slide_means.append(sum(x for _, x in v) / len(v))
    off = {d: sum(sl[d]) / len(sl[d]) for d in obs}
    cor = {d: raw[d] - off[d] for d in obs}
    m = lambda x: sum(x.values()) / len(x)
    r = dict(cues={d: len(L) for d, L in obs.items()}, answered={d: sum(a for a, _, _ in L) for d, L in obs.items()},
             matched={d: sum(b for _, b, _ in L) for d, L in obs.items()}, raw_d=raw, off_d=off, cor_d=cor, date=date,
             raw=m(raw), offset=m(off), corrected=m(cor), ci=boot(cor, date, nboot, seed + 1),
             p=sum(x >= m(raw) for x in slide_means) / nslide, null_sd=(sum((x - sum(slide_means) / nslide) ** 2 for x in slide_means) / nslide) ** .5)
    return r

def boot(vals, date, nboot=10000, seed=1):
    rng = random.Random(seed)
    by = defaultdict(list)
    for d, v in vals.items(): by[date[d]].append(v)
    D = sorted(by); M = []
    for _ in range(nboot):
        x = [v for _ in D for v in by[rng.choice(D)]]
        M.append(sum(x) / len(x))
    M.sort()
    return M[int(.025 * nboot)], M[int(.975 * nboot) - 1]
