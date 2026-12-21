import sys;sys.path.insert(0,'/c')
import warnings;warnings.filterwarnings('ignore')
import lib;from lib import *
rng=np.random.default_rng(20261221);out={}
# --- explain background difference: remove each edge's mean first
fp=lib.frames_power
lib.frames_power=lambda x,w=200,h=80:fp(x-x.mean(),w,h)
rm=load();out['bg_mean_removed']=run(sessions(rm),'bg');lib.frames_power=fp
rows=load();ss=sessions(rows)
L=[np.log([r['dur'] for r in v]) for v in ss];homes=sorted({v[0]['home'] for v in ss});H=np.array([homes.index(v[0]['home']) for v in ss])
n=np.array([len(v) for v in ss]);W=np.sqrt(np.array([np.sum((n-1)[H==h]) for h in range(10)]))
def hm(t): return np.array([np.sum(((n-1)*t)[H==h])/np.sum((n-1)[H==h]) for h in range(10)])
sg=signs(10)[:512].astype(float);fb=sg@W;B=W.sum()
def flip(x):
    a=W@x;fa=sg@(W*x);p=np.mean(np.abs(fa)>=abs(a)-1e-9)
    with np.errstate(all='ignore'): e=np.stack([(a-fa)/(B-fb),(a+fa)/(B+fb)])
    fx=np.abs(fb)>B-1e-9;lo=np.sort(np.where(fx,-np.inf,e.min(0)));hi=np.sort(np.where(fx,np.inf,e.max(0)))
    return a/B,p,lo[25],hi[-26]
obs=np.array([tau(y) for y in L]);out['fast_check']=flip(hm(obs))
def summ(R):
    R=np.array(R);p=R[:,1];inside=(p>.05)&(R[:,2]>-.25)&(R[:,3]<.25)
    return dict(mean_tau=float(R[:,0].mean()),power05=float(np.mean(p<=.05)),power01=float(np.mean(p<=.01)),called_no25=float(inside.mean()))
# --- Challenge 1: plant first-to-last change into REAL durations
N=1500;out['plant']={}
for pc in (0,.16,.25,.35,-.2):
    g=np.log(1+pc);A=[];C=[]
    for _ in range(N):
        t=np.array([tau(rng.permutation(y)+g*np.linspace(0,1,len(y))) for y in L]);A.append(flip(hm(t)))
        f=rng.random(10)<.5   # keep the real order, reverse whole households at random (keeps real heterogeneity)
        t=np.array([tau((y[::-1] if f[h] else y)+g*np.linspace(0,1,len(y))) for y,h in zip(L,H)]);C.append(flip(hm(t)))
    out['plant'][str(pc)]=dict(shuffled=summ(A),household_reversal=summ(C))
out['plant_on_observed']={str(pc):flip(hm(np.array([tau(y+np.log(1+pc)*np.linspace(0,1,len(y))) for y in L]))) for pc in (.25,-.2)}
sd=np.array([y.std(ddof=1) for y in L]);out['within_sd_quartiles']=np.quantile(sd,[0,.25,.5,.75,1]).tolist()
# --- Challenge 2: heterogeneity against within-session shuffles
var=2*(2*n+5)/(9*n*(n-1.));hv=np.array([np.sum((((n-1)**2)*var)[H==h])/np.sum((n-1)[H==h])**2 for h in range(10)])
def Q(t):
    x=hm(t);m=np.sum(x/hv)/np.sum(1/hv);return np.sum((x-m)**2/hv),np.sum(t*t/var),np.sum(x*x/hv)
q=np.array(Q(obs));M=6000;cnt=np.zeros(3);null=np.zeros(3)
for _ in range(M):
    z=np.array(Q(np.array([tau(rng.permutation(y)) for y in L])));cnt+=z>=q-1e-9;null+=z/M
out['heterogeneity']=dict(names=['household spread','session magnitude','household magnitude'],obs=q.tolist(),null=null.tolist(),p=((cnt+1)/(M+1)).tolist())
z=hm(obs)/np.sqrt(hv);out['home_z']=np.round(np.sort(z),2).tolist()
# leave one home out
out['loo']=[]
for h in range(10):
    k=np.arange(10)!=h;x=hm(obs)[k];out['loo'].append([float((W[k]*x).sum()/W[k].sum()),pval(x,W[k]),*interval(x,W[k])])
# --- background: size of the rise and its link to duration inside sessions
bg=[np.array([r['bg'] for r in v]) for v in ss]
sl=np.array([np.polyfit(np.linspace(0,1,len(b)),b,1)[0] for b in bg]);out['bg_db_first_to_last']=float(W@hm(sl)/B)
def taub(a,b):
    i,j=np.triu_indices(len(a),1);return np.mean(np.sign(a[j]-a[i])*np.sign(b[j]-b[i]))
out['tau_bg_duration']=flip(hm(np.array([taub(a,b) for a,b in zip(bg,L)])))
t15=[np.log([r['t15'] for r in v]) for v in ss];out['tau_bg_t15_allclips']=flip(hm(np.array([taub(a,b) for a,b in zip(bg,t15)])))
c=lambda z:np.concatenate([v-v.mean() for v in z]);s=(c(bg)@c(L))/(c(bg)@c(bg));out['logdur_per_db']=float(s)
out['primary_after_bg_adjust']=flip(hm(np.array([tau(y-s*b) for y,b in zip(L,bg)])))
json.dump(out,open('/c/stage3.json','w'),indent=1,default=float);print(json.dumps(out,indent=1,default=float))
