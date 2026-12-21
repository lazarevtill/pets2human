import csv,glob,os,random,math,collections
from fractions import Fraction as F
import numpy as np
R='/d/ann/04 Annotations/'
MAP1=dict(A='Growl',B='Whine',C='Bark/yelp',D='Moan',E='Pant',F='Cough/woof',G='Howl',H='Grunt',I='Other',J='Sneeze',K='Shake',L='Human')
def meta():
    rows=list(csv.DictReader(open('/d/zip/meta.csv',encoding='utf-8-sig'),delimiter=';'))
    dates=sorted({r['Recording_date'] for r in rows}); random.Random(20261221).shuffle(dates)
    ex=set(dates[:4])
    return [dict(k=r['Audio_file'][:-4],dog=r['ID_dog'],ses=r['Session'],part='explored' if r['Recording_date'] in ex else 'reserved',dur=float(r['Total_duration-s'])) for r in rows]
def four(l): return l if l in('Pant','Growl','Grunt') else 'other'
def load(k,layer=2):
    calls=[];hum=[]
    if layer==2:
        for l in open(R+'SecondLayer/'+[f for f in os.listdir(R+'SecondLayer') if f.startswith(k+'.')][0],encoding='utf-8-sig').read().splitlines()[1:]:
            if not l.strip(): continue
            a,t,x,b=l.split('\t'); (calls if t.strip()=='calls' else hum).append((F(a),F(b),four(x.strip())))
    else:
        for l in open(R+'FirstLayer/'+k+'.Table.1.selections.txt',encoding='utf-8-sig').read().splitlines()[1:]:
            if not l.strip(): continue
            p=l.split('\t'); lab=MAP1.get(p[5].strip() if len(p)>5 else '','BLANK')
            (hum if lab=='Human' else calls).append((F(p[3]),F(p[4]),four(lab)))
    return sorted(calls),sorted(hum)
def join(c,gap=1):
    o=[]
    for s in c:
        if o and o[-1][2]==s[2] and s[0]-o[-1][1]<gap: o[-1]=(o[-1][0],max(o[-1][1],s[1]),s[2])
        else: o.append(s)
    return o
def points(c,hum=None,block=None,rule3=True,bi=2,cum=False,maxgap=10):
    P=[]
    for i in range(len(c)-3):
        q=c[i:i+4]
        off=[x[1] for x in q]
        if cum: off=[max(off[:j+1]) for j in range(4)]
        if any(q[j+1][0]-off[j]>maxgap for j in range(3)): continue
        if any(q[j+1][0]==q[j][0] for j in range(3)): continue
        t=[x[2] for x in q]
        if rule3 and t[1]==t[2]!=t[0]: continue
        if hum is not None and any(h[0]<q[3][0] and h[1]>q[0][0] for h in hum): continue
        r=(q[1][0]-q[0][0])/(q[2][0]-q[0][0])
        P.append((tuple(t[:3])+((int(q[bi][0]//block),) if block else ()),r,t[3]!=t[2]))
    return P
def dogauc(P):
    G=collections.defaultdict(lambda:([],[]))
    for s,r,y in P: G[s][0 if y else 1].append(r)
    n=w=0.0
    for S,K in G.values():
        m,k=len(S),len(K)
        if not m or not k: continue
        u=sum((a>b)+.5*(a==b) for a in S for b in K)
        n+=u/(m+k+1); w+=m*k/(m+k+1)
    return (n/w if w else float('nan')),w
def test(x,w,alpha=.05):
    x=np.array(x);w=np.array(w);n=len(x);d=w*(x-.5)
    if n==0: return {}
    B=((np.arange(2**n)[:,None]>>np.arange(n))&1)
    sg=1-2*B; T=abs(d.sum()); p=float(np.mean(np.abs(sg@d)>=T-1e-12))
    m=np.sort((B[1:]@(w*x))/(B[1:]@w)); k=int(alpha/2*2**n)
    ci=[float(m[k-1]),float(m[2**n-1-k])] if k>=1 else [0.,1.]
    return dict(n=n,info=float(w.sum()),auc=float((w*x).sum()/w.sum()),p=p,ci=ci)
