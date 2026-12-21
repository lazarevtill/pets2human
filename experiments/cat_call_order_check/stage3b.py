import sys;sys.path.insert(0,'/c')
import warnings;warnings.filterwarnings('ignore')
from lib import *
from math import exp
rng=np.random.default_rng(7);rows=load();ss=sessions(rows)
def sess_test(ss,meas='dur',M=6000):
    Y=[np.array([r[meas] for r in v]) for v in ss];n=np.array([len(y) for y in Y]);var=2*(2*n+5)/(9*n*(n-1.))
    t=np.array([tau(y) for y in Y]);z=t/np.sqrt(var);q=(z**2).sum()
    c=sum(sum(tau(rng.permutation(y))**2/v for y,v in zip(Y,var))>=q-1e-9 for _ in range(M))
    return dict(sessions=len(Y),q=float(q),p=(c+1)/(M+1),up=int((z>1.96).sum()),down=int((z<-1.96).sum())),z
r,z=sess_test(ss);print('dur all',r)
o=np.argsort(-abs(z));print('top sessions z,n,ctx',[(round(z[i],2),len(ss[i]),ss[i][0]['ctx']) for i in o[:6]])
for d in (1,2): print('drop top',d,sess_test([s for i,s in enumerate(ss) if i not in o[:d]])[0])
print('t15',sess_test(sessions([r for r in rows if r['gap']>=20]),'t15')[0])
for c in 'BFI': print(c,sess_test([s for s in ss if s[0]['ctx']==c])[0])
# lag-1 serial dependence of log duration after within-session centring, against shuffles
def lag(Y): return sum(((y-y.mean())[1:]*(y-y.mean())[:-1]).sum() for y in Y)/sum(((y-y.mean())**2).sum() for y in Y)
Y=[np.log([r['dur'] for r in v]) for v in ss];o1=lag(Y);nul=np.array([lag([rng.permutation(y) for y in Y]) for _ in range(4000)]);print('lag1',o1,nul.mean(),(np.sum(nul>=o1)+1)/4001)
# percent scale: household slopes, robustness
def slopes(ss,stat):
    a=collections.defaultdict(list)
    for v in ss: a[v[0]['home']].append((stat(np.log([r['dur'] for r in v])),len(v)-1))
    x=np.array([np.average([b for b,_ in q],weights=[w for _,w in q]) for q in a.values()]);w=np.sqrt([sum(w for _,w in q) for q in a.values()]);return x,w
ols=lambda y:np.polyfit(np.linspace(0,1,len(y)),y,1)[0]
def sen(y):
    p=np.linspace(0,1,len(y));i,j=np.triu_indices(len(y),1);return np.median((y[j]-y[i])/(p[j]-p[i]))
pc=lambda v:round(100*(exp(v)-1),1)
sd=np.array([np.std(np.log([r['dur'] for r in v]),ddof=1) for v in ss]);k=int(sd.argmax());print('widest session n',len(ss[k]),'sd',sd[k],'order z',z[k])
for nm,S_,f in (('ols',ss,ols),('sen',ss,sen),('ols minus widest',[s for i,s in enumerate(ss) if i!=k],ols)):
    x,w=slopes(S_,f);lo,hi=interval(x,w);print(nm,'pct',pc((w@x)/w.sum()),pc(lo),pc(hi),'p',pval(x,w),'homes pct',[pc(v) for v in np.sort(x)])
