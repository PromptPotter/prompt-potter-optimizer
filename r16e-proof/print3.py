# Link B first step, print 3: the stamp `_reported_usage` gives a cost-less step per inner node, under the pair its
# inner sends name (no leg holds a rate-priced inner node, so the book side is NOT RUN).
import json
import sys
from pathlib import Path

from promptpotter.application.maintenance import landing  # noqa: F401
from promptpotter.application.scoring.sample_measurement import _reported_usage
from promptpotter.domain.spend import StepUsage, TokenAccount

root = Path(sys.argv[1]).resolve() / "data"
pairs: dict[str, tuple[str | None, str | None]] = {}
book = [json.loads(x) for b in root.glob("projects/*/money_book.jsonl") for x in b.read_text("utf-8").splitlines() if x]
price = {x["hold_id"]: x["price"] for x in book if x["record_type"] == "bill"}
for led in root.glob(".inner/*/*/campaigns/*/cycles/*/.runtime/cycle_events.jsonl"):
    for line in led.read_text(encoding="utf-8").splitlines():
        t = json.loads(line)
        if t["record_type"] == "token_usage" and t["money"]["record_type"] == "sent":
            p = price.get(t["money"]["hold_id"], {})
            pairs.setdefault(t["node"], (p.get("model"), p.get("provider")))
print("pairs the inner bills name:", pairs, "| reads:", {p.get("read") for p in price.values()})
steps = {n: StepUsage(TokenAccount(input=2000, output=400)) for n in pairs}
for node, usage in _reported_usage(steps, pairs).items():
    print(node, pairs[node], "rate_priced_usd", usage.rate_priced_usd, "cost_usd", usage.cost_usd)
