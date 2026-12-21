"""POST HOC. what are the high handle correlations; drop-2 counts; day-level test; fingerprint positive control."""
import sys; sys.path.insert(0,'/c')
from common import *; import itertools
from scipy.signal import butter,sosfiltfilt
_,keep=load(); test,metric,_=split(keep); D_=Design(test); mc=[c['cat'] for c in metric]; P=D_.perms(5000,99)
y=np.array([D_.cid[c['cat']] for c in test]);ses=np.array([c['ses'] for c in test]);num=np.array([c['n'] for c in test])
def scan(hp):
    sos=butter(4,hp,'high',fs=8000,output='sos') if hp else None
    X=[(sosfiltfilt(sos,c['x']) if hp else c['x']-c['x'].mean()) for c in test]; N=65536
    F=np.array([np.fft.rfft(x,N) for x in X]); cs=[np.r_[0,np.cumsum(x*x)] for x in X]; out=[]
    for i in range(len(X)):
        for e,seg in enumerate((X[i][:3200],X[i][-3200:])):
            if seg.std()<2: continue
            Q=np.conj(np.fft.rfft(seg,N)); nq=np.sqrt((seg**2).sum())
            for j in range(len(X)):
                if i==j or ses[i]==ses[j]: continue
                c=np.fft.irfft(F[j]*Q,N)[:len(X[j])-3199]; r=c/(nq*np.sqrt(np.maximum(cs[j][3200:]-cs[j][:-3200],1))+1e-9)
                out.append((r.max(),int(y[i]),int(y[j]),i,j,e,seg.std(),int(r.argmax())))
    return out
for hp in (0,300):
    o=scan(hp); 
    for nm,q in(('same cat',[a for a in o if a[1]==a[2]]),('other cat',[a for a in o if a[1]!=a[2]])):
        v=np.array([a[0] for a in q]); print('high-pass',hp,nm,'other session number n',len(v),'>.8',(v>.8).sum(),'>.9',(v>.9).sum(),'max',v.max().round(3))
    top=sorted([a for a in o if a[1]==a[2]],reverse=True)[:8]
    print('  top same-cat: r, cat, handle SD:',[(round(float(a[0]),3),'C%02d'%(a[1]+1),round(float(a[6]),1)) for a in top])
V=np.load('/c/feat_vocal.npz');H=np.load('/c/feat_handles.npz');Bv=D_.block(V['Xt'],whitener(V['Xm'],mc));Bh=D_.block(H['Xt'],whitener(H['Xm'],mc))
p1=[];p2=[]
for d in itertools.combinations(range(10),2):
    f=lambda t:not({t[0],t[1]}&set(d)); a=D_.acc(Bv,filt=f,perm=P);dl=a-D_.acc(Bh,filt=f,perm=P); p1.append((a>=a[0]-1e-9).mean());p2.append((dl>=dl[0]-1e-9).mean())
print('drop-2: p1>.01',sum(q>.01 for q in p1),'p2>.01',sum(q>.01 for q in p2),'p2>.05',sum(q>.05 for q in p2),'of 45')
# day-level test: collapse to cat x session number after centring by cell, shuffle cats within session number jointly over situations
def day(B,n=20000,seed=3,cats=range(10)):
    rng=np.random.default_rng(seed); G={}
    for u in D_.cells:
        ix=[i for i,b in enumerate(D_.blocks) if b[:2]==u and b[2] in cats]
        for i in ix: G.setdefault((u[1],D_.blocks[i][2]),[]).append(B[i]-B[ix].mean(0))
    M={k:np.mean(v,0) for k,v in G.items()}; keys=sorted(M); X=np.array([M[k] for k in keys]); at={k:i for i,k in enumerate(keys)}
    R=[(i,j,at[s,i],at[s,j],at[t,i],at[t,j]) for s,t in((1,2),(1,3),(2,3)) for i,j in itertools.combinations(cats,2) if all(k in at for k in((s,i),(s,j),(t,i),(t,j)))]
    order=np.tile(np.arange(len(keys)),(n,1))
    for s in(1,2,3):
        ix=np.array([at[k] for k in keys if k[0]==s]); order[1:,ix]=ix[np.argsort(rng.random((n-1,len(ix))),1)]
    I=np.array([r[2:] for r in R]); K=X@X.T; a,b,c,d=[order[:,I[:,k]] for k in range(4)]; sc=(K[a,c]+K[b,d]-K[a,d]-K[b,c]>0)*1.
    pr=collections.defaultdict(list)
    for k,r in enumerate(R): pr[r[:2]].append(k)
    return np.stack([sc[:,v].mean(1) for v in pr.values()],1).mean(1),len(R),len(pr)
v,n,k=day(Bv);h,_,_=day(Bh);d=v-h; q=lambda x:round(float((x>=x[0]-1e-9).mean()),5)
print('day-level test: matches',n,'pairs',k,'vocal',v[0].round(3),q(v),'handles',h[0].round(3),q(h),'delta',d[0].round(3),q(d))
Q=np.load('/c/feat_pitch.npz'); v,_,_=day(D_.block(Q['Xt'],whitener(Q['Xm'],mc))); print('day-level pitch+duration',v[0].round(3),q(v)); v,_,_=day(D_.block(Q['Xt'][:,:3],whitener(Q['Xm'][:,:3],mc))); print('day-level F0 only',v[0].round(3),q(v))
# variance components in whitened space
Z=V['Xt']@whitener(V['Xm'],mc); Zh=H['Xt']@whitener(H['Xm'],mc)
for nm,z in(('vocal',Z),('handles',Zh)):
    B=np.array([z[D_.member==b].mean(0) for b in range(49)]); nb=np.bincount(D_.member); w=((z-B[D_.member])**2).sum(0)/(187-49)
    cell=np.array([D_.cells.index(b[:2]) for b in D_.blocks]);cat=np.array([b[2] for b in D_.blocks])
    c=B-np.array([B[cell==k].mean(0) for k in range(9)])[cell]; cm=np.array([c[cat==k].mean(0) for k in range(10)])
    rb=((c-cm[cat])**2).sum(0)/(49-9-9)-w*np.mean(1/nb); cb=((c-cm[cat].mean(0))**2).mean(0)-0
    print(nm,'per-dimension SD: clip',np.sqrt(w.mean()).round(2),'block (within cat)',np.sqrt(max(rb.mean(),0)).round(2),'cat (approx)',np.sqrt(max(cm.var(0,ddof=1).mean()-(rb.mean()+w.mean()*np.mean(1/nb))/4.9,0)).round(2))
