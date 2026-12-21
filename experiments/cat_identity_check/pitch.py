"""YIN F0 (de Cheveigne & Kawahara 2002), own implementation; not the plan's Boersma autocorrelation."""
import numpy as np
from scipy.signal import resample_poly
def yin(x,fs=8000,lo=100,hi=1333,thr=.15,hop=.01,win=.025,gate=25):
    x=resample_poly(x-x.mean(),4,1); fs*=4
    W=int(win*fs); tmax=int(fs/lo)+2; tmin=int(fs/hi); h=int(hop*fs); L=W+tmax
    n=1+(len(x)-L)//h; f=np.full(n,np.nan); e=np.empty(n)
    nf=1<<int(np.ceil(np.log2(L+W)))
    for k in range(n):
        s=x[k*h:k*h+L]; a=s[:W]; e[k]=10*np.log10((s*s).mean()+1e-9)
        r=np.fft.irfft(np.fft.rfft(s,nf)*np.conj(np.fft.rfft(a,nf)),nf)[:tmax]
        cs=np.r_[0,np.cumsum(s*s)]; en=cs[W:W+tmax]-cs[:tmax]
        d=en[0]+en-2*r; d[0]=0
        c=np.ones(tmax); c[1:]=d[1:]*np.arange(1,tmax)/np.maximum(np.cumsum(d[1:]),1e-9)
        q=np.flatnonzero(c[tmin:tmax-1]<thr)
        if not len(q): continue
        t=tmin+q[0]
        while t+1<tmax-1 and c[t+1]<c[t]: t+=1
        a0,b0,c0=c[t-1],c[t],c[t+1]; den=a0-2*b0+c0; t=t+(0.5*(a0-c0)/den if den>0 else 0)
        f[k]=fs/t
    f[e<e.max()-gate]=np.nan
    return f
def pfeat(v,fs=8000):
    f=yin(v); ok=np.isfinite(f); l=np.log2(f[ok]) if ok.sum()>=5 else None
    dur=np.log(len(v)/fs)
    if l is None: return np.array([np.nan]*3+[dur])
    idx=np.flatnonzero(ok); k=max(1,len(l)//3)
    return np.array([np.median(l),np.subtract(*np.percentile(l,[90,10])),l[-k:].mean()-l[:k].mean(),dur])
