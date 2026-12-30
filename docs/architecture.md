# PromptPotter Architecture

§0 is a contract: code that disagrees with it is fixed, and a request that fits no §0 bucket is a
flag. When §0 changes, the layers' `CLAUDE.md` files change in the same PR.

---

## §0 — PromptPotter on one page

### Purpose

Evolve a target prompt + pipeline params toward a fitness goal by running an optimizer — ours or
a peer's — against a scoring dataset, under one harness that measures every optimizer the same way.

#### Honest traces — the open-world assumption

Every number PromptPotter shows, bills or decides on is exactly what was measured or billed. A trace
holds what was observed; the unobserved is UNKNOWN, never closed with a zero, a default or a
worst-case bound. A deviation from a source of record is cautioned where it shows and detected
automatically, never left to review. A narrower rule this one covers is deleted, not added.

#### Pipeline-agnostic

A backend is optimizable by publishing a `pipeline.yaml` of its tunables, so a new backend is a new
file and no PromptPotter code ([`developer/node-standard.md`](developer/node-standard.md)). A node
PromptPotter runs itself is generic; an application's own step stays in its backend.

#### Two-layer searchpoints + self-optimization

`JobSearchPoint` is the frozen target spec being measured; `OptSearchPoint` is the **individual**
every optimizer proposes, selects and derives from. Lineage is a DAG; a node appends a variation and
rewrites none. `task_context` is the campaign's, on no individual. **An optimizer's working state is
not in the individual**: it rides the round as `optimizer_state`. Every optimizer runs on a
`pipeline.yaml` of a backend's shape, so accumulated individuals are the dataset for **optimizing
the optimizer** (L4).

**L4 exists so that every run gains more**: it scores the held-out lift an inner run ended on
([`concepts/l4.md`](concepts/l4.md) § The measurand). **A model is judged by what it does for the optimization**: an answering model by the information its answers buy per cent, an
optimizer's model by how fast and how cheaply it climbs, neither by its percent right. In L4 the solver's
model, effort, token cap and temperature are the instrument, never what the inner search moves.

#### The bench runs optimizers; it is not one

It runs the loop, measures, archives, meters spend, persists and serves the control plane; **every
optimizer it runs is a manifest**, ours (`potter`) beside CAPO, LEVI or GEPA. The bench decides
nothing an optimizer owns and never imports one.

### Bench and optimizer

#### Every optimizer is a manifest

A campaign names one optimizer and adjusts it with a `nodes.{name}.config` overlay. **An optimizer's
knobs are its nodes' `config`** — declared, visible, hashed into identity; the campaign's config
holds only what the bench owns. Implementations register in the one entry-point registry, so a third
party ships an optimizer with no edit here. **The bench walks `default` once per round, and
`initial_population` in a round entered with no population; every other pipeline is the
optimizer's own.**

**One loop, and everything else is a switch on it**: a method worth comparing is a value of a switch; a
defect is fixed, with no switch beside it ([`decisions.md`](decisions.md) § 0007).

#### A round is a neutral envelope

PROPOSE, MEASURE, SELECT, ADAPT (`domain/round.py::Round`). **The headline is derived,
never an input**, and **no envelope field names a layer, a critique or an elimination rule** — those
are one optimizer's state, landing on the ledger stamped with it.

#### The bench score is not an optimizer's selection

**No optimizer node sees the bench set, and the bench grades the pick the optimizer DECLARED**
with one evaluator — never one made by comparing rounds read on different rows:
[`concepts/scoring-and-memory.md`](concepts/scoring-and-memory.md) § The bench headline.

#### A winner is elected on the same samples

An optimizer promotes a candidate on whatever rows or test it likes; before the candidate wins it passes
the optimizer's gates. Potter ships one, **the fair test**: head to head with the adopted pick, on the
samples both answered, it gains more than it loses, or it is as right and takes less of what the run's goal
names (`round_ending.py::chosen`); `paired_election.config.crown` may ask more. Rates read on
different samples elect nobody, and an arm its race cut never leads. More gates may follow
([#94](https://github.com/PromptPotter/prompt-potter-optimizer/issues/94)); none replaces this one. That
the average edit loses, and that a winner loses some samples, is the price of searching, not a fault.

**Whether an edit does what it was meant to is a second question, asked after the election**
(`runner/measure.py::measure_targets`): each arm no cut kept from leading answers two of the rows its
edit was written for (`TARGETS_ASKED`), beside those the draw held. Its parent missed those rows, so
they flatter every edit: no race, election, level or stop reads the answers; the layers that judge the
edits do. A round no other follows by its cap or its step asks none (`runner/round.py::rounds_end`): the
round a raised cap opens asks them first.

#### Three identities — what was measured, what ran, what graded it

None folds into another.

- **Measurement** — the node chain's config key plus the row's sample key. No optimizer or dataset
  name enters it, so an arm two optimizers propose replays free.
- **Treatment** — which optimizer ran; a resume diverges on the call digests each round stamps,
  never on a config edit.
- **Bench set** — what graded the headline. Two headlines are one quantity only where it agrees; a
  head-to-head reads every arm under ONE evaluator.

#### The controlled comparison — one declaration every mechanism reads

A root started beside others, or into their campaign, to compare (`RunDeclaration.purpose` is `Compare`)
is **controlled**; every mechanism reading past the declaration asks that predicate alone
([`decisions.md`](decisions.md) § 0009). The campaign pins one bench set; under it search is the
prompt's own fields, memory is the root's own line on a frozen ruler (the cache still replays), and
one served guard labels each pair: what graded two roots apart leaves no verdict, what only searched
them apart (a budget, a steer, an act) serves it as not controlled. **A comparison is one campaign with
several origins**, of prompts, settings or optimizers, never a second mechanism.

### Central loop

One round is the manifest's `default` pipeline, scored through the **sole scoring gateway**
(`application/scoring/search_point_scorer.py`): [`concepts/the-loop.md`](concepts/the-loop.md).

#### Four single-place-to-extend mechanisms

**Scoring** through the scoring gateway, **persistence** through `CycleEventLog.append`,
**prompt-fill** through potter's `PANELS`, **an optimizer node's implementation** through the one
entry-point registry.

#### Origin, parent, and check-in

**Origin is C0** and the **parent at offset 0**; never "baseline":
[`concepts/the-loop.md`](concepts/the-loop.md) § Origin and check-in. It differs from a candidate in its
values, its acts (check-in writes it, a gate admits it) and its name, never in type, path or page.

#### Off on purpose

Neither dead code nor a gap: each waits for the evidence named, and is neither removed nor switched on
before it.

- **Crossover and recombination** (`mating.offspring`, `l1_generate.recombine`, both 0), until a paid
  comparison shows what mixing two parents adds: [`specs/roadmap.md`](specs/roadmap.md) § Variation and pools.
- **Probe rounds**, a round spent on one narrow question: no reply asks for one yet
  ([`specs/roadmap.md`](specs/roadmap.md) § Probe rounds).
- **Asking for more of the parent's misses late in a climb.** The hardest samples are what is left to win
  near the end, but a paid test gained nothing by showing the critique more of them (2026-12-25).

### Escalation — potter's controller

Potter's, not the bench's: [`concepts/the-loop.md`](concepts/the-loop.md) § Escalation. The loop is
always generate, score and critique, under L2 and L3. A layer that earns little is under-designed, not
dead, and none leaves without the operator's word.

**L2's purpose is to recognize when the generated edits aren't diverse or tailored enough, and then to
act** (operator, 2026-12-27). Diverse: they test different mechanisms, not one mechanism reworded.
Tailored: each acts on a failure its parent has. A round whose edits all aim at one failure calls it at
once, no stall awaited. What failed is the critique's to say, and the wording of an edit L1's.

### Errors heal upward, tolerantly

One failed measurement is innocent; repeats on one candidate are its fault; failure on every arm is an
outage that halts (`StopReason.BACKEND_UNREACHABLE`).
`application/scoring/classification.py::DegradationCheck` stops any optimizer's arm **`broken`** past
`optimization.degradation_threshold` (0 disables) or on one fatal-classified sighting; only the eliminator says **`eliminated`** (`domain/arms.py::Cut.kind`).
**No retry of a (sample, candidate) pair**: a transport resend and the origin's one re-score after a
transient abort are not second verdicts. An L1 validation failure reaches L1's own next call, not L2.

### Dispatch hub

**The wiring is configuration over a small library of panels** (operator, 2026-12-28): what each call reads is
a set its row names, which a campaign sets, L4 evolves and L2 steers. **New prompt information is one new panel.** **Everything that reaches a model is
bounded where it is PRODUCED**; a composition site selects whole items, never cuts one —
[`concepts/dispatch-hub.md`](concepts/dispatch-hub.md) § Every item that reaches an LLM carries an upper limit.

### Five entities (outermost → innermost)

- **Workspace** — the tenant's datastore at `projects/{tenant}/`.
- **Dataset** — **its identity is its content, its name a label**.
- **Campaign** — one declared effort (dataset, origin, optimizer manifest) and its cycle tree; its
  declaration is the `RunDeclaration`, written by every door through one `declare`.
- **Cycle** — one node of that tree (root | fork). A check-in is a draft, never a cycle. On
  disk: [`operations/persistence-and-state.md`](operations/persistence-and-state.md).
- **Campaign by name** — the roots filed under one `campaign_name`
  (`domain/command_events.py::CampaignRootRecord`), never the name of a `campaign_id`; each a campaign directory with its own declaration, fence and draw, called there by a name of its own
  that no label moves: joining and leaving file a line and move no file.

#### Two resolution seams

The **dataset-file** seam (`resolve_dataset`) answers *which bytes on disk*; the
**effective-config** seam (`application/pipeline_resolve.py`) answers *which values a campaign
runs*. **The effective-config seam consumes the dataset-file seam, never the reverse**, so
`nodes.*.config` is the seed a campaign starts from, never the answer for a running one.

#### A campaign has one root cycle — there is no Session tier

**A fork never switches the optimizer manifest**: another optimizer is another root. Measurement
scopes to dataset or workspace; configuration resolves per campaign —
[`../promptpotter/infrastructure/store/CLAUDE.md`](../promptpotter/infrastructure/store/CLAUDE.md)
§ The archive is not scoped by campaign.

**Campaigns are trees, and trees are joined, split and copied after the fact.** An edit the tree cannot
express means its shape is wrong; it is never a verb beside it.

### State + persistence — the five I/O kinds

Five I/O kinds, each with its own ingress. **Adding one amends §0 first.**

#### Persistence

Sole writer: the per-cycle `CycleEventLog.append` (a cycle-less command writes the workspace
ledger, same discipline) — [`../promptpotter/infrastructure/CLAUDE.md`](../promptpotter/infrastructure/CLAUDE.md)
§ Persistence — one ingress, two projections.

#### Display

Read-only projections fed by their ledger. **Run state is derived, never a freshness guess.**
**Pause is the single operator interrupt** and leaves a cycle resumable; "done" is a human mark.

#### Control-local

Ctrl+C at the producing process — an INPUT, never a transport: it
dispatches the command every other door sends.

#### Control-remote

Every command, from HTTP or a terminal verb, is a `CommandRecord` on the account's command log,
filed by the sole `CommandDispatcher` ([`decisions.md`](decisions.md) § 0001). **A served GET is
not a sixth kind**: it mutates nothing and resolves in `application/`.

#### Identity

OIDC verification at the API trust boundary; tokens never pass it, and privileged identity or
deployment mutations ride an outbound operator-admin channel, never a Control-remote command —
[`decisions.md`](decisions.md) § 0002 and § 0004.

#### App visits — Persistence the app writes about its own perimeter

Not a sixth kind: who reached the app from outside without a session lands in-process, outside every
tenant, reaching no ledger and nothing the loop reads —
[`operations/access-model.md`](operations/access-model.md) § The perimeter. The website's records are
the site's own service, not the engine's.

### Everything material lives on disk, in human-readable form

The project file tree IS the operator's interface; nothing material is stdout-only or in-memory.
Read surfaces split by cadence (live, settled, internal `.runtime/`): repoint a consumer reading the
wrong cadence, never retire the other surface —
[`operations/persistence-and-state.md`](operations/persistence-and-state.md) § Layout.

### Tracing

The ledger is the trace, so every optimizer is traced and no member opens a span. **Fan-out only —
the optimizer never reads it.** A viewer (Langfuse, MLflow) is a projection on the ledger's roster:
[`operations/observability.md`](operations/observability.md) § Langfuse and MLflow.

### Measurement archive (the actual database)

**The archive is the database; the ledger is the event log over it — neither replaces the other.**
Rows are facts, never grades, keyed by no optimizer, position or dataset name:
[`concepts/scoring-and-memory.md`](concepts/scoring-and-memory.md) § The archive.

### Layering and entry points

Hexagonal, failing loud at import ([`../promptpotter/application/CLAUDE.md`](../promptpotter/application/CLAUDE.md)
§ Layer rule); the entry points share one orchestration layer. No concept-first re-hierarchy into
vertical packages: a multi-directory fix is the footprint of changing the state spine. The core
install is the engine, every surface an extra ([`decisions.md`](decisions.md) § 0006). Every entry
point that starts a loop admits through one seam; a full box queues
([`operations/access-model.md`](operations/access-model.md) § What bounds resource use).

**The `###` headings above, Purpose aside, are the buckets** — a PR maps onto one by name.
Anything that fits none is drift (delete) or a missing bucket (amend §0 first, then the code).

---

## §0.5 — Load-bearing surface

Surface whose work is invisible to a sweep that counts readers. A PR touching one states its case.

- **PoBB** — potter's `eliminator`; **`DegradationCheck`** — the bench's per-candidate failure
  halt, for every optimizer.
- **Connectors** (`promptpotter/connectors/`) — the only place backend identity is named.
- **`infrastructure/producer_lock.py` and `jobs/interlock.py`** — the OS locks are the only box
  facts that outlive a process; a heartbeat has a window where the answer is wrong.
- **An optimizer's behaviour key** — L4 identity is a built-in's fingerprint on the offline world
  (generated `behaviour_keys`, re-derived by the gate), never the world's version: what the world ran
  is keyed by its behaviour, what it never ran by its source, a def's docstring left out (a scope's imports by the
  set of names they bind, never their module paths or order), so a rename on a run line or of a module re-keys no
  cell. **Blind spot:** an engine definition only un-run code reads is keyed by its name alone. The whole-tree hash is
  recorded beside it, never keyed on.
- **The core/extra split** — moving a package into core charges every embedder.
- **Resume and fork-on-divergence** (`DecisionRecord`, `DecisionInputs`).
- **No campaign fact on a side file** — a campaign's result is a fold of its line's ledgers. <!-- probe: git grep -cE "result\.json" -- promptpotter/infrastructure/store/layout.py == 0 -->
- **The round order** (`race.py::Test.decide`): which rows an arm answers next, by information
  ([`methods/verdict-resolution.md`](methods/verdict-resolution.md) § The round order).
- **`Round.proposed` means "proposed in THIS round"** — a retained individual read off every
  cell would be counted k+1 times.
- **One tenant δ ruler, one clock** — every θ is read on it, less the parent line's rows. Its case:
  a sweep finds two readers, PoBB's race and L4's `level_series` (a record of its own beside each close), and no θ on a
  round's statement, since the round is won on paired verdicts. Yet those two readers are the
  instrument. PoBB cuts an arm across subsets its rivals never shared, so only a fixed δ makes
  "a better arm" one claim on that field. L4 compares levels across rounds, forks and inner
  campaigns, and two scales would let UCB sum across them. Delete the ruler and both go blind.
- **The discoverability injections**, **the `new` verb + `/potter-run` onboarding**, and
  **check-in's one `task_context` decomposition**.
- **Per-dataset configs are the source of truth** — a default goes in the dataset's file, never code.
- **`Evaluator` and its registry** — the only sanctioned "eval" vocabulary; a grader, an LLM's included, is one of
  its parts, so an answer is filed once and graded by whoever reads it.

**Fitness is never one number — ask "under which formula?"** Formula-relative (the **active**
formula; a **mask** picked by a **lens**; a **replay**) and mode-relative (`measured` vs `all`);
the model is [`methods/verdict-resolution.md`](methods/verdict-resolution.md)'s, masks
[`operations/mask-projection.md`](operations/mask-projection.md)'s.

- **One writer, one resolver** — an arm that read no cell has `None`; `order_floor` alone turns
  absence into a number inside an ordering; `Round.ranked` **is not a selection** — the
  `selector` node is.
- **Every score is served, never recomputed in the consumer**, and an `evaluator:<part>=F` lens grades
  the way a fresh run under `F` would.
- **A cycle's "best" has two bases** — the optimizer's declared pick and the bench headline — and
  which pick that is, against the origin, is ONE `RunStanding`.

**A budget is never one value — ask "at which position?"** One `Budget` stands at four: asked,
admitted, standing, spent (a fold of spend facts, never a record) — [`decisions.md`](decisions.md) § 0003.

- **Only the run's spend book halts a run**; a call out, or billed with no price or no token
  count, binds at the most it may cost, never counted spent, its run's end or kill included; a
  send refused before it left, or answered with an error that bills nothing, costs nothing.
- **An L4 inner cycle spends under its root's book** and charges its owner's account.
