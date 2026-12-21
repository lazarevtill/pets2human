# Independent implementation written from the frozen plan text only.
import os,re,warnings,collections,numpy as np
from scipy.io import wavfile
from scipy.fft import dct
warnings.filterwarnings('ignore')
SR=8000; LAB={'B':0,'F':1,'I':2}
def load(d):
    out=[]
    for f in sorted(os.listdir(d)):
        c,cat,br,sx,ow,rr=f[:-4].split('_')
        sr,x=wavfile.read(os.path.join(d,f)); assert sr==SR and x.dtype==np.int16
        out.append(dict(f=f,y=LAB[c],cat=cat,own=ow,ses=rr[0],ctr=int(rr[1:]),x=x.astype(float)))
    return out
def drop_minority_owner(R):
    by=collections.defaultdict(collections.Counter)
    for r in R: by[r['cat']][r['own']]+=1
    maj={c:v.most_common(1)[0][0] for c,v in by.items()}
    return [r for r in R if r['own']==maj[r['cat']]],[r for r in R if r['own']!=maj[r['cat']]]
def melbank(floor=False,nb=20,lo=100.,hi=3800.,nfft=256):
    m=lambda f:2595*np.log10(1+f/700); im=lambda q:700*(10**(q/2595)-1)
    e=im(np.linspace(m(lo),m(hi),nb+2)); k=np.arange(nfft//2+1)*SR/nfft
    if floor: e=np.floor((nfft+1)*e/SR)*SR/nfft
    B=np.zeros((nb,len(k)))
    for i in range(nb):
        a,b,c=e[i:i+3]
        for j,f in enumerate(k):
            if a<f<=b: B[i,j]=(f-a)/(b-a)
            elif b<f<c: B[i,j]=(c-f)/(c-b)
    return B
BANK=melbank(); WIN=0.5-0.5*np.cos(2*np.pi*np.arange(200)/199)
def ceps(seg,bank=None):
    bank=BANK if bank is None else bank
    s=seg-seg.mean(); n=(len(s)-200)//80+1
    fr=np.stack([s[80*i:80*i+200] for i in range(n)])*WIN
    P=np.abs(np.fft.rfft(fr,256))**2
    return dct(np.log(P@bank.T+1),type=2,norm='ortho',axis=1)[:,:13]
def pool(C): return np.r_[C.mean(0),C.std(0)]
def f_vocal(x,bank=None,dur=True):
    core=x[4000:len(x)-4000]; v=pool(ceps(core,bank))
    return np.r_[v,np.log(len(core)/SR)] if dur else v
def f_handles(x,bank=None,w=0.4):
    n=int(round(w*SR)); return pool(np.vstack([ceps(x[:n],bank),ceps(x[-n:],bank)]))
def fit_mlr(X,y,C=1.,K=3):
    """Newton on C*sum w_i*NLL_i + 0.5||W||^2, intercept unpenalised."""
    n,p=X.shape; cnt=np.bincount(y,minlength=K); w=C*n/(K*np.maximum(cnt,1))[y]
    A=np.c_[X,np.ones(n)]; q=p+1; T=np.zeros((K,q)); Y=np.eye(K)[y]
    R=np.r_[np.ones(p),0.]
    def obj(T):
        Z=A@T.T; Z-=Z.max(1,keepdims=True); L=np.log(np.exp(Z).sum(1))
        return (w*(L-Z[np.arange(n),y])).sum()+.5*(R*T*T).sum()
    o=obj(T)
    for it in range(60):
        Z=A@T.T; Z-=Z.max(1,keepdims=True); P=np.exp(Z); P/=P.sum(1,keepdims=True)
        G=((P-Y)*w[:,None]).T@A+R*T
        if np.abs(G).max()<1e-8: break
        H=np.zeros((K*q,K*q))
        for a in range(K):
            for b in range(a,K):
                h=A.T@(A*(w*P[:,a]*((a==b)-P[:,b]))[:,None])
                if a==b: h=h+np.diag(R)
                H[a*q:a*q+q,b*q:b*q+q]=h; H[b*q:b*q+q,a*q:a*q+q]=h.T
        # intercept shift direction is null; pin it
        u=np.zeros(K*q); u[p::q]=1; H+=np.outer(u,u)
        D=np.linalg.solve(H,G.ravel()).reshape(K,q); t=1.
        while True:
            o2=obj(T-t*D)
            if o2<=o+1e-12 or t<1e-8: break
            t/=2
        T=T-t*D; o=o2
    return T,np.abs(G).max()
def cv(X,y,g,K=3):
    pred=np.full(len(y),-1); gm=0
    for h in np.unique(g):
        train=g!=h
        mu=X[train].mean(0); sd=X[train].std(0); sd=np.where(sd>0,sd,1)
        T,gr=fit_mlr((X[train]-mu)/sd,y[train]); gm=max(gm,gr)
        Z=(X[~train]-mu)/sd
        pred[~train]=(np.c_[Z,np.ones(len(Z))]@T.T).argmax(1)
    return pred,gm
def cm(y,p,K=3): return np.bincount(y*K+p,minlength=K*K).reshape(K,K)
def mf1(M):
    M=np.asarray(M,float); tp=np.diagonal(M,axis1=-2,axis2=-1); d=M.sum(-1)+M.sum(-2)
    return np.where(d>0,2*tp/np.where(d>0,d,1),0).mean(-1)
