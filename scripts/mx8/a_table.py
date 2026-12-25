"""Question 1: rows read, misses in front of the critique, by level; how many any later prompt solved. Reproduction first."""
from lib import *
import pickle
for e in ("p_ship","p_old","p_ds"):
    ho=C.held_out(e); run={r["campaign"]:r["dataset"] for r in C.load(e)["runs"]}
    a,b=defaultdict(list),defaultdict(list)
    for k,v in ho.items(): a[run[k]].append(np.mean(list(v[0][1].values()))); b[run[k]].append(np.mean(list(v[-1][1].values())))
    print("reproduce",e,round(100*np.mean([np.mean(x) for x in a.values()]),1),round(100*np.mean([np.mean(x) for x in b.values()]),1))
evs,cb,bench,runs_of,orders,calls=build()
print("critiques",len(evs),Counter(e.group for e in evs),"sets",{g:len({e.ds for e in evs if e.group==g}) for g in GROUPS},
      "graded (not 0/1) reads",np.mean([v not in(0,1) for e in evs for v in e.read.values()]))
print("parent is adopted",np.mean([e.parent==e.adopted for e in evs]))
print("half",{d:half(d) for d in sorted({e.ds for e in evs})})
# level = the parent's rate on every row known of it outside what the critique read; else its reads, shrunk
def level(e):
    o=others(cb,e); x=list(o.values())
    return (sum(x)+ .25*sum(e.read.values()))/(len(x)+.25*len(e.read)) if len(x)<40 else np.mean(x)
rows=[]
print("\ngroup band | critiques sets | rows read med | misses med, p10 | share <=3 misses, <2 | standing rounds")
for g in [*GROUPS,"all"]:
    for i in range(5):
        z=[e for e in evs if (g=="all" or e.group==g) and band(level(e))==i]
        if not z: continue
        M=np.array([e.M for e in z]); n=np.array([e.n for e in z])
        print(f"{g:7}{bname(i):6}|{len(z):4}{len({e.ds for e in z}):4} | {np.median(n):4.0f} | {np.median(M):4.0f} {np.percentile(M,10):4.0f} | {np.mean(M<=3):.2f} {np.mean(M<2):.2f} | {np.mean([e.stood for e in z]):.1f} | fresh parent (1 round) rows {np.median([e.n for e in z if e.stood==1] or [0]):.0f} misses {np.median([e.M for e in z if e.stood==1] or [0]):.0f}")
# reachable: of the misses the critique read, re-asked of a later prompt of the run, solved by any of them
# and: solved by any prompt of any run of the pool (>=3 other prompts asked)
print("\nsolved later: in the run (rows asked again of a LATER prompt) | by >=1 of 5+ other prompts of the pool")
rowhits=defaultdict(lambda: defaultdict(dict))
for p,arms in cb.items():
    for a,cs in arms.items():
        for row,s,*_ in cs: rowhits[p][row][a]=s
byc=defaultdict(list)
for p,arms in cb.items():
    for a,cs in arms.items():
        for row,s,e,camp,cyc,r,role,_ in cs: byc[e,camp].append((row,s,a,r,role))
for g in [*GROUPS,"all"]:
    for i in range(5):
        z=[e for e in evs if (g=="all" or e.group==g) and band(level(e))==i]
        if not z: continue
        seen=sol=tot=0; po=ps=0; rate=[]
        for e in z:
            later=defaultdict(list)
            for row,s,a,r,role in byc[e.exp,e.camp]:
                if r>=e.rnd and a!=e.parent: later[row].append(s)
            for row,s in e.read.items():
                if s>=.5: continue
                tot+=1
                if later[row]: seen+=1; sol+=max(later[row])>=.5
                q=[v for a,v in rowhits[e.pool][row].items() if a!=e.parent]
                if len(q)>=5: po+=1; ps+=max(q)>=.5; rate.append(np.mean(q))
        print(f"{g:7}{bname(i):6}| misses {tot:5} asked again {seen/tot:.2f} of those solved {sol/max(1,seen):.2f} | pool-known {po/tot:.2f} ever solved {ps/max(1,po):.2f} mean rate of others {np.mean(rate or [np.nan]):.2f}, never/hardly (<10%) {np.mean(np.array(rate or [np.nan])<.1):.2f}")
