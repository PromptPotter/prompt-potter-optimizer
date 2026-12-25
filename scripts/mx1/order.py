from base import *
from cells import held_out, labels
lab=labels()
for e in HIDDEN:
    n=bad=0; ga=[];gb=[]; ex=None; le=[]
    for R in runs(e):
        cr=[l for i,r,a,l,z in R.rounds if z in("crowned","reelected") and r]
        org=R.rounds[0][3]; last=cr[-1] if cr else org; f=list(R.bench)[-1]
        sc={a:np.mean(list(c.values())) for a,c in R.bench.items()}
        n+=1; bad+= f!=last; ga.append(sc[f]-sc[list(R.bench)[0]]); gb.append(sc.get(last,np.nan)-sc[org])
        l=lab.get((e,R.camp)); 
        if l: le.append((float(l["end_gain"] or "nan"),gb[-1],ga[-1]))
        if f!=last and ex is None: ex=(R.cycles,[ (a[:4],round(s,3)) for a,s in sc.items()],[x[:4] for x in cr])
    le=np.array(le)
    print(e,"runs",n,"last filed is not last crowned",bad,"gain by file order %+.1f, by crown %+.1f"%(100*np.mean(ga),100*np.nanmean(gb)),"label end_gain agrees with crown/order:",(np.abs(le[:,0]-le[:,1])<.002).mean() if len(le) else None,(np.abs(le[:,0]-le[:,2])<.002).mean() if len(le) else None, ex)
