"""(1) The placebo on complete candidates alone and on the first block alone. (2) Rows a stalled run (end 80-90) still misses: did a run
that ended at 95+ on the same set and solver solve them? (3) what a round brings when the critique had 0 or 1 miss."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from g_placebo import *
q=[d for d in P if tot(d)>=.7]
for y in ("full","first"): rp(y+" 70%+",q,S,["read","unread"],[lambda d:d["g"]],y); rp(y+" difference",q,lambda d:[(S(d)[0]-S(d)[1])/2,S(d)[0]+S(d)[1]],["read less unread","sum"],[lambda d:d["g"]],y)
last={}
for (e,c),order in orders.items():
    b=bench.get((e,c),{})
    ch=[x for x in evs if x.exp==e and x.camp==c]
    if not ch: continue
    z=max(ch,key=lambda x:(x.cyc,x.rnd)); a=z.crowned if z.ending!="held" else z.parent
    if a in b: last[e,c]=(runs_of[e,c][2],b[a])
done=defaultdict(list)
for k,(p,b) in last.items():
    if np.mean(list(b.values()))>=.95: done[p].append(b)
n=s=0; per=defaultdict(list)
for k,(p,b) in last.items():
    if .8<=np.mean(list(b.values()))<.9 and p in done:
        for r,v in b.items():
            if v<.5:
                w=[o[r] for o in done[p] if r in o]
                if w: per[p].append(np.mean(w))
print("still missed by runs ending 80-90, on sets where another run ended 95+: rows",sum(map(len,per.values())),"sets",len(per),"solved by those",np.mean([x for v in per.values() for x in v]).round(2) if per else None)
for lo,hi in ((0,2),(2,4),(4,8)):
    z=[d for d in data if lo<=d["M"]<hi and d["Lp"]<97]; by=defaultdict(list)
    for d in z: by[d["ds"]].append((d["mean"],d["best"],d["Lp"],100*(d["ev"].ending=="crowned")))
    e,se=boot(list(by.values()),lambda ss:np.mean([x for v in ss for x in v],0),300); print(f"misses read {lo}-{hi-1}, level under 97:",len(z),"sets",len(by),"mean, best, level, crowned %",e.round(1),"+-",se.round(1))
