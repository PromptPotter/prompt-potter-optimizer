"""The g_ runs that end on an uncrowned leader reading above the standing prompt: how far above, and what that is worth over all runs once shrunk
by the factor measured on the crowns the hidden rows graded (true = 0.97 x seen, -0.6)."""
from common2 import *
rows=[]
for e in HIDDEN:
    for R in runs(e):
        i,r,ad,l,z=R.rounds[-1]; v=0.; n=0.
        if z=="moved":
            A=R.ev[ad,"adopted",i,r]; w=R.ev.get((l,"panel",i,r),{}); q=set(w)&set(A); d=np.mean([w[x]-A[x] for x in q]) if q else 0
            if d>0: v,n=d,1.
        rows.append((R.ds,{"seen lift not handed over, points a run":v,"of it true, points a run":(.97*v-.006)*n,"share of runs (%)":n}))
table("rules",rows)
