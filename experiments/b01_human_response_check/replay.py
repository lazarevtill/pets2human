import json, sys, time
from b01 import *
t=time.time()
layer=int(sys.argv[1]) if len(sys.argv)>1 else 2
P=prepare(load(layer))
A=analyse(P); C=analyse(P,back=21)
order=sorted(A['cues'],key=lambda d:-A['cues'][d]); num={d:i+1 for i,d in enumerate(order)}
for d in C['cues']: num.setdefault(d,len(num)+1)
dates={}
for d in order: dates.setdefault(A['date'][d],len(dates)+1)
def tab(R): return [dict(dog=num[d],date=dates.get(R['date'][d]),cues=R['cues'][d],answered=R['answered'][d],matched=round(R['matched'][d],3),raw=round(R['raw_d'][d],4),offset=round(R['off_d'][d],4),corrected=round(R['cor_d'][d],4)) for d in sorted(R['cues'],key=num.get)]
def pub(R): return dict(dogs=len(R['cues']),cues=sum(R['cues'].values()),answered=sum(R['answered'].values()),matched=round(sum(R['matched'].values()),3),raw=R['raw'],offset=R['offset'],corrected=R['corrected'],ci95=R['ci'],p=R['p'],null_sd=R['null_sd'],per_dog=tab(R))
m=lambda v:sum(v)/len(v)
dif={d:A['cor_d'][d]-C['cor_d'][d] for d in C['cues'] if d in A['cues']}
big=order[0]
bydate=defaultdict(int)
for d in order: bydate[A['date'][d]]+=A['cues'][d]
bd=max(bydate,key=bydate.get)
res=dict(layer=layer,usable_all=sum(len(L) for L in per_dog(P).values()),usable_dogs_any=sum(bool(L) for L in per_dog(P).values()),
 call=pub(A),before=pub(C),
 contrast=dict(dogs=len(dif),mean=m(dif.values()) if 0 else sum(dif.values())/len(dif),ci95=boot(dif,A['date'],seed=7),unpaired_diff_of_means=A['corrected']-C['corrected'],per_dog={num[d]:round(v,4) for d,v in sorted(dif.items(),key=lambda x:num[x[0]])}),
 omit_dog=m([v for d,v in A['cor_d'].items() if d!=big]), omit_date=m([v for d,v in A['cor_d'].items() if A['date'][d]!=bd]), biggest_date_cues=bydate[bd])
r=res; g=r['call']['ci95'][0]>0; c=r['contrast']['ci95'][0]>0; o=min(r['omit_dog'],r['omit_date'])>0
res['checks']=dict(gain_ci_above0=g,contrast_ci_above0=c,p_ok=r['call']['p']<.025,omissions_ok=o,upper_below_005=r['call']['ci95'][1]<.05)
res['verdict']='supported' if g and c and r['call']['p']<.025 and o else 'contradicted' if r['call']['ci95'][1]<.05 else 'inconclusive'
out='/tmp/claude-501/checker/replay.json' if layer==2 else '/tmp/claude-501/checker/replay_layer1.json'
json.dump(res,open(out,'w'),indent=1); print(json.dumps(res)); print(time.time()-t)
