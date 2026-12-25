"""Cents: what the overlap pass costs, how much of it a later walk reuses, how often the best two are close, what the uncrowned last leaders would cost to grade."""
from common2 import *
from cells import rounds
for g,exps in GROUPS.items():
    for e in exps:
        L=load(e); held=set(); ov=re_=0; ovusd=ans=oth=0.; n=len({r["campaign"] for r in L["runs"]}); camp={r["cycle"]:r["campaign"] for r in L["runs"]}
        cost={}
        for c in sorted(L["cells"],key=lambda c:(c["cycle"],int(c["seq"]))):
            k=(camp[c["cycle"]],c["arm"],c["row"]); u=float(c["usd"] or 0)
            if c["role"]=="overlap" and c["cached"]!="1": ov+=1; ovusd+=u; held.add(k); cost[k]=u
            elif k in held and c["cached"]=="1" and c["role"]!="bench": re_+=1; oth+=cost[k]; held.discard(k)
            if c["role"]!="bench" and c["cached"]!="1": ans+=u
        opt=sum(float(c["usd"] or 0) for c in L["calls"])
        if ov: print(f"{e:7} overlap {ov/n:.0f} answers {100*ovusd/n:.3f}c a run, reused later {re_/ov:.3f} of them ({100*oth/n:.3f}c); bill without the final check {100*(ans+opt)/n:.2f}c -> share {100*(ovusd-oth)/(ans+opt):.1f}%")
close=[];
for g,exps in GROUPS.items():
    f=[]
    for e in exps:
        for r in rounds(e):
            ok=[i for i in range(len(r.arms)-1) if np.isnan(r.score[i]).sum()<=1]
            if len(ok)<2: f.append(0); continue
            s=sorted(np.nanmean(r.score[ok],1))[::-1]; f.append(s[0]-s[1]<=.1)
    print(g,"rounds whose two best end within 10 points",round(np.mean(f),2))
n=set(); k=0; price=[]
for e in HIDDEN:
    for R in runs(e):
        cr=crownlist(R); i,r,ad,l,z=R.rounds[-1]
        if z=="moved" and l not in R.bench:
            A=R.ev[ad,"adopted",i,r]; w=R.ev.get((l,"panel",i,r),{}); q=set(w)&set(A)
            if q and np.mean([w[x]-A[x] for x in q])>0: k+=1; n.add((R.ds,l))
    price+=[float(c["usd"]) for c in load(e)["cells"] if c["role"]=="bench" and c["cached"]!="1" and c["usd"]]
print("rules: runs that end on an uncrowned leader reading above the standing prompt",k,"distinct prompts",len(n),"to grade on 150 rows, cents",round(100*150*len(n)*np.mean(price),1))
