"""Do points and tokens go together: inside a round, down the line, over a run."""
from common import *
p=panel(); print("rounds",p.groupby(["cycle","round"]).ngroups, "endings",p.drop_duplicates(["cycle","round"]).groupby(["kind","ending"]).size().to_dict())
ad=p[p.is_ad][["cycle","round","row","score","tok_out","tok_in","usd"]]
m=p[~p.is_ad].merge(ad,on=["cycle","round","row"],suffixes=("","_a"))
m["h"]=m.groupby(["cycle","round","arm"]).cumcount()%2
depth=p.groupby(["cycle","round"]).row.nunique().rename("K")
def arms(d):
    g=d.groupby(["exp","kind","ds","cycle","round","arm"]).agg(n=("score","size"),s=("score","mean"),sa=("score_a","mean"),o=("tok_out","mean"),oa=("tok_out_a","mean"),i=("tok_in","mean"),ia=("tok_in_a","mean"),u=("usd","mean"),ua=("usd_a","mean")).reset_index().merge(depth.reset_index(),on=["cycle","round"])
    g["lift"]=100*(g.s-g.sa); g["lo"]=np.log2(g.o/g.oa); g["di"]=g.i-g.ia; g["lu"]=np.log2(g.u/g.ua); return g
A=arms(m); A["full"]=A.n>=A.K; A.to_pickle("arms.pkl")
print("share of candidates asked every row", A.groupby("kind").full.mean().round(3).to_dict())
print("answer length, candidate over adopted: quantiles of the ratio"); print((2**A.groupby("kind").lo.quantile([.1,.25,.5,.75,.9])).unstack().round(2))
print("spread of log2 length inside a round", A.groupby(["kind","cycle","round"]).lo.std().groupby("kind").median().round(2).to_dict(), " of log2 price", A.groupby(["kind","cycle","round"]).lu.std().groupby("kind").median().round(2).to_dict())
E0,E1=arms(m[m.h==0]),arms(m[m.h==1]); key=["cycle","round","arm"]
X=E0.merge(E1[key+["lift","lo","lu","di"]],on=key,suffixes=("","_o")).merge(A[key+["full"]],on=key)
def slope(d,x,y):
    d=d[np.isfinite(d[x])&np.isfinite(d[y])]
    dx=d[x]-d.groupby(["cycle","round"])[x].transform("mean"); dy=d[y]-d.groupby(["cycle","round"])[y].transform("mean")
    t=pd.DataFrame(dict(ds=d.ds,xy=dx*dy,xx=dx*dx,yy=dy*dy)).groupby("ds")[["xy","xx","yy"]].sum()
    b=t.xy.sum()/t.xx.sum(); r=np.random.default_rng(0); I=r.integers(0,len(t),(4000,len(t))); v=t.values
    B=v[I,0].sum(1)/v[I,1].sum(1); return "%.2f +- %.2f (corr %.2f, sets up %d/%d)"%(b,B.std(),t.xy.sum()/np.sqrt(t.xx.sum()*t.yy.sum()),(t.xy>0).sum(),len(t))
print("points per doubling of answer length inside a round; length read on the odd rows, points on the even ones")
for nm,d in (("all",X),("complete",X[X.full])):
    for kd in ("public","own"):
        q=d[d.kind==kd]; print(nm,kd,"out",slope(q,"lo_o","lift"),"| +100 prompt tokens",slope(q.assign(z=q.di/100),"z","lift"))
print("per dataset, public:"); 
for ds,q in X[X.kind=="public"].groupby("ds"): print("  ",ds,slope(q,"lo_o","lift"))
# how persistent: child's length ratio to C0 vs its parent
print("== over a run: adopted prompt's answer length and price in round k against round 1 (same rows not needed: ratio to origin on origin rows unavailable; hidden rows below)")
f=pd.read_pickle("ends.pkl"); f["ds"]=f.dataset.map(base); f["lo"]=np.log2(f.o1/f.o0); f["d"]=100*(f.s1-f.s0); f["lu"]=np.log2(f.u1/f.u0); f["di"]=f.i1-f.i0
for kd,g in f.groupby("kind"):
    print(kd,"end/start: answer x%.2f+-%.2f  price x%.2f  prompt +%.0f tokens  points %+.1f; share runs longer %.2f"%(2**boot(g.lo,g.ds)[0],np.log(2)*2**boot(g.lo,g.ds)[0]*boot(g.lo,g.ds)[1],2**boot(g.lu,g.ds)[0],boot(g.di,g.ds)[0],boot(g.d,g.ds)[0],(g.lo>0).mean()))
    print("   gain in points of runs whose answers grew x2 or more %.1f (n %d), between %.1f (n %d), shorter %.1f (n %d)"%(g.d[g.lo>1].mean(),(g.lo>1).sum(),g.d[g.lo.between(0,1)].mean(),g.lo.between(0,1).sum(),g.d[g.lo<0].mean(),(g.lo<0).sum()))
    print("   total cents per 1000 answers in use start %.2f end %.2f, of the end: input %.2f"%(1e5*g.u0.mean(),1e5*g.u1.mean(), 0))
