# post hoc: inside cue windows, human-start rate per step while the dog is audible vs silent, true alignment vs slid
from b01 import *
P=prepare(load()); rng=random.Random(12)
for p in P: p['hs1']=[0]+[1 if p['h'][k] and not p['h'][k-1] else 0 for k in range(1,p['n'])]
def run(sl):
    q=[0]*4
    for p in P:
        s=rng.randrange(p['n']) if sl else 0
        for k in p['hs']:
            if p['st'][k-s]!=2: continue
            for j in range(k+3,min(k+21,p['n'])):
                b=2*p['d'][j-s]; q[b]+=1; q[b+1]+=p['hs1'][j]
                if p['hs1'][j]: break
    return q
f=lambda q:(round(q[1]/q[0],4),round(q[3]/q[2],4),round((q[3]/q[2])/(q[1]/q[0]),2))
o=run(0); Z=[run(1) for _ in range(200)]; r=sorted(f(z)[2] for z in Z)
print('true counts',o,'free rate, busy rate, ratio',f(o)); T=[sum(z[i] for z in Z) for i in range(4)]
print('slid mean',f(T),'ratio 95%',r[5],r[194],'mean starts free/busy per slide',T[1]/200,T[3]/200)
