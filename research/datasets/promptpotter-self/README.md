# PromptPotter-self — Optimizer-of-the-Optimizer

A self-referential dataset: outer PromptPotter optimizes the **optimizer prompts** that drive the
inner PromptPotter cycle. Connector boundary: `promptpotter/application/inner/spawn.py`. What is true of L4:
[`docs/concepts/l4.md`](../../../docs/concepts/l4.md).

Pick a member by the question:

| member | question | what it runs |
|---|---|---|
| `debug/` | does the machinery work | two small seats and one held out, two arms, each round held for review; never a result |
| `screen/` | is an idea promising | twelve small tasks, nine others held out |
| `confirm/` | is it really better | twelve tasks `screen` never reads, two seeds each |

The tasks are [`../unwritten-rules/`](../unwritten-rules/README.md)'s, which says whose runs may be read row by row.
`confirm` runs the shared geometry, `family.yaml::panel`; the other two state what they shrink.
`smoke/` and `pin/` are the offline run's fixtures, never paid runs. Seeds and splits are fixed, so a
second run replays every inner run of an optimizer nobody changed.

Each outer "sample" is one seat of a member's panel (`screen/dataset.yaml::panel`):
it mints and runs a full inner campaign on the seat's benchmark under the member's `inner_campaign`. Each inner run reports a vector of
measurements (`domain/l4/proxies.py::OuterSampleProxies` is the scored one) and its held-out
`bench_rows`; the family formula
(`research/datasets/promptpotter-self/family.yaml::campaign.evaluator`) re-anchors **one** of them — `held_out_lift`, the area
under the inner run's held-out curve — into [0,1] and nothing else. The rationale lives in
[`docs/concepts/l4.md`](../../../docs/concepts/l4.md) § The measurand.

**What remains** — owned by
[`docs/specs/roadmap.md`](../../../docs/specs/roadmap.md) § L4 closure.

**The panel geometry and why a panel is wider than its elimination floor** — owned by `family.yaml::panel`. Do not re-derive a cost from the knob values: the factors
multiply, and an arithmetic estimate was 3× under the measured rate.

## Reading a cost figure

**An absolute campaign total is not quotable** — it depends on how many arms elimination cuts and
how much of each cell replays. The per-cell rate is, and it comes off the ledger, never a stopwatch: group `token_usage` records by their price's
kind, their node and whether they carry a charge, and price them with `infrastructure/llm/pricing.py::compute_usd`.

**A replay's record carrying its price and no charge is what makes such a figure honest.** The
content-addressed caches are tenant-global, so a replayed cell costs $0 while doing the same search —
on the banked corpus that was roughly half the bill. All records give the cold-equivalent (incurred)
figure, the charged ones alone give what was billed; a clock cannot say which it measured, and the last figure taken that
way was an order of magnitude optimistic. One trap: the duration distribution of *completing* cells
is censored, since a cell that hits its wall-clock deadline emits no record at all.

**Cut samples or rounds to save money, never tasks** — the panel width is what makes elimination and
the winner election work, and `family.yaml::panel` states the floor and its reason.
