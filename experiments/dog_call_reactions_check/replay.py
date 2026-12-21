import csv, sys, re, json, math, statistics
from fractions import Fraction
from math import comb
import numpy as np
from scipy import stats, optimize
d=sys.argv[1]
rmd=open(d+'/MOESM4_ESM.rmd',encoding='utf-8').read()
ex=set(re.findall(r'filter\(name != "([^"]+)"\)',rmd)); assert len(ex)==1
raw=list(csv.DictReader(open(d+'/MOESM1_ESM.csv',encoding='utf-8-sig',newline=''),delimiter='\t'))
rm=[r for r in raw if r['name'] in ex]
rows=[r for r in raw if r['name'] not in ex]
out={'raw_rows':len(raw),'removed':len(rm),'removed_age_missing':[r['Age']=='' for r in rm],'n':len(rows)}
for r in rows:
    r['age']=float(r['Age'].replace(',','.'))
    r['src']='Dog' if r['species']=='Dog' else 'Chimp' if r['species']=='Chimpanzee' else ('Speech' if r['type']=='Speech' else 'HumanNV')
    r['y']=None if r['Initial_reaction']=='' else int(r['Initial_reaction'])
SRC=['Dog','Chimp','HumanNV','Speech']; CTX=['Distress','Agonistic','Play/Comfort']
# consistency of columns
bad=0
for r in rows:
    if r['y'] is not None:
        a,w=int(r['Approach_occurrence']),int(r['Withdrawal_occurrence'])
        if (r['y']==1)!=(a==1) or (r['y']==0)!=(w==1): bad+=1
        la,lw=float(r['Approach_latency'].replace(',','.')),float(r['Withdrawal_latency'].replace(',','.'))
    if (r['Motivation']=='Hostile')!=(r['Context']=='Agonistic') or (r['Valence']=='Positive')!=(r['Context']=='Play/Comfort'): bad+=1
out['inconsistent_rows']=bad
out['cells']={s:{c:{'n':sum(r['src']==s and r['Context']==c for r in rows),
  'toward':sum(r['src']==s and r['Context']==c and r['y']==1 for r in rows),
  'away':sum(r['src']==s and r['Context']==c and r['y']==0 for r in rows),
  'none':sum(r['src']==s and r['Context']==c and r['y'] is None for r in rows)} for c in CTX} for s in SRC}

def coef(tables):
    # each table (a,n1,b,n0): a successes of n1 in the "exposed" group, b of n0. returns dict k->ways
    d={0:1}
    for a,n1,b,n0 in tables:
        m=a+b; e={}
        for k0,w0 in d.items():
            for k in range(max(0,m-n0),min(n1,m)+1):
                e[k0+k]=e.get(k0+k,0)+w0*comb(n1,k)*comb(n0,m-k)
        d=e
    return d
def exact(dog,oth):
    A=coef(dog);B=coef(oth); x0=sum(t[0] for t in dog); s=x0+sum(t[0] for t in oth)
    w={x:A[x]*B[s-x] for x in A if s-x in B}
    T=sum(w.values()); lo=Fraction(sum(v for x,v in w.items() if x<=x0),T); hi=Fraction(sum(v for x,v in w.items() if x>=x0),T)
    p=min(1.0,2*float(min(lo,hi)))
    xs=np.array(sorted(w)); lw=np.array([math.log(w[x]) for x in xs])
    def pr(b):
        z=lw+b*xs; z=z-z.max(); q=np.exp(z); return q/q.sum()
    root=lambda f: optimize.brentq(f,-40,40,xtol=1e-13)
    est=None; L=0.0; U=math.inf
    if x0>xs[0]: L=math.exp(root(lambda b: pr(b)[xs>=x0].sum()-.025))
    if x0<xs[-1]: U=math.exp(root(lambda b: pr(b)[xs<=x0].sum()-.025))
    if xs[0]<x0<xs[-1]: est=math.exp(root(lambda b:(pr(b)*xs).sum()-x0))
    pn=pr(0.0); o=pn[list(xs).index(x0)]
    return {'x':x0,'s':s,'support':[int(xs[0]),int(xs[-1])],'ratio':est,'lo':L,'hi':U,'p':p,'one_sided_upper':float(hi),'one_sided_lower':float(lo),
            'p_mid':min(1.0,2*(min(float(lo),float(hi))-.5*o)),'p_point_prob':float(pn[pn<=o*(1+1e-9)].sum())}
def tabs(rs,exposed,nomove=None,strat=None):
    # exposed: function row->bool
    g={}
    for r in rs:
        y=r['y'] if r['y'] is not None else nomove
        if y is None: continue
        k=(r['src'],)+((strat(r)) if strat else ())
        t=g.setdefault(k,[0,0,0,0])
        if exposed(r): t[0]+=y; t[1]+=1
        else: t[2]+=y; t[3]+=1
    return g
def run(rs,exposed,**k):
    g=tabs(rs,exposed,**k)
    return exact([t for a,t in g.items() if a[0]=='Dog'],[t for a,t in g.items() if a[0]!='Dog'])
nonag=lambda r:r['Context']!='Agonistic'; pos=lambda r:r['Context']=='Play/Comfort'
g=tabs(rows,nonag); out['tables_[nonag_app,nonag_n,ag_app,ag_n]']={k[0]:v for k,v in g.items()}
OR=lambda t:(t[0]*(t[3]-t[2]))/((t[1]-t[0])*t[2])
out['sample_OR']={k[0]:OR(t) for k,t in g.items()}
ot=[sum(t[i] for k,t in g.items() if k[0]!='Dog') for i in range(4)]
out['others_collapsed']={'t':ot,'OR':OR(ot)}
out['primary']=run(rows,nonag)
# CMLE common OR in others & dog
def cond_common(ts):
    A=coef(ts); x0=sum(t[0] for t in ts); xs=np.array(sorted(A)); lw=np.array([math.log(A[x]) for x in xs])
    def f(b):
        z=lw+b*xs; q=np.exp(z-z.max()); return (q/q.sum()*xs).sum()-x0
    return math.exp(optimize.brentq(f,-30,30))
out['cond_OR_dog']=cond_common([g[('Dog',)]]); out['cond_OR_others']=cond_common([t for k,t in g.items() if k[0]!='Dog'])
# rates
def wil(x,n,z=stats.norm.ppf(.975)):
    p=x/n; c=(p+z*z/(2*n))/(1+z*z/n); h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n); return p,c-h,c+h
def newc(t):
    p1,l1,u1=wil(t[0],t[1]); p0,l0,u0=wil(t[2],t[3]); d=p1-p0
    return {'r_nonag':p1,'r_ag':p0,'d':d,'lo':d-math.hypot(p1-l1,u0-p0),'hi':d+math.hypot(u1-p1,p0-l0)}
a=newc(g[('Dog',)]); b=newc(ot); dd=a['d']-b['d']
out['rates']={'dog':a,'others_pooled':b,'diff_of_diff':{'d':dd,'lo':dd-math.hypot(a['d']-a['lo'],b['hi']-b['d']),'hi':dd+math.hypot(a['hi']-a['d'],b['d']-b['lo'])}}
# check1
out['check1']={'positive_vs_negative':run(rows,pos),'primary_p_doubled':min(1,2*out['primary']['p'])}
# check2
c2={}
for s in SRC:
    for c in CTX:
        if (s,c)==('Dog','Agonistic'): continue
        rs=[r for r in rows if not (r['src']==s and (r['Context']==c or c=='Agonistic'))]
        c2[f'drop {s} {c}']=run(rs,nonag)
c2['nonmovers as not approach']=run(rows,nonag,nomove=0)
out['check2']=c2
med=statistics.median(r['age'] for r in rows); medm=statistics.median(r['age'] for r in rows if r['y'] is not None)
out['check3']={'median_237':med,'median_movers':medm,'res':run(rows,nonag,strat=lambda r:(r['Sex'],r['age']>med))}
# check4
def logor(t): 
    a,b,c,e=t[0]+.5,t[1]-t[0]+.5,t[2]+.5,t[3]-t[2]+.5; return math.log(a*e/(b*c))
L={k[0]:logor(t) for k,t in g.items()}; o=np.array([L[s] for s in SRC[1:]])
se=o.std(ddof=1)*math.sqrt(1+1/3); t=(L['Dog']-o.mean())/se; q=stats.t.ppf(.975,2)
out['check4']={'logOR':L,'diff':L['Dog']-o.mean(),'t':t,'p':2*stats.t.sf(abs(t),2),'ratio':math.exp(L['Dog']-o.mean()),'ci':[math.exp(L['Dog']-o.mean()-q*se),math.exp(L['Dog']-o.mean()+q*se)]}
# logistic
R=[r for r in rows if r['y'] is not None]; y=np.array([r['y'] for r in R],float)
X=np.array([[r['src']==s for s in SRC]+[nonag(r),nonag(r) and r['src']=='Dog'] for r in R],float)
def fit(X,y,firth=False,fix=None):
    n,p=X.shape; off=np.zeros(n); cols=list(range(p))
    if fix is not None: off=X[:,-1]*fix; cols=cols[:-1]
    Z=X[:,cols]; be=np.zeros(len(cols))
    def pl(be):
        e=off+Z@be; l=(y*e-np.logaddexp(0,e)).sum()
        if firth:
            m=1/(1+np.exp(-e)); W=m*(1-m); l+=.5*np.linalg.slogdet((X.T*W)@X)[1]   # full-model penalty
        return l
    res=optimize.minimize(lambda v:-pl(v),be,method='BFGS',options={'gtol':1e-9})
    be=res.x; e=off+Z@be; m=1/(1+np.exp(-e)); V=np.linalg.inv((Z.T*(m*(1-m)))@Z)
    return be,V,pl(be)
b1,V,l1=fit(X,y); se=math.sqrt(V[-1,-1])
_,_,l0=fit(X,y,fix=0.0)
def prof(firth,l1,b):
    f=lambda v:2*(l1-fit(X,y,firth,fix=v)[2])-stats.chi2.ppf(.95,1)
    return [math.exp(optimize.brentq(f,b-6,b)),math.exp(optimize.brentq(f,b,b+8))]
bf,Vf,lf=fit(X,y,True); _,_,lf0=fit(X,y,True,fix=0.0)
out['logistic']={'ratio':math.exp(b1[-1]),'wald_ci':[math.exp(b1[-1]-1.959964*se),math.exp(b1[-1]+1.959964*se)],'wald_p':2*stats.norm.sf(abs(b1[-1]/se)),
 'LR':2*(l1-l0),'LR_p':stats.chi2.sf(2*(l1-l0),1),'profile_ci':prof(False,l1,b1[-1]),'OR_others':math.exp(b1[-2]),
 'firth_ratio':math.exp(bf[-1]),'firth_PLR_p':stats.chi2.sf(2*(lf-lf0),1),'firth_profile_ci':prof(True,lf,bf[-1])}
json.dump(out,open('/c/replay.json','w'),indent=1,default=float); print(json.dumps(out,indent=1,default=float))
