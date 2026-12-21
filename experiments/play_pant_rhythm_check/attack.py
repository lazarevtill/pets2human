import sys,collections; sys.path.insert(0,'/c')
from lib import *
rng=np.random.default_rng(7)
M=[m for m in meta() if m['part']=='reserved']
def strata(**kw):
    D=collections.defaultdict(lambda:collections.defaultdict(lambda:([],[])))
    for m in M:
        c,h=load(m['k'])
        for s,r,y in points(c,**kw): D[m['dog']][(m['ses'],)+s][0 if y else 1].append(float(r))
    out={}
    for d,G in D.items():
        g=[(np.array(S+K),len(S),len(K)) for S,K in G.values() if S and K]
        if sum(m*k/(m+k+1) for _,m,k in g)>=2: out[d]=g
    return out
def compile_(g):
    L=[]
    for r,m,k in g:
        N=len(r); rk=np.array([((r<x).sum()+.5*((r==x).sum()-1)) for x in r]); L.append((rk,m,k,N))
    return L
def simdog(L,beta,n):
    # tilt: choose which m of N points are switches with weight exp(beta*u), u=normalised rank (Gumbel top-m)
    num=np.zeros(n);w=0
    for rk,m,k,N in L:
        g=beta[:,None]*(rk/max(N-1,1)-.5)+rng.gumbel(size=(n,N))
        idx=np.argpartition(-g,m-1,axis=1)[:,:m]
        U=rk[idx].sum(1)-m*(m-1)/2
        num+=U/(N+1); w+=m*k/(N+1)
    return num/w,w
D={d:compile_(g) for d,g in strata().items()}; dogs=sorted(D); n=len(dogs)
W=np.array([sum(m*k/(N+1) for _,m,k,N in D[d]) for d in dogs]); SW=W.sum()
B=((np.arange(2**n)[:,None]>>np.arange(n))&1).astype(float)
def many(X): # rows data sets x dogs
    Z=(X-.5)*W; T=np.abs(Z.sum(1)); p=(np.abs(Z@(1-2*B).T)>=T[:,None]-1e-9).mean(1)
    k=int(.025*2**n); Mn=np.sort(0.5+(Z@B[1:].T)/(B[1:]@W),axis=1)
    return Z.sum(1)/SW+.5,p,Mn[:,k-1],Mn[:,2**n-1-k]
print('dogs',n,'info',SW.round(2),'effective dogs',(SW**2/(W**2).sum()).round(2),'max share',(W.max()/SW).round(3))
grid=np.linspace(-8,8,161)
curve=[np.array([simdog(D[d],np.full(400,b),400)[0].mean() for b in grid]) for d in dogs]
curve=[np.polyval(np.polyfit(grid,c,9),grid) for c in curve]
def beta_for(j,a): return np.interp(a,np.maximum.accumulate(curve[j]),grid)
def run(target,tau,n_=4000,link=None):
    A=np.full((n_,n),target)
    if tau: A=np.clip(A+rng.normal(0,tau,(n_,n)),.1,.9)
    X=np.stack([simdog(D[d],beta_for(j,A[:,j]),n_)[0] for j,d in enumerate(dogs)],1)
    est,p,lo,hi=many(X)
    return est,p,lo,hi,A
print('PLANT into real reserved strata: target tau | mean est | P(p<.05) P(p<.01) | coverage(pop mean) coverage(realised w-mean) | halfwidth | P(CI inside .40-.60)')
for tau in (0,.05,.1):
    for t in (.5,.55,.58,.59,.60,.61,.62,.65,.67):
        if tau and t not in(.5,.59,.62): continue
        e,p,lo,hi,A=run(t,tau); real=(A*W).sum(1)/SW
        print(t,tau,'|',e.mean().round(3),'|',(p<=.05).mean().round(3),(p<=.01).mean().round(3),'|',((lo<=t)&(t<=hi)).mean().round(3),((lo<=real)&(real<=hi)).mean().round(3),'|',((hi-lo)/2).mean().round(3),'|',((lo>.4)&(hi<.6)).mean().round(3))
# heterogeneity
obs=strata(); x=[]
for d in dogs:
    num=0
    for r,m,k in obs[d]:
        a,b=r[:m],r[m:]; num+=((a[:,None]>b).sum()+.5*(a[:,None]==b).sum())/(m+k+1)
    x.append(num/W[dogs.index(d)])
x=np.array(x)
def Q(X): mu=(X*W).sum(-1,keepdims=True)/SW; return 12*(W*(X-mu)**2).sum(-1)
def Q0(X): return 12*(W*(X-.5)**2).sum(-1)
N=20000
X0=np.stack([simdog(D[d],np.zeros(N),N)[0] for d in dogs],1)
print('obs mean',((x*W).sum()/SW).round(4),'Q het',Q(x[None])[0].round(2),'shuffle mean',Q(X0).mean().round(2),'p(het)',((Q(X0)>=Q(x[None])).mean()).round(3),'| omnibus around .5',Q0(x[None])[0].round(2),'p',((Q0(X0)>=Q0(x[None])).mean()).round(3))
z=(x-.5)*np.sqrt(12*W); print('per-dog |z| max',np.abs(z).max().round(2),'dogs above .5:',(x>.5).sum(),'of',n)
crit=np.quantile(Q(X0),.95)
for tau in(.05,.08,.1,.12,.15,.2):
    *_,A=None,None
    A=np.clip(.5+rng.normal(0,tau,(4000,n)),.05,.95)
    X=np.stack([simdog(D[d],beta_for(j,A[:,j]),4000)[0] for j,d in enumerate(dogs)],1)
    print('  power to see dog-to-dog SD',tau,(Q(X)>crit).mean().round(3))
# opposite directions: half of the information at +e, rest at -e
for e in(.08,.1,.12,.15):
    s=np.array([rng.permutation([1]*(n//2)+[-1]*(n-n//2)) for _ in range(4000)])
    A=.5+e*s; X=np.stack([simdog(D[d],beta_for(j,A[:,j]),4000)[0] for j,d in enumerate(dogs)],1)
    est,p,lo,hi=many(X)
    print('  split dogs +/-',e,'het test power',(Q(X)>crit).mean().round(3),'primary p<.05',(p<=.05).mean().round(3),'falsifier met',((p>.05)&(lo>.4)&(hi<.6)).mean().round(3))
# rule 3
print('RULE 3')
def an(filt=None,rule3=False,**kw):
    T=collections.defaultdict(list)
    for m in M:
        c,h=load(m['k'])
        for s,r,y in points(c,rule3=rule3,**kw):
            ex=s[1]==s[2]!=s[0]
            if filt is None or filt==ex: T[m['dog']].append(((m['ses'],)+s,r,y))
    q=[dogauc(P) for P in T.values()]; tot=sum(w for _,w in q); q=[t for t in q if t[1]>=2]
    r=test([a for a,_ in q],[w for _,w in q]); r['pts']=sum(map(len,T.values())); r['sw']=sum(y for P in T.values() for *_,y in P); r['info_all']=tot; return r
fm=lambda r:{k:(round(v,4) if isinstance(v,float) else [round(t,3) for t in v] if isinstance(v,list) else v) for k,v in r.items()}
print(' kept',fm(an(False))); print(' excluded only',fm(an(True))); print(' all, no rule 3',fm(an(None)))
# robustness of suggestive checks
print('S1 grid shift / block length')
def s1(block,off):
    T=collections.defaultdict(list)
    for m in M:
        c,h=load(m['k']); c=[(a+off,b+off,k) for a,b,k in c]
        T[m['dog']]+=[((m['ses'],)+s,r,y) for s,r,y in points(c,block=block)]
    q=[t for t in(dogauc(P) for P in T.values()) if t[1]>=2]; return test([a for a,_ in q],[w for _,w in q])
R=[s1(120,o) for o in range(0,120,10)]
print(' shift 0..110: auc',[round(r['auc'],3) for r in R],'p',[round(r['p'],3) for r in R])
for b in(60,90,180,240): r=s1(b,0); print(' block',b,round(r['auc'],3),round(r['p'],3),'n',r['n'])
print('S3 merge threshold')
for g in(.25,.5,.75,1,1.25,1.5,2,3):
    T=collections.defaultdict(list)
    for m in M: T[m['dog']]+=[((m['ses'],)+s,r,y) for s,r,y in points(join(load(m['k'])[0],F(g)))]
    q=[t for t in(dogauc(P) for P in T.values()) if t[1]>=2]; r=test([a for a,_ in q],[w for _,w in q]); print(' ',g,round(r['auc'],3),round(r['p'],3),'n',r['n'],'info',round(r['info'],1))
