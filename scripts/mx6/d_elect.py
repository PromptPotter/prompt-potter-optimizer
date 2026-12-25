"""Replay of the crown: elect on 3/4 of a round's rows, judge points and price on the other 1/4 (many splits).
Only candidates asked every row are electable, as in the loop. usage: d_elect.py 0|1|all"""
import sys
from common import *
PRICE={"meta":(.0485,.0813),"deep":(.0198,.1),"open":(.138,.36),"xiao":(.0734,.1874)}
def build():
    p=panel(); out=[]
    pin=p.solver_model.str[:4].map(lambda k:PRICE[k][0]); pout=p.solver_model.str[:4].map(lambda k:PRICE[k][1])
    p["pr"]=(p.tok_in*pin+p.tok_out*pout)/10   # cents per 1000 answers of this kind = 1e-6*1e2*1e3
    for (cy,rn),g in p.groupby(["cycle","round"],sort=False):
        ad=g.adopted_before.iloc[0]; arms=[ad]+[a for a in dict.fromkeys(g.arm) if a!=ad]
        S=g.pivot(index="arm",columns="row",values="score").loc[arms]; ok=S.notna().all(axis=1).values
        ok_ad=ok[0]; W=lambda v:g.pivot(index="arm",columns="row",values=v).loc[arms].values[ok]
        out.append(dict(exp=g.exp.iloc[0],kind=g.kind.iloc[0],ds=g.ds.iloc[0],cycle=cy,round=rn,campaign=g.campaign.iloc[0],
            ad=ok_ad,S=W("score"),P=W("pr"),O=W("tok_out").astype(float),narms=len(arms),npaid=len(g),paid=g[g.cached==0].usd.sum()*100))
    return out
def pick(s,p,o,w,l,rule):
    """s,p,o: mean score, price, answer tokens on the election rows, arm 0 the adopted; w,l wins and losses over it."""
    k=rule[0]; lift=s-s[0]; can=(lift>1e-9)&(w>l); can[0]=False
    if k=="none": return 0
    if k=="today": return int(np.argmax(np.where(can,lift,-9))) if can.any() else 0
    q=p if rule[-1]!="out" else o
    if k=="tie":              # cheapest of those within d points of the best, all of them crownable
        if not can.any(): return 0
        near=can&(lift>=lift[can].max()-rule[1]-1e-9); return int(np.argmin(np.where(near,q,np.inf)))
    if k=="tie+ad":           # the same, the standing prompt being one of them
        b=max(lift[can].max() if can.any() else 0,0); near=(can|(np.arange(len(s))==0))&(lift>=b-rule[1]-1e-9); return int(np.argmin(np.where(near,q,np.inf)))
    if k=="weight":           # points less c per doubling of the price; must still win on points
        u=lift-rule[1]*np.log2(np.maximum(q,1e-9)/max(q[0],1e-9)); c=can&(u>0); return int(np.argmax(np.where(c,u,-9))) if c.any() else 0
    if k=="weight-free":      # the same, a cheaper prompt may be crowned without winning on points
        u=lift-rule[1]*np.log2(np.maximum(q,1e-9)/max(q[0],1e-9)); u[0]=0; return int(np.argmax(u))
    if k=="keep":             # fitness * keep(price, w, adopted)
        u=s*((1-rule[1])+rule[1]*q[0]/np.maximum(q[0],q)); u=u-u[0]; c=can&(u>0); return int(np.argmax(np.where(c,u,-9))) if c.any() else 0
    if k=="veto":             # an arm r times dearer needs m points
        c=can&((q<=rule[1]*q[0])|(lift>=rule[2])); return int(np.argmax(np.where(c,lift,-9))) if c.any() else 0
    if k=="random": raise ValueError
def replay(R,rules,splits=60,frac=.75,seed=1):
    rows=[]
    for r in R:
        n=len(rules)
        if not r["ad"] or len(r["S"])<2:
            rows.append(np.zeros((n+1,4))); continue
        S,P,O=r["S"],r["P"],r["O"]; K=S.shape[1]; rng=np.random.default_rng(seed); acc=np.zeros((n+1,4)); m=max(2,int(round(K*frac)))
        for _ in range(splits):
            ix=rng.permutation(K); e,j=ix[:m],ix[m:]; D=S[:,e]-S[0,e]
            a=(S[:,e].mean(1),P[:,e].mean(1),O[:,e].mean(1),(D>0).sum(1),(D<0).sum(1)); js,jp,jo=S[:,j].mean(1),P[:,j].mean(1),O[:,j].mean(1)
            lp=np.log(np.maximum(P.mean(1),1e-9)/max(P[0].mean(),1e-9)) if False else np.log(np.maximum(jp,1e-9)/max(jp[0],1e-9))
            for t,ru in enumerate(rules):
                x=pick(*a,ru); acc[t]+=(100*(js[x]-js[0]),lp[x],np.log((jo[x]+1)/(jo[0]+1)),x!=0)
            acc[n]+=(100*(js-js[0]).mean(),lp.mean(),0,0)
        rows.append(acc/splits)
    return np.array(rows)   # rounds x (rules + mean candidate) x (points, log price, log answer, moved)
RULES=[("none",),("today",)]+[("tie",d) for d in (0,.02,.05,.075,.1)]+[("tie",.05,"out")]+[("tie+ad",d) for d in (0,.05,.1)]+[("weight",c) for c in (.01,.02,.03,.05,.08,.12,.2)]+[("weight",c,"out") for c in (.01,.03)]+[("weight-free",c) for c in (.02,.05,.1)]+[("keep",.08),("keep",.2),("veto",1.25,.1),("veto",1.5,.1),("veto",2,.1),("veto",1.5,9)]
if __name__=="__main__":
    R=build(); w=sys.argv[1]; R=[r for r in R if w=="all" or half(r["ds"])==int(w)]
    print("rounds",len(R),"sets",{k:len({r["ds"] for r in R if r["kind"]==k}) for k in ("public","own")})
    A=replay(R,RULES); kd=np.array([r["kind"] for r in R]); ds=np.array([r["ds"] for r in R])
    print("per round, against TODAY's crown: points +- , price % +-   (first lines: against holding)")
    for t,ru in enumerate(RULES+[("mean candidate",)]):
        s="%-26s"%(" ".join(map(str,ru)))
        for g in ("public","own","both"):
            h=np.ones(len(R),bool) if g=="both" else kd==g; ref=0 if (t<2 or t==len(RULES)) else A[h,1]
            d=A[h,t]-ref; a,ea=boot(d[:,0],ds[h]); b,eb=boot(d[:,1],ds[h])
            s+=" | %s %+5.2f+-%.2f %+5.1f%%+-%.1f mv %.2f"%(g[:3],a,ea,100*(np.exp(b)-1),100*eb,A[h,t,3].mean())
        print(s)
