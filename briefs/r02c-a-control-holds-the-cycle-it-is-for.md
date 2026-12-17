# r02c: a control holds the cycle it is for; a scoring pass runs under its holder's control, armed at one door

## House rules
**Model: Opus** (one link; it moves no key). **BASE: `<BASE>`** = the sha `git rev-parse origin/release/next` prints
after a fresh fetch at dispatch (`2edb72be8` or later). Record it and use the sha everywhere. No judge freeze: no leg,
rule or scenario is added or edited (§ The link, Proof). Every `file:line` below was read at `2edb72be8`; recount
each at your base and cite by def. `briefs/common.md` binds you; where this brief differs, this brief wins. **It
differs:**
1. **No new test, no judge hunk, no committed probe.** The proof is the probes, `gate.py --changed`, and the tip's
   `gate.py --against <BASE>` reading every leg UNMOVED. Two edge tests are re-pointed (§ File set); none is added.
2. **`--against <BASE>` builds the base's legs itself**: no `/tmp/base` worktree and no `/tmp/hb` run, whatever
   `common.md` § Proof says.
3. **You file no ledger row and edit no lander file** (`CHANGELOG.md`, `docs/specs/roadmap.md`,
   `docs/specs/code-debt-cleanup.md`): they ride your report, verbatim. No symbol the ledger cites is deleted, so
   `doc-claims` reads green.
4. The co-author line names the model you run as.

**NOT LANDED:** `git grep -c "enclosing=(stores.campaigns.subject" origin/release/next --
promptpotter/application/initialization/scoring_scope.py` prints 1. Prints nothing: stop, build nothing.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r02c <BASE>`; if `origin/wip/r02c` exists, continue from
it (read `git log` and `git show` on it first). ENV as `common.md`. Push only `wip/r02c`, `arc/r02c`,
`out/r02c-report`. Commit as soon as your first edit compiles, push `wip/r02c` after every commit, and a `wip:`
commit at least every ~20 minutes. No xdist, no WSL gate, no paid call. **The link ends:** its probes read as § The
link says, `python scripts/gate.py --changed` green, one commit `type(scope): title` whose body names `r02c link 1`
and "keys: none", `git push origin HEAD:refs/heads/wip/r02c`.

**WAITS-ON:** none. **ORDER (lead, 2026-12-17):** r02c runs beside **r10e** and **r16c** and shares no hand-edited
file with either: `scripts/complexity_ledger.py::BASELINE` each chain regenerates, and the lander regenerates it after
the cherry-pick. It lands in any order against them.
- r10e holds `application/inner/spawn.py` (one def above `CONNECTOR`, one `CONNECTOR` row). You READ
  `spawn.py::_resolve_inner_cell` and `::_run_inner_campaign` and edit no line of `spawn.py`.
- r16c holds `scoring/walk.py`, `infrastructure/backend.py`, `spend_book.py` and the money files. You read
  `walk.py::_claim_cell`, `backend.py`'s two waits and `spend_book.py`'s room wait (each reads `pause_requested` and
  `rung_by` alone) and edit none.
- No `STEPS` row: nothing on disk changes shape.
A hunk in any file outside § File set is a stop, named.

## ROOT IT CLOSES

**R02 · An inner run differs from a run in values, never in mechanism** (`docs/specs/code-debt-cleanup.md` § R02).
Its one standing row, **IN, closed whole**; with it R02 is DONE:
- **A scoring pass names its cycle where a run names the runs around it** (r02b, 12-16):
  `scoring_scope.py::open_diagnostic` arms its control with its own cycle in `RunControl.enclosing`, where a run's
  control holds its own in `cycle`, so `run_phase_control.py::RunControl.around_spawn` joins both. Root: one field
  holds the cycle a control is for. **Re-test:** `git grep -n "enclosing=(stores.campaigns.subject" --
  promptpotter/application/initialization/scoring_scope.py` prints nothing.

**The decision (planner, 2026-12-17: the row's root, every holder read at `2edb72be8`).**
- **What a control is FOR.** `RunControl.cycle` is the cycle its producer holds, a run's or a scoring pass's, under
  the job `hold` names; its inbox (`RunControl._inbox`: pause, skips, look-ahead, arms answers) is read there and
  nowhere else. `enclosing` holds the runs AROUND that cycle, outermost first, never the cycle itself; `acting` the
  commands it acts for. `around_spawn` is `(*enclosing, cycle)`, and `()` for a control for no cycle (the unarmed
  `RunControl()`, and an inner seat's before its run arms, `spawn.py::_run_inner_campaign`), so the spawn's own
  refusal (`spawn.py::_resolve_inner_cell`: "no armed run's cycle asks this cell") answers that case.
- **A scoring pass runs under its holder's control; `open_diagnostic` arms none.** Each caller that scores already
  runs under a control for its cycle: `jobs/launcher/admission.py::paid_pass` scopes `RunBoundary(...).control` (the
  cycle, the pass's job as `hold`, its command as `acting`) around `commands/measuring.py::grade_line_bench` and
  `commands/measuring.py::verify_candidate`; `bench/held_out.py::verify_on_saturation` runs inside the loop under the
  run's own, as `held_out.py::measure_noise_floor` and the end's bench pass (`runner/entry.py::_run_line`'s
  `bench_selection`) already do. `presentation/cli/commands/measure.py::cmd_ab` runs under no control
  (`around_spawn` `()`) and spawns nothing: `evidence/ab_replay.py::ab_replay_cycle` is synchronous. The control
  `open_diagnostic` builds shadows each scoring caller's (its cycle in `enclosing`, no `hold`, the run's `enclosing`
  and `acting` dropped). It goes, with `open_diagnostic`'s `acting` parameter and `held_out.py::verify_candidate`'s, which only fed
  it.
- **One door writes `cycle` and `hold`: `RunBoundary`.** It arms over the control it is opened under
  (`run_control()`): that one's `enclosing`, that one's `acting` then its own, its cycle's subject, its holder's job.
  `initialization/open_cycle.py::arm_run_controls` arms `RunBoundary(session.store, session.hop).control` where it
  builds `replace(run_control(), …, cycle=cycle, hold=hold)` today. The values do not move: `holder(hop).job.job_id`
  is `run_grant().job_id` (`session.py::Session.run_grant` reads that holder's `granted`, and
  `domain/money_admit.py` builds `HeldBudget(job_id=job.job_id)`); a paid pass is opened under an unarmed control, so
  its boundary reads as today. Its docstring says where each end settles: a pass's close calls `release`; a run's
  stop settles at `CampaignStore.declare_stop`, and `release` is never called for a run.

**Behaviour (decided, planner 2026-12-17; no operator question):**
- **A paid pass hears exactly what it heard.** A press filed while it holds the cycle is stamped with its job
  (`commands/dispatcher.py::CommandDispatcher._on_cycle`: `DispatchedToLoop.hold` is `holder(hop).job.job_id`), so a
  pause reaches its inbox through `hold`. A skip or a one-round look-ahead is refused at the door while it holds
  (`RunPhase.SCORING`, and `PAUSED` once a pause is asked of it, walk nothing: `domain/phases.py::RUN_PHASE_INFO`,
  `RunState.skip_refusal`, `.lookahead_refusal`). Verify, bench and noise-floor passes run at Max speed whatever is
  pressed (`domain/pass_kinds.py::PASSES`, `max_speed=True`), so
  `scoring/turns.py::_armed` reads no look-ahead for them. Arms answers are read by `runner/round.py` alone.
- **The saturation verify the loop sends runs under the run's control**, as the loop's other passes do. It hears a
  pause on every run around it (an L4 inner run's verify hears its outer's; today only its own cycle's), a `cancel`
  of what its run acts for, and a cell it spawns names every run around it (`around_spawn`; today its own cycle
  alone).
- **A skip pressed during the saturation verify** (the door accepts it: the loop's phase is RUNNING, whose `walks`
  is True, so `RunState.skip_refusal` is None). **Today** the verify never reads it (the shadow's `cycle` is None, so
  `_inbox()` is empty): the skip stands, and the loop's next walk spends it (`turns.py::honour_stop` →
  `Session.act(ArmAct.SKIP)`), cutting whatever arm walks first, one the operator never saw. **After**, the verify's
  walk spends it, as the noise floor's and the end bench's walks spend one: the skip act is still banked on the
  cycle; the walk ends short on `WalkEnd.SKIP`, `scoring_scope.py::diagnostic_pass` raises,
  and `verify_on_saturation` files the verify refused (`cells=[]`), its reading unread; the cells it bought stay
  banked and billed; and the next saturated round verifies again (`domain/cycle_state.py::_verify_then` keeps no
  refused pass, so `held_out.py::_verified` counts none). The refused record's `cells=[]` is accepted here (lead,
  2026-12-17): its row is filed under R13 (§ Lander's checks). No leg presses a skip there (§ What the planner read).

## Census (no commit; its output opens the report)

Re-run each at `<BASE>`; a count that differs is named, a hit outside § File set is a cut (one line under "Rows to
file").
1. Every constructor of a control: `git grep -nE "RunControl\(|replace\(run_control\(\)" -- promptpotter tests` prints
   7 lines: `open_cycle.py:88`, `scoring_scope.py:89`, `inner/spawn.py:321`, `run_phase_control.py:198` (unarmed),
   `:210` (`RunBoundary`), `tests/edges/identity_world.py:56`, `tests/edges/test_pass_cancel.py:54`. Tip: 3
   (`run_phase_control.py`'s unarmed one, `spawn.py:321`, `identity_world.py`); `RunBoundary`'s becomes
   `replace(opener, …)`, which census 1b counts. A prose hit (a docstring naming "the unarmed `RunControl()`") is
   named, not counted.
1b. Every writer of a control's `cycle`: `git grep -nE "\bcycle=" -- promptpotter/application/run_phase_control.py
   promptpotter/application/initialization/open_cycle.py promptpotter/application/initialization/scoring_scope.py`
   prints `open_cycle.py:88` and `run_phase_control.py:212`. Tip: `run_phase_control.py` alone (`RunBoundary`).
2. Every writer of `enclosing` on a control: `git grep -n "enclosing=" -- promptpotter/application tests` prints
   `scoring_scope.py:91`, `spawn.py:321`, `identity_world.py:56`, `test_pass_cancel.py:56`. Tip: `spawn.py:321` alone.
   (`domain/cycle_line.py`'s `enclosing=True` is a `LineScope` field, not a control: the path excludes it.)
3. `around_spawn`: `run_phase_control.py:100` (def), `spawn.py:169` (its one reader), and two cites that stay true and
   are not edited, `session.py:270` and `promptpotter/application/CLAUDE.md:56`.
4. `acting` through the diagnostic opener: `git grep -n "acting" -- promptpotter/application/initialization/scoring_scope.py
   promptpotter/application/bench/held_out.py promptpotter/application/commands/measuring.py` prints 11 lines
   (`scoring_scope.py:82,84,92`, `held_out.py:170,178`, `measuring.py:51,60,66,73,81,89`). Tip: 4, `measuring.py`'s
   `paid_pass` and `grade_line_bench` lines alone.
5. `open_diagnostic`'s callers: `held_out.py:178`, `measuring.py:89`, `cli/commands/measure.py:28` (no `acting`;
   unedited). Its cites: `tests/world.py:316`, `tests/edges/identity_world.py:55`,
   `docs/operations/gate-readings.md:227`, each still true after but `identity_world.py:55` (re-worded).
6. The scope's control past `run_control()`, read and never edited: `turns.py` (`_armed`, `_TurnState` in
   `turn_state`, `honour_stop`, `wait`), `walk.py::_claim_cell`, `backend.py` (`_wait`, `_reachable_within`),
   `send_pacing.py`, `spend_book.py`, `session.py:258` (`take_pause`), `admission.py::paid_pass` (`holding.control`).
7. The row's re-test: 1 line → nothing.
8. Tests: `test_pass_cancel.py::_held_pass` hand-builds the shadow control and asks it beside the scope's; re-pointed
   to the pass's own (`run_scope().pause`). `identity_world.py::inner_seat` arms the asking outer in `enclosing`;
   re-pointed to `cycle=`, else `_resolve_inner_cell` refuses it after the link. No test deleted, none added.

## File set (every file this chain may edit; any other is a stop)
- `promptpotter/application/run_phase_control.py`: `RunControl` (docstring, the `enclosing` comment),
  `RunControl.around_spawn`, `RunBoundary` (`__init__`, docstring), and its `dataclasses` import (`replace`).
- `promptpotter/application/initialization/scoring_scope.py`: `open_diagnostic`, and the `RunControl` import it alone
  used.
- `promptpotter/application/initialization/open_cycle.py`: `arm_run_controls` (the control's lines and the comment
  above them; the `RunBoundary` import is there already), and the `replace` and `run_control` imports they alone
  used.
- `promptpotter/application/bench/held_out.py`: `verify_candidate` (its `acting` parameter and its one use).
- `promptpotter/application/commands/measuring.py`: `verify_candidate`'s call (`acting=` at `:60`),
  `grade_line_bench`'s `open_diagnostic` call (`:89`).
- `tests/edges/test_pass_cancel.py` (`_held_pass` and the import it alone used), `tests/edges/identity_world.py`
  (`inner_seat`: the control's line and the comment above it).
- A doc or layer `CLAUDE.md` line your edit makes stale (`git grep -n "open_diagnostic\|around_spawn\|RunBoundary" --
  docs '*.md'` at the tip; none is expected).
- `scripts/complexity_ledger.py::BASELINE`, by its script only, where a row falls.
Read, never edited: `inner/spawn.py`, `jobs/launcher/admission.py`, `session.py`, `scoring/turns.py`,
`scoring/walk.py`, `runner/round.py`, `presentation/cli/commands/measure.py`, `commands/dispatcher.py`.

## Symptoms (read at `2edb72be8`)

In files you own, each fixed by the link:
1. `scoring_scope.py::open_diagnostic` (`:88-95`): arms a second control on a cycle its holder already armed one for,
   its own cycle in `enclosing` and no `hold` (the row).
2. The same, under `verify_on_saturation`: the run's `enclosing` and `acting` are dropped, so an L4 inner run's
   saturation verify hears no pause on its outer, no cancel of what its run acts for, and a cell it spawned would name
   its own cycle alone as the runs around it.
3. `run_phase_control.py::RunControl.around_spawn` (`:99-102`): joins the two meanings `enclosing` holds.
4. `open_cycle.py::arm_run_controls` (`:86-88`) beside `RunBoundary.__init__` (`:207-215`): two writers of `cycle`
   and `hold`, and the second ignores the control it is opened under.
5. `RunBoundary`'s docstring (`:202-205`) says its end settles a run's stop; a run never calls `release` (its stop
   settles at `declare_stop`).
6. `held_out.py::verify_candidate`'s `acting` (`:170`) fed only the shadow control.
7. `test_pass_cancel.py::_held_pass` (`:54-59`) hand-builds the shadow control and asks both it and the scope's.
Kept, with its reason: `open_cycle.py::enter_cycle` (`:112`, `:127`) builds a `RunBoundary` to read the hold it
spares, and after the link `arm_run_controls` builds a second for the same hop. Both read the one door, each at its
own moment: `enter_cycle` runs in a worker thread at START (and at a fork's `_rebased`), where a `rescope` dies with
the thread, and the control is bound on the loop at `arm_run_controls`. Handing one boundary from the first to the
second threads a carrier through `open_launch` and `onto_fork` for one id. Do not build it.

Elsewhere, decided by the lead (2026-12-17); the lander files each with § Lander's checks' text:
8. `held_out.py::verify_on_saturation` → `verify_candidate` → `open_diagnostic` → `wiring.py::bind_cycle_session` and
   `bind_resolution`: the loop's saturation verify opens a second backend session and binds a second resolution of
   the run's own cycle inside the run, where `measure_noise_floor` scores on the run's session. Root **R23** (one
   `Resolution` reads a run); owner **chain r23f**, with R23's row "A resume binds today's two-valued reading beside
   the draw's". Not this chain's: moving the verify onto the run's session changes what it reads (that session's
   ruler clock and bank), a decision move in `controlled`.
9. `held_out.py::verify_on_saturation` files a refused `VerifyPass` with `cells=[]` wherever the verify's walk stopped
   after buying cells (`diagnostic_pass`'s `DiagnosticError` on every non-pause stop today; a skip too after this
   link), and `domain/cycle_state.py::_verify_then` reads it as "A refused pass sent nothing". Root **R13** (a fact is
   filed once, on the run that made it): the refused-pass record names what its pass bought. Owner **chain r13g**.
   Not this chain's: banking the cells on the skip path alone would be a patch.

## What the planner read (no code run, nothing trialled)
- **Leg reach**, off the `ran-lines-*.json` each leg filed in the gate's last `offline-run` at a recent tree:
  `open_diagnostic`'s body, `diagnostic_pass` and `held_out.py::verify_candidate` (through `file_graded`) run in the
  controlled entry's leg `controlled` alone (its saturation verify), and there `RunControl._outer_paused` reads
  `enclosing` and `_inbox` takes its cycle-less return. No full or straight leg reaches them, and `measuring.py` and
  `paid_pass` run in no leg of any entry: the gate's legs bench `at_end`, inside the run. `around_spawn` runs in the
  five `potter/l4-*` legs and the nested entry's `potter/l4`, under a run's control (one line: the armed branch; no
  leg reaches a control for no cycle). **No leg reaches both**: an inner spawn under a scoring pass is unreached, and
  no leg presses a pause or a skip during the saturation verify. So the B-unmoved proof has two halves: `controlled`
  (the pass under the run's control) and the L4 legs (`around_spawn`; `RunBoundary` arms every run in every leg).
  The paid-pass half is shown by P4 alone, a throwaway probe (lead, 2026-12-17: dispatched so, no holdout scenario).
- **B** is the legs' draws and requests (`offline_run.py::behaviour_keys` hashes each straight draw's trace and
  requests, never code): every leg UNMOVED leaves `behaviour_keys.json` unchanged.
- Not trialled: the link, the gate, the probes.

## The link [keys: none]. A control holds the cycle it is for; a scoring pass runs under its holder's

**Edits, by def.**
1. `run_phase_control.py::RunControl`: its docstring says what it is FOR (§ The decision, bullet 1); the `enclosing`
   comment says it never holds the control's own cycle. `around_spawn` answers `() if self.cycle is None else
   (*self.enclosing, self.cycle)`; its docstring: the runs around a run this control's run spawns, outermost first,
   ending at its own cycle, which asks; none where it is for no cycle.
2. `RunBoundary.__init__`: `opener = run_control()`; `self.control = replace(opener, commands=stores.commands,
   cycle=stores.campaigns.subject(hop), acting=(*opener.acting, *acting), hold=<its holder's job, as today>)`. The
   docstring per § The decision, bullet 3. `paid_pass` and `enter_cycle` call it unedited. `run_phase_control.py`
   imports `replace` beside `dataclass`.
3. `open_cycle.py::arm_run_controls`: the `cycle, hold = …` line and `control = replace(run_control(), …)` become
   `RunBoundary(session.store, session.hop).control`; the comment above names the door. `granted` stays (the book
   reads it). Drop `replace` from its `dataclasses` import and `run_control` from its `run_phase_control` import
   (`:88` is each one's only use).
4. `scoring_scope.py::open_diagnostic`: the `RunControl(...)`, its comment and `scoped(pause=control)` go; `acting`
   goes. The comment "Its scope spawns as `run_job`'s: a pp-self point's connector dispatches no inner run without
   it" is reworded, not deleted (its spawn half stays true: `session_scope` sets `client.workload`'s `spawn` to
   `session.py::inner_spawn_of(session)`, which `spawn.py::_spawn_of` reads): "Its scope lays the spawn as `run_job`'s (`session_scope`); which cycle asks is
   its holder's control." The docstring: the one opener of every verb that scores a cycle's points outside its loop,
   and of the loop's saturation verify; it arms no control, so the pass runs under its holder's (`paid_pass`'s
   `RunBoundary`, or the run's own). The `RunControl` import goes; `run_control` stays (`diagnostic_pass`).
5. `held_out.py::verify_candidate` drops `acting` and calls `open_diagnostic(stores, at)`; `measuring.py:60` drops
   `acting=dispatched.command_id`; `measuring.py:89` drops `acting=acting`.
6. Tests: `test_pass_cancel.py::_held_pass` reads the pass's own control: `if (pause := run_scope().pause) is not None
   and pause.pause_requested():` and the `RunControl` import goes. `identity_world.py::inner_seat`:
   `RunControl(commands=stores.commands, cycle=stores.campaigns.subject(owner))`, its comment "The outer run asks, its
   control for its own cycle (`run_phase_control.py::RunControl`); the seat's run arms around no outer here." (In
   production the seat arms `(owner,)` through `spawn.py::_run_inner_campaign`'s control; here `RunBoundary` replaces
   the armed opener's cycle, as at a fork. Its one caller, `test_inner_tasks.py:86`, reads a prompt.)

**Proof** (each printed in the report, base beside tip where both read). The base halves (P4's and `--digests`) run
on `arc/r02c` before the first edit, so no base worktree is needed.
- P1. The row's re-test prints nothing.
- P2. Census 1, 1b, 2 and 4 read their tip counts.
- P3. `python -m pytest tests/edges/test_pass_cancel.py tests/edges/test_inner_tasks.py tests/edges/test_host_coupon.py
  tests/edges/test_open_cycle.py -q` green (`test_inner_tasks.py` runs `inner_seat`; `test_open_cycle.py` runs
  `enter_cycle`, which builds a `RunBoundary`; `test_host_coupon.py`'s `_bench` is refused at admission
  (its `_Door` cases), so it checks only `grade_line_bench`'s signature and never reaches the moved code).
- P4. **A pause on a paid pass** (throwaway, never committed: delete it before the commit), run at `<BASE>` and at the
  tip. A scratch copy of `test_pass_cancel.py`'s case, beside it, whose `stop` files the press
  `CommandDispatcher(stores).dispatch(CommandCall(PauseCyclePayload(campaign_id=…, cycle_id=…), door=Door.HOST))`
  (`domain/command_payloads.py::PauseCyclePayload`, kind `CommandKind.PAUSE`) while `paid_pass` holds the filed
  cycle. The holder reads `RunPhase.SCORING` (`infrastructure/run_state.py::read_run_state`, its `scoring` branch),
  and the door accepts the press where `RunState.pause_refusal` is None (an attached producer). Then:
  - where the minted cycle opens one, enter `open_diagnostic(stores, at)` inside the pass and print, at both:
    `run_control().pause_requested()` (True at both; False at the tip is the regression this probe exists for); at
    the tip also `run_control() is run_scope().pause`, `run_control().cycle == stores.campaigns.subject(hop)`,
    `run_control().hold` equal to the pass's job id;
  - if it does not open (say so): at base and tip, after the press, print the base's shadow `pause_requested()`,
    hand-built exactly as `_held_pass` builds it at base (`RunControl(commands=stores.commands,
    enclosing=(stores.campaigns.subject(hop),))`), beside `run_scope().pause.pause_requested()`. Both True shows that
    the hold filter (`command_log.py::Controls.for_holds`) drops no press the shadow heard.
  - Why they agree: `admission.py::_pass_started` settles the inbox at START, which voids a stale press for another
    hold, and `dispatcher.py::CommandDispatcher._on_cycle` stamps every later press with the holder's job.
  - Print how the pass ends (`PassStoppedError` naming the pause). If the door refuses the press, report the refusal
    as printed: no second build, no stop.
- P5. **The legs still reach the moved code.** Run it after P6's `gate.py --against <BASE>` (whose `equals_main`
  makes the same call), on that same committed tree, P4's throwaway already deleted; it builds nothing. With
  `scripts/` on `sys.path`, take each entry's workspace as `gatehouse/offline_legs.py::equals_main` does:
  `e = leg_store.where(EntriesAsked())`, then `leg_store.workspace_of(name, e[name])`. A `LookupError` is reported
  as printed, with no second build. Count with `offline_run.py::ran_lines`:
  - the lines inside `held_out.py::verify_candidate` under `workspace_of("controlled", …)`, non-recursive;
  - the lines inside `run_phase_control.py::RunControl.around_spawn` under `workspace_of("potter", …)` and the nested
    entry's workspace (`e`'s key `last_green.py::NESTED`, `"nested"`), recursive.
  Spans come from `ast` on the tip's source. Both counts print > 0. `around_spawn` is one line, so its count proves
  the armed branch only: no leg reaches its `cycle is None` branch (its only producers were the deleted shadow and an
  inner seat before arming).
- P6. `python scripts/gate.py --against <BASE>`: every leg reads `UNMOVED; derived UNMOVED`, by count; `controlled`,
  the five `potter/l4-*` and the nested entry's `potter/l4` named. `promptpotter/assets/behaviour_keys.json`,
  `promptpotter/infrastructure/landing_key.json` and `SERVED_CONTRACT` unchanged; `python scripts/offline_run.py
  --digests` at `<BASE>` and at the tip equal.

**Stop-if** (report, never patch):
- Any leg MOVED, or any key moves (L, T, P, B): stop, named with the leg and its first moved decision or request.
- `holder(hop)` answers no job, or another than `run_grant().job_id`, where `arm_run_controls` arms (a run red with it):
  stop, named. Never a second source for `hold`.
- A hunk outside § File set, `inner/spawn.py` above all.
- A `surface-ledger` row rises: name why in the commit body, or stop.

**Keys: none.** L: no on-disk shape moves, no `STEPS` row. T: the control is hashed nowhere (`--digests` equal). P: no
served model moves. B: every leg UNMOVED (§ What the planner read).

## Lander's checks
1. `git diff --stat <BASE> arc/r02c` names only § File set; `git diff --stat <BASE> arc/r02c -- tests/journeys
   scripts/offline_run.py scripts/offline_world.py scripts/leg_store.py scripts/gatehouse scripts/gate.py
   promptpotter/application/inner/spawn.py` is empty.
2. `docs/specs/code-debt-cleanup.md`: § R02's row deleted; § R02's heading line and its table row read DONE (the
   report's text); no `STEPS` row, no key moved. `scripts/complexity_ledger.py::BASELINE` regenerated after the
   cherry-pick (r10e and r16c regenerate it too).
3. **File under § R13, owner chain r13g** (lead, 2026-12-17), verbatim:
   "- **A refused verify names none of the cells it bought** (r02c, 12-17): `held_out.py::verify_on_saturation`
   files a refused `VerifyPass` with `cells=[]` wherever the verify's walk stopped after buying cells
   (`scoring_scope.py::diagnostic_pass`'s `DiagnosticError` on every non-pause stop; since r02c a skip pressed during
   the saturation verify too), and `domain/cycle_state.py::_verify_then` reads it as "A refused pass sent nothing".
   The cells stay banked and billed while the record says the pass measured nothing. Root: the refused-pass record
   names what its pass bought, whatever stopped it; banking the cells on one stop's path alone would be a patch.
   Chain r13g. **Re-test:** `git grep -n "cells=\[\]" -- promptpotter/application/bench/held_out.py` prints nothing,
   and a verify stopped after its first cell files a pass whose `cells` names that cell."
4. **File under § R23, owner chain r23f** (lead, 2026-12-17), verbatim, and re-point R23's row "A resume binds
   today's two-valued reading beside the draw's" from "**Rides with:** R23's next chain" to "**Rides with:** chain
   r23f" (both: one `Resolution` reads a run):
   "- **The loop's saturation verify opens its own cycle a second time** (r02c, 12-17):
   `held_out.py::verify_on_saturation` → `verify_candidate` → `scoring_scope.py::open_diagnostic` →
   `wiring.py::bind_cycle_session` and `bind_resolution` open a second backend session and bind a second `Resolution`
   of the run's own cycle inside the run, where `held_out.py::measure_noise_floor` scores on the run's session. Root:
   one `Resolution` reads a run, and the loop's passes score on it. Chain r23f, with **A resume binds today's
   two-valued reading beside the draw's**. **Re-test:** the controlled entry's `controlled` leg's ran lines
   (`offline_run.py::ran_lines`) count no line inside `scoring_scope.py::open_diagnostic` (9 at `2edb72be8`)."

## Report (`report.md` on `out/r02c-report`, at most 400 words, then appendices)

First line, a checklist, each `TAKEN` with its number or `STOPPED: <the stop-if>`: [base sha] [census 1-8: base and tip
counts, new hits] [P1] [P2] [P3] [P4: what printed at base and tip; `open_diagnostic` entered or the fallback] [P5:
the two counts] [P6: legs UNMOVED by count; `controlled`, `potter/l4-*` and the nested `potter/l4`; the three key
files; `--digests` base and tip] [`doc-claims`] [BASELINE: the rows `complexity_ledger.py` moved; any raise with its
reason] [the tip's diff stat]. Then: the commit, +added/−deleted under `promptpotter/` and in test code; `test_lines`
and `test_facts` before → after; decided in-run.
Appendices:
- **CHANGELOG** (a user's view): "The verify a run sends on its own when its best candidate scores perfectly now
  follows the run's controls like the rest of the run: a skip pressed while it runs now ends that verify instead of
  cutting the next candidate, and pausing an L4 outer run also stops its inner runs' verifies."
- **Rows closed:** **A scoring pass names its cycle where a run names the runs around it**, whole. R02 is DONE: give
  the lander the § R02 heading line and the table row as they should read (probe count, `0 rows`, keys as moved by
  r02b, r02c named).
- **Rows to file:** none of your own; § Lander's checks 3 and 4 carry the lead's two. Any cut, in full.
- **Symptoms** (`file:line`, symptom, suspected root), with each of 1-7 marked fixed.
