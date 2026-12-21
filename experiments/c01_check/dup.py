import sys,numpy as np
sys.path.insert(0,'/c'); from core import *
from scipy.signal import correlate
R0=load(sys.argv[1]); R,drop=drop_minority_owner(R0); a=drop[0]; print('dropped',len(drop))
def best(x,z):
    # max normalised correlation over lags with >=0.8 s overlap
    n,m=len(x),len(z); c=correlate(x,z,'full',method='fft'); lags=np.arange(-(m-1),n)
    cx=np.r_[0,np.cumsum(x*x)]; cz=np.r_[0,np.cumsum(z*z)]
    s=np.maximum(lags,0); e=np.minimum(n,lags+m); ov=e-s
    ok=ov>=6400; r=np.full(len(lags),-1.); s,e,l=s[ok],e[ok],lags[ok]
    r[ok]=c[ok]/np.sqrt((cx[e]-cx[s])*(cz[e-l]-cz[s-l])+1e-9); i=r.argmax(); return r[i],lags[i],ov[i]
res=[(best(a['x'],r['x']),r) for r in R0 if r is not a]; res.sort(key=lambda t:-t[0][0])
for (rr,l,ov),r in res[:4]:
    s=max(l,0); d=a['x'][s:s+ov]-r['x'][s-l:s-l+ov]
    print('r=%.6f lag=%.4fs overlap=%.3fs lens=%.4f/%.4f same_cat=%s same_label=%s same_session=%s maxabsdiff=%g peak=%g exact=%.4f'%(rr,l/8000,ov/8000,len(a['x'])/8000,len(r['x'])/8000,r['cat']==a['cat'],r['y']==a['y'],r['ses']==a['ses'],np.abs(d).max(),np.abs(a['x']).max(),(d==0).mean()))
