import os,re,json,collections,itertools,numpy as np
from scipy.io import wavfile
SR=8000
pat=re.compile(r'^([BFI])_([A-Z0-9]+)_([A-Z]+)_([A-Z]+)_([A-Z0-9]+)_(\d)(\d\d)\.wav$')
def frames_power(x,w=200,h=80):
    if len(x)<w: return np.array([np.mean(x**2)])
    i=np.arange(0,len(x)-w+1,h)[:,None]+np.arange(w); return np.mean(x[i]**2,1)
db=lambda p:10*np.log10(np.maximum(p,1e-12))
def load(edge=3200):
    rows=[];own=collections.defaultdict(collections.Counter);fs=sorted(os.listdir('/d'))
    for f in fs: g=pat.match(f).groups();own[g[1]][g[4]]+=1
    for f in fs:
        c,cat,br,sx,ow,r,nn=pat.match(f).groups()
        if own[cat].most_common(1)[0][0]!=ow: continue   # mistyped owner code
        x=wavfile.read('/d/'+f)[1].astype(float);n=len(x);core=x[4000:n-4000]
        pc=db(frames_power(core));pk=pc.max();j=np.flatnonzero(pc>=pk-15)
        hf=np.r_[frames_power(x[:edge]),frames_power(x[n-edge:])]
        rows.append(dict(f=f,ctx=c,cat=cat,home=ow,sess=(c,cat,ow,r),num=int(nn),dur=n/SR-1.0,
            t15=(j[-1]-j[0])*.01+.025,bg=float(db(np.median(hf))),gap=float(pk-db(hf).max())))
    # corrected order for the one session: isolation, 20 kept clips, last number 21
    s=collections.defaultdict(list)
    for r in rows: s[r['sess']].append(r)
    odd=[k for k,v in s.items() if k[0]=='I' and len(v)==20 and max(r['num'] for r in v)==21];assert len(odd)==1
    mv={18:7.5,19:15.5,20:16.5,21:17.5}
    for r in rows: r['pos']=mv.get(r['num'],r['num']) if r['sess']==odd[0] else r['num']
    return rows
def sessions(rows,key='sess',m=3):
    s=collections.defaultdict(list)
    for r in rows: s[r[key]].append(r)
    return [sorted(v,key=lambda r:r['pos']) for k,v in sorted(s.items()) if len(v)>=m]
def tau(v):
    v=np.asarray(v);n=len(v);d=np.sign(v[None,:]-v[:,None]);return d[np.triu_indices(n,1)].sum()/(n*(n-1)/2)
def unit_means(ss,meas,unit='home'):
    a=collections.defaultdict(list)
    for v in ss: a[v[0][unit]].append((tau([r[meas] for r in v]),len(v)-1))
    k=sorted(a);x=np.array([np.average([t for t,_ in a[u]],weights=[w for _,w in a[u]]) for u in k]);w=np.array([sum(w for _,w in a[u]) for u in k],float)
    return k,x,np.sqrt(w)
_S={}
def signs(k):
    if k not in _S:
        b=(np.arange(2**k)[:,None]>>np.arange(k))&1;_S[k]=(1-2*b).astype(np.int8)
    return _S[k]
def pval(x,w):
    a=w*x;t=np.abs(signs(len(x))@a);return float(np.mean(t>=abs(a.sum())-1e-9))
def interval(x,w,al=.05,step=5e-4):
    # all tau0 not rejected
    g=np.arange(-1.5,1.5+step/2,step);P=np.array([pval(x-t,w) for t in g]);ok=g[P>al]
    def edge(lo,hi): # lo rejected, hi accepted
        for _ in range(40):
            m=(lo+hi)/2
            if pval(x-m,w)>al: hi=m
            else: lo=m
        return hi
    return float(edge(ok[0]-step,ok[0])),float(edge(ok[-1]+step,ok[-1]))
def run(ss,meas='dur',unit='home',ci=True):
    k,x,w=unit_means(ss,meas,unit);o=dict(sessions=len(ss),calls=sum(map(len,ss)),units=len(k),cats=len({v[0]['cat'] for v in ss}),est=float((w*x).sum()/w.sum()),p=pval(x,w))
    if ci and len(k)>=6: o['ci']=interval(x,w)
    o['pos_units']=int((x>0).sum());o['maxw']=float(w.max()/w.sum());return o
