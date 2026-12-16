# Link B first step, three prints, over a base-built l4-replayed home: python -I first_step.py <leg dir>
import json
import sys
from collections import defaultdict
from pathlib import Path

root = Path(sys.argv[1]).resolve() / "data"


def J(p):
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


book = [x for b in root.glob("projects/*/money_book.jsonl") for x in J(b)]
bills = defaultdict(list)
for x in book:
    if x["record_type"] == "bill":
        bills[x["hold_id"]].append(x)
holds = {x["hold_id"]: x for x in book if x["record_type"] == "hold"}

# Print 1: inner sends that closed unread (a `sent` line whose hold holds no bill, or a bill read `unread`).
unread = sent = 0
for led in root.glob(".inner/*/*/campaigns/*/cycles/*/.runtime/cycle_events.jsonl"):
    for t in J(led):
        if t["record_type"] == "token_usage" and t["money"]["record_type"] == "sent":
            sent += 1
            got = bills.get(t["money"]["hold_id"], [])
            unread += (not got) or any(b["price"]["read"] == "unread" for b in got)
print(f"print 1: inner sent lines {sent}, closed unread {unread}")

# Print 2: per outer row of the first campaign, the inner run's per-node sums (the buckets' sent_usd: reported +
# rate_priced bills by node), the inner cycle's banked stop spend (result.spend.sent_usd), the book's bills for the
# campaign, and the row's old cost.
for led in sorted(root.glob("projects/*/campaigns/*/cycles/*/.runtime/cycle_events.jsonl")):
    rows = [x["result"] for x in J(led) if x["record_type"] == "sample_scored" and not x["result"]["cached"]]
    rows = [r for r in rows if "inner" in r["pipeline_data"].get("cell_report", {})]
    if not rows:
        continue
    print("outer", led.parents[3].name, led.parents[1].name, "fresh outer rows", len(rows))
    for r in rows:
        rep = r["pipeline_data"]["cell_report"]
        cid = rep["inner_campaign"]
        by_node = defaultdict(float)
        stop_sent = []
        for inner in sorted(root.glob(f".inner/*/*/campaigns/{cid}/cycles/*/.runtime/cycle_events.jsonl")):
            for t in J(inner):
                if t["record_type"] == "token_usage" and t["money"]["record_type"] == "sent":
                    for b in bills.get(t["money"]["hold_id"], []):
                        if b["price"]["read"] in ("reported", "rate_priced"):
                            by_node[t["node"]] += b["price"]["usd"] or 0.0
                if t["record_type"] == "run_stopped" and t.get("spend"):
                    s = t["spend"]["spent"]
                    stop_sent.append(s["total_used_usd"] + s["total_rate_priced_usd"])
        booked = sum(
            b["price"]["usd"] or 0.0
            for hid, bs in bills.items()
            for b in bs
            if b["price"]["read"] in ("reported", "rate_priced") and f"/campaigns/{cid}/" in (holds.get(hid, {}).get("ledger") or "")
        )
        print(f"  {cid}: buckets {sum(by_node.values()):.9f} stop(result.spend.sent_usd) {stop_sent} "
              f"book {booked:.9f} row cost {rep.get('cost')} nodes {dict(by_node)}")
