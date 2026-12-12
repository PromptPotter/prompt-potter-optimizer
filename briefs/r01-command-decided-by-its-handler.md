# r01-command-decided-by-its-handler: a handler is its act; the dispatcher decides what a kind's row says; an offer reads the def the handler raises

## House rules
**BASE:** `origin/release/next`, by the content checks below, never a sha. Every file:line and count below was read at
tree `f57e41520` (2026-12-12): recount every one in your census at your base. `briefs/common.md` binds you; where it
differs, this brief wins.
**It differs on four points:** (1) base: `common.md:5` bases on a named sha; you base on `origin/release/next` once
every WAITS-ON check holds. (2) data: no wipe, and this chain reshapes no stored file, so it ships NO step. (3) You
file NO ledger row and no "rows to file": what you cannot close stops the chain on a pushed green prefix and is said
in the report, under R01. (4) `gate.py --against` takes a REVISION.
**WAITS-ON (content checks on your base; each false one stops you):**
- `git grep -cE "\b(LaunchRequest|Launched)\b" -- promptpotter` prints nothing (R04 landed)
- `git grep -c "class ForkStart" -- 'promptpotter/*.py'` prints nothing (R05 landed; `domain/CLAUDE.md` still
  spells it once)
- `git grep -q "refused_with=filed" -- promptpotter/infrastructure/run_state.py`
**THIS CHAIN MOVES NO KEY.** No landing key, behaviour key, `WORLD`, treatment digest, cell address, decision or
request moves. Run `scripts/build_specs.py` after each link and expect `landing_key.json` byte-equal (a served read
model, a `NamedTuple`, a `ClassVar` and a `Row` column are no field of a filed model; `git grep -c filable --
docs/specs/data-root.generated.json` is 0, so link 4's served reshape reaches no stored file). A key that moves all
the same: stop on the green prefix and name the `KINDS` row. `maintenance/steps.py::STEPS` is not yours. No file
under `optimizers/**`, the toolkit or `variation/` is yours; a moved one is a bug, never a regeneration.
`SERVED_CONTRACT` (`presentation/api/served_contract.py:4`, `d9fc74fb8cc4236a` at `f57e41520`) is no key: it moves in
links 1 and 4, named old → new in the report.
**ROOT (R01):** a command is decided by its handler; an offer is the same function run dry.
**ROWS IT DISSOLVES in this chain (three of six; text and Re-test at your base, ledger § R01):**
- **A pause's reason is filed and never read** (link 2).
- **A command kind's inner refusal and retry match ride its payload** (link 4).
- **An inner run's refused act says "not yours to set"** (link 4, its served half included).
Link 1 dissolves no row: it is what keeps link 3 from filing a question as a command (below). Link 3 dissolves no
row: it closes the root's first probe (`Applier(`).
**WHAT STAYS OPEN, said in the ledger in your last commit (R01 goes OPEN → PARTLY; both probes read 0):**
- **Propose reads the launch refusal, not its turn's**, and the roadmap's held decision (**a last claim's refusal**,
  `roadmap.md:47–50`): the later chain `r01b`'s links 5–6, below. They read the form link 3 lands.
- **Every launch's ending files on its box END line**: its holders are `domain/records/box.py::JobEnded`,
  `jobs/registry.py::{refusal, undone}` and `jobs/machine_status.py`, which the chain for R18 holds open. `r01b`'s
  link 7, after that chain landed. Add to the row: "waits on R18's box-line step".
- **A read is filed as a command**: the later chain `r01c`, HELD for the operator's decision (below). Add to the row:
  "held: token metadata as a host tool".
**FOREGROUND:** never end your turn on a running background sub-agent or command. **No paid call.** **THE BAR:**
readability first. **Model:** Opus. Every design decision is made below; where the tree contradicts one, stop on
the green prefix and say which, never redesign. **A chain that cannot make a link's fact green stops there.**

## The shape (read before any link)
Today a kind has four deciders: `dispatcher.py::open` (rung, door, the payload's `inner_refusal`), the handler's body
(raises before the filing, unfiled), the handler's `Applier.run` (raises after it, filed and ended `rejected`), and
whatever a served offer re-derives. After this root:
1. **The dispatcher decides what the kind's ROW and the payload's ADDRESS say, and nothing else**: the address, the
   capabilities the row and the payload alone name, the press. An ask it refuses is never filed, as today (`open` `:350–360`, the
   four `_on_*` arms' target checks, `_on_draft`'s claim and `draft_held`). Two refusals a handler's body held are
   of this class and move HERE, unfiled as today (link 3): a launch's second capability and a discard's draft. An
   inner run a kind does not take is an address refusal, read off the kind's row (link 4).
2. **The handler decides everything else, after the filing**: a handler is ONE function `(dispatched) -> R`, called
   by `_applied`; what it raises is the command's end, `rejected`, its refusal kept (`_rejected` `:253–256`). No
   thunk, no second moment. What a handler asks of its caller's identity past the row (`_host_acts`) is the
   handler's, filed.
3. **A refusal knowable from a fold is one pure def below the doors** (`phases.py::RunState`'s five,
   `money_admit.py::launch_refusal`, `admission.py::campaign_refusal`, `checkin_draft.py::DraftFile.resolver_owed`);
   the handler raises it and every served offer reads it, so they cannot disagree, and no door files a command to
   ask it. `application/jobs/` imports no `application.commands` (the probe in `application/CLAUDE.md:60`) and
   `cycle_acts.py` imports `served_dashboard`, so the def can never live in the handler's module: it lives where
   both read it.
**Dropped:** a `decide(fold, payload)` phase run before the filing (`design-root-moves.md` § 1a): two handlers
(`campaign_acts.py::edit_draft_campaign :116`, `resolve_origin :188–190`) hand what their check read to their act,
so a pre-filing phase is `Applier`'s thunk under another name.

## Link 1 [no key]. A draft's read says whether a turn is owed; no door files a command to ask
- **Wrong:** two doors send `resolve-origin` to learn whether a turn is owed and read its refusal
  `resolver_not_owed` as "no turn": `cli/commands/launch.py:249–254` and `webapp/lib/hooks/useIngestFlow.ts:244–249`
  (reached from `:380`, `:439`, `:446`). The rule is a pure def, `checkin_draft.py:127::DraftFile.resolver_owed`, and
  the draft's read serves only a narrower value: `DraftReopenResponse.resolution_pending`
  (`datasets/draft_build.py:113, :136`; `checkin_draft.py:131–133`: a task on file AND a turn owed). Unfiled today
  only because the handler's body refuses before the filing; under link 3 every such ask would file a rejected
  command. This link lands first so that state never exists.
- **The decision:** the existing draft read (`ReadKind.DRAFT`, `read_params.py:738–743`, route `/drafts/{draft_id}`,
  answering `draft_build.py::reopen_draft :117` with `DraftReopenResponse :108–114`) serves `turn_owed: bool`,
  `draft.resolver_owed()`, WHERE `resolution_pending` was: one served value, not two. Description: "A check-in turn
  is owed: none set this draft up and no prompt is authored; false, only a re-run buys one."
  `DraftFile.resolution_pending` (`checkin_draft.py:131–133`) goes, its one holder being `draft_build.py:136`.
  `DraftCampaignWire` is NOT touched: a `resolve-origin`'s end keeps it (`dispatcher.py::keeps_answer`), so a field
  there is a stored reshape. The handler's refusal stays as it is (`campaign_acts.py:180–185`): the def it raises is
  the def the read serves.
- **Doors:**
  - **CLI** (`launch.py:246–254`): `owed = (await reopen_draft(dispatcher.stores, draft_id)).turn_owed`, read after
    the `--set` edit; `resolve-origin` is dispatched only where `owed`; `turn` stays `None` otherwise, as today. The
    `except ConflictError` arm and its `RESOLVER_NOT_OWED` read (`:253–255`) go; the comment `:246–247` says the
    read decides, and `campaign_acts.py:140`'s comment (a door "reads it as no turn") is reworded: no door does.
  - **Webapp** (`useIngestFlow.ts`): `land` `:377–378` reads `res.turn_owed` (the no-task arm `:371–375` returned
    above it, so the unasked turn is bought exactly where it was). `runCheckin` (`:244`), not a re-run, reads the
    draft's read as `:252` reads it (`shownData(readResult(draftRead(draft.draft_id)))`) BEFORE sending: where its
    `turn_owed` is false it sends nothing, says the draft's recap and lands in review, as the refused arm does today
    (`:253–256`); where the read holds no data it lands `reopening` (as `:253`). A re-run (`:480`) always sends.
    Comments `:243, :262, :370, :377` follow. Tests: `lib/hooks/__tests__/useIngestFlow.test.ts:96`,
    `useLaunch.test.ts:220` (the fixture's field).
  - **REST and a host:** the `draft` read (a host tool, `host_surface.py:189`) serves the field; nothing else.
    **`/potter-run`** is the CLI. **`embedded_run`** sends no `resolve-origin` (`git grep -c resolve_origin --
    promptpotter/application/embedded_run.py` prints nothing): carve-out, said.
- **Generated:** `scripts/build_specs.py`, `scripts/build_ts_types.py` (`openapi.generated.json`,
  `types.generated.ts`, `served_contract.py`); `landing_key.json` byte-equal.
- **Probe:** `git grep -c resolution_pending -- promptpotter webapp tests` 6 files (`types.generated.ts` among them) → 0; `git grep -c
  "RESOLVER_NOT_OWED" -- promptpotter/presentation` 1 → 0.
- **Facts:** a draft with no task on file and no turn run reads `turn_owed` true on its read (red at base: the
  field it had read false); one a turn set up, and one with an authored prompt, read false. A webapp fact where
  `webapp/CLAUDE.md` § Testing posture admits it: an empty Send on a draft whose read says no turn is owed calls no
  `resolve-origin`. `tests/edges/test_checkin_draft.py:399` (the handler still refuses an unowed turn) unedited.

## Link 2 [no key]. A commanded stop says its command's reason and author
- **Wrong:** `PauseCyclePayload.reason` is filed, and the stop is worded from the author alone at two holders:
  `run_phase_control.py::RunControl.take_pause :141` (`pause by …`, `:144` `cancel by …`) and
  `infrastructure/run_state.py:85–92` (the pause still asked). `command_log.py::PauseAsk` (`:49–54`) carries no reason.
- **The decision:** `PauseAsk` gains two fields, last, `reason: str = ""` and `cancels: bool = False`, set at its two
  production constructions (`tests/edges/security_world.py:178` builds one positionally; it is R18's file and stays
  unedited, which is why they default): the inbox's arm of a pause (`_Inbox._arm :145`: the payload's `reason`, `cancels=False`) and `_State.feed :251`
  (`reason=""`, `cancels=True`: a cancel's target's reason is not its own). ONE property, `PauseAsk.said`, words it,
  with `verb = "cancel" if self.cancels else "pause"`:
  - a reason given: `f"{self.reason} ({verb} by {self.issued_by.display})"`
  - none: `f"{verb} by {self.issued_by.display}"` (today's words, byte-equal)
  Both holders read `.said`; neither formats.
- **It surfaces two reasons the code files itself:** `launching.py:258` (`command cancelled (pause by …)`) and `:475`
  (`superseded by fork <id> (pause by …)`) now read in their stops. That is the row's root, kept; say it in the
  report.
- **Probe:** `git grep -cE "(pause|cancel) by \{" -- promptpotter` 3 in 2 → 0 (the property spells `{verb} by {`).
  **Fact (rule tier, over the record):** a pause asked with reason `x` by `default` reads exactly `x (pause by
  default)` in its `StopReading.detail`; one with none reads `pause by default`. The words `cancel by` stay in a
  pass's stop (`tests/edges/test_pass_cancel.py:137, :178` read them, unedited). `--against`: a leg holding a
  commanded stop may read `derived MOVED` (`readout.log`, `dashboard.json`, `served.json`) and a `decisions.ledger`
  stop's `detail`; name each. A request, a round's decision or a key moved stops the chain.

## Link 3 [no key]. A handler is its act; `Applier` goes
- **Wrong:** `dispatcher.py::Applier` (`:117–149`) is a deferred act plus three declarations. 18 `Applier(` in 5
  files (15 a handler's return, 3 inside `blocking :137`, `for_loop :149`, `_opening :81`), and 29 handler returns
  the probe does not count: 22 `Applier.blocking(` in 3 files, 4 `Applier.for_loop(` (`cycle_acts.py:136, 143, 147,
  161`), 3 through `campaign_acts.py::_opening`; `\bApplier\b` 101 in 6 files of `promptpotter`, 16 in 4 test files.
  A handler's body refuses unfiled and its `run` refuses filed: two moments, chosen per site.
- **The decision:**
  - **One form.** A kind's handler is the function its row names, `(dispatched) -> R`: `async def`, or a plain
    `def` where its act blocks, which `_applied` runs off the loop (its one offload, where `Applier.blocking` was;
    told apart by `inspect.iscoroutinefunction`, as `read_params.py::ReadParams.answered :200`). Each handler's old
    body and its closure become one body, in that order. `_applier` (`:333–334`) goes; `_on_campaign`,
    `_on_live_cycle`, `_on_cycle`, `_on_draft` (`:431–485`) file and hand `_applied` the `Dispatched`; `Handler`
    (`:206`) is retyped.
  - **Two refusals go to the dispatcher, unfiled as today** (rule 1):
    - **A launch's second rung.** `_rung` (`dispatcher.py:226–233`) becomes `_rungs`, answering every capability
      the row and the payload alone name (a fork's steer needs the cycle's served narrowing, `fork_laid :129` →
      `pipeline_resolve.py:748`, so it stays the handler's, filed): its kind's (a cancel's, the command's it stops, as today), and for a `LaunchPayload` whose
      `lookahead` is set, `CommandKind.SET_SAMPLE_LOOKAHEAD.capability` too. `require_rung` (`:384–388`) asks each,
      at `open :351` and again in the job's act (`launching.py:674`: a look-ahead rung lost since the ask now
      refuses before `_ACTS`, where today it surfaces at `:679`, after the mint and the admission; say it in the
      report). `launching.py::_press_admitted` (`:165–169`)
      and its four calls (`:380, 407, 493, 591`) go. Holders of the name: `command_kinds.py:239, :452–453`
      (`filable`'s docstring gains this third refusal outside the offer), `access-model.md:32`.
    - **A discard's draft.** `open`'s last arm (`:380–382`) asks `owned_draft(self.stores, payload.draft_id)`, off
      the loop, of a payload that is `DraftAddressed` (`DiscardDraftPayload`, `command_payloads.py:470`, the one
      such payload that is no `DraftPayload`) before the filing; `campaign_acts.py::discard_draft :132` reads the id
      off its payload. It sits after the retry match (`:364–370`), so a retried discard still answers its first act.
  - **Every other refusal past the address is filed and ended `rejected`.** That is what the loop presses,
    `start-run`, the mints and the passes do today; it becomes true of the refusals a handler's body raised unfiled:
    `launching.py::fork_laid :125` (called `:409`) and `fork_cycle`'s `campaign_dataset :410`,
    `campaign_acts.py::edit_draft_campaign :116` (`patched_draft`), `resolve_origin :180–192`,
    `account_acts.py::_host_acts :94`, `grant_delegation :113`. (`edit_draft_campaign :116` and `resolve_origin
    :177` call `owned_draft` for the file; `_on_draft :464` already refused another's draft, so they refuse
    nothing.) Reword `open`'s docstring (`:347–349`) to rule 1 above. Comments this makes stale go or are reworded:
    `campaign_acts.py:178–179` and `launching.py:408` ("before it is filed").
  - **What that moves at a door, named so no review finds it:** (a) REST, the terminal, the webapp and a host's
    inline call await the act (`dispatch`), so each still answers the refusal itself: only the log moves. (b) A
    host's TASK door answers after `open` (`host_surface.py::_open :441–453`): of the moved refusals only
    `resolve-origin`'s reach it (`answering="task"`, no launch), and they read as a failed task holding the kept
    refusal where they were the call's error; a launch's still raise through `await act` (`:448–451`). Reword that
    docstring. (c) A retry of the SAME payload under its key re-asks, as before (a rejected filing satisfies no
    key, `command_log.py::keyed :384–388`); a CORRECTED payload under the same key is now refused
    `idempotency_key_reused` (`:375–383`), as it is today for every kind refused past its filing. A host
    (`host_surface.py:158`) and any API client that reuses a key (a bearer script) meet this; the webapp and the
    terminal mint one per send. (d) No door sends `resolve-origin` as a question after link 1, so
    `resolver_not_owed` is filed only for a caller that sent one unowed on purpose or lost a race with another
    door's turn between its read and its send; the CLI then stops with the draft kept, and a re-run passes. (e) A
    tenant's `block-email` (any `_host_acts` kind) at the API door is filed on its own log
    and ended `rejected` `administered_by_host`: an attempted host act is on record. Reword `access-model.md:16`:
    the six are refused to any account but the host and at the API door, FILED and ended `rejected`, so none is an
    inbound route; and `Applier`'s `erases_filing` there names the wrapper's field.
  - **A rejected filing says so on the account trail.** `infrastructure/store/account_trail.py::workspace_lines`
    (`:113–114`) emits one line per filing and `TrailLine` (`:28`) carries no status, so a refused ask reads as an
    act. There, a filing whose `book.status(command_id)` is `rejected` is worded `f"{command.kind} refused"` in its
    line's `what`; every other line is byte-equal. Its readers print `what` as served
    (`application/views/trail.py:10, :21`); none branches on a kind's name (check `git grep -n "\.what ==" --
    promptpotter tests`: 7 hits, each an account event or `RUN_STOPPED`, none a command kind;
    `tests/edges/test_sign_in.py:287–293` stays byte-equal, its commands carry no ack). At the API door a refused
    write already leaves a `request_refused` line (`main.py:150–162::_bank_refusal`), so a refused API command reads
    two lines: the trail fact asserts the `<kind> refused` line, never a line count.
  - **What a handler's answer cannot say rides ONE wrapper it returns**, a small frozen dataclass in
    `dispatcher.py` holding the answer with `ack`, `effect` and `erases_filing` (grep the name before you choose it:
    `Ended` and `Ending` are taken by run-phase records). A handler that wraps on any path wraps on every path and
    is annotated with the wrapper of its answer, never a union of the two (`set_sample_lookahead`'s disarm and
    `delete_account`'s host path return it with the defaults). Four constructions replace all 44 returns: the loop
    presses' standing (one def where `Applier.for_loop` was, reading the refusal and the hold together, `accepted`
    with `StandingEffect` of that hold; a look-ahead disarm ends `applied` as today, `cycle_acts.py:154–159`),
    `_opening`'s `DraftOpenedEffect`, `start_checkin`'s `accepted` (`launching.py:609`), `delete_account`'s
    self-erase (`account_acts.py:146`). A bare answer ends `applied` with `Applier.effect`'s rule (`:129–132`),
    moved into `_applied`.
  - **A handler answering nothing is annotated `-> None`** (wrapped: the wrapper of `None`). `command_answer`
    (`:277–288`) and `replay_of` (`:317`) read `None` where they read `object`, the wrapper's answer where it is
    wrapped, so such a kind's route stays 202 (`routers/commands.py:139–147`) and its retry answers nothing.
    `CommandDispatcher.answer` (`:336–341`) keeps its runtime signature and its identity check, and gains the
    overloads (sync or async, bare or wrapped) that keep its `R` the ANSWER: a caller's `.result` is typed as today.
  - **A handler whose act returned a value under `Applier[object]` returns nothing** (never its act's own model: that
    would turn its route into a 200 with a body and trip `replay_of`): `post_bulletin` (`Bulletin`), `set_coupon`
    (`CouponGrant`), `delete_account` (`AccountDeleted`), `set_concurrent_cycles` (`User`), and the `list` / `bool` of
    block, unblock, revoke-grant and unarchive. The terminal's `--json` loses its `answer` for those four, which no
    route ever served (`cli/commands/writes.py:71`, unedited): say it in the report and in one `CHANGELOG.md` line.
- **Signatures that HOLD (fenced callers read them; a change here breaks a file you may not edit):**
  `CommandDispatcher(stores).answer(<handler>, CommandCall(…))` with `.result`, `.dispatch(call)`, `.open(call)`,
  `CommandCall`'s fields, `CommandOutcome.{result, answer, accepted, ack}`, `Opened`, the importable names
  `launching.{start_run, fork_cycle, mint_campaign, mint_head_to_head, job_act, fork_preview}` and
  `measuring.held_out` (`scripts/offline_run.py:555, 728, 928, 1418`; `tests/world.py:323, 399, 425`),
  `dispatcher._HANDLER_PACKAGE` and every `Row.handler` resolving to a callable
  (`scripts/gatehouse/engine_probes.py:136–152`), `command_answer` and `launches` (`host_surface.py:40–42, 448`;
  `main.py:319`; `routers/commands.py:131`).
- **First, prove the shape** (before any edit): a table of all 44 kinds: handler, sync or async, what its body
  raised unfiled, what it returns, wrapped or bare. If a kind needs a fifth wrapper construction, or a handler
  whose check must run before the filing for correctness (not for the log), stop and name it.
- **Holders by def:** `dispatcher.py` as above; `cycle_acts.py:41, 63, 98, 107, 135, 141, 146, 152, 167, 180`;
  `launching.py:165–169, 377, 404, 491, 557, 588`; `campaign_acts.py:52, 72, 79, 97, 102, 107, 112, 130, 174, 224`;
  `measuring.py:40, 71`; `account_acts.py:36–171` (each handler); `account_trail.py:113–114`; tests' stub handlers:
  `edges/spend_world.py:27, 153`, `edges/test_command_log.py:20, 89–90, 342, 365–371`,
  `edges/test_cycle_holds.py:19, 276–280`, `edges/test_pass_cancel.py:16, 86–87, 264–268`; docs:
  `application/CLAUDE.md:42, :61`, `domain/CLAUDE.md:13`, `docs/operations/access-model.md:16, :32`,
  `host_surface.py:441–443` (the docstring alone); the ledger's one citation outside R01,
  `code-debt-cleanup.md:215` (`dispatcher.py::Applier.erases_filing`, re-pointed to the wrapper's field; that
  row's root is its own and is not built).
- **Probe:** `git grep -cE "Applier\(" -- promptpotter` 18 in 5 → 0; `git grep -cE "\bApplier\b" -- promptpotter
  tests` 117 in 10 → 0; `git grep -c "_press_admitted" -- promptpotter` 5 → 0; `git diff --shortstat <link 2> HEAD
  -- promptpotter` deletes more than it adds.
- **Facts (each red at base unless said):** a fork whose steer its asker may not take reads `rejected` on the log
  with its refusal kept, and cut nothing; a turn sent unowed reads `rejected` `resolver_not_owed`, and paid nothing;
  a `new --draft` of a draft a turn set up leaves the account's log holding no `resolve-origin` (link 1's, held
  here); a refused host act reads `<kind> refused` on the trail, an applied one its kind alone; a launch naming a
  `lookahead` its asker's rung does not hold, and a discard of another's draft, each leave the log byte-equal
  (green at base: held). A fact in a fenced file (`tests/world.py`, the offline legs) that reads one of the moved
  refusals as unfiled: stop and name it. Unedited and green: `test_command_log.py:389–426` (an inner address stays
  unfiled), `:259` (a filing that raised reads unfiled), every retry fact.

## Link 4 [no key]. A kind's inner answer and retry match are its row's; the offer says each kind's own refusal
- **Wrong:** "may this kind act on an inner run" has three holders: the payload `ClassVar` (11 in
  `command_payloads.py`: the base's `:150`, 8 sentences `:160, 166, 261, 291, 297, 306–308, 332, 344`, 2 `None`
  `:209, 404`), read by `dispatcher.py::_inner_refusal` (`:241–245`, asked `:359–360`) and
  `hierarchy_subtree.py:480–482`; `RunState`'s `if self.inner` arms (`phases.py:300, 311, 323, 338`) with the four
  sentences at `:253–258`; `launching.py:250–251`. `CommandPayload.unmatched` (`:100, 798, 815`) is the same kind
  of fact, read at `dispatcher.py:364`, `command_log.py:444`, `command_payloads.py:849`. The served offer drops the
  inner-refused kinds and says `FILABLE_REFUSAL` ("not yours to set") for them (`command_kinds.py:458–463`,
  `account.py:207, 234`, `domain/hierarchy.py:181`, `hierarchy_subtree.py:488`, `webapp/lib/hooks/useFiles.ts:23`).
- **The decision:**
  - **Three `Row` columns** (`command_kinds.py:81–100`, and their annotations on `CommandKind :106–115`; grep each
    name first, all three read 0 at `f57e41520`):
    - `cancellable_acting: bool = False`: a `cancel` stops it while it still acts (a paid pass reads its cancel as
      its pause); `True` on `verify-candidate` and `held-out` (`:233–237`), the two rows `measuring.py` answers. Its
      one reader, `cycle_acts.py:55`, reads `kind.cancellable_acting`; `cycle_acts.py::_PASS_KINDS` (`:36–38`, the
      handler-string prefix) and its comment go. Probe: `git grep -c "_PASS_KINDS" -- promptpotter` 1 → 0.
    - `on_inner: str | None = None`: the sentence an inner run refuses the kind with; `None` for a kind that
      addresses no cycle hop; the named constant `ACTS_ON_INNER = ""` for one that acts there (look-ahead, verify).
    - `retry_keyed: bool = True`: whether a retry is matched on its key; `False` for `set-api-key` and
      `mint-api-token`.
    The six sentences move into `command_kinds.py` byte-equal, as named constants the rows read: the four
    `INNER_LAUNCH_REFUSAL`, `INNER_PAUSE_REFUSAL`, `INNER_ARMS_REFUSAL`, `INNER_SKIP_REFUSAL` keep their names
    (`phases.py:253–258`), `_OUTER_OWNS_TREE` becomes `INNER_TREE_REFUSAL` (`command_payloads.py:284`) and the
    limits sentence `INNER_LIMITS_REFUSAL` (`:306–308`). `LOOKAHEAD_NO_RUN` (`phases.py:259`) stays.
  - **`held-out`'s row leaves `on_inner` unset.** Its payload is a `LiveCyclePayload`: it names a campaign, the
    dispatcher resolves its root's live cycle (`dispatcher.py:421–424`), and it carries no `descend`, so it never
    addresses an inner hop. Say so in one comment on its row.
  - **The must-answer check moves** from `__init_subclass__` (`command_payloads.py:115–116`) into that file's
    complete-at-import block (`:836–858`): a kind whose payload is a `CyclePayload` and whose row's `on_inner` is
    `None` fails there; the secret check (`:849`) reads the row's `retry_keyed`.
  - **Readers, one rule each:** `open` asks the row at the address (`:359–360`: a `CyclePayload` with a `descend`
    whose kind's `on_inner` is non-empty (`ACTS_ON_INNER` is `""`); unfiled, class and code
    `inner_cycle_unaddressed` as today); `RunState`'s four arms each return the named constant its kind's row reads
    (they answer `str`, the column is `str | None`); `launching.py:251` reads `CommandKind.PAUSE.on_inner` (its import `:98` goes);
    `dispatcher.py:364` and `command_log.py:444` read `kind.retry_keyed`. `_inner_refusal` and the eleven plus three
    `ClassVar`s go. `command_payloads.py:18`'s import goes.
  - **The offer is served per reason.** `filable_refusal: Said` on the account read (`account.py:207`) and on
    `CampaignDeep` (`domain/hierarchy.py:181`) becomes `filable_refusals: list[RefusedKinds]`, described "The kinds
    outside `filable`, grouped by what a control for one says." `RefusedKinds` is a `FrozenModel` in
    `command_kinds.py` beside `FILABLE_REFUSAL`: `kinds: list[CommandKind]`, `said: Said`. ONE def there builds
    the list, `refused_kinds(identity, *, inner: bool)`, read by `account.py:234` (`inner=False`) and
    `hierarchy_subtree.py:481–488` (`inner=bool(inside)`):
    - first, the kinds outside the reader's rung (`CommandKind` not in `filable(identity)`), under `FILABLE_REFUSAL`;
    - then, where `inner`, one group per sentence among the kinds the reader holds whose `on_inner` is a sentence,
      in `CommandKind` order of each group's first kind: `Said(key="inner_run", tone="quiet", label=<the sentence>)`;
    - a kind is in at most one group (the rung's wins); an empty group is not served.
    `filable` stays the kinds the reader may file there: inside an inner tree, `filable(identity)` less every kind
    of an inner group: `filable(identity)` keeps its signature, and `hierarchy_subtree.py` subtracts the inner
    groups' kinds. Generated files regenerate (`scripts/build_specs.py`; `scripts/build_ts_types.py` for
    `types.generated.ts` and `served_contract.py`; `served-values.generated.ts` holds no `filable` and does not
    move). Webapp, following the generated
    type: `useFiles.ts:11–12, :23` answers a KIND's refusal, `refusal: (kind: Filable) => Said | null` (the `said`
    of the group holding it), where it held one `Said`; its two readers ask it for their kind,
    `components/account/AccountPreferencesTab.tsx:35` (`set-user-settings`) and
    `components/shell/remote/RunLimitsControl.tsx:208` (`set-limits`, the control an inner run refuses), each
    reading `?.label` as today; every other `useFiles` caller reads no refusal (recount) and is untouched;
    `AccountProfileTab.test.tsx:19` follows. No other webapp file is yours.
- **Holders that follow the moved names:** `tests/edges/test_command_log.py:53` (the import of `INNER_PAUSE_REFUSAL`
  re-points to `command_kinds`; `:403` reads the same name, unedited), `launching.py:98`;
  `tests/edges/test_command_log.py:507` reads `k.retry_keyed` (it read `PAYLOAD_MODELS[k].unmatched`); the docstrings
  at `account_acts.py:58, :74` say its row is not `retry_keyed` (they said its payload is `unmatched`).
- **Probe:** `git grep -c "inner_refusal" -- promptpotter` 21 in 4 → 0; `git grep -cE "inner_refusal:
  ClassVar|unmatched: ClassVar" -- promptpotter` 14 → 0; `git grep -c PAYLOAD_MODELS --
  promptpotter/application/hierarchy_subtree.py` → 0; `git grep -c "filable_refusal\b" -- promptpotter webapp` → 0.
- **Facts:** a rule table, kind → inner sentence or acts there, equal to the eight-and-two of the base; a deep
  read inside an inner tree serves `delete-cycle` under its own sentence and under no "not yours to set" (red at
  base); `test_command_log.py:389–426` unedited; one webapp fact where `webapp/CLAUDE.md` § Testing posture admits
  it: a drilled-in inner run's limits control says the inner sentence. `--against` may read `derived MOVED
  served.json` on a leg whose served read holds the account or a deep read; name each.

## LATER CHAIN `r01b` (written here so the root is whole; not built by this chain)
**WAITS-ON for link 7 only:** `git grep -c LandingClosed -- promptpotter/domain/records/box.py` prints nothing.
- **5. A run verb's offer is the def its handler raises; a last claim's refusal is history.** `admission.py::admitted`
  (`:119–128`) composes the start's refusal (the cycle's `start_refusal`, `campaign_refusal`, the money's
  `launch_refusal`) for the offer; `launching.py::_start_refused` (`:367–374`) raises the first alone. One def in
  `admission.py` answers that composition as a coded `Refusal`; `admitted` and the handler both call it, the
  handler with its payload's budget. **A fork's offer is the same:** `launching.py::fork_preview` (`:146–162`)
  composes steer, lay and money beside `fork_cycle` and `_fork_act`; it reads the one def its handler raises.
  **Also this link's (the first chain's symptom, owned here):** `launching.py::launch_cancels`' "is inner" reads
  `job.holder.slot == "spawner"` (`:250` at `f57e41520`), a third predicate beside `payload.descend` and
  `RunState.inner`: it reads the one def the pause's handler raises.
  **RECOMMENDED, pending the operator's yes (the roadmap holds it, `roadmap.md:47–50`; not decided here):** a last
  claim's refusal does NOT withhold the offer. `RunState.refused_with` is cleared only by the next claim
  (`run_state.py:122–123`), so withholding on it would bar the one act that clears it, and a refusal that has
  passed (a busy machine, an unreachable backend) would bar a launch that now runs. What still bars the launch is
  what the def answers dry, and then it is the admission's own `refusal`. No door withholds on it today (the
  webapp words it "beside the Start it still offers", `RunControlButton.test.tsx:80`), so no spend protection
  goes. `views/render/answers.py:79, 133` would word it as the last launch's (`last launch refused:`), so no line
  reads as a bar beside `next:`. Dropped: withhold until an act the refusal names is taken (it needs a second
  clearing rule). On his yes, and only then, `roadmap.md:47–50` is rewritten in that chain to the DECIDED form
  (the one roadmap hunk it may make) and the ledger's heading and table row lose "decision: a last claim's refusal".
- **6. A draft serves its turn's refusal beside its launch's** (row **Propose reads the launch refusal, not its
  turn's**): whether a turn is OWED is served by this chain's link 1 (`DraftReopenResponse.turn_owed`). What is left
  is what bars a turn that is owed: `campaign_acts.py::resolve_origin :186–192`'s `unrunnable_refusal` becomes one
  def over the draft and its pipeline, served as the draft wire's turn refusal beside `launch_refusal`
  (`draft_build.py:80, 154–160, 182`), which `start_checkin` raises by the same composition;
  `IngestConversation.tsx:133` reads the turn's. A field on `DraftCampaignWire` reshapes what a `resolve-origin`'s
  end keeps: that chain names its step.
- **7. A launch's ending is its command's** (row **Every launch's ending files on its box END line**): not designed
  here; see Report.

## LATER CHAIN `r01c` — HELD for the operator's decision (token metadata as a host tool: yes, or a per-read host column designed first)
**Not built by this chain, and not dispatched until he answers.** It moves the LANDING key once (one move, one step,
one commit) and the `box log` digest, which the chain for R18 holds.
**WAITS-ON:** `git ls-files tests/edges/step_homes` prints something (R18 landed its step homes and its box-line
step); `STEPS`' last step's `enters` equals `landing_key.json`'s `key` (chain after whatever landed).
**THE DECISION HE OWES (asked before dispatch, never decided by a builder):** as a read, the listing becomes a host
tool, as every read answering once does (`host_surface.py::HOST_TOOLS :187–190`). `ListTools` lists every read
(`host_surface.py:387`), so it is offered to every MCP caller, a bearer included, who is then refused it (404); a
cookie MCP session and the stdio host read each token's id, name, scopes and dates, never its text
(`account.py:580–587`). That contradicts `command_kinds.py:410–411` ("Browser-only ON PURPOSE … these three") and
`access-model.md:24` ("scopes narrow commands only, and a token reads what its account reads"). **Yes:** build as
below. **No:** a per-read host column on `ReadParams` (`read_params.py:161–182`), which `HOST_TOOLS` and `ListTools`
read, is designed in a brief first; nothing below is built before it.

### A listing is a read
- **Wrong:** `CommandKind.LIST_API_TOKENS` (`command_kinds.py:413–419`) files a `CommandRecord` and an ack per
  listing and moves the workspace feed; its replay lists again (`account_acts.py:84–86`).
- **The decision:** one `ReadKind` row (`api-tokens`, beside `USER_SETTINGS`, `command_kinds.py:476`) and its
  `ReadParams` model in `read_params.py` beside `UserSettingsParams` (`:257`), route `/auth/api-tokens`, answering
  `account.py::account_tokens` (`:629`). **Its rung is the application function's:** `account_tokens` asks
  `require_capability(stores.identity, ACCOUNT_TOKENS_CAP, …)` first (as `datasets/ingest.py:35` asks its own; it
  is the first READ that asks one), so a bearer reads 404 as it does today at the dispatcher. No terminal verb, as
  the command had none (`command_kinds.py:410–411`): `READ_VERBS` (`cli/main.py:84`) is a partial table, so it
  gains no row.
- **What goes:** the `Row` (`:413–419`), `ListApiTokensPayload` (`command_payloads.py:823–824`),
  `account_acts.py::{list_api_tokens :79–81, tokens_listed :84–86}` and its import `:18` (by then a handler in the
  form link 3 landed).
- **Holders that follow:** `command_kinds.py:410–411` (the comment's "these three" are the two that remain, and it
  says the listing is a read behind the same capability); `docs/operations/access-model.md:24` (reworded: scopes
  narrow commands, and a token reads what its account reads but its tokens); `tests/edges/test_bearer_tokens.py:53–55,
  :82` (the listing by GET; the bearer row stays a 404); generated: `webapp/lib/api/*.generated.ts`,
  `docs/specs/{openapi,events-asyncapi,data-root}.generated.json` (17 hits in 4, regenerated); webapp, following
  the generated door: `webapp/lib/api/account.ts:26–27`, `webapp/components/account/ApiTokens.tsx:15, :22–26, :37`
  (it lists where its reader holds the rung: the read's refusal, never `files("list-api-tokens")`),
  `webapp/lib/CLAUDE.md` § Display-data sources.
- **The walk's writer project goes with its writer**, if the gate's chain (`r30`) holds none of these files by then
  (else all four stay untouched and the report says so): `webapp/playwright.config.ts:20–22` (`WRITES`) and its
  `touch-writes` project, the two `testIgnore: WRITES`, `scripts/gatehouse/e2e.py:29` (`"touch-writes"`),
  `webapp/e2e/README.md:42`. `walk/account.spec.ts` then walks with the read-only specs.
- **The one step:** `Step(<the key you leave>, <regenerated>, "r01: a listing is a read; no command files one",
  …)` over each account's `commands.jsonl` alone (the `command log` row's pattern, `data_root.py:313`): each
  `command` line of kind `list-api-tokens` dropped with every `command_ack` naming its `command_id`; every other
  line byte-equal; a log holding none is not rewritten; a second walk finds none. Count: `listing(s) no longer
  filed`. `build_specs.py` shows the key moved BEFORE the step is written. `git diff <base>..HEAD --
  promptpotter/application/maintenance/landing_key.json` moves `key` and TWO digests, `command log` and `box log`
  (`JobEnded.refusal` → `Refusal.next_acts`, `domain/refusal.py:21` → `NextAct.kind`, `command_kinds.py:426`, embeds
  the kind enum), nothing else. The step rewrites no box log: no `NextAct` ever named `list-api-tokens` (the 8 hits
  are the row, the payload and the handler); its docstring says so. The account trail loses each dropped listing's
  line (`account_trail.py:113`); the dry-run count says how many.
- **The home:** `tests/edges/fork_mint_step_home/` does NOT hold the shape (its `commands.jsonl` is 7 `fork-cycle`,
  7 `pause`, 1 `mint-campaign` and 15 acks; `grep -c list-api-tokens` 0). So write one with the leaving code,
  BEFORE the first edit: at your base, press `list-api-tokens` twice at the API door of an edge world (as
  `test_bearer_tokens.py:53–55` does) beside one `mint-api-token`, and commit the smallest tree the step reads (the
  account's `commands.jsonl`) as `tests/edges/step_homes/<the key you leave>/`; the generic fact there walks it
  (add nothing else). ONE branch: the WAITS-ON above makes that directory exist.
- **Probe:** `git grep -ciE "list.api.tokens|tokens_listed|ListApiTokens" -- promptpotter` 8 in 3 → the step's own
  literal alone, counted and said. **Fact:** the read through its route leaves the account's `commands.jsonl`
  byte-equal and its feed stamp unmoved (red at base by construction: there the door is a command).
- **Parity:** REST and the webapp reach the read; CLI, `/potter-run` and `embedded_run` never had the verb
  (carve-out, said); a host gains the tool, by his yes.

## Owns
The defs and holders above, wherever they lie. Whole files: `application/commands/*.py`. **Shared (the named defs
alone):** `domain/command_kinds.py` (the `Row`, its three columns, the sentences, `RefusedKinds`, `refused_kinds`,
`:239`, `:452–453`), `domain/command_payloads.py` (the `ClassVar`s, `:18`, `:115–116`, `:836–858`),
`domain/phases.py:252–258` and `RunState`'s four inner arms, `domain/checkin_draft.py:131–133`,
`application/datasets/draft_build.py` (`DraftReopenResponse :108–114`, `_reopened :136`; nothing else),
`presentation/cli/commands/launch.py:246–255`, `infrastructure/store/command_log.py::PauseAsk` and its two
constructions and `:444`, `infrastructure/store/account_trail.py:113–114`, `infrastructure/run_state.py:85–92`,
`application/run_phase_control.py:136–146`, `application/account.py:207, :234`,
`application/hierarchy_subtree.py:480–488`, `domain/hierarchy.py:181`, the generated files (regenerated, never
hand-edited; **the lander rebases them by regenerating**), `scripts/complexity_ledger.py::BASELINE` (`--rebaseline`
in the last commit, no row raised unsaid), `application/host_surface.py:441–443` (a docstring),
`docs/operations/access-model.md:16, :32`, one `CHANGELOG.md` line (link 3), the new facts' homes (Proof):
`tests/rules/test_<path>.py` files and added facts in `tests/edges/test_checkin_draft.py` (its standing facts
unedited).
**Shared with `r30c`, r01 lands first of these:** `tests/edges/test_command_log.py`, `test_cycle_holds.py`,
`test_pass_cancel.py`, `spend_world.py` (the stub handlers, the named lines, and in `test_command_log.py` the
added facts of links 3 and 4, alone). `test_bearer_tokens.py` is
`r01c`'s, not this chain's.
**Shared with `r26e`: the generated contract alone** (`webapp/lib/api/types.generated.ts`, `served_contract.py`,
`docs/specs/openapi.generated.json`), regenerated by whichever lands second. The webapp files of links 1 and 4 are
this chain's alone: `webapp/lib/hooks/useIngestFlow.ts` and its two tests (link 1), `webapp/lib/hooks/useFiles.ts`,
`components/account/AccountPreferencesTab.tsx`, `components/shell/remote/RunLimitsControl.tsx`,
`components/account/__tests__/AccountProfileTab.test.tsx` (link 4).
**Never touch:** every file under `application/jobs/` (`registry.py`, `interlock.py`, `machine_status.py`,
`launcher/admission.py` among them), `domain/records/box.py`, every file under `application/maintenance/`
(`steps.py`, `landing.py`, `landing_key.json` by hand), `tests/edges/step_homes/`, `tests/edges/test_landing_steps.py`,
`deploy-linux/` (R18's chain, abreast); `scripts/gatehouse/`, `tests/world.py`, `scripts/offline_world.py`,
`scripts/offline_run.py` (R29, R30); `domain/hierarchy.py::RunAdmission`, `views/render/answers.py`,
`datasets/draft_build.py` past the two named defs, `domain/checkin_draft.py` past `:131–133`
(`r01b`'s); every `r01c` holder (the `LIST_API_TOKENS` row, `read_params.py`, `ApiTokens.tsx`, `lib/api/account.ts`,
`playwright.config.ts`, `webapp/e2e/`); `infrastructure/store/stores.py` (R06); `optimizers/**`, `variation/`, every
`pipeline.yaml`; `docs/specs/roadmap.md`; any other webapp file; **the live box**.

## Proof
- **Each link:** its probes, its facts and `gate.py --changed`; each lands green alone, and a prefix ending at
  link 1, 2, 3 or 4 leaves one handler form in the tree and files no question as a command.
- **Where a new fact lives** (`tests/CLAUDE.md` § Three tiers): a rule in `tests/rules/test_<path>.py` (link 2's
  words, link 4's table); an edge fact in `tests/edges/test_checkin_draft.py` (link 1) and
  `tests/edges/test_command_log.py` (links 3 and 4); never a file of R18's chain (`test_job_registry.py`,
  `test_job_worker.py`, `security_world.py`).
- **At the tip:** the full gate, then `gate.py --against <your base>`: the landing key, every behaviour key,
  built-in fingerprint, the estimator, `WORLD`, every treatment digest and each leg's round decisions and requests
  UNMOVED (`potter/l4` among the lines). What MAY move, each named per leg in the report and nothing else: a
  commanded stop's words (link 2) and the `derived` verdict's served files (links 2 and 4). The generated files
  move in links 1 and 4 alone, by their scripts.
- **Parity (`refactor-arcs.md` five-door row), per changed capability:** whether a turn is owed (the draft read
  below all five; CLI and webapp read it; REST and a host serve it; `/potter-run` is the CLI; `embedded_run` sends
  no turn: carve-out); a refused ask filed and rejected, and worded so on the trail (one `CommandDispatcher` and
  one trail below all five; the host's task door alone answers it differently, link 3 (b)); a stop's reason and
  the inner answer (the stores' and the row's, below every door; the webapp's two controls follow the served
  groups).
- **Docs in the commit of the code they describe.** Ledger hunks named in each commit body: link 2 deletes its
  row; link 3 re-points `:215`; link 4 deletes its two rows and edits R01's own lines, nothing else: status OPEN →
  PARTLY, its probe line to "`Applier(` 0 · `inner_refusal` 0", the three standing rows' additions (House rules),
  and the table row `:31` to `PARTLY | Applier( 0 · inner_refusal 0 | L (r01c) | r01b: decision: a last claim's
  refusal, R18's box-line step; r01c: decision: token metadata as a host tool`. The heading stands: the root's
  second half is `r01b`'s.

## Symptoms (each assigned; list every other one you meet, fixed in the link where one edit in an owned file closes it)
- **Fixed in link 3:** the loop presses read the hold after the refusal, two reads of one moment
  (`dispatcher.py:142`): the one standing def reads both together. `launching.py:382`'s comment gives the retry as
  the reason `_start_refused` sits in the act, and `open` answers a retry before any handler runs (`:364–370`):
  the comment goes.
- **Answered in link 4:** `LiveCyclePayload` (held-out) answers no inner question: its row says why it is unset.
- **Fixed in link 4:** `cycle_acts.py:38` finds the pass kinds by a handler string's prefix: the row's
  `cancellable_acting` column says it, and `_PASS_KINDS` goes.
- **Owned by `r01b` (named in its section), said in the report under R01, not built here:** `launching.py:250`
  reads `job.holder.slot == "spawner"` for "is inner" (`launch_cancels` cannot read an inner hop's `RunState` from
  the outer's stores), a third predicate beside `payload.descend` and `RunState.inner` (`r01b` link 5's);
  `RunState`'s five defs answer `str`, a kept refusal a coded `Refusal` (`r01b` link 5's); a start's and a draft's
  offer still compose beside their handlers (`admission.py::admitted`, `draft_build.py:154–160`; `r01b` links 5–6).

**Push:** `arc/r01-command-decided-by-its-handler` (and `wip/…` after every commit). **Report**
(`out/r01-command-decided-by-its-handler-report`, `report.md`, ≤400 words): per link +added/−deleted under
`promptpotter/`; probes before → after; link 3's 44-row table and the wrapper's name and line count; every refusal
that moved from unfiled to filed, by def, and the two that moved to the dispatcher; what one `new` and one `new
--draft` file; the landing key unmoved; `SERVED_CONTRACT` old → new (links 1 and 4); the four kinds whose terminal
`--json` lost its `answer`; the look-ahead rung now refused before a job's act; **for the lander:** the n8n trail
receiver (outside the repo, fed by `application/notices.py:137`) may match `what` by kind name and must be checked
against `<kind> refused` before the next deploy; the stops whose words moved in link 2; every behaviour key
unmoved; gate;
the three rows closed (bold titles), the three standing and the two decisions held (`r01b`'s last claim, `r01c`'s
host tool); for link 7, what the launch-ending row needs that this brief could not design (which line files a
launch's ending on its command, per job of a head-to-head, and the box step that moves `JobEnded.refusal` and
`undone` there); Symptoms.
