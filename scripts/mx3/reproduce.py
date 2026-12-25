"""The table's headline numbers, and what each experiment holds. MECH=<briefs/mech> python reproduce.py"""
import os
import sys
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, os.environ.get("MECH", "/tmp/mech"))
from cells import HIDDEN, HOUSE, PUBLIC, held_out, load

for e in PUBLIC:
    ds = {x["campaign"]: x["dataset"] for x in load(e)["runs"]}
    first, last = defaultdict(list), defaultdict(list)
    for c, v in held_out(e).items():
        first[ds[c]].append(np.mean(list(v[0][1].values())))
        last[ds[c]].append(np.mean(list(v[-1][1].values())))
    print(e, len(first), *(round(100 * np.mean([np.mean(x) for x in d.values()]), 1) for d in (first, last)))
for e in PUBLIC + HOUSE + HIDDEN:
    held = load(e)
    ho = held_out(e)
    print(e, dict(Counter(c["role"] for c in held["cells"])), dict(Counter(r["ending"] for r in held["rounds"])),
          "closed", dict(Counter(r["rounds_closed"] for r in held["runs"])), "graded prompts a run",
          np.mean([len(v) for v in ho.values()]).round(2), "sets", len({r["dataset"] for r in held["runs"]}))
