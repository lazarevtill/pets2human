import sys,numpy as np
sys.path.insert(0,'/c'); import challenge as c
from core import *; from multiprocessing import Pool
y,g,blk=c.y,c.g,c.blk
def blocknull(s):
    r=np.random.default_rng([99,s]); yy=c.shuf(r); f=np.zeros(len(y),int)
    for k,(_,te) in enumerate(c.StratifiedGroupKFold(11,shuffle=True,random_state=s).split(c.XV,yy,blk)): f[te]=k
    return [float(mf1(cm(yy,cv(X,yy,f)[0]))) for X in (c.XV,c.XH)]
if __name__=='__main__':
    f=c.matched(y,np.random.default_rng(1)); print('matched table equal',all((np.bincount(y[f==h],minlength=3)==np.bincount(y[g==h],minlength=3)).all() for h in range(11)),'moved',(f!=g).mean().round(3))
    with Pool(8) as p: N=np.array(p.map(blocknull,range(1000)))
    obs=np.array([.4599,.4421]); print('random-block split, block labels permuted: mean',N.mean(0).round(4),'p95',np.percentile(N,95,axis=0).round(4),'p',((1+(N>=obs).sum(0))/1001).round(4))
    k=g!=0; r=np.random.default_rng(3); yy,gg=y[k],g[k]; s=[]
    for _ in range(2000):
        q=np.zeros(len(yy),int)
        for h in np.unique(gg): q[gg==h]=r.choice(3,size=(gg==h).sum(),p=np.bincount(yy[gg!=h],minlength=3)/(gg!=h).sum())
        s.append(mf1(cm(yy,q)))
    print('prior ref without largest household',np.mean(s).round(4))
