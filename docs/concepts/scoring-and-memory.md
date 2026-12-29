# Scoring and Memory

**Traces are facts. Scores are policy.** A trace records what the pipeline did; a score judges *over* a
trace under the active formula, on demand. Traces are written once and never edited.

## The archive

**Archive vs ledger** is [`../architecture.md`](../architecture.md) § Measurement archive's; scopes and filing
are [`store/CLAUDE.md`](../../promptpotter/infrastructure/store/CLAUDE.md) § The archive is not scoped by
campaign; tenancy is [`../decisions.md`](../decisions.md) § 0008. Cache reuse and cross-run digests are derived
views over the archive, never a second store.

**A cell is one configuration measuring one sample, and it keeps every answer it was given.** An answer is filed
under the node-chain prefix that PRODUCED it, so every configuration sharing that prefix reads it. A
configuration × bank's answers are its **population**; each reader declares its take over it. The archive knows
no run, campaign or round: the ledger names the answers a walk took. **A measurement is filed once**: a claimed
cell as its claim retires, so a waiter replays it, any other at its take or its stopped walk's bank
(`walk.py::WalkState.file`). **A press moves the bill, never the running
campaign's record**: what its walks bought and none took (a look-ahead cell a cut discarded,
`domain/records/passes.py::UntakenBoughtRecord`) is filed, every other campaign's memory, and left out of its own until one of
its walks takes it (`archive_queries.py::OpenAt`). Every other answer stays memory, its campaign deleted or not.

**Every row is FACTS, never a grade** (§ Rescore-on-load). **A row's `role` is WHY the scoring pass ran**; which
roles a reading may see is part of its identity, so readings in two scopes never pair. **No key names an
optimizer, a position, a dataset name or a backend** — an arm two optimizers both propose replays free.

**The content hashes are not interchangeable:**

| Hash | Names | Carried on |
|---|---|---|
| `config_key(node_configs)` | where a configuration's cells are FILED — one per prefix of its node chain | `cells/{config_key}.jsonl` |
| `PipelineSchema.sp_hash(params)` | the searchpoint over the same resolved node configs | index entries' `prompt_fields_id`, ruler rows, `reading.sp_hash` |
| `JobSearchPoint.content_hash(dataset)` | a campaign's root; files nothing | the root |
| `OptSearchPoint.id` | the individual's own content, less the campaign's framing and the demo pool | `CandidateFacts.individual` |

**Never re-derive `sp_hash` downstream:** `resolved_params` is the node configs with each rendered `prompt`
stripped, and the hash covers that prompt — a recompute addresses no cell, and nothing raises.

## The bench headline

At run init the bank splits into a **search split**, a held-out **bench set** and a **demo pool**,
over DISTINCT samples. Every optimizer node sees the search split alone — the demo pool only
as shot material — and no node ever sees the bench set, the check-in model included. The bench scores each optimizer's result on the
bench set with ONE evaluator; that is the headline every surface serves.

**Every reading carries two columns, `fitness` and `composite`, each with its own band and paired lift, and
names which is the headline** (`domain/bench.py::BENCH_HEADLINE`). **The bench grades the pick the optimizer
DECLARED** — its selector's last selection — never one the bench makes by comparing rounds read on different
rows ([`../research/benchmarks.md`](../research/benchmarks.md) § The winner's own number is biased upward). A
line that ended without failing and closed no round declared its origin, read as a search that adopted nothing.

**The graded result is the CAMPAIGN's, never a cycle's**: the fold of its line's ledgers. **When passes are
sent is the campaign's `bench_trigger`**: by default (`manual`) only when asked. The run keeps the price of both from
its search, at what its own cells cost once the origin is measured, over as many held-out rows as a quarter of the
budget pays for in every pass (`initialization/mint.py::plans_under`). As it ends it says that price and waits for one
of three answers: run the test (`held-out`), raise the limit and search on, or skip it (`held-out --skip`). Until then
its result is said as not tested on unseen rows. `at_end` sends the origin's pass at the start and the selection's at
the end unasked. Where the bench stands is ONE served status every door reads.

## Rescore-on-load

**The archive holds no score at all.** Its write seam strips every grade a row carries, so a banked row is what
was measured — answer, tokens, latency, the backend's observations; a grader's reply is kept beside the answer, never on it.

Every read grades under an evaluator it names, through ONE derivation (facts → graded cells → population → folds →
readings). Fresh samples, cache hits, the δ ruler, cross-campaign reads, every mask and the bench headline take
that step, so rows banked under one formula read under another exactly as a fresh run would. **A lens is an
evaluator, not a formula over aggregates**: `evaluator:<name>=F` is the campaign's evaluator with part `<name>` set to `F`
([`../operations/mask-projection.md`](../operations/mask-projection.md)). A formula that cannot be evaluated
halts the run; it is never written into a row. A formula CHANGE on a running cycle is
[`../operations/persistence-and-state.md`](../operations/persistence-and-state.md) § Changing the composite
formula — fork, never swap.

**Two costs**, answering different questions:

- **The bill** — money that left the account; cache hits contribute nothing. The headline, and what the spend
  budget caps; a published figure also carries the raw tokens and the price table's date and never omits the
  optimization spend ([`../research/external-constraints.md`](../research/external-constraints.md) § Cost reporting).
- **The incurred cost** — what the search would cost against a cold cache, cache hits priced from the tokens
  they recorded, each cell once per campaign. What a *measurement of a candidate* divides by; a bench lift
  divides by the SEARCH's share alone. **A controlled arm's ceiling caps this one**: arms of one head-to-head
  may replay each other's cells, so a ceiling on the bill would hand whichever arrived second a larger search.

**Either cost lands in a bucket named for who spent it** (`optimizer` / `backend` / `judge` / `diagnostic` /
`bench`). A bucket is never an exemption: every ceiling
counts all five, the held-out passes included. What compared roots are held equal on is the search's share alone
(`domain/spend.py::Spend.searched`), read beside the ceiling.

**Two caches, and the word only belongs to one.** A **replay** — our archive answered, nothing billed — is a
boolean. A **prefix-cache read** — a provider discounted part of the input — is a token count, a SUBSET of the
input; a replay is never shown a discount. The provider cache is per-replica and warms by repetition, and it is
why the optimizer prompt renders everything volatile last.

## Deprecated samples

A deprecated result is evicted from cache and re-measured, **but it still counts** — a refusal or a truncation
is what the prompt produced, so it is the miss the formula grades. Which advisories derive a fatal or infra
code: `domain/results_health.py::classify_result`.

A fatal code is one row of the failure map, and every failure is two axes. The DETECTION POINT picks the record,
its score effect and lifecycle; the NURSE OWNER falls out of the record: only a `RuntimeFailure` carries a choice,
`owner: NurseOwner` ∈ {L1, OPERATOR}.

| | Failure 1 | Failure 2 | Failure 3 |
|---|---|---|---|
| Producer → Nurse | L1 → L1 | L1 → L1 / OPERATOR | L2 → L3 |
| Detector | `children.py::admission_failures`, potter's `validators.py`, at parse | `DegradationCheck`, mid-eval | L2's patience (`potter/members.py::Escalation.act`) |
| Record | `ValidationFailure` | `RuntimeFailure` | (patience event) |
| Storage | the arm's `validation_failures`; a round with no arm, `L1Readout.l1_parse_failure` | `Cycle.runtime_failures`, off the banked rounds | the ladder's L2 `stall_count` |
| Nurse's writeback | L1 re-proposes a valid override | L1 retunes the node · or the operator trims schema/model | `L3Memory.plan` |
| Score effect | synthetic 0 | real score, candidate eliminated mid-eval | none |

Two rules a new row keeps: every `content_empty` row is gated on the result not having answered (the advisory
describes one ATTEMPT; the backend's retry beside it can succeed), and a fatal code is deterministic for the whole
config, so a rule that could fire on a row that answered correctly eliminates a good one.

## Which rows a reading counts

**A reading's population is the population that was sent.** One predicate decides it for every number an
optimizer elects on and the bench headline alike. Three kinds of row leave: a provider, machine or
unnamed fault, a cell that ran to its end with nothing to grade, and a row the formula cannot grade. Everything the configuration
caused stays: a refusal, a truncation or an empty answer is graded, and a charged error is a miss at 0.0
wherever a label defines one. A bench pass that ends with more rows lacking a verdict than its split's
`tolerance` reads nothing.

**A cell measured more than once is one piece of evidence**: every statistic reads one standing row per cell
(its last row carrying a verdict, else its last row).

## Decision replay + fork

Optimizer choices derive from scored numbers, so they replay: on resume the optimizer rescores under the
current evaluator and re-runs each recorded decision — match → the round stands, mismatch → halt at the
divergence point, then a fork ([`../operations/persistence-and-state.md`](../operations/persistence-and-state.md)
§ Recovery: resume, rewind, fork). Full LLM outputs are archival, never read by replay.

## Composite — what the race reads, not what elects

**θ is fit on the composite, not on fitness**
([`../methods/verdict-resolution.md`](../methods/verdict-resolution.md) § The model): each cell carries what it was
WORTH (`objective`) beside whether it was RIGHT (`fitness`), so a campaign that weighs length or cost there races on
that weight, and its winner is picked by right answers, then by the run's `wish`, the price or the time
([`../methods/candidate-elimination.md`](../methods/candidate-elimination.md) § The θ rule). An answer
time (`EditDraftPatch.within_s`) is the composite in one shape, `domain/campaign_config.py::timed_text`, and under it
a right answer counts by it for the winner too (`domain/campaign_config.py::lead_part`). A cost penalty folded into `fitness` would render a correct-but-slow answer a MISS and send L1 to repair reasoning that was right.
Declare one as the part `campaign.graded_parts.composite` names in `{dataset}/dataset.yaml::campaign.evaluator`; where
it names the fitness part, the two are one number.

**A charged error is a miss at the floor**: each role's part reads its derived bottom (`PartFacts.lo`). An
episode that ran out of turns and was graded is a scored miss. Each part's closure id, and so the evaluator id,
carries the rubric and model of each grader it reads, so a changed grader re-reads the stored answers and buys only its
own calls: the answer is filed once, and no grader keys it.

**A length charge is BOUNDED, so fitness dominates it.** A token-charged composite declares
`fitness * keep(tokens, λ, median(tokens, rows=origin))` = `fitness * ((1 − λ) + λ · B / max(B, tokens))`, `λ = 0.08`,
`B` the origin's median tokens: 1.0 up to `B`, never below `1 − λ`. The guarantee: **no miss beats a hit**, and
**no fitness gap above `λ` can be overturned by length** — per arm the mean composite lies in `[(1 − λ)·a, a]`.
The compile derives its range from the rows (`keep` answers [0, 1]), so the text needs no `clamp`: its derived
bottom, the charged error's value, is 0.

**The anchor is measured.** A `rows=origin` aggregate is bound once, by the read that closes the origin
(`application/bench/node_context.py::measure_reference`), and appended to the ledger as an
`EvaluatorBoundRecord`: a resume, a fork and every served read compile the evaluator with the filed value,
and one that replaced a part the aggregate reads binds it afresh.
Until then no part reading it grades a cell, so the origin's level is absent, never its correctness.
**Fitness** displays alongside as the subset-relative correctness, so a win with hidden costs is visible
as a gap between the two.
