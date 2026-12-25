"""Question 2, second part. (1) can the estimator be trusted: the same rounds with made-up outcomes, true effect 0 and 3 points a
doubling. (2) stages in one fit. (3) the purest luck: the SAME start prompt read on different draws of rows. (4) the same parent
twice in a row, with more misses the second time."""
from b2_luck import *
def gfit(z,feats,y="mean",keys=("ds","exp"),eivcols=(0,)):
    y_=np.array([d[y] for d in z],float); w=np.array([1/(49+d["v"]) for d in z]); vL=np.array([d["vL"] for d in z])
    X=np.array([feats(d) for d in z],float)
    A=demean(np.c_[X,y_],w,[np.array([str(d.get("_"+k,d[k])) for d in z]) for k in keys]); X,y_=A[:,:-1],A[:,-1]
    G=(X*w[:,None]).T@X; gr=len({str(d.get("_"+keys[0],d[keys[0]])) for d in z})
    for c in eivcols: G[c,c]-=(w*vL).sum()*(1-gr/len(z))
    return np.linalg.lstsq(G+1e-9*np.eye(len(G)),(X*w[:,None]).T@y_,rcond=1e-8)[0]
def rep(name,z,feats,names,n=300,**k):
    sets=sorted({d["ds"] for d in z}); by={s:[d for d in z if d["ds"]==s] for s in sets}
    e,s=boot(sets,lambda ss:gfit([dict(d,_ds=f"{i}",_pp=f"{i}{d.get('pp')}") for i,q in enumerate(ss) for d in by[q]],feats,**k),n)
    print(f"{name:26} n {len(z):4} sets {len(sets):2} | "+" | ".join(f"{a} {x:+.2f} +-{t:.2f}" for a,x,t in zip(names,e,s)))
lm=lambda d:np.log2(d["M"]+1)
base=lambda d:[d["L"],lm(d),d["rnd"]>1,d["stood"]>1]
if __name__=="__main__":
    rng=np.random.default_rng(1)
    for true in (0,3):
        res=[]
        for _ in range(60):
            z=[]
            for d in data:
                Lt=np.clip(d["L"]/100,.02,.99); M=rng.binomial(d["n"],1-Lt); Lh=100*rng.binomial(d["nx"],Lt)/d["nx"]
                z.append(dict(d,L=Lh,M=M,mean=-.25*100*Lt+true*np.log2(M+1)+rng.normal(0,np.sqrt(49+d["v"]))))
            res.append(gfit(z,base)[1])
        print("made-up, true",true,"found",np.round(np.mean(res),2),"spread of one try",np.round(np.std(res),2))
    st=[lambda d,a=a,b=b: a<=d["L"]<b for a,b in ((0,50),(50,65),(65,80),(80,101))]; nm=["level"]+[f"x2 misses at {s}" for s in ("<50","50-65","65-80","80+")]
    f=lambda d:[d["L"]]+[lm(d)*s(d) for s in st]+[float(s(d)) for s in st[1:]]+[d["rnd"]>1,d["stood"]>1]
    for y in ("mean","best"):
        for t,z in (("half 0",[d for d in data if half(d["ds"])==0]),("half 1",[d for d in data if half(d["ds"])==1]),("both",data)): rep(y+" "+t,z,f,nm,y=y)
    print("-- luck alone: log2 of misses over what the level (rows outside) and the number of rows predict; level known within 4 points")
    lk=lambda d:np.log2((d["M"]+1)/(d["n"]*(1-d["L"]/100)+1))
    g=lambda d:[d["L"]]+[lk(d)*s(d) for s in st]+[float(s(d)) for s in st[1:]]+[d["rnd"]>1]
    zz=[d for d in data if d["vL"]<16]
    for y in ("mean","best"): rep(y,zz,g,nm,y=y,eivcols=())
    print("sd of that luck by stage",[round(float(np.std([lk(d) for d in zz if s(d)])),2) for s in st],[sum(map(s,zz)) for s in st])
    print("-- the same start prompt, other rows (round 1; prompt and experiment removed)")
    r1=[]
    for e in evs:
        if e.rnd==1 and e.parent==e.adopted:
            o=outcome(e)
            if o: r1.append(dict(o,L=100*(1-e.M/e.n),vL=0,M=e.M,n=e.n,ds=e.ds,exp=e.exp,g=e.group,pp=e.pool+e.parent,rnd=1,stood=1))
    for t,z in (("all",r1),("public",[d for d in r1 if d["g"]=="public"]),("house",[d for d in r1 if d["g"]=="house"]),("half 0",[d for d in r1 if half(d["ds"])==0]),("half 1",[d for d in r1 if half(d["ds"])==1])):
        for y in ("mean","best"): rep(t+" "+y,z,lambda d:[lm(d)],["x2 misses"],y=y,keys=("pp","exp"),eivcols=())
    print("-- the same parent, the next critique (it did not lose its place): second minus first")
    k=defaultdict(dict)
    for e in evs:
        o=outcome(e)
        if o and e.parent==e.adopted: k[e.exp,e.camp,e.cyc,e.parent][e.rnd]=(e,o)
    P=defaultdict(list)
    for q in k.values():
        for r in q:
            if r+1 in q: a,b=q[r],q[r+1]; P[a[0].ds].append((b[1]["mean"]-a[1]["mean"],b[1]["best"]-a[1]["best"],a[0].M,b[0].M))
    est,se=boot(list(P.values()),lambda ss:np.mean([x for s in ss for x in s],0)); print("pairs",sum(map(len,P.values())),"sets",len(P),"mean, best, misses first, second",est.round(1),"+-",se.round(1))
