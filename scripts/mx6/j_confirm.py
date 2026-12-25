"""The rules fixed on half 0, once on half 1, then all sets. usage: j_confirm.py elect|race|chain"""
import sys
from common import *
import d_elect as D, e_race as E
RE=[("none",),("today",),("tie",0),("weight",.03),("weight",.05),("veto",2,.1),("tie",9),("keep",.08)]
RR=[(.5,2,0),(.25,2,0),(.5,1.25,0)]
def table_(A,R,ref,nm,rules,cols):
    kd=np.array([r["kind"] for r in R]); ds=np.array([r["ds"] for r in R]); H=np.array([half(d) for d in ds])
    for t,ru in enumerate(rules):
        for wn,wh in (("hunt",H==0),("confirm",H==1),("all",H>=0)):
            s="%-16s %-8s"%(" ".join(map(str,ru)),wn)
            for g in ("public","own","both"):
                h=wh&((kd==g)|(g=="both")); x=A[h,t]-(A[h,ref] if ref is not None else 0); s+=" | %s "%g[:3]+cols(x,ds[h],A[h,t])
            print(s)
if sys.argv[1]=="elect":
    R=D.build(); A=D.replay(R,RE,splits=40); np.save("elect.npy",A); pickle_ok=1
    f=lambda x,d,a:"%+5.2f+-%.2f %+5.1f%%+-%.1f"%(boot(x[:,0],d)+(100*(np.exp(boot(x[:,1],d)[0])-1),100*boot(x[:,1],d)[1]))
    table_(A,R,1,"",RE,f)
    print("== rounds in which every candidate was asked every row"); full=np.array([len(r["S"])==r["narms"] and r["ad"] for r in R]); print(full.sum())
    R2=[r for r,k in zip(R,full) if k]; table_(A[full],R2,1,"",RE[2:6],lambda x,d,a:f(x,d,a)) if False else [print(ru,g,f((A[full,t]-A[full,1])[m],np.array([r["ds"] for r in R2])[m],0)) for t,ru in enumerate(RE) if t in (2,3,4,5) for g in ("public","own") for m in [np.array([r["kind"]==g for r in R2])]]
elif sys.argv[1]=="race":
    R=E.build(); A=E.run(R,RR,splits=24)
    def f(x,d,a):
        g=pd.DataFrame(dict(d=d,s=x[:,1],t=x[:,2])).groupby("d")[["s","t"]].sum(); I=np.random.default_rng(0).integers(0,len(g),(4000,len(g))); B=g.s.values[I].sum(1)/g.t.values[I].sum(1)
        return "%+5.2f+-%.2f  -%4.1f%%+-%.1f"%(boot(x[:,0],d)+(100*g.s.sum()/g.t.sum(),100*B.std()))
    table_(A,R,None,"",RR,f)
else:
    A=np.load("elect.npy"); R=D.build(); d=pd.DataFrame(dict(exp=[r["exp"] for r in R],kind=[r["kind"] for r in R],ds=[r["ds"] for r in R],campaign=[r["campaign"] for r in R],round=[r["round"] for r in R],paid=[r["paid"] for r in R]))
    k=table("calls").merge(table("runs")[["cycle","campaign"]],on="cycle").groupby(["exp","campaign"]).usd.sum()*100
    c=table("cells").merge(table("runs")[["cycle","campaign"]],on="cycle"); w=c[(c.cached==0)&(c.role!="bench")].groupby(["exp","campaign"]).usd.sum()*100
    KEEP=.8
    for t in (2,3,4,5,6):
        for kd in ("public","own"):
            h=(d.kind==kd).values; dp=boot((A[h,t]-A[h,1])[:,1],d.ds[h])[0]; pt,ep=boot((A[h,t]-A[h,1])[:,0],d.ds[h])
            z=d[h].sort_values("round"); z=z.assign(i=z.groupby(["exp","campaign"]).cumcount()); fac=np.exp(dp*(1-KEEP**z.i)/(1-KEEP)); sv=(z.paid*(1-fac)).groupby([z.exp,z.campaign]).sum()
            n=z.groupby(["exp","campaign"]).size(); end=np.exp(dp*(1-KEEP**n.mean())/(1-KEEP))-1; bill=(k.reindex(sv.index).fillna(0)+w.reindex(sv.index))
            print("%-14s %-6s rounds a run %.1f | end: price in use %+.1f%%, points at most %+.2f+-%.2f | run %+.3f cents of %.2f (%.1f%%)"%(" ".join(map(str,RE[t])),kd,n.mean(),100*end,pt*n.mean(),ep*n.mean(),-sv.mean(),bill.mean(),-100*sv.mean()/bill.mean()))
