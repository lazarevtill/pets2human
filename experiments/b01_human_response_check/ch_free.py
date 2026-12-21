# post hoc: compare only dog-free, at-risk steps, so hidden sounds during a call cannot count against the cue.
import random
from b01 import *
P=prepare(load()); num={}
for p in P:
    n=p['n']; p['hs1']=[0]*n
    for k in range(1,n): p['hs1'][k]=1 if p['h'][k] and not p['h'][k-1] else 0
def one(p,sh):
    n,st,d=p['n'],p['st'],p['d']; ex=defaultdict(int); hit=defaultdict(int); N=defaultdict(int); cues=[]
    # next human start from k+3, shared by cues and candidates
    for k in p['hs']:
        s=st[k-sh]
        if not s: continue
        c=p['cell'][k]; f=y=0
        for j in range(k+3,min(k+21,n)):
            b=d[j-sh]
            if not b: f+=1
            if p['hs1'][j]: y=0 if b else 1; break
        if s==2: cues.append((c,f,y))
        else: N[c]+=1; ex[c]+=f; hit[c]+=y
    return [(y,f*hit[c]/ex[c]) for c,f,y in cues if N[c]>=10 and ex[c]]
def dogs(shifts):
    g=defaultdict(list)
    for p,s in zip(P,shifts): g[p['dog']]+=one(p,s)
    return g
date={p['dog']:p['date'] for p in P}; m=lambda v:sum(v)/len(v)
G=lambda L:sum(a-b for a,b in L)/len(L)
o={d:L for d,L in dogs([0]*30).items() if len(L)>=5}; raw={d:G(L) for d,L in o.items()}
rng=random.Random(8); sl=defaultdict(list); M=[]
for _ in range(150):
    g=dogs([rng.randrange(p['n']) for p in P]); v={d:G(g[d]) for d in o if g[d]}
    for d in v: sl[d].append(v[d])
    M.append(m(list(v.values())))
cor={d:raw[d]-m(sl[d]) for d in o}
print('free-step only: dogs',len(o),'cues',sum(map(len,o.values())),'starts',sum(a for L in o.values() for a,_ in L),'expected',round(sum(b for L in o.values() for _,b in L),1),
 'raw',round(m(list(raw.values())),4),'offset',round(m(M),4),'corrected',round(m(list(cor.values())),4),'ci',boot(cor,date),'p',sum(x>=m(list(raw.values())) for x in M)/150)
