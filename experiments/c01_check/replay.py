import sys,json,numpy as np,csv
sys.path.insert(0,'/c'); from core import *
SEED=20261221
R0=load(sys.argv[1]); R,drop=drop_minority_owner(R0)
y=np.array([r['y'] for r in R]); own=np.array([r['own'] for r in R]); cat=np.array([r['cat'] for r in R])
names,ct=np.unique(own,return_counts=True); order=np.argsort(-ct,kind='stable'); hid=np.empty(len(names),int); hid[order]=np.arange(len(names))
g=hid[np.unique(own,return_inverse=True)[1]]; H=len(names)
out=dict(clips=len(R),dropped=len(drop),cats=len(set(cat)),households=H,support_BFI=np.bincount(y).tolist())
out['household_table']={f'H{h+1:02d}':dict(clips=int((g==h).sum()),cats=len(set(cat[g==h])),BFI=np.bincount(y[g==h],minlength=3).tolist()) for h in range(H)}
# baselines
maj=np.zeros(len(y),int); rng=np.random.default_rng(SEED); draws=np.zeros((2000,len(y)),int)
for h in range(H):
    tr=g!=h; pr=np.bincount(y[tr],minlength=3)/tr.sum(); maj[~tr]=pr.argmax(); draws[:,~tr]=rng.choice(3,size=(2000,(~tr).sum()),p=pr)
b1=mf1(cm(y,maj)); b2=float(np.mean([mf1(cm(y,d)) for d in draws])); prior=max(b1,b2)
out['prior_majority']=float(b1); out['prior_random']=b2; out['prior_ref']=float(prior)
def household_cms(p): return np.stack([cm(y[g==h],p[g==h]) for h in range(H)])
W=np.random.default_rng(SEED).multinomial(H,np.ones(H)/H,size=10000)
def boot(p): return mf1(np.tensordot(W,household_cms(p),1))
q=lambda b:[float(v) for v in np.percentile(b,[2.5,97.5])]
def run(bank,tag):
    XV=np.array([f_vocal(r['x'],bank) for r in R]); XH=np.array([f_handles(r['x'],bank) for r in R])
    pv,g1=cv(XV,y,g); ph,g2=cv(XH,y,g); bv,bh=boot(pv),boot(ph)
    o=dict(vocal=dict(cm=cm(y,pv).tolist(),mf1=float(mf1(cm(y,pv))),ci=q(bv)),handles=dict(cm=cm(y,ph).tolist(),mf1=float(mf1(cm(y,ph))),ci=q(bh)))
    o['delta']=o['vocal']['mf1']-o['handles']['mf1']; o['delta_ci']=q(bv-bh); o['max_grad']=[g1,g2]
    v,dl=o['vocal']['ci'],o['delta_ci']
    o['verdict']='supported' if v[0]>prior and dl[0]>0 else 'contradicted' if dl[1]<0 or v[1]<prior else 'inconclusive'
    o['handles_ci_above_prior']=o['handles']['ci'][0]>prior
    return o,pv,ph,XV,XH
o,pv,ph,XV,XH=run(BANK,'main'); out['main']=o
o2,pv2,ph2,_,_=run(melbank(True),'floor'); out['alt_binfloored_filterbank']=o2
with open('/c/replay_predictions.csv','w',newline='') as f:
    w=csv.writer(f); [w.writerow([r['f'],int(a),int(b),int(c)]) for r,a,b,c in zip(R,y,pv,ph)]
np.savez('/c/feat.npz',XV=XV,XH=XH,y=y,g=g,cat=np.unique(cat,return_inverse=True)[1],ses=np.array([int(r['ses']) for r in R]))
# sklearn cross-check of own solver
from sklearn.linear_model import LogisticRegression
def sk(X):
    p=np.zeros(len(y),int)
    for h in range(H):
        train=g!=h; mu,sd=X[train].mean(0),X[train].std(0)
        m=LogisticRegression(C=1.,class_weight='balanced',max_iter=10000,tol=1e-8).fit((X[train]-mu)/sd,y[train]); p[~train]=m.predict((X[~train]-mu)/sd)
    return p
out['own_solver_vs_sklearn_disagree']=[int((sk(XV)!=pv).sum()),int((sk(XH)!=ph).sum())]
# secondary checks
def pair(XV,XH,k=None):
    k=np.ones(len(y),bool) if k is None else k
    a=mf1(cm(y[k],cv(XV[k],y[k],g[k])[0])); b=mf1(cm(y[k],cv(XH[k],y[k],g[k])[0])); return dict(n=int(k.sum()),vocal=float(a),handles=float(b),delta=float(a-b))
pk=[]
for r in R:
    x=r['x']; hd=np.r_[x[:3200]-x[:3200].mean(),x[-3200:]-x[-3200:].mean()]; c=x[4000:-4000]; c=c-c.mean()
    pk.append(20*np.log10(np.abs(c).max()/max(np.abs(hd).max(),1e-9)))
pk=np.array(pk)
out['secondary']=dict(handles_025=pair(XV,np.array([f_handles(r['x'],w=.25) for r in R])),core20dB=pair(XV,XH,pk>=20),no_largest=pair(XV,XH,g!=0),vocal_no_duration=pair(XV[:,:26],XH))
json.dump(out,open('/c/replay.json','w'),indent=1); print(json.dumps(out,indent=None))
