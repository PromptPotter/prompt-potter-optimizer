"""Round 1: how many different draws a start prompt was read on; and how many misses the critique's text really grows with."""
from lib import *
evs,cb,bench,runs_of,orders,calls=build()
g=defaultdict(list)
for e in evs:
    if e.rnd==1: g[e.pool,e.parent].append(e)
print("start prompts",len(g),"critiques",sum(map(len,g.values())))
for grp in GROUPS:
    k=[v for v in g.values() if v[0].group==grp]
    print(grp,"prompts",len(k),"critiques",sum(map(len,k)),"different draws",sum(len({frozenset(e.read) for e in v}) for v in k),
      "sd of misses inside a prompt",round(np.sqrt(np.mean([np.var([e.M for e in v],ddof=1) for v in k if len(v)>1])),2),
      "mean misses",round(np.mean([e.M for v in k for e in v]),1),
      "binomial sd",round(np.sqrt(np.mean([e.M*(1-e.M/e.n) for v in k for e in v])),2))
# input tokens of the critique against its misses, inside a set and optimizer
labs=C.labels()
print("\ntokens the critique's request grows by, per extra miss, by how many misses there are (within set x experiment x round 1 or later)")
for grp in GROUPS:
    pts=defaultdict(list)
    for e in evs:
        t=calls.get((e.exp,e.cyc,e.rnd,"l1_critique"))
        if t and t[0]>0: pts[e.pool,e.exp,min(e.rnd,2)].append((e.M,t[0]))
    for lo,hi in ((0,6),(6,12),(12,20),(20,35),(35,100)):
        X,Y=[],[]
        for k,v in pts.items():
            if GROUP[k[1]]!=grp: continue
            w=[(m,t) for m,t in v if lo<=m<hi]
            if len(w)>1:
                a=np.array(w,float); a-=a.mean(0); X+=list(a[:,0]); Y+=list(a[:,1])
        X,Y=np.array(X),np.array(Y)
        if len(X)>8 and (X**2).sum()>5: 
            b=(X*Y).sum()/(X*X).sum(); se=np.sqrt(((Y-b*X)**2).sum()/max(1,len(X)-2)/(X*X).sum()); print(f"{grp} misses {lo}-{hi}: {b:6.0f} +-{se:.0f} tokens a miss ({len(X)} critiques)")
    m=[calls[e.exp,e.cyc,e.rnd,"l1_critique"] for e in evs if e.group==grp and (e.exp,e.cyc,e.rnd,"l1_critique") in calls]
    m=[x for x in m if x[0]>0]
    print(grp,"critique call: median in, out, cents",[round(float(np.median([x[i] for x in m])),5) for i in (0,1)],round(100*np.median([x[2] for x in m]),4),"no critique call (a carried or missing one):",sum((e.exp,e.cyc,e.rnd,"l1_critique") not in calls for e in evs if e.group==grp))
z=[e for e in evs if e.M==0]; print("critiques with NO miss",len(z),Counter(e.group for e in z),"critique called?",Counter((e.exp,e.cyc,e.rnd,"l1_critique") in calls for e in z))
z=[e for e in evs if e.M==1]; print("critiques with ONE miss",len(z),Counter(e.group for e in z))
