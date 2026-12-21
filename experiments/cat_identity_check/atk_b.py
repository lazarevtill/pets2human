"""POST HOC. session labels, duplicates, positive control."""
import sys; sys.path.insert(0,'/c')
from common import *; import itertools
_,keep=load(); test,metric,_=split(keep); D_=Design(test); mc=[c['cat'] for c in metric]
Z={a:np.load(f'/c/feat_{a}.npz') for a in('vocal','handles')}; z={a:Z[a]['Xt']@whitener(Z[a]['Xm'],mc) for a in Z}
y=np.array([D_.cid[c['cat']] for c in test]);ses=np.array([c['ses'] for c in test]);ctx=np.array([c['ctx'] for c in test]);num=np.array([c['n'] for c in test])
# 1 positive control: within one block, split clips by counter into first/second half; odd/even
rng=np.random.default_rng(1)
def within(a,mode):
    pr=collections.defaultdict(list)
    H={}
    for b,(cx,s,i) in enumerate(D_.blocks):
        ix=np.flatnonzero(D_.member==b); ix=ix[np.argsort(num[ix])]
        if len(ix)>=2: H[(cx,s,i)]=(z[a][ix[::2]].mean(0),z[a][ix[1::2]].mean(0)) if mode=='oddeven' else (z[a][ix[:len(ix)//2]].mean(0),z[a][ix[len(ix)//2:]].mean(0))
    for (c1,c2) in itertools.combinations(sorted(H),2):
        if c1[:2]==c2[:2]:
            (a1,b1),(a2,b2)=H[c1],H[c2]; g=(a1-a2)@(b1-b2); pr[c1[2],c2[2]].append(g>0)
    return round(np.mean([np.mean(v) for v in pr.values()]),3),len(pr),sum(map(len,pr.values()))
for a in z: print('SAME block, split halves',a,'odd/even',within(a,'oddeven'),'first/second',within(a,'halves'))
# same session number, different situation
def rule(f,a):
    B=np.array([z[a][D_.member==b].mean(0) for b in range(len(D_.blocks))]); pr=collections.defaultdict(list)
    for u,v in itertools.combinations(D_.cells,2):
        if f(u,v):
            for i,j in itertools.combinations(range(10),2):
                if all((*c,k) in D_.bi for c in(u,v) for k in(i,j)):
                    g=lambda c,k:B[D_.bi[(*c,k)]]; pr[i,j].append(((g(u,i)-g(u,j))@(g(v,i)-g(v,j)))>0)
    return round(np.mean([np.mean(v) for v in pr.values()]),3),len(pr),sum(map(len,pr.values()))
R={'same number, other situation':lambda u,v:u[1]==v[1],'other number, same situation':lambda u,v:u[1]!=v[1] and u[0]==v[0],'other number, other situation':lambda u,v:u[1]!=v[1] and u[0]!=v[0],
 'sessions 1-2':lambda u,v:{u[1],v[1]}=={1,2},'sessions 2-3':lambda u,v:{u[1],v[1]}=={2,3},'sessions 1-3':lambda u,v:{u[1],v[1]}=={1,3}}
for k,f in R.items(): print(k,{a:rule(f,a) for a in z})
# 2 duplicated audio: exact runs and best alignment, for handles and full clips
def runs(x,n=40):
    x=x.astype(np.int64); out=set()
    w=np.lib.stride_tricks.sliding_window_view(x,n); ok=w.std(1)>3
    k=np.random.default_rng(0).integers(1,2**31,n); return set((w[ok]*k).sum(1).tolist())
HS=[runs(c['x']) for c in test]
ct=collections.Counter()
for i,j in itertools.combinations(range(len(test)),2):
    t=('same cat' if y[i]==y[j] else 'other cat')+(' same block' if D_.member[i]==D_.member[j] else ' same number' if ses[i]==ses[j] else ' other number')
    ct[t,'pairs']+=1; ct[t,'share exact 40-sample run']+=bool(HS[i]&HS[j])
for k in sorted(ct): print(*k,ct[k])
# full-clip xcorr maxima of the first & last .4 s against any place in another clip
N=65536; X=[c['x']-c['x'].mean() for c in test]; F=np.array([np.fft.rfft(x,N) for x in X]); cs=[np.r_[0,np.cumsum(x*x)] for x in X]
mx=collections.defaultdict(list)
for i in range(len(X)):
    for seg in (X[i][:3200],X[i][-3200:]):
        Q=np.conj(np.fft.rfft(seg,N)); nq=np.sqrt((seg**2).sum()); 
        if seg.std()<2: continue
        for j in range(len(X)):
            if i==j: continue
            t=('same cat' if y[i]==y[j] else 'other cat')+(' same block' if D_.member[i]==D_.member[j] else ' same number' if ses[i]==ses[j] else ' other number')
            c=np.fft.irfft(F[j]*Q,N)[:len(X[j])-3199]; mx[t].append((c/(nq*np.sqrt(np.maximum(cs[j][3200:]-cs[j][:-3200],1))+1e-9)).max())
for t,v in sorted(mx.items()): v=np.array(v); print('handle xcorr',t,len(v),'median',v.__class__(np.shape(0)) if 0 else round(float(np.median(v)),3),'99.9%',round(float(np.quantile(v,.999)),3),'max',round(float(v.max()),3),'n>.9',int((v>.9).sum()))
# 3 uncut recordings: which session numbers do matched clips carry?
names=sorted(os.listdir('/q')); home={c['cat'] for c in test}; src=collections.defaultdict(set); hit=0; nfile=0
for f in names:
    p=f.split('_')
    with wave.open('/q/'+f) as w: q=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float); fs=w.getframerate()
    if p[1] not in home: continue
    nfile+=1; M=1<<int(np.ceil(np.log2(len(q)+32768))); FQ=np.fft.rfft(q,M); cq=np.r_[0,np.cumsum(q*q)]
    for i,c in enumerate(test):
        if c['cat']!=p[1]: continue
        x=c['x'][2000:-2000]; L=len(x)
        if L>=len(q): continue
        r=np.fft.irfft(FQ*np.conj(np.fft.rfft(x,M)),M)[:len(q)-L+1]/np.sqrt((x*x).sum()*np.maximum(cq[L:]-cq[:-L],1))
        if r.max()>.98: hit+=1; src[f].add((c['ctx'],c['ses']))
print('uncut files from the home',nfile,'clips located',hit,'files whose clips carry >1 session number:',sum(len({s for _,s in v})>1 for v in src.values()),'files with clips:',len(src),'situation+session agrees with file prefix:',sum(all(a==f[0] for a,_ in v) for f,v in src.items()))
