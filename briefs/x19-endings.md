# x19-endings: wave 5 of the remaining roadmap (free builds)

BASE: `origin/release/next` at its tip when you start (`00bfbb4f8` or later). It carries waves 1-3 (READS through NODEUI,
LEDGER, SCHEMA, ACCT, L4MENU, ENVDOOR links 1-2, SMALL, CONN, BENCHROWS, SNIPFORK). Read
`git log --oneline -8 origin/release/next` first: each landing's body names what it changed, and a def this brief
names may have moved.
SPEC: § ENDINGS below and `common.md`; where they differ, this brief wins. A count or def marked (m) was measured at
the commit its section names; anything else is [U] until your first link re-reads it. A **Decided:** line is a
decision already made: build it, never reopen it.

## Rules
- **Read only, never widened into** (another line rewrites them): `infrastructure/holders.py`,
  `application/jobs/{holds,registry,reaper}.py`, `application/jobs/launcher/{held,opening,admission}.py`,
  `domain/{money_fold,job,command_events,spend_rollup}.py`, `domain/records/money.py`,
  `infrastructure/llm/{spend_book,pricing,reuse_cache,telemetry,wallet}.py`, `infrastructure/store/wallet_store.py`,
  `infrastructure/{backend,data_root}.py`, `infrastructure/identity/accounts.py`, `shared/identity.py`,
  `application/{command_reading,queued_launch,browser_sign_in}.py`, `application/commands/{dispatcher,launching}.py`,
  `application/initialization/stages.py`, `application/scoring/sample_measurement.py`, `application/inner/spawn.py`,
  `application/runner/entry.py`, `scoring/turns.py::_ScoringPhase.affordable`, `connectors/harbor.py`,
  `presentation/mcp/server.py`; and every money check (`preflight.py::check_cap_funds_round`,
  `refuse_arm_below_round`). If your fact needs an edit there, build the rest, and report the edit with its grep
  and the line it would change. This rule overrides "widen Owns" below.
- **`tests/{test_security,test_spend,test_identity,factories}.py`**: add your facts under a heading of your own;
  never edit an existing test or helper there. If one must change, report it with the line instead.
- **Owns is re-run at BASE.** If you must edit outside Owns, report the edit with its grep and widen Owns. Never
  leave a holder as "the open half" of a row; the owner is never fenced out.
- **The landing owns these files, so do not edit them:**
  - `scripts/complexity_ledger.py` (BASELINE)
  - `promptpotter/assets/behaviour_keys.json`, `promptpotter/assets/estimator_corpus.json`
  - `webapp/lib/api/types.generated.ts`
  - `webapp/lib/served-values.generated.ts`
  - `assets/optimizers/potter/resolved_schemas.json`
  - `docs/specs/roadmap.md`
  - `docs/specs/code-debt-cleanup.md`
  - `CHANGELOG.md`

  Name each debt row you close or file, and each citation your commit makes stale, in the report instead. This
  overrides `common.md`'s permission to edit `code-debt-cleanup.md`.
- **Tests and offline legs.** Add your facts to the test file `tests/CLAUDE.md` assigns, under a heading of your
  own, numbered after the file's last `# N.` section and with no chain id in it. A leg change in
  `scripts/offline_run.py` or `scripts/offline_world.py` is yours only where your fact needs it; name it in the report.
- **Two other chains build beside you** (UNREAD, SCORER and DBPAY, minus you). They share only these files, and each
  touches only its own defs there:

| File | Who edits what |
|---|---|
| `application/read_params.py` | UNREAD `CycleEventsParams` · SCORER `DatasetCellsParams.logged` |
| `application/maintenance/landing_key.json` | any chain whose shape moves it regenerates it; the landing keeps one |
| `tests/test_identity.py` | SCORER its four named lines only |
| `tests/test_{world_edges,scoring,connectors}.py` | each chain appends under a heading of its own |

  A "Decided (exception…)" line in § ENDINGS outranks the read-only and test rules above for exactly the lines it names.

- **No backward compatibility**, no migration, no reader of two shapes. A run-data reshape wipes; name the wipe
  and the landing key's move.
- **Honest traces:** an unobserved value is unknown (`None`), never 0, a default or a bound.
- **Public repo:** no box or desk campaign, cycle or job ids.

## Done when
- Each link's fact is red at BASE (show it) and green at your tip.
- Each named grep reaches its target.
- `scripts/gate.py --changed` and your test file are green, or each red is named with its cause. Do not run the full
  gate: `surface-ledger`, `doc-claims`, `ts-types`, `optimizer-schemas` and `offline-run`'s keys are the landing's,
  and it runs the full gate on the merged group. Known flakes: `test_security`'s parallel one and
  `webapp/e2e/cold/launch.spec.ts:34` (about 1 in 3); name them if they show.
- Equals-main against BASE: decisions per leg, UNMOVED or each move named with its cause; digests and behaviour
  keys old -> new.
- `package_lines` against BASE (+/-) per link. Justify growth line by line.

"All checks green" alone is not done.

Push `arc/x19-endings` and the report as `out/x19-endings-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § ENDINGS. Every way a run ends is reported as what happened
- **Fact**: four debt rows in `docs/specs/code-debt-cleanup.md` (read at `00bfbb4f8`: "A run that ran and kept nothing reads
  SUCCESS" l.153, "A spend halt after a round's arms are measured closes no election" l.156, "An L2 steer the selection refuses
  crashes the run" l.615, "A head-to-head with a crashed arm prints nothing and exits 0" l.798) each name a run that ENDS and is
  reported as something else: a success, an unclosed round, a crash, an exit 0. An ending is the cycle's stop or a filed refusal,
  never inferred (architecture §0: a state the system can enter but not report is the costliest bug). Re-read at `00bfbb4f8` (m):
  `git log --oneline 8089a8b29..00bfbb4f8` is 26 commits; none made a row true. The commits that touch these files and what they
  did: `34abc92fc` (a stop words its own record; `enter_round` reads a raise in its own round scope: `loop.py` l.31-43),
  `29e560e4d` (L2's steer judged where L2 writes it; it moved `steered_selection` off `select_optimizer`, which made row 3's
  refusal a bare `ValueError`), `f4bec72c6` (a refused input names its author by its type: `PayloadInvalidError` and its three
  authors), `83967b2b4` / `5a4ea7c6d` (the walk; neither touches the pass's end), `4c5875307` (the CLI's launch summary; its body
  files rows 1, 2 and 4 as standing). All four are STILL PRESENT; none DROPPED.
- **Owns** (m, at `00bfbb4f8`): `application/run_stop.py`, `application/runner/loop.py`, `domain/phases.py` (the `StopReason` enum
  l.47, `STOP_REASON_INFO` l.~545-840, `StopOutcome` l.~497), `application/scoring/turns.py::run_walks` (l.151-205) and
  `_ScoringPhase.keep_cut` (l.729), `application/optimizer_manifest.py::steered_selection` (l.1160),
  `presentation/cli/commands/launch.py::_head_to_head` (l.578-620), plus the three readers that draw a stop's mark
  (`domain/cycle_index.py` l.101, `domain/dashboard_rows.py` l.668, `domain/narration.py` l.378). Tests, add-only under a heading of
  your own numbered after each file's last `# N.` section: `tests/test_scoring.py` (link 1's rule table beside `standing_tripped`'s,
  l.3316-3349), `tests/test_world_edges.py` (link 2, an edge on the `world` fixture), `tests/test_identity.py` (link 3, beside
  `steered_selection`'s facts l.700-735), `tests/test_spend.py` (link 4, beside the terminal's head-to-head fact l.5578).
  Read, never edited: `application/runner/entry.py` (`declare_run_stop` l.~95 reads `STOP_REASON_INFO` generically and needs no
  edit for any link), `application/commands/{dispatcher,launching}.py`, `scoring/turns.py::_ScoringPhase.affordable`, every money
  check, `application/runner/measure.py` (its `raise cut` l.353-360 and `keep_cut=` l.340 stay as they are: link 2 builds below
  them), `application/embedded_run.py` (its `run_head_to_head` already returns each arm's typed `CycleResult`). Generated and
  landing-owned, regenerate and report: `docs/specs/openapi.generated.json`, `webapp/lib/api/types.generated.ts`,
  `webapp/lib/served-values.generated.ts` (link 1 adds a `StopReason` value, a closed enum served by name),
  `promptpotter/assets/behaviour_keys.json` (an edit under `runner/` or `scoring/` may move a key: report old -> new).
- **Build order**: **3 -> 2 -> 1 -> 4**, any order is sound (disjoint defs); this one lands the smallest root first. Links 1 and 4
  share `domain/phases.py` (link 1 adds a reason and `stop_mark`; link 4 adds the exit reducer): one def each, no overlap.
- **Entry-point parity**: all four endings are decided below the adapters. A new `StopReason`, a closed round and a refusal stop
  reach CLI, `/potter-run`, `embedded_run.py`, REST and the webapp through the ledger and `STOP_REASON_INFO` (the one table
  every door words a stop from, `StopReading.said`); link 4 is the one CLI-only defect (the other doors read each arm's own
  stop), and its reducer lives in `domain/phases.py` so `embedded_run.run_head_to_head`'s callers share it.

- **Link 1 (row: "A run that ran and kept nothing reads SUCCESS")**: a run whose closed rounds elected no child ends on a stop that
  says so. STILL PRESENT (m): `run_round_loop` (loop.py l.46-80) ends `RunEnd(StopReason.ROUNDS_BUDGET)` (l.60) or `HARD_CAP`
  (l.63), `post_round` raises `StopLoop(LIVES_EXHAUSTED | TARGET_HIT)` (`standing_tripped`, run_stop.py l.139-157), the optimizer
  raises `OPTIMIZER_EXHAUSTED`; all four are `StopOutcome.SUCCESS` rows of `STOP_REASON_INFO` and none reads what the rounds elected
  (`git grep -n "pick_line\|best_line" 00bfbb4f8 -- promptpotter/application/runner promptpotter/application/run_stop.py` is 0 hits).
  **Where SUCCESS is decided (the row's [U], resolved (m))**: `STOP_REASON_INFO[reason].outcome` alone (phases.py l.545-585); there
  is no other seat. **Decided: kept** = a closed round after the origin whose election selected an arm: the line's picks are
  `domain/run_standing.py::pick_line(rounds)` (l.121: the arms an election `selected`, origin first), so a run kept nothing when
  `len(pick_line(cycle.rounds)) <= 1` and at least one round after round 0 closed (`Cycle.closed_rounds`). **Decided (the stop):** a
  new `StopReason.NOTHING_KEPT`, label "Nothing kept", category `SEARCH`, `grades_selection=True`, whose words say the run's closed
  rounds each ended on their parent (the `next_step` / `next_acts` pair the table's load-time check demands: read the review
  `NextAct(reads="readout.log")`, `MINT_CAMPAIGN`, `START_RUN`). **Decided (the outcome stays `SUCCESS`):** `StopOutcome.SUCCESS` is
  read as "concluded on its own terms", not "found something", by seven consumers: `domain/l4/proxies.py` l.272 and l.297 (a
  non-SUCCESS end raises `CellUnscoreableError`; a run that kept nothing is a legitimate inner measurement of zero lift),
  `application/bench/cycle.py` l.58 (a sibling that concluded carries trustworthy failures), `application/command_reading.py` l.36
  (`completed` against `failed`), `presentation/teleprompter.py` l.137, `domain/bench.py` l.395, `infrastructure/store/account_trail.py`
  l.67, `application/views/readout.py` l.355. A `HALTED` outcome would fail an L4 cell that measured. What the row asks, that the
  ending not READ as a success, is the stop's words and mark, which are per reason. **Decided (the mark):** `domain/phases.py`
  gains `stop_mark(reason) -> tuple[str, Tone]` (the outcome's mark, `"warn"` tone for `NOTHING_KEPT`), and the three sites that draw
  a stop's mark (`cycle_index.py` l.101, `dashboard_rows.py` l.668, `narration.py` l.378: 3 hits of `outcome.mark`) call it. **Decided
  (the seat):** one pure `run_stop.py::kept_end(rounds: Sequence[Round], end: RunEnd) -> RunEnd` returns *end* unchanged unless
  `STOP_REASON_INFO[end.reason]` is `SUCCESS` and `grades_selection` and nothing was kept, then `RunEnd(NOTHING_KEPT, detail=...)`
  where the detail counts what was measured, off the rounds: arms proposed (`sum(len(rr.proposed))`, as loop.py l.62 does) over the
  closed rounds after the origin, none elected. `run_round_loop`'s body renames to `_rounds` and the public name returns
  `kept_end(cycle.rounds, await _rounds(cycle))`, so one seat covers `ROUNDS_BUDGET`, `HARD_CAP`, `LIVES_EXHAUSTED`,
  `OPTIMIZER_EXHAUSTED` (and `TARGET_HIT`, which cannot fire with an origin-only line); `REBASED` does not grade a selection and is
  never rewritten. A pause, a halt and a failure pass through, since only a `SUCCESS` end is rewritten.
  **Red at base**: (a) a rules table in `tests/test_scoring.py` under its own heading (no stores, no loop, as the file's
  `standing_tripped` tables are): `kept_end` over rows of `(picks, closed rounds after origin, end reason)` -> `(reason)`:
  `(origin only, 2, ROUNDS_BUDGET)` -> `NOTHING_KEPT`; `(origin + a child, 2, ROUNDS_BUDGET)` -> `ROUNDS_BUDGET`;
  `(origin only, 0, ROUNDS_BUDGET)` -> `ROUNDS_BUDGET` (a run that closed no round after the origin kept nothing because it ran
  nothing, not because every round ended on its parent: the budget's own words stand); `(origin only, 2, SPEND_BUDGET)` ->
  `SPEND_BUDGET` (only a SUCCESS end is rewritten); `(origin only, 2, REBASED)` -> `REBASED`. Red at base: the function is absent;
  the table is the fact and `STOP_REASON_INFO[NOTHING_KEPT].outcome is StopOutcome.SUCCESS` is a pinned row beside it, with the
  load-time `next_step`/`next_acts` check as its own guard. (b) at the edge, `tests/test_world_edges.py` under its own heading: a
  campaign on the offline world whose rounds elect no child ends `NOTHING_KEPT` (`ran.result.end.reason`), the run's stop reads
  (`world.stores.campaigns.run_state(ran.hop).stop.said`) the words, and `stop_mark` draws the warn tone; [U] whether any optimizer
  on `world.campaign(optimizer=..., rounds=2, hardness=...)` keeps nothing on the synthetic bank (`hardness` moves each row's
  `k`, `scripts/offline_world.py` l.943). What would settle it: run `world.campaign` on each of the four optimizers at `hardness`
  0..2 and read `len(pick_line(rounds))`; if none keeps nothing, the fact is (a) plus a stop declared through `declare_run_stop`
  on the table's row, and the edge reads that stop through `run_state(...).stop.said`. Grep: `git grep -n "outcome.mark" --
  promptpotter` 3 -> 0; `git grep -n "NOTHING_KEPT" -- promptpotter` 0 -> the enum value, its row, `kept_end`, `stop_mark`.
  **Equals-main**: decisions per leg UNMOVED; an offline leg whose rounds elect no child now ends `NOTHING_KEPT`, so each leg
  whose recorded end reads `ROUNDS_BUDGET` (`tests/test_archive.py` l.3038, `tests/test_spend.py` l.1532-1545 assert it on runs that
  elect a child: keep green; report any that does not) is named in the report. **Report**: the three generated files above.
- **Link 2 (row: "A spend halt after a round's arms are measured closes no election")**: a halt closes the round it stopped in
  where its arms are all measured. STILL PRESENT (m). **Owner (the row's [U], resolved (m))**: `application/scoring/turns.py::run_walks`
  l.188-199. A budget stop raised during the arms' pass is kept only where `keep_cut` says so (`if budget is None or not keep_cut:
  raise`, l.195); `keep_cut` is `selector.elects_partial` (`measure.py` l.340), which is `False` for levi and gepa
  (`optimizers/levi/members.py` l.387, `optimizers/gepa/members.py` l.272; true for capo and potter). A cut that lands as the LAST
  arm's last cell bills therefore raises, after `phase.bank()` has banked the cells, out of `_walk_population` and
  `execute_round`, and `enter_round` reads the raise (`run_end(exc)`, loop.py l.40-42) after `cycle.unwind_unclosed()` dropped the
  round: no `RoundClosedRecord`, no `SELECTED` / `HELD` line, and a stop that counts the closed rounds. `keep_cut()` (turns.py l.729)
  already closes only the walks not in `self.decided`, so for a pass whose every walk is decided it closes nothing: the raise
  discards a round the pass finished. The panel gate states the same rule (`round.py::panel_gate_on` l.277: "a round the budget
  cut stops in the cut's words only where it left an arm short") and `measure.py` l.353-360 already unwinds a kept cut only where
  nothing it left can be elected: two spellings of one rule, with `run_walks` the third, which is the wrong one.
  **Decided:** `run_walks` keeps a budget stop that left every walk decided, for every pass kind: the condition becomes
  `budget is None or not (keep_cut or phase.every_walk_decided)` where `every_walk_decided` is `len(self.decided) == len(self.walks)`
  on `_ScoringPhase` (`decided` l.242, filled l.374); the returned `PhaseEnd(budget, phase.caught)` is what a keeping pass already
  returns, and `drive_pass` already files it as `DrivenPass.stop`. `enter_round`'s `walked.cut or budget_stop(...)` then stops the run
  after the round closes (loop.py l.38), so the round files its election and its cells and the stop reads them. `elects_partial`
  stays as it is: a cut that leaves any arm short still raises for a selector that elects whole panels only.
  [U] the four callers outside `measure.py` that never read `DrivenPass.stop` (`bench/held_out.py` l.353, l.489,
  `bench/line.py` l.552, `bench/node_context.py` l.212): where one of them would now see a kept cut it did not before, it proceeds
  to its next send, which the exhausted book refuses as the raise did. What settles it: read each call site's use of the returned
  `DrivenPass`; report any that reads `.walks` and assumes no cut, and pass it `keep_cut=False` is NOT an option (the default is the
  old behaviour): such a site reads `driven.stop` first. [U] whether `levi`'s parent re-read (`measure.py` l.353 `if cut is not
  None:` -> `reread_cells`) finds the parent's cells in the archive: if it does not, `raise cut` at l.360 still unwinds, now with
  every arm measured and no parent cell to elect against. What settles it: the red fact below on `levi`; if it stays red there, the
  chain reports the line (`measure.py` l.360) and the case (a levi round cut after its arms, before its parent's cells), never
  edits it (the head's rule for `runner/` is "report", and `measure.py` is a round-loop def shared with WALKEND).
  **Red at base**: `tests/test_world_edges.py` under its own heading, an edge on `world.campaign(optimizer="levi", rounds=2,
  budget=Budget(usd=cap), cell_usd=...)`: price one uncapped campaign's rounds from its ledger (the cells round 2's arms bill,
  `RoundClosedRecord.cells`), then run with `cap` set so the cap trips on the last arm's last cell; assert the cycle's records hold a
  `RoundClosedRecord` for round 2 whose `election` is filed (`world.records(hop)`), the stop's `StopSpend` counts round 2's cells,
  and `world.stores.campaigns.run_state(ran.hop).stop.stop_reason is StopReason.SPEND_BUDGET`. At base the round-2 close is absent
  (red). A second row on `capo` (`elects_partial` true) at the same cap is the control: green at base, unmoved. **Only a real run
  settles** whether a real levi cap lands after a last arm: the operator reads the cycle's `rounds/round_NNNN.json` count against the
  ledger's `round_entered` records, read-only; the offline world only shows the mechanism. Grep: `git grep -n "not keep_cut"
  00bfbb4f8 -- promptpotter/application/scoring/turns.py` 1 -> 0.
- **Link 3 (row: "An L2 steer the selection refuses crashes the run")**: a refused steer stops `optimizer_output_refused`.
  STILL PRESENT (m): `optimizer_manifest.py::steered_selection` l.1160 ends `return _chosen(...)`, and `_chosen` -> `_select`
  raises a bare `ValueError` for a selection it refuses (`select_optimizer` l.1142 wraps the same call into `OperatorInputError`,
  code `optimizer_overlay`; `29e560e4d` moved `steered_selection` onto `_chosen` and so off the wrap). `run_end`'s `_reason`
  (run_stop.py l.47-66) reads a `PayloadInvalidError` by its author (`REFUSAL_STOPS[exc.author]`) and every other exception as
  `CRASHED`, so the run ends `crashed` with a traceback. The only call is `bench/cycle.py::RoundContext.optimizer` l.452
  (`git grep -n "steered_selection(" 00bfbb4f8 -- promptpotter` 2 hits: its def and that call). The steer is L2's, judged where L2
  writes it (`29e560e4d`), so a refusal here is the optimizer's: a banked `Steer` slice a resume or fork re-lays under a selection
  that moved. **Decided:** `steered_selection` catches the `ValueError` of `_chosen` and raises `OptimizerOutputError` (the
  author's type, `shared/errors.py` l.445) carrying the optimizer's name and `str(exc)`, with the default code (`payload_invalid`,
  422, already a row of `SERVED_STATUS`: no new code, no table edit), `from exc`; its docstring's "optimizer's own fault" is then
  the type. The stop is `OPTIMIZER_OUTPUT_REFUSED` (phases.py l.775: its next act is `FORK_CYCLE`, "fork before the round to search
  past it"), which is the row's re-test. Nothing else catches `ValueError` between the property and `run_end`: [U] confirm with
  `git grep -n "except ValueError\|except (.*ValueError" 00bfbb4f8 -- promptpotter/application/bench promptpotter/application/runner
  promptpotter/application/optimizers` (read each hit's try body; a catch that swallows or relabels a member's raise here is the
  chain's to report). **Red at base**: `tests/test_identity.py` under its own heading, beside the steer facts at l.700-735: the
  refusing steer is one a selection refuses (`select_optimizer(OptimizerChoice(... nodes={"block_pool": earned_only}))` then
  `steered_selection(base, choice, Steer().onto("l1_generate", {"block_access": "closed"}))`, the pair l.760-770 already proves
  `select_optimizer` refuses; [U] that `bounded_steer` passes a `block_access` key through (it only caps `n_variants`,
  `potter/members.py` l.262, so it should): if the selection accepts it, the builder uses another refused pair from that test's
  table). Assert `pytest.raises(OptimizerOutputError)` (red: `ValueError` at base), and that `run_end(exc).reason is
  StopReason.OPTIMIZER_OUTPUT_REFUSED` (`test_spend.py` already imports `run_end`; this fact reads it from `test_identity.py`'s
  own import). Grep: `git grep -n "return _chosen(choice.model_copy" 00bfbb4f8 -- promptpotter` 1 -> 0.
- **Link 4 (row: "A head-to-head with a crashed arm prints nothing and exits 0")**: the verb's result is its arms' typed ends. STILL PRESENT
  (m): `_head_to_head` (launch.py l.578-620) lists `(arm.arm_key, launch.hop)` only `if launch.hop is not None` (an arm queued behind the
  machine's slots names no cycle yet, `LaunchedJob.hop` `domain/command_effects.py` l.40), awaits `outcome.result.exits` (a
  `list[asyncio.Task[None]]`, `initialization/stages.py` l.420: it ends the task, never an exit code) and prints
  `{arm}: {campaign} — {run_state(hop).run_phase.value}`, the phase word `terminal` whatever the stop was; the returned
  `CommandResult` never sets `exit_code` (`shared/command_result.py` l.14, default 0). Every other launch verb sets it from the
  stop: `cycle_result_command` l.208 `stop_reason_outcome(end.reason).exit_code`. **Decided:** the result is one line per ARM OF THE
  REQUEST, in the request's order (`payload.head_to_head.arms`, never the launched subset): `{arm_key}: {campaign_id} — {stop}`
  where `stop` is `run_state(hop).stop.said` (`StopReading.said`, the words every door reads), an arm that names no cycle
  (`hop is None`) reads `{arm_key}: queued, no cycle minted yet (job {job_id})`, and an arm whose run state carries no stop reads
  `{arm_key}: {campaign_id} — no end filed`. The exit code is the worst of the arms' ends by a new
  `domain/phases.py::worst_exit(ends: Iterable[StopOutcome | None]) -> int` (any `FAILED` -> 1; else any `PAUSED` or `None` ->
  130; else 0): a crashed arm exits 1 and its line names it, a queued arm or one with no end filed exits 130 (an interrupt-like
  "not complete", never 0: the unobserved is unknown), a clean head-to-head 0. `CommandResult.data` stays the `LaunchAnswer`
  (unmoved: `--json` scripts read it, and the existing fact at `test_spend.py` l.5578 reads it). The other doors read each arm's own
  stop already (`embedded_run.run_head_to_head` returns a typed `CycleResult` per arm; REST and the webapp serve per cycle),
  so no other adapter spells the rule; `worst_exit` is in the domain so an embedded caller reduces its arms' ends the same way.
  **Red at base**: `tests/test_spend.py` under "endings" (own heading, a new test beside the terminal's head-to-head fact at
  l.5578; the existing `_Duel` fixture and its facts are unedited): the terminal verb as that fact drives it
  (`cli_main.main()`, `argv` of `head-to-head ... --arm a=capo --arm b=capo,...`, the arms' processes stubbed as `duel.detached`
  records them), with each arm's stop filed at its detach by `stores.campaigns.declare_stop(hop, RunPhaseRecord.stop(...))`
  (the call `test_spend.py` l.1775 makes), arm `b` `StopReason.CRASHED` and arm `a` `ROUNDS_BUDGET`: `main()` raises `SystemExit`
  with code 1 (red at base: it returns, exit 0), the human text names `b` and its stop, and with both arms `ROUNDS_BUDGET` it exits 0.
  [U] whether the stub can file a stop without editing `_Duel.detach`: the new test wraps or subclasses it under its own heading;
  if the fixture offers no seam, the chain reports the line and files the stop from the test after `detached` fills. A pure row
  beside it (`tests/test_spend.py`, no stores): `worst_exit` over `[FAILED, SUCCESS]` -> 1, `[SUCCESS, PAUSED]` -> 130,
  `[SUCCESS, None]` -> 130, `[SUCCESS, HALTED]` -> 0, `[]` -> 0. Grep: `git grep -n "run_phase.value" 00bfbb4f8 --
  promptpotter/presentation/cli/commands/launch.py` 1 -> 0; `git grep -n "if launch.hop is not None"` 1 -> 0.
- **Deletes / adds** `+110 / -25` [est]: link 1 `+50 / -8` (the reason's row and words, `kept_end`, `stop_mark`, the three call sites,
  the loop's rename), tests `+40`; link 2 `+8 / -3` (`every_walk_decided`, the condition), tests `+45`; link 3 `+8 / -2`, tests
  `+20`; link 4 `+30 / -12` (`worst_exit`, the per-arm lines), tests `+35`. Growth by line: link 1's reason is the row's
  requested stop and the `stop_mark` replaces three `outcome.mark` reads with one def; link 2's condition replaces nothing and
  deletes the raise's discard of a finished round; link 3 is the author's type; link 4 replaces a subset-and-phase-word print.
- **Wipes**: none. No persisted shape reshapes: a `StopReason` value is added (a stored stop of an old reason reads as before;
  `NOTHING_KEPT` is a new value, written only by new runs), the `RoundClosedRecord` a halt now files is the existing record,
  `OptimizerOutputError` is an existing stop, and link 4 prints. **Landing key**: unmoved. **Equals-main**: decisions per leg
  UNMOVED on every optimizer except where a leg's recorded end becomes `NOTHING_KEPT` (link 1, named per leg) or a round a cap cut
  now closes (link 2: the offline legs that budget-cut a levi or gepa round at its last cell, if any, gain a `round_closed`
  record, named per leg); `behaviour_keys.json` moves only if an edit under `runner/` or `scoring/` reaches an optimizer's import
  closure (`behaviour_key`, `optimizer_manifest.py` l.1203): report old -> new.
- **Deps**: none on another chain (reads only the files listed read-only). Shares defs with whichever chain words a stop
  (`domain/phases.py`, `application/run_stop.py`) or walks a pass (`scoring/turns.py::run_walks`, `runner/measure.py`):
  each link here edits one named def and reports a second owner's overlapping line; `tests/test_spend.py`, `test_scoring.py`,
  `test_world_edges.py`, `test_identity.py` are add-only, own heading each.
- **Re-tests** (the rows' own, once the four links stand): a run whose rounds keep no child ends on a stop that says so (link 1);
  a halt after the last arm is measured files the round's election and its cells (link 2); a refused steer stops
  `optimizer_output_refused` (link 3); a head-to-head whose arm crashes exits non-zero, naming the arm (link 4). **Rows closed**:
  the four above (name each with its landing). **Rows to file**: (i) `measure.py` l.353-360's `raise cut` where the parent has no
  cell, if link 2's levi fact stays red there (root: the parent's read after a cut); (ii) the seven consumers that read
  `StopOutcome.SUCCESS` as "concluded on its own terms" beside `kept_end`'s stop that is SUCCESS and unwelcome: one outcome names two
  facts (concluded; found something), split it if a second stop needs the same shape.
