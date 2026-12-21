# independent waveform matching: exact normalized cross-correlation via FFT
import os,json,numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve
from multiprocessing import Pool
import warnings;warnings.filterwarnings('ignore')
C=sorted(os.listdir('/d'));Q=sorted(os.listdir('/e'))
def rd(p): return wavfile.read(p)[1].astype(float)
clips=[rd('/d/'+f) for f in C]
def one(q):
    y=rd('/e/'+q);out=[]
    cs=np.r_[0,np.cumsum(y)];cs2=np.r_[0,np.cumsum(y*y)]
    for i,x in enumerate(clips):
        n=len(x)
        # use the core plus handles; if the clip overhangs the file, fall back to core only
        best=(-1,None,None)
        for tag,(a,b) in {'full':(0,n),'core':(4000,n-4000)}.items():
            t=x[a:b];m=len(t)
            if m>len(y) or m<400: continue
            t=t-t.mean();num=fftconvolve(y,t[::-1],'valid')
            v=cs2[m:]-cs2[:-m]-(cs[m:]-cs[:-m])**2/m
            r=np.where(v>1e-3*m,num/np.sqrt(np.maximum(v,1e-9)*(t@t)),0)
            k=int(np.argmax(r))
            if r[k]>best[0]: best=(float(r[k]),k-a,tag)
        out.append((C[i],best))
    return q,len(y),out
if __name__=='__main__':
    with Pool(4) as p: R=p.map(one,Q,chunksize=1)
    json.dump(R,open('/c/match.json','w'))
    r=np.array([o[1][0] for q,n,l in R for o in l]);print(len(r),np.sum(r>.999),np.sum((r>.7)&(r<=.999)),r[r<=.999].max(), r[r>.9].min())
