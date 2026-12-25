# Roadmap

Forward work in execution order, each item with the check that closes it. Why a boundary sits where
it does is [`../decisions.md`](../decisions.md)'s; debt is [`code-debt-cleanup.md`](code-debt-cleanup.md)'s.
Any new endpoint is multi-tenant by default.

## Sequence

### The backbone overhaul

Direction: [`backbone-v2.md`](backbone-v2.md); what is left of it is ordered below. The capability the backbone is shaped for is **retune** (N13):
   - a new model's release re-tunes each connected pipeline and skill under one group hold, origins
     first;
   - the result is a dated ledger of per-target deltas and per-step changes;
   - Adopt all or Adopt selected writes back through a connector's declared `publish`, and "selected"
     is measured as its own arm first;
   - export is the fallback;
   - a ledger row is read as one question, *accept this change?* (operator, 2026-11-29):
     - **the verdict:** plain words first;
     - **the decision view:** before and after with the interval, the held-out cases it fixed and
       broke, and the one-line change;
     - **on demand:** the diff, the cases, and every version the search tried;
     - **beside it, the service's own usage facts:** runs per period, read through the connector. They
       are no optimization input; they turn per-call deltas into the month at that volume, so the
       reviewer can judge whether an update is worth adopting;
   - the engine ships only `retune`, and a host-edited model catalogue supplies new models' capabilities
     and prices.

**Block picker:** the pool pick already rides the draft. What is left: earned blocks offered at
check-in, their lift and n kept, the origin field's snippet ids served, the provenance chip.

### Forks left to the operator

**Forks that block a debt root** (each names the root of [`code-debt-cleanup.md`](code-debt-cleanup.md) it blocks; a
blocked root is asked before any free chain is picked):

- **R03 — where a launch past its account's own limit waits (DONE, ded477040; DECIDED 2026-12-17: it queues):** behind the
  account's own runs, and starts by itself when both the account and the machine have a free slot. The host's
  limit is the machine's capacity, read live.
- **R04, then R01 and R06 — `LaunchRequest` and `Launched` go (DECIDED 2026-12-11: yes):** the mint runs in the job's process, which moves a
  REST mint's refusal to the job's ended line (no ledger row of its own; R04's first row states it).
- **The fork-mint landing's wipe (DECIDED 2026-12-11), superseded 2026-12-23**: no data is ever migrated, so no fork
  translates; run data that no longer loads goes with `land-data --reset`
  ([`../decisions.md`](../decisions.md) § 0011).
- **R08 — notices as box lines (DECIDED 2026-12-11: no):** the chain's verdict was that it deletes no caller state; if no, R08 is its two rows.
- **R01 — a last launch's refusal never withholds the offer (DECIDED 2026-12-12)**: `RunAdmission.refused_with` is
  history, cleared by the next claim; what bars a launch is its handler's def run dry, served as the admission's
  `refusal`; the CLI and the webapp word it `Last launch refused:` beside `next: resume`, and where the offer's own
  `refusal` says the same, the admission serves it as that alone (`RunAdmission.of`).
- **R15 — a run's budget is read live, where it was laid per round boundary (DECIDED 2026-12-11: a raise binds at
  once)** (launch-lines, 12-10): `Session.run_budget` reads the job's standing budget each time it is asked. Before,
  the runner laid it once at each round boundary, so a budget raised mid-round now binds inside that round. No leg
  moved. **Re-test:** `tests/journeys/test_served_leg.py::test_a_limit_moved_mid_run_binds_the_running_book_and_the_loop`:
  the next round's entry reads the round cap, the next send the money caps.
- **R16β — a hold is what the node's declared caps can spend (DECIDED 2026-12-16: all as recommended)** (r16,
  12-15): R16 splits; R16α, a money sum is never rounded, landed with r16. **D1:** holds stay worst-case, and a send
  blocked only by others' holds waits. **D2:** an agent episode's context limit is declared in its node config,
  enforced by its adapter, and its hold is sized on it. **D3:** an L4 outer row carries as
  `step_tokens` what its inner run read, wrote and incurred, replays included; older banked rows keep the bill they
  were filed with. **D5:** a replay of unknown price under a Compare campaign's cap
  meters at the most its node's caps allow, served unpriced. **D6:** a banked reply records its sends that closed
  unread, and the reuse cache's older entries are cleared at that landing (the operator's word). **D6 for a cell row
  (DECIDED 12-16, as recommended):** a dropped cell POST is resent (h16c), so a resent cell's cost reads unknown as a
  reply's does. Judged by holdouts h16b (`scn/r16b`), h16c and h16d.
  **D1 and D2 DONE** (r16b with r16b2, 12-16): a send held out only by others' holds waits for its book's next
  write (a cell's first send with its scoring phase, in the phase's order), and the planner reads every level the
  door refuses on; a Harbor node declares `context_limit` and its episode is held at it. **D3:** its key half landed (r16e
  link A, 12-16: the landing key hashes the report an outer cell is held to); no older row's steps are rebuilt, since
  no data is migrated (§ 0011, 12-23). **D5
  and D6 DONE** (r16c, 12-17): an unread replay meters at `(unread_sends+1)×` its node's or request's bound, or is
  refused `no_rate`; a banked reply and a cell row count their sends that closed unread; older rows read unknown,
  but L4 outer rows, which make no request of their own, read `0`. Standing, by design: on `capo/dropped-replayed` the
  sending campaign closes its dropped send as a `release` at no cost, while a campaign replaying that cell meters it
  `unread` at its bound ($0.038568, twice the node figure).
- **R21 — an authored arm reaches `l1_generate.answer_format` (DONE; DECIDED 2026-12-11: the operator seat may write
  the output contract's prose)** (authored trec round 1, 12-10): an L4 outer's levers are the inner node's own
  `prompt_fields` less `optimizer_template.py::INJECTED_FIELD`, so `bench/children.py::carried_writes` admits the
  operator's write to the held field and the inner `l1_generate` sends it; the proposer is still refused it
  (`bundle.py::L1_HELD_PROMPT_FIELDS`). Existing L4 outer campaigns re-measure their origin. **Re-test:** the offline
  leg `potter/l4-authored`, `authored_arm_measured_inner`.
- **R24 — served fields the browser never reads (DECIDED 2026-12-11: show the acted-on ones, drop the rest)**
  (narrowed by x18-unread, 12-03; r24, 12-15): `p_served` counts only the schemas a client is served
  (`complexity_ledger.py::_served`, never a request body), less what the config map reads by path. Shown since r24:
  θ and its ruler, an estimate's se, a winner's standing, an overlap's triggers; the evidence read's unread readings
  are gone. 10 stand: recorded or engine-read fields that leave the served view by a served model of its own or a
  sentence built server-side (`VerifySaturated.already_measured`, `SpendRollup.total_incurred_usd`,
  `UnreadPair.ranked_by`, and the like), plus `DashboardFacts.defaults_drift`, a masthead reader after R21. **Rides
  with:** webd. **Re-test:** `p_served` is 0.
- **R27 — `l1_critique` sees `task_context` and `rendered_prompt` (DONE, d1c32accf)** (trec C0 diagnosis, 12-10):
  its floor (`dispatch/layout.py::L1_CRITIQUE_LAYOUT`) carries the task's framing as its `task_intent` and the prompt
  the rows failed under, mandatory, as `l1_generate`, which acts on its clusters, does; the list caps and the fencing
  (`TrustedText`), R27's rows, landed with it.

**Taste and policy** (a chain leaves each as it stands): the
visits analytics (**Decided 2026-11-27:** they stay in this repo) · whether resume
re-executes members against the content caches instead of checking validity (≈−1.2k lines; blocked
today by evictable caches, operator inputs fed back and §0.5's fork-on-divergence; **Decided
2026-11-27:** it does not, not now: §0.5 holds resume and fork-on-divergence load-bearing and the caches
are evictable) · which env
file the box keeps (box) · a bench's total (**Decided 2026-11-27:** read the box's definition first, an
operator read, then decide) · whether an upload's bytes are kept before the parse (**Decided 2026-11-27:**
deferred, decided with the anon item) · a prompt field's order (**Decided 2026-11-27:** an operator
setting, not an optimizer axis; a reorder re-keys every cell) · the host assistant's open questions
(§ Host assistant).

**Kept on the operator's word** (2026-11-12; a survey proposes none of them again): the n8n and
dbllmbench connectors; the grounding and simpleqa judges; SealQA (a Harbor source recipe);
`halt_at_fitness`; the `block_access` modes; `schema_field_rename`; the three recombination routes
(left to M13); archive and unarchive; the visits and the daily digest; the account trail; the Telegram
admin bot.

### The order

Two lanes. What voids a banked L4 outer cell is anything `domain/l4/cells.py::cell_key` reads: potter's
fingerprint (`scripts/offline_run.py::unrun` keys un-run member code too), the treatment digest, the root cycle id,
the offline world. So key moves are taken in two windows at the optimizer lane's own boundaries, and every spine
landing after the first prints each seat's instrument, equal. Each spine link ends on a probe that reads zero and
names the five entry points. `→` chains, `·` runs abreast.

1. **The optimizer climbs** (§ Optimizer tuning — the standing board):
   - *Seats* (PAID, cents): a C0 at the L4 pin on seats with reach, reachable then delivered on 100 sealed rows,
     the screen filed. Outer arms on every seat on one frozen ruler; *one authored round* on the elected panel
     with a null and a known-sign arm. Held: under the pin a seat reads its crown's keep-or-refuse call, and each
     crown tests one step against its parent, so a line's small steps never add up to an adoption (sort and
     multistep, 2026-12-09). An honest crown on a 150-row seat certifies +10 to +20 points and the banked crowns
     read +1 to +11, so after Window B's election the seats move to datasets of about 600 rows or more (operator
     2026-12-09: yes to about 4× the rows a cell reads).
   - *Window B*, next, its election first (operator 2026-12-09: it no longer waits on a resolved arm, which the
     pin's crown cannot give): the hold-out's second tier, the unseen rows (search rows with no cell filed on
     the line) as a derived reading, and an election on them only if it buys no cell per candidate · the one walk
     fold · the ruler's statistics and the constant-side rule · potter's declared wire with the mechanism axis ·
     an errored cell as a hole · μ0 and τ as a derived read · earlier candidates' transcripts on the unseen fold
     ([#97](https://github.com/PromptPotter/prompt-potter-optimizer/issues/97)) · the shared acceptance gate's
     knobs ([#94](https://github.com/PromptPotter/prompt-potter-optimizer/issues/94)) · knobs served from their
     model · `p_best_shares` · the `rewrite` node kind and workspace manifests · the scorer's row weight ·
     **recombination at $0** (C9), then the mode head-to-head (PAID) · anytime-valid confidence sequences as the
     default stopping rule, PoBB selectable
     ([`../research/external-constraints.md`](../research/external-constraints.md) § Ranked, item 2), and **the
     early-winner stop** on the same bound (§ The right winner — redundant mechanisms) · `bbeh` with a wider bench
     partition. Then a second round and § L4 closure.
2. **The spine, by root move.** What is left of it, and in which order: [`backbone-v2.md`](backbone-v2.md) § What is left, in order.
   The moves below were reopened 2026-12-09; a move whose root reads DONE in the ledger has landed:
   - *First, each alone:* the gate keyed by worktree and blob · one wake behind every poll · the deletions with no
     precondition.
   - *The chain:* L4 as the same run (one store walk; the `.inner/` tree named `inner tree`, its dir by owner
     path) → every holder a job (the inner run a slot kind, the cycle and pass locks and the admission shell gone,
     a group hold on the book, the box log bounded) → a launch is its job's lines (`LaunchSpan` on the fold, the
     carriers gone, a fork as two records, the landing proof on box facts, notices and bulletins as box lines),
     the node document typed in both halves, the stop owning its cut → commands decided by their handlers, one
     served offer shape, the browser map generated, a run reacting to events instead of building commands → `Stores`
     is the opened account. Each link reports `piece_edges` (`scripts/gatehouse/layering.py::_PIECES`) by pair and raises none: no
     job holder reads `.campaigns` once the bag goes, and the handlers link cuts Runs' imports of the command kinds.
   - *Beside it:* the records (facts filed once, the answer→filer record, the send door, then **honest**) · the run-data logs and
     consent onto `Log` · the environment read at the edge, the Docker door denying by default · views that decide
     nothing · TermNorm serving `/version`, then the probe that reads it.
   - *The box landing*, after the account and identity logs, so the box is reset once: its run data
     goes, its accounts stay.
3. **Condensing, by what goes:** the webapp's steps 2–5 ([`webapp-v2.md`](webapp-v2.md)) · one reading type per
   bench read · the route roster on `Resolution` · one wire model per subject · a cheaper gate and suite.
4. **Features, each after the backbone it needs.**
   - The induced judge ([#101](https://github.com/PromptPotter/prompt-potter-optimizer/issues/101)).
   - After window B and the keep-rule and sampler node kinds (so a preset is yaml over shared kinds, and the peers'
     member packages retire): the SkillOpt and EvoSkill presets
     ([#95](https://github.com/PromptPotter/prompt-potter-optimizer/issues/95)) · OpenEvolve
     ([#96](https://github.com/PromptPotter/prompt-potter-optimizer/issues/96)).
   - **deep** → the folder-reading proposer
     ([#98](https://github.com/PromptPotter/prompt-potter-optimizer/issues/98)) · code artifacts
     ([#99](https://github.com/PromptPotter/prompt-potter-optimizer/issues/99)).
   - Retune's `publish` and its ledger · the block picker.
5. **The preprint's evidence**: the bench track first; the N-arm mint verb; then, priced first, the comparability
   run, the budget dimension and the ablation rows.
6. **The hosted beta**: A1, then anon
   ([#41](https://github.com/PromptPotter/prompt-potter-optimizer/issues/41)).
7. **Lane C** by dependency, with MLflow's registry
   ([#90](https://github.com/PromptPotter/prompt-potter-optimizer/issues/90)).
8. **Embedding** (§ Embedding (M15)), R1 first; the Future AGI gateway
   ([#92](https://github.com/PromptPotter/prompt-potter-optimizer/issues/92)) on R4; a DSPy run in the browser app
   ([#93](https://github.com/PromptPotter/prompt-potter-optimizer/issues/93)).

### The old ways

An old way that stands beside its replacement leaves with the event named here, and for no other reason does one stand
([`backbone-v2.md`](backbone-v2.md) § Law 3). A landing that brings a new way deletes the old one, or adds its line here.
KEY: it moves an optimizer's key, so all of these land together, before the next paid round.

**At once: nothing holds it.**

| Old way | What replaced it | Root |
|---|---|---|
| `Omittable`, a class for one setting (KEY) | a stated value in the manifest | R10 |
| "parent" for the candidate last crowned, in cut reasons and prompts (KEY) | "adopted", as every page says | R27 |
| a command's own list of its jobs | the box log | R01 |
| the memory of asks beside the checkpoint; two counts of "has this moved" beside a log's own version | the checkpoint; `FoldedLogs.version` | R25 |
| closed candidates served twice in one answer | the line | R40 |
| the check-in page's own copy of the draft | the served draft | R24 |
| `promptpotter.optimizer_runtimes` among the renamed plugin groups, a name no release read | none | R10 |
| a reply refused unless its prose names every setting it moved (KEY) | the edits, filed as data | R10 |
| the line in a model's prompt saying an empty citation is rejected (KEY) | none: the rule is gone | R27 |
| a second answer built for a command sent again | the command's filed end | R01 |
| "another act is minting roots" checked at the act and in the store | the store's check | R35 |
| "pass on resume" tested in the round and in the origin | one test | R13 |
| `unworked_s`, a second name of `unworked` in a formula | `unworked` | R32 |
| the two rubrics that share 48 lines | one rubric | R32 |
| a stop button's act written in two files, and the raw button classes beside `ui/Button` | one hook, `ui/Button`; what looks different waits for the design session | R24 |

**When a comparison is read, or the operator picks.** The landing that files the answer deletes the loser.

| Old way | Against | What is owed |
|---|---|---|
| the race that decides on every returned answer (`dispatch: rolling`, `shape: per_round`, `read_order: arrival`) | the race in step, which ships | § Small open items, *One measuring loop inside the round*: one free replay, two paid readings |
| `refit: per_round` | `per_decision`, which ships | read off the same free replay |
| two ways to say when a race stops (`stops_on` beside the texts `cuts_on` and `bound_on`) | each other | the operator picks one |
| `--campaign` with `--cycle` in the terminal | one address, as on every route and page | the operator's word: [`stable-api.md`](../developer/stable-api.md) promises both flags |
| a fitness written by hand as `:.4f`, and `composite {...}`, in a model's prompt (KEY) | the one reader of a level, the part's own name | one paid read of potter with both |
| `pool_parent`, built and never turned on (KEY) | the crown as it ships | the operator names its comparison, or it goes |

**When every box has landed a release that no longer writes the file.**

| Old way | What still holds it |
|---|---|
| the rehearsal of a landing from the last release (`potter/upgraded`) | the last release's homes; it is pointed at the newest one at each release, so it is never more than one release old |
| the word to a box older than the last release (`update.sh`, `install-service.sh`) | a box that skipped a release |
| `Refund` lines in an account's book, and `grant.json` | files a reset keeps: each standing book and grant is looked at once, then the reader goes |

**When another program has changed.**

| Old way | What it waits for |
|---|---|
| TermNorm asked `/status` for a version, and `rewrite_field` stated for it | its `GET /version`, and the field in its own `GET /pipeline` |
| our budget of sends beside TermNorm's own retries | its retries leaving |
| the sentence that names a plugin group's new name | one release |

### After the release

#### honest — every bill reconciled with the provider's

[`../architecture.md`](../architecture.md) § Honest traces, made checkable: each bill is matched against
the provider's own record of the call (OpenRouter's per-generation cost); a mismatch is pinned as a
caution where the spend shows, never left to review. A send cut mid-flight that the provider may still
bill gets its real bill fetched afterwards, never a guess; a backend cell that reports no usage shows
its cost as unknown, not $0. *Closes:* a run whose bills disagree with the provider's pins a caution.

#### deep — a managed deep-agents node

A node kind beside `llm_only` running a planning and tool loop in process through `InProcessRun` (the
seam `connectors/dbllmbench.py` uses), every send through the one sender and book, its prompt fields
optimizable like `llm_only`'s; its dependency asked before any install. *Closes:* a definition naming it
runs offline under `offline_world`.

#### bench — head-to-head rows

An errored cell is closed (x17-benchrows): an `error` stop is a cut, re-asked clean and never repaired
into an answer (`openai_compat.py::CUT_STOPS`), and a dropped row is the arm's miss where charged or
deprecated, a counted hole that thins the pair where not. A round's price keys on its arm's treatment
digest and reads the cells that treatment bought (`head_to_head_price.py::optimizer_round_price`); a
treatment no campaign ran prices unknown.
- **INVESTIGATE — a CAPO arm is admitted on its arm walks' bound** (`preflight.py::check_cap_funds_round`
  over `round_walk_cells_ceiling`, now a bound on every offline leg), which its race rarely spends, so a
  budget point must fund the worst case to mint CAPO at all. The head-to-head price reads measured cells, and
  an unmeasured arm reads unknown. *Re-test:* a finished real CAPO round's cells against
  its bound (`new <dataset> --root ... --preview`, a cycle's `rounds/round_NNNN.json` against its `run_wiring`).
- **A declared bench is not the held-out count**: `{bench: 100}` held out 162 rows on the box's
  `hotpotqa-closedbook`. No shipped recipe adds a `held_out` tail and the loader dedups rows, so the 62
  are in the box's tenant definition; the one code path holding out past `bench` is
  `domain/bench.py::partition_bank`, which L4 inner cells (`bench: 0`) and `justlogic/d234-held` are
  built on. **Decided 2026-11-27:** read the box's definition first (an operator read, `/potter-box`), then
  decide whether `bench` becomes the total; it
  moves a dataset cut, so it lands with a re-key. *Re-test:* a fresh `{bench: 100}` campaign on that
  definition holds out 100.

#### anon — the anonymous upload

A visitor uploads and previews a dataset before sign-in, and nothing paid runs before it; an
unauthenticated write door, so [`../operations/access-model.md`](../operations/access-model.md) first and
a security review. Its own issuer sentinel, `is_anonymous` asked before the operator arm
(`shared/identity.py::IdentityContext.host` reads a missing issuer as the box operator) · no capability but upload and
preview · one shared quarantine tenant, the upload held under an unguessable claim token that sign-in
claims · a global daily pool and size and row caps · no trustworthy origin signal ⇒ refused.

#### local — privacy+ and the tinkerer

Every model call, the check-in's included, reaches a provider; a run that keeps its rows on the machine needs
backends served by local models (the operator, 2026-12-16: middle priority, no hosting package chosen yet).

### Lanes

- **Lane A, the hosted beta:** A1 the first-run exhibit · A3 the public site's chat before sign-in, on
  anon's tenant · A4 the arrangeable workspace.
- **Lane C, capability:** C1 the host assistant (§ Host assistant) · C2
  composite fitness P2–P4, then C4 the cross-user panel · C2b judged scoring · C3 L4 closure
  (§ L4 closure) · C6 metrics and billing · C7 agent harnesses · C8 the mask's sample-set half · C9 variation
  and pools · C10 prompt-field order.
- **The preprint** needs the ablation rows L1 / L1+L2 / full (`paper/plans/ablation.yaml`); competitor
  and L4 numbers after C3 ([`../research/benchmarks.md`](../research/benchmarks.md)).

## The bench

Every optimizer, peers included, is a manifest the bench runs, the held-out bench score its headline
([`../architecture.md`](../architecture.md) § Bench and optimizer; the paper's side is [`../../paper/`](../../paper/README.md)).

### Order

1. **The comparability run** (PAID): BBEH, one target model, one grader, one bench set, arms
   `optimizer ∈ {potter, capo, levi, gepa}`, calls held equal, 3 seeds; paired per-cell differences,
   clustered SEs, Holm/BH across the matrix (`paper/plans/comparability.yaml`, priced first).
2. **The budget dimension** (PAID, after 1): the same arms at two or three budget points
   (`paper/plans/budget-dimension.yaml`).

### Members the presets need

- **Composite fitness (C2):** P2 per-candidate rollup (after P3) · P3
  `compile_post_aggregate_fitness(formula)` · P4 a `pareto` selector with an eliminator reading the front.
- **SIFT's members:** the self-proposer; the parent selector `P(i) ∝ exp(−α·r_BT − β·r_acc − η·log(1+v))`;
  a pairwise judge with regularized Bradley-Terry; the `fixed_gate` eliminator.
- **One PUCT acquisition `Q + c·P·√ΣN/(1+N)`** in place of the greedy pick
  (`application/optimizers/potter/election.py::RoundWinner.decide`) and UCB1 rebase: P a predicted lift banked
  first as an inert field beside realized θ lift, Q measured θ, the rebase forfeit its cost term; no learned value model until a surrogate's held-out error is below
  the lifts chased. Open: θ for unmeasured children; forest vs round normalization.

## SIFT reproduction

A `sift` preset (a frozen sampler, `fixed_gate`, no controller, one variant per round); the paper is the
ablation ladder from it. **S1** the judge, parent selector and `fixed_gate` on `justlogic/d234`, closing
when SIFT-on-prompts vs SIFT-on-prompts + PoBB is served by `evidence` · **S2** the self-proposer · **S3**
code artifacts + Polyglot, only if S1 makes it worth it.

## TypeQL bench

[`typedb/db-llm-bench`](https://github.com/typedb/db-llm-bench) has a model write TypeQL against the
Reactome database; the query is executed and its result compared with a known answer. Built: the
`dbllmbench` connector and the `reactome-typeql-42` tenant definition's `README.md`. **The maturity
gate**, before any spend on the reported model (then the operator picks it): upstream's `verify`
reproduces every reference value through the cells' image; one origin cell banks all three retry
readings, its turns, tokens and cost; the origin's spread on the development model is pinned at neither
0 nor 1; the reading holds under `noise-floor`. **Owed after it:** the campaign on the search split; the
comparison over all 42 questions at zero, two and four retries by tier, beside their published rows and
never pooled; their `analysis/` scripts run unchanged on our output; the drop-in skill file. Their rows
are Claude Sonnet 5 and DeepSeek V4 Pro: another model is another benchmark. **Upstream offers:**
`connectors/resources/dbllmbench-repetitions.patch`, a cache block for the stable head, `--tls-disabled`
for `load.sh`. **Parked:** the tool-using agent over TypeDB's MCP server, its own dataset.

## Optimizer tuning — the standing board

The goal is the price of a unit of optimizer progress, per dollar and per minute; how to work it is the
`potter-self` skill's. The operator's bar: at least +10 points on a held-out bench in about five rounds,
then the same lift in less wall clock, on an official dataset with a natural origin below 0.4. **The
path:** replicate the nearest climbing setting; screen library blocks without the optimizer; screen the
optimizer model per method and per step ([`../../paper/notes/model-per-method.md`](../../paper/notes/model-per-method.md));
combine the winners.

**Read off banked rounds (2026-11-13, offline, no spend).** rk-dec-2 closed the slot-dependent cut (a
family-wise p_best at ε 0.05: a planted better arm is cut 6.3% of the time, below serial's 7.1%, and
the cut share is flat across slots), the top-up's missing stop rule (it races on, with 13% fewer
cells) and the slot-ordered origin panel (now in walk order). It also serves μ0, τ and hold-up every
round.

1. **Promotions do not hold up.** 50 promotions claimed +0.63 θ and read −0.14 ± 0.16 on fresh rows.
   The generator's mean variant lift μ0 is negative on all six datasets, and its true spread τ is
   about 0 on four, so a flat-prior bar promotes the luckiest of K noisy reads. An empirical-Bayes
   reading under the measured prior would have held 40 of the 50 (fresh −0.17 ± 0.17). It becomes a
   reading on rk-dec's switch, and each reading is scored offline by the fresh lift of what it
   promotes. A noise promotion also resets the stall clock, so the first three-held run on
   hotpotqa-cb lands about 1.5–2 rounds late. The live pilots of 2026-11-15 agree: of 15 promoted
   lines, one held up on a fresh held-out bench (justlogic on the old whole-prompt wire, +16.7 pts on
   30 rows; on the edit wire it read +6.7 [−7.0, +20.3]). Three default-potter replicates on hotpotqa
   claimed +10 to +20 points on the 20-row origin panel; on 100 held-out rows, against one shared
   origin reading, they read −5 to −7, none separable from zero, each flipping 20 to 37 rows. Three
   on legalbench claimed +10 to +25 and read −1 to −4 (replicate SD 1.5 points, a row SE about 5).
   The origin against itself (`origin_replicates: 5`, the same 40 rows, temperature 0): hotpotqa
   read 0.40 five times, as recorded; legalbench 0.45 five times against 0.40 recorded, 3 of 40 rows
   changing grade (one between calls six hours apart, two between back-to-back replicates). The
   origin's own noise is about one row in 20, so the claims of 2 to 5 rows in 20 come from search,
   not from the origin's own noise.
2. **μ0, τ and hold-up are served every round; three lineages agree with their falsifier.** This is
   the early-AUC instrument L4 lacks: where μ0 < 0 and τ ≈ 0 no bar yields lift, and the lever is
   `l1_generate`. The test is τ from rounds 1–2 against the lineage's fresh θ trend from round 3 on.
   The hotpotqa replicates above served μ0 < 0 in 14 of 15 rounds and τ = 0 in 11; the legalbench
   ones τ = 0 in 15 of 15, with μ0 > 0 in each of their 5 promoting rounds (the round's own winner
   lifts it). None of the 10 promotions held up. A τ at 0 made the `empirical_bayes` posterior a
   point mass, so that bar read sign(μ0) alone: it held hotpotqa's 5, and under each round's own
   prior would have passed every legalbench arm with more wins than losses in a promoting round.
   μ0's own error now rides the posterior.
3. **Three arms instead of five** would give +9% lift per dollar and −27% lift per round. This is a
   derivation only, and it matters only where τ > 0.
4. **An inner run that elects in two rounds is read, not excluded**: a seat benches
   `every_adoption`, the end pass grading every selection its line adopted (one 20-row pass per extra
   election), and `bench/line.py::read_curve` reads the area over them all. C0 re-measured
   (2026-11-15, `promptpotter-self/panel`, $0.335, 85 min one cell at a time): the six seats read
   +7.5, 0, 0, 0, −5 and +10 held-out points, mean +2.1, fitness 0.52. Two inner runs adopted
   nothing; the four that did claimed +7.5 to +17.5 on their origin panels and read +7.5, +10, 0
   and −5 held out.
5. **A row in two clusters no longer costs the critique**: it broke every repair rung at C0 (landing
   79) and in a P4 hotpotqa round (2026-11-15), so those rounds banked none, and cost a P2 round two
   paid re-asks; `potter/dispatch/schemas.py::_struck` strikes it from the later cluster, as it
   strikes an unmarked id.
6. **What moves the L4 signal next, ranked** (2026-11-18, nothing bought). The knobs that can bias a
   reading come before the knobs that sharpen it.
   - *Validity.* One ruler per seat: each reads its own campaign's lines from 0 and no other's (sg2, 12-23;
     until then one per outer cycle, by `l4-valid`, which also re-asks a 504's hole). Optimizer-prompt arms compared as a COMPARE run, every arm on every seat on one frozen ruler,
     not through an optimize round's race (PoBB cuts, send-ahead order, uneven n). **Decided
     2026-11-27:** yes, a compare campaign may seat optimizer-prompt arms, riding `RunDeclaration.purpose`.
   - *Seats are the amplitude, the largest lever.* Screen dataset × solver × rung on 100 held-out
     rows: the origin, the best authored prompt (what is reachable), then one shipped inner run (what
     is delivered). Keep seats where delivered/reachable is mid-range: near 1 every arm finds it,
     near 0 none does. The disqualifiers are already paid for: a search gain that vanishes held out,
     misses that `answer_format` owns, a thin margin over the constant floor, a seed shared with a
     bigger-bench warmer. Re-sweep the roster's rows that are above band on one solver and floored
     on the other at other solvers and rungs before adding datasets. The panel is task family ×
     solver band, and its held-out seats are families the search never draws (§ L4 closure, item 8).
   - *A validated fast proxy.* Each arm's generator on frozen inner decision points, with its
     candidates scored held out. It is valid once it ranks dyck's known-sign pair as the full cells
     do (+17.2 pts, 3 of 4 on the matched ruler: benchmarks § What the roster decided), at the arm
     level, and it doubles as authored mode's "the edit changes what the node emits" check.
     **Validated on multistep's known-sign pair instead** (2026-11-19, $0.36: the no-cut proposal
     matrix reads the crippled arm −4.2 ± 0.9 where the cells read −3.5; benchmarks § Every dataset
     we measured, bbh-multistep), but neither cheaper nor faster than a cell: it screens an
     authored arm before a cell is bought, it does not replace the cell.
   - *Wall clock binds before dollars.* `--abreast` trades money for clock and is the operator's ask.
   - *Noise knobs: one `inner_campaign` edit, re-measured once.* Bench 20→100, the inner adoption
     bar (scored offline first), rounds × variants. The outer clip (±0.5) ties dyck's best arms at
     1.00, and widening it re-keys.
   - *Free first:* `evidence --subject <campaign>` on a finished control sizes all of the above.

**Leads** (moved from the debt ledger, 2026-12-11; each enters it again only under a named root):

- **The warm gate counts no se_δ**: θ now reads each δ under its SE (`DeltaRuler.entries`), but the
  young-ruler joint MAP still shrinks δ̂ inward (slope 0.30 at 3 individuals per cell) and the warm
  gate warms on row counts alone. Root: δ by MML, or the warm gate reads se_δ. **Rides with:** readings' successor.
- **L2's route is undecided after four runaways** (L4 pilot 12-05; outer, 12-08; debt root R27, potter's wire):
  `l2_context` on minimax-m3.1-flash (via Together and via OpenRouter) billed its whole token cap for a few hundred
  chars, each visible JSON one `}` short with `\n  ,\n` drift between fields. A repair attempt now files
  `reasoning_chars` (y1-rows, 12-09), so a runaway says whether its tokens came back as reasoning. Seat C0 at the L4
  pin (12-09), route pinned `['Together']`, `reasoning_effort: low`: two runaways billed 8,000 output tokens (the
  cap) for 525 and 548 visible chars with `reasoning_tokens` 0 and `reasoning_chars` null; the one reask read, same
  host, took 287. The billed tokens are in no field the reply returns. Next: attribute one payload by block and send
  it to a second host of the model. **Rides with:** the authored round's L2 probe. **Re-test:** one runaway payload
  read by block on two hosts.

## L4 closure

What is true of L4 is [`../concepts/l4.md`](../concepts/l4.md)'s. Owed:

1. **A bounded, cheap default config** — `new promptpotter-self` must complete at a cost an evaluator tolerates.
2. **`proxy_lift_corr ≥ 0.6` over ≥4 paired branches** — gated on the panel resolving one arm from another.
3. **The OUTER election is unmeasured**: round 0 holds one arm, so every claim about outer *behaviour* is untested.
4. **The arms differ less than their own intervals.** More cells, or candidates that differ more — the cheaper lever.
5. **Cross-sample terms, unbuilt:** area-under-lift-vs-budget; `mean lift − λ·std` through the post-aggregate
   formula, never the election rank key; PoBB-decisive promotion over inner arms
   (`application/intelligence/rasch.py::p_best_shares`).
6. **Self-adopt mode (unbuilt, off by default)** — SIFT's ([`../research/landscape.md`](../research/landscape.md))
   loop with our statistics in its gates: on a **decisive** outer election the winner's overrides become
   the outer campaign's `optimization.nodes` overlay and the outer cycle forks onto it; the instrument is
   never adopted. Preconditions: a held-out panel of other task families scored only by the adoption gate,
   worst-case non-inferiority per family, anchor to C0 with rollback by fork, a leakage lint on the
   adopted set. It inherits #3 and #4.
7. **Environment admission inside the run** — § Survey round.
8. **Dataset election for the outer panel.** A dataset or seed earns a seat by a recorded screen: it has a
   band, and its origin has headroom over its constant-answer floor. A standing leaderboard of seats ranks
   each by how much outer signal it returns per dollar. Each panel is drawn from the top of that leaderboard;
   below the top, a seat is retired. Spend on L4 rises only after the gain per dollar is characterized.
9. **The optimizer's own configuration, searched outward from a published start** (once L4 leaves beta). A
   preset is one point in potter's configuration space. NPO ([2608.27266](https://arxiv.org/abs/2608.27266)) is
   the simplest point that matches GEPA: one lineage, a raw window of the last W iterations' traces, every
   revision kept. That is potter minus its structure. A run starts there and the search widens in three rings:
   - **Within a run, L2/L3 tune what L1 sees.** The window and fidelity of L1's evidence are its row's transcript
     knobs (`application/optimizers/potter/knobs.py::TranscriptKnobs`,
     [#97](https://github.com/PromptPotter/prompt-potter-optimizer/issues/97)). Once L2 writes them (chain w97c), a
     run started at NPO's point under `escalation_ladder: full` screens variations of it on evidence.
   - **Across runs, L4 learns those parameters.** A layer's steer is a lever
     (`application/optimizer_manifest.py::_steer_levers`), so the outer arms lay the same values, with NPO's start
     as the outer origin.
   - **Then L4 unfreezes structure, one switch at a time:** the keep rule, the selector, the race, the minibatch
     size. Each becomes an outer lever until L4 searches potter's full space rather than NPO's. A manifest row
     declares its levers (`optimizer.param_keys`), a knob or a key its member renders
     (`application/optimizer_contract.py::NodeMember.lever_schemas`); potter's election and race rows declare theirs.

   Structure moves across runs only, never within one, so every inner run measures one configuration. The scorer
   and the held-out cells are never a lever. The reading is where L4 lands against NPO's start and against potter's
   default, per dollar. NPO as a preset is
   [#95](https://github.com/PromptPotter/prompt-potter-optimizer/issues/95).

## Variation and pools

Every optimizer's features as switchable members ([`../decisions.md`](../decisions.md) § 0007;
`domain/pool.py::Pool`). Never a fifth sealed optimizer, a second overlay beside `optimization.nodes`, a pool written
by a file edit, or a credit model steering before a reading shows it informative. A **pool** is a named
set of one entry kind (`individual` · `block` · `shot`) that nodes draw from under an **access**
(`off` · `open` · `closed`); a **variation node** turns parents and pool entries into arms. Owed, in
order: (1) `mix` on the opening node, a knob, then the mode head-to-head (PAID), matched on USD and
cells, with a fresh individual as donor separating recombination from macro-mutation; (2) L4 reach,
`mix` and access as levers (`application/optimizer_contract.py::NodeMember.lever_schemas`, declared by a
manifest row's `optimizer.param_keys`), the instrument never; (3) a pool fed while a campaign runs, its writers declared, a write a record at a round boundary,
a controlled arm taking none; (4) parent and survivor rules past `tournament`, ranked on θ alone, and the
paper compositions (EvoPrompt, PhaseEvo, GEPA's merge). Never a shipped block library.

## Survey round

**Nothing is built.** The optimizer's first act is a survey round: several starts, written by
`l1_generate`, measured cheaply against the given origin (C0 stays it), the task placed between floor and
ceiling, the descent from the best; under `promptpotter-self` the dataset is an axis. It is a round of
the run, never transfer or a side screen ([`../research/external-constraints.md`](../research/external-constraints.md)
§ Survey round). One round kind, three ways in: at run init (`at_init`), elected by L2/L3 through a
`survey_proposal` gated by `survey_capability`, and an operator command; off in every manifest but the
`promptpotter-self` overlay; it varies starts, never the instrument, and never admits or rejects a
held-out seat (that is the bench). A served band verdict
(`below_floor` · `collapsed` · `saturated` · `flat` · `in_band`, a typed enum in `domain/`) gates and
never ranks; `share` bounds its spend on USD and wall clock. Build order: the verdict reproducing the
kept seed-screen sidecars; `INITIAL_POPULATION` renamed `survey`, offline legs unchanged; `at_init` and
the origin gate on the verdict; `survey_proposal`; L4 admission; the `at_init` ablation (PAID). The
`seed-screen` verb goes when it lands.

## Probe rounds

A probe round spends its budget on ONE narrow question: the target picked from measurement (a peaked
axis, a recurring failure cluster), `n_variants` widened for that round, samples chosen by relevance to
the hypothesis. `L2ContextOutput` carries no `action` field for it yet. It chooses which rows a round
measures, so it is built with the loop's row choice (one hook choosing rows at each block close), which
answers three things with the offline replay: an L2 reply field or a verdict the loop imposes; whether the
widening ends with the round (a landed L2 steer persists today); and which rows are relevant.

## Turns — the unsupervised limit

**A turn is what the system may spend on its own between two human Plays** (operator, 2026-11-02). Play
buys one turn from the allowance, admitted whole or refused (§ 0003); a spent turn PAUSES the run; the
campaign ceiling is off by default; the turn count is a ledger record served with the next turn's cost;
a Play the next turn cannot use is refused before a job launches. **Closes when** a run paused at its
turn's end resumes on one Play and a Play the allowance cannot cover is refused naming it.

## The right winner — redundant mechanisms

PoBB's per-cell bar stops wrongly about 3.8 times as often as it states, false locks 1.6 times (24%);
with `lock_in` shipped off, the default's error is false cuts (33.5%)
([`../../paper/notes/stopping-rule-false-stops.md`](../../paper/notes/stopping-rule-false-stops.md)). Owed,
each moving what the loop decides ([`../developer/offline-run.md`](../developer/offline-run.md)):
- **The early-winner stop returns on an anytime-valid bound.** Today a race stops an arm only from
  below (ε cuts a loser) and a clear leader buys its whole draw: `pobb.lock_in` went in 61ef07161
  (operator, 2026-11-12) because no derivation backed its bar. Lock in only past an anytime-valid bound,
  a mixture likelihood ratio on θ at α/K per arm, reading the verdict direction as the election does and
  the parent pair on cells the parent's grades did not choose. A settled leader then stops buying, its
  rows go to the arms still close, and a round reaches the same verdict for less. The cut reads that bound
  too: ε bounds each look, not the walk, and the offline A/A leg cut 5 of 25 equal arms at ε 0.05 (12-02).
- **One crown ends the round**, a switch on that bound (operator 2026-11-26): content with one winner a
  round, the race stops at the first arm the bar crowns, and its siblings buy nothing more. Today
  nothing is crowned mid-race: the election reads once every arm has walked its draw or been cut. The
  bar must hold under a read after every answer, so it rides a `paired_election.crown` that reads
  `e_process(fitness, over=rivals)`, already anytime-valid, or the bound above, never the posterior a fixed panel is read on.
- **The standing pick's evidence pools across rounds.** A near-miss does not carry forward: a round's
  race buys its evidence up to the round's cap, and a leader short of the bar there is never crowned;
  the line moves on to it uncrowned only where its parent did not beat it (`next_parent: not_lost`),
  its evidence left behind (operator 2026-11-19; the keep in `potter/election.py` goes in W1).
- **The origin panel trains and measures at once.** Under `vote: overlap` the crown is read on the
  same fixed cells the advance and the life bank read, so a line selected on them overstates its
  separation; only the held-out bench reads it honestly. Owed: the advance read on cells the crown
  never chose (a split panel, or the bench's rows), priced in every axis before it is proposed.

**Closes when** an offline replay elects no pick its later reads as parent contradict, and the pilot's
equal-arms simulation shows false locks at the stated level. **Open:**
- **Tie-breaking at budget cap.** Top 2–3 at similar `P(best)`: ship pick-by-point-estimate; design a
  cap-extension policy after seeing how often it fires. **Decided 2026-11-27:** at the budget cap, pick by
  point estimate as written, and count how often it fires.
- **Sample more, or accept the false negative?** At the cap a real lead can be dropped; the bar
  accepts that, since a false crown costs more than a missed one. The optimum stops where one more
  row's price exceeds its chance of flipping the verdict times the crown's value, compounded over the
  rounds that build on it: Bayesian optimal stopping with a sampling cost, a free-boundary problem in
  continuous time. `pick_value`'s `decision_information_gain` already prices the flip; the missing
  term is a crown's value in the same currency. First evidence: L4's 40- against 80-row inner race.
  **Ships as a switch** (operator 2026-11-19), off = today's cap-and-drop, so the paper runs it as an
  ablation: on, the race keeps reading a near-bar arm while the best value of its next rows exceeds
  their price. A crown's value is calibrated, as a unit is: the gain a crown bought later rounds in
  banked campaigns, in rows of price, re-measured as the bank grows. A design chain after W1; the
  knob lands in a window, since a `defaults.yaml` entry moves the address.

## Host assistant

The account's one conversation, the check-in its first job, one surface for every host
([`../decisions.md`](../decisions.md) § 0012): the origin gate stays the contract and the assistant acts
as the user, through `application/host_surface.py::HOST_TOOLS`.

**Asked (operator, 2026-12-04):** which role the check-in plays is a parameter of one design, not a second
path; a caller over MCP, itself an agent, may take the role; the built-in check-in may be a real agent
with tools, the first fetching a dataset given by a link or a reference; the chat answers what MCP
answers (a campaign's status and the like); and the chat embraces L1, L2, L3 and L4.

**Seats (CONFIRMED 2026-12-16).** The operator: the check-in is agnostic and smart, with as few indirections as
possible; tools or several turns are a user setting; the default is the simplest form, and a user may switch to a
more capable model. Who fills a decision is configuration, one mechanism for all of them. Today three answer it apart: the `checkin` node's one-shot call, `optimization.arm_gate` (a round
held for `submit-arms`), and this assistant, planned. They become one:

- **A seat is an llm node whose answer is its output schema**: `checkin`, `l1_generate`, `l1_critique`,
  `l2_context`, `l3_plan`, and at L4 the outer run's own. Its occupant is one per-node switch, `seat`:
  - `model` (the default, today's): one `llm_call`, its reply parsed by the schema;
  - `agent`: the node's model in a tool loop over `HOST_TOOLS` (the reads and the commands its gate files),
    under the seat's spend bound, ending in the same schema: a real agent with tools;
  - `host`: the run, or the draft, holds, and whoever holds the session answers in the same schema: the
    webapp's chat, the CLI, or an MCP client (the hold rides `application/host_surface.py::HostHold` as one
    elicitation, as the arms gate's does today). Its spend is the host's and unobserved: filed unknown,
    never 0 (architecture §0);
  - `review`: the model drafts, and the host keeps, edits or adds (today's `arm_gate: review`, for any seat).
- **`arm_gate` goes**: `author` is `l1_generate`'s `seat: host`, `review` its `seat: review`, and
  `submit-arms` becomes the one answer command, keyed by the hold. Which other seats walk stays the
  manifest's reads/writes closure (x27-seat): critique and L2/L3 walk beside a host-filled generator only
  where their own seat makes them.
- **The check-in is the first seat**: a draft's open gaps are its hold and an `EditDraftPatch` its answer,
  so the built-in call, the webapp's chat and Claude Code over MCP reach the same draft by one door.
- **The agent's tools are `HOST_TOOLS`, nothing beside them**: so the chat answers whatever MCP answers (a
  campaign's status, its rounds, its evidence), and a tool added once reaches both. **The first new tool
  fetches a dataset given by a link or a reference**: today `ingest-upload` takes only bytes the host
  already holds and `open-dataset-draft` only an authored name. A hub reference already has a fetcher,
  `infrastructure/dataset_hub.py::from_hub`, behind the opt-in `benchmarks` extra; a URL has none. Whether
  the two are one door into the check-in draft or two is decided once the brief reads both; never a
  second ingest. A fetch on the hosted instance is outbound from the box: https only, the resolved
  address checked on every redirect against private and loopback ranges, a size cap, the content read as
  data.
- **The chat embraces the loop**: the account's one conversation is the host of every seat set to `host`
  or `review`: the check-in, then a round's arms, its critique, L2's steer, L3's plan and L4's outer arms.

Owed, in order: (1) the switch and one hold/answer pair, the arms gate its first instance; (2) the
check-in on that hold (re-read `CheckinOutput`, `RaisedCommand` and `shell/families.tsx::familiesNamed`
against the seat's form); (3) the `agent` occupant; (4) the webapp's chat as host: a server-side loop
through `bench/llm_call.py::llm_call` under the session's identity, the composer on every screen, each
tool call one `step` on the account's workspace ledger, a write fired only by the user's click on one
proposal shape. **Closes when** a new account's CSV starts its campaign from the webapp's chat, the same
steps from Claude Code reach the same draft, and an authored round runs from both. **Open (operator),
in switch terms:** each seat's default occupant (decided 2026-12-16: `model`, the simplest form); the `agent`
loop in-house over `llm_call` (proposed: fewest dependencies, one billing path) or an agent SDK, and
its model; which writes skip the click (proposed: none at first); where threads persist, a SURVIVOR,
**decided 2026-11-27** to come first.

## Origin-resolution check-in

It reuses the `checkin/2` node. **Run mode:** the node raises `pause-cycle` / `change-run-limits` /
`fork-cycle` (lands with L4). **The whole setup proposed from the operator's text**, priced against the
served menu and `application/jobs/launcher/admission.py::launch_bound`, the host's bound outranking his words.

**Several target columns** (after main). A check-in picks one target column; a multi-field gold is one JSON
column today. Picking several plain columns builds the per-field gold, each field scored by a matcher of its own, and
the Scoring step shows fitness's parts, one per column, each with its accuracy at the origin. The parts weigh
equally until a run shows a per-field dial is needed (operator, 2026-12-17).

**Shortcut buttons for prompt ablation and A/B tests**
([#128](https://github.com/PromptPotter/prompt-potter-optimizer/issues/128)): not started, no code before the
operator's word.

## Embedding (M15)

PromptPotter is the optimizer a program calls instead of holding one. **A program, model kind or
framework arrives as a declaration, a program answering its own cells, or an entry-point plugin; no
R-item adds core code naming one** ([`../research/external-constraints.md`](../research/external-constraints.md) § M15).
**The headline setup is Langflow** for someone who has never opened a shell: PromptPotter tunes a flow
through its per-run tweaks (`LANGFLOW_TWEAKS_POLICY=declared`), one starter in `examples/` with an agent
skill walking the user's assistant through it. *Closes:* such a person finishes a campaign on their flow.

- **R1 The machine principal**: wave 4's mkey builds the account token (batch/29). Owed after it: a
  federated mint (OAuth client credentials, MCP's OAuth or a device code). *Closes:* a CI job mints a
  head-to-head with no cookie.
- **R2 Pulled cells**: `domain/connector.py::ConnectorExecution` gains `pulled`; a program leases an
  admitted cell and answers on R1's credential, so the box dials nothing a tenant names
  ([`../operations/access-model.md`](../operations/access-model.md) § loop ↔ everything). Open: whether
  `in_process` is `pulled` over a local transport.
- **R3** one versioned wire · **R4** host-declared providers (`infrastructure/llm/registry.py::_OPENAI_COMPAT_SPECS`)
  · **R5** typed parameter domains · **R6** output refs, judged where the output is · **R7** one priced
  count · **R8** the surge rehearsal, ending on a refusal the box serves · **R9** one OCI image · **R10**
  the box without its operator ([`../decisions.md`](../decisions.md) § 0004) · **R11** scale-out by
  tenant, never a shared database · **R12** the conformance kit · **R13** every request routed to one of
  five answers, where ecosystems land, a framework only as a standard · **R14** CODEOWNERS by layer.

## Connectors

- **Prompt-injection Phase 2:** the renderer types and the added-tag refusal stand (raw paths and env names
  are never an echo rule: honest skill bodies name them). Owed: a repeat-detection circuit breaker, once a
  run has measured an `injected_markup` refusal to trip on.
- **The connector as a unit:** the operator picks a connector, not a backend URL. Owed: `Connector`
  (`connectors/protocol.py`) served by `GET /connectors` as a generated type, the webapp drawing every
  connector from it alone; the chat hero is connector ⊃ pipeline ⊃ node; a mode is a node-config key with
  declared options, never a search axis.

## Agent-tool parity

The MCP server exposes mint, run, supervise and read, **held on the inbound credential** (mkey; the HTTP door is mcp 2). The first
caller is HuggingChat (a name and a URL, no headers); `run` returns an id at once and a status tool reads
it; the tool set scopes along [`../decisions.md`](../decisions.md) § 0005's capabilities.

## What PromptPotter emits

**We write a file and provide a reader; we never load, host, route or hot-swap**
([`../developer/stable-api.md`](../developer/stable-api.md) § 5c). Owed: `to_dspy` on the `[dspy]` extra;
Langfuse write-back to Prompt Management; a DSPy listing PR; MLflow's prompt registry (below).

### MLflow interop

MLflow is the operator's server, never our dependency beyond the client; nothing here hosts, routes or
swaps. A run's traces and grades reach it as a ledger projection, on by its settings
([`../operations/observability.md`](../operations/observability.md) § Langfuse and MLflow); each step below writes back
or reads in, which that projection never does. Verify against a real `mlflow server`, never the offline run. In order:
(1) that projection against a real MLflow and a real Langfuse; (2) the winning model
in `register_prompt`'s `model_config`; (3) a campaign that starts from a registry prompt, fetched once at
mint and pinned in the start (`CycleStart.origin_prompts`, the registry version read at its cut), whose winner
registers as version N+1 of that prompt, `origin_override` one typed field on `MintCampaignPayload` and
`EditDraftPatch` (open: whether a restored origin carries its node's `shots`); (4) a `promptpotter.delivery` tag saying how the connector delivers the text; (5)
PromptPotter as an `mlflow.genai.optimize_prompts` optimizer, an extra beside `presentation/teleprompter.py`; (6) MLflow's
meta-prompt optimizer on the bench, low priority; (7) a push/pull store only for a host that cannot mount.

## Judged and turn-structured scoring

What is live is [`../operations/datasets.md`](../operations/datasets.md) § The step schema's.
Open: per-step difficulty under a testlet model, each step's term banked as its own `pipeline_data` key;
a declared step as a NODE, so `campaign_config.exclude_nodes` selects steps.

- **Induced judge** ([#101](https://github.com/PromptPotter/prompt-potter-optimizer/issues/101),
  [`induced-judge.md`](induced-judge.md)): a judge induced from a labelled dataset grades a generation campaign that
  holds no truth. It closes on that spec's "Done when".

## Evolving agent harnesses

The artifact becomes a skilled agent's harness through `connectors/harbor.py`, each skill measured
separately; a body over the spec's 500-line file is refused at admission, for every optimizer. Owed: the
no-skill arm, a compare-purpose head-to-head arm (measuring a skill against none is a comparison); skill
routing before the library grows.

## Small open items

- **Schema axes** on `justlogic/d234` via `evidence --grid`, promoted at `proxy_lift_corr ≥ 0.6`.
- **Exit gate**: `rounds_to_separable ≤ 5` on `llm_only` AND TermNorm under one `l1_generate_hash`.
- **Run admission**: look-ahead's ceiling is a constant per connector, not measured headroom.
- **Cheap top-up**: a second `PanelTrigger`, blocked on pricing a missing row.
- **Delegation, open** ([`../decisions.md`](../decisions.md) § 0005): who edits grants; whether a delegate
  is its own tenant. **Decided 2026-11-27:** deferred: decided before any grants change; the w10-identity
  chain reviews grants read-only.
- **Lineage mask (C8)**, beyond [`../operations/mask-projection.md`](../operations/mask-projection.md): a
  mask that changes which samples a round buys needs a replayable measurement order seeded into the
  fork; until then a sample-subset mask previews and stops.
- **First-run exhibit (A1):** ten films you like in, better recommendations and the prompt out: no
  private data, a right answer (held-out titles, `list_rr`), our own rows (MovieLens cannot ship), served
  from an install-tier campaign behind a `demo_mode_enabled` reader.
- **Prompt-field order (C10):** today a node's declaration. Proposal: the check-in carries an order per
  prompt node (`DraftFile.origin_prompts`), a fork inherits it, a reorder re-keys every cell. **Decided
  2026-11-27:** an operator setting, not an optimizer axis (a reorder re-keys every cell).
- **Arrangeable workspace (A4):** panels resize, collapse, pop out and dock back; on a phone they stack.
  Owed: one view, one panel (`webapp/components/ui/Pane.tsx`); the arrangement as data on the
  address (`lib/state/workspace.tsx`); one panel-chrome primitive; the tapped candidate's before/after.
  **Decided 2026-12-04:** built as [`webapp-v2.md`](webapp-v2.md)'s view model, its first closure.
  **Closes when** an arrangement survives a reload on a phone and a desktop.
- **Run card:** the chat's sample walk alone. Owed: the round that changed each key ("changed in C7.3").
- **Lineage strip at hundreds of rounds:** the plot reads one point per round by default ("Every
  candidate" in the card's menu reverses it) and drops its per-point marks below a dot's width, but the
  paired dendrogram still draws a dot per point, so 300 rounds pile into one bar under the axis.
  **Closes when** a 300-round run's strip reads on a phone.
- **Program-aided answers (PAL).** A node runs the program the model writes, once, sandboxed, with a
  time limit, and its printed value is the answer. GSM-Hard is built for this: the answer key is what
  the reference program computes. Without it the 8B does 7-digit arithmetic in its head
  (`gsm-hard-8b`, 2026-11-20: three default rounds and two authored arms moved nothing; 32% → 32% on
  100 held-out rows). PAL's own grader (`abs(ans − target) < 1e-3`) re-scores the 1,817 banked cells
  from 34.0% to 34.8%, so the grader is not the gap. The sandbox comes from a standard, never a new
  product: Harbor's container already runs agent tasks, and a confined container is the path (no network, no
  capabilities, non-root, the paying key kept on the host); OpenShell is one Harbor `environment`. **Closes when**
  `gsm-hard-8b` runs under it and its origin is read on the same 100 held-out rows.
- **One measuring loop inside the round.** A round already runs a loop: pick rows, let the surviving
  candidates answer them, update θ, cut, elect. Every part it needs exists: the ruler (θ, δ) and each
  row's expected information (`rasch.py::expected_information`), the round order (`row_policy.py::send_rows`),
  the fresh draw (`AdaptiveQueue.draw`), PoBB's blocks and cuts, the paired bar
  (`election.py::RoundWinner.decide`) and the origin panel with its trigger (`PanelTrigger`). What is
  owed is a few switches and computations on that one loop, never a second loop beside it:
  - **in flight:** the most calls running at once, so the most a late decision wastes (today the
    operator's `LookaheadPress`: one by default, about two per survivor at full speed);
  - **dispatch:** `batch` (the loop decides once the whole batch is back) or `rolling` (it decides on
    every returned row and at once sends as many new calls as the information then warrants, from none
    up to the cap, never waiting for the rest);
  - **shape:** `per_candidate` (every survivor answers the same next row) or `per_round` (new calls go to
    whichever (candidate, row) pairs tell the decision most);
  - **row choice:** `random` or `informative` (most expected information at the current θ, read off the
    ruler, never off the parent's own grade on the row), chosen anew at every decision;
  - **refit:** the ruler rows are chosen on is seated `per_round` (at the election) or `per_decision`;
    PoBB's cut already refits θ and δ at every block.

  The race in step ships. On trial beside it stands a round that opens at full parallelism, then `rolling` dispatch
  with `per_decision` refits, every call spent on the most informative pair and a candidate cut as soon as it is out.
  Each switch is a knob, and none is an L4 lever until a manifest row declares it. **Open:** `per_round` gives each
  candidate its own rows, so PoBB's cut (on the rows every racer shares, `EliminationCut`) must read the union of rows,
  a reshape of run data; `informative` reverses the round order's measured decision
  (`docs/methods/verdict-resolution.md`). **Closes when** the ablation is read and the losing value of each switch is
  deleted (§ The old ways).

  **Owed: the ablation.** A walk is sent `elimination_n_min` calls before the cut can read it
  (`row_policy.py::_settles`), and the cut fires no earlier, so a clear loser that loses its share in
  3–5 queries ([`../methods/candidate-elimination.md`](../methods/candidate-elimination.md) § Two
  regimes) is paid to 6. The floor, which also gates ruler warmth, is the cost lever, not the order
  the calls go out in. The switches above and that floor are ablated on cost and wall clock per
  decided round, read on held-out rows, so each setting is a measured choice and none is assumed by
  another. The paper runs the shipped defaults. **Its offline part is read** (rc1, 12-23; numbers in
  [`../methods/candidate-elimination.md`](../methods/candidate-elimination.md) § What a race in step is worth):
  222 banked race rounds replayed, `per_round` with `rolling` against `per_candidate` with `batch` in blocks of 12
  and ε 0.02, the adopted in the field. The rows bought are the same and the leader is wrongly cut about a tenth as
  often, so the race in step ships; `per_round`, `rolling` and `arrival` stay as knobs. ε ships at 0.05: replayed at
  the shipped size (20 rows, 5 arms, 57 recorded draws), 0.02 bought no lift (3.01 a round against 3.04) for about 8
  points more cells (95% of an unraced round against 87%). **Still open:** (1) that
  reading on rounds it was not chosen on; (2) paid cost and wall clock per decided round on held-out rows; (3) whether
  `rolling` holds up once its cuts compare arms at one depth; (4) the block and the
  floor apart, `elimination_n_min` still gating ruler warmth too.
