"""Is the model to be trusted? (1) predict the hidden rows from a fit that never saw them, (2) posterior predictive of parent-child agreement, (3) two chains."""
import sys, re; sys.path.insert(0, sys.argv[1]); O = sys.argv[2]
from cells import *
import numpy as np
base = lambda d: re.sub(r"-s[123]$", "@old", d); sig = lambda x: 1/(1+np.exp(-x))
Z = {k: np.load(f"{O}/{k}.npz") for k in ("main","main2","nobench","gauss")}
A = {k: z["acc"].mean(0) for k,z in Z.items()}; S = {k: z["acc"].std(0) for k,z in Z.items()}
ix = {k:{a:i for i,a in enumerate(z["arm"])} for k,z in Z.items()}
print("chains: rms diff %.4f, main-gauss rms %.4f, mean post sd %.3f"%(np.sqrt(np.mean((A["main"]-A["main2"])**2)), np.sqrt(np.mean((A["main"]-A["gauss"])**2)), S["main"].mean()))
rows=[]
for e in sorted({p.name.split(".")[0] for p in DATA.glob("*.csv.gz")}-{"labels"}):
    h=load(e); ds={r["campaign"]:base(r["dataset"]) for r in h["runs"]}
    srch={}
    run={r["cycle"]:r["campaign"] for r in h["runs"]}
    for c in h["cells"]:
        if c["role"]!="bench" and c["score"] not in("","err"): srch.setdefault((ds[run[c["cycle"]]],c["arm"]),[]).append(float(c["score"]))
    for k,v in held_out(e).items():
        for n,(arm,s) in enumerate(v):
            key=f"{ds[k]}\t{arm}"
            if key not in ix["nobench"] or (ds[k],arm) not in srch: continue
            i=ix["nobench"][key]; rows.append((e,ds[k],n,np.mean(list(s.values())),A["nobench"][i],S["nobench"][i],np.mean(srch[ds[k],arm]),len(s),len(srch[ds[k],arm])))
for g,f in (("public",lambda e:e[0]=="p"),("own",lambda e:e[0]!="p")):
    for nm,sel in (("start",lambda n:n==0),("adopted",lambda n:n>0)):
        r=[x for x in rows if f(x[0]) and sel(x[2])]; y=np.array([x[3] for x in r]); m=np.array([x[4] for x in r]); sd=np.array([x[5] for x in r]); raw=np.array([x[6] for x in r]); n=np.array([x[7] for x in r])
        dd=np.array([x[1] for x in r]); w=lambda v: v-np.array([v[dd==q].mean() for q in dd])
        z=(y-m)/np.sqrt(sd**2+.8*y.mean()*(1-y.mean())/n)
        print(f"{g:7}{nm:8} n {len(r):3}: hidden {100*y.mean():.1f}, model from search rows alone {100*m.mean():.1f}, raw search mean {100*raw.mean():.1f}; rms error model {100*np.sqrt(np.mean((y-m)**2)):.1f} raw {100*np.sqrt(np.mean((y-raw)**2)):.1f}; within-set slope {np.sum(w(m)*w(y))/np.sum(w(m)**2):.2f}; z sd {z.std():.2f}")
# parent-child agreement
z=Z["main"]; it={a:i for i,a in enumerate(z["item"])}; cell={}
for e in z["exps"]:
    h=load(str(e)); run={r["cycle"]:base(r["dataset"]) for r in h["runs"]}
    for c in h["cells"]:
        if c["score"] in("","err"): continue
        d=run[c["cycle"]]; cell.setdefault(ix["main"][f"{d}\t{c['arm']}"],{}).setdefault(it[f"{d}\t{c['row']}"],float(c["score"]))
par=z["par"]; T=z["theta"][::60]; Dl=z["delta"][::60]
for g in range(3):
    ob=[];pr=[]
    for p in np.where((par>=0)&(z["sg"][z["aset"]]==g))[0]:
        q=par[p]; sh=[i for i in cell.get(p,{}) if i in cell.get(q,{})]
        if len(sh)<12: continue
        ob.append(np.mean([cell[p][i]!=cell[q][i] for i in sh])); a=sig(T[:,[p]]-Dl[:,sh]); b=sig(T[:,[q]]-Dl[:,sh]); pr.append(np.mean(a*(1-b)+b*(1-a)))
    print("discordant parent/child cells: group",["pub","house","rule"][g],"pairs",len(ob),"observed %.3f model %.3f"%(np.mean(ob),np.mean(pr)))
