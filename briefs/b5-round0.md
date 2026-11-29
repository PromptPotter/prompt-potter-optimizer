# b5-round0: round 0 is a round, walked by `execute_round` under check-in's plan (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/b5-shared.md`.

**BASE.** `origin/base/w-wave4` at `46e9c3f5b`. b5-scope and b5-dataset run beside you. The regions they own in
files you also touch are named under **Shared**.

Paths are under `promptpotter/application/` unless they start with `domain/` or `tests/`.

**The rule (operator).** The origin differs from a candidate round only in values, acts and language, never in
layers. Decided 11-29: a halted origin gate leaves round 0 UNCLOSED, and `resume` re-enters it the way it
re-enters a candidate round with holes.

**Why.** Round 0 has its own layer.
- `runner/loop.py` spends 100 of its 203 lines on it: `open_origin_round` 48, `walk_round_zero` 28,
  `bench_line_origin` 18, `pass_origin_gate` 3, `origin_gate_passed` 3.
- The bench repeats it in `bench/cycle.py::_origin_round` 26, `::seat_origin` 14, `::reopen_origin` 9 and
  `::origin_cells` 3; `bench/node_context.py::walk_origin` 11; and `runner/round.py::emit_origin_round` 8.
- Nineteen `round == 0` tests and seven other spellings steer by it.

The walk is already the same call: `walk_origin` and the reference read at `runner/measure.py:373` are both
`measure_as_parent(...)`, differing only in the role.

**Design.** Read `briefs/r0-design.md`, published beside this brief. It was read at `5442906bd`, so re-find
each cite by def. The cites at this BASE are:
- `RoundPlan` is `optimizer_manifest.py:132`, not `optimizer_contract.py`.
- In `runner/round.py`: `run_init` :174, `_round_result` :216, `_panel_gate` :281, `_crowned` :439,
  `execute_round` :466, `emit_origin_round` :486, `close_round` :503, `post_round` :532.
- `initialization/open_cycle.py::_next_round` :272-275, and its `replays` :355.

Two forks are DECIDED; build them as stated.
- **The gate is an act, so it is a plan slot (r0-design § 5.4-5).** `RoundPlan` gains three slots, each
  defaulting to the optimizer's value:
  - the reference read's role (`PARENT`);
  - the crown gate (`_panel_gate`);
  - the post-close verify (`verify_on_saturation`).

  Check-in's plan holds `ORIGIN`, the origin gate and the noise floor. The two gates read different facts:
  the origin gate reads `DegradationHealth` and a `GateMode`, and the panel gate reads holes. Only the origin
  gate passes a resumed stop: `loop.py:132-139` banks `OriginGatePass(by="resume")`, and the panel gate has no
  such pass. Never merge the two gates.

  `run_stop.py::origin_gate_tripped`, `pass_origin_gate` and `origin_gate_passed` become the body of check-in's
  gate. Move them; do not copy them. `results_health.py`'s `is_origin` stays a value: `head_health` feeds it
  from the head's `MeasurementRole`, never from a round number.
- **The seat stays at INIT's exit (r0-design forks P, 1 and 7).** Keep `origin.py::seat_campaign_origin`,
  `CampaignOrigin`, `standing_origin` and `try_inherit_fork_origin`. Their readers are the INIT preflight's
  `framing` (`open_cycle.py::_enter_init`) and `InitClosed.origin_fitness`, and the seat is round 0's parent.
  The seat is `Cycle.seat`. `rounds` is the closes laid over it by round number.

Check-in's plan lives in `origin.py`. It is built from bench members, on the `OPERATOR_SEAT` precedent:
- a sampler holding today's draw rule, `loop.py:156-169`;
- a lead proposer that adds no arm;
- no eliminator;
- an `Adopt` selector;
- the origin gate, whose approval opens the line's bench (`bench_line_origin`'s body, moved);
- the noise floor.

`origin.py` is rank A6 and `bench/` is A5, so `open_line_cycle` hands check-in's plan to `Cycle.start`. Check
your plan against r0-design's honesty test: it runs at any round number, because it reads only the line's
standing head and the pool.

**Links.** Each link is one commit. Link 2 needs link 1; links 3 and 4 need link 2.
1. **`Cycle.plan`.** The round's author writes it: check-in's plan at `Cycle.start`, the optimizer's at
   `close_round` and `replay_priors`. `execute_round` reads `cycle.plan` wherever it reads
   `cycle.optimizer.plan` today, and `measure.py` takes the role from the plan.
2. **The loop starts at round 0, and the layer goes.**
   - `_next_round` answers 0 on a line with no close.
   - `run_round_loop` calls `run_init`, re-opens the bench where the launch replays closes (the `replays`
     value), and starts at `resumed_from_round` with `clean_rounds = resumed_from_round - 1`.
   - A tripped origin gate stops inside `execute_round` before the close, so round 0 stays unclosed (G).
   - `replay_priors([])` re-seats, which replaces `reopen_origin`, so `bench/resume.py:220-223` becomes one call.
   - Delete the old code below and re-point the `origin_round` readers: a reader of the individual reads
     `cycle.seat`, and a reader of its rows reads `cycle.rounds[0]`.
3. **Each branch and spelling below** is deleted or becomes a value read. For each one, say which in the report.
   - **Layer branches:** `bench/cycle.py:315` (`closed_rounds`); `bench/resume.py:222`;
     `scoring/round_analysis.py:68-69` (feed the head's role); `mask/divergence.py:74,91` (the round has no
     proposed arm); `optimizers/potter/dispatch/facade.py:315`.
   - **Spellings:** `loop.py:112` `resumed_from_round > 1` (it becomes the `replays` value); `loop.py:157-160`
     `at_offset` and `!= [0]`; `open_cycle.py:275` `1 if last is None`; `cycle.py:256` `_rounds[1:]`;
     `cycle.py:271` `last.round and`.
   - `CampaignPhase.ORIGIN` at `node_context.py:166` stays only as the value of check-in's plan.
   - **Value reads that stay, named:** `bench/difficulty.py:253`, `domain/round.py:239`,
     `evidence/ab_replay.py:91`, `origin_listing.py:139`, `hierarchy_subtree.py:434`, `domain/arms.py:31`,
     `domain/results_health.py:458`, `domain/command_payloads.py:435`, `optimizers/potter/members.py:274`.
4. **The members' round-0 guards:** `optimizers/capo/members.py:233,417` and
   `optimizers/variation/members.py:195`. If round 0's close no longer calls the member, delete the guard.
   Otherwise rewrite it as `if not round_result.proposed`. Either way, round 0's document holds no optimizer
   fact it did not hold before, so this link re-keys nothing. Show that it does not.

**Old code. Each item reaches 0 by def:**
- `loop.py::open_origin_round` and `walk_round_zero` (whose call is `tests/factories.py:677`) and
  `bench_line_origin`;
- `round.py::emit_origin_round`;
- `node_context.py::walk_origin`;
- `cycle.py::_origin_round`, `seat_origin`, `reopen_origin` and `origin_cells`.

`run_init` stays: it is INIT's act. `bench/line.py::bench_origin` stays: the `held-out` verb calls it.

**Data: a RUN wipe, and a certain re-key.**
- Round 0 gains `RoundEnteredRecord(0)`, `PROPOSE` and `SELECT` brackets, and `Election.parent =
  RoundArm(0, origin)`. So `round_document_digest(round 0)` moves, and with it round 1's `consumed`. Name both,
  old → new, per leg.
- **Expected moves (r0-design class a):**
  - round 0's ORIGIN enter record gains `MeasureOpened`;
  - round 0's origin-panel lead becomes a `SAME_INDIVIDUAL` read pair;
  - `reserve_selection_pass` and the loop's `budget_stop` now run after round 0, which shows only where a
    ceiling binds inside round 0;
  - `InitClosed` and `CycleFinal` read `resumed_from_round` 0 on a fresh launch;
  - a gate halt files no `RoundClosedRecord(0)` and no `CycleFinal.origin`;
  - a plain resume no longer repairs a closed, ungated origin's holes.
- **Stop and report**, before you push, if any of these happens:
  - any selection or any round-1 proposal moves on any leg;
  - potter's prompt moves on any leg (`facade.py:315` feeds it);
  - the origin's cell set or score moves;
  - a member must change beyond link 4;
  - `scripts/offline_run.py`'s `run_gated` stops holding its verdict, one `resume` pass, each lost cell
    re-sent once, and no fork.

**Owns:**
- `runner/loop.py`, `runner/round.py` and `runner/measure.py`;
- `bench/cycle.py` and `bench/resume.py`, plus `bench/node_context.py::walk_origin` and its phase read;
- `origin.py` and `run_stop.py`;
- `optimizer_manifest.py::RoundPlan`;
- `scoring/round_analysis.py::head_health`, and `domain/results_health.py` (the role feed only);
- `mask/divergence.py`, `mask/load.py:228`, and `domain/round.py`'s `Election.parent` description;
- the member and facade lines of links 3 and 4;
- `tests/factories.py:670-677`;
- round 0's new brackets in its projection readers: `views/readout.py`, `domain/dashboard_fold.py`'s
  `live_dashboard` fold and `domain/records/rounds.py`.

**Shared (regions by def):**
- `runner/entry.py`: yours is `_run_line`'s call site; b5-scope owns `launch_scope`.
- `initialization/open_cycle.py`: yours are `_next_round`, `open_line_cycle` and the
  `PreparedRun.origin`/`resumed_ending` reads; b5-scope owns `arm_run_controls`.
- `bench/node_context.py`: b5-scope owns `_context`'s `LLMCallContext` build.

Not yours: `initialization/{mint,stages,wiring}.py`, `datasets/**` (b5-dataset); `infrastructure/run_scope.py`,
`llm/send_pacing.py`, `bench/llm_call.py` (b5-scope).

**Done when** (each fails at BASE; today's count is in brackets):
- `git grep -nwE "open_origin_round|walk_round_zero|bench_line_origin|emit_origin_round|walk_origin|_origin_round|seat_origin|reopen_origin|origin_cells" -- promptpotter/application tests | wc -l`
  is 0 [34].
- `git grep -nE "round_num == 0|round == 0" -- promptpotter/application/bench/cycle.py promptpotter/application/bench/resume.py promptpotter/application/scoring/round_analysis.py promptpotter/application/mask/divergence.py promptpotter/application/optimizers`
  is empty [10].
- `git grep -nE "resumed_from_round > 1|!= \[0\]|1 if last is None|_rounds\[1:\]|last\.round and" -- promptpotter`
  is empty [5].
- **Sizes** [now]:
  - `loop.py` ≤ 110 [203], `cycle.py` ≤ 470 [504], `node_context.py` ≤ 755 [766], `resume.py` ≤ 236 [239];
  - `open_cycle.py` ≤ 395 [401], `round.py` ≤ 560 [552], `measure.py` ≤ 625 [618];
  - `origin.py` ≤ 300 [243]: check-in's plan, of which name the lines moved from the deleted defs;
  - `run_stop.py`, `round_analysis.py`, `divergence.py` and `results_health.py` ≤ today's size;
  - `RoundPlan` grows by at most 12;
  - those twelve files together ≤ 4,560 [4,638].
- The six behaviour digests are unmoved, or each move is the named round-0 re-key. `run_gated` holds. The full
  gate is green.

**Report extra:**
- the re-key per leg, old → new;
- each expected move above, seen or not;
- every link-3 item, deleted or kept as a value.
