"""Question 5: what the rule costs by stage and what the replay test needs."""
from b2_luck import *
print("== before a critique, ask the standing prompt alone fresh rows until it holds k misses, at most m more")
allv=[]
for e in evs:
    o=np.array(list(others(cb,e).values())); L=(o.sum()+sum(e.read.values())+.5)/(len(o)+e.n+1); allv.append((e,L))
runs=Counter(); 
for e in evs: runs[e.group]+=0
nr={g:len({(e.exp,e.camp) for e in evs if e.group==g}) for g in GROUPS}
def need(M,L,k,m):  # expected rows, negative binomial cut at m
    if M>=k: return 0.,0.
    p=1-L; q=np.zeros(k-M+1); q[0]=1; ex=0
    for _ in range(m):
        a=q[:-1].sum(); ex+=a; n=q.copy(); n[:-1]=q[:-1]*(1-p); n[1:]+=q[:-1]*p; q=n
    return ex,q[-1]
for k,m in ((8,40),(8,80),(8,160),(12,80)):
    for g in GROUPS:
        out=[]; tot=0; tr=0
        for i in range(5):
            z=[(e,L) for e,L in allv if e.group==g and band(min(L,.999))==i]
            if not z: continue
            x=[need(e.M,L,k,m) for e,L in z]; c=[a[0]*e.price*100 for a,(e,L) in zip(x,z)]; tot+=sum(c)
            out.append(f"{bname(i)}: fires {np.mean([e.M<k for e,_ in z]):.2f}, rows {np.mean([a[0] for a in x]):.0f}, reaches k {np.mean([a[1] if e.M<k else 1 for a,(e,_) in zip(x,z)]):.2f}, cents {np.mean(c):.3f}")
        print(f"k{k} m{m} {g}: {tot/nr[g]:.3f} cents a run | "+" ; ".join(out))
print("== stopped short: at a true level of 97+ the rule asks its whole m for nothing: critiques there",sum(L>=.97 for _,L in allv),"of",len(allv))
print("== prices: cents an answer, critique call, generate call (medians)")
for g in GROUPS:
    z=[e for e in evs if e.group==g]
    f=lambda nd:np.median([calls[e.exp,e.cyc,e.rnd,nd][2] for e in z if (e.exp,e.cyc,e.rnd,nd) in calls and calls[e.exp,e.cyc,e.rnd,nd][2]>0])*100
    print(g,round(100*np.median([e.price for e in z]),5),round(f("l1_critique"),4),round(f("l1_generate"),4))
print("== noise of a replay: sd of a round's mean lift among critiques of the SAME prompt on the SAME rows")
grp=defaultdict(list)
for d in data:
    e=d["ev"]
    if d["rnd"]==1: grp[e.pool,e.parent,frozenset(e.read)].append(d)
for lab,ok in (("own",lambda g:g=="own"),("public",lambda g:g=="public"),("house",lambda g:g=="house")):
    v=[(np.var([d[y] for d in q],ddof=1),np.mean([d["v"] for d in q]),y) for q in grp.values() if len(q)>1 and ok(q[0]["g"]) for y in ("mean","best")]
    for y in ("mean","best"): w=[a for a in v if a[2]==y]; print(lab,y,"sd",np.sqrt(np.mean([a[0] for a in w])).round(1),"of it rows and candidates",np.sqrt(np.mean([a[1] for a in w])).round(1),"groups",len(w))
hi=[d for d in data if 80<=d["L"]<97]
b=gfit_b=None
print("high-level critiques (80-97), distinct standing prompts",len({(d["ev"].pool,d["ev"].parent) for d in hi}),"sets",len({d["ds"] for d in hi}),"sd of mean lift",np.std([d["mean"] for d in hi]).round(1),"best",np.std([d["best"] for d in hi]).round(1),"rows+candidates",np.sqrt(np.mean([d["v"] for d in hi])).round(1))
A=[(e.pool,e.parent,e.ds,e.group) for e,L in allv if .8<=L<.97]; print("all critiques 80-97",len(A),"distinct prompts",len({a[:2] for a in A}),"sets",len({a[2] for a in A}),Counter(a[3] for a in A))
print("== hint in the table: 80-99, fewer than 6 misses against 6 and more, by group, level taken out at -0.25 a point")
for g in [("own",),("public","flash","house"),tuple(GROUPS)]:
    z=[d for d in data if 80<=d["L"]<99 and d["g"] in g]; by=defaultdict(list)
    for d in z: by[d["ds"]].append((d["M"]>=6,d["mean"]+.25*(d["L"]-88),d["best"]+.25*(d["L"]-88)))
    def f(ss):
        q=[x for s in ss for x in s]; a=[x[1:] for x in q if x[0]]; c=[x[1:] for x in q if not x[0]]
        return np.mean(a,0)-np.mean(c,0) if a and c else [np.nan]*2
    e,s=boot(list(by.values()),f,500); print("+".join(g),sum(d["M"]<6 for d in z),"vs",sum(d["M"]>=6 for d in z),"mean, best",e.round(1),"+-",s.round(1))
for h in (0,1):
    z=[d for d in data if 80<=d["L"]<99 and half(d["ds"])==h]; by=defaultdict(list)
    for d in z: by[d["ds"]].append((d["M"]>=6,d["mean"]+.25*(d["L"]-88),d["best"]+.25*(d["L"]-88)))
    e,s=boot(list(by.values()),f,500); print("half",h,sum(d["M"]<6 for d in z),"vs",sum(d["M"]>=6 for d in z),e.round(1),"+-",s.round(1))
