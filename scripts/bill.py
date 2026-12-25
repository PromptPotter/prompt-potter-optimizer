"""The bill by role and node; the marginal price of a candidate in the proposal call; hidden score over money."""
from common import *
from collections import Counter
f=lambda x: float(x or 0)
for g,ex in (("p_ship",["p_ship"]),("p_ds",["p_ds","p_K"]),("p_old",["p_old"]),("d_ship",["d_ship"]),("d_ds",["d_ds"]),("rules ship",[e for e in C.HIDDEN if e[2]=="s"]),("rules ds",[e for e in C.HIDDEN if e[2]!="s"])):
    role=Counter();cnt=Counter();node=Counter();nn=Counter();X=[];n=0;cr=set()
    for e in ex:
        L=C.load(e); n+=len({r["campaign"] for r in L["runs"]})
        for c in L["cells"]: role[c["role"]]+=f(c["usd"]);cnt[c["role"]]+=1
        na=Counter((a["cycle"],a["round"]) for a in L["arms"])
        for c in L["calls"]:
            node[c["node"]]+=f(c["usd"]);nn[c["node"]]+=1
            if c["node"]=="l1_generate" and c["usd"]: X.append((f(c["tok_in"]),f(c["tok_out"]),f(c["reasoning"]),na[c["cycle"],c["round"]],f(c["usd"])))
    X=np.array(X);co,*_=np.linalg.lstsq(X[:,:2],X[:,4],rcond=None);k=np.maximum(X[:,3],1)
    print(g,n,"runs | answers/run",{r:round(cnt[r]/n,1) for r in cnt},"| cents",{r:round(100*role[r]/n,3) for r in role})
    print("   calls cents/run",{r:(round(100*node[r]/n,3),round(nn[r]/n,1)) for r in node},"| generate: in",X[:,0].mean().round(),"out",X[:,1].mean().round(),"reasoning",X[:,2].mean().round(),"arms",k.mean().round(1),"| marginal cents a candidate",round(100*co[1]*np.mean((X[:,1]-X[:,2])/k),5),"of",round(100*X[:,4].mean(),4))
