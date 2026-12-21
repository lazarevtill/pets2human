import sys; sys.path.insert(0,'/c')
from common import *
from scipy.stats import t as T
out={}
allc,keep=load(); test,metric,cats=split(keep)
out['n_all']=len(allc);out['n_keep']=len(keep);out['fs']=sorted({c['fs'] for c in allc})
out['test_clips']=len(test);out['metric_clips']=len(metric);out['metric_homes']=len({c['owner'] for c in metric});out['metric_cats']=len({c['cat'] for c in metric})
D_=Design(test); out['clip_counts']=D_.cnt; out['sex']=collections.Counter(D_.sex); out['blocks']=len(D_.blocks)
out['blocks_per_cell']={f'{c[0]}{c[1]}':sum(b[:2]==c for b in D_.blocks) for c in D_.cells}
out['min_dur_s']=min(len(c['x'])/c['fs'] for c in test+metric)
F={}
for arm,f in dict(vocal=vocal,handles=handles).items():
    Xt=np.array([f(c['x']) for c in test]);Xm=np.array([f(c['x']) for c in metric])
    F[arm]=D_.block(Xt,whitener(Xm,[c['cat'] for c in metric])); np.savez(f'/c/feat_{arm}.npz',Xt=Xt,Xm=Xm)
out['n_feat']=[F[a].shape[1] for a in F]
P=D_.perms(20000,20261221)
res={};pa={}
for a in F:
    r,p,n=D_.acc(F[a],perm=P,detail=True); res[a]=r; pa[a]={k:v[0] for k,v in p.items()}
    out['matches'],out['pairs']=n,len(p); out['acc_'+a]=r[0]; out['p_'+a]=float((r>=r[0]-1e-12).mean())
d=res['vocal']-res['handles']; out['delta']=d[0]; out['p1']=out['p_vocal']; out['p2']=float((d>=d[0]-1e-12).mean()); out['p']=max(out['p1'],out['p2'])
out['cats_in_pairs']=len({i for k in pa['vocal'] for i in k})
def jack(vals):  # vals: dict pair->value; leave a cat out
    th=np.mean(list(vals.values())); lo=np.array([np.mean([v for k,v in vals.items() if c not in k]) for c in range(10)])
    se=np.sqrt(9/10*((lo-lo.mean())**2).sum()); h=T.ppf(.975,9)*se
    return dict(est=th,se=se,lo=th-h,hi=th+h,loo=lo.tolist())
out['jk_vocal']=jack(pa['vocal']);out['jk_handles']=jack(pa['handles']);out['jk_delta']=jack({k:pa['vocal'][k]-pa['handles'][k] for k in pa['vocal']})
# secondary 1, 2
for nm,f in dict(cross_ctx=lambda t:t[2][0]!=t[3][0],same_sex=lambda t:D_.sex[t[0]][0]==D_.sex[t[1]][0]).items():
    for a in F:
        r,p,n=D_.acc(F[a],filt=f,perm=P,detail=True); out[f'{nm}_{a}']=dict(acc=r[0],p=float((r>=r[0]-1e-12).mean()),matches=n,pairs=len(p),cats=len({i for k in p for i in k}))
    r=D_.acc(F['vocal'],filt=f,perm=P)-D_.acc(F['handles'],filt=f,perm=P); out[nm+'_delta']=dict(d=r[0],p=float((r>=r[0]-1e-12).mean()))
# ten-way
Zc={a:(lambda z:z['Xt']@whitener(z['Xm'],[c['cat'] for c in metric]))(np.load(f'/c/feat_{a}.npz')) for a in F}
y=np.array([D_.cid[c['cat']] for c in test]); ses=np.array([c['ses'] for c in test])
def nc(Z,mode):
    hit=np.zeros(len(y))
    for k in range(len(y)):
        tr=(np.arange(len(y))!=k) if mode=='clip' else (ses!=ses[k])
        cs=[c for c in range(10) if (tr&(y==c)).any()]; ce=np.array([Z[tr&(y==c)].mean(0) for c in cs])
        hit[k]=cs[np.argmin(((ce-Z[k])**2).sum(1))]==y[k]
    return float(np.mean([hit[y==c].mean() for c in range(10)]))
out['tenway']={a:{m:nc(Zc[a],m) for m in('clip','session')} for a in F}
v=out['p']; J=out['jk_delta'];Jv=out['jk_vocal']
out['verdict']='supported (p<=0.01 survives any Holm position)' if v<=.01 else ('supported only if Holm allows' if v<=.05 else ('contradicted' if J['hi']<0 or Jv['hi']<.75 else 'inconclusive'))
json.dump(out,open('/c/replay.json','w'),indent=1,default=float); print(json.dumps(out,indent=1,default=float))
