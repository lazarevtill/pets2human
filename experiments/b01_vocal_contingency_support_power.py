"""B01 support check: power when simulated usable cues match the 134 counted in the reserved
sessions. No outcome is read. The main simulation reaches only 77 to 90 cues.

    python -m experiments.b01_vocal_contingency_support_power
"""

import numpy as np
from multiprocessing import Pool
import experiments.b01_vocal_contingency_simulation as m
from experiments.b01_vocal_contingency import flip_test, table, SEED
def studies(name,share,n,seed):
    o={**m.NULLS,**m.BEYOND,**m.EFFECTS}[name]; rng=np.random.default_rng([SEED,78,seed])
    # share = dog bouts per dog label; the main simulation uses 0.41, measured on the explored dogs
    want=np.array([(max(s[1],.3),max(share*s[2],2)) for d in m.SESSIONS for s in d]).T; scale=np.ones_like(want)
    for _ in range(4):
        made=[[s for d in st for s in d] for st in m.play(30,rng,scale,**o)]
        got=np.array([[(len(s[0]),len(s[1])) for s in st] for st in made]).mean(0).T; scale*=np.clip(want/np.maximum(got,.2),1/3,3)
    return np.array([table(st) for st in m.play(n,rng,scale,**o)])
def one(a):
    name,share,seed=a; r=studies(name,share,300,seed); p=np.array([flip_test(x)["p"] for x in r])
    return name,share,round(r[...,4].sum(1).mean(),0),round((p<.05).mean(),3),round((p<.01).mean(),3),round(float(np.median([flip_test(x)["ratio"] or 1 for x in r])),2)
if __name__=="__main__":
    grid=[(n,s,i) for i,(n,s) in enumerate((n,s) for s in (.25,.15,.08) for n in ("independent","dog_rate_x0.33","dog_rate_x2","dog_rate_x3"))]
    with Pool(8) as p:
        print("scenario  dog-bout share  mean cues  p<.05  p<.01  median ratio")
        for r in p.imap(one,grid): print(*r,flush=True)
