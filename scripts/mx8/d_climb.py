"""Question 4: from 80% on, is it hard rows solved or easy rows no longer broken? Hidden rows, own sets (every crowned prompt read on
the same 150). A row is HARD if the start missed it. Also by how other prompts of the pool do on it, this run left out."""
from lib import *
evs,cb,bench,runs_of,orders,calls=build()
pool=defaultdict(lambda: defaultdict(list))
for p,arms in cb.items():
    for a,cs in arms.items():
        seen=set()
        for row,s,e,camp,*_ in cs: 
            if (row,camp) not in seen: seen.add((row,camp)); pool[p][row].append(((e,camp),s))
ends,steps=defaultdict(list),defaultdict(list)
closed=defaultdict(list)
for e in evs: closed[e.exp,e.camp].append(e)
for (exp,camp),b in bench.items():
    if (exp,camp) not in closed: continue
    es=sorted(closed[exp,camp],key=lambda e:(e.cyc,e.rnd)); start=es[0].parent if es[0].rnd==1 else None
    chain=[start]
    for e in es:
        if e.ending in("crowned","moved","reelected") and e.crowned!=chain[-1]: chain.append(e.crowned)
    chain=[a for a in chain if a in b]
    if len(chain)<1 or chain[0]!=start: continue
    ds,_,p=runs_of[exp,camp]; last=b[chain[-1]]; L=np.mean(list(last.values()))
    g="own" if exp[0]=="g" else GROUP[exp]
    kind="95+" if L>=.95 else "80-90" if .8<=L<.9 else "65-80" if .65<=L<.8 else "other"
    s0=b[start]; hard=[r for r in last if s0.get(r,0)<.5]; easy=[r for r in last if s0.get(r,0)>=.5]
    ends[kind].append((ds,g,L,np.mean(list(s0.values())),np.mean([last[r] for r in hard]) if hard else np.nan,np.mean([last[r] for r in easy]) if easy else np.nan,len(hard),len(easy)))
    for a,c in zip(chain,chain[1:]):
        x=b[a]; y=b[c]; R=[r for r in x if r in y]; lv=np.mean([x[r] for r in R])
        fix=[r for r in R if x[r]<.5<=y[r]]; brk=[r for r in R if y[r]<.5<=x[r]]; ms=[r for r in R if x[r]<.5]
        rt=lambda rs:np.mean([np.mean([s for c_,s in pool[p][r] if c_!=(exp,camp)] or [np.nan]) for r in rs]) if rs else np.nan
        old=[r for r in ms if s0.get(r,0)<.5]
        steps[band(lv),kind if kind in("95+","80-90") else "other"].append((ds,100*len(fix)/len(R),100*len(brk)/len(R),len(fix)/max(1,len(ms)),len(old)/max(1,len(ms)),rt(fix),rt([r for r in ms if r not in fix])))
print("end | runs sets | start, end | right at the end of the rows the start missed / had right")
for k,v in ends.items():
    a=np.array([x[2:] for x in v],float); print(k,len(v),len({x[0] for x in v}),(100*np.nanmean(a,0)[:4]).round(1),"hard rows, easy rows",np.nanmean(a,0)[4:].round(0),Counter(x[1] for x in v))
def err(v,j):
    by=defaultdict(list)
    for x in v: by[x[0]].append(x[j])
    return boot(list(by.values()),lambda ss:np.nanmean([q for s in ss for q in s]),300)
print("points of what is still missing at the end: rows the start had right (broken) / rows never fixed")
for k,v in ends.items():
    print(k,"never fixed",np.round(np.mean([100*x[6]*(1-(x[4] if x[4]==x[4] else 0))/(x[6]+x[7]) for x in v]),1),"broken",np.round(np.mean([100*x[7]*(1-(x[5] if x[5]==x[5] else 0))/(x[6]+x[7]) for x in v]),1))
print("a crown, by the level it starts from and the run's end | fixed points, broken points, share of misses fixed, share of misses the start had too, easiness for others of fixed / of still missed")
for k in sorted(steps):
    v=steps[k]; print(bname(k[0]),k[1],"crowns",len(v),"sets",len({x[0] for x in v}),"  ".join("%.2f+-%.2f"%err(v,j) for j in range(1,7)))
