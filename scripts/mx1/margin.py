"""The margin judged on rows no choice saw: a run's end if its one-net-win crowns had not been made (sum of their true lifts; what later rounds built on them is not undone)."""
from common2 import *
from strict import crowns
for g in ("public","small"):
    for cut in (.051,.101):
        by=defaultdict(list); ids={}
        for c in crowns(GROUPS[g]):
            if not np.isnan(c["f"]): ids[id(c["run"])]=c["run"]; by[id(c["run"])].append(-c["f"] if c["o"]<=cut else 0)
        table(f"{g}: no crown at a seen lift of {cut:.2f} or less",[(ids[k].ds,{"points at a run's end (sum)":sum(v),"points a crown":np.mean(v)}) for k,v in by.items()])
