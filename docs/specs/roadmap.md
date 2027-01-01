# Roadmap

What comes next, in order, and what waits. What is true of the code today stands in [`../concepts/`](../concepts/the-loop.md);
why a boundary sits where it does is [`../decisions.md`](../decisions.md)'s; debt is
[`code-debt-cleanup.md`](code-debt-cleanup.md)'s. PAID marks a step that buys model calls. Any new endpoint is
multi-tenant by default.

## Sequence

### The order

1. **The release.** Waits for the operator's word. Ends when it is published and the hosted instance runs it.
2. **The engine closed.** Waits for the release. What the old round left behind goes; one reading answers every
   comparison; a setting has one shape, a pipeline's and an optimizer's alike; and an answer's price counts in every
   choice, not between equals alone. Ends when these four are landed or refused. After that the files
   of potter, our own optimizer, stay shut: each edit there voids the paid runs of step 3.
3. **L4, the optimizer optimizing itself, on that engine** (PAID; § L4 closure). Waits for step 2. Its inner runs draw on
   a private pool of tasks with room to improve, half of them starting at a prompt an earlier run got stuck on. First
   the start alone; then one round with an arm known to be worse, to see whether the panel sees it; then the first
   large round. Ends when that round's winner is proven, or refuted, on tasks no round used.
4. **Accounts and keys on one shape**, so that this part can stand alone for other web applications. Waits for step 3's
   first large round. Ends when an account's facts are all folds of its one log and another application can use it.
5. **One word for each set of questions, and one final number.** Waits for step 4. Ends when the terminal, the page,
   the export and the manual use the same words and show the same number for a finished run.
6. **`take`.** Waits for step 5, since it asks on that number. A finished run asks "take it?"; a yes makes its prompt
   the dataset's own start and hands over the text. Ends when the next run on that dataset starts from it.
7. **The lanes**, each at its own pace after that: the bench and the preprint (§ The bench) · the hosted beta
   (§ Hosted beta) · capability (§ Later, by the event each item names) · embedding (§ Embedding (M15)).

### Forks left to the operator

**Open:** which env file the hosted box keeps · whether a declared bench becomes the total of held-out rows (§ The bench)
· the host assistant's questions (§ Host assistant) · who may edit grants, and whether a delegate is its own tenant
([`../decisions.md`](../decisions.md) § 0005), decided before any grant changes.

**Decided, and not asked again:**

- *Launches.* One past its account's own limit waits behind the account's own runs and starts by itself. A budget raised
  while a run works binds at once. A last launch's refusal never withholds the offer; a refusal past START stands in the
  cycle's stop and on its job's END line, two holders on purpose.
- *Money.* Holds stay worst-case, and a send held out only by others' holds waits. A send is refused where only a sibling
  run's reserve for its final check holds its room, since that run may wait on the asker.
- *Writing.* An operator's own arm may write `l1_generate.answer_format`; the proposer may not. A served field nobody acts
  on is dropped. A fork saves only what was changed. Notices are files, no box lines.
- *Resume* validates a filed round and never re-executes it: the caches it would lean on can be evicted.
- *The formula language* holds no area under a curve and no spread over a family of lifts. The closed-set reading takes
  6 of 8,051 hits wrongly and stands: a rule for them would read prose.
- *One process a seat* is not planned: the calls out, their pacing, a pause and a hold would all cross processes.
- *A prompt field's order* is an operator's setting, never an optimizer's axis: a reorder re-keys every cell.
- *The visits analytics* stay in this repository. Whether an upload's bytes are kept before the parse is decided with
  the anonymous upload (§ Hosted beta).

**Kept on the operator's word** (a survey proposes none of them again): the n8n and dbllmbench connectors; the grounding
and simpleqa judges; SealQA (a Harbor source recipe); `goal.right`, the share right a run stops at; the two recombination
routes, L2's crossing and the drawn one; archive and unarchive; the visits and the daily digest; the account trail; the
Telegram admin bot.

### The old ways

An old way that stands beside its replacement leaves with the event named here, and for no other reason does one stand
([`backbone-v2.md`](backbone-v2.md) § Law 3). A landing that brings a new way deletes the old one, or adds its line here.

**When every box has landed a release that no longer writes the file.**

| Old way | What still holds it |
|---|---|
| the rehearsal of a landing from the last release (`potter/upgraded`) | the last release's homes; it is pointed at the newest one at each release, so it is never more than one release old |
| the word to a box older than the last release (`update.sh`, `install-service.sh`) | a box that skipped a release |
| `Refund` lines in an account's book, and `grant.json` | files a landing keeps: each standing book and grant is looked at once, then the reader goes |

**When another program has changed.**

| Old way | What it waits for |
|---|---|
| TermNorm asked `/status` for a version, and `rewrite_field` stated for it | its `GET /version`, and the field in its own `GET /pipeline` |
| our budget of sends beside TermNorm's own retries | its retries leaving |
| the sentence that names a plugin group's new name | one release |

## Optimizer tuning — the standing board

The goal is the price of a unit of optimizer progress, per dollar and per minute; how to work it is the `potter-self`
skill's. **The operator's bar:** at least +10 points on a held-out bench in about five rounds, then the same lift in less
wall clock, on an official dataset with a natural origin below 0.4. **The path:** replicate the nearest climbing setting;
screen library blocks without the optimizer (`mating.left_empty` lays them out, PAID, on the operator's word); screen the
optimizer model per method and per step ([`../../paper/notes/model-per-method.md`](../../paper/notes/model-per-method.md));
combine the winners. **How a cut is made:** read the bills on disk and take plain waste first; then switch off or shrink
one part at a time, dearest first, in pilots of cents; a cut stays only if it holds on several ordinary datasets.

**Measured on the engine as it stands** (one request a round, the instruction written whole, right answers read):
reading 40 rows and racing twice on 20 ends at 80 of 100, reading 60 and racing once at 77 (12 tasks, error 3).

**Measured under the engine before it** (line edits, several candidates a round, no right answers read). The numbers do
not carry over; what they rule out does, until a reading on today's engine says otherwise:

1. **A round's own gain is no evidence.** 50 promotions claimed +0.63 θ and read −0.14 ± 0.16 on fresh rows; of 15 more,
   one held up on a held-out bench. Origins asked again moved by about one row in 20, so claims of 2 to 5 rows in 20 came
   from the search. Only the final test reads a lift.
2. **Where the candidates' mean lift is negative and their true spread about 0, no crowning rule yields lift.** The
   lever is then what `l1_generate` writes. This was so on four of six datasets.
3. **The bench's size decides what L4 can see.** On 20 held-out rows a seat's spread was mostly the bench's own noise; on
   100 it fell by more than half ([`../research/benchmarks.md`](../research/benchmarks.md) § Every dataset we measured).
4. **An inner run is read on the lift it ended on**, whatever it adopted on the way: six seats read +7.5, 0, 0, 0, −5
   and +10 points, while their own rounds claimed +7.5 to +17.5.
5. **Ranking optimizer prompts on filed inner decisions saves nothing.** It told a known-worse arm apart as whole inner
   runs do, at about their price and time: a screen before a seat is bought, no replacement for one.

**Leads**, each opened by the event it names:

- **What a round after the first does.** Round 1 is settled: no search yet, one candidate, every element written anew. From
  round 2 on it is a search, and a search gains by trying several at once: the critique and L2, together or one of them,
  choose how many candidates L1 proposes, 1 to 4, and by which strategy each is made: a radical rewrite, an ablation (one
  element taken out, kept out where nothing is lost), or any other that earns its place. Today every candidate of a round
  comes from the same request and the writer chooses the elements by the critique; after three rounds without a gain L2
  says how far the next rounds go, between the two ends, and may ask for more candidates. Which shape is best is open:
  whole runs from one first round, at the same money. *Not scheduled.*
- **How many questions the writer reads.** 200 as shipped; an outer run may move it (`l1_generate.questions_shown`). On
  file, 13 tasks: 40 in place of 200 cost 4.6 points (1.6), 20 cost 10.9 (3.2). *Starts with* L4's first large run.
- **A dataset is its questions and nothing else.** A model, a limit, a start prompt beside them make an origin, and one
  that lacks a part is an origin that is not ready. Today `dataset.yaml` holds both. *Starts when* today's engine is out.
- **A ruler with few answers is read as if it were sure of each question's difficulty** where the warm gate counts rows
  alone; the joint fit shrinks difficulties inward (slope 0.30 at 3 individuals a cell). Root: difficulty by marginal
  likelihood, or a gate that reads its error. *Starts when* a run's verdict turns on a young ruler.
- **A steering reply that bills its whole token cap for a few hundred characters.** Seen four times on `l2_context` with
  `minimax-m3.1-flash`, which no default runs now; the billed tokens were in no field of the reply. *Starts when* one is
  seen on today's model: read that payload by block and send it to a second host.

## L4 closure

What is true of L4 is [`../concepts/l4.md`](../concepts/l4.md)'s; § The order, step 3 says what is bought first. Its one
paid start stops at $2.50 or two rounds, and an arm that costs more than the origin's median loses up to a fifth of its
score. What was measured before today's engine, and still binds the design:

- The panel tells a crippled optimizer prompt from a neutral one (−7.8 points, p 0.016, 12 seats), and no edit meant to
  help has yet separated. An effect under about 6 points is invisible at 12 seats, and an outer round once crowned a
  neutral arm, so a round's best read is no evidence by itself.
- A seat whose origin fails on form alone gives every optimizer the same easy gain, and one the solver cannot climb gives
  none. Both read nothing about an optimizer.

Owed, in order:

1. **Seats by a recorded screen.** On 100 held-out rows: the origin, the best prompt written by hand (what is reachable),
   then one shipped inner run (what is delivered). A seat stays where delivered over reachable is mid-range. Disqualified:
   a search gain that vanishes held out, misses that `answer_format` owns, a thin margin over the best constant answer,
   a seed shared with a seat of a bigger bench. Rows that are too easy on one solver and at the floor on another are
   tried on other solvers and thinking levels before a dataset is added. The panel is task family × solver, and its
   held-out seats are families no round searches.
2. **The start alone, then the known-worse arm, then the first large round** on those seats. Optimizer prompts are
   compared with every arm on every seat on one frozen ruler, not through a race; a comparing campaign may seat them.
   Wall clock binds before dollars: running seats abreast trades money for time and is the operator's ask.
3. **A standing leaderboard of seats** by outer signal per dollar. Each panel is drawn from its top and a seat below it
   is retired. L4 spend rises only once the gain per dollar is known.
4. **Arms that differ more than their own intervals**: candidates further apart are cheaper than more cells.
5. **A cheap reading that predicts the lift**, wanted at a correlation of 0.6 over four or more paired branches. *Starts
   when* the panel tells one helpful arm from another.

*Starts when an outer winner holds up on unused tasks:*

- **Self-adoption**, off by default: the winner's settings become the outer campaign's own overlay and the outer run forks
  onto it; the instrument is never adopted. First: held-out families scored by the adoption gate alone, non-inferiority
  in the worst family, C0 as anchor with rollback by fork, a check that the adopted text leaks no task
  ([`../research/landscape.md`](../research/landscape.md) has SIFT, whose loop this is).
- **The optimizer's own configuration, searched outward from a published start.** A preset is one point in potter's
  configuration space. NPO ([2608.27266](https://arxiv.org/abs/2608.27266)) is the simplest that matches GEPA: one
  lineage, a raw window of the last iterations' traces, every revision kept. First L2 and L3 tune within a run what L1
  sees ([#97](https://github.com/PromptPotter/prompt-potter-optimizer/issues/97): today they pick its panels, not the
  transcripts' window); then L4 learns those values across runs with NPO's start as its origin; then L4 opens structure
  one switch at a time (keep rule, selector, race, minibatch size), each a knob its manifest row lists in
  `optimizer.param_keys`. Structure moves across runs, never within one, and neither the scorer nor a held-out cell is
  ever a lever. Before any paid comparison of curated and raw transcripts: a served reading of how far a candidate
  overlaps the right answers. NPO as a preset is
  [#95](https://github.com/PromptPotter/prompt-potter-optimizer/issues/95).
- **Terms over several seats:** lift against budget as an area, and mean lift less a multiple of its spread. Reported,
  never what an election ranks on; the formula language holds neither (§ Forks left to the operator).

## The bench

Every optimizer, peers included, is a manifest the bench runs, the held-out bench score its headline
([`../architecture.md`](../architecture.md) § Bench and optimizer). The paper's side is
[`../../paper/README.md`](../../paper/README.md); competitor and L4 numbers enter it after step 3. *Starts after* step 2,
since every arm runs the engine that then stands still.

1. **The comparability run** (PAID, priced first): BBEH, one target model, one grader, one bench set, potter, CAPO, LEVI
   and GEPA at an equal number of calls, 3 seeds; paired differences per cell, clustered errors, Holm and BH across the
   matrix (`paper/plans/comparability.yaml`). BBEH needs a definition with a wide enough bench first.
2. **The budget dimension** (PAID, after 1): the same arms at two or three budgets (`paper/plans/budget-dimension.yaml`).
3. **The ablation rows** L1 / L1+L2 / full (PAID, `paper/plans/ablation.yaml`).

**Two questions to settle before them:**

- **A CAPO arm is admitted on its race's bound** (`preflight.py::check_cap_funds_round`), which the race rarely spends,
  so a budget must fund the worst case to start CAPO at all. *Closes when* a finished real CAPO round's cells are read
  against its bound.
- **A declared bench is not the held-out count.** `{bench: 100}` held out 162 rows of an uploaded dataset, and no shipped
  definition does so. Read that definition first, then decide whether `bench` becomes the total; that moves a dataset's
  cut, so it lands with a re-key. *Closes when* a fresh `{bench: 100}` campaign on it holds out 100.

### Members the presets need

*Starts when* a preset is taken up; a preset is then yaml over shared node kinds, and the peers' own packages retire.
Wanted: SkillOpt and EvoSkill ([#95](https://github.com/PromptPotter/prompt-potter-optimizer/issues/95)), OpenEvolve
([#96](https://github.com/PromptPotter/prompt-potter-optimizer/issues/96)), one acceptance gate for all of them
([#94](https://github.com/PromptPotter/prompt-potter-optimizer/issues/94)).

- **Keep-rule and sampler node kinds**, which potter, CAPO, GEPA and LEVI hold apart today.
- **Fitness of several parts:** a formula compiled over a candidate's cells after they are summed, then a roll-up per
  candidate, then a `pareto` selector with an eliminator that reads the front.
- **SIFT's members:** the self-proposer; the parent selector `P(i) ∝ exp(−α·r_BT − β·r_acc − η·log(1+v))`; a pairwise
  judge with regularized Bradley-Terry; the `fixed_gate` eliminator.
- **One PUCT acquisition `Q + c·P·√ΣN/(1+N)`** in place of the greedy pick
  (`application/optimizers/potter/election.py::RoundWinner.decide`) and the UCB rebase: P a predicted lift, filed first
  beside the realized one and steering nothing, Q the measured θ. No learned value model until its held-out error is
  below the lifts chased. Open: θ for unmeasured children; forest against round normalization.

### SIFT reproduction

A `sift` preset: a frozen sampler, `fixed_gate`, no controller, one variant a round. First the judge, the parent selector
and the gate on `justlogic/d234`, closing when `evidence` serves SIFT on prompts with and without potter's race; then the
self-proposer; then code artifacts and Polyglot, only if the first makes it worth it. *Starts when* its members stand.

### TypeQL bench

[`typedb/db-llm-bench`](https://github.com/typedb/db-llm-bench) has a model write TypeQL against the Reactome database and
compares the query's result with a known answer. The `dbllmbench` connector and the `reactome-typeql-42` definition stand.
*Starts when* the operator picks the reported model, after a **maturity gate**: upstream's `verify` reproduces every
reference value through the cells' image; one origin cell banks all three retry readings, its turns, tokens and cost; the
origin's spread on the development model is pinned at neither 0 nor 1; the reading holds under `noise-floor`. **Then:** the
campaign on the search split; all 42 questions at zero, two and four retries by tier, beside their published rows and never
pooled; their `analysis/` scripts run unchanged on our output; the drop-in skill file. Their rows are Claude Sonnet 5 and
DeepSeek V4 Pro: another model is another benchmark. **Offers to upstream:**
`connectors/resources/dbllmbench-repetitions.patch`, a cache block for the stable head, `--tls-disabled` for `load.sh`.
**Parked:** the tool-using agent over TypeDB's MCP server, its own dataset.

## Hosted beta

In this order:

- **The first-run exhibit:** ten films you like in, better recommendations and the prompt out. No private data, a right
  answer (held-out titles, `list_rr`), our own rows (MovieLens cannot ship). The door stands
  (`Settings.EXHIBIT_CAMPAIGN`); the campaign it shows is owed.
- **The anonymous upload** ([#41](https://github.com/PromptPotter/prompt-potter-optimizer/issues/41)): a visitor uploads
  and previews a dataset before sign-in, and nothing paid runs before it. An unauthenticated write door, so
  [`../operations/access-model.md`](../operations/access-model.md) and a security review come first. Its own issuer
  sentinel, asked before the operator arm (`shared/identity.py::IdentityContext.host` reads a missing issuer as the box
  operator) · no capability but upload and preview · one shared quarantine tenant, the upload held under an unguessable
  claim token that sign-in claims · a global daily pool and size and row caps · no trustworthy origin signal means refused.
- **The public site's chat before sign-in**, on that same tenant.
- **The arrangeable workspace:** panels resize, collapse, pop out and dock back; on a phone they stack. Built as
  [`webapp-v2.md`](webapp-v2.md)'s view model, whose own sequence says what is left. *Closes when* an arrangement
  survives a reload on a phone and a desktop.
- **Metrics and billing**, and the panel that compares users. *Starts when* the beta has accounts that would pay.

## Later

Alive, and not next. Each item names the event that starts it.

### The right winner

When a race may stop, and what a crown must show. *Starts when* rounds of several candidates are run again, or a run on
today's engine shows its one race buying answers past the verdict. Each part moves what the loop decides
([`../developer/offline-run.md`](../developer/offline-run.md)).

Measured with several arms a round: PoBB's bar per cell stops wrongly about 3.8 times as often as it states
([`../../paper/notes/stopping-rule-false-stops.md`](../../paper/notes/stopping-rule-false-stops.md)), and an offline run of
equal arms cut 5 of 25 at ε 0.05.

- **The anytime-valid stop as the default.** It stands as a switch (`pobb.stops_on: e_process`), which also locks in a
  clear leader; `p_best` ships. *Closes when* an offline replay elects no pick that its later readings as parent
  contradict, and a simulation of equal arms shows false stops at the stated level.
- **One crown ends the round**, a switch: the race stops at the first arm crowned and its siblings buy nothing more. The
  crown must hold under a read after every answer, so it rides `e_process`, never the posterior a fixed panel is read on.
- **A near-miss keeps its evidence.** The line steps onto an uncrowned leader (`next_parent: not_lost`) and leaves behind
  the answers it won there; they should count in the next round.
- **A tie when the budget ends** is decided by point estimate. Count how often that happens before any rule that buys more.
- **Buy more, or accept the missed winner?** At the cap a real lead can be dropped, since a false crown costs more than a
  missed one. The optimum buys while one more row's price is below its chance of flipping the verdict times what a crown is
  worth, compounded over the rounds built on it. `pick_value`'s `decision_information_gain` prices the flip; a crown's
  worth in rows, read off banked campaigns, is missing. It ships as a switch, off, so the paper runs it as an ablation.
- **The race's floor and its block, apart.** No arm is cut before `elimination_n_min` rows, so a clear loser that loses its
  share in 3 to 5 is paid to 6, and the same number decides when a ruler is warm. *Closes when* the two are read apart on
  cost and wall clock per decided round, on held-out rows.
- **A cheap second look** at a close pair after the round. It waits on pricing a row that was never answered.

### Variation and pools

Every optimizer's features as switchable members ([`../decisions.md`](../decisions.md) § 0007; `domain/pool.py::Pool`).
Never a fifth sealed optimizer, a second overlay beside `optimization.nodes`, a pool written by a file edit, or a credit
model that steers before a reading shows it informative. A **pool** is a named set of one kind of entry (`individual`,
`block`, `shot`) that nodes draw from, as far as its `active` names; a **variation node** turns parents and entries into
arms. Crossover stands, off as shipped. **A block set is a plugin**: mostly private, written by its user or fetched from
anywhere, never required to sit in this repository; a start names the sets it draws on, each a file handed in.

*Starts when* a round of several candidates is wanted again. In order: (1) crossover against rewriting (PAID), matched on
dollars and cells, with a fresh individual as donor to tell recombination from a large mutation; (2) crossover as an L4
lever, the instrument never; (3) a pool fed while a campaign runs, its writers declared, a write a record at a round
boundary, a controlled arm taking none; (4) parent and survivor rules past `tournament`, and the papers' compositions
(EvoPrompt, PhaseEvo, GEPA's merge).

**Earned blocks at check-in:** blocks past campaigns earned are offered there with their lift and their count, and a
chip says where each came from. *Starts when* a paid screen shows that a block carries lift from one campaign to another.

### Survey round

Several starts written by `l1_generate` and measured cheaply against the given origin, the task placed between floor and
ceiling, the descent from the best. **Nothing is built.** It is a round of the run, never a side screen
([`../research/external-constraints.md`](../research/external-constraints.md) § Survey round). One round kind, three ways
in: at run init, proposed by L2 or L3, or an operator's command; off everywhere but `promptpotter-self`, where the dataset
is an axis. It varies starts, never the instrument, and never admits or rejects a held-out seat. A served verdict on the
band (below the floor, collapsed, saturated, flat, in band) gates and never ranks; a share bounds its spend in dollars and
wall clock. *Starts when* L4's screen of seats (§ L4 closure, item 1) is done by hand often enough to be worth building,
the verdict first, then the round at run init, and its ablation (PAID) last.

### Probe rounds

A round that spends its budget on one narrow question: a failure cluster no edit acted on, more candidates for that round
alone, rows chosen for the hypothesis. It is built with the loop's row choice, and an offline replay answers three things:
whether L2 asks for it or the loop imposes it; whether the widening ends with the round (what L2 sets persists today); and
which rows are relevant. *Starts when* runs on today's engine stall on a cluster their critique keeps naming.

### Retune

What the backbone ([`backbone-v2.md`](backbone-v2.md)) is shaped for. *Starts when* `take` stands and a connector can
write back.

- A new model's release re-tunes each connected pipeline and skill under one group hold, origins first. The result is a
  dated ledger of deltas per target and of the change in each step.
- *Adopt all* or *Adopt selected* writes back through a connector's declared `publish`, and "selected" is measured as its
  own arm first. Export is the fallback.
- A ledger row is one question, *accept this change?* The verdict in plain words; then before and after with the interval,
  the held-out cases it fixed and broke, and the one-line change; on demand the diff, the cases and every version tried.
  Beside it the service's own usage, read through the connector and never an input to the search: it turns a delta per
  call into a month at that volume.
- The engine ships only `retune`; a model catalogue the host edits supplies new models' capabilities and prices.

### Money and local models

- **Every bill reconciled with the provider's** ([`../architecture.md`](../architecture.md) § Honest traces): each is matched
  against the provider's own record of the call (OpenRouter's cost per generation), and a mismatch is pinned as a caution
  where the spend shows. A send cut in flight that the provider may still bill gets its real bill afterwards, never a guess.
  *Starts when* the hosted beta bills anyone. *Closes when* a run whose bills disagree pins a caution.
- **A run that keeps its rows on the machine** needs backends served by local models, the check-in's call included. *Starts
  when* a hosting package is chosen.

### Host assistant

The account's one conversation, the check-in its first job, one surface for every host ([`../decisions.md`](../decisions.md)
§ 0012). The origin gate stays the contract, and the assistant acts as the user through
`application/host_surface.py::HOST_TOOLS`. *Starts when* `take` stands, whose question is this conversation's.

**Who fills a decision is configuration, one mechanism for all of them.** Today three answer it apart: the `checkin` node's
one call, `optimization.arm_gate` (a round held for `submit-arms`), and this assistant, planned. They become one:

- **A seat is an llm node whose answer is its output schema**: `checkin`, `l1_generate`, `l1_critique`, `l2_context`,
  `l3_plan`, and at L4 the outer run's own. One switch per node, `seat`, says who sits there:
  - `model` (the default): one call, its reply parsed by the schema;
  - `agent`: the node's model in a tool loop over `HOST_TOOLS`, under the seat's spend bound, ending in the same schema;
  - `host`: the run or the draft holds, and whoever holds the session answers in the same schema: the webapp's chat, the
    CLI or an MCP client (`application/host_surface.py::HostHold`). Its spend is the host's and filed unknown, never 0;
  - `review`: the model drafts, and the host keeps, edits or adds.
- **`arm_gate` goes**: `author` is `l1_generate`'s `seat: host`, `review` its `seat: review`, and `submit-arms` becomes the one
  answer command. Which other seats walk stays the manifest's reads and writes.
- **The check-in is the first seat**: a draft's open gaps are its hold and an `EditDraftPatch` its answer, so the built-in
  call, the webapp's chat and Claude Code over MCP reach the same draft by one door.
- **The agent's tools are `HOST_TOOLS`, nothing beside them**, so the chat answers whatever MCP answers. The first new one
  fetches a dataset given by a link or a reference: a hub reference has a fetcher
  (`infrastructure/dataset_hub.py::from_hub`, behind the `benchmarks` extra), a URL has none, and there is never a second
  ingest. A fetch on the hosted instance is outbound from the box: https only, the resolved address checked on every
  redirect against private and loopback ranges, a size cap, the content read as data.
- **The chat embraces the loop**: it is the host of every seat set to `host` or `review`, L4's outer arms among them.

In order: (1) the switch and one pair of hold and answer, the arms gate its first instance; (2) the check-in on that hold;
(3) the `agent` occupant; (4) the webapp's chat as host: the composer on every screen, a loop on the server under the
session's identity, each tool call one step on the account's ledger, a write fired only by the user's click. **Closes
when** a new account's CSV starts its campaign from the webapp's chat, the same steps from Claude Code reach the same
draft, and an authored round runs from both. **Open (operator):** the `agent` loop in-house over our own model call
(proposed: fewest dependencies, one billing path) or an agent SDK, and its model; which writes skip the click (proposed:
none at first). Decided: where threads persist comes first, and a conversation is kept through a reset.

### Origin-resolution check-in

- **During a run** the check-in's node proposes a pause, a new limit or a fork's draft. *Starts with* the host assistant.
- **The whole setup proposed from the operator's text**, priced against the served menu and
  `application/jobs/launcher/admission.py::account_wallet`, the host's bound outranking their words. *Starts with* it too.
- **Several target columns.** A check-in picks one; an answer of several fields is one JSON column today. Picking several
  plain columns builds the answer per field, each scored by a matcher of its own, and the Scoring step shows each part
  with its accuracy at the origin. The parts weigh equally until a run shows a dial is needed. *Starts after* the release.
- **Shortcut buttons for prompt ablation and A/B tests**
  ([#128](https://github.com/PromptPotter/prompt-potter-optimizer/issues/128)): no code before the operator's word.

### Embedding (M15)

PromptPotter is the optimizer a program calls instead of holding one. **A program, model kind or framework arrives as a
declaration, a program answering its own cells, or an entry-point plugin; none adds core code naming one**
([`../research/external-constraints.md`](../research/external-constraints.md) § M15). **The headline setup is Langflow** for
someone who has never opened a shell: PromptPotter tunes a flow through its per-run tweaks
(`LANGFLOW_TWEAKS_POLICY=declared`), one starter in `examples/` with an agent skill walking the user's assistant through
it. *Closes when* such a person finishes a campaign on their flow.

- **R1, the machine principal:** an account mints tokens a program acts with. Owed: a federated mint (OAuth client
  credentials, MCP's OAuth or a device code). *Closes when* a CI job starts a comparison with no cookie.
- **R2, pulled cells:** `domain/connector.py::ConnectorExecution` gains `pulled`; a program leases an admitted cell and
  answers on R1's credential, so the box dials nothing a tenant names
  ([`../operations/access-model.md`](../operations/access-model.md) § loop ↔ everything). Open: whether `in_process` is
  `pulled` over a local transport.
- *Start after R2, in this order:* **R3** one versioned wire · **R4** providers the host declares
  (`infrastructure/llm/registry.py::_OPENAI_COMPAT_SPECS`), and on it the Future AGI gateway
  ([#92](https://github.com/PromptPotter/prompt-potter-optimizer/issues/92)) · **R5** typed parameter domains · **R6** outputs
  by reference, judged where the output is · **R7** one priced count · **R8** a rehearsed surge, ending on a refusal the box
  serves · **R9** one OCI image · **R10** the box without its operator ([`../decisions.md`](../decisions.md) § 0004) ·
  **R11** scale-out by tenant, never a shared database · **R12** a conformance kit · **R13** every request for an ecosystem
  routed to one of five answers, a framework only as a standard · **R14** CODEOWNERS by layer.
- **A DSPy run in the browser app** ([#93](https://github.com/PromptPotter/prompt-potter-optimizer/issues/93)). *Starts
  when* someone who compiles with DSPy asks to watch it.

### Connectors

- **A breaker on repeated injected markup.** The renderer types and the added-tag refusal stand; raw paths and environment
  names are never a rule, since honest skill bodies name them. *Starts when* a run has filed an `injected_markup` refusal.
- **The connector as a unit:** the operator picks a connector, not a backend URL. Owed: `Connector`
  (`connectors/protocol.py`) served by `GET /connectors` as a generated type, the webapp drawing every connector from it
  alone; the chat leads with connector ⊃ pipeline ⊃ node; a mode is a node's setting with declared options, never a search
  axis. *Starts with* the first connector someone outside this repository brings.
- **TermNorm's version**, read at the probe. *Starts when* it serves `/version` (§ The old ways).

### Agent-tool parity

The MCP server starts, supervises and reads runs on the account's token, over stdio and HTTP. Owed: the first outside
caller, HuggingChat (a name and a URL, no headers); `run` returns an id at once and a status tool reads it; the tool set
scopes along [`../decisions.md`](../decisions.md) § 0005's capabilities. *Starts when* the HTTP door is proven on the
hosted instance ([`code-debt-cleanup.md`](code-debt-cleanup.md) § Elsewhere).

### What PromptPotter emits

**We write a file and provide a reader; we never load, host, route or hot-swap**
([`../developer/stable-api.md`](../developer/stable-api.md) § 5c). *Starts when* `take` stands, which settles what is handed
over: `to_dspy` on the `[dspy]` extra; Langfuse write-back to Prompt Management; a DSPy listing PR; MLflow's registry.

### MLflow interop

MLflow is the operator's server, never our dependency beyond the client. A run's traces and grades reach it as a projection
of the ledger ([`../operations/observability.md`](../operations/observability.md) § Langfuse and MLflow); each step below
writes back or reads in, which that projection never does. *Starts with* step 1, against a real `mlflow server`:

1. that projection against a real MLflow and a real Langfuse;
2. the winning model in `register_prompt`'s `model_config`
   ([#90](https://github.com/PromptPotter/prompt-potter-optimizer/issues/90));
3. a campaign that starts from a registry prompt, fetched once at the start and pinned there
   (`domain/records/lineage.py::CycleStart`), whose winner registers as version N+1 of that prompt. Open: whether a
   restored origin carries its node's `shots`;
4. a `promptpotter.delivery` tag saying how the connector delivers the text;
5. PromptPotter as an `mlflow.genai.optimize_prompts` optimizer, an extra beside `presentation/teleprompter.py`;
6. MLflow's meta-prompt optimizer on the bench, low priority;
7. a push and pull store, only for a host that cannot mount.

### Judged and turn-structured scoring

What is live is [`../operations/datasets.md`](../operations/datasets.md) § The step schema's. *Starts when* a dataset with
several graded steps is optimized: difficulty per step under a testlet model, each step's term banked under its own key,
and a declared step as a node, so `campaign_config.exclude_nodes` selects steps.

**The induced judge** ([#101](https://github.com/PromptPotter/prompt-potter-optimizer/issues/101),
[`induced-judge.md`](induced-judge.md)): a judge induced from a labelled dataset grades a generation campaign that holds
no truth. *Starts when* the operator takes the idea up; it closes on that spec's "Done when".

### Evolving agent harnesses

The artifact becomes a skilled agent's harness through `connectors/harbor.py`, each skill measured separately. *Starts when*
a first Harbor dataset ships. Owed: the no-skill arm, a root of its own in a comparison; skill routing before the library
grows. Then, each on the one before:

- **A deep-agents node** beside `llm_only`: a planning and tool loop in process through `InProcessRun` (the seam
  `connectors/dbllmbench.py` uses), every send through the one sender and book, its prompt fields optimizable; its
  dependency is asked before any install. *Closes when* a definition naming it runs in the offline world.
- **The proposer that reads a folder** ([#98](https://github.com/PromptPotter/prompt-potter-optimizer/issues/98)).
- **Code artifacts** ([#99](https://github.com/PromptPotter/prompt-potter-optimizer/issues/99)).

### Small open items

- **A setup lives on the server:** its roots, limits and a steered fork do; its conversation does not yet. *Starts with*
  the host assistant.
- **A cheaper gate and suite.** *Starts when* the gate's wall clock holds up a landing.
- **Schema axes** on `justlogic/d234` through `evidence --grid`, promoted on a held-out lift. *Starts after* step 2.
- **How soon a run separates:** a round that separates within five, on a plain prompt and on TermNorm, with one
  `l1_generate` prompt. *Starts after* step 2.
- **A mask over samples in the lineage**, beyond [`../operations/mask-projection.md`](../operations/mask-projection.md): one
  that changes which samples a round buys needs an order of measurement that can be replayed into the fork; until then it
  previews and stops. *Starts when* someone wants to fork on one.
- **A prompt field's order** is its node's declaration today. Proposed: the check-in carries one per prompt node
  (`DraftFile.origin_prompts`) and a fork inherits it. *Starts when* a user's prompt needs another order.
- **A row's own weight in the score.** *Starts when* a dataset states rows of unequal worth.
- **Run card:** in the chat's walk over the samples, the round that changed each key ("changed in C7.3"). *Starts with*
  the arrangeable workspace.
- **Stage page:** `/stage/`, linked in Preferences, shows the followed run's name and three figures in large type; meant as
  the demo view, and unfinished. *Starts with* the first-run exhibit.
- **Lineage strip at hundreds of rounds:** the paired dendrogram draws a dot per point, so 300 rounds pile into one bar
  under the axis. *Starts when* a run gets there; *closes when* its strip reads on a phone.
- **Program-aided answers.** A node runs the program the model writes, once, sandboxed, with a time limit, and its printed
  value is the answer. Without it the 8B does 7-digit arithmetic in its head: `gsm-hard-8b` stayed at 32% on 100 held-out
  rows through three rounds and two arms written by hand, and the paper's own grader moves 34.0% to 34.8%, so the grader is not the gap. The sandbox is a
  standard, never a new product: a confined container as Harbor runs (no network, no capabilities, non-root, the paying
  key kept on the host). *Starts with* the first dataset that needs computing; *closes when* `gsm-hard-8b` runs under it
  and its origin is read on the same 100 rows.
- **A sealed set** beside the training and the test set. *Starts when* a dataset's test set has been read by so many
  campaigns that choosing between them has worn it out. Until then today's two are enough, since each round already reads
  questions its prompts were not written on.
