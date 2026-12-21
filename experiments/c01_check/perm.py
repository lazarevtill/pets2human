import sys,json,numpy as np
sys.path.insert(0,'/c'); from core import *
from multiprocessing import Pool
z=np.load('/c/feat.npz'); XV,XH,y,g,cat,ses=[z[k] for k in ('XV','XH','y','g','cat','ses')]
blk=np.unique(np.c_[g,cat,y,ses],axis=0,return_inverse=True)[1].ravel(); nb=blk.max()+1
bl=np.array([y[blk==b][0] for b in range(nb)]); bg=np.array([g[blk==b][0] for b in range(nb)])
def one(s):
    r=np.random.default_rng([20261221,s]); l=bl.copy()
    for h in np.unique(bg): i=np.where(bg==h)[0]; l[i]=r.permutation(l[i])
    yy=l[blk]; return [float(mf1(cm(yy,cv(X,yy,g)[0]))) for X in (XV,XH)]
if __name__=='__main__':
    with Pool(8) as p: N=np.array(p.map(one,range(1000),chunksize=5))
    J=json.load(open('/c/replay.json')); o=dict(blocks=int(nb))
    for i,a in enumerate(('vocal','handles')):
        obs=J['main'][a]['mf1']; o[a]=dict(obs=obs,null_mean=float(N[:,i].mean()),null95=float(np.percentile(N[:,i],95)),p=float((1+(N[:,i]>=obs-1e-12).sum())/1001))
    J['permutation']=o; J['background_informative']=bool(J['main']['handles_ci_above_prior'] and o['handles']['p']<.05)
    json.dump(J,open('/c/replay.json','w'),indent=1); print(o)
