"""The winner's curse: a crown's lift on the rows that chose it, against its lift on rows that did not.
fresh  = the start's rows (role overlap), the crowned prompt against the one it replaced, same rows, both asked, none of them a row the choice read
hidden = the sealed rows, where both were graded (every crown of the g_ sets)"""
from base import *
def pooled(R, arm, role):
    out={}
    for (a,ro,i,r),c in R.ev.items():
        if a==arm and ro in role: out.update(c)
    return out
def mean_diff(x,y,skip=()):
    k=[q for q in x if q in y and q not in skip]
    return (np.mean([x[q]-y[q] for q in k]),len(k)) if k else (np.nan,0)
def main():
 for g,exps in GROUPS.items():
     acc={}
     for e in exps:
         for R in runs(e):
             seen=set()
             for i,r,ad,lead,end in R.rounds:
                 if end!="crowned" or r==0 or (ad,lead) in seen: continue
                 seen.add((ad,lead))
                 w=R.ev.get((lead,"panel",i,r),{}); a=R.ev.get((ad,"adopted",i,r),{})
                 o,n=mean_diff(w,a)
                 if n<10: continue
                 S=("origin","overlap")
                 f,nf=mean_diff(pooled(R,lead,S),pooled(R,ad,S),set(w))
                 h,nh=mean_diff(R.bench.get(lead,{}),R.bench.get(ad,{}))
                 if nf>=5: acc.setdefault(("fresh",min(r,4)),{}).setdefault(R.ds,[]).append((o,f)); acc.setdefault(("fresh","all"),{}).setdefault(R.ds,[]).append((o,f))
                 if nh>=50: acc.setdefault(("hidden",min(r,4)),{}).setdefault(R.ds,[]).append((o,h)); acc.setdefault(("hidden","all"),{}).setdefault(R.ds,[]).append((o,h))
     for k,v in sorted(acc.items(),key=str):
         a=boot({d:[100*x[0] for x in l] for d,l in v.items()}); b=boot({d:[100*x[1] for x in l] for d,l in v.items()}); c=boot({d:[100*(x[0]-x[1]) for x in l] for d,l in v.items()})
         n=sum(map(len,v.values())); neg=np.mean([x[1]<0 for l in v.values() for x in l])
         print(f"{g:7}{k[0]:7}{k[1]!s:4} crowns {n:4} sets {len(v):3}  seen {a[0]:+5.1f}  true {b[0]:+5.1f}±{b[1]:.1f}  curse {c[0]:+5.1f}±{c[1]:.1f}  share reading below {neg:.2f}")
if __name__=="__main__": main()
