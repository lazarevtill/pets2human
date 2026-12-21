# post hoc: can a human sound be annotated while the dog is calling? (tier exclusivity / masking)
import random
from b01 import *
S=load(); P=prepare(S); rng=random.Random(5)
tot=ov=0; hd=0; secs=osec=0
for s in S:
    H=[r for r in s['rows'] if r[2]=='Human']; D=[r for r in s['rows'] if r[2] in CALLS]
    for a,b,_ in H:
        tot+=1; ov+=any(x<b and a<y for x,y,_ in D); hd+=any(x<a<y for x,y,_ in D)
        secs+=b-a; osec+=sum(max(0,min(b,y)-max(a,x)) for x,y,_ in D)
print('human intervals',tot,'overlap any call',ov,'start inside a call',hd,'human s',round(secs,1),'overlap s',round(osec,2))
# expectation when dog track is slid (exact times on circle)
e=[]; e2=[]
for _ in range(200):
    c=c2=0
    for s in S:
        sh=rng.random()*s['dur']; T=s['dur']
        D=[((x+sh)%T,y-x) for x,y,t in s['rows'] if t in CALLS]
        for a,b,t in s['rows']:
            if t=='Human':
                c+=any((a-x)%T<l for x,l in D); c2+=any((a-x)%T<l or (x-a)%T<b-a for x,l in D)
    e.append(c); e2.append(c2)
print('slid: start inside a call mean',sum(e)/200,'min',min(e),'| overlap any mean',sum(e2)/200,'min',min(e2))
# dog occupancy of the outcome window at cues vs candidates, and hazard per dog-free step
occ=[];lens=[]
A=dict(cue=[0,0,0,0],cand=[0,0,0,0]) # free steps, starts in free steps, busy steps, starts in busy
for p in P:
    hs=[0]*p['n']
    for k in range(1,p['n']): hs[k]=p['h'][k] and not p['h'][k-1]
    for k in p['hs']:
        st=p['st'][k]
        if not st: continue
        w=range(k+3,min(k+21,p['n'])); q=A['cue' if st==2 else 'cand']
        if st==2: occ.append(sum(p['d'][j] for j in w)/len(w))
        for j in w:      # at risk until first human start
            b=2*p['d'][j]; q[b]+=1; q[b+1]+=hs[j]
            if hs[j]: break
print('cue window share occupied by dog',sum(occ)/len(occ))
for k,q in A.items(): print(k,q,'hazard free',q[1]/q[0],'busy',q[3]/max(1,q[2]))
