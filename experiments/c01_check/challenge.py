# POST HOC. Same features, classifier, scaling as the plan; only the split (C1) or a per-cat centring (C2) changes.
import sys,json,numpy as np
sys.path.insert(0,'/c'); from core import *
from multiprocessing import Pool
from sklearn.model_selection import StratifiedGroupKFold
z=np.load('/c/feat.npz'); XV,XH,y,g,cat,ses=[z[k] for k in ('XV','XH','y','g','cat','ses')]
blk=np.unique(np.c_[g,cat,y,ses],axis=0,return_inverse=True)[1].ravel(); nb=blk.max()+1
bl=np.array([y[blk==b][0] for b in range(nb)]); bg=np.array([g[blk==b][0] for b in range(nb)])
W=np.random.default_rng(20261221).multinomial(11,np.ones(11)/11,size=10000); PR=0.3246
hc=lambda yy,p: np.stack([cm(yy[g==h],p[g==h]) for h in range(11)])
def matched(yy,r):  # shuffle household ids among clips of the same label: same fold x label table as LOHO
    f=g.copy()
    for c in range(3): i=np.where(yy==c)[0]; f[i]=f[r.permutation(i)]
    return f
def shuf(r):
    l=bl.copy()
    for h in range(11): i=np.where(bg==h)[0]; l[i]=r.permutation(l[i])
    return l[blk]
def cen(X):
    X=X.copy()
    for c in np.unique(cat): X[cat==c]-=X[cat==c].mean(0)
    return X
CV_,CH_=cen(XV),cen(XH)
def job(a):
    kind,s=a; r=np.random.default_rng([99,s]); yy=y; XX=(XV,XH)
    if kind=='clip': f=matched(y,r)
    if kind=='clipnull': yy=shuf(r); f=matched(yy,r)
    if kind=='block':
        f=np.zeros(len(y),int)
        for k,(_,te) in enumerate(StratifiedGroupKFold(11,shuffle=True,random_state=s).split(XV,y,blk)): f[te]=k
    if kind=='centnull': yy=shuf(r); f=g; XX=(CV_,CH_)
    return np.stack([hc(yy,cv(X,yy,f)[0]) for X in XX])
q=lambda b:[round(float(v),4) for v in np.percentile(b,[2.5,97.5])]
def summ(T,base=None):  # T: reps x 2 x 11 x 3 x 3
    pt=mf1(T.sum(2)); B=np.stack([mf1(np.einsum('dh,ahij->daij',W,t)) for t in T]).mean(0)
    o=dict(vocal=round(float(pt[:,0].mean()),4),handles=round(float(pt[:,1].mean()),4),delta=round(float((pt[:,0]-pt[:,1]).mean()),4),
      vocal_ci=q(B[:,0]),handles_ci=q(B[:,1]),delta_ci=q(B[:,0]-B[:,1]),rep_range_v=q(pt[:,0]),rep_range_h=q(pt[:,1]))
    if base is not None: o['minus_LOHO_vocal']=[round(float(pt[:,0].mean()-mf1(base[0].sum(0))),4),q(B[:,0]-BB[:,0])]; o['minus_LOHO_handles']=[round(float(pt[:,1].mean()-mf1(base[1].sum(0))),4),q(B[:,1]-BB[:,1])]
    return o
if __name__=='__main__':
    L=np.stack([hc(y,cv(X,y,g)[0]) for X in (XV,XH)]); BB=mf1(np.einsum('dh,ahij->daij',W,L))
    out=dict(LOHO=summ(L[None]))
    out['leave_one_cat_out']=summ(np.stack([hc(y,cv(X,y,cat)[0]) for X in (XV,XH)])[None],L)
    C=np.stack([hc(y,cv(X,y,g)[0]) for X in (CV_,CH_)]); out['LOHO_percat_centred']=summ(C[None],L)
    with Pool(8) as p:
        T=np.array(p.map(job,[('clip',s) for s in range(200)])); out['random_clip_matched']=summ(T,L)
        out['random_blocks']=summ(np.array(p.map(job,[('block',s) for s in range(200)])),L)
        N=mf1(np.array(p.map(job,[('clipnull',s) for s in range(200)])).sum(2)); obs=mf1(T.sum(2)).mean(0)
        out['random_clip_with_blocklabels_permuted']=dict(mean=N.mean(0).round(4).tolist(),p95=np.percentile(N,95,axis=0).round(4).tolist(),max=N.max(0).round(4).tolist(),p=((1+(N>=obs).sum(0))/201).round(4).tolist())
        N=mf1(np.array(p.map(job,[('centnull',s) for s in range(1000)])).sum(2)); obs=mf1(C.sum(1))
        out['centred_null']=dict(mean=N.mean(0).round(4).tolist(),p=((1+(N>=obs).sum(0))/1001).round(4).tolist())
    cs={}; [cs.setdefault((cat[blk==b][0],bl[b]),[]).append(b) for b in range(nb)]
    out['cat_situation_pairs']=len(cs); out['pairs_with_2plus_sessions']=sum(len(v)>1 for v in cs.values())
    json.dump(out,open('/c/challenge.json','w'),indent=1)
    for k,v in out.items(): print(k,v)
