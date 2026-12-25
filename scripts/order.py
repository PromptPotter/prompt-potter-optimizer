"""Is the last graded prompt of `held_out` the prompt the run ends on?"""
from common import *
from collections import Counter
for e in PUB+OWN:
    L=C.load(e); camp={r["cycle"]:r["campaign"] for r in L["runs"]}; forked={r["cycle"]:r["forked"] for r in L["runs"]}; lab={k[1]:v for k,v in C.labels().items() if k[0]==e}
    lead=defaultdict(list); 
    for r in L["rounds"]: lead[camp[r["cycle"]]].append((forked[r["cycle"]],r["cycle"],int(r["round"]),r["leading"],r["ending"]))
    ho=C.held_out(e); n=Counter(); gl=[];ge=[];lb=[]
    for c,v in ho.items():
        s={a:np.mean(list(x.values())) for a,x in v}; seq=sorted(lead[c],key=lambda z:(z[1],z[2])); fin=seq[-1][3]
        crowned=[z[3] for z in seq if z[4] in("adopted","crowned","reelected")]; fin2=crowned[-1]
        n["last graded = last leading" if v[-1][0]==fin else "last graded = last crowned" if v[-1][0]==fin2 else "neither"]+=1
        n["fin graded" if fin in s else "fin NOT graded"]+=1; n["crown graded" if fin2 in s else "crown NOT graded"]+=1
        z=s[v[0][0]]; n["first graded = start" if v[0][0]==seq[0][3] else "first graded != start"]+=1
        ge.append(s[v[-1][0]]-z); gl.append(s.get(fin2,np.nan)-s.get(seq[0][3],np.nan)); 
        if c in lab: lb.append(float(lab[c]["end_gain"] or "nan"))
    print(e,dict(n),f"last graded {100*np.mean(ge):+.1f} last crowned {100*np.nanmean(gl):+.1f}", f"label {100*np.nanmean(lb):+.1f}" if lb else "")
L=C.load("p_ship"); print([ (r["cycle"],r["round"],r["adopted_before"],r["leading"],r["ending"]) for r in L["rounds"]][:9])
L=C.load("g_la"); cy=L["runs"][1]["cycle"]; print([(r["round"],r["adopted_before"],r["leading"],r["ending"]) for r in L["rounds"] if r["cycle"]==cy], [(a,round(np.mean(list(x.values())),2)) for a,x in C.held_out("g_la")[L["runs"][1]["campaign"]]])
print(Counter((r["ending"], r["leading"]==r["adopted_before"]) for e in PUB+OWN for r in C.load(e)["rounds"]))
