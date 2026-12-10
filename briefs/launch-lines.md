# launch-lines: the session holds no run state; a launch's facts are its job's lines, its handles its run's

**BASE:** `8eb59bdf0` (release/next with `s3-read-modelsb` landed). Counts and line numbers were read at
`6599730cc`; recount them at BASE.
**Rules:** `common.md` binds you; where it differs, this brief wins.
- No filed value moves: no step, the landing key unmoved. A link that would move a filed value, a digest or a
  fingerprint stops and asks. The one behaviour move is link 3's, named there.
- Run data, survivors, users, API keys and grants are never touched.

**SPEC:** this brief: the first pass of sequence-v4's S3, cut at the span (§ Next pass holds the rest).
**FOREGROUND:** never end your turn while a background sub-agent or command is still running.
**THE BAR:** readability and navigability outrank lines. Ship the root, never the patch.

## Why

`Launch.span` (`session.py::LaunchSpan`) is a mutable bag of nine fields that every fork of a launch shares, so a
"frozen" `Session` carries run state: 67 lines in 22 files reach it. One field is a filed fact already, twice:
`held` (the job's grant on the box, `Job.granted`; the cycle's wiring on the ledger, `RUN_LIMITS`). The other eight
are process handles that belong to the run's scope or to the value its entry holds. With the span gone the carriers
can follow (next pass): a launch is its job's lines.

## Links (one commit each)

**Doors:** every link reaches all five through the one run entry, `runner/entry.py::run_held`: the CLI and
`/potter-run` through `cli/commands/launch.py::_watch`, REST and the webapp through `worker.py::work`, the embedded
door through `embedded_run.py::run_campaign` and `run_head_to_head`, an L4 seat through
`inner/spawn.py::_run_inner_campaign`; link 3 also through the diagnostic verbs' `scoring_scope.py::open_diagnostic`.
No served shape moves.

### 1. A run's budget and its job are its cycle's
- **The decision:** the run's job is its cycle's holder (`CampaignStore.holder(hop).job`), its grant `Job.granted`.
  The run's budget is one read, `Session.run_budget()`: the cycle's last declared wiring (`RUN_LIMITS`: the mint's at
  `mint.py:491`, then `open_launch`'s, then `onto_fork`'s) `over` its standing budget (`read_standing_budget`), the
  chain `lay_budget` lays today (`Budget.over` lays named axes only). `open_launch` declares the wiring from the grant;
  `onto_fork` from the parent's read under its own start.
- **First, prove the premise:** at `run_held`, on every door, the job's grant equals the opening's (`admit_job`,
  `land_admitted`). An inequality stops the link before the `budget` parameters go.
- **What goes:** `LaunchSpan.held`, `run_budget`, `lay_budget`; the `budget` parameters of `run_optimization` and
  `open_launch`.
- **Holders:** `open_cycle.py::open_launch` (:53, :62–65), `arm_run_controls` (:82–86), `onto_fork` (:166–167);
  `entry.py::close_cycle` (:82, :127), `run_held` (:327); `loop.py::round_bounds` (:25), `_rounds` (:62);
  `round.py` (:285); `bench/node_context.py` (:364); `bench/fork.py::cut_run_fork` (:194–225); `preflight.py` (:68,
  :132); `session.py::run_stop_record` (:269); the comment `config_map.py:119`; `tests/edges/factories.py::launched`
  (:366); `tests/edges/test_campaign_ceiling.py` (:213–226).
- **The trap:** `cut_run_fork` files the parent's stop after `land_job` moved the job onto the fork, so that stop
  reads its claim by the job's id, never the parent's holder: `run_stop_record`'s `share` must not move.
- **Probe:** `git grep -cE "span\.(held|run_budget|lay_budget)\b|def lay_budget\b" -- 'promptpotter/*.py' 'tests/*.py'`
  19 → 0.

### 2. The launch's clock is its scope's
- **The decision:** the instant is taken where it is today (`launch_scope`, then `start_launch`), and it rides
  `RunScope.launch_clock`, laid in `launch_scope`'s `scoped(...)`; a fork keeps it. The `LaunchClock` value moves to
  `domain/run_handles.py`; taking it (`now()`, which reads `time.monotonic`) stays with its two callers in the
  application, as `domain/` reads no monotonic clock. Nothing filed moves.
- **What goes:** `LaunchSpan.clock`, `launch_clock()`, `start_launch`'s clock write.
- **Holders:** `open_cycle.py::start_launch` (:46), `arm_run_controls` (:90); `entry.py::close_cycle` (:84),
  `launch_scope` (:141–154); `bench/line.py::line_outlay` (:646) and its import (:87); `commands/measuring.py` (:18,
  :98: the verb keeps a clock of its own); `tests/edges/factories.py::launched` (:365, which enters `launch_scope`
  and never moves START).
- **Probe:** `git grep -cE "span\.clock\b|\.launch_clock\(\)" -- 'promptpotter/*.py' 'tests/*.py'` 4 → 0;
  `git grep -c "class LaunchClock" -- promptpotter/application` 1 → 0.

### 3. A run's control, its spawner and its flight gauge are its scope's
- **The decision:**
  - `RunScope.pause` already holds the run's control (`arm_run_controls` :107): every reader takes it there through
    one accessor, `run_phase_control.py::run_control()`, which answers an unarmed `RunControl()` where none is bound,
    as the span's default does today (`world.opened`'s walks read that).
  - Its opener binds its `enclosing` and `acting`: an L4 seat's task from its spawn context (today `_open_seat` :218),
    a diagnostic verb in `open_diagnostic` (today :91), a person's launch none. `launch_scope` lays the run's control
    in its `scoped(...)` from those (it opens before any binding, so `start_launch` cannot rescope:
    `run_scope.py:93` refuses); only `arm_run_controls` rescopes it. Nothing writes a session.
  - **The named move:** a diagnostic pass's control becomes its scope's `pause`, so its sends hear its pause in a
    rate-limit wait (`backend.py:154,272`, `send_pacing.py:359`), as a run's do; today only its walk does.
  - The spawner rides `RunScope.spawner`, bound by the seat's task beside its memory (`_run_inner_campaign`
    :249–250); the flight gauge rides `RunScope.flight`, bound by `arm_run_controls`, so a diagnostic pass has none,
    as today. Both are typed in `domain/run_handles.py`, as every scope field is.
- **The trap:** `enter_cycle` and `_rebased` run off the loop (`asyncio.to_thread`); a rescope there dies with the
  thread's context copy. Rescope on the loop alone. And a scope field is inherited by every task copied from it,
  where a span was per session: an opener inside another run's scope (an L4 seat) binds its own control and flight.
- **What goes:** `LaunchSpan.control`, `.spawner`, `.flight`; `stages.py::LaunchRequest.open`'s span write (:260).
- **Holders:** writers `open_cycle.py` (:47–48, :84, :95, :100–107), `scoring_scope.py` (:91), `inner/spawn.py`
  (:218 alone: `_open_seat`'s rewrite is the next pass's), `stages.py` (:260); readers `commands/measuring.py`
  (:121), `runner/loop.py` (:68), `runner/measure.py` (:210), `runner/round.py` (:72, :114, :122),
  `scoring/turns.py` (:65, :235, :450–451, :469, :569), `scoring/walk.py` (:196), `session.py::run_stop_record`
  (:285) and `inner_spawn_of` (:328–329), `scoring_scope.py::diagnostic_pass` (:111),
  `tests/edges/test_paired_reading.py` (:251).
- **Probe:** `git grep -cE "span\.(control|spawner|flight)\b" -- 'promptpotter/*.py' 'tests/*.py'` 28 → 0.

### 4. The cycle a run entered is a value its entry holds; `LaunchSpan` goes
- **The decision:** `enter_cycle` returns the entered cycle as one frozen value, `EnteredCycle` (no collision): its
  `RunBoundary`, its `Projecting` and the line's readout. `run_optimization` holds it; `drain_cycle` and the release
  read it; `onto_fork` takes the parent's and returns the fork's, so a fork's readout continues its parent's. The
  readout's sink is an argument of `enter_cycle` from `run_held`. The readout stays registered, since `runner/` may
  not import `views/`: its row leaves `project_every_cycle` for a registration of its own beside it
  (`maintenance/landing.py:126–131`), taking the session, the sink and the parent's readout; `enter_cycle` adds it
  first, as its row orders it today. The other rows keep `Callable[[Session], Projection]`.
- **What goes:** `LaunchSpan`, `Launch.span`, `LaunchSpan.release`; `mint.py::arm_config`'s span copy (:393);
  `ReadoutProjection.on_cycle`'s span cache (:153–157).
- **Holders:** `open_cycle.py::enter_cycle` (:112, :135), `drain_cycle` (:141–142), `onto_fork` (:159, :172),
  `arm_run_controls` (:82, :104); `entry.py::run_optimization` (:304), `run_held` (:323–324);
  `session.py::project_every_cycle`, `cycle_projections`; `views/readout.py` (:151–161);
  `tests/edges/factories.py::launched` (:359–374); `tests/edges/test_open_cycle.py` (:111, :140, :274, :322, :325).
- **Done when:** `Launch` and `Session` hold no mutable member, and nothing writes either after init.
- **Probe:** `git grep -cE "LaunchSpan|\bspan\.(release|hold|projecting|readout|readout_sink)\b|span=copy|copy\(session\.span\)" -- 'promptpotter/*.py' 'tests/*.py' 'scripts/*.py'`
  24 → 0; then every reach, `git grep -cE "\b(session|opened|running|armed)\.span\b"` on the same paths, 67 lines in
  22 files → 0. Never probe a bare `\.span\b` (`grade.span` stays).

## Owns (the defs above and every holder listed)
- **Deleted:** `session.py::LaunchSpan` (nine fields, `launch_clock`, `run_budget`, `lay_budget`, `release`),
  `Launch.span`, `start_launch`'s span writes. **Moved:** `LaunchClock` → `domain/run_handles.py`.
- **Added:** `Session.run_budget`, `RunScope.launch_clock` / `.spawner` / `.flight`, `run_phase_control.py::run_control`,
  `EnteredCycle`.
- **Rewritten:** `open_cycle.py::open_launch`, `arm_run_controls`, `enter_cycle`, `onto_fork`, `drain_cycle`;
  `entry.py::run_held`, `run_optimization`, `close_cycle`, `launch_scope`; `bench/fork.py::cut_run_fork`. About 26
  package files and 5 test files.
- **Never touch:** `application/optimizers/`; `RunSpec`, `ManifestNode`, `CampaignConfig`; the carriers
  (`LaunchRequest`, `HeldLaunch`, `Launched`, `Opening`) beyond `stages.py:260`; `run_held`'s signature.

## Beside it
- **`s3-read-modelsb`** lands first; this chain starts on its tip and never reopens its files:
  `infrastructure/store/read_model.py`, `campaign_store.py`, `io.py`, `log.py`, `command_log.py`, `wallet_store.py`,
  `ledger.py::CycleEventLog.append`, `infrastructure/holders.py`, `data_root.py`, `domain/fitness_fold.py`,
  `domain/narration.py`, `steps.py` and its step `2e00b613→8b5d8a4c`. The one shared file is
  `tests/edges/test_campaign_ceiling.py` (link 1), on its landed text. Link 1 reads `CampaignStore.run_limits`,
  `read_standing_budget` and `holder` as they stand; a need to edit `campaign_store.py` stops and asks.
- **`s3c`** (the archive: `measurement_archive.py`, archive lock files): never touch.
- **`fx-day-b`** runs at the same time. It owns `scripts/gate.py`, `scripts/gatehouse/*`, `scripts/offline_run.py`'s
  leg store (`Stored`, `build`, `STORE_KEPT`, the walls, `--where`), `.github/workflows/ci.yml`,
  `tests/journeys/conftest.py` and `application/health.py`. Never touch them; a need there stops the link and is
  named in the report.

## Proof
- **Per link:** its probe and `gate.py --changed`; `ladder_edges` and `piece_edges` by pair, none raised.
- **At the tip:** the full gate; `gate.py --against <BASE>`: offline-run and equals-main green, every leg's
  decisions, requests, digests and fingerprints UNMOVED; one leg's `readout.log` byte-equal at BASE and the tip,
  timestamps aside (link 4).
- **No step:** `maintenance/landing_key.json` unmoved; `land-data --dry-run` on a copied home of BASE names nothing.
- **The seats:** each L4 pin seat's `source_pin.instrument` equal at BASE and the tip. **The surface ledger:** no row
  raised; a raise edits the baseline with its reason in the commit body.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- `spawn.py::_open_seat:233`'s comment names the deleted slotless door (reword it with the carriers).
- `run_held` names the run entry and also a run state and code (`phases.py:415`, `shared/errors.py:129`).
- `application/CLAUDE.md:29`'s probe reads `runner/` alone, so it never saw the span written in `initialization/`,
  `inner/` and `scoring_scope.py`.
- `LaunchSpan.release`'s docstring says it voids what the run never took; its body only closes projections: name what
  voids it. `cut_run_fork`'s docstring cites `LaunchRequest.stand`.
- A launch has two start instants: its job's START line (`run_held` :322) and its clock (`launch_scope`), after
  `enter_cycle`; `worked_s` reads the second. One instant is next pass item 1's.

## Docs, same commit
`application/CLAUDE.md:29` (nothing writes `Launch` or `Session` after init; a run's handles ride its `RunScope`; its
probe becomes `git grep -c "LaunchSpan" -- promptpotter/*.py == 0`), the `session.py` and `run_scope.py` docstrings,
and `code-debt-cleanup.md` § 03's Target ("the runner only its span").

## Next pass (not this chain)
1. **The carriers go** (`LaunchRequest`, `HeldLaunch`, `Launched`, `Opening`: 149 lines in 29 files), one run entry
   by job id in `worker.py::work`'s shape. The hold-then-run sites become one (`embedded_run.py:121–122`,
   `cli/commands/launch.py:138–143`, `scripts/offline_run.py:1375–1376`, `tests/world.py:415–416`, `worker.py:70`);
   `_open_seat` (`spawn.py:209–239`) is rewritten once, here; the launch's clock is its job's START line, one instant
   (a filed `started_at` moves: named). Probe: `is LaunchAnswer` in `presentation/` and `host_surface.py` reads 0.
2. **Box-line kinds and their one step:** a job's workspace home-relative (row "A job names its workspace by an
   absolute path"); operator notices as box lines (`outbound.py::notify_operator`'s `notices.jsonl`, appended today by
   the API server, the admin bot and the CLI). Settle the appender first: `BoxLog` is appended by `JobRegistry` alone.
3. **Bulletins** (`identity/bulletin_board.py`, a survivor `Doc`), after the account logs, since a dismissal is the
   account's fact; they move in the box's one confirmed step.
4. **The landing-proof rows that are not box facts:** "A proof's clone leaks through three edges" (`io.py`) and "The
   origin proof reads no served graph" (it reads the last `resolved_run`).
5. **The fork-ask rows:** "A fork's ask and its start are two kinds" and "A cut's ask is spelled beside its resolved
   edge" (moves potter's key: a key window). A fork as two records already landed (`2dc5b6916`).
6. **The node document typed in both halves** (rows "The node document is typed two ways", "`PipelineNode`'s per-key
   fields are the parse-side copy of the knob table"), proven by banked `config_key`s recomputed equal and every
   treatment digest unmoved; a field on `ManifestNode` moves every digest and `cell_key`.
7. **Then the stop owns its cut,** with the send door.

**Push:** `arc/launch-lines`. **Report** (`out/launch-lines-report`, ≤400 words): links as +added/−deleted; each probe at
BASE and the tip; link 1's grant check; link 3's named move; gate and `--against`; the seat print; Rows; Symptoms.
