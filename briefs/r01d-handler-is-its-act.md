# r01d-handler-is-its-act: a handler is its act, a loop press carries the hold of its ask; a kind's inner answer and retry match are its row's

## House rules
**Model: Opus.** **BASE: `origin/release/next`.** `briefs/common.md` binds you; where it differs, this brief wins.
**It differs:** (1) base is
`origin/release/next` once every WAITS-ON check holds, never a sha; (2) no wipe, no step, NO key move; (3) you file
NO ledger row and no "rows to file": what you cannot close stops the chain on a pushed green prefix and is said in
the report, under R01; (4) `gate.py --against` takes a REVISION; (5) no xdist, no WSL gate; the co-author line
names the model you run as.
**This is the rest of `r01-command-decided-by-its-handler`** (its brief, same folder, still binds for anything not
restated here; its links 1–2 landed as `2afb0ccec`). Its link 3 stopped; its link 4 was never built. Every
file:line and count below was re-read at `origin/release/next` = `9ef4b9e49` (2026-12-12, `r26f` landed): recount
each in your census at your base.
**START FROM THE WIP WORK.** `git fetch origin && git checkout -B work origin/release/next`, then
`git cherry-pick 39aea88bd f79ef0de9` from `origin/wip/r01-command-decided-by-its-handler`: by subject
`wip: r01 link 3, handlers are their act` and `wip: r01 link 3 STOPPED, a loop press's hold must be read at its
filing`. They are link 3's and nothing else; the two below them (`ae9f5a45a`, `d6d83ab3c`) are links 1–2, landed,
never picked. The pick touches 18 files and no generated one. Four of them moved on release/next since the wip's
base: `campaign_acts.py` and `tests/edges/test_checkin_draft.py` are byte-equal between the wip's link 2 tip and
release/next (clean); `CHANGELOG.md` (one added line) and `docs/specs/code-debt-cleanup.md` (one re-pointed line,
now `:210`) conflict at most on context: take release/next's side and re-make the one hunk. If the pick is worse
than the rebuild, rebuild from this brief and say so. **Never merge a generated hunk:** regenerate
(`PYTHONPATH=. python scripts/build_specs.py`, `scripts/build_ts_types.py`, `scripts/complexity_ledger.py
--rebaseline`). No `wip:` subject reaches the arc: one commit per link.
**WAITS-ON (content checks on your base; each false one stops you):**
- `git grep -q "turn_owed" -- promptpotter/application/datasets/draft_build.py` (link 1 landed)
- `git grep -q "def said" -- promptpotter/infrastructure/store/command_log.py` (link 2 landed)
- `git grep -q "class Applier" -- promptpotter/application/commands/dispatcher.py` (link 3 not landed)
- `git grep -cE "\b(LaunchRequest|Launched)\b" -- promptpotter` prints nothing; `git grep -c "class ForkStart" --
  'promptpotter/*.py'` prints nothing; `git grep -q "refused_with=filed" -- promptpotter/infrastructure/run_state.py`
- `git grep -q "AHEAD_LABELS" -- promptpotter/domain/dashboard_rows.py` (`r26f` landed: the generated contract you
  regenerate in link 4 is past it)
**THIS CHAIN MOVES NO KEY.** No landing key, behaviour key, `WORLD`, treatment digest, cell address, decision or
request moves. Run `scripts/build_specs.py` after each link and expect `landing_key.json` byte-equal (a dataclass
the dispatcher hands a handler, a `ClassVar` and a `Row` column are no field of a filed model; `git grep -c filable
-- docs/specs/data-root.generated.json` is 0). A key that moves all the same: stop on the green prefix and name the
`KINDS` row. `maintenance/steps.py::STEPS` is not yours. `SERVED_CONTRACT` (`presentation/api/served_contract.py:4`,
`4e16e878a6406c74` at base) is no key: it moves in link 4 alone, named old → new in the report.
**ROOT (R01):** a command is decided by its handler; an offer is the same function run dry.
**ROWS IT DISSOLVES (two; text and Re-test at your base, ledger § R01 `:65–102`):** **A command kind's inner refusal
and retry match ride its payload**; **An inner run's refused act says "not yours to set"** (both link 4). Link 3
dissolves no row: it closes the root's first probe (`Applier(`).
**WHAT STAYS OPEN, said in the ledger in your last commit (R01 OPEN → PARTLY; both probes read 0):** **Propose
reads the launch refusal, not its turn's** and the roadmap's held decision (`roadmap.md:47–50`): `r01b` links 5–6.
**Every launch's ending files on its box END line**: `r01b` link 7; add "waits on R18's box-line step". **A read is
filed as a command**: `r01c`, HELD; add "held: token metadata as a host tool". One thing more stays open with no row (rule 3): the
take's side of the hold, `r01b`'s, said in the report (Symptoms).
**FOREGROUND:** never end your turn on a running background sub-agent or command. **No paid call.** **THE BAR:**
readability first. Every design decision is made below; where the tree contradicts one, stop on the green prefix
and say which, never redesign. **A chain that cannot make a link's fact green stops there.**

## The shape (read before any link)
1. **The dispatcher decides what the kind's ROW and the payload's ADDRESS say, and nothing else**: the address, the
   capabilities the row and the payload alone name, the press, an inner run a kind does not take. An ask it refuses
   is never filed. Two refusals a handler's body held are of this class and move here, unfiled as today: a launch's
   second capability and a discard's draft.
2. **The handler decides everything else, after the filing**: ONE function `(dispatched) -> R`, called by
   `_applied`; what it raises is the command's end, `rejected`, its refusal kept (`_rejected`,
   `dispatcher.py:253–256`). No thunk, no second moment. What a handler asks of its caller's identity past the row
   (`_host_acts`) is the handler's, filed.
3. **THE ONE READ THE DISPATCHER MAKES FOR A HANDLER BEFORE THE FILING (the orchestrator's decision, binding): a
   loop press's hold.** The dispatcher refuses nothing on it. It is a pre-filing fact handed to the handler on its
   `Dispatched`, as `_on_draft` hands a draft's claim (`DispatchedToDraft.claim`, `dispatcher.py:177–179`), named
   by the payload's class alone (`LoopPayload`, `command_payloads.py:168`). A press is asked of the run that held
   its cycle when it was asked; read after the filing, a pause filed against run R0 reaches R1 once R1 takes the
   cycle before the act (the wip's red test). No new field on a filed row: the hold rides the `Dispatched` the
   handler is handed and lands where it lands today, on the accept's `StandingEffect`. **The read takes no lock
   and needs none:** it sits before the filing, so a holder that changes between the read and the filing only
   makes the stamp OLDER than the filing (a run already gone, whose pause reads `voided`), never a run that took
   the cycle after the ask; and a read that found no holder is refused by the handler of every kind that needs a
   run (link 3; an `auto` look-ahead stands). Do not add a lock.
4. A refusal knowable from a fold is one pure def below the doors; the handler raises it and every served offer
   reads it (`r01b`'s half; this chain adds none).

## Link 3 [no key]. A handler is its act; `Applier` goes; a loop press carries the hold of its ask
- **Wrong (at base):** `dispatcher.py::Applier` (`:117–149`) is a deferred act plus three declarations. `Applier(`
  18 in 5 files; `Applier.blocking(` 22 in 3; `Applier.for_loop(` 4 (`cycle_acts.py:136, 143, 147, 161`); 3 through
  `campaign_acts.py::_opening :79–81`; `\bApplier\b` 101 in 6 files of `promptpotter`, 16 in 4 test files. A
  handler's body refuses unfiled and its `run` refuses filed: two moments, chosen per site.
- **What the wip holds (verify, do not trust):** `Handled[R]` (`answer`, `ack`, `effect`, `erases_filing`), `_rungs`,
  the discard's `owned_draft` at `open`, `_applied` calling the handler (sync off the loop), the trail's `<kind>
  refused`, the docs, one CHANGELOG line, link 1's held fact (`test_a_new_draft_a_turn_set_up_files_no_turn`, absent
  from release/next) and one fact in `test_command_log.py`. `Applier` reads 0 in `promptpotter` and `tests` there,
  `_press_admitted` 0, `promptpotter` +345/−446. Its one defect is the hold (below). Two of its facts fall short of
  this brief and are fixed, not kept: the fork fact refuses on a lay (`payload_invalid`) where the brief's fact is
  the steer its asker may not take (`fork_laid :129–130`, `not_found`): assert the steer, keep the lay beside it if
  it costs one row; the trail fact asserts a two-line list equality: assert the `block-email refused` line and the
  applied `block-email` line by membership, never a count.
- **The decision:**
  - **One form.** A kind's handler is the function its row names, `(dispatched) -> R`: `async def`, or a plain
    `def` where its act blocks, which `_applied` runs off the loop (its one offload, where `Applier.blocking` was;
    told apart by `inspect.iscoroutinefunction`, as `read_params.py::ReadParams.answered :200`). Each handler's old
    body and its closure become one body, in that order. `_applier` (`:333–334`) goes; `_on_campaign`,
    `_on_live_cycle`, `_on_cycle`, `_on_draft` (`:431–485`) file and hand `_applied` the `Dispatched`; `Handler`
    (`:206`) is retyped.
  - **The hold rung (new; the wip's defect).**
    - **Who reads it:** `dispatcher.py::_on_cycle` (`:446–459`), at the leaf (past the `tail` recursion `:451–454`,
      so on the leaf's stores, as `for_loop :142` read `dispatched.dispatcher.stores`), after the target check
      (`:455–457`) and before `_filed`, for a payload that is a `LoopPayload` and no other:
      `self.stores.campaigns.holder(hop)` (`campaign_store.py:522`), read where `_on_cycle` reads its target.
    - **What it returns:** the holder's job id, `None` where no job holds the cycle (`None if held is None else
      held.job.job_id`, `for_loop :143` verbatim). It refuses nothing and raises nothing.
    - **How it rides:** a subclass `DispatchedToLoop[P](DispatchedToCycle[P])` with ONE field `hold: str | None`,
      built by `_on_cycle` for a `LoopPayload` (`DispatchedToLoop` reads 0 at base; a field on `DispatchedToCycle`
      would read `None` for "not read" on every other cycle kind: not that). The four loop handlers are typed by it.
    - **How the handler uses it (two strings, no callable; the wip's `standing` took a `Callable[[RunState],
      str]` and lives in `dispatcher.py`: both go):** ONE def in `cycle_acts.py`, beside its four callers,
      `accepted_standing(hold: str | None, refusal: str, unheld: str = "") -> <wrapper>[None]`: pure, so its rule
      is a table (`tests/CLAUDE.md` § Three tiers). Each loop handler reads `campaigns.run_state(hop)` in its own
      body (after the filing) and passes `dispatched.hold`, its kind's refusal of that state as *refusal*, and as
      *unheld* the sentence its kind says of an ask that found no job holding the cycle. The def raises
      `ConflictError(said, code="command_rejected")` where `said := refusal or (unheld if hold is None else "")`
      is non-empty (the act's run state first, so an inner run's sentence and a run gone since keep base's
      words), else returns the wrapper `accepted` with `StandingEffect(hold=hold)`. It never calls `holder`. It never refuses on a hold that MOVED since
      the ask (a non-`None` hold another run replaced is accepted and stamped the ask's: the red test). The name is
      grep-free: the wip's `standing` collides with module-level `standing` at `application/health.py:224` (r20b's
      file) and `measurement_archive.py:162`; `accepted_standing` reads 0.
    - **The unheld ask is refused by the handler, filed, in base's words (the orchestrator's decision, binding).**
      At base every admission of a pause, a skip, arms and a ONE-ROUND look-ahead needs a job holding the cycle
      (`phases.py:313` `producer.attached`, `:318` `_walking`, `:332` walking or `QUEUED` / `STARTING`, `:340`
      `GATE`; each is a holder's state, `run_state.py:58–66, :110–115`), so base refused each on an unheld cycle
      and the refusal read at the act must not lose that: accepted with `hold=None`, a press no run takes
      (`for_hold`) and no run state reads is accepted and inert until a boundary voids it. Per kind, *unheld* is:
      | kind | *refusal* (the act's run state) | *unheld* |
      |---|---|---|
      | `pause` | `state.pause_refusal` | `PAUSE_NO_RUN` |
      | `skip-searchpoint` | `state.skip_refusal` | `SKIP_NO_WALK` |
      | `submit-arms` | `state.arms_refusal(keep)` | `ARMS_NO_GATE` |
      | `set-sample-lookahead`, one round | `state.lookahead_refusal` | `LOOKAHEAD_NO_RUN` |
      | `set-sample-lookahead`, `auto` | `""` | `""` (a mode: it stands on hold `None`, as at base) |
      The three new names (each reads 0 at base) are the literals at `phases.py:313, :325, :341` made constants
      beside `LOOKAHEAD_NO_RUN` (`:259`), byte-equal, each read by its `RunState` property and its handler: no
      sentence is spelled twice. `webapp/lib/served-values.generated.ts:4590` holds the skip sentence: a build
      that moves that file means a sentence changed: stop. No `Row` column, no flag on the `Dispatched`, no second
      read of `holder`.
    - **Who shares the rung:** all four `LoopPayload` kinds (`pause`, `skip-searchpoint`, `submit-arms`,
      `set-sample-lookahead`), because every reader of the stamp reads it for every loop press
      (`command_log.py::CommandBook.untaken :353–366`, `_standing_for :368–371`, the launch's `sparing`,
      `initialization/open_cycle.py:129`; `Controls.for_hold :84–85` for the pause). A look-ahead disarm ends
      `applied` and stamps nothing, as today (`cycle_acts.py:154–159`). A launch at depth presses its own
      look-ahead from its job, past the act that holds it on its cycle (`launching.py:675–679`): the hold read is
      that job. **Stop and name it** if that press reads hold `None` in any launch fact or offline leg (a
      one-round press would now be refused there): the claim's order is not yours to move.
    - **Every door reaches the rung:** a command is filed at ONE site (`dispatcher.py:493`, `_filed`), a
      `CyclePayload` reaches it through `_on_cycle` alone (`open :372–373`), and `StandingEffect(` is built at one
      site in `promptpotter`. REST, the terminal, the webapp, the host surface and an embedded run all call
      `dispatch` or `open`; so do the two presses the engine files itself (`launching.py:258` a cancel's pause,
      `:475` a fork's parent's, whose refusal is suppressed as today `:476–477`).
    - **Why the red test goes green (by reading, not run: prove it):**
      `tests/edges/test_open_cycle.py::test_a_pause_admitted_as_its_run_releases_never_reaches_the_next_run`
      (`:299–339`, UNEDITED; green at base, red on the pick). `pause("late")` is `open` alone: the rung reads R0's
      job (`launch()` claims the cycle before `enter_cycle`, `:313–316`), then files. R0 stops, drains, releases
      (its `void_inbox` finds `late` filed, not accepted: untouched), its job is withdrawn; R1 claims and enters
      (its `void_inbox`, `open_cycle.py:129`, likewise). `late.act` runs the handler: `pause_refusal` reads R1
      attached (empty), the hold is R0's job, not `None`, so *unheld* is not asked; the accept is stamped R0's.
      `r1.control.pause_requested()` reads `CommandBook.controls`, which drops a pause whose hold released
      (`command_log.py:340`), then `Controls.for_hold(R1)`; `CommandBook.status` reads `voided` (`:312–315`,
      `hold_released` of R0's job). `own` is asked while R1 holds, stamped R1's, and reaches it.
    - **Two interleavings, each pinned by a fact and said in the report** (both need the act apart from its
      `open`: a host's task door, or a slow filing):
      - **No job holds the cycle at the ask and one takes it before the act.** Base ended the press `rejected`
        (the refusal was the ask's); the pick accepts it with `hold=None`, inert. Now it is `rejected` by its
        handler, as at base, in base's words (the table above). Fact (green at base, red on the pick, green
        after), in `tests/edges/test_command_log.py` on the red test's setup (`tests/edges/conftest.py`'s
        `built_stores`, `declared_launch`, `minted_root`; its `launch()` copied, `test_open_cycle.py` unedited):
        a pause and a one-round look-ahead, each opened on the unheld cycle and acted after a launch entered it,
        end `rejected` with `PAUSE_NO_RUN` / `LOOKAHEAD_NO_RUN` kept as their refusal, the run is not asked to
        pause and its look-ahead reads unarmed; an `auto` look-ahead opened and acted the same way ends
        `accepted` with `StandingEffect(hold=None)` and the run reads it armed. A skip and arms need a walk and a
        gate that setup has not: they are proven by a RULE row on `accepted_standing` (`tests/rules/`): empty
        *refusal*, a sentence as *unheld*, hold `None` → that sentence raised; a hold → accepted, stamped it;
        empty *unheld*, hold `None` → accepted, stamped `None`.
      - **A job holds the cycle at the ask and none does at the act.** Base accepted it stamped that job (the
        refusal was the ask's) and it read `voided`; now the act's run state refuses it and it ends `rejected`
        with the kind's own sentence. No new fact: say it in the report.
  - **Two refusals go to the dispatcher, unfiled as today** (rule 1):
    - **A launch's second rung.** `_rung` (`dispatcher.py:226–233`) becomes `_rungs`, answering every capability
      the row and the payload alone name (a fork's steer needs the cycle's served narrowing, `fork_laid :129` →
      `pipeline_resolve.py`, so it stays the handler's, filed): its kind's (a cancel's, the command's it stops, as
      today), and for a `LaunchPayload` whose `lookahead` is set, `CommandKind.SET_SAMPLE_LOOKAHEAD.capability` too.
      `require_rung` (`:384–388`) asks each, at `open :351` and again in the job's act (`launching.py:674`: a
      look-ahead rung lost since the ask now refuses before `_ACTS`, where today it surfaces at `:679`, after the
      mint and the admission; say it in the report). `launching.py::_press_admitted` (`:165–169`) and its four calls
      (`:380, 407, 493, 591`) go. Holders of the name: `command_kinds.py:239, :452–453` (`filable`'s docstring gains
      this third refusal outside the offer), `access-model.md:32`.
    - **A discard's draft.** `open`'s last arm (`:380–382`) asks `owned_draft(self.stores, payload.draft_id)`, off
      the loop, of a payload that is `DraftAddressed` (`DiscardDraftPayload`, `command_payloads.py:485`, the one
      such payload that is no `DraftPayload`) before the filing; `campaign_acts.py::discard_draft :132` reads the id
      off its payload. It sits after the retry match (`:364–370`), so a retried discard still answers its first act.
  - **Every other refusal past the address is filed and ended `rejected`.** That is what the loop presses,
    `start-run`, the mints and the passes do today; it becomes true of the refusals a handler's body raised unfiled:
    `launching.py::fork_laid :125` (called `:409`) and `fork_cycle`'s `campaign_dataset :410`,
    `campaign_acts.py::edit_draft_campaign :116` (`patched_draft`), `resolve_origin :180–192`,
    `account_acts.py::_host_acts :94`, `grant_delegation :110–123`. (`edit_draft_campaign :116` and `resolve_origin
    :177` call `owned_draft` for the file; `_on_draft :464` already refused another's draft, so they refuse
    nothing.) Reword `open`'s docstring (`:347–349`) to rules 1 and 3 above. Comments this makes stale go or are
    reworded: `campaign_acts.py:178–179` and `launching.py:408` ("before it is filed"), `cycle_acts.py:125–126`
    (it sits above `read_payload_file`, which it does not describe: it moves onto the loop def).
  - **What that moves at a door, named so no review finds it:** (a) REST, the terminal, the webapp and a host's
    inline call await the act (`dispatch`), so each still answers the refusal itself: only the log moves. (b) A
    host's TASK door answers after `open` (`host_surface.py::_open :441–455`): of the moved refusals only
    `resolve-origin`'s reach it (`answering="task"`, no launch), and they read as a failed task holding the kept
    refusal where they were the call's error; a launch's still raise through `await act` (`:448–451`). Reword that
    docstring (`:442–444`). (c) A retry of the SAME payload under its key re-asks, as before (a rejected filing
    satisfies no key, `command_log.py::keyed :395–396`); a CORRECTED payload under the same key is now refused
    `idempotency_key_reused` (`:385–391`), as it is today for every kind refused past its filing. A host
    (`host_surface.py:158`) and any API client that reuses a key meet this; the webapp and the terminal mint one per
    send. (d) No door sends `resolve-origin` as a question (link 1), so `resolver_not_owed` is filed only for a
    caller that sent one unowed on purpose or lost a race with another door's turn. (e) A tenant's `block-email`
    (any `_host_acts` kind) at the API door is filed on its own log and ended `rejected` `administered_by_host`.
    Reword `access-model.md:16`: the six are refused to any account but the host and at the API door, FILED and
    ended `rejected`, so none is an inbound route; and `Applier`'s `erases_filing` there names the wrapper's field.
  - **A rejected filing says so on the account trail.** `infrastructure/store/account_trail.py::workspace_lines`
    (`:113–114`) emits one line per filing and `TrailLine` (`:28`) carries no status. There, a filing whose
    `book.status(command_id)` is `rejected` is worded `f"{command.kind} refused"` in its line's `what`; every other
    line is byte-equal. Its readers print `what` as served (`application/views/trail.py:10, :21`); none branches on
    a kind's name (`git grep -n "\.what ==" -- promptpotter tests`: 7 hits, each an account event or `RUN_STOPPED`).
    At the API door a refused write already leaves a `request_refused` line (`main.py:151–162::_bank_refusal`,
    unedited: `main.py` is r20b's), so a refused API command reads two lines: the trail fact asserts the `<kind>
    refused` line, never a line count.
  - **What a handler's answer cannot say rides ONE wrapper it returns**, a small frozen dataclass in
    `dispatcher.py` holding the answer with `ack`, `effect` and `erases_filing` (the wip's `Handled`; the name reads
    0 at base). A handler that wraps on any path wraps on every path and is annotated with the wrapper of its
    answer, never a union (`set_sample_lookahead`'s disarm and `delete_account`'s host path return it with the
    defaults). Four constructions replace all 44 returns: the loop def above, `_opening`'s `DraftOpenedEffect`,
    `start_checkin`'s `accepted` (`launching.py:609`), `delete_account`'s self-erase (`account_acts.py:146`).
    **One effect rule, in `_applied`:** the wrapper's effect where it sets one, else `Applier.effect`'s rule
    (`:129–132`: a `LaunchAnswer`'s every job, else none), bare or wrapped. So the wrapper's field is `effect:
    CommandEffect | None = None` (the wip's defaults to `NoEffect()`, so its `_handled :132–138` applies the
    launch rule to a bare answer alone and BOTH wrapped launches restate it by hand: `launching.py:574`
    `start_checkin` and the test stub `test_command_log.py::started :376`). After: `start_checkin` and the stub
    set `ack` alone, `LaunchedEffect(` reads 1 in `application/commands/` (the rule), and the two effects no rule
    derives stay hand-set (`DraftOpenedEffect`, `StandingEffect`). A wrapped launch that must still name
    `LaunchedEffect` after the change: stop and name it.
  - **A handler answering nothing is annotated `-> None`** (wrapped: the wrapper of `None`). `command_answer`
    (`:277–288`) and `replay_of` (`:317`) read `None` where they read `object`, the wrapper's answer where it is
    wrapped, so such a kind's route stays 202 (`routers/commands.py:137–138`) and its retry answers nothing.
    `CommandDispatcher.answer` (`:336–341`) keeps its runtime signature and its identity check, and gains the
    overloads (sync or async, bare or wrapped) that keep its `R` the ANSWER: a caller's `.result` is typed as today.
  - **A handler whose act returned a value under `Applier[object]` returns nothing** (never its act's own model:
    that would turn its route into a 200 with a body and trip `replay_of`): `post_bulletin` (`Bulletin`),
    `set_coupon` (`CouponGrant`), `delete_account` (`AccountDeleted`), and the `list` / `bool` of block, unblock
    and revoke-grant. The terminal's `--json` loses its `answer` for those THREE, which no route ever served
    (`presentation/cli/commands/writes.py:71` dumps a `BaseModel` alone, unedited): say it in the report and in one
    `CHANGELOG.md` line under `## [Unreleased]` § Changed. The original brief and the wip's CHANGELOG line name a
    fourth, `set-concurrent-cycles`: at base its `_apply` (`cycle_acts.py:101–102`) discards `quota`'s `User` and
    answers `None`, as unarchive's does (`campaign_acts.py:56–59`), so it loses nothing: correct the picked line.
- **Signatures that HOLD (fenced callers read them):** `CommandDispatcher(stores).answer(<handler>,
  CommandCall(…))` with `.result`, `.dispatch(call)`, `.open(call)`, `CommandCall`'s fields,
  `CommandOutcome.{result, answer, accepted, ack}`, `Opened`, the importable names `launching.{start_run,
  fork_cycle, mint_campaign, mint_head_to_head, job_act, fork_preview}` and `measuring.held_out`
  (`scripts/offline_run.py:555, 928, 1418`; `tests/world.py:425`; recount their imports), `dispatcher.
  _HANDLER_PACKAGE` and every `Row.handler` resolving to a callable (`scripts/gatehouse/engine_probes.py:134–153`),
  `command_answer` and `launches` (`host_surface.py:40–42, 448`; `main.py:27, 319`; `routers/commands.py:12, 131`).
- **First, prove the shape** (before any further edit): a table of all 44 kinds (`git grep -cE "^\s+[A-Z_]+ =
  Row\(" -- promptpotter/domain/command_kinds.py` reads 44; bare `Row(` reads 46): handler, sync or
  async, what its body raised unfiled, what it returns, wrapped or bare, and for the four loop kinds the rung and
  its *unheld* sentence. A
  fifth wrapper construction that sets `ack`, `effect` or `erases_filing` (the two defaults, a disarm's and
  `delete_account`'s host path, are not counted), or a SECOND handler whose read must run before the filing for correctness: stop and
  name it. The hold is the only one sanctioned.
- **Owed from link 2 (held: green at base, never red; it rides this link's commit):** an EDGE fact in
  `tests/edges/test_command_log.py` that a filed `PauseCyclePayload(reason="x")` reaches
  `read_run_state(...).stop.detail` as `x (pause by <who>)`. It proves `command_log.py::_Inbox._arm` (`:145–168`,
  `:153`) passes the reason into `PauseAsk` and both readers read `PauseAsk.said` (`:58–62`):
  `infrastructure/run_state.py:86` and `run_phase_control.py::RunControl.take_pause :139–141`. The setup to copy:
  the fact at `:427–447` dispatches a reasoned pause (`reason="stop"`) under a `paid_pass`. A fact of its own
  beside it, or that fact extended (`tests/CLAUDE.md` decides), asserts `stores.campaigns.run_state(hop).stop.detail
  == f"{reason} (pause by {acting_principal(stores.identity).display})"`, then, LAST, that
  `RunBoundary(stores, hop).control.take_pause()` answers the same words: `take_pause` acks the pause `applied`,
  which un-parks the cycle `:446–447` asserts parked. The rule fact (`tests/rules/test_command_log.py`) is unedited.
- **Holders by def:** `dispatcher.py` as above; `cycle_acts.py:41, 63, 98, 107, 135, 141, 146, 152, 167, 180`;
  `launching.py:165–169, 377, 404, 491, 557, 588`; `campaign_acts.py:52, 72, 79, 97, 102, 107, 112, 130, 174, 224`;
  `measuring.py:40, 71`; `account_acts.py:36–171`; `account_trail.py:113–114`; tests' stub handlers:
  `edges/spend_world.py:27, 153`, `edges/test_command_log.py:20, 89–90, 342, 365–371`,
  `edges/test_cycle_holds.py:19, 276–280`, `edges/test_pass_cancel.py:16, 86–87, 264–268`; docs:
  `application/CLAUDE.md:42` (gains: a handler is its act; the dispatcher's one read for it is a loop press's
  hold), `:61`; `domain/CLAUDE.md:13` (read it; edit only if it says what moved); `docs/operations/access-model.md:16,
  :32`; `host_surface.py:442–444`; the ledger's one citation outside R01, `code-debt-cleanup.md:210`
  (`dispatcher.py::Applier.erases_filing`, re-pointed to the wrapper's field; that row's root is not built).
  `domain/command_effects.py::StandingEffect` (`:18–23`) already says "the hold it was admitted against": a filed
  model, unedited.
- **Probe:** `git grep -cE "Applier\(" -- promptpotter` 18 in 5 → 0; `git grep -cE "\bApplier\b" -- promptpotter
  tests` 117 in 10 → 0; `git grep -c "_press_admitted" -- promptpotter` 5 → 0; `git grep -c "\.holder(" --
  promptpotter/application/commands/dispatcher.py` 1 → 1 (in `_on_cycle`) and `-- promptpotter/application/
  commands/cycle_acts.py` 0 → 0; `git grep -c "LaunchedEffect(" -- promptpotter/application/commands` 1 → 1 (2 on
  the pick); `git grep -cE "in flight to pause|being scored to skip|not holding for a round" -- promptpotter` 3 →
  3 (each once, a constant's); `git diff --shortstat origin/release/next HEAD -- promptpotter` deletes more than
  it adds.
- **Facts (each red at base unless said):** the red test above, unedited, green (green at base, red on the pick);
  the unheld-ask fact and the rule row above (the fact green at base, red on the pick); a fork
  whose steer its asker may not take reads `rejected` on the log with its refusal kept, and cut nothing; a turn
  sent unowed reads `rejected` `resolver_not_owed`, and paid nothing; a `new --draft` of a draft a turn set up
  leaves the account's log holding no `resolve-origin` (green at base: held; the wip's fact); a refused host act
  reads `<kind> refused` on the trail, an applied one its kind alone; a launch naming a `lookahead` its asker's
  rung does not hold, and a discard of another's draft, each leave the log byte-equal (green at base: held); the
  owed pause-reason fact (held). A fact in a fenced file (`tests/world.py`, the offline legs) that reads a moved
  refusal as unfiled, or any fact at base that presses a pause, a skip, arms or a one-round look-ahead on a cycle
  no job holds and reads it `accepted`: stop and name it. Unedited and green: `test_command_log.py:389–424` (an inner address stays
  unfiled), `:259` (a filing that raised reads unfiled), `:451–475` (a loop command taken or voided), every retry
  fact, `test_open_cycle.py` whole.

## Link 4 [no key]. A kind's inner answer and retry match are its row's; the offer says each kind's own refusal
- **Wrong (at base; `dispatcher.py` lines are before link 3, find them by def):** "may this kind act on an inner
  run" has three holders: the payload `ClassVar` (11 in `command_payloads.py`: the base's `:165`, 8 sentences `:175,
  181, 276, 306, 312, 321–323, 347, 359`, 2 `None` `:224, 419`), read by `dispatcher.py::_inner_refusal`
  (`:241–245`, asked `:359–360`) and `hierarchy_subtree.py:480–482`; `RunState`'s `if self.inner` arms
  (`phases.py:300, 311, 323, 338`) with the four sentences at `:253–258`; `launching.py:250–251`.
  `CommandPayload.unmatched` (`:109, 813, 830`) is the same kind of fact, read at `dispatcher.py:364`,
  `command_log.py:452`, `command_payloads.py:864`. The served offer drops the inner-refused kinds and says
  `FILABLE_REFUSAL` ("not yours to set") for them (`command_kinds.py:458–463`, `account.py:207, 234`,
  `domain/hierarchy.py:181`, `hierarchy_subtree.py:488`, `webapp/lib/hooks/useFiles.ts:23`).
- **The decision:**
  - **Three `Row` columns** (`command_kinds.py:81–100`, and their annotations on `CommandKind :106–115`; all three
    names read 0 at base):
    - `cancellable_acting: bool = False`: a `cancel` stops it while it still acts (a paid pass reads its cancel as
      its pause); `True` on `verify-candidate` and `held-out` (`:233–237`), the two rows `measuring.py` answers. Its
      one reader, `cycle_acts.py:55`, reads `kind.cancellable_acting`; `cycle_acts.py::_PASS_KINDS` (`:36–38`, the
      handler-string prefix) and its comment go. Probe: `git grep -c "_PASS_KINDS" -- promptpotter` 2 → 0.
    - `on_inner: str | None = None`: the sentence an inner run refuses the kind with; `None` for a kind that
      addresses no cycle hop; the named constant `ACTS_ON_INNER = ""` for one that acts there (look-ahead, verify).
    - `retry_keyed: bool = True`: whether a retry is matched on its key; `False` for `set-api-key` and
      `mint-api-token`.
    The six sentences move into `command_kinds.py` byte-equal, as named constants the rows read: the four
    `INNER_LAUNCH_REFUSAL`, `INNER_PAUSE_REFUSAL`, `INNER_ARMS_REFUSAL`, `INNER_SKIP_REFUSAL` keep their names
    (`phases.py:253–258`), `_OUTER_OWNS_TREE` becomes `INNER_TREE_REFUSAL` (`command_payloads.py:299`) and the
    limits sentence `INNER_LIMITS_REFUSAL` (`:321–323`). `LOOKAHEAD_NO_RUN` (`phases.py:259`) stays.
  - **`held-out`'s row leaves `on_inner` unset.** Its payload is a `LiveCyclePayload` (`:438–442`): it names a
    campaign, the dispatcher resolves its root's live cycle (`dispatcher.py::_filed_on`, `:421–424`), and it
    carries no `descend`, so it never addresses an inner hop. Say so in one comment on its row.
  - **The must-answer check moves** from `__init_subclass__` (`command_payloads.py:124–125`) into that file's
    complete-at-import block (`:848–873`): a kind whose payload is a `CyclePayload` and whose row's `on_inner` is
    `None` fails there; the secret check (`:864`) reads the row's `retry_keyed`.
  - **Readers, one rule each:** `open` asks the row at the address (a `CyclePayload` with a `descend` whose kind's
    `on_inner` is non-empty (`ACTS_ON_INNER` is `""`); unfiled, class and code `inner_cycle_unaddressed` as today);
    `RunState`'s four arms each return the named constant its kind's row reads (they answer `str`, the column is
    `str | None`); `launching.py:251` reads `CommandKind.PAUSE.on_inner` (its import `:98` goes; `:250`'s `slot ==
    "spawner"` stays, `r01b`'s); the dispatcher's retry match and `command_log.py:452` read `kind.retry_keyed`.
    `_inner_refusal` and the eleven plus three `ClassVar`s go. `command_payloads.py:27`'s import goes.
  - **The offer is served per reason.** `filable_refusal: Said` on the account read (`account.py:207`) and on
    `CampaignDeep` (`domain/hierarchy.py:181`) becomes `filable_refusals: list[RefusedKinds]`, described "The kinds
    outside `filable`, grouped by what a control for one says." `RefusedKinds` is a `FrozenModel` in
    `command_kinds.py` beside `FILABLE_REFUSAL`: `kinds: list[CommandKind]`, `said: Said`. ONE def there builds the
    list, `refused_kinds(identity, *, inner: bool)`, read by `account.py:234` (`inner=False`) and
    `hierarchy_subtree.py:481–488` (`inner=bool(inside)`):
    - first, the kinds outside the reader's rung (`CommandKind` not in `filable(identity)`), under `FILABLE_REFUSAL`;
    - then, where `inner`, one group per sentence among the kinds the reader holds whose `on_inner` is a sentence,
      in `CommandKind` order of each group's first kind: `Said(key="inner_run", tone="quiet", label=<the sentence>)`;
    - a kind is in at most one group (the rung's wins); an empty group is not served.
    `filable` stays the kinds the reader may file there: inside an inner tree, `filable(identity)` less every kind
    of an inner group: `filable(identity)` keeps its signature, and `hierarchy_subtree.py` subtracts the inner
    groups' kinds. Generated files regenerate (`scripts/build_specs.py`; `scripts/build_ts_types.py` for
    `types.generated.ts` (`:68, :647`) and `served_contract.py`; `served-values.generated.ts` holds no `filable`
    and does not move). Webapp, following the generated type: `useFiles.ts:11–12, :23` answers a KIND's refusal,
    `refusal: (kind: Filable) => Said | null` (the `said` of the group holding it), where it held one `Said`; its
    two readers ask it for their kind, `components/account/AccountPreferencesTab.tsx:35` (`set-user-settings`) and
    `components/shell/remote/RunLimitsControl.tsx:208` (`set-limits`, the control an inner run refuses), each
    reading `?.label` as today; the other 12 `useFiles(` call sites (14 calls in 13 files, one a test) read no
    refusal and are untouched;
    `AccountProfileTab.test.tsx:19` follows. No other webapp file is yours.
- **Holders that follow the moved names:** `tests/edges/test_command_log.py:53` (the import of
  `INNER_PAUSE_REFUSAL` re-points to `command_kinds`; `:403` reads the same name, unedited), `launching.py:98`;
  `tests/edges/test_command_log.py:507` reads `k.retry_keyed` (it read `PAYLOAD_MODELS[k].unmatched`); the
  docstrings at `account_acts.py:58, :74` say its row is not `retry_keyed`; `phases.py:252`'s comment; the ledger's
  R01 prose that names `inner_refusal` goes with its rows. No other test or script holds a moved name (`git grep
  -nE "inner_refusal|\.unmatched|filable_refusal|INNER_\w+_REFUSAL" -- tests scripts`: the three lines above).
- **Probe:** `git grep -c "inner_refusal" -- promptpotter` 21 in 4 → 0; `git grep -cE "inner_refusal:
  ClassVar|unmatched: ClassVar" -- promptpotter` 14 → 0; `git grep -c PAYLOAD_MODELS --
  promptpotter/application/hierarchy_subtree.py` 2 → 0; `git grep -c "filable_refusal\b" -- promptpotter webapp` 8
  in 6 → 0.
- **Facts:** a rule table, kind → inner sentence or acts there, equal to the eight-and-two of the base; a deep
  read inside an inner tree serves `delete-cycle` under its own sentence and under no "not yours to set" (red at
  base); `test_command_log.py:389–424` unedited; one webapp fact where `webapp/CLAUDE.md` § Testing posture admits
  it: a drilled-in inner run's limits control says the inner sentence. `--against` may read `derived MOVED
  served.json` on a leg whose served read holds the account or a deep read; name each.

## Owns
The defs and holders above, wherever they lie. Whole files: `application/commands/*.py`. **Shared (the named defs
alone):** `domain/command_kinds.py` (the `Row`, its three columns, the sentences, `RefusedKinds`, `refused_kinds`,
`:239`, `:452–453`), `domain/command_payloads.py` (the `ClassVar`s, `:27`, `:124–125`, `:848–873`),
`domain/phases.py:252–259`, the three no-run literals `:313, :325, :341` (link 3's constants) and `RunState`'s
four inner arms, `infrastructure/store/command_log.py:452` (nothing
else: `PauseAsk`, `_Inbox` and `Controls` are read, not edited), `infrastructure/store/account_trail.py:113–114` and
`_command_line`'s parameter name, `application/account.py:207, :234`, `application/hierarchy_subtree.py:480–488`,
`domain/hierarchy.py:181`, `application/host_surface.py:442–444` (a docstring), `application/CLAUDE.md:42, :61`,
`docs/operations/access-model.md:16, :32`, `docs/specs/code-debt-cleanup.md:31, :65–102, :210`, one `CHANGELOG.md`
line, the generated files (regenerated, never hand-edited; **the lander rebases them by regenerating**),
`scripts/complexity_ledger.py::BASELINE` (`--rebaseline` in the last commit, no row raised unsaid). Tests:
`tests/edges/test_command_log.py`, `test_cycle_holds.py`, `test_pass_cancel.py`, `spend_world.py` (the stub
handlers, the named lines, the added facts, alone), the one added fact in `tests/edges/test_checkin_draft.py`,
`tests/rules/test_<path>.py` for link 3's `accepted_standing` row and link 4's table. Webapp: `lib/hooks/useFiles.ts`,
`components/account/AccountPreferencesTab.tsx`, `components/shell/remote/RunLimitsControl.tsx`,
`components/account/__tests__/AccountProfileTab.test.tsx`, one admitted fact's home.
**Abreast in the cloud; shared files, each on disjoint hunks, regenerated or re-made by whichever lands second:**
- `r13e-no-false-zero` (it carries `r13d`'s three commits): the generated contract
  (`webapp/lib/api/types.generated.ts`, `presentation/api/served_contract.py`, `docs/specs/openapi.generated.json`;
  link 4 alone moves them here). `docs/specs/events-asyncapi.generated.json` is its alone and
  `webapp/lib/served-values.generated.ts` no running chain's (`r26f` landed it): a move of either here is a bug.
- `r13e`, `r20b-edge-review-fixes`: `scripts/complexity_ledger.py::BASELINE`, `CHANGELOG.md` (your one line),
  `docs/specs/code-debt-cleanup.md` (yours: R01's lines and `:210`; theirs: other roots' rows).
- `r20b`: `docs/operations/access-model.md` (yours `:16, :32`; theirs `:47, :54`): the ONE hand-written file
  shared beyond the changelog and the ledger.
**Fenced (theirs; read, never edited):** `r13e`: `domain/arm_reading.py`, `scoring/turns.py` (it calls
`run_control()`'s takes, which you do not edit), `application/served_dashboard.py` (`cycle_acts.py` imports
`current_caps`), `domain/dashboard_fold.py`, `tests/journeys/served_leg.py`, `tests/rules/test_arms.py`. `r20b`:
`config/settings.py`, `application/health.py`, `main.py`, `presentation/mcp/server.py`.
**Never touch:** every webapp file not named above, `domain/dashboard_rows.py` (`cycle_acts.py` imports
`ArmedCaps`), `views/render/answers.py` (`r26f`'s, landed; no link here needs them); `application/
run_phase_control.py`, `infrastructure/run_state.py`, `infrastructure/holders.py`, `command_log.py`'s `Controls`,
`_Inbox` and `CommandBook` (the take's side of the hold: see Symptoms); every file under `application/jobs/`,
`domain/records/box.py`, every file under
`application/maintenance/` (`landing_key.json` by hand), `tests/edges/step_homes/`,
`tests/edges/test_landing_steps.py`, `deploy-linux/`; `scripts/gatehouse/`, `tests/world.py`,
`scripts/offline_world.py`, `scripts/offline_run.py`; `tests/edges/test_open_cycle.py`;
`tests/edges/security_world.py`, `test_job_registry.py`, `test_job_worker.py` (no running chain holds them now, and
no link here needs them: `test_command_log.py:17` imports two names from `security_world` and edits none);
`domain/command_effects.py`, `domain/command_events.py` (filed models); `domain/hierarchy.py::RunAdmission`,
`datasets/draft_build.py`, `domain/checkin_draft.py`, `launching.py:250` (`r01b`'s); every `r01c` holder (the
`LIST_API_TOKENS` row, `read_params.py`, `ApiTokens.tsx`, `lib/api/account.ts`, `test_bearer_tokens.py`,
`playwright.config.ts`, `webapp/e2e/`); `infrastructure/store/stores.py` (R06); `optimizers/**`, `variation/`, every
`pipeline.yaml`; `docs/specs/roadmap.md`; **the live box**.

## Proof
- **Each link:** its probes, its facts and `gate.py --changed`; each lands green alone, and a prefix ending at link
  3 leaves one handler form in the tree.
- **Where a new fact lives** (`tests/CLAUDE.md` § Three tiers): a rule in `tests/rules/test_<path>.py` (link 3's
  `accepted_standing` row, link 4's table); an edge fact in `tests/edges/test_command_log.py` (links 3 and 4, the owed fact, the unheld-ask fact) and
  `tests/edges/test_checkin_draft.py` (the wip's one).
- **At the tip:** the full gate, then `gate.py --against <your base>`: the landing key, every behaviour key,
  built-in fingerprint, the estimator, `WORLD`, every treatment digest and each leg's round decisions and requests
  UNMOVED (`potter/l4` among the lines). What MAY move, each named per leg in the report and nothing else: the
  `derived` verdict's served files (link 4). The generated files move in link 4 alone, by their scripts.
- **Parity (`refactor-arcs.md` five-door row), per changed capability:** a refused ask filed and rejected, and
  worded so on the trail (one `CommandDispatcher` and one trail below all five; the host's task door alone answers
  it differently, link 3 (b)); a loop press stamped with the hold of its ask and refused where the ask found
  none (the dispatcher's read and the handler's refusal, below every door); the
  inner answer (the row's, below every door; the webapp's two controls follow the served groups).
- **Docs in the commit of the code they describe.** Ledger hunks named in each commit body: link 3 re-points
  `:210`; link 4 deletes its two rows and edits R01's own lines, nothing else: status OPEN → PARTLY, its probe line
  (`:67–68`) to "`Applier(` 0 · `inner_refusal` 0", the three standing rows' additions (House rules), and the table
  row `:31` to `PARTLY | Applier( 0 · inner_refusal 0 | L (r01c) | r01b: decision: a last claim's refusal, R18's
  box-line step; r01c: decision: token metadata as a host tool`. The heading stands.

## Symptoms (each assigned; list every other one you meet, fixed in the link where one edit in an owned file closes it)
- **Fixed in link 3:** `Applier.for_loop` (`dispatcher.py:142`) read the hold after the refusal, both at the ask,
  and the wip's `standing` read both at the act, through a callable its caller passed: the hold is the ask's (the
  rung), the refusal the act's, each read once, by the handler's own body. An unheld ask accepted with
  `hold=None` was a press the system held and no read reported: its handler refuses it.
  `launching.py:382`'s comment gives the retry as the reason `_start_refused` sits in the act, and `open` answers
  a retry before any handler runs (`:364–370`): the comment goes. `cycle_acts.py:125–126`'s comment describes the
  loop presses and sits on `read_payload_file`: it moves.
- **Answered in link 4:** `LiveCyclePayload` (held-out) answers no inner question: its row says why it is unset.
- **Fixed in link 4:** `cycle_acts.py:38` finds the pass kinds by a handler string's prefix: the row's
  `cancellable_acting` column says it, and `_PASS_KINDS` goes.
- **`r01b`'s, said in the report under R01; NOT built here and NOT to be patched here (it waits on three
  decisions no brief made; no file is the reason: no running chain holds `command_log.py`):** every loop press is stamped with
  its hold, and only the pause's stamp is read at the take. `Controls.for_hold` (`command_log.py:84–85`) filters
  `pauses` alone, `CommandBook.status :312` voids a released hold's PAUSE alone, `controls :340` drops a released
  hold's pauses alone, and `RunControl` takes skips, submissions and the look-ahead unfiltered
  (`run_phase_control.py:106, :149–177`). So a skip, arms or a one-round look-ahead stamped R0's and accepted
  after R1's entry voided its inbox (`open_cycle.py:129`) is R1's to take, at base and after. The hold filter is
  not one read, and each of these is a decision: (1) **arms**: a launch entering on a gate deliberately voids
  nothing, so the resumed run takes what the gate's dead hold was asked (`open_cycle.py:126–129`), and
  `SubmitArmsPayload.keep` names drafts by index "at the hold" (`command_payloads.py:284–288`), no gate: are arms
  asked of the hold or of the gate, and does the payload name its gate; (2) **the look-ahead is one slot**
  (`Controls.lookahead`), read past `for_hold` by `CommandBook.lookahead :343–351` (`sample_lookahead`, and an
  inner run following its outer's), an `auto` press holds no run by design, and a stale one-round press's accept
  REPLACES a standing `auto` in the fold (`_Inbox._arm :159–163`), which no filter at the take restores; (3) a
  press filtered at the take must also read `voided` once its hold released, or it is accepted and inert, the
  state this link's refusal exists to close. Do not add a hold check to a handler (a second read of `holder` at
  the act narrows the window and closes nothing).
- **Owned by `r01b`, said in the report under R01:** `launching.py:250` reads `job.holder.slot == "spawner"` for
  "is inner", a third predicate beside `payload.descend` and `RunState.inner`; `RunState`'s five defs answer `str`,
  a kept refusal a coded `Refusal`; a start's and a draft's offer still compose beside their handlers
  (`admission.py::admitted`, `draft_build.py`).

**Push:** `arc/r01d-handler-is-its-act` (and `wip/r01d-handler-is-its-act` after every commit). **Report**
(`out/r01d-handler-is-its-act-report`, `report.md`, ≤400 words): picked or rebuilt, and what the pick conflicted
on; per link +added/−deleted under `promptpotter/`; probes before → after; link 3's 44-row table, the wrapper's
name and line count, the loop def's and the subclass's names; the rung: where it reads, the red test green, the
unheld ask `rejected` per kind and the `auto` press standing on hold `None`, the held-then-released ask now
`rejected`; every refusal that moved from unfiled to filed, by def, and the two that moved to the
dispatcher; the landing key unmoved; `SERVED_CONTRACT` old → new (link 4); the three kinds whose terminal `--json`
lost its `answer`; the look-ahead rung now refused before a job's act; **for the lander:** the n8n trail receiver
(outside the repo, fed by `application/notices.py:137`) may match `what` by kind name and must be checked against
`<kind> refused` before the next deploy; every behaviour key unmoved; each leg whose `derived` served files moved;
gate; the two rows closed (bold titles), the three standing and the two decisions held (`r01b`'s last claim,
`r01c`'s host tool); for `r01b` link 7, what the launch-ending row needs that no brief designed (which line files a
launch's ending on its command, per job of a head-to-head, and the box step that moves `JobEnded.refusal` and
`undone` there); Symptoms.
