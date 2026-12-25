"""Size of the noise and of a prompt's true step, by marginal likelihood on the first half of the sets (hash = 0)."""
from base import *
from model import post
def tree(R,e_arms):
    par,order={},[]
    for a in e_arms: par.setdefault(a["arm"],a["parents"].split("|")[0] or None)
    return par
def prep(exp):
    A=load(exp)["arms"]; by=defaultdict(list); [by[a["cycle"]].append(a) for a in A]
    for R in runs(exp):
        par={}
        for c in R.cycles:
            for a in by[c]: par.setdefault(a["arm"],a["parents"].split("|")[0] or None)
        order=[]
        def add(a):
            if a in order or a not in par: return
            if par[a]: add(par[a])
            order.append(a)
        for a in par: add(a)
        R.parent,R.order=par,order; yield R
if __name__=="__main__":
    import itertools
    for g,exps in GROUPS.items():
        D=[]
        for e in exps:
            for R in prep(e):
                if half(R.ds): continue
                d={}
                for (a,ro,i,r),c in R.ev.items():
                    for q,s in c.items(): d[a,q]=s
                D.append((R,[(a,q,s) for (a,q),s in d.items() if a in R.parent]))
        best=[]
        for sr,se in ((.3,.36),(.35,.33),(.38,.3),(.4,.27),(.33,.3),(.42,.24)):
            best.append((sum(post(c,R.parent,R.order,sr,se,.08)[2] for R,c in D),sr,se))
        _,sr,se=max(best); b2=[(sum(post(c,R.parent,R.order,sr,se,t,m)[2] for R,c in D),t,m) for t in (.02,.04,.06,.08,.1,.13,.17,.22) for m in (-.04,-.02,0,.02,.04,.08)]
        print(g,"runs",len(D),"row sd, noise sd",sr,se); print("   ",[(round(l-max(b2)[0],1),t,m) for l,t,m in sorted(b2,reverse=True)[:6]])
