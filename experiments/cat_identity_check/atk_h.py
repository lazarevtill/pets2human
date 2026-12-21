"""POST HOC. Can the hardware/noise-floor fingerprint tell recordings apart at all? Same block, split halves, vs other session."""
import sys; sys.path.insert(0,'/c')
from common import *; import itertools
_,keep=load(); test,metric,_=split(keep); D_=Design(test); mc=[c['cat'] for c in metric]; num=np.array([c['n'] for c in test]); P=D_.perms(5000,99)
def floor(c):
    F=frames(c['x']);e=(F**2).sum(1);F=F[e<=np.quantile(e,.1)];S=np.log((np.abs(np.fft.rfft(F,256))**2).mean(0)+1)[1:-1]
    h=np.r_[c['x'][:3200],c['x'][-3200:]]; return np.r_[[S[i:i+6].mean() for i in range(0,126,6)],(h==0).mean(),h.mean(),np.log(h.std()+1)]
Xt=np.array([floor(c) for c in test]);Xm=np.array([floor(c) for c in metric]);W=whitener(Xm,mc);z=Xt@W
H={}
for b,k in enumerate(D_.blocks):
    ix=np.flatnonzero(D_.member==b);ix=ix[np.argsort(num[ix])]
    if len(ix)>1:H[k]=(z[ix[:len(ix)//2]].mean(0),z[ix[len(ix)//2:]].mean(0))
def acc(H):
    pr=collections.defaultdict(list)
    for a,b in itertools.combinations(sorted(H),2):
        if a[:2]==b[:2]: pr[a[2],b[2]].append(((H[a][0]-H[b][0])@(H[a][1]-H[b][1]))>0)
    return np.mean([np.mean(v) for v in pr.values()])
rng=np.random.default_rng(0);o=acc(H);null=[]
for _ in range(2000):
    G=dict(H)
    for u in D_.cells:
        k=[q for q in H if q[:2]==u];pi=rng.permutation(len(k))
        for i,q in enumerate(k):G[q]=(H[q][0],H[k[pi[i]]][1])
    null.append(acc(G))
r=D_.acc(D_.block(Xt,W),perm=P);print('fingerprint same block, first vs second half',round(o,3),'p',np.mean(np.r_[o,null]>=o-1e-9).round(4),'| other session',r[0].round(3),(r>=r[0]-1e-9).mean())
