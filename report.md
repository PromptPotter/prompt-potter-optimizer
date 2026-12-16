# r16e2 report (run 2)

[base `d9a96ca63`, REL `184fae1f3`, `git log REL..BASE` one line (the judge); designed red alone (link 2 gate: `test_a_replayed_outer_cell_is_metered_at_its_inner_bill` 1 failed / 48 passed); h16e under (capped-graded 1): TAKEN] [1 probes TAKEN; key `4b04b9f5` → `db74c373`: cycle ledger, draft ledger, workspace ledger] [1 proof 2 TAKEN: spend lines equal, l4-forked-resumed 41/41, rebased 4/4, warm 1/1, capped-unmeasured 1/1, all potter 174/174; the hop each stop reads NOT RE-PRINTED] [1 proof 3 TAKEN: rebased 3 ledgers / 4 lines, l4-forked-resumed 39 / 41; `spent` 41 → 0] [2 first step TAKEN: capped-unmeasured 35 billed no-token (backend 31, bench 4), capo/interrupted-twice 1; 0 counting a token; 0 sent with no bill] [2 proof 1 TAKEN: → `ef53e284`: charges, cycle export, draft export] [2 proof 2 TAKEN] [2 proof 3 TAKEN: derived 1/22/1, copy2 not counted, 0 differing vs fresh, `≥` read] [2 money grep classed; exports all v9 → 10; checkpoint key NOT RE-PRINTED; P `fc7582c0` → `f825f3e7`; p_served 5 → 7, p_unread_fields 1] [3 first step TAKEN; rate-priced book side NOT RUN] [3 probes TAKEN; → `8ded0cb7`, `reports` alone] [3 proof 1 TAKEN: 15 reported, 0.0036 = 0.0036] [3 proof 2 TAKEN] [3 proof 3 TAKEN: 5+10 rebuilt, 5/5 equal fresh] [leftover: `cycle rounds` only, Fate RUN, Opaque] [3 proof 4 TAKEN] [carve-out deleted at every site] [tip TAKEN: 96 legs; one base-noise decision move, below] [`--digests` equal; P link 3 unmoved]

**Arc** `arc/r16e2`: `0d4ded651` link 1 (promptpotter +41/−19), `7bbd7f35e` link 2 (+333/−79; tests +10/−9 beside the new step home), `003e0d088` link 3 (+237/−52; tests +2/−23). test_lines 17785 → 17786 → 17786 → 17765; test_facts 238 throughout. Surface ledger raised: package_lines 108421 → 108443 → 108697 → 108882; p_served 5 → 7 (link 2) → 8 (link 3: `SpendRollup.total_tokens_used` lost its one reader, `InnerCellFacts.tokens`).

**Decided in run:** link 2's step walks its own v10 output; step home `db74c373…` holds `campaign.json` beside its export (plan_landing refused a torn mint). Link 3's rebuild sums USD in ledger order, so its bytes equal the fresh row's; reasoning/cache parts filed only where non-zero, as `SpendBucket` holds them.

**Base noise, not a move (tip):** `potter/l4-forked-in-walk` moves `decisions.harness.llm_calls`, `decisions.inner[0]`, `inner_requests` 2 of 118 and `search_usd` 0.02232 ↔ 0.02268 between two builds of the BASE's own code (kept base build vs the tip's base entry `cd12e546…`); kept base → link 3 reads decisions UNMOVED, link 2 → link 3 likewise. Every moved request line on the L4 legs adds ` | Nk tokens` alone.

**Numbers that differ from run 1:** none found among those re-taken.

---

## Appendix: CHANGELOG lines (lander's file; reworded to what was measured)

- A stopped run's ledger line no longer carries a copy of its spend by kind; every screen reads it from the run's own sends, as before (leg spend lines equal, 174/174 on potter).
- A bill or an incurred figure that leaves out a call nothing priced reads `≥`, even where that call counted no token, on a run's screens and in `export.json`, now version 10: it carries the count of such calls (`unpriced_parts`, `incurred_unpriced_parts`). An export landed without its run's ledger or book carries no count and reads `≥`. An account's own lines and a tree row's Spend do not yet (r16g): `capped-unmeasured` reads `billed ≥$0.0947` on its run and `Spend $0.0947 (up to $0.675 more unreported)` on its tree row.
- A cost per lift reads unknown (`search parts unpriced`) where a search call went unpriced.
- An L4 outer's optimizer prompt shows each cell's token count (`| 74k tokens`), and its readout each inner node's `io=`.
- An L4 cell banked before this release carries its inner run's bill by node where that run's ledger is still in the home, and replays at it (15 parts metered `reported` per replaying campaign, equal to the inner bills). Where the ledger is gone the cell shows no cost and no token count, its old cost stays on the row as a floor, and it replays at an unknown price (the replaying campaign's incurred reads `≥$0.00`).

## Appendix: the line for `docs/concepts/l4.md`

None: `git grep` of `docs/concepts/l4.md` names no report `cost`, `tokens`, `sent_usd` or inner spend.

## Appendix: For r16c

- `StepUsage.left_unreported`: "An attempt of this step left and reported no usage: its bill is short." (`unreported_attempts > 0`). `StepUsage.reported_no_count`: "Every attempt left unreported: its zero counts are no count, never a measured zero." (`left_unreported and not tokens.total`).
- An unknown older row: one step under its `terminal_node`, `{"input": 0, "output": 0, "estimated": false, "rate_priced_usd": <old cost>, "unreported_attempts": 1}` (the floor in a field named "priced at our rate": Symptom k).
- A fresh step for a node with a call at no price (`proxies.py::inner_step_tokens`): its bucket's tokens, no `cost_usd`; `unreported_attempts` = the bucket's `unpriced_parts` where `unpriced_tokens` is 0, else 0. A node holding both a zero-token unread call and a counted one cannot be told from the second by its bucket (it files 0): your D6's unread sends.
- `emit_replayed_step_tokens` now walks every step: a `left_unreported` step files `CallPrice(kind=filed_kind("backend"), read="unread", usd=None)` whatever it counts; the rest as before through `_billed_steps` and `call_price`.
- Link 2's counts: `SpendBucket.unpriced_parts`, `.incurred_unpriced_parts` (`int | None`), `SpendRollup.unpriced_parts`; readers `bill_is_floor`, `bill_text(..., floor=)`.
- `cell_billing`'s `unread` (`sample_measurement.py:230`) closes nothing for the recursion: the `promptpotter` connector holds its own sends with `sent_spend_bound=None`, so `cell_bound` is `None` and `_in_process_cell` opens no admission (printed).

## Appendix: For r16g

Link 2's counts and readers as above; the one wording def `money_text.py` unedited. `capped-unmeasured` (link 3 build): rollup `spend: billed ≥$0.0947 · $0.00809 priced at our rate · incurred ≥$0.103`; tree row `Spend $0.0947 (up to $0.675 more unreported)`; the account line NOT PRINTED. `bill_is_floor` callers left reading `unpriced_tokens`: `money_admit.py:211`, `:277`, `money_text.py:86` (UserSpend, yours); `answers.py:214` words `UserSpend.unpriced_tokens`.

## Appendix: For r16f

`spend_rollup.py`: the two token fields, `bank`'s two adds and `_retotal`'s sum stand; the counts beside them. The last-digit symptom did not show as a mover: link 3's rebuilt rows equal the fresh rows to the byte, and the judge's sums read `0.0036` both sides; no def seen.

## Appendix: Rows closed

**A stop files what it read** (link 1). **A part at no price is counted as a part** (link 2). **An outer row carries its inner run's bill as `step_tokens`** (link 3). **The core-term carve-out** (link 3).

## Appendix: Rows to file

- (root R16, chain r16g) "An account's `≥` keys on tokens: a bill at no price that counts no token marks nothing" — verbatim from the brief, § Link 3 Rows to file.
- (root R16, chain r16f) "A served USD sum's last digit depends on which rounds its ledger's fold had banked" — verbatim from § RUNS BESIDE.
- (root R16, new) **`SpendRollup.total_tokens_used` is served and read nowhere**: its one reader was `InnerCellFacts.tokens` (gone in link 3); `p_served` 7 → 8. Deleting it moves `SERVED_CONTRACT` and the export/charges kinds: its own L-chain. Re-test: `p_served` back to 7.

## Appendix: Symptoms

- h (confirmed): `infrastructure/data_root.py::CHARGES` folds `Money.banked` rollups; link 2's key moved `charges` with no byte moved. Root: a folded kind hashes its fold's shape.
- i: `presentation/cli/commands/launch.py` dumps `ended.spend.model_dump()` (the raw rollup); after link 2 it carries the counts.
- k: an unknown row's floor sits in `rate_priced_usd`; a reader telling it from a rate price needs `StepUsage.left_unreported` beside it (`measurement_log.py` and `_step_cost` read `reported_no_count` and serve none).
- new: `potter/l4-forked-in-walk` is not deterministic at one tree (two base builds differ by one inner L1 call, `search_usd` 0.02232 / 0.02268): `equals-main` reads it as a decision move.
- new: `SpendBucket`'s token parts are `int` with 0 default, so a step's reasoning/cache 0 reads as unreported on a fresh L4 row.
- new: `bench.py::CostAbsence.UNPRICED_TOKENS`' value `unpriced_tokens` names tokens where it now means parts (a banked result's value, so not renamed).
- new: `evidence <replaying outer>` refuses "None of the subjects named has scored rows" on an all-replayed campaign.

## Appendix: Rows to file, verbatim

### r16g (from the brief, § Link 3)

- **"An account's `≥` keys on tokens: a bill at no price that counts no token marks nothing"** (chain **r16g**,
  WAITS-ON r16e2, before r16f, which holds `records/money.py`; its own plan, on evidence). Defs:
  `money_fold.py::bill_paid` files a no-price bill as `UserSpend(0.0, tokens, tokens)`, so its mark is its token
  count; the readers are `money_text.py` (the spend line), `money_admit.py` (twice: `:211`, `:277`) and
  `account_activity.py` (which folds bills itself, `unpriced[i] += bill.tokens`, a second spelling of
  `bill_paid`'s test); the stored copy is `records/money.py::BankedSpend` on a `refund` line, read back by
  `BankedSpend.spend` into `money_fold.py::_refund` (`:401-405`), which does `UserSpend.plus`, and `less`
  (`spend.py:531-541`) negates field by field. **The question, plainly:** counting such a bill as a part makes an
  account's bill read `≥` (a wording), but `money_admit.py:277` lends a coupon at most `grace_usd` wherever the
  same mark is set (an admission); and a refund banked before cannot say its count, so a "not counted" value
  enters `plus` / `less` and, if it is sticky, caps that coupon at its grace for good. How much may a coupon lend
  when its spend holds a bill nothing priced that counted no token, or a refund whose count is unknown?
  **The same question has a second holder:** `head_to_head_price.py`'s `check_cap_funds_round` reads `held.usd`
  (an optimizer round's price, a floor once r16e2 lands wherever a round it was computed over is one) to refuse a
  mint. Both are one question: what does an admission do with a lower bound?
  **Recommended:** split the two readers. The wording reads the count (a part, or not counted, is `≥`). The
  admission keeps reading what bounds money: a no-price bill's hold stays held at its bound
  (`Money.unpriced`, `UserSpend.unreported_usd`, inside `at_most_usd`), so a zero-token bill and a not-counted
  refund move no lending; measure first on a real book how many accounts hold either. Re-test: an account whose
  only no-price bill counts no token reads `≥` on its spend line and is lent what it was lent before.
  `row_spend_is_its_own_filed_bill` (the judge) reads this side: its token clause stays until r16g.

### r16f (from the brief, § RUNS BESIDE)

  mover of yours, compare again over COLD copies of both homes. **TO FILE, by the lander, from your report**
  (root R16, chain r16f): "A served USD sum's last digit depends on which rounds its ledger's fold had banked":
  `spend_rollup.py::SpendBucket.absorb` adds each banked round's float sum in the order `money_fold.py`'s bank
  (`read_model.py::LedgerIndex.bank`) checkpointed them, where a cold read sums the parts in line order. Root: a
  USD sum is one sum over its parts, whatever was banked. Re-test: one ledger read warm and cold serves equal
  `spend_metered` sums. Print the def you saw it in, if you saw it.

## Appendix: Proof scripts (as run; paths are the runner's scratch)

Run with the repo venv; leg homes are store entries copied to /tmp/claude-0/kept/<side>; copies for link 3 proof 3 at /tmp/claude-0/p33/{ws,c1,c2}, built by § Proof scripts 3 in a detached worktree of link 2 (PYTHONPATH = that tree), replayed by the same command at link 3.

### spendlines.py

```python
"""Link 1 proof 2: every readout.log's `spend:` lines at base and at link 1, per leg, equal to the byte.
Campaign ids differ between builds (they hash the code), so the lines are paired as a sorted multiset per leg."""

import re
import sys
from collections import Counter
from pathlib import Path

ID = re.compile(r"__[0-9a-f]{6}")


def lines(root: Path) -> list[str]:
    out = []
    for log in sorted(root.rglob("readout.log")):
        out += [ID.sub("__<id>", x) for x in log.read_text(encoding="utf-8").splitlines() if "spend:" in x]
    return out


base, ours = Path(sys.argv[1]), Path(sys.argv[2])
for leg in sys.argv[3:]:
    a, b = Counter(lines(base / leg)), Counter(lines(ours / leg))
    same = sum((a & b).values())
    print(f"{leg}: spend lines equal {same}/{sum(a.values())} (ours {sum(b.values())})")
    for x in (a - b):
        print("  base only:", x[:300])
    for x in (b - a):
        print("  ours only:", x[:300])
```

### noprice.py

```python
"""Link 2 first step: per leg home, the parts at no price (by the kind the book files them at, split by whether the
line counted a token), billed (`sent`) and replayed; the `sent` lines whose hold holds no bill at all."""

import json
import sys
from collections import Counter
from pathlib import Path


def J(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


for leg in sorted(p for a in sys.argv[1:] for p in Path(a).iterdir() if (p / "data").is_dir()):
    root = leg / "data"
    bills, holds, meters = {}, {}, {}
    for b in root.rglob("money_book.jsonl"):
        for x in J(b):
            if x["record_type"] == "bill":
                bills[(x["hold_id"], x["part"])] = x
                holds.setdefault(x["hold_id"], []).append(x)
            elif x["record_type"] == "replay_metered":
                meters[x["replay_id"]] = x
    c, nobill = Counter(), 0
    for ledger in root.rglob("cycle_events.jsonl"):
        for t in J(ledger):
            if t["record_type"] != "token_usage":
                continue
            m = t["money"]
            toks = (t.get("input_tokens") or 0) + (t.get("output_tokens") or 0)
            if m["record_type"] == "sent":
                b = bills.get((m["hold_id"], m["part"]))
                if b is None:
                    nobill += 1
                    continue
                if b["price"]["read"] == "unread":
                    c[("billed", b["price"].get("kind") or m.get("kind"), "tokens" if toks else "no tokens")] += 1
            else:
                r = meters.get(m["replay_id"])
                if r is not None and r["price"]["usd"] is None:
                    c[("replayed", r["price"].get("kind") or m.get("kind"), "tokens" if toks else "no tokens")] += 1
    if c or nobill:
        print(f"{leg.parent.parent.name}/{leg.name}: {dict(c)}; sent with no bill {nobill}")
```

### proof2.py

```python
"""Link 2 proof 2: a part at no price that counts no token marks the bill and the incurred sum as floors, through
the bucket, `absorb`, the wire and `BilledSpend`; a replay marks the incurred side alone; no such part, no mark;
a wire with null counts reads both sides as floors."""

from promptpotter.domain.records.money import CallPrice, ReplayPart, SentPart, TokenUsageRecord
from promptpotter.domain.spend_rollup import BilledSpend, MeteredSpend, SpendRollup


def part(n: int, *, sent: bool = True, tokens: int = 0) -> TokenUsageRecord:
    money = SentPart(hold_id=f"h{n}", part=0, kind="backend") if sent else ReplayPart(replay_id=f"r{n}", kind="backend")
    return TokenUsageRecord(money=money, node="task", input_tokens=tokens, output_tokens=0, arm=None)


NONE = CallPrice(kind="backend", model=None, provider=None, read="unread", usd=None, priced_by=None)
PAID = CallPrice(kind="backend", model=None, provider=None, read="reported", usd=0.25, priced_by=None)


def show(label: str, r: SpendRollup) -> None:
    b = r.by_kind["backend"]
    m = MeteredSpend.of(r, "bill")
    print(
        f"{label}: bucket bill_floor={b.bill_floor} incurred_floor={b.incurred_floor} | bill={m.bill!r} "
        f"incurred={m.incurred_usd_text!r} kind billed={m.kinds['backend'].billed_usd_text!r} "
        f"kind incurred={m.kinds['backend'].incurred_usd_text!r} | search_incurred_usd={r.search_incurred_usd} "
        f"| BilledSpend={BilledSpend.of(r.by_kind).reading!r} | counts {b.unpriced_parts}/{b.incurred_unpriced_parts}"
    )


billed = SpendRollup()
billed.bank(part(1, tokens=10), "backend", PAID, billed=True)
billed.bank(part(2), "backend", NONE, billed=True)
show("billed part at no price, 0 tokens", billed)
absorbed = SpendRollup()
absorbed.absorb(billed)
show("  after absorb", absorbed)
show("  after the wire", SpendRollup.model_validate(billed.model_dump()))

replay = SpendRollup()
replay.bank(part(1, tokens=10), "backend", PAID, billed=True)
replay.bank(part(3, sent=False), "backend", NONE, billed=False)
show("a replay at no price alone", replay)

plain = SpendRollup()
plain.bank(part(1, tokens=10), "backend", PAID, billed=True)
show("no such part", plain)

wire = plain.model_dump()
wire["unpriced_parts"] = None
for bucket in wire["by_kind"].values():
    bucket["unpriced_parts"] = bucket["incurred_unpriced_parts"] = None
show("a wire with null counts", SpendRollup.model_validate(wire))
```

### exports_cmp.py

```python
"""Link 2 proof 3: each translated export's counts beside the export link 2's own build of the leg files fresh,
paired by cycle id and spend kind (campaign ids hash the code, so they differ between builds); then each
not-counted export read through the product's parse and worded."""

import json
import sys
from pathlib import Path

from promptpotter.domain.export import parse_prompt_export
from promptpotter.domain.spend_rollup import MeteredSpend

COUNTS = ("unpriced_parts", "incurred_unpriced_parts")


def counts(home: Path) -> dict[tuple, object]:
    out: dict[tuple, object] = {}
    for f in sorted(home.rglob("export.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        key = (doc["cycle_id"], doc["campaign_id"].split("__")[0], f.relative_to(home).parts[0])
        n = sum(1 for k in out if k[:3] == key)
        spend = doc["spend"]
        out[(*key, n, "total", "unpriced_parts")] = spend.get("unpriced_parts")
        for kind, b in spend["by_kind"].items():
            for c in COUNTS:
                out[(*key, n, kind, c)] = b.get(c)
        out[(*key, n, "version")] = doc["artifact_version"]
    return out


translated, fresh = Path(sys.argv[1]), Path(sys.argv[2])
a, b = counts(translated), counts(fresh)
diff = [k for k in a.keys() | b.keys() if a.get(k) != b.get(k)]
nonzero = {k: v for k, v in a.items() if v not in (0, 10)}
print(f"{translated.name}: {len(a)} keys, {len(diff)} differing; nonzero/null counts: {nonzero}")
for k in sorted(diff, key=str)[:8]:
    print("  DIFF", k, a.get(k), b.get(k))
for f in sorted(Path(p) for p in sys.argv[3:]):
    for e in sorted(f.rglob("export.json"))[:3]:
        export = parse_prompt_export(e.read_text(encoding="utf-8"))
        m = MeteredSpend.of(export.spend, "bill")
        print(f"  {f.name}: v{export.artifact_version} bill {m.bill!r} incurred {m.incurred_usd_text!r}")
```

### judge_arith.py

```python

import json, sys
from math import isclose
from pathlib import Path
root = Path(sys.argv[1]).resolve() / "data"
J = lambda p: [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
book = [x for b in root.glob("projects/*/money_book.jsonl") for x in J(b)]
meters = {x["replay_id"]: x for x in book if x["record_type"] == "replay_metered"}
holds = {x["hold_id"]: x.get("ledger") or "" for x in book if x["record_type"] == "hold"}
for ledger in sorted(root.glob("projects/*/campaigns/promptpotter-self*/cycles/*/.runtime/cycle_events.jsonl")):
    rows = J(ledger)
    cached = [x["result"] for x in rows if x["record_type"] == "sample_scored" and x["result"]["cached"]]
    replays = [x["money"]["replay_id"] for x in rows
               if x["record_type"] == "token_usage" and x["money"]["record_type"] == "replayed"]
    reads: dict[str, int] = {}
    for r in replays:
        reads[meters[r]["price"]["read"]] = reads.get(meters[r]["price"]["read"], 0) + 1
    priced = sum(meters[r]["price"]["usd"] for r in replays if meters[r]["price"]["usd"] is not None)
    inner = {c["pipeline_data"]["cell_report"]["inner_campaign"] for c in cached}
    billed = sum(x["price"]["usd"] for x in book if x["record_type"] == "bill"
                 and x["price"]["read"] in ("reported", "rate_priced")
                 and any(f"/campaigns/{c}/" in holds[x["hold_id"]] for c in inner))
    print(ledger.parents[3].name, "cached", len(cached), "replayed parts", len(replays), reads,
          "metered", priced, "inner bills", billed, isclose(priced, billed, abs_tol=1e-9))

```

### rebuild.py

```python
import json, sys
from collections import defaultdict
from pathlib import Path
root = Path(sys.argv[1]).resolve() / "data"
J = lambda p: [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
bills = defaultdict(list)
for b in root.glob("projects/*/money_book.jsonl"):
    for x in J(b):
        if x["record_type"] == "bill":
            bills[x["hold_id"]].append(x)
for ledger in sorted(root.glob("projects/*/campaigns/promptpotter-self*/cycles/*/.runtime/cycle_events.jsonl")):
    for line in J(ledger):
        if line["record_type"] != "sample_scored":
            continue
        rep = line["result"]["pipeline_data"].get("cell_report", {})
        trees = sorted(root.glob(f".inner/*/*/campaigns/{rep.get('inner_campaign')}/cycles/*/.runtime/cycle_events.jsonl"))
        by = defaultdict(lambda: {"input": 0, "output": 0, "usd": 0.0, "reads": defaultdict(int)})
        for inner in trees:
            for t in J(inner):
                if t["record_type"] != "token_usage" or t["money"]["record_type"] != "sent":
                    continue
                n = by[t["node"]]
                n["input"] += t["input_tokens"]; n["output"] += t["output_tokens"]
                for b in bills[t["money"]["hold_id"]]:
                    n["reads"][b["price"]["read"]] += 1
                    n["usd"] += b["price"]["usd"] or 0.0
        print(rep.get("inner_campaign"), "trees", len(trees), "row cost", rep.get("cost"), "rebuilt",
              round(sum(v["usd"] for v in by.values()), 9), "| row tokens", rep.get("tokens"), "rebuilt",
              sum(v["input"] + v["output"] for v in by.values()),
              {k: (v["input"], v["output"], round(v["usd"], 9), dict(v["reads"])) for k, v in by.items()})
```

### legs_vs.py

```python
import sys
from pathlib import Path
sys.path[:0] = ["scripts"]
from gatehouse import offline_legs as ol
from leg_store import EntriesAsked, where, workspace_of
bases = ol.stored(Path(sys.argv[1]).read_text(encoding="utf-8"))
legs = {name: workspace_of(name, entry) for name, entry in where(EntriesAsked()).items()}
for leg, moved, files, told in ol.moved_against(legs, bases):
    if len(sys.argv) > 2 and not any(leg.startswith(p) for p in sys.argv[2:]): continue
    print(f"{leg}: {ol._verdict(moved)}; derived {ol._verdict(files)}", *told, sep="\n")
```

### classify.py

```python
import gzip, json, re, sys
from collections import Counter
sys.path[:0] = ["scripts"]
from gatehouse.offline_legs import entries
base, tip = sys.argv[1], sys.argv[2]
CLASSES = [("step_tokens/report keys", r"step_tokens|cell_report\.(cost|tokens)\b"),
           ("prompt Nk tokens", r"template_fields|problem_description|optimizer_prompt|\bprompt\b"),
           ("tokens/prefix", r"\.tokens\b|\.tokens\.|\.prefix\b|\.prefix\.|tokens_text|\btokens\b"),
           ("sample input/output_tokens", r"input_tokens|output_tokens"),
           ("said detail", r"said|detail")]
def V(p): return json.loads(gzip.decompress(open(p,"rb").read()))
for leg in sys.argv[3:]:
    b, t = V(f"{base}/potter/{leg}/derived-values.json.gz"), V(f"{tip}/potter/{leg}/derived-values.json.gz")
    per = Counter(); odd = Counter()
    for label in sorted(b.keys() & t.keys()):
        for name in sorted(b[label].keys() & t[label].keys()):
            eb, et = entries(b[label][name]), entries(t[label][name])
            ob, ot = Counter(eb)-Counter(et), Counter(et)-Counter(eb)
            for side, only in (("-", ob), ("+", ot)):
                for e, n in only.items():
                    if name == "readout.log":
                        cls = "readout io=/tags" ; 
                        if not re.search(r"io=|\[l1_|\[llm_|c\?", e): cls = None
                    else:
                        path = e.split(": ", 1)[0]
                        cls = next((c for c, rx in CLASSES if re.search(rx, path)), None)
                    if cls is None: odd[(name, side, re.sub(r"\[\d+\]", "[]", e)[:220])] += n
                    else: per[(name, cls)] += n
    print("==", leg)
    for k, n in sorted(per.items()): print("  ", k, n)
    for k, n in list(odd.items())[:15]: print("  UNCLASSED", k, n)
    print("   unclassed total", sum(odd.values()))
```

### paths.py

```python
import gzip, json, re, sys
from collections import Counter
sys.path[:0] = ["scripts"]
from gatehouse.offline_legs import entries
base, tip, leg = sys.argv[1:4]
def V(p): return json.loads(gzip.decompress(open(p,"rb").read()))
b, t = V(f"{base}/potter/{leg}/derived-values.json.gz"), V(f"{tip}/potter/{leg}/derived-values.json.gz")
c=Counter()
for label in b.keys() & t.keys():
    for name in b[label].keys() & t[label].keys():
        if name=="readout.log": continue
        eb, et = entries(b[label][name]), entries(t[label][name])
        for side, only in (("-", Counter(eb)-Counter(et)), ("+", Counter(et)-Counter(eb))):
            for e in only: c[(name, side, re.sub(r"\[\d+\]|\.C\d+(\.\d+)?|\.[0-9a-f]{16}", "*", e.split(": ",1)[0]))]+=1
for k,n in sorted(c.items()): print(n,k)
```

### pin_book.py

```python
import json, sys, glob
from collections import Counter
from math import fsum
for side in sys.argv[1:]:
    root = side + "/data"
    J = lambda p: [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()]
    tu = Counter()
    for led in glob.glob(root + "/projects/*/campaigns/promptpotter-self*/cycles/*/.runtime/cycle_events.jsonl"):
        for x in J(led):
            if x["record_type"] == "token_usage":
                tu[(x["node"], x.get("role"), x["money"]["record_type"])] += 1
    book = [x for b in glob.glob(root + "/projects/*/money_book.jsonl") for x in J(b)]
    bills = [x for x in book if x["record_type"] == "bill"]
    holds = [x for x in book if x["record_type"] == "hold"]
    print(side.split("/")[-3], "outer token_usage by (node, role, kind):", dict(tu))
    print("   bills", len(bills), "sum", fsum(x["price"]["usd"] or 0 for x in bills), "unread", sum(x["price"]["usd"] is None for x in bills), "| holds", len(holds))
```

### rebuilt_vs_fresh.py

```python
import json, sys, glob
def rows(home):
    out = {}
    for f in glob.glob(home + "/projects/*/measurements/cells/*.jsonl"):
        for l in open(f, encoding="utf-8"):
            r = json.loads(l); pd = r.get("pipeline_data") or {}
            if "inner" in (pd.get("cell_report") or {}):
                out[(r["config_key"], pd["cell_report"].get("inner_campaign"))] = pd.get("step_tokens")
    return out
a, b = rows(sys.argv[1]), rows(sys.argv[2])
print("landed rows", len(a), "fresh rows", len(b), "keys equal", a.keys() == b.keys())
for k in sorted(a):
    x, y = a[k], b.get(k)
    diffs = []
    for node in sorted(set(x) | set(y or {})):
        sx, sy = x.get(node, {}), (y or {}).get(node, {})
        for f in sorted(set(sx) | set(sy)):
            vx, vy = sx.get(f), sy.get(f)
            if f == "cost_usd" and vx is not None and vy is not None and abs(vx - vy) <= 1e-9 and vx != vy:
                diffs.append(f"{node}.{f} within 1e-9: {vx!r} vs {vy!r}")
            elif vx != vy:
                diffs.append(f"{node}.{f}: landed {vx!r} fresh {vy!r}")
    print(k[0][:12], k[1], "EQUAL" if not diffs else diffs)
```

### leftover.py

```python
import json, sys, subprocess
home = sys.argv[1]
files = subprocess.run(["grep", "-rl", '"inner_campaign"', home], capture_output=True, text=True).stdout.split()
def walk(o):
    if isinstance(o, dict):
        cr = o.get("cell_report")
        if isinstance(cr, dict) and "inner" in cr and ({"cost", "tokens"} & cr.keys()):
            yield sorted({"cost", "tokens"} & cr.keys())
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)
for f in files:
    text = open(f, encoding="utf-8").read()
    try: docs = [json.loads(text)]
    except Exception: docs = [json.loads(l) for l in text.splitlines() if l.strip()]
    held = [k for d in docs for k in walk(d)]
    print(len(held), "rows holding cost/tokens:", f[len(home)+1:])
```

### proof4.py

```python
import json, sys, glob
from promptpotter.domain.scoring import MeasuredCell, Grade, GradedCell
from promptpotter.domain.fitness_fold import cell_channels_of
from promptpotter.domain.spend import TokenAccount, StepUsage
from promptpotter.domain.dashboard_fold import sample_row
from promptpotter.application.scoring.formula.compiler import cell_namespace, objective_namespace, compile_expression
from promptpotter.application.optimizers.potter.dispatch.injections.panels import _verifier_outcome
from promptpotter.application.views.render.sample import fmt_query_result
from promptpotter.application.views.measurement_log import _span
from promptpotter.domain.pipeline_params import NodeCall
G = Grade(*([None] * len(Grade._fields)))._replace(fitness=0.5, objective=0.5)
def row(home):
    for f in sorted(glob.glob(home + "/projects/*/measurements/cells/*.jsonl")):
        for l in open(f, encoding="utf-8"):
            r = json.loads(l)
            if "inner" in ((r.get("pipeline_data") or {}).get("cell_report") or {}):
                return r
def show(label, raw):
    facts = MeasuredCell.from_wire(raw); pd = facts.pipeline
    print(f"== {label}: bytes step_tokens {json.dumps(raw['pipeline_data']['step_tokens'])}")
    ch = cell_channels_of(facts, G)
    print("  cell_channels_of:", {k: ch[k] for k in ch if k in ("cost", "tokens", "fitness")}, "| cost key", "cost" in ch, "| tokens key", "tokens" in ch)
    print("  from_step_tokens:", TokenAccount.from_step_tokens(pd.step_tokens))
    print("  from_rows([row]):", TokenAccount.from_rows([pd.step_tokens]))
    per_cell = compile_expression("fitness - 0.1 * cost", source="per_cell scoring formula")
    try: print("  per_cell 'fitness - 0.1 * cost':", per_cell.evaluate(objective_namespace(facts, G), "row"))
    except Exception as e: print("  per_cell 'fitness - 0.1 * cost':", type(e).__name__, str(e)[:160])
    ns = cell_namespace(facts, G)
    print("  cell_namespace binds input_tokens:", "input_tokens" in ns, "| output_tokens:", "output_tokens" in ns, "| cost:", "cost" in ns, "| tokens:", "tokens" in ns)
    print("  _verifier_outcome:", repr(_verifier_outcome(GradedCell.of(facts, G))))
    tags = {n: n[:4] for n in ["l1_critique", "l1_generate", "llm_only"]}
    print("  readout:", fmt_query_result(0, facts, G, display_tags=tags))
    for node in pd.step_tokens:
        sp = _span(node, NodeCall.model_validate({}), pd, {}, {}, [])
        print(f"  measurement log {node}: input {sp.input_tokens} output {sp.output_tokens} cache_read {sp.cache_read_tokens} rate_priced_usd {sp.rate_priced_usd} cost_usd {sp.cost_usd}")
show("copy 2 (unknown)", row(sys.argv[1]))
show("copy 1 (rebuilt)", row(sys.argv[2]))
hand = {"sample_key": "k", "pipeline_data": {"terminal_node": "l1_critique", "step_tokens": {"l1_critique": {"input": 2000, "output": 400, "estimated": False}}}}
facts = MeasuredCell.from_wire(hand)
print("== decision 7, hand-built: one step, tokens and no cost_usd under an unrouted pair")
print("  cell_channels_of:", cell_channels_of(facts, G), "| cost key", "cost" in cell_channels_of(facts, G))
```

### kept_vs.py

```python
import sys
from pathlib import Path
sys.path[:0] = ["scripts"]
from gatehouse import offline_legs as ol
a, b = Path(sys.argv[1]), Path(sys.argv[2])
for l, moved, files, told in ol.moved_against({"potter": b / "potter"}, {"potter": a}):
    if any(l.endswith(x) for x in sys.argv[3:]):
        print(f"{l}: {ol._verdict(moved)}; derived {ol._verdict(files)}")
        print(*[t for t in told if "search_usd" in t], sep="\n")
```

### walkhome.py

```python
import shutil, sys
from dataclasses import replace
from pathlib import Path
from promptpotter.application.jobs.interlock import deploy_lock
from promptpotter.application.maintenance.landing import walk_steps
from promptpotter.application.maintenance.migration import steps_from
from promptpotter.application.maintenance.steps import STEPS
from promptpotter.config.paths import long_form
from promptpotter.infrastructure.landed import landing_key
from promptpotter.infrastructure.store.io import held_lock
from promptpotter.infrastructure.store.root import Root
home = Path(sys.argv[1]); key = sys.argv[2]; out = Path(sys.argv[3])
shutil.rmtree(out, ignore_errors=True)
copy = Path(shutil.copytree(long_form(home), long_form(out)))
root = replace(Root.from_env(), home=copy)
walk = steps_from(key, landing_key(), STEPS)
root.jobs_dir.mkdir(parents=True, exist_ok=True)
d = held_lock(deploy_lock(root.jobs_dir), wait_s=0)
once = walk_steps(root, walk)
print("refused", once.refused)
for step, said in zip(walk, once.migrated):
    if step.leaves in sys.argv[4:]: print(said)
```

### fresh.py

```python
import json,sys,glob
home=sys.argv[1]
n=0
for led in glob.glob(home+"/projects/*/campaigns/*/cycles/*/.runtime/cycle_events.jsonl"):
    for l in open(led):
        d=json.loads(l)
        if d["record_type"]=="sample_scored":
            pd=(d.get("result") or {}).get("pipeline_data") or {}
            if "cell_report" in pd and "inner_campaign" in pd["cell_report"]:
                print(pd["cell_report"].get("inner_campaign"), "cost" in pd["cell_report"], json.dumps(pd.get("step_tokens")), d["result"].get("cached"))
                n+=1
                if n>4: sys.exit()
```

### rows.py

```python
import json,sys,glob,collections
home=sys.argv[1]; c=collections.Counter()
for led in sorted(glob.glob(home+"/projects/*/campaigns/*/cycles/*/.runtime/cycle_events.jsonl")):
    for l in open(led):
        d=json.loads(l)
        if d["record_type"]=="sample_scored":
            pd=(d.get("result") or {}).get("pipeline_data") or {}
            st=pd.get("step_tokens")
            if st and any(not s.get("unreported_attempts") for s in st.values()):
                print(led.split("/")[-4], pd["cell_report"].get("inner_campaign"), sum(s["input"]+s["output"] for s in st.values()), json.dumps(st))
            elif st: c[json.dumps(st)[:120]]+=1
for k,v in c.most_common(4): print(v,k)
```

### stamp.py

```python
from pathlib import Path
from promptpotter.config.paths import enter_home
enter_home(Path("/tmp/claude-0/p33/c1/data"))
from promptpotter.application.scoring.sample_measurement import _reported_usage
from promptpotter.domain.spend import StepUsage, TokenAccount
step = {"l1_critique": StepUsage(tokens=TokenAccount(input=2000, output=400))}
for pairs in ({"l1_critique": ("minimax/minimax-m3.1-flash", "openrouter")}, {}):
    print("pairs", pairs, "->", _reported_usage(step, pairs)["l1_critique"].wire())
```

### conn.py

```python
from promptpotter.application.inner.spawn import CONNECTOR as C
print("promptpotter connector: execution", C.execution, "| holds_own_sends", C.holds_own_sends, "| sent_spend_bound", C.sent_spend_bound)
print("=> cell_bound returns None (sample_measurement.py:288); _in_process_cell opens no reserve and no admission (backend.py:478-481), so `admission is None` and no close reads ReportedSpend.unread")
```

### exp.py

```python
import json, sys, glob
for c in sys.argv[1:]:
    for e in glob.glob(c + "/cycles/*/export.json"):
        s = json.load(open(e))["spend"]
        print(c.split("/")[-1], "export v", json.load(open(e))["artifact_version"], "unpriced_parts", s.get("unpriced_parts"),
              {k: (b.get("incurred_usd"), b.get("incurred_unpriced_parts")) for k, b in s["by_kind"].items() if b.get("incurred_usd") or b.get("incurred_unpriced_parts")})
```

### req5.py

```python
import sys, difflib, collections, re
from pathlib import Path
a, b = Path(sys.argv[1]), Path(sys.argv[2])
for leg in sys.argv[3:]:
    da, db = a / "potter" / leg / "requests", b / "potter" / leg / "requests"
    seen = collections.Counter()
    for f in sorted(db.rglob("*")):
        g = da / f.relative_to(db)
        if not (f.is_file() and g.is_file()): continue
        x, y = g.read_text(encoding="utf-8").split("\\n"), f.read_text(encoding="utf-8").split("\\n")
        if x == y: continue
        for l in difflib.unified_diff(x, y, n=0, lineterm=""):
            if l.startswith(("---", "+++", "@@")): continue
            seen[re.sub(r"\d[\d,.]*", "N", l)[:200]] += 1
    print("==", leg)
    for k, n in seen.most_common(8): print(f"  {n}x {k}")
```

### tipsum.py

```python
import re, collections
lines = open("/tmp/claude-0/tip.out", encoding="utf-8").read().splitlines()
groups = collections.defaultdict(list)
for l in lines:
    m = re.match(r"^(\S+): against \S+: (.*?); derived (.*)$", l)
    if m: groups[(m.group(2), m.group(3))].append(m.group(1))
for (dec, der), legs in sorted(groups.items(), key=lambda kv: -len(kv[1])):
    print(len(legs), "|", dec, "| derived", der[:160], "|", legs if len(legs) < 12 else legs[:4] + ["..."])
print(sum(len(v) for v in groups.values()), "legs")
```
