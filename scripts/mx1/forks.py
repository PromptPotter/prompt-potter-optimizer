"""p_ship / p_old restart from an earlier round: is the prompt the restart gave up better than the one the run ends on? Judge: the start's 20 rows."""
from common2 import *
rows=[]
for e in("p_ship","p_old"):
    for R in prep(e):
        if len(R.cycles)<2: continue
        a=[l for i,r,ad,l,z in R.rounds if i==0 and r and z in("crowned","reelected")]; b=crownlist(R)
        if not a or a[-1]==b[-1]: continue
        c=allcells(R); org=R.rounds[0][3]; S=[q for q in R.ev[org,"origin",0,0] if (a[-1],q) in c and (b[-1],q) in c]
        S2=[q for q in S if q not in R.ev.get((a[-1],"panel",0,[r for i,r,ad,l,z in R.rounds if i==0 and l==a[-1]][0]),{})]
        if len(S2)>5: rows.append((R.ds,{"given up - final":np.mean([c[a[-1],q]-c[b[-1],q] for q in S2])}))
table("restarts",rows)
