import sys;sys.path.insert(0,'/c')
import warnings;warnings.filterwarnings('ignore')
from lib import *
rng=np.random.default_rng(11);rows=load();ss=sessions(rows)
L=[np.log([r['dur'] for r in v]) for v in ss];hs=sorted({v[0]['home'] for v in ss});H=np.array([hs.index(v[0]['home']) for v in ss]);n=np.array([len(v) for v in ss])
N=np.array([np.sum((n-1)[H==h]) for h in range(10)]);W=np.sqrt(N);B=W.sum()
hm=lambda t:np.array([np.sum(((n-1)*t)[H==h])/N[h] for h in range(10)])
sg=signs(10)[:512].astype(float);fb=sg@W
def flip(x):
    a=W@x;fa=sg@(W*x);p=np.mean(np.abs(fa)>=abs(a)-1e-9)
    with np.errstate(all='ignore'): e=np.stack([(a-fa)/(B-fb),(a+fa)/(B+fb)])
    fx=np.abs(fb)>B-1e-9;return a/B,p,np.sort(np.where(fx,-np.inf,e.min(0)))[25],np.sort(np.where(fx,np.inf,e.max(0)))[-26]
ols=lambda y:np.polyfit(np.linspace(0,1,len(y)),y,1)[0]
x=hm(np.array([ols(y) for y in L]));pc=lambda v:round(100*(np.exp(v)-1),1)
k=int(N.argmin());keep=np.arange(10)!=k;print('smallest home calls-sessions',N[k],'pct',pc(x[k]));print('pct without it',pc((W[keep]@x[keep])/W[keep].sum()),[pc(v) for v in interval(x[keep],W[keep])])
g=np.log(1.25)
for nm in ('half up, half none','half up, half down'):
    R=[]
    for _ in range(1500):
        up=np.zeros(10);up[rng.permutation(10)[:5]]=1
        e=up if 'none' in nm else 2*up-1
        R.append(flip(hm(np.array([tau(rng.permutation(y)+g*e[h]*np.linspace(0,1,len(y))) for y,h in zip(L,H)]))))
    R=np.array(R);print(nm,'mean',R[:,0].mean(),'p<=.05',np.mean(R[:,1]<=.05),'called no shared 25%',np.mean((R[:,1]>.05)&(R[:,2]>-.25)&(R[:,3]<.25)))
