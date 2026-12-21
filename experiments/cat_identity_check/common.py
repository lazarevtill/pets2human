"""Independent replay from the plan text only."""
import os, re, json, wave, collections
import numpy as np
D='/d'
def load():
    clips=[]
    for f in sorted(os.listdir(D)):
        m=re.match(r'^([A-Z])_([A-Z0-9]+)_([A-Z]+)_([A-Z]+)_([A-Z0-9]+)_(\d)(\d\d)\.wav$',f)
        assert m,f
        with wave.open(os.path.join(D,f)) as w:
            assert w.getnchannels()==1 and w.getsampwidth()==2,(f,w.getparams())
            fs=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float)
        clips.append(dict(f=f,ctx=m[1],cat=m[2],breed=m[3],sex=m[4],owner=m[5],ses=int(m[6]),n=int(m[7]),x=x,fs=fs))
    # drop minority owner code
    own=collections.defaultdict(collections.Counter)
    for c in clips: own[c['cat']][c['owner']]+=1
    keep=[c for c in clips if c['owner']==own[c['cat']].most_common(1)[0][0]]
    return clips,keep
def split(keep):
    cats=collections.defaultdict(set)
    for c in keep: cats[c['owner']].add(c['cat'])
    home=max(cats,key=lambda o:len(cats[o]))
    test=[c for c in keep if c['owner']==home]; metric=[c for c in keep if c['owner']!=home]
    return test,metric,cats
# HTK mel filterbank, own implementation
def mel(f): return 2595*np.log10(1+f/700)
def imel(m): return 700*(10**(m/2595)-1)
def fbank(fs=8000,nfft=256,nb=20,lo=100,hi=3800):
    e=imel(np.linspace(mel(lo),mel(hi),nb+2)); fr=np.arange(nfft//2+1)*fs/nfft
    H=np.zeros((nb,len(fr)))
    for b in range(nb):
        l,c,r=e[b:b+3]
        H[b]=np.clip(np.minimum((fr-l)/(c-l),(r-fr)/(r-c)),0,None)
    return H
def dctm(n=20,k=13):
    i=np.arange(n); M=np.array([np.cos(np.pi*q*(2*i+1)/(2*n)) for q in range(k)])*np.sqrt(2/n); M[0]/=np.sqrt(2); return M
H=fbank(); C=dctm(); WIN=0.5-0.5*np.cos(2*np.pi*np.arange(200)/199)
def frames(x):
    x=x-x.mean(); n=1+(len(x)-200)//80
    idx=np.arange(200)[None]+80*np.arange(n)[:,None]
    return x[idx]*WIN
def logbands(x):
    P=np.abs(np.fft.rfft(frames(x),256))**2
    return np.log(P@H.T+1)
def ceps(x): return logbands(x)@C.T
def summ(c): return np.r_[c[:,1:].mean(0),c.std(0)]
def vocal(x,fs=8000):
    v=x[fs//2:len(x)-fs//2]; return np.r_[summ(ceps(v)),np.log(len(v)/fs)]
def handles(x,fs=8000):
    k=int(.4*fs); return summ(np.vstack([ceps(x[:k]),ceps(x[-k:])]))
def whitener(X,cats):
    cats=np.array(cats); R=X.copy(); u=np.unique(cats)
    for c in u: R[cats==c]-=R[cats==c].mean(0)
    S=R.T@R/(len(X)-len(u)); s=np.sqrt(np.diag(S)); K=S/np.outer(s,s)
    w,V=np.linalg.eigh(.5*K+.5*np.eye(len(s)))
    return np.diag(1/s)@(V@np.diag(w**-.5)@V.T)
class Design:
    """blocks, cells, matches. sexes for same-sex filter"""
    def __init__(s,test):
        cnt=collections.Counter(c['cat'] for c in test)
        s.names=sorted(cnt,key=lambda k:(-cnt[k],k)); s.cid={k:i for i,k in enumerate(s.names)}
        s.sex=[next(c['sex'] for c in test if c['cat']==k) for k in s.names]
        s.blocks=sorted({(c['ctx'],c['ses'],s.cid[c['cat']]) for c in test}); s.bi={b:i for i,b in enumerate(s.blocks)}
        s.member=np.array([s.bi[(c['ctx'],c['ses'],s.cid[c['cat']])] for c in test])
        s.cells=sorted({b[:2] for b in s.blocks}); s.cnt=[cnt[k] for k in s.names]
        s.m=[]
        for a in range(len(s.cells)):
            for b in range(a+1,len(s.cells)):
                u,v=s.cells[a],s.cells[b]
                if u[1]==v[1]: continue
                for i in range(10):
                    for j in range(i+1,10):
                        q=[(*u,i),(*u,j),(*v,i),(*v,j)]
                        if all(t in s.bi for t in q): s.m.append((i,j,u,v,*[s.bi[t] for t in q]))
    def block(s,X,W=None):
        Z=X if W is None else X@W
        return np.array([Z[s.member==b].mean(0) for b in range(len(s.blocks))])
    def acc(s,B,filt=None,perm=None,detail=False):
        """perm: (n,blocks) array: perm[k,b]= index of block whose vector sits at slot b."""
        G=B@B.T; m=[t for t in s.m if filt is None or filt(t)]
        I=np.array([t[4:] for t in m]); 
        if perm is None: perm=np.arange(len(B))[None]
        ai,aj,bi,bj=[perm[:,I[:,k]] for k in range(4)]
        d=G[ai,bi]+G[aj,bj]-G[ai,bj]-G[aj,bi]
        tol=1e-9*np.abs(G).max(); sc=np.where(d>tol,1.,np.where(d<-tol,0.,.5))
        pr=collections.defaultdict(list)
        for k,t in enumerate(m): pr[t[:2]].append(k)
        A=np.stack([sc[:,ix].mean(1) for ix in pr.values()],1); r=A.mean(1)
        if detail: return r,dict(zip(pr,A.T)),len(m)
        return r
    def perms(s,n,seed):
        rng=np.random.default_rng(seed); P=np.tile(np.arange(len(s.blocks)),(n,1))
        for c in s.cells:
            ix=np.array([i for i,b in enumerate(s.blocks) if b[:2]==c])
            P[1:,ix]=ix[np.argsort(rng.random((n-1,len(ix))),1)]
        return P
