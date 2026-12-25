"""Does a dear prompt stay dear: the children's price and answer length over their parent's, against how much dearer that parent was than its own."""
from common import *
from e_race import build
R=build(); L={}
rows=[]
by={}
for x in R: by.setdefault((x["exp"],x["campaign"]),[]).append(x)
for k,v in by.items():
    v.sort(key=lambda x:x["round"])
p=panel(); q=table("rounds"); 
from d_elect import PRICE
p["pr"]=(p.tok_in*p.solver_model.str[:4].map(lambda k:PRICE[k][0])+p.tok_out*p.solver_model.str[:4].map(lambda k:PRICE[k][1]))/10
ad=p[p.is_ad][["cycle","round","row","pr","tok_out"]]; m=p[~p.is_ad].merge(ad,on=["cycle","round","row"],suffixes=("","_a"))
g=m.groupby(["kind","ds","cycle","round","arm","adopted_before"])[["pr","pr_a","tok_out","tok_out_a"]].mean().reset_index()
g["lp"]=np.log(g.pr/g.pr_a); g["lo"]=np.log((g.tok_out+1)/(g.tok_out_a+1))
par=g.set_index(["cycle","round","arm"])
own={(c,a):(lp,lo) for c,r,a,lp,lo in zip(g.cycle,g["round"],g.arm,g.lp,g.lo)}
g["plp"]=[own.get((c,a),(np.nan,))[0] for c,a in zip(g.cycle,g.adopted_before)]; g["plo"]=[own.get((c,a),(np.nan,np.nan))[1] for c,a in zip(g.cycle,g.adopted_before)]
for kd,d in g.dropna(subset=["plp","plo"]).groupby("kind"):
    for a,b,n in (("plp","lp","price"),("plo","lo","answer length")):
        t=d.groupby("ds").apply(lambda z:pd.Series(dict(xy=((z[a]-z[a].mean())*(z[b]-z[b].mean())).sum(),xx=((z[a]-z[a].mean())**2).sum())),include_groups=False); I=np.random.default_rng(0).integers(0,len(t),(4000,len(t))); B=t.xy.values[I].sum(1)/t.xx.values[I].sum(1)
        print(kd,n,"share of a parent's extra that its children give back: %.2f+-%.2f"%(-t.xy.sum()/t.xx.sum(),B.std()),"n",len(d))
