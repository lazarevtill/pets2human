# post hoc: where do human starts fall relative to calls, against slid tracks; are short answered calls cut by the human sound?
import random
from b01 import *
S=load(); rng=random.Random(6)
E=[0,.1,.2,.3,.5,1,2,4,1e9]
def prof(slide):
    ins=0; af=[0]*(len(E)-1); be=[0]*(len(E)-1); first=0
    for s in S:
        T=s['dur']; sh=rng.random()*T if slide else 0
        D=[((x+sh)%T,y-x) for x,y,t in s['rows'] if t in CALLS]
        for a,b,t in s['rows']:
            if t!='Human': continue
            rel=[((a-x)%T,l) for x,l in D]
            if any(r<l for r,l in rel): ins+=1; continue
            g=min((r-l for r,l in rel),default=1e8)
            af[next(i for i in range(len(E)-1) if E[i]<=g<E[i+1])]+=1
    return [ins]+af
o=prof(0); Z=[prof(1) for _ in range(300)]
print('bin           obs  slid mean  2.5% 97.5%')
for i,n in enumerate(['inside call']+[f'{E[j]}-{E[j+1]} s after end' for j in range(len(E)-1)]):
    c=sorted(z[i] for z in Z); print(f'{n:22s}{o[i]:5d}{sum(c)/300:9.1f}{c[7]:6d}{c[292]:6d}')
# cue level: first human start in window relative to end of the cue's call run
P=prepare(S)
for lab,lo,hi in (('short<=0.5',0,5),('0.5-1',6,10),('>1',11,10**6)):
    n=a=inside=atend=later=0
    for p in P:
        for y,b,o_ in score(p):
            e=o_
            while e<p['n'] and p['d'][e]: e+=1
            if not lo<=e-o_<=hi: continue
            n+=1
            if y:
                a+=1; j=next(j for j in range(o_+3,o_+21) if p['h'][j])
                if j<e-1: inside+=1
                elif j<=e+1: atend+=1     # within one step of the run's last step
                else: later+=1
    print(lab,'cues',n,'answered',a,'human start inside run',inside,'within 0.1-0.2 s of its end',atend,'later',later)
