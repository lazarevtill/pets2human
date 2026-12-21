import sys; sys.path.insert(0,'/c')
from common import *; from pitch import *
_,keep=load(); test,metric,_=split(keep); D_=Design(test); P=D_.perms(20000,20261221)
core=lambda c:c['x'][4000:-4000]
Xt=np.array([pfeat(core(c)) for c in test]);Xm=np.array([pfeat(core(c)) for c in metric])
mis=[int(np.isnan(X[:,0]).sum()) for X in(Xt,Xm)]; med=np.nanmedian(Xm,0)
Xt=np.where(np.isnan(Xt),med,Xt);Xm=np.where(np.isnan(Xm),med,Xm); np.savez('/c/feat_pitch.npz',Xt=Xt,Xm=Xm)
W=whitener(Xm,[c['cat'] for c in metric]); B=D_.block(Xt,W); o=json.load(open('/c/replay.json'))
fl=dict(all=None,same_sex=lambda t:D_.sex[t[0]][0]==D_.sex[t[1]][0],cross_ctx=lambda t:t[2][0]!=t[3][0])
r={'missing_test_metric':mis,'metric_median_F0':float(2**np.median(Xm[:,0]))}
for k,f in fl.items():
    a=D_.acc(B,filt=f,perm=P); r[k]=dict(acc=a[0],p=float((a>=a[0]-1e-12).mean()))
for nm,ix in dict(f0_only=[0,1,2],median_only=[0],dur_only=[3]).items():
    w=whitener(Xm[:,ix],[c['cat'] for c in metric]); a=D_.acc(D_.block(Xt[:,ix],w),perm=P); r[nm]=dict(acc=a[0],p=float((a>=a[0]-1e-12).mean()))
o['pitch_check_YIN']=r; json.dump(o,open('/c/replay.json','w'),indent=1,default=float); print(json.dumps(r,indent=1,default=float))
