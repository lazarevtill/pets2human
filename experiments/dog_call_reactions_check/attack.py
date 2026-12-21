import csv,sys,re,json,math
from math import comb
import numpy as np
from scipy import stats,optimize
d=sys.argv[1]; rmd=open(d+'/MOESM4_ESM.rmd',encoding='utf-8').read(); ex=set(re.findall(r'filter\(name != "([^"]+)"\)',rmd))
f=lambda s: float(s.replace(',','.')) if s else math.nan
R=[]
for i,r in enumerate(csv.DictReader(open(d+'/MOESM1_ESM.csv',encoding='utf-8-sig',newline=''),delimiter='\t')):
    if r['name'] in ex: continue
    src='Dog' if r['species']=='Dog' else 'Chimp' if r['species']=='Chimpanzee' else ('Speech' if r['type']=='Speech' else 'HumanNV')
    R.append(dict(i=i,src=src,ctx=r['Context'][0],y=None if r['Initial_reaction']=='' else int(r['Initial_reaction']),al=f(r['Approach_latency']),wl=f(r['Withdrawal_latency']),ae=int(r['Approach_occurrence']),we=int(r['Withdrawal_occurrence']),sex=r['Sex'],age=f(r['Age']),snd=r['sound']))
SRC=['Dog','Chimp','HumanNV','Speech']; O=SRC[1:]
def glm(X,y):
    nl=lambda b:-(y*(X@b)-np.logaddexp(0,X@b)).sum()
    gr=lambda b:-X.T@(y-1/(1+np.exp(-X@b)))
    r=optimize.minimize(nl,np.zeros(X.shape[1]),jac=gr,method='BFGS',options={'gtol':1e-8}); return -r.fun,r.x
M=[r for r in R if r['y'] is not None]
def des(rows,terms): return np.array([[t(r) for t in terms] for r in rows],float)
def lr(rows,base,add):
    y=np.array([r['y'] for r in rows],float); a,_=glm(des(rows,base+add),y); b,_=glm(des(rows,base),y); return dict(LR=2*(a-b),df=len(add),p=stats.chi2.sf(2*(a-b),len(add)))
s_=[(lambda r,s=s:r['src']==s) for s in SRC]; A=lambda r:r['ctx']=='A'; P=lambda r:r['ctx']=='P'; D=lambda r:r['ctx']=='D'
dg=lambda g:(lambda r:g(r) and r['src']=='Dog')
print('== A. contrast')
print('joint 2df dog x context, common others:',lr(M,s_+[A,P],[dg(A),dg(P)]))
print('hostile contrast:',lr(M,s_+[A],[dg(A)]),'\nplay contrast:',lr(M,s_+[P],[dg(P)]),'\ndistress contrast:',lr(M,s_+[D],[dg(D)]))
print('full source x context 6df:',lr(M,s_+[A,P],[(lambda r,s=s,g=g:g(r) and r['src']==s) for s in SRC[:3] for g in (A,P)]))
N=[r for r in M if r['src']!='Dog']
print('among 3 others: ctx x source 4df:',lr(N,s_[1:]+[A,P],[(lambda r,s=s,g=g:g(r) and r['src']==s) for s in O[:2] for g in (A,P)]))
print('among 3 others: hostile x source 2df:',lr(N,s_[1:]+[A],[(lambda r,s=s:A(r) and r['src']==s) for s in O[:2]]))
print('others: any context effect common 2df:',lr(N,s_[1:],[A,P]))
print('dog, joint context effect 2df:',lr([r for r in M if r['src']=='Dog'],[lambda r:1],[A,P]))
# exact 2-df conditional
def T(s): return [(sum(r['y'] for r in M if r['src']==s and r['ctx']==c),sum(r['src']==s and r['ctx']==c for r in M)) for c in 'DAP']
def en(t):
    m=sum(a for a,_ in t); n=[k for _,k in t]
    return {(i,j):comb(n[0],i)*comb(n[1],j)*comb(n[2],m-i-j) for i in range(n[0]+1) for j in range(n[1]+1) if 0<=m-i-j<=n[2]}
def conv(a,b):
    o={}
    for (i,j),w in a.items():
        for (k,l),v in b.items(): o[(i+k,j+l)]=o.get((i+k,j+l),0)+w*v
    return o
def ex2(srcs):
    d=en(T('Dog')); o={(0,0):1}
    for s in srcs: o=conv(o,en(T(s)))
    x=(T('Dog')[0][0],T('Dog')[1][0]); S=(x[0]+sum(T(s)[0][0] for s in srcs),x[1]+sum(T(s)[1][0] for s in srcs))
    w={k:v*o.get((S[0]-k[0],S[1]-k[1]),0) for k,v in d.items()}; t=sum(w.values()); return sum(v for v in w.values() if v<=w[x])/t
print('exact conditional 2df p (probability order), all others:',ex2(O)); 
for drop in O: print('   without',drop,ex2([s for s in O if s!=drop]))
for s in O: print('   dog vs only',s,ex2([s]), 'hostile 1df LR',lr([r for r in M if r['src'] in('Dog',s)],[s_[0],s_[SRC.index(s)],A],[dg(A)])['p'])
NoCP=[r for r in M if not(r['src']=='Chimp' and r['ctx']=='P')]
print('without chimp play joint 2df:',lr(NoCP,s_+[A,P],[dg(A),dg(P)]))
print('agon vs distress only:',lr([r for r in M if r['ctx']!='P'],s_+[A],[dg(A)]),' agon vs play only:',lr([r for r in M if r['ctx']!='D'],s_+[A],[dg(A)]))
print('== B. random effects / recording sets')
def lo(s):
    t=T(s); a=t[0][0]+t[2][0]; n=t[0][1]+t[2][1]; b,m=t[1]; c=[a+.5,n-a+.5,b+.5,m-b+.5]; return math.log(c[0]*c[3]/c[1]/c[2]),sum(1/x for x in c)
L={s:lo(s) for s in SRC}; print({s:(round(v[0],3),round(math.sqrt(v[1]),3)) for s,v in L.items()})
th=np.array([L[s][0] for s in O]); v=np.array([L[s][1] for s in O]); w=1/v; mu=(w*th).sum()/w.sum(); Q=(w*(th-mu)**2).sum(); tau2=max(0,(Q-2)/(w.sum()-(w**2).sum()/w.sum()))
print('Q among others',Q,'p',stats.chi2.sf(Q,2),'DL tau',math.sqrt(tau2))
def z(tau):
    w=1/(v+tau**2); mu=(w*th).sum()/w.sum(); return (L['Dog'][0]-mu)/math.sqrt(1/w.sum()+L['Dog'][1]+tau**2)
for tau in (0,.25,.5,.75,1,1.5): print('  set SD',tau,'z',round(z(tau),2),'p',2*stats.norm.sf(z(tau)))
for a in (.01,.05): print('  tipping SD for p=',a,optimize.brentq(lambda t:2*stats.norm.sf(z(t))-a,0,10))
# profile-likelihood upper bound of tau from the three others
def ll(t,k): 
    V=v+t*t; m=(th/V).sum()/(1/V).sum(); return -.5*(np.log(V)+(th-m)**2/V).sum()-.5*math.log((1/V).sum())
g=np.linspace(0,8,8001); lls=np.array([ll(t,0) for t in g]); print('  REML tau',g[lls.argmax()],'95% upper (REML profile)',g[lls>=lls.max()-1.92].max())
print('  ranks: dog is highest of 4 log ORs -> smallest possible exchangeable-set p = 1/4 one-sided')
print('== C. latencies, Cox stratified by source (Efron)')
def cox(rows,lat,ev,terms,strat):
    X=des(rows,terms); t=np.array([r[lat] for r in rows]); e=np.array([r[ev] for r in rows]); st=np.array([strat(r) for r in rows])
    def nl(b):
        eta=X@b; ex=np.exp(eta); l=0
        for s in set(st):
            for u in np.unique(t[(st==s)&(e==1)]):
                dd=(st==s)&(e==1)&(t==u); rk=(st==s)&(t>=u); k=dd.sum(); l+=eta[dd].sum()-sum(math.log(ex[rk].sum()-j/k*ex[dd].sum()) for j in range(k))
        return -l
    r=optimize.minimize(nl,np.zeros(X.shape[1]),method='BFGS') if X.shape[1] else None
    return (-r.fun,r.x,r.hess_inv) if r is not None else (-nl(np.zeros(0)),None,None)
F=lambda r:r['ctx']!='A'
for lat,ev in (('al','ae'),('wl','we')):
    rs=[r for r in R if not math.isnan(r[lat])]
    a,b,V=cox(rs,lat,ev,[F,dg(F)],lambda r:r['src']); n,_,_=cox(rs,lat,ev,[F],lambda r:r['src']); se=math.sqrt(V[1,1])
    j,_,_=cox(rs,lat,ev,[A,P,dg(A),dg(P)],lambda r:r['src']); j0,_,_=cox(rs,lat,ev,[A,P],lambda r:r['src'])
    print(lat,'n',len(rs),'events',sum(r[ev] for r in rs),'HR nonag/ag dog %.2f others %.2f'%(math.exp(b[0]+b[1]),math.exp(b[0])),'ratio of HRs %.2f'%math.exp(b[1]),'LR p',stats.chi2.sf(2*(a-n),1),'joint 2df p',stats.chi2.sf(2*(j-j0),2))
print('== misc')
import statistics
idx={s:[r['i'] for r in R if r['src']==s] for s in SRC}
print('file row ranges by source',{s:(min(v),statistics.median(v),max(v)) for s,v in idx.items()})
print('distinct sound codes per cell',{(s,c):len({r['snd'] for r in R if r['src']==s and r['ctx']==c}) for s in SRC for c in 'DAP'})
