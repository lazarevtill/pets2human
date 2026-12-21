"""POST HOC. level/noise equalisation, background mixing, SNR gate, drops, pitch regression, cat-level tests."""
import sys; sys.path.insert(0,'/c')
from common import *; from pitch import *; import itertools
_,keep=load(); test,metric,_=split(keep); D_=Design(test); mc=[c['cat'] for c in metric]; P=D_.perms(5000,99)
core=lambda c:c['x'][4000:-4000]; hd=lambda c:np.r_[c['x'][:3200],c['x'][-3200:]]
sam=lambda t:D_.sex[t[0]][0]==D_.sex[t[1]][0]
def show(nm,Xt,Xm,ret=False):
    B=D_.block(Xt,whitener(Xm,mc)); r=D_.acc(B,perm=P); s=D_.acc(B,filt=sam,perm=P); p=lambda q:(q>=q[0]-1e-9).mean()
    print(f'{nm:50s} all {r[0]:.3f} p={p(r):.4f} | same-sex {s[0]:.3f} p={p(s):.4f}',flush=True); return B
def arm(f): return np.array([f(c) for c in test]),np.array([f(c) for c in metric])
rng=np.random.default_rng(5)
def eq(c,snr=None):
    v=core(c); v=(v-v.mean())/v.std()*1000
    if snr is not None: v=v+rng.normal(0,1000*10**(-snr/20),len(v))
    return np.r_[summ(ceps(v)),np.log(len(v)/8000)]
show('c0 plan',*arm(lambda c:vocal(c['x'])))
show('c1 every core scaled to the same RMS',*arm(eq))
show('c2 same RMS + white noise at 20 dB SNR',*arm(lambda c:eq(c,20)))
show('c3 same RMS + white noise at 10 dB SNR',*arm(lambda c:eq(c,10)))
# mix core with handle noise (looped) from a different cat, own handle scaled away: added at 1x and at 4x its own level, and at fixed 15 dB SNR
def mix(c,pool,how):
    o=pool[rng.integers(len(pool))]
    while o['cat']==c['cat']: o=pool[rng.integers(len(pool))]
    v=core(c); h=hd(o); h=h-h.mean(); h=np.resize(h,len(v))
    g=how if how!='15dB' else v.std()*10**(-15/20)/max(h.std(),1e-9)
    y=v+g*h; return np.r_[summ(ceps(y)),np.log(len(v)/8000)]
for how in (1,4,'15dB'):
    show(f'c4 mixed with other cat\'s handles, gain {how}',np.array([mix(c,test,how) for c in test]),np.array([mix(c,metric,how) for c in metric]))
def gate(c,db):
    v=core(c); v=v-v.mean(); fr=lambda x:10*np.log10((frames(x)**2).mean(1)+1e-9); e=fr(v); h=c['x']; ref=np.median(np.r_[fr(h[:3200]),fr(h[-3200:])]); k=ceps(v); q=e>ref+db
    return (summ(k[q]) if q.sum()>=5 else np.full(25,np.nan)),q.mean()
for db in (20,30):
    A=[gate(c,db) for c in test];M=[gate(c,db) for c in metric]; Xt=np.array([a[0] for a in A]);Xm=np.array([a[0] for a in M]); mis=int(np.isnan(Xt[:,0]).sum())
    med=np.nanmean(Xm,0);Xt=np.where(np.isnan(Xt),med,Xt);Xm=np.where(np.isnan(Xm),med,Xm)
    show(f'c5 only frames >{db} dB above own handles (missing {mis}, kept {np.mean([a[1] for a in A]):.2f})',Xt,Xm)
# d. drops
V=np.load('/c/feat_vocal.npz');H=np.load('/c/feat_handles.npz');Bv=D_.block(V['Xt'],whitener(V['Xm'],mc));Bh=D_.block(H['Xt'],whitener(H['Xm'],mc))
_,pv,_=D_.acc(Bv,detail=True);_,ph,_=D_.acc(Bh,detail=True); pv={k:v[0] for k,v in pv.items()};ph={k:v[0] for k,v in ph.items()}
rows=[]
for d in itertools.combinations(range(10),2):
    f=lambda t:not({t[0],t[1]}&set(d)); a=D_.acc(Bv,filt=f,perm=P);b=D_.acc(Bh,filt=f,perm=P); dl=a-b; rows.append((a[0],b[0],dl[0],(a>=a[0]-1e-9).mean(),(dl>=dl[0]-1e-9).mean(),d))
r=np.array([x[:5] for x in rows]); print('d drop every 2 cats (45): vocal min/max',r[:,0].min().round(3),r[:,0].max().round(3),'delta min',r[:,2].min().round(3),'worst p1',r[:,3].max(),'worst p2',r[:,4].max(),'dropping C%02d,C%02d'%tuple(c+1 for c in rows[int(r[:,4].argmax())][5]))
f=lambda t:t[1]<8; a=D_.acc(Bv,filt=f,perm=P);b=D_.acc(Bh,filt=f,perm=P);dl=a-b; print('d cats with >=10 clips: vocal',a[0].round(3),(a>=a[0]-1e-9).mean(),'handles',b[0].round(3),'delta',dl[0].round(3),(dl>=dl[0]-1e-9).mean())
print('pairs of cats with vocal accuracy >.5 / =.5 / <.5:',[sum(np.sign(v-.5)==s for v in pv.values()) for s in(1,0,-1)])
# e. pitch regressed out
Q=np.load('/c/feat_pitch.npz')
def resid(Xt,Xm,Ct,Cm):
    A=np.c_[np.ones(len(Cm)),Cm]; b=np.linalg.lstsq(A,Xm,rcond=None)[0]; return Xt-np.c_[np.ones(len(Ct)),Ct]@b,Xm-A@b
def rq(p): m=p[:,0]; return np.c_[m,m**2]
show('e1 median pitch (quadratic) regressed out, metric fit',*resid(V['Xt'],V['Xm'],rq(Q['Xt']),rq(Q['Xm'])))
At=np.c_[np.ones(187),rq(Q['Xt'])]; show('e2 same, fitted on the test clips themselves',V['Xt']-At@np.linalg.lstsq(At,V['Xt'],rcond=None)[0],V['Xm'])
At=np.c_[np.ones(187),rq(Q['Xt']),Q['Xt'][:,1:]]; show('e3 all pitch features + duration regressed out',V['Xt']-At@np.linalg.lstsq(At,V['Xt'],rcond=None)[0],V['Xm'])
L=lambda X:X
lt=np.array([20*np.log10(core(c).std()+1) for c in test])[:,None];lm=np.array([20*np.log10(core(c).std()+1) for c in metric])[:,None]
show('e4 loudness (quadratic) regressed out',*resid(V['Xt'],V['Xm'],np.c_[lt,lt**2],np.c_[lm,lm**2]))
# cat-level alternative tests
from scipy.stats import t as T
def jk(v):
    lo=np.array([np.mean([x for k,x in v.items() if c not in k]) for c in range(10)]); th=np.mean(list(v.values())); return th,np.sqrt(.9*((lo-lo.mean())**2).sum())
for nm,v,h0 in(('vocal',pv,.5),('delta',{k:pv[k]-ph[k] for k in pv},0)):
    th,se=jk(v); print('cat-level jackknife t',nm,round(th,3),'t',round((th-h0)/se,2),'one-sided p',round(float(T.sf((th-h0)/se,9)),4))
