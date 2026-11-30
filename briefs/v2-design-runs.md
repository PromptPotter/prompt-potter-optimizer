# RUNS: the bench as one worker over one fold (design, 2026-11-30, read-only at `adfdae41d`)

**Root.** A run's state has two holders: the ledger's fold (`domain/cycle_state.py::CycleState`, already the
spine) and `bench/cycle.py::Cycle`, which keeps the same rounds, population and slices in memory; resume is a
second hand-written fold onto it. A launch reaches the loop by two routes (the admitter's opened `Session`, or
a `JobSpec` the job process re-opens). The end deletes the second holder and route, and reshapes no record.

**Scope.** Runs keeps `scoring/ intelligence/ mask/ bench/ initialization/ runner/ inner/` and `session.py
origin.py preflight.py run_stop.py run_phase_control.py embedded_run.py queued_launch.py`: 19,058 lines. The
42,240 also counts `optimizers/` (Pipelines), `jobs/` (Host), `datasets/` (Accounts), `commands/` (Control).
The launch-and-loop spine reshaped here is 7,763 (`runner/ initialization/ inner/ session.py
bench/{cycle,resume,fork}.py commands/launching.py jobs/launcher/`).

## 1. Today (construct and assignment sites, `git grep -E` over `promptpotter/`)

| Fact | Holder | Written | Writers |
|---|---|---|---|
| a round closed | `RoundClosedRecord` → `StandingRounds` (`cycle_state.py:269`) | `runner/round.py:530` | 1 live; `standing_rounds(` read at 33 sites, 24 files |
| the same rounds, in memory | `Cycle._rounds` (`bench/cycle.py:106`) | `restate_rounds` alone (5 calls in `cycle.py`), reached through `lay` ×3, `absorb_round` ×1, `unwind_unclosed` ×1, `replay_priors` ×2 from `round.py`, `loop.py`, `resume.py` | 1 writer, 7 outside callers |
| what a cycle caches | `Cycle.difficulty`, `.in_run_cells`, `._axes`, `.sample_index`, `.bench_passes`, `.survey` | `round.py:470,486,542`, `cycle.py:179,250,267,375`, `open_cycle.py:354`, `origin.py:138`, `entry.py:319` | each rebuilt from the closes today (`replay_priors:250`), except `bench_passes` (its pass records `[U]`) and `survey` (one read at open) |
| population, slices | `Cycle.population`, `SliceMap` (`cycle.py:387`) and `RoundClosedRecord.optimizer_state` | `round.py:483`, `cycle.py:241-247,321`, `SliceMap.put/seat` ×3 | 2 holders |
| a round's open work | `Cycle.outputs`, `Cycle.pending_decisions`, `RoundContext.walks/drew` | `cycle.py:338`, `round.py:513` | lost at a stop by design; only `RoundProposedRecord` banks the walk |
| the round a launch enters | `SessionState.resumed_from_round` (`session.py:126`) | `open_cycle.py:242,347` | 2; read at 21 sites, 9 files; derivable (`_next_round`) |
| a human acted | `SessionState.human_intervened` and the cycle index | `open_cycle.py:259`, `session.py:239` | 2 holders |
| the scorer of the run | `SessionState.scoring`, `.filed_basis` | `open_cycle.py:92`, `scoring_scope.py:98`, `origin.py:179`, `walk.py:175` | 4 sites on a frozen `Session` |
| the run's budget | `LaunchSpan.held` (`session.py:83`) and the `RUN_LIMITS` fold (`cycle_state.py:121`) | `open_cycle.py:99`; `lay_budget` every round (`loop.py:26`) | 2 holders, re-synced per round |
| a launch in flight (at b12's tip `e88298469`) | `LaunchRequest` 8 sites, `MintAsk` 7, `Opening` 6, `ForkAsk` 4, `Launched` 4, `Inline` 4, `Hosted` 3, `HeldLaunch` 2, `OpenedSource` 2, `CyclePlan`, `JobSpec`, `ForkCut`, `LaunchAsk`, `QueuedLaunch`, `LaunchedEffect` 1 each | `initialization/stages.py` (522), `mint.py` (863), `jobs/launcher/` (787 at base) | 15 types for one admission |
| the run entry | `run_job`, `run_held`, `run_watched`, `_run_opened`, `run_optimization` (`runner/entry.py:354-457`) | `run_held(` called at 5 sites, 4 files | 5 defs, 2 routes to a `Session` |
| a fork | `ForkCut` (`opening.py:267`) beside `CycleMintedRecord` + `CycleSupersededRecord` | `fork.py::cut_fork`, `onto_fork` ×2, `_cut_rebase_fork` | a carrier beside its two records |
| an inner run | `Spawner` (`run_handles.py:40`), `LaunchSpan.spawner`, `InnerSpawnContext` (`session.py:266`) | `inner/spawn.py`, `inner/tasks.py:353` | `domain.l4` imported by 7 files outside `inner/` |
| every ledger line | `append_record(` 50 sites, 17 files; `CampaignStore.append` 16 sites | `ledger.py:67` | one appender, two doors |

Seen in passing: `entry.py:88 declare_run_stop` builds `StopSpend` from five reads (Money's view, built in Runs); `cycle.session = …` at `origin.py:178`, `entry.py:220`, though the runner "writes only spans".

## 2. The end state

- **Events** (all exist, none reshaped): `RunWiringRecord`, `StandingBudgetRecord`, `RunPhaseRecord`,
  `PhaseRecord`, `RoundEnteredRecord`, `RoundProposedRecord`, `SampleStarted/ScoredRecord`, `DecisionRecord`,
  `RoundClosedRecord`, `CycleMinted/SupersededRecord`, `SpawnedRecord`, `CycleFinalRecord`.
- **Fold:** `CycleState` stays the one fold and gains one view, `Seat`: the closes, the last close's
  `OptimizerState` (population, slices), the next round's banked walk and number, `human_intervened`, the
  limits. `Seat` replaces `Cycle`'s mutable half and all of `SessionState`. The six caches of § 1 stay, as
  the worker's memo keyed by the last close's offset: never state, never read by a resume.
- **The join that is not a fold.** A `Round` is a close plus graded rows, read from the archive under the
  run's scorer (`scoring/closed_rounds.py::_with_rows`): an application view over Records, and it stays. Live,
  the walk hands its sheets to the same `RoundClosedRecord.read_back`, so nothing is regraded per round.
- **The round** is `walk(seat, plan, ports) -> records`. Its scratch (`drew`, `walks`, pending outputs and
  decisions, the uncrowned result) rides `RoundContext` and dies with it; only a record crosses a round.
- **Resume is the loop's first iteration:** `Seat.of(fold, rows)`. A mint, a resume, a rewind and a fork child
  differ only in what the fold holds. The divergence check stays as a pure guard,
  `divergence(seat, mode) -> ReplayMismatch | None`, answered by a fork command or a refusal.
- **Commands and the worker.** `START_RUN`, `FORK_CYCLE`, `MINT_CAMPAIGN` and the head-to-head mint follow
  design-host's order: `LaunchAsked`, Money's `Held`, the mint, `LaunchLanded {job_id, hop}`; a refusal before
  the mint mints nothing, as today. Runs names no event of its own. The worker's one entry is
  `runner/entry.py::run(hop, mode, budget, account, sink)`: it opens the ports, appends `Running`, loops,
  appends the stop. Detached, inline, embedded and inner differ in who awaits it.
- **L4.** An inner run is `run(...)` on an account descended into its spawner's cycle (`Workspace.descend`,
  design-accounts); sandbox, pause chain and nested hold derive from `account.inside`. `inner/spawn.py` is the
  `promptpotter` connector's send: resolve the cell, file the command, await the result, read proxies.
- **Views** unchanged: `CycleView`, `RunStanding`, `CycleResult`, the round file, the dashboard.
- **Owner:** one fact, one clause of `CycleState`. **Imports:** `_LADDER`'s order as it is; `runner/` stops
  importing `jobs/launcher/` and `initialization/stages.py`, and `session.py` stops importing `domain.l4`.

| Package | Becomes |
|---|---|
| `runner/` | the worker: `entry.py::run` (one def for five), `loop.py`, `round.py`, `measure.py` |
| `bench/` | `cycle.py` = the frozen seat + `RoundContext`; `resume.py` = the divergence guard; `fork.py` = the fork handler's two appends; `line.py`, `held_out.py`, `node_context.py` stay |
| `initialization/` | `mint.py` = the mint handler; `open_cycle.py` + `wiring.py` = the worker's port opening; `stages.py` goes |
| `scoring/` | unchanged: the one gateway and the round join |
| `inner/` | `spawn.py` = the connector's send; `tasks.py` the panel law; `transcript.py` a view |

## 3. Boundaries

| Piece | Crosses | Type |
|---|---|---|
| Host | → Runs: the landed launch and who holds a cycle (design-host § boundary). Runs → Host: nothing called; the worker is the lease and its stop stays the cycle ledger's. Host's H4 owns `JobSpec`, `run_job` and `queued_launch.py` | `job_id`, `CycleHop`, `BoxView.holder_of` |
| Money | → Runs: the admission's grant; per send a hold and its price; the position. Runs → Money: a send's ask and outcome. Rounds and wall clock stay Runs' `StandingBudgetRecord` (design-money). `StopSpend` becomes Money's view | `HeldBudget`, `Budget`, `SendOutcome` |
| Accounts | → Runs: the opened account, sandboxable by descent; the bank a cycle drew | `Workspace`, `Bank`, `BankPartition` |
| Pipelines | → Runs: the target's resolution and the optimizer's roles. **The loop's side of the contract.** (a) The loop owns role order (`RoundPlan`: initialize, draw, propose, race, select, survive, adapt, act), the phase brackets, the crown gate and the close. (b) It calls each role with `BenchContext(ctx, member)` and offers reads only by `CycleRead` kind the member `sees`. (c) Every effect is the loop's own door: cells bought (`Parent.measure`, through the gateway), LLM calls (`Calls.ask`, through `llm_call`), a fork or re-election asked (`Lineage.branch_round`, `reelected`), a ledger line now (`record`, `Replay.decide`), and state banked at the close (`put` a `StateSlice`, `emit` a `RoundOutput`). (d) A node holds nothing between calls but declared slices, and never the `Cycle`, a store or another node: that is what makes the seat a fold | `Resolution`, `RoundPlan`, `NodeContext`, `OptimizerState` |
| Records | Runs → Records: lines through the scope's door only (`append_record`); the named-cycle door (`CampaignStore.append`) is a command handler's. Records → Runs: the fold and archive rows | `CycleRecord`, `StandingRounds`, `MeasuredCell` |
| Control | → Runs: the launch commands and the loop's inbox (`CommandBook.controls`, design-control). Runs → Control: the answer and the views | `RunMode`, `Controls`, `LaunchedEffect`, `CycleView` |

## 4. Deletions (lines by def span at `adfdae41d`; `stages.py` at `e88298469`)

- `bench/cycle.py`: `replay_priors` 13, `restate_rounds` 7, `lay` 4, `unwind_unclosed` 6, `absorb_round` 2,
  `seat_walk` 5, `_seated`, `_rounds_version` and three memos ~25, `SliceMap.put/seat` 13.
- `session.py`: `SessionState` 12, `LaunchSpan.held/run_budget/lay_budget` 12, the four inner-spawn defs 60.
- `runner/entry.py`: `run_watched` 10, `run_held` 12, `_run_opened` 20, `run_optimization` 29, `open_line` 10,
  `_cut_rebase_fork` 34 (one `run` and one fork append return ~60).
- `open_cycle.py`: `_rebased`, `onto_fork` 27, `open_line_cycle`, `close_init` 55 (the open returns ~40).
  `stages.py`: `HeldLaunch`, `run_each`, `Launched` 59, `held/handed/run_here/launched` ~35.
- `bench/resume.py:175-236` 62 (the guard returns ~25); `opening.py::ForkCut` 24; `run_handles.py::Spawner` 7;
  `inner/spawn.py::_open_seat`, `_run_inner_campaign` 70 (return ~30).
- **Net: about −350 package lines `[U: spans less estimated returns]`.** The yield is one holder per fact and
  one entry, not the lines.

## 5. Data

- **Survivors:** none of Runs'. `JobSpec` is a stdin wire (`held.py:67` → `entry.py:466`), never a file; the
  job file is Host's `domain/job.py::Job`, and no Runs link moves its shape.
- **Wiped:** nothing; no `CycleRecord` is added, removed or reshaped. **Unaffected:** every ledger, round
  file, dashboard, the archive and the caches.

## 6. The falsifier

- `tests/test_archive.py`: `a_resume_rewinding_that_halts_on_a_divergence…`, `a_reentered_rounds_arm_folds_only_its_new_walk`, `an_uncrowned_rerun_of_a_rewound_round…`, `a_fork_that_raises_past_its_cut_before_its_take_leaves_no_stub`, `a_forks_own_ledger_displaces…`, `a_resume_takes_the_origin_the_gate_halted…`, `an_inner_run_hangs_on_the_arm_its_spawn_record_names…`.
- `tests/test_identity.py`: `an_l4_seat_declares_through_the_door_every_campaign_takes`, `a_pause_filed_while_a_launch_claims_or_folds_its_cycle…`, `an_embedded_launch_is_filed_as_its_command`, `every_resume_door_refuses_a_campaign_whose_connector_moved`.
- Every offline leg UNMOVED; the ones that bind: `resumed/`, `pressed-resumed/`, `skipped-resumed/`,
  `potter/bench-paused/`, `potter/arrived/`, `diverged/`, `rebased/`, `gated/`, `interrupted*/`, `l4/`,
  `controlled/`. Digests equal: `estimator` and every `treatment:<manifest>`.
- New probe: `git grep -cE "^\s*(cycle|self)\.(_rounds|population|slices|session) = " -- promptpotter/application` == 0.

## 7. The links (a chain, in this order; each one commit, gate-green, every leg UNMOVED)

| # | Link | Defs that go | Files owned | Done when (`git grep -c` = 0) | Diff. | Easier after |
|---|---|---|---|---|---|---|
| R1 | The entered round and the human act read the fold | `SessionState.resumed_from_round`, `.human_intervened`, `open_cycle.py::_next_round` | `session.py`, `open_cycle.py`, `domain/cycle_state.py`, 9 readers | `state\.(resumed_from_round\|human_intervened)\|def _next_round` | 3 (a rewind is written after the divergence decision, so the fold must answer before and after it) | none |
| R2 | The scorer is seated once on a frozen session | `SessionState`, `.scoring`, `.filed_basis`; `RoundFileProjection` takes a `Scorer` | `session.py`, `scoring_scope.py`, `closed_rounds.py`, `origin.py`, `scoring/walk.py` | `SessionState` | 3 (the origin's scoring lock replaces the session) | R1 |
| R3 | A round's open work rides its `RoundContext` | `Cycle.outputs`, `.pending_decisions`, `absorb_round`, `lay`, `unwind_unclosed`, `_seated` | `bench/cycle.py`, `bench/node_context.py`, `runner/round.py`, `runner/measure.py` | `absorb_round\|unwind_unclosed\|\.lay\(\|pending_decisions` | 4 (a member may read the uncrowned round through `Lineage.rounds` `[U]`) | Pipelines' race/gate node (fewer members to move) |
| R4 | The seat is a view of the fold | `Cycle`'s mutable fields, `restate_rounds`, `replay_priors`, `seat_walk`, `SliceMap.put/seat`, the version memos | `bench/cycle.py`, `domain/cycle_state.py`, `bench/resume.py` | `restate_rounds\|replay_priors\|seat_walk\|_rounds_version` | 5 (the seat must stay incremental: time `resumed/` and `l4/` before and after) | R3 |
| R5 | Resume is the first iteration | `resume_with_divergence_check`, `_branch`, `open_line`, `open_line_cycle`, `close_init` | `bench/resume.py`, `open_cycle.py`, `runner/{entry,loop}.py` | `resume_with_divergence_check\|open_line\|close_init` | 3 | R4 |
| R6 | One worker entry | `run_held`, `run_watched`, `_run_opened`, `run_optimization`, `HeldLaunch`, `Launched`, `run_each`, `LaunchRequest.open` as a run's route | `runner/entry.py`, `stages.py`, `commands/launching.py`, `embedded_run.py`, `queued_launch.py`, `inner/spawn.py`, `presentation/cli/commands/launch.py` | `HeldLaunch\|run_held\|run_watched\|\bLaunched\b` | 5 | Host H3 and H4 first (H4 takes `run_job` and `JobSpec` out of the same `entry.py`: one chain, H4 then R6); Money's holds link; Control K7 |
| R7 | A fork is its two records | `ForkCut`, `onto_fork`, `_rebased`, `_cut_rebase_fork` | `bench/fork.py`, `jobs/launcher/opening.py`, `open_cycle.py`, `runner/entry.py` | `ForkCut\|onto_fork` | 4 (an untaken cut's withdraw must still leave no stub) | R5, R6 |
| R8 | L4 is the same run, descended | `Spawner`, `LaunchSpan.spawner`, `InnerSpawnContext`, `inner_spawn_of`, `retarget_inner_spawn`, `_open_seat` | `session.py`, `domain/run_handles.py`, `inner/`, `scoring_scope.py`, `open_cycle.py` | `Spawner\|InnerSpawnContext\|inner_spawn` | 4 | R6; Accounts' `Workspace.descend`; Money's nested hold |
| R9 | The run's budget reads the fold | `LaunchSpan.held`, `run_budget`, `lay_budget`, `loop.py::round_bounds` | `session.py`, `runner/loop.py`, `open_cycle.py` | `lay_budget\|run_budget\(` | 2 | fork 3 decided; Money's `HeldBudget.holds` |

**How R6 passes where b12's link 4 stopped.** The two closing stacks collided because the admitter held an opened `Session` for the runner. In R6 the admitter opens nothing for the run, so the only stack is the worker's `[U: the collision is read from the handoff note, not the code]`. `relaunched` already builds its answer from `LaunchedEffect.launches` (`launching.py:282-303` at `e88298469`), which becomes every handler's answer.

## 8. Forks for the operator

1. **Does an inline run open its ports twice?** A mint opens a session to plan the cycle; under R6 the worker
   opens again, as the detached route already does. *Recommend* yes, uniformly, after timing `init_services`
   on the CLI path `[U: not timed]`; if it costs too much, the mint hands its `PipelineRead` as data.
2. **Who lands the worker entry:** Host's H4 and R6 both rewrite `runner/entry.py`. *Recommend* one chain,
   H4 then R6, with `application/worker.py` (Host) calling `runner/entry.py::run` (Runs) and nothing else.
3. **R9 reverses `adfdae41d`** ("a run's budget rides its span"). *Recommend* R9, last and droppable: the span
   re-reads the ledger every round already (`loop.py:26`), so the span is the copy.
4. **A crash mid-round** re-walks the round from its banked proposal, its paid cells replayed from the archive. *Recommend* keep: no per-cell seat event. The two append doors are Records' call `[U: no Records design]`.
