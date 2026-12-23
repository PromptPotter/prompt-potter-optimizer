import json,sys
from pathlib import Path
for r in sys.argv[1:]:
    waits=[]
    for f in Path(r).rglob("cycle_events.jsonl"):
        for l in f.read_text().splitlines():
            d=json.loads(l)
            if d.get("record_type")=="send_waiting": waits.append((d["node"],sorted({h["node"] for h in d["waits_on"]})))
    print(r.split("/")[2], r.split("/")[-3][:6], len(waits), "waits;", sum(n!="backend_cell" and "backend_cell" in h for n,h in waits), "told", waits[:4])
