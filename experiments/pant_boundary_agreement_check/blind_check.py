"""Blind second implementation of plan.md. Usage: python -I blind_check.py <folder>. Prints no identities.
<folder> holds the Zenodo files as annotations.zip and metadata.csv. Written by a separate agent from the frozen plan
only. Unchanged since, except that a block printing one score per annotator was removed."""
import csv, io, itertools, random, statistics as st, sys, zipfile
from collections import Counter, defaultdict
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

ROOT, SEED, EPS = sys.argv[1], 20261221, 1e-9
# Codebook inferred from overlap with reviewed labels; only E (pant) and L (human noise) affect results.
PANT, NOISE = {"E", "Pant"}, {"L", "Human"}

# ---------- input
meta = list(csv.DictReader(open(f"{ROOT}/metadata.csv", encoding="utf-8-sig"), delimiter=";"))
z = zipfile.ZipFile(f"{ROOT}/annotations.zip")
def table(layer, key):
    hit = [n for n in z.namelist() if "__MACOSX" not in n and f"/{layer}/{key}." in n]
    assert len(hit) == 1, (layer, len(hit))
    return list(csv.DictReader(io.StringIO(z.read(hit[0]).decode("utf-8-sig")), delimiter="\t"))
sessions = []
for r in meta:
    k = r["Audio_file"][:-4]
    a = [(float(x["Begin Time (s)"]), float(x["End Time (s)"]), (x["Annotation"] or "").strip()) for x in table("FirstLayer", k)]
    b = [(float(x["tmin"]), float(x["tmax"]), x["text"].strip()) for x in table("SecondLayer", k)]
    assert all(e > s >= 0 for s, e, _ in a + b)
    sessions.append(dict(dog=r["ID_dog"], date=r["Recording_date"], D=float(r["Total_duration-s"]), who=r["Annotator"],
        A=sorted(x[:2] for x in a if x[2] in PANT), B=sorted(x[:2] for x in b if x[2] in PANT),
        Ao=sorted(x[:2] for x in a if x[2] not in PANT | NOISE), Bo=sorted(x[:2] for x in b if x[2] not in PANT | NOISE),
        lastB=max(x[1] for x in b)))
dates = sorted({s["date"] for s in sessions})
random.Random(SEED).shuffle(dates)
explored, reserved = [[s for s in sessions if s["date"] in part] for part in (dates[:4], dates[4:])]
assert not {s["dog"] for s in explored} & {s["dog"] for s in reserved}

# ---------- rules and matching
def edges(tol): return lambda a, b: abs(a[0]-b[0]) <= tol+EPS and abs(a[1]-b[1]) <= tol+EPS
def start(tol): return lambda a, b: abs(a[0]-b[0]) <= tol+EPS
def inter(a, b): return min(a[1], b[1]) - max(a[0], b[0])
def iou(a, b): return inter(a, b) > 0 and inter(a, b) / (max(a[1], b[1]) - min(a[0], b[0])) >= 0.5-EPS
RULES = {"1 both 100ms": edges(.1), "2 start 100ms": start(.1), "3 both 200ms": edges(.2), "4 start 200ms": start(.2),
         "5 both 500ms": edges(.5), "6 start 500ms": start(.5), "7 both 1s": edges(1.), "8 IoU>=0.5": iou, "9 shared time": None}
def kuhn(A, B, ok):
    """Augmenting paths. Returns {b index: a index}."""
    adj = [[j for j, b in enumerate(B) if ok(a, b)] for a in A]; owner = {}
    def grow(i, seen):
        for j in adj[i]:
            if j not in seen:
                seen.add(j)
                if j not in owner or grow(owner[j], seen): owner[j] = i; return True
        return False
    for i in range(len(A)): grow(i, set())
    return owner
def hopcroft(A, B, ok):
    if not A or not B: return 0
    m = csr_matrix(np.array([[ok(a, b) for b in B] for a in A], dtype=np.int8))
    return int((maximum_bipartite_matching(m, perm_type="column") >= 0).sum())
def brute(A, B, ok):
    if not A: return 0
    return max([brute(A[1:], B, ok)] + [1 + brute(A[1:], B[:j]+B[j+1:], ok) for j, b in enumerate(B) if ok(A[0], b)])
def union(iv):
    out = []
    for s, e in sorted(iv):
        if out and s <= out[-1][1]: out[-1][1] = max(out[-1][1], e)
        else: out.append([s, e])
    return out
def length(iv): return sum(e-s for s, e in iv)
def shared(A, B):
    A, B = union(A), union(B)
    return sum(max(0, inter(a, b)) for a in A for b in B), length(A) + length(B)

rng = random.Random(1)
for _ in range(1500):  # self-check: three methods agree on crowded random cases
    A, B = ([(s, s+rng.uniform(.1, 1.5)) for s in (rng.uniform(0, 2) for _ in range(rng.randint(0, 5)))] for _ in "ab")
    for ok in list(RULES.values())[:-1]:
        assert len(kuhn(A, B, ok)) == brute(A, B, ok) == hopcroft(A, B, ok)
assert iou((0, 1), (0, 2)) and not iou((0, 1), (0, 2.01)) and edges(.1)((1, 2), (1.1, 1.9)) and not edges(.1)((1, 2), (1.101, 2))

# ---------- scores
def pair(s, rule, A=None, B=None):
    """(credit, size) with F1 = 2*credit/size, additive over the sessions of a dog."""
    A, B = s["A"] if A is None else A, s["B"] if B is None else B
    if RULES[rule] is None: return shared(A, B)
    n = hopcroft(A, B, RULES[rule]); return n, len(A)+len(B)
def by_dog(part, f):
    t = defaultdict(lambda: [0, 0])
    for s in part:
        c, n = f(s); t[s["dog"]][0] += c; t[s["dog"]][1] += n
    return {d: (2*c/n if n else float("nan")) for d, (c, n) in t.items()}
mean = lambda f1: st.fmean(f1.values())
def moved(s, k, split=False):
    D, out = s["D"], []
    for a, e in s["A"]:
        b = (a + k*D/20) % D; f = b + e - a
        out += [(b, D), (0., f-D)] if split and f > D else [(b, f)]
    return out
def shift_control(part, rule):
    # an event crossing the end keeps its length for the event rules and wraps around for shared time
    runs = [by_dog(part, lambda s: pair(s, rule, moved(s, k, RULES[rule] is None))) for k in range(1, 20)]
    return st.fmean(mean(r) for r in runs)
def dogs_of(part):
    out = defaultdict(set)
    for s in part: out[s["date"]].add(s["dog"])
    return out
def leave_out(part, f1):
    g = dogs_of(part); return [st.fmean(v for d, v in f1.items() if d not in g[x]) for x in sorted(g)]
def interval(part, f1, n=10000):
    g = dogs_of(part); ds = sorted(g); r = random.Random(SEED)
    boot = [st.fmean(f1[d] for x in r.choices(ds, k=len(ds)) for d in g[x]) for _ in range(n)]
    return np.percentile(boot, [2.5, 97.5])
def exact_interval(part, f1):
    """All 7^7 equally likely date draws, no random numbers."""
    g = dogs_of(part); S = np.array([sum(f1[d] for d in g[x]) for x in sorted(g)]); N = np.array([len(g[x]) for x in sorted(g)])
    idx = np.indices((len(S),)*len(S)).reshape(len(S), -1)
    return np.percentile(S[idx].sum(0)/N[idx].sum(0), [2.5, 97.5])
def verdict(lo, hi, loo, half=.5):
    return "contradicted" if hi < half and max(loo) < half else "not ruled out" if lo >= half and min(loo) >= half else "inconclusive"

def bouts(P, O, gap=1.0):
    out = []
    for s, e in sorted(P):
        if out and s - out[-1][1] < gap-EPS and not any(o[0] < s and o[1] > out[-1][1] for o in O if s > out[-1][1]):
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else: out.append((s, e))
    return out
def clock(s, rule="1 both 100ms"):
    best = max(((pair(s, rule, [(a+i*.02, e+i*.02) for a, e in s["A"]])[0], -abs(i)), i) for i in range(-50, 51))
    return best[0][0], len(s["A"])+len(s["B"]), best[1]*.02

def label(P, Q, Qo, same):
    """Label each interval of P against pants Q and other dog sounds Qo; same = {p index: q index}."""
    hits = [[j for j, q in enumerate(Q) if inter(p, q) > 0] for p in P]
    back = Counter(j for h in hits for j in h); out, shifts = Counter(), {"same": [], "moved": []}
    for i, p in enumerate(P):
        if i in same: k = "same"; shifts[k].append((p[0]-Q[same[i]][0], p[1]-Q[same[i]][1]))
        elif len(hits[i]) == 1 and back[hits[i][0]] == 1: k = "moved"; q = Q[hits[i][0]]; shifts[k].append((p[0]-q[0], p[1]-q[1]))
        elif hits[i]: k = "cut/joined"
        elif any(inter(p, o) > 0 for o in Qo): k = "relabelled"
        else: k = "added"
        out[k] += 1
    return out, shifts

def report(part, name):
    print(f"\n=== {name}: dogs {len({s['dog'] for s in part})} sessions {len(part)} dates {len({s['date'] for s in part})}"
          f" reviewed {sum(len(s['B']) for s in part)} first {sum(len(s['A']) for s in part)}"
          f" annotators {len({s['who'] for s in part})} max dates per dog {max(len({s['date'] for s in part if s['dog']==d}) for d in {s['dog'] for s in part})}")
    for rule in RULES:
        f1 = by_dog(part, lambda s: pair(s, rule)); loo = leave_out(part, f1); c = shift_control(part, rule)
        n = sum(pair(s, rule)[0] for s in part)
        ok = mean(f1) >= 2/3 and c <= 1/3
        print(f"{rule:14s} credit {n:8.1f} F1 {mean(f1):.4f} shift {c:.4f} LOO {min(loo):.4f}-{max(loo):.4f} usable={ok}")

def primary(part, tag, f=lambda s: pair(s, "1 both 100ms")):
    f1 = by_dog(part, f); loo = leave_out(part, f1); lo, hi = interval(part, f1)
    print(f"{tag:46s} matched {sum(f(s)[0] for s in part):4d} F1 {mean(f1):.4f} CI {lo:.4f}-{hi:.4f} LOO {min(loo):.4f}-{max(loo):.4f} {verdict(lo, hi, loo)}")
    return f1

R1 = "1 both 100ms"
assert all(len(kuhn(s["A"], s["B"], ok)) == hopcroft(s["A"], s["B"], ok) for s in sessions for ok in list(RULES.values())[:-1])
report(reserved, "reserved"); report(explored, "explored")
print("\n--- primary and controls (reserved)")
f1 = primary(reserved, "PRIMARY"); print("dog F1 sorted", [round(v, 4) for v in sorted(f1.values())], "median", round(st.median(f1.values()), 4))
print("exact interval over all date draws", exact_interval(reserved, f1).round(4), "pooled F1", round(2*sum(pair(s, R1)[0] for s in reserved)/sum(pair(s, R1)[1] for s in reserved), 4))
primary(reserved, "CLOCK", lambda s: clock(s)[:2]); print("  best offsets", sorted(round(clock(s)[2], 2) for s in reserved))
joined = lambda s: pair(s, R1, bouts(s["A"], s["Ao"]), bouts(s["B"], s["Bo"]))
primary(reserved, "BOUTS", joined)
print("  bouts first/reviewed", sum(len(bouts(s["A"], s["Ao"])) for s in reserved), sum(len(bouts(s["B"], s["Bo"])) for s in reserved))
inside = lambda P, O: bouts(P, [o for o in O if any(p[1] <= o[0] and o[1] <= q[0] for p, q in zip(sorted(P), sorted(P)[1:]))])
primary(reserved, "BOUTS other sound wholly inside gap", lambda s: pair(s, R1, inside(s["A"], s["Ao"]), inside(s["B"], s["Bo"])))
primary(reserved, "BOUTS ignoring other sounds", lambda s: pair(s, R1, bouts(s["A"], []), bouts(s["B"], [])))

print("\n--- readings of the primary (reserved)")
cut = lambda s: pair(s, R1, [a for a in s["A"] if a[0] < s["lastB"]])
print("session unreviewed tail >5 s:", [(round(s["D"]-s["lastB"], 1), len(s["A"]), len(s["B"]), sum(a[0] >= s["lastB"] for a in s["A"]), len([1 for t in reserved if t["dog"] == s["dog"]])) for s in reserved if s["D"]-s["lastB"] > 5], "(tail s, first pants, reviewed pants, first pants in tail, sessions of dog)")
primary(reserved, "drop first pants after last reviewed event", cut)
primary([s for s in reserved if s["D"]-s["lastB"] <= 60], "drop session with >60 s unreviewed tail")
primary(reserved, "exclusive (<100 ms)", lambda s: (hopcroft(s["A"], s["B"], edges(.1-1e-6)), len(s["A"])+len(s["B"])))
perses = [2*pair(s, R1)[0]/pair(s, R1)[1] for s in reserved if pair(s, R1)[1]]
print("mean over sessions", round(st.fmean(perses), 4), "n", len(perses))
bydate = [st.fmean(f1[d] for d in ds) for ds in dogs_of(reserved).values()]; print("mean over dates", round(st.fmean(bydate), 4))
print("matched pants with identical edges (<1 ms):", sum(hopcroft(s["A"], s["B"], edges(.001)) for s in reserved))

print("\n--- what changed (reserved)")
rev, fst, sh = Counter(), Counter(), {"same": [], "moved": []}
for s in reserved:
    own = kuhn(s["A"], s["B"], RULES[R1])
    c, h = label(s["B"], s["A"], s["Ao"], own); rev += c
    for k in sh: sh[k] += h[k]
    fst += label(s["A"], s["B"], s["Bo"], {i: j for j, i in own.items()})[0]
print("reviewed", dict(rev), sum(rev.values()), "\nfirst   ", dict(fst), sum(fst.values()))
for k in sh:
    q = np.percentile(np.array(sh[k]), [25, 50, 75], axis=0).T.round(4); print(k, "n", len(sh[k]), "start shift q25/50/75", q[0], "end", q[1], "(reviewed minus first)")

g = dogs_of(reserved)
for tag, order in (("shuffled", dates[4:]), ("sorted", sorted(g))):
    r = random.Random(SEED); boot = sorted(st.fmean(f1[d] for x in r.choices(order, k=7) for d in g[x]) for _ in range(10000))
    print(f"CI {tag} date order, plain ranks: {boot[249]:.4f}-{boot[9749]:.4f} or {boot[250]:.4f}-{boot[9750]:.4f}")
allb = lambda s: (len(bouts(s["A"], s["Ao"])), len(inside(s["A"], s["Ao"])), len(bouts(s["B"], s["Bo"])), len(inside(s["B"], s["Bo"])))
print("bouts first (touching, inside), reviewed (touching, inside):", [sum(x) for x in zip(*map(allb, reserved))])
flat = [shared(moved(s, k), s["B"]) for s in reserved for k in range(1, 20)]
print("shared time, unwrapped shift, pooled", round(2*sum(x[0] for x in flat)/sum(x[1] for x in flat), 4))
