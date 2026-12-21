import json,sys,collections; sys.path.insert(0,'/c')
from lib import *
M=meta(); res=[m for m in M if m['part']=='reserved']; ex=[m for m in M if m['part']=='explored']
out=dict(alloc=dict(res_dogs=len({m['dog'] for m in res}),res_sess=len(res),ex_dogs=len({m['dog'] for m in ex}),ex_sess=len(ex),overlap=len({m['dog'] for m in res}&{m['dog'] for m in ex}),res_keys=[m['k'] for m in res]))
cnt=collections.Counter()
for m in res:
    for c in load(m['k'])[0]: cnt[c[2]]+=1
out['counts']=dict(cnt)
def run(layer=2,jn=False,hum=False,**kw):
    D=collections.defaultdict(list)
    for m in res:
        c,h=load(m['k'],layer)
        if jn: c=join(c)
        D[m['dog']]+=[((m['ses'],)+s,r,y) for s,r,y in points(c,h if hum else None,**kw)]
    tab={d:(len(P),sum(y for *_,y in P),*dogauc(P)) for d,P in sorted(D.items())}
    q=[(a,w) for _,_,a,w in tab.values() if w>=2]
    return dict(points=sum(t[0] for t in tab.values()),switches=sum(t[1] for t in tab.values()),**test([a for a,_ in q],[w for _,w in q]),dogs=tab)
A={}
A['primary']=run()
A['S1']=run(block=120)
for i,n in enumerate('abcd'): A['S1_block_by_'+n]=run(block=120,bi=i)
A['S2']=run(hum=True); A['S3']=run(jn=True); A['S4']=run(layer=1)
A['primary_cum_offsets']=run(cum=True)
out['analyses']=A
p=A['primary']; side=[A[s]['auc']-.5 for s in('S1','S2','S3')]
same=all(x*(p['auc']-.5)>0 for x in side)
inside=.40<p['ci'][0] and p['ci'][1]<.60
out['verdict']=dict(p=p['p'],holm_strictest=p['p']<.01,uncorrected=p['p']<.05,sides_agree=same,ci_inside=inside,
  label=('inconclusive; falsifier '+('MET' if inside else 'not met')) if p['p']>=.05 else 'depends on Holm')
json.dump(out,open('/c/replay.json','w'),indent=1)
print(out['alloc']['res_dogs'],out['alloc']['res_sess'],out['alloc']['ex_dogs'],out['alloc']['ex_sess'],out['alloc']['overlap'],out['counts'])
for k,v in A.items(): print(k,{a:(round(b,5) if isinstance(b,float) else b) for a,b in v.items() if a!='dogs'})
for t in p['dogs'].values(): print('  pts %d sw %d auc %.4f w %.3f'%t)
print(out['verdict'])
