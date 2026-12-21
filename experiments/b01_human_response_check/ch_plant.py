# post hoc: known-truth check of the falsifier. Slide dog tracks (true reply 0), plant replies after a share r of cues,
# lose a share m of human sounds that start while the dog is audible. How often does the frozen rule say "contradicted"?
import sys, random
from b01 import *
r,m,N,seed=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
rng=random.Random(seed); S=load()
def world():
    W=[]
    for s in S:
        T=s['dur']; sh=rng.random()*T; D=[]
        for x,y,t in s['rows']:
            if t in CALLS:
                a=(x+sh)%T; b=a+y-x
                D+= [(a,b,t)] if b<=T else [(a,T,t),(0.0,b-T,t)]
        aud=lambda t0: any(x<=t0<y for x,y,_ in D)
        H=[h for h in s['rows'] if h[2]=='Human' and not (aud(h[0]) and rng.random()<m)]
        w=dict(s,rows=D+H); p=prepare([w])[0]
        for k in p['hs']:
            if p['st'][k]==2 and rng.random()<r:
                a=(k+rng.randint(3,20))/10+.05
                if not (aud(a) and rng.random()<m): H.append((a,min(a+.5,T),'Human'))
        W.append(dict(s,rows=D+H))
    return W
g=[];con=sup=0
for i in range(N):
    P=prepare(world()); a=analyse(P,nslide=100,nboot=1000,seed=i+seed*1000)
    g.append(a['corrected']); lo,hi=a['ci']
    s=False
    if lo>0 and a['p']<.025:
        c=analyse(P,back=21,nslide=100,nboot=1000,seed=i+seed*1000+500)
        z={d:a['cor_d'][d]-c['cor_d'][d] for d in c['cues'] if d in a['cues']}
        s=bool(z) and boot(z,a['date'],1000,3)[0]>0
    sup+=s; con+=(not s) and hi<.05
g.sort(); print(f'reply={r} lost={m} n={N} mean gain={sum(g)/N:.4f} range90=[{g[int(.05*N)]:.3f},{g[int(.95*N)-1]:.3f}] contradicted={con/N:.2f} supported={sup/N:.2f} share<=-0.0328: {sum(x<=-.0328 for x in g)/N:.2f}')
