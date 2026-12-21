import sys; sys.path.insert(0,'/c')
from common import *
_,keep=load(); test,metric,_=split(keep); D0=Design(test); mc=[c['cat'] for c in metric]
Z={a:np.load(f'/c/feat_{a}.npz') for a in('vocal','handles')}
def go(D_,seed,n=20000):
    P=D_.perms(n,seed); r={a:D_.acc(D_.block(Z[a]['Xt'],whitener(Z[a]['Xm'],mc)),perm=P) for a in Z}
    d=r['vocal']-r['handles']; return [float((x>=x[0]-1e-9).mean()) for x in(r['vocal'],r['handles'],d)]
print('mine',go(D0,20261221))
D1=Design(test); D1.names[5],D1.names[6]=D1.names[6],D1.names[5]
D1.cid={k:i for i,k in enumerate(D1.names)}; D1.blocks=sorted({(c['ctx'],c['ses'],D1.cid[c['cat']]) for c in test}); D1.bi={b:i for i,b in enumerate(D1.blocks)}
D1.member=np.array([D1.bi[(c['ctx'],c['ses'],D1.cid[c['cat']])] for c in test]); D1.m=[]
for a in range(len(D1.cells)):
    for b in range(a+1,len(D1.cells)):
        u,v=D1.cells[a],D1.cells[b]
        if u[1]!=v[1]:
            for i in range(10):
                for j in range(i+1,10):
                    q=[(*u,i),(*u,j),(*v,i),(*v,j)]
                    if all(t in D1.bi for t in q): D1.m.append((i,j,u,v,*[D1.bi[t] for t in q]))
print('tie order swapped',go(D1,20261221))
print('other seeds',[go(D0,s) for s in(1,2,3)]); print('200k',go(D0,7,200000))
# ten-way with block-mean centroids
y=np.array([D0.cid[c['cat']] for c in test]);ses=np.array([c['ses'] for c in test])
for a in Z:
    z=Z[a]['Xt']@whitener(Z[a]['Xm'],mc)
    for mode in('clip','session'):
        h=[]
        for k in range(187):
            tr=(np.arange(187)!=k) if mode=='clip' else ses!=ses[k]
            ce=[np.mean([z[tr&(D0.member==b)].mean(0) for b in np.unique(D0.member[tr&(y==c)])],0) for c in range(10)]
            h.append(np.argmin([((q-z[k])**2).sum() for q in ce])==y[k])
        h=np.array(h); print(a,mode,round(np.mean([h[y==c].mean() for c in range(10)]),5))
