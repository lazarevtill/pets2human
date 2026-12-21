import sys;sys.path.insert(0,'/c')
from lib import *
rows=load();ss=sessions(rows);res={}
res['counts']=dict(clips=len(rows),sessions=len(ss),calls=sum(map(len,ss)),ctx=dict(collections.Counter(v[0]['ctx'] for v in ss)),cats=len({v[0]['cat'] for v in ss}),homes=len({v[0]['home'] for v in ss}))
res['primary']=run(ss)
res['background']=run(ss,'bg')
good=[r for r in rows if r['gap']>=20];res['gap_under20_share_all']=1-len(good)/len(rows)
elig=[r for v in ss for r in v];res['gap_under20_share_elig']=float(np.mean([r['gap']<20 for r in elig]))
res['check1_t15']=run(sessions(good),'t15')
# check 2: each uncut file is a session; order = recorded position
R=json.load(open('/c/match.json'));by={r['f']:r for r in rows};v2=[]
for i,(q,n,l) in enumerate(R):
    for f,b in l:
        if b[0]>.999 and f in by: v2.append(dict(by[f],file=i,pos=b[1]))
res['check2_verified']=run(sessions(v2,'file'))
# check 3
def iso_home(ss,meas='dur'):
    A=collections.defaultdict(lambda:([],[]))
    for v in ss: A[v[0]['home']][0 if v[0]['ctx']=='I' else 1].append((tau([r[meas] for r in v]),len(v)-1))
    k=[h for h in sorted(A) if A[h][0] and A[h][1]]
    m=lambda z:np.average([t for t,_ in z],weights=[w for _,w in z])
    x=np.array([m(A[h][0])-m(A[h][1]) for h in k]);W=[(sum(w for _,w in A[h][0]),sum(w for _,w in A[h][1])) for h in k]
    return x,np.sqrt([a+b for a,b in W]),np.sqrt([a*b/(a+b) for a,b in W])
x,w1,w2=iso_home(ss)
res['check3']={n:dict(units=len(x),est=float((w*x).sum()/w.sum()),p=pval(x,w)) for n,w in dict(sqrt_total=w1,harmonic=w2,equal=np.ones(len(x))).items()}
res['check4_cats']=run(ss,unit='cat',ci=False)
k,x,w=unit_means(ss,'dur','cat')
# interval for 20 cats on a coarse then fine search
def edge(sgn):
    e=(w*x).sum()/w.sum();lo,hi=0.,1.
    for _ in range(16):
        m=(lo+hi)/2
        if pval(x-(e+sgn*m),w)>.05: lo=m
        else: hi=m
    return float(e+sgn*lo)
res['check4_cats']['ci']=(edge(-1),edge(1))
# percent change first to last: OLS slope of log duration on scaled rank, aggregated like the primary
def pct(ss,meas='dur'):
    a=collections.defaultdict(list)
    for v in ss:
        y=np.log([r[meas] for r in v]);t=np.linspace(0,1,len(v));a[v[0]['home']].append((np.polyfit(t,y,1)[0],len(v)-1))
    s=np.array([np.average([b for b,_ in z],weights=[w for _,w in z]) for z in a.values()]);w=np.sqrt([sum(w for _,w in z) for z in a.values()])
    return float(100*(np.exp((w*s).sum()/w.sum())-1)),pval(s,w),interval(s,w)
res['pct_change'],pp,ci=pct(ss);res['pct_ci']=[100*(np.exp(c)-1) for c in ci]
P=res['primary'];lo,hi=P['ci']
res['verdict']='contradicted' if P['p']>.05 and lo>-.25 and hi<.25 else ('gates needed' if P['p']<=.05 else 'inconclusive')
# sanity descriptors in the plan
res['desc']=dict(med=float(np.median([r['dur'] for r in rows])),within=float(np.sqrt(np.sum([np.var([np.log(r['dur']) for r in v])*len(v) for v in ss])/sum(len(v)-1 for v in ss))))
# ambiguity: order without the correction; edge region 0.5 s
for r in rows: r['pos']=r['num']
res['uncorrected_primary']=run(sessions(rows))
r5=load(4000);res['background_0.5s']=run(sessions(r5),'bg',ci=False)
json.dump(res,open('/c/replay.json','w'),indent=1);print(json.dumps(res,indent=1))
