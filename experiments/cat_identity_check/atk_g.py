"""POST HOC. Tail probability of the ORIGINAL delta under a null with cat-day effects; day-level test robustness; LF handle matches."""
import sys; sys.path.insert(0,'/c')
import atk_f as A; from atk_f import *
def tail(arg):
    seed,rho,hetero,shared=arg; rng=np.random.default_rng([9,seed]); day=rng.normal(size=(10,4,49)); g=rng.normal(size=(49,49)); hs=np.exp(rng.normal(0,.5,10)) if hetero else np.ones(10)
    w=np.sqrt(1-rho)*g+np.sqrt(rho)*day[cat,ses]; day2=rng.normal(size=(10,4,49)); w2=np.sqrt(1-rho)*rng.normal(size=(49,49))+np.sqrt(rho)*day2[cat,ses]
    sg=rng.permutation(187); m={}
    for a in z:
        own=w if a=='vocal' else np.sqrt(shared)*w+np.sqrt(1-shared)*w2
        c=hs[cat][:,None]*(own@BB[a])/7; q=c[mem]+RES[a][sg]*np.sqrt(187/138); m[a]=np.array([q[mem==b].mean(0) for b in range(49)])
    v=D_.acc(m['vocal'])[0];h=D_.acc(m['handles'])[0]; return v,v-h
# day-level test, two weightings, several seeds
def dayt(Bs,n=20000,seed=3,bymatch=False,centre=True):
    out=[]
    for B in Bs:
        rng=np.random.default_rng(seed);G={}
        for u in D_.cells:
            ix=[i for i,b in enumerate(D_.blocks) if b[:2]==u]
            for i in ix: G.setdefault((u[1],D_.blocks[i][2]),[]).append(B[i]-(B[ix].mean(0) if centre else 0))
        M={k:np.mean(v,0) for k,v in G.items()};keys=sorted(M);X=np.array([M[k] for k in keys]);at={k:i for i,k in enumerate(keys)}
        R=[(i,j,at[s,i],at[s,j],at[t,i],at[t,j]) for s,t in((1,2),(1,3),(2,3)) for i in range(10) for j in range(i+1,10) if all(k in at for k in((s,i),(s,j),(t,i),(t,j)))]
        order=np.tile(np.arange(len(keys)),(n,1))
        for s in(1,2,3):
            ix=np.array([at[k] for k in keys if k[0]==s]);order[1:,ix]=ix[np.argsort(rng.random((n-1,len(ix))),1)]
        I=np.array([r[2:] for r in R]);K=X@X.T;a,b,c,d=[order[:,I[:,k]] for k in range(4)];sc=(K[a,c]+K[b,d]-K[a,d]-K[b,c]>0)*1.
        pr=collections.defaultdict(list)
        for k,r in enumerate(R): pr[r[:2]].append(k)
        out.append(sc.mean(1) if bymatch else np.stack([sc[:,v].mean(1) for v in pr.values()],1).mean(1))
    d=out[0]-out[1];p=lambda x:round(float((x>=x[0]-1e-9).mean()),4); return [(round(float(x[0]),3),p(x)) for x in(out[0],out[1],d)]
if __name__=='__main__':
    B={a:np.array([z[a][mem==b].mean(0) for b in range(49)]) for a in z}
    for bm in(False,True):
        for ce in(True,False): print('day-level [vocal, handles, delta] by-match',bm,'centred',ce,dayt([B['vocal'],B['handles']],bymatch=bm,centre=ce))
    with Pool(4) as pool:
        for rho in(0,.5,1):
            for he in(0,1):
                for sh in(0,.5):
                    r=np.array(pool.map(tail,[(i,rho,he,sh) for i in range(5000)],50)); print(f'null day-shared {rho} hetero {he} arms-common {sh}: P(vocal>=.871)={np.mean(r[:,0]>=.8712):.4f} P(delta>=.366)={np.mean(r[:,1]>=.3664):.4f} P(both)={np.mean((r[:,0]>=.8712)&(r[:,1]>=.3664)):.4f}',flush=True)
    # LF handle matches between sessions of one cat: extent and frequency
    y=np.array([D_.cid[c['cat']] for c in test]);sn=np.array([c['ses'] for c in test]);X=[c['x']-c['x'].mean() for c in test];N=65536;F=np.array([np.fft.rfft(x,N) for x in X]);seen=[]
    for i in range(187):
        for e,o in((0,0),(1,len(X[i])-3200)):
            s=X[i][o:o+3200]
            if s.std()<2: continue
            Q=np.conj(np.fft.rfft(s,N))
            for j in np.flatnonzero((y==y[i])&(sn!=sn[i])):
                q=np.r_[0,np.cumsum(X[j]**2)];r=np.fft.irfft(F[j]*Q,N)[:len(X[j])-3199]/np.sqrt((s*s).sum()*np.maximum(q[3200:]-q[:-3200],1));k=int(r.argmax())
                if r[k]>.9:
                    lag=k-o;a0=max(0,-lag);n=min(len(X[i])-a0,len(X[j])-(a0+lag));full=np.corrcoef(X[i][a0:a0+n],X[j][a0+lag:a0+lag+n])[0,1]
                    P=np.abs(np.fft.rfft(s*np.hanning(3200)))**2;f=np.arange(1601)*2.5;seen.append((round(float(r[k]),3),f'C{y[i]+1:02d}',round(float(full),3),float(f[P.argmax()]),round(float(P[f<100].sum()/P.sum()),2)))
    print('handle matches >.9 (r, cat, r over the whole overlap, peak Hz, power share <100 Hz):',seen)
