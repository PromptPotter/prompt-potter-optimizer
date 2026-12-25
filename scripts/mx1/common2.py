from final import *
def table(title,rows,keys=None):
    """rows: [(dataset,{name:value})]"""
    print("\n"+title,f"(n {len(rows)})")
    for k in keys or (rows[0][1] if rows else []):
        r=[]
        for hf in (0,1,None):
            v={}; [v.setdefault(d,[]).append(100*x[k]) for d,x in rows if k in x and (hf is None or half(d)==hf)]
            r.append("%+.1f±%.1f"%boot(v) if v else "-")
        print(f"  {k:52} halves {r[0]:>11} {r[1]:>11}   all {r[2]:>11}")
def crownlist(R): return [l for i,r,ad,l,z in R.rounds if r and z in("crowned","reelected")]
def allcells(R): 
    d={(x,q):s for (x,ro,i,r),c in R.ev.items() if ro!="verify" for q,s in c.items() if x in R.parent}
    return d
def par(f,groups=GROUPS):
    J=[(g,e) for g in groups for e in GROUPS[g]]; J.sort(key=lambda j:j[0]!="public")
    with Pool(4) as p: Z=p.map(f,J,chunksize=1)
    return {g:[w for (gg,_),z in zip(J,Z) if gg==g for w in z] for g in groups}
