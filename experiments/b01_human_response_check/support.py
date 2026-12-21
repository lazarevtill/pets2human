from b01 import *
S=load(); P=prepare(S)
print('dates per dog', {len({p['date'] for p in P if p['dog']==d}) for d in {p['dog'] for p in P}})
print('max end - dur', max(max(b for _,b,_ in s['rows'])-s['dur'] for s in S), min(s['dur']-max(b for _,b,_ in s['rows']) for s in S), [s['dur'] for s in S][:5])
print('linear dog onsets after 1 s silence', sum(1 for p in P for k in range(10,p['n']) if p['d'][k] and not any(p['d'][k-10:k])))
print('incl k<10', sum(1 for p in P for k in range(p['n']) if p['d'][k] and not any(p['d'][max(0,k-10):k])))
for b in (0,21):
    g=per_dog(P,back=b); u={d:len(L) for d,L in g.items() if L}
    dt={p['dog']:p['date'] for p in P}
    k={d for d in u if u[d]>=5}
    print(b,'usable cues',sum(u.values()),'dogs>=5',len(k),'dates',len({dt[d] for d in k}),'cues in those',sum(u[d] for d in k))
