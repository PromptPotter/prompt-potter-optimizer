"""Question 3: kinds of miss in front of the critique, and what the round then brought. Rounds 2+ (round 1 has no history)."""
from b3_luck import *
hist=defaultdict(list)
for p,arms in cb.items():
    for a,cs in arms.items():
        for row,s,e,camp,cyc,r,role,_ in cs:
            if role!="bench": hist[e,camp].append((r,a,row,s))
rate=defaultdict(lambda: defaultdict(list))
for p,arms in cb.items():
    for a,cs in arms.items():
        for row,s,e,camp,cyc,r,role,_ in cs: rate[p][row].append((a,(e,camp),s))
idx={id(d["ev"]):d for d in data}
rows=[]
for e in evs:
    d=idx.get(id(e))
    if d is None or e.rnd<2: continue
    was=defaultdict(list)
    for r,a,row,s in hist[e.exp,e.camp]:
        if r<e.rnd and a!=e.parent: was[row].append(s)
    prev=[x for x in evs if x.cyc==e.cyc and x.rnd<e.rnd and x.crowned==e.parent]
    gp=prev[-1].adopted if prev else None
    gph={row:s for r,a,row,s in hist[e.exp,e.camp] if a==gp and r<e.rnd}
    miss=[q for q,s in e.read.items() if s<.5]
    k=Counter("reach" if any(x>=.5 for x in was[q]) else "never" if len(was[q])>=2 else "thin" for q in miss)
    easy=[]
    for q in miss:
        z=[s for a,c,s in rate[e.pool][q] if a!=e.parent and c!=(e.exp,e.camp)]
        if len(z)>=3: easy.append(np.mean(z))
    rows.append(dict(d,reach=k["reach"],never=k["never"],thin=k["thin"],broke=sum(gph.get(q,0)>=.5 for q in miss),
        easy=np.mean(easy) if easy else np.nan,hope=np.mean(np.array(easy)<.1) if easy else np.nan,known=len(easy)))
print("critiques, rounds 2+",len(rows))
print("level | critiques | misses: in reach, never (2+ tries), too few tries | broken by the last crown")
for i in range(5):
    z=[d for d in rows if band(d["L"]/100)==i]
    if z: print(bname(i),len(z),[round(np.mean([d[k] for d in z]),1) for k in ("reach","never","thin","broke")])
l=lambda x:np.log2(x+1)
H=((0,"half 0"),(1,"half 1"),(None,"both"))
for y in ("mean","best"):
    for h,t in H:
        z=[d for d in rows if h is None or half(d["ds"])==h]
        rep(f"{y} {t}",z,lambda d:[d["L"],l(d["reach"]),l(d["never"]+d["thin"]),d["stood"]>1],["level","x2 in reach","x2 never solved"],y=y,n=150)
        rep(f"{y} {t}",z,lambda d:[d["L"],lm(d),l(d["broke"]),d["stood"]>1],["level","x2 misses","x2 broken by the last crown","stood longer"],y=y,n=150)
        rep(f"{y} {t}",[d for d in z if d["known"]>=3],lambda d:[d["L"],lm(d),10*d["easy"],d["stood"]>1],["level","x2 misses","misses 10 points easier for others"],y=y,n=150)
z=[d for d in rows if d["L"]>=65]
rep("65+ mean",z,lambda d:[d["L"],l(d["reach"]),l(d["never"]+d["thin"])],["level","x2 in reach","x2 never solved"],n=150)
print("-- before rounds that crowned a truly better prompt (hidden rows, own sets) against rounds that did not")
g=defaultdict(list)
for d in rows:
    e=d["ev"]; b=bench.get((e.exp,e.camp),{})
    if e.parent in b and e.crowned in b:
        gain=100*(np.mean(list(b[e.crowned].values()))-np.mean(list(b[e.parent].values()))) if e.crowned!=e.parent else 0
        g[band(d["L"]/100),gain>2].append((d["M"],d["reach"]/max(1,d["M"]),d["never"]/max(1,d["M"]),d["easy"],gain))
for k in sorted(g): print(bname(k[0]),"gained" if k[1] else "did not",len(g[k]),"misses, share in reach, never, easiness for others, gain",np.nanmean(np.array(g[k],float),0).round(2))
