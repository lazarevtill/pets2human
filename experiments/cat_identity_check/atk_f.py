"""POST HOC. Null calibration with real residuals and real-size (and larger) cat-day effects, no stable cat cue."""
import sys; sys.path.insert(0,'/c')
from common import *; from multiprocessing import Pool
_,keep=load(); test,metric,_=split(keep); D_=Design(test); mc=[c['cat'] for c in metric]
z={}
for a in('vocal','handles'):
    q=np.load(f'/c/feat_{a}.npz'); z[a]=q['Xt']@whitener(q['Xm'],mc)
mem=D_.member; nb=np.bincount(mem); cell=np.array([D_.cells.index(b[:2]) for b in D_.blocks]); cat=np.array([b[2] for b in D_.blocks]); ses=np.array([b[1] for b in D_.blocks])
RES={};BB={}
for a,q in z.items():
    B=np.array([q[mem==b].mean(0) for b in range(49)]); RES[a]=q-B[mem]
    c=B-np.array([B[cell==k].mean(0) for k in range(9)])[cell]; BB[a]=c*np.sqrt(49/40)     # ALL real between-block spread incl. cat differences
def one(arg):
    seed,rho,scale,hetero=arg; rng=np.random.default_rng([8,seed]); means={}
    g1=rng.normal(size=(49,49)); day=rng.normal(size=(10,4,49)); 
    if hetero: hs=np.exp(rng.normal(0,.5,10))
    else: hs=np.ones(10)
    w=np.sqrt(1-rho)*g1+np.sqrt(rho)*day[cat,ses]            # weights over blocks: Gaussian with the real covariance
    sg=rng.permutation(187)
    for a in z:
        own=w if a=='vocal' else (w+rng.normal(size=(49,49)))/np.sqrt(2)
        eff=scale*hs[cat][:,None]*(own@BB[a])/np.sqrt(49)
        clips=eff[mem]+RES[a][sg]*np.sqrt(187/138)
        means[a]=np.array([clips[mem==b].mean(0) for b in range(49)])
    P=D_.perms(500,int(rng.integers(2**31))); v=D_.acc(means['vocal'],perm=P);h=D_.acc(means['handles'],perm=P);d=v-h
    p1=(v>=v[0]-1e-9).mean();p2=(d>=d[0]-1e-9).mean(); return v[0],p1,p2,max(p1,p2)
if __name__=='__main__':
    with Pool(4) as pool:
        for rho in(0,.5,1):
            for sc,he in((1,0),(2,0),(1,1)):
                r=np.array(pool.map(one,[(i,rho,sc,he) for i in range(1500)],25))
                print(f'day-shared {rho} scale {sc} cat-specific spread {he}: mean vocal {r[:,0].mean():.3f} SD {r[:,0].std():.3f} max {r[:,0].max():.3f} P(vocal>=.871) {np.mean(r[:,0]>=.8712):.4f} | p1<=.05 {np.mean(r[:,1]<=.05):.3f} <=.01 {np.mean(r[:,1]<=.01):.3f} | primary <=.05 {np.mean(r[:,3]<=.05):.3f} <=.01 {np.mean(r[:,3]<=.01):.3f}',flush=True)
