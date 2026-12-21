# how much do my reading choices matter? (offset averaging, slides with few cues, p +1, control pool)
from b01 import *
P=prepare(load()); rng=random.Random(11); m=lambda v:sum(v)/len(v)
date={p['dog']:p['date'] for p in P}
o={d:L for d,L in per_dog(P).items() if len(L)>=5}; raw={d:gain(L) for d,L in o.items()}
A=defaultdict(list);A5=defaultdict(list);pool=defaultdict(list);M=[];M5=[]
for _ in range(400):
    g=per_dog(P,[rng.randrange(p['n']) for p in P])
    for d in o:
        if g[d]: A[d].append(gain(g[d])); pool[d]+=[(a,b,0) for a,b,_ in g[d]]
        if len(g[d])>=5: A5[d].append(gain(g[d]))
    M.append(m([gain(g[d]) for d in o if g[d]])); M5.append(m([gain(L) for L in g.values() if len(L)>=5]))
R=m(list(raw.values()))
for n,off in (('mean of slides',{d:m(A[d]) for d in o}),('slides>=5 cues',{d:m(A5[d]) for d in o}),('pooled cues',{d:gain(pool[d]) for d in o}),('one common offset',{d:m(M) for d in o})):
    c={d:raw[d]-off[d] for d in o}; print(n,round(m(list(c.values())),4),[round(x,4) for x in boot(c,date)])
print('p',m([x>=R for x in M]),'p with dogs re-picked per slide',m([x>=R for x in M5]),'lower tail',m([x<=R for x in M]))
