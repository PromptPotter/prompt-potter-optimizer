"""What could have been seen at 80% and above: made-up outcomes put through the luck fit of b3; and rounds with hardly a miss."""
from b3_luck import *
lk=lambda d:np.log2((d["M"]+1)/(d["n"]*(1-d["L"]/100)+1))
zz=[d for d in data if d["vL"]<16]
st=[lambda d,a=a,b=b: a<=d["L"]<b for a,b in ((0,50),(50,65),(65,80),(80,101))]
g=lambda d:[d["L"]]+[lk(d)*s(d) for s in st]+[float(s(d)) for s in st[1:]]+[d["rnd"]>1]
rng=np.random.default_rng(2)
for true in (0,3):
    R=[]
    for _ in range(80):
        z=[]
        for d in zz:
            Lt=np.clip(rng.beta(d["L"]/100*d["nx"]+1,(1-d["L"]/100)*d["nx"]+1),.01,.995); M=rng.binomial(d["n"],1-Lt)
            z.append(dict(d,M=M,mean=-20*Lt+true*np.log2((M+1)/(d["n"]*(1-Lt)+1))+rng.normal(0,np.sqrt(49+d["v"]))))
        R.append(gfit(z,g,eivcols=())[1:5])
    print("made-up true",true,"found at <50, 50-65, 65-80, 80+",np.mean(R,0).round(2),"spread",np.std(R,0).round(2))
print("true level 80-99, by misses read"); 
for lo,hi in ((0,1),(1,3),(3,6),(6,12),(12,99)):
    q=[d for d in data if 80<=d["L"]<99 and lo<=d["M"]<hi]
    if q:
        by=defaultdict(list)
        for d in q: by[d["ds"]].append((d["mean"],d["best"],d["L"]))
        e,s=boot(list(by.values()),lambda ss:np.mean([x for v in ss for x in v],0),300); print(f"misses {lo}-{hi-1}: critiques {len(q)} sets {len(by)} mean, best, level",e.round(1),"+-",s.round(1))
print("at a true level of 99+",len([d for d in data if d["L"]>=99]),"critiques, sets",len({d["ds"] for d in data if d["L"]>=99}))
rep("stood longer",data,base,["level","x2 misses","round 2+","stood longer"],n=150)
