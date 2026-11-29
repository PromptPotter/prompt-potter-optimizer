# r0-design: can round 0 walk `execute_round` under the rule? (read at `5442906bd`, nothing run)

Paths are under `promptpotter/application/` unless they start with `domain/`.

## 1. Verdict

**Buildable, with one operator decision.** Decision: *may an origin the gate halts stay UNCLOSED (unwound like a holed candidate round and re-entered on resume), which also ends the re-walk of a closed origin's holes on a plain resume?*

Why the rest needs no decision:

- **The origin walk already is the candidate round's reference read.** `bench/node_context.py:166-172` (`walk_origin`) and `runner/measure.py:373-375` are the same call, `measure_as_parent(ctx, cycle.parent, cycle.parent_point, cells, role=…)`. Only the role differs (`ORIGIN` / `PARENT`). Round 0 is a round with no arms, whose reference read is its measurement.
- **The parent is never `None`.** Check-in's seat is already an election: `bench/cycle.py:171` seats `rounds[0]` as `ADOPTED` before any walk (`cycle.py:95-101`), so `cycle.parent` is the origin at round 0. wr3's 28 member errors come from making the face optional; nothing needs that.
- **Members are never asked.** The three slots hold the bench's own members for the origin. They are built holding the seat and never call `ctx.knobs` or `ctx.read`, so `BenchContext` resolves nothing by manifest name (`node_context.py:701-719`; its constructor only stores). `OPERATOR_SEAT` (`optimizer_contract.py:972`) is the precedent for a bench-owned member class, though it has no `propose`: check-in's lead is new code.

**Value or disguised branch?** A value, on one condition: the slots are WRITTEN by the act that authors the round and READ blind by the walk.

- The rule itself allows a different author and a different gate ("acts"). A different author can only be spelled as a test at the reader or a write by the author. The write is the value.
- The code already spells authorship this way: gate `author` puts the operator's seat in the proposers' place (`optimizer_contract.py:583-584`), and "an answer already banked against this parent IS the round's arms" (`runner/round.py:139-145`).
- Carrier: a `Cycle.plan` field. `Cycle.start` (check-in's seat) writes check-in's plan; `close_round` and `replay_priors` write the optimizer's. `execute_round` reads `cycle.plan` where it reads `cycle.optimizer.plan` today (`round.py:206,404,412,433,461,469`; `measure.py` takes them as arguments).
- What stays banned and is avoided: the three chains' shapes all evaluate a predicate inside the walk (13 state reads; `parent is None` in members; "no election" in `execute_round`). The walk here has none. Its test of honesty: check-in's plan must run at any round number. It does: it reads only the line's standing head and the pool.
- **One launch-level test survives, and the operator should see it.** A launch that replays closed rounds re-opens the line's bench before its first round (today `loop.py:112-114`, spelled `resumed_from_round > 1`). Its truth is "this launch's first round is not round 0". It is a fact of the launch, not of a round: the same `replays` value already gates the replay of every closed round (`initialization/open_cycle.py:379-390`). Its clean home is that existing `if replays`, in wr3-launch's file; until then it sits at the head of `run_round_loop`.
- Two more reads are states, not identity: `lock_criterion` acts where the config still declares dials (`origin.py:61-62`), and the floor skips an origin holding an `OriginGatePass` (`loop.py:201-203`).

Nothing here was run. By reading, a zero-arm pass is handled: `scoring/turns.py:62-65` (`_dearest` on none) and `:371-382` (walks with no row). Round 0's document is not byte-equal to today's: rows P and R name what moves.

## 2. Forks

Class: (a) named expected move; (b) held unmoved by a named state; (c) operator's call.

| # | Fork | Decided answer | Evidence | Class |
|---|---|---|---|---|
| P | Parent | Stays required on the face. The seat is the parent; `MeasuredRound.parent` is the origin's own read. One `MeasuredRound` type. `Election.parent` at round 0 becomes `RoundArm(0, origin)`, which `line_reference` already answers with no edit; keeping `None` needs a test. Readers: potter's election line is unmoved (round 0 takes the `picked` branch, `optimizers/potter/dispatch/injections/layer_state.py:325-335`); the mask view's bar at round 0 becomes the origin's own rows (`mask/load.py:228-229`). | `cycle.py:171,330-338`; `node_context.py:166-172`; `round.py:224-232`; `domain/run_standing.py:149-160` | (b) for the face: the seat stands as `rounds[0]`. (a) for `Election.parent` |
| 1 | Init reads round 0 before its walk | `run_init` stays INIT's act, called once before the loop. Under the decision a gate-halted origin never closed, so the resume builds the same unmeasured seat and init reads the same rows. | `round.py:174-179`; `node_context.py:450-456`; `origin.py:143-152,228-242` | (b) no close stands, so the seat is rebuilt as on the first launch |
| 2 | Pass kind | One value on the plan: the reference read's role. One reader, `measure.py:374`. The phase bracket reads the same value (`ORIGIN` / `MEASURE`). `Proposals.arms` and `_walk_population` keep `PANEL`: the origin round walks no arm through them. Round 0's bracket gains a `MeasureOpened` act. | `node_context.py:165,171`; `round.py:415-428`; `domain/pass_kinds.py:68-70` | (a) one act added to the `ORIGIN` enter record |
| 3 | Order of the acts | Unmoved. The origin gate sits in the panel gate's slot (`_crowned`, before the absorb). Its approval opens the line's bench, so the order stays gate, bench, close, floor, and the close's outlay does not move. A launch that replays closed rounds re-opens the bench once before its first round. | `loop.py:116-140,112-114`; `round.py:439-447,513-518`; `initialization/open_cycle.py:379-381` | (b) the `replays` state; the halt itself is (c) |
| 4 | `post_round` at round 0 | The post-close verification pass is a plan slot: saturation verify for the optimizer, the noise floor for check-in (both `VERIFY`-phase passes on the round's head). The floor skips an overridden origin by the banked `OriginGatePass`. `standing_tripped` reads no stop at round 0. `reserve_selection_pass` and the loop's `budget_stop` newly run after round 0. | `round.py:532-552`; `loop.py:125-129,79,201-203`; `run_stop.py:155-159`; `bench/line.py:638-666` | (b) for verify and standing; (a) for the two money reads, visible only where a ceiling binds inside round 0 |
| 5 | Panel gate at round 0 | The crown gate is a plan slot. Check-in's holds the origin gate, so no `PanelCoverage` is filed at round 0. | `round.py:281-287,445`; `run_stop.py:119-122` | (b) the slot's value |
| 6 | `_next_round` | Answers 0 on a line with no close. The loop starts `clean_rounds` at `resumed_from_round - 1`, so round 0 counts toward no cap or step pause. `jobs/holds.py:494` keeps its value. `InitClosed.resumed_from_round` and `CycleFinal.resumed_from_round` read 0 on a fresh launch, and a `RoundEnteredRecord(round=0)` is new. | `open_cycle.py:296-299,417`; `loop.py:52-53,69-73`; `jobs/holds.py:494` | (a) three RUN-record values |
| 7 | `InitClosed.origin_fitness` | Unmoved: the seat stands at INIT's exit as today. It reads `None` on the resume of a gate halt, because that origin never closed. | `open_cycle.py:413`; `cycle.py:171` | (b); the resume value is (a) under the decision |
| G | Gate halt (the decision) | Halted origin is unwound, not closed. Resume re-enters round 0: the archive replays held cells and re-sends holes. `walk_round_zero`'s closed-origin branch and `reopen_origin` go. Lost: `RoundClosedRecord(0)` and `CycleFinal.origin` at the halt, and the hole repair of a closed, ungated origin on a plain resume. The `run_gated` checks (`scripts/offline_run.py:1100-1160`) still hold: verdict, one `resume` pass, each lost cell re-sent once, no fork. | `loop.py:117-140,157-162`; `bench/resume.py:220-223`; `round.py:444-446` | (c) |
| R | Records round 0 newly files | `PROPOSE` and `SELECT` brackets. Round 0's `ProposeOpened` carries `node` the check-in seat's name, `arms` 0 (its `opening`), `model` null, `parent_round` 0. That needs `RoundWalk.proposer` to answer the lead where no llm node walks (it raises today, `optimizer_contract.py:604-606`) and a model read that answers none for a node the manifest lacks (`round.py:313`). Round 0's origin-panel lead becomes a read pair marked `SAME_INDIVIDUAL` instead of `UnreadPair`. With row P this re-keys `round_document_digest(round 0)` and so round 1's `consumed`. | `round.py:290-333,471,443`; `measure.py:237-238` against `cycle.py:104`; `domain/phase_acts.py:331-344` | (a) |

What each of the unmoved set rests on:

- **Origin's cell set and score:** the draw is a bench sampler holding today's rule (`loop.py:156-169`): the seat's held cells, else the first `sp_budget_origin` of the search split (`datasets/loaders.py:57-61`). The read is the same call. `lock_criterion` runs on the reference read where the config still declares dials (`origin.py:61-62`): a state, true at no later round.
- **Gate's verdict on the `wounded` leg:** every offline leg runs `origin_gate="off"` (`scripts/offline_run.py:401`), and its wounds are optimizer LLM calls. So that leg exercises the panel gate on candidate rounds, which is the slot's unchanged default, and an origin gate that approves. The strict origin gate is `run_gated`'s alone (`offline_run.py:1100,3034`), covered in row G.
- **Bench pass:** `bench_origin` is untouched; only its caller moves into the gate's approval.
- **Round 1's proposals and later decisions:** no member is called at round 0, so gepa's `ParetoSet` (`optimizers/gepa/members.py:181`) and levi's calibration (`optimizers/levi/members.py:412-417`) stay on round 1. The population stays empty (`Adopt` ranks nothing), so round 1 still seeds (`optimizer_manifest.py:162-168`).
- **No fork can only be answered by moving one of them**, except G's lost repair of a closed, ungated origin, which moves that origin's score on a plain resume. That is inside the decision.

## 3. Span

| Deleted (lines at base, by def) | |
|---|---|
| `loop.py::open_origin_round` 96-143 | 48 |
| `loop.py::walk_round_zero` 146-173 | 28 |
| `loop.py::bench_line_origin` 176-193 | 18 |
| `round.py::emit_origin_round` 486-493 | 8 |
| `node_context.py::walk_origin` 162-172 | 11 |
| `cycle.py::_origin_round` 81-106 | 26 |
| `cycle.py::origin_round` 193-195, `::origin_cells` 197-199 | 6 |
| `cycle.py::seat_origin` 245-258, `::reopen_origin` 274-282 | 23 |
| callers, imports, docstrings (`loop.py:1-3,9-18`, `entry.py:304-306`, `resume.py:220-223`) | ~11 |
| `bench/line.py::bench_origin` 775-817 | 0: it stays, the `held-out` verb calls it (`commands/measuring.py:135`) |
| **Total** | **~179** |

| Added (estimate) | |
|---|---|
| Check-in's plan in `origin.py`: sealed draw 15, seat proposer 8, `Adopt` selector 10, origin gate 16, bench opening 14 (moved), floor slot 6, constructor 12 | ~81 |
| `Cycle`: seat field and its round through `ended_on` 12, `plan` field and its two writes 4, absorb by round number over the seat 6 | ~22 |
| `RoundPlan` slots (role, crown gate, verify) with defaults, contract widenings | ~10 |
| `round.py` / `measure.py`: gate and verify slot calls, phase and role values, lock call, round 0's `ProposeOpened` reads | ~16 |
| `loop.py`: start at 0, `resumed_ending`, `run_init`, bench re-open on replay | ~8 |
| **Total** | **~137**, before row R's three projection readers (uncounted) |

**Net ≈ −40 before the projection readers; expect ≈ 0 once they land.** r0-round's "≈ 0" holds: this is no shrink arc. Its figure was worse because it set 13 gates against the four runner defs (110 lines); slots replace the gates, and the bench-side defs add ~70 deleted lines. The ~35 `origin_round` references are re-pointed at net 0: readers of the individual read `cycle.seat`, readers of its rows read `cycle.rounds[0]`.

## 4. Files the build touches

| File | Change | Parallel edit |
|---|---|---|
| `runner/loop.py` | three defs go; loop starts at round 0 | none |
| `runner/round.py` | `emit_origin_round` goes; plan reads, gate and verify slots | none |
| `runner/measure.py` | role value at `:374`, lock call | none |
| `runner/entry.py` | `:304-306` call site; `:155` origin read | **wr3-launch** (launch region) |
| `initialization/open_cycle.py` | `_next_round` `:296-299`; `:413` origin read | **wr3-launch** |
| `bench/cycle.py`, `bench/node_context.py`, `bench/resume.py` | the bench-side defs; `resume.py:220` test goes | none |
| `bench/line.py` | `:652` origin read only | none |
| `origin.py`, `optimizer_manifest.py`, `optimizer_contract.py` | check-in's plan; `RoundPlan` slots; `Selection.ending` and `verdict_reason` widened | none |
| `evidence/head_to_head.py` | no edit (its `origin_round` is a local) | none |
| `views/readout.py:268`, `infrastructure/projections/live_dashboard.py:356`, `domain/records/rounds.py:66` | read round 0's new `PROPOSE` / `SELECT` brackets | **wr3-chain** (projections, narration) |
| `mask/load.py:228`, `domain/round.py:101-105` | read and describe round 0's `Election.parent` | none |
| `domain/cycle_state.py`, `jobs/**` | no edit | wr3-chain, wr3-launch |

Sequence: land after wr3-launch and wr3-chain, or hand this chain `entry.py:304-306`, `open_cycle.py:296-299` and the three projection readers by name.

## 5. The brief's design (if the decision is yes)

1. `Cycle` gains `seat: ReadArm` and `plan: RoundPlan`. `Cycle.start` builds the seat's round through `scoring/round_analysis.py::ended_on` and writes check-in's plan; `close_round` and `replay_priors` write `cycle.optimizer.plan`. `replay_priors([])` re-seats: it replaces `reopen_origin`, and `resume.py:220-223` becomes one call.
2. `rounds` is the closes laid over the seat by round number. `absorb_round` writes by number. `closed_rounds` drops its `round == 0` test (`cycle.py:315`).
3. Check-in's plan lives in `origin.py`, each member a bench member like `OPERATOR_SEAT`: a sampler holding `loop.py:156-169`'s rule; a lead proposer that adds no arm; no eliminator; `Adopt`, returning `Selection(leading=measured.parent.key, ending=ADOPTED, electable=0, verdict_reason=None, ranked=())`.
4. `RoundPlan` gains three slots with the optimizer's values as defaults: the reference read's role (`PARENT`), the crown gate (`_panel_gate`), the post-close verify (`verify_on_saturation`). Check-in's: `ORIGIN`, the origin gate, the noise floor.
5. The origin gate: tripped and unpassed raises `StopLoop(ORIGIN_GATE)`, unless the launch resumed that stop, which banks `OriginGatePass(by="resume")`. Then it opens the line's bench (`bench_line_origin`'s body).
6. `execute_round` reads `cycle.plan` everywhere. `measure.py:374` passes the plan's role; `lock_criterion` follows that read and re-seats the re-graded walk in `ctx.walks`. `_round_result` changes only its `origin_round` read. `announce_opening` names the lead where no llm node walks.
7. `run_round_loop` calls `run_init`, re-opens the bench where the launch replays closes, starts at `resumed_from_round` with `clean_rounds = resumed_from_round - 1`. `_next_round` answers 0 on no close.
8. Delete the nine old-code items of § 3. Re-point `origin_round` readers.
9. Done when: the six behaviour digests and `run_gated` hold; `git grep -nE "round_num == 0|round == 0" -- promptpotter/application/runner promptpotter/application/bench` is empty; no file under `optimizers/` changed. Stop and report if a member must change, or if round 1's proposals move.

Seen in passing, outside this arc: `scoring/round_analysis.py:68-69` tests `round == 0` for the health fold (the head's role says it); members test round 0 at `optimizers/capo/members.py:233,417`, `optimizers/variation/members.py:195`, `optimizers/potter/members.py:274`.
