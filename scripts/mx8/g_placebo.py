"""The hint above 80%, attacked. (1) level taken from ALL rows known of the parent (read ones too), slope free, groups apart.
(2) placebo: misses among the overlap rows say as much about the level, but the critique never saw them. Only what the READ
misses do beyond the UNREAD ones can be the critique's. (3) the first block's and the hidden rows' view."""
from b2_luck import *
ov=defaultdict(dict)
for p,arms in cb.items():
    for a,cs in arms.items():
        for row,s,e,camp,cyc,r,ro,u in cs:
            if ro=="overlap": ov[e,camp,a][row]=(r,s)
def wls(z,y,feats,fe):
    z=[d for d in z if d[y]==d[y]]
    w=np.array([1/(49+d["v"]) for d in z]); A=demean(np.c_[np.array([feats(d) for d in z],float),[d[y] for d in z]],w,[np.array([str(k(d)) for d in z]) for k in fe])
    X=A[:,:-1]; return np.linalg.lstsq((X*w[:,None]).T@X+1e-9*np.eye(X.shape[1]),(X*w[:,None]).T@A[:,-1],rcond=1e-9)[0]
def rp(name,z,feats,names,fe,y="mean",n=300):
    sets=sorted({d["ds"] for d in z}); by={s:[d for d in z if d["ds"]==s] for s in sets}
    e,s=boot(sets,lambda ss:wls([dict(d,_c=f"{i}") for i,q in enumerate(ss) for d in by[q]],y,feats,fe),n)
    print(f"{name:30} n {len(z):4} sets {len(sets):2} | "+" | ".join(f"{a} {x:+.2f}+-{t:.2f}" for a,x,t in zip(names,e,s)))
for d in data:
    e=d["ev"]; o=others(cb,e); T=list(o.values())+list(e.read.values()); d["Lp"]=100*np.mean(T)
    x=[s for q,(r,s) in ov[e.exp,e.camp,e.parent].items() if r<e.rnd and q not in e.read]
    d["no"]=len(x); d["mo"]=sum(s<.5 for s in x)
H=((0,"half 0"),(1,"half 1"),(None,"both"))
print("== 1. 80-97 by pooled level; 6+ misses read against fewer")
six=lambda d:d["M"]>=6; lm=lambda d:np.log2(d["M"]+1)
for y in ("mean","best"):
    for h,t in H:
        z=[d for d in data if 80<=d["Lp"]<97 and (h is None or half(d["ds"])==h)]
        rp(f"{y} {t}",z,lambda d:[d["Lp"],six(d)],["level","6+ misses"],[lambda d:d["g"]],y); rp(f"{y} {t}",z,lambda d:[d["Lp"],lm(d)],["level","x2 misses"],[lambda d:d["g"]],y)
for g in GROUPS:
    z=[d for d in data if 80<=d["Lp"]<97 and d["g"]==g]
    if len({d["ds"] for d in z})>2: rp("mean "+g,z,lambda d:[d["Lp"],lm(d)],["level","x2 misses"],[lambda d:0])
print("== the other stages, the same way")
for lo,hi in ((50,65),(65,80)):
    rp(f"{lo}-{hi}",[d for d in data if lo<=d["Lp"]<hi],lambda d:[d["Lp"],lm(d)],["level","x2 misses"],[lambda d:d["g"]])
print("== 2. placebo: parents with 15+ own rows and 12+ unread overlap rows; effect of 10 points more missed on each side")
P=[d for d in data if d["no"]>=12 and d["n"]>=15 and d["n"]<=30]
S=lambda d:[10*d["M"]/d["n"],10*d["mo"]/d["no"]]
tot=lambda d:1-(d["M"]+d["mo"])/(d["n"]+d["no"])
print("critiques",len(P),"corr of the two shares inside a set",)
for y in ("mean","best"):
    for h,t in H:
        z=[d for d in P if h is None or half(d["ds"])==h]
        rp(f"{y} {t} all levels",z,lambda d:S(d)+[S(d)[0]-S(d)[1]][:0],["read","unread"],[lambda d:d.get("_c",d["ds"])],y)
        q=[d for d in z if tot(d)>=.7]
        rp(f"{y} {t} 70%+",q,S,["read","unread"],[lambda d:d["g"]],y)
        q=[d for d in z if tot(d)>=.7]
        rp(f"{y} {t} 70%+ read less unread",q,lambda d:[(S(d)[0]-S(d)[1])/2,S(d)[0]+S(d)[1]],["difference","sum"],[lambda d:d["g"]],y)
q=[d for d in P if tot(d)>=.7]
for nm,f in (("more misses read than unread",lambda d:d["M"]/d["n"]>d["mo"]/d["no"]),("fewer",lambda d:d["M"]/d["n"]<d["mo"]/d["no"])):
    a=[d for d in q if f(d)]; print(nm,len(a),"read",np.mean([d["M"] for d in a]).round(1),"unread",np.mean([d["mo"] for d in a]).round(1),"level by all",np.mean([d["Lp"] for d in a]).round(1),"mean, best lift",np.mean([d["mean"] for d in a]).round(2),np.mean([d["best"] for d in a]).round(2))
