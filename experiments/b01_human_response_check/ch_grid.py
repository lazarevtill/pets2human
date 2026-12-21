# post hoc: sensitivity variants. usage: ch_grid.py name...
import sys, json
from b01 import *
S=load(); S1=None
def types(P,S):
    for p,s in zip(P,S):
        p['type']={}; p['len']={}
        for a,b,t in s['rows']:
            if t in CALLS: p['type'].setdefault(round(a*1e6)//100000,t)
        n,d=p['n'],p['d']
        for k in range(n):
            if d[k] and not d[k-1]:
                e=k
                while e<n and d[e]: e+=1
                p['len'][k]=e-k
    return P
V={
 'base':({},{}),
 'seed2':({},dict(seed=99)),
 'sil05':(dict(sil=5),{}),'sil15':(dict(sil=15),{}),'sil20':(dict(sil=20),{}),
 'gap0':(dict(gap=0),{}),'gap1':(dict(gap=1),{}),'gap4':(dict(gap=4),{}),
 'win1.1':(dict(end=10),{}),'win4.1':(dict(end=40),{}),'block60':(dict(block=600),{}),'block15':(dict(block=150),{}),
 'min1':({},dict(mincues=1)),'min10':({},dict(mincues=10)),
 'pant':({},dict(keep=lambda p,o:p['type'].get(o)=='Pant')),
 'other':({},dict(keep=lambda p,o:p['type'].get(o)!='Pant')),
 'short<=0.5s':({},dict(keep=lambda p,o:p['len'].get(o,0)<=5)),
 'long>0.5s':({},dict(keep=lambda p,o:p['len'].get(o,0)>5)),
 'long>1s':({},dict(keep=lambda p,o:p['len'].get(o,0)>10)),
 'layer1':({},{}),
}
for name in sys.argv[1:]:
    a,b=V[name]
    SS=load(1) if name=='layer1' else S
    P=types(prepare(SS,**a),SS)
    r=analyse(P,**b)
    n=sum(r['cues'].values()); w=lambda x:sum(x[d]*r['cues'][d] for d in x)/n
    out=dict(dogs=len(r['cues']),dates=len({r['date'][d] for d in r['cues']}),cues=n,ans=sum(r['answered'].values()),matched=round(sum(r['matched'].values()),1),
      raw=round(r['raw'],4),off=round(r['offset'],4),cor=round(r['corrected'],4),ci=[round(x,4) for x in r['ci']],p=r['p'],cueweighted=round(w(r['cor_d']),4))
    if name=='base':   # talkative-handler subset and cluster-t interval, leave-one-out
        c=r['cor_d']; by=defaultdict(list)
        for d in c: by[r['date'][d]].append(c[d])
        m=lambda v:sum(v)/len(v)
        out['loo_dog']=[round(f(m([c[x] for x in c if x!=d]) for d in c),4) for f in (min,max)]
        out['loo_date']=[round(f(m([c[x] for x in c if r['date'][x]!=q]) for q in by),4) for f in (min,max)]
        M=m(list(c.values())); G=len(by); N=len(c)   # linearised cluster SE, t with G-1 df
        se=(G/(G-1)*sum((sum(v)-len(v)*M)**2 for v in by.values()))**.5/N
        t=2.306; out['cluster_t']=[G,round(se,4),round(M-t*se,4),round(M+t*se,4)]
        for thr in (0.02,0.05,0.10):
            k=[d for d in c if r['matched'][d]/r['cues'][d]>=thr]
            z={d:c[d] for d in k}
            out[f'baseline>={thr}']=[len(k),sum(r['cues'][d] for d in k),round(m(list(z.values())),4),[round(x,4) for x in boot(z,r['date'])]]
        out['relative']=[round(sum(r['answered'].values())/n,4),round(sum(r['matched'].values())/n,4)]
    print(name,json.dumps(out),flush=True)
