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
nonag=lambda r:r['Context']!='Agonistic'
for s in SRC[1:]:
    e=run([r for r in rows if r['src'] in('Dog',s)],nonag); print('dog vs only',s,{k:round(e[k],4) for k in('ratio','lo','hi','p')})
for m in (4.0,4.5): print('age split >',m,{k:round(v,4) for k,v in run(rows,nonag,strat=lambda r:(r['Sex'],r['age']>m)).items() if k in('ratio','p')})
i=[k for k,r in enumerate(raw) if r['species']!='Dog'][0]; dog=[k for k,r in enumerate(raw) if r['species']=='Dog' and r['name'] not in ex]
print('leading dog-only rows',i,'dog rows in block',sum(k<i for k in dog),'dog rows later',[k for k in dog if k>=i])
