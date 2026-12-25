import pickle; from final import *
from crown import KS
J,Z=pickle.load(open("/tmp/crown.pkl","rb"))
def line(W,k,ref):
    r=[]
    for hf in (0,1,None):
        v={}; [v.setdefault(w[0],[]).append(100*(w[4][k][0]-(w[4][ref][0] if ref else 0))) for w in W if hf is None or half(w[0])==hf]; r.append("%+.1f±%.1f"%boot(v))
    return r
for g in GROUPS:
    for K in KS[g]:
        W=[w for (gg,e),z in zip(J,Z) if gg==g for w in z if w[1]==K]; C=[w for w in W if w[2]]
        print(f"\n{g} K={K}: rounds {len(W)} (complete {len(C)}); lift a round of today's rule: all {line(W,'today',None)} complete {line(C,'today',None)}")
        for k in W[0][4]:
            print(f"  {k:44} against today: {'  '.join(line(W,k,'today'))}  | complete {line(C,k,'today')[2]} | crowns {np.mean([w[4][k][1] for w in W]):.2f}")
