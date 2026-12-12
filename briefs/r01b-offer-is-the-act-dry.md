# r01b-offer-is-the-act-dry: a run verb's offer is the def its handler raises; a draft serves its turn's refusal; every loop press is taken by the hold it was asked of

## House rules
**Model: Opus.** **BASE: `origin/release/next`** once every WAITS-ON check holds. `briefs/common.md` binds you;
where it differs, this brief wins.
**It differs:** (1) the base is `origin/release/next`, never a sha; (2) no wipe, no step, NO key move; (3) you file
NO ledger row and no "rows to file": what you cannot close stops the chain on a pushed green prefix and goes in the
report, under R01; (4) `gate.py --against` takes a REVISION; (5) no xdist, no WSL gate; the co-author line names
the model you run as; (6) link 5b makes ONE `docs/specs/roadmap.md` hunk (`:47–50`, the operator's decision of
2026-12-12, below). No other roadmap line.
**This is `r01b`**, the later chain of `r01-command-decided-by-its-handler.md` (same folder, § LATER CHAIN
`r01b`), less its link 7. Links 5, 6 and 8 are designed here; link 5 is split into 5a and 5b (`refactor-arcs.md`
§ Size: one decision per link). Where that section and this brief differ, this brief wins: link 6 and link 8 each
name the place where they differ.
**Every file:line was read at `origin/arc/r01d-handler-is-its-act` = `12576f06c`** (2026-12-12). `r13e` lands between
that commit and your base and moves the ledger, the generated contract and `BASELINE`. Recount every line in your
census at your base, and cite ledger rows by their bold title.
**A FRESH BUILD.** Run `git fetch origin && git checkout -B work origin/release/next`. If
`origin/wip/r01b-offer-is-the-act-dry` exists, continue from it instead (common.md § successor).
**WAITS-ON (content checks on your base; each false one stops you):**
- `git grep -c "Applier(" -- promptpotter` prints nothing (`r01d` landed).
- `git grep -q "def accepted_standing" -- promptpotter/application/commands/cycle_acts.py` (r01d's press helper).
- `git grep -q "class ArmSends" -- promptpotter/domain/dashboard_rows.py` (`r13e` landed, so the contract, the ledger
  and `BASELINE` you regenerate are past it).
- `git grep -q "isinstance(prior.state, ArmsGate)" -- promptpotter/application/initialization/open_cycle.py` (link 8
  has not landed).
**THIS CHAIN MOVES NO KEY.** No landing key, behaviour key, `WORLD`, treatment digest or cell address moves. After
each link, run `scripts/build_specs.py` and expect `landing_key.json` byte-equal. Every model this chain reshapes is
unfiled: `RunState`, `Controls` and its asks, `DraftReopenResponse` and `RunAdmission`'s field text. A filed
refusal's code (`Refusal.code: FiledCode`) is reused, never new. `SubmitArmsPayload`, `StandingEffect`,
`CommandAckRecord`, `DraftCampaignWire` and `ResolveOriginResponse` stay as they are. If a key moves all the same,
stop on the green prefix and name the `KINDS` row. `maintenance/steps.py::STEPS` is not yours.
`SERVED_CONTRACT` (`presentation/api/served_contract.py`) is not a key. It moves in links 5b and 6 alone; read its
value at your base (`402edf510d25613c` at r01d's tip, and r13e moves it) and name it old → new.
`webapp/lib/served-values.generated.ts` must not move: every served refusal keeps its code and its words
(`REFUSED_WITH_WORDS` lands in `types.generated.ts`, never there). A move there STOPS the link on its green prefix:
name the value that moved and the def that moved it.
**ROOT (R01):** a command is decided by its handler; an offer is the same function run dry.
**ROWS IT DISSOLVES (ledger § R01, text and Re-test at your base):** **Propose reads the launch refusal, not its
turn's** (link 6), and the roadmap's held decision (`roadmap.md:47–50`, link 5b). Link 8 closes no row: it closes
the take's side of the hold, which r01d's report names under Symptoms.
**DECIDED (operator, 2026-12-12):** a last launch's refusal does NOT withhold the offer.
- `RunState.refused_with` is history, and the next claim clears it (`run_state.py:116–117, :127`). Withholding on it would
  bar the one act that clears it.
- What bars a launch is what its handler's def answers dry, served as the admission's own `refusal`.
- Start stays offered, and the last refusal is worded "last launch refused" beside it.
- Dropped: withholding until an act the refusal names is taken.
**WHAT STAYS OPEN (R01 stays PARTLY):**
- **Every launch's ending files on its box END line**: link 7, NOT in this chain. It waits on R18's box-line step
  and an END line no brief has designed. Re-point the row's "Rides with" from "`r01b` link 7" to "`r01e` (designed
  after R18's box-line step)".
- **A read is filed as a command**: `r01c`. Not yours; leave the row's text.
- The Symptoms below that are "said in the report".
**FOREGROUND:** never end your turn on a running background sub-agent or command. **No paid call.** **THE BAR:**
readability first. Every design decision is made below. Where the tree contradicts one, stop on the green prefix
and say which; never redesign. **A chain that cannot make a link's fact green stops there.**

## The shape (read before any link)
1. **A refusal knowable before an act is ONE def below the doors.** It answers its refusal and never raises it. The
   handler raises it, and every served offer reads it whole. This is the existing pattern of
   `admission.py::campaign_refusal` and `money_admit.py::launch_refusal` ("answered, never raised"). An offer
   composed beside its handler is the old code this chain deletes.
2. **A run verb's refusal is a coded `Refusal`, reusing codes.**
   - The cycle's own words are coded `run_declined`, through `phases.py::worded_refusal`.
   - A phase that names a refusal (`RUN_PHASE_INFO[phase].refusal`: `run_queued`, `run_starting`, `run_stopping`,
     `run_detached`, `run_ending`) answers that refusal.
   - The handler raises it whole as `RefusalError(refusal)` (`domain/refusal.py:42`).
   - No new code: `FiledCode` types the filed ack's `refusal.code`, so a new code would move the landing key.
3. **Every loop press stands for the hold of its ask; the `auto` mode, turned on or off, stands for none.**
   - One def answers which hold a press stands for.
   - A run takes only its own hold's presses (the mode aside).
   - A press whose hold released reads `voided`.
   - Turning `auto` off is a mode change exactly as turning it on is: no run's death voids it (link 8, Decision 2).
   - No payload field and no lock. Never a second `holder` read in a handler.
4. **Off the loop:** an async handler makes every new read of the wallet, the keys or a draft through
   `asyncio.to_thread` (as `paid_call` offloads its admission, `admission.py:374–378`).

## Link 5a [no key]. A run verb's refusal is one coded def: its handler raises it, its offer reads it whole
**What is wrong at base.** `RunState`'s five refusal defs answer `str` (`domain/phases.py:304–355`):
`start_refusal`, `pause_refusal`, `skip_refusal`, `lookahead_refusal`, `arms_refusal(keep)`.
- Their four no-run sentences are `str` constants (`:263–266`: `PAUSE_NO_RUN`, `SKIP_NO_WALK`, `ARMS_NO_GATE`,
  `LOOKAHEAD_NO_RUN`).
- The handlers keep them coded `command_rejected`: `cycle_acts.py::accepted_standing :117–124` and
  `launching.py::_start_refused :359–366`.
- The offer re-wraps them coded `run_declined`, and for a start it swaps in the phase's own refusal
  (`hierarchy.py::RunAdmission.of :105–144`, the `own` branch `:115–118`).
- So a refused start, pause, skip, arms or look-ahead keeps another code than its offer, and a start refused by its
  phase keeps other words too ("A run of this cycle is in flight", `:313`, where the dock serves "Queued — …").
**The change:**
- Each of the five defs answers `Refusal | None`.
- The four constants become `Refusal`s coded `run_declined` (`worded_refusal`).
- The `INNER_*` sentences stay `str` in `command_kinds.py`: `Row.on_inner` and `dispatcher.py:371–372` read them.
  The defs wrap them coded `run_declined`.
- `start_refusal` answers, in this order (today's order, `phases.py:305–313`; an inner or superseded cycle is
  refused even where resumable):
  1. the inner refusal;
  2. the successor's label, coded `run_declined`;
  3. None where resumable;
  4. `RUN_PHASE_INFO[self.run_phase].refusal` where the phase names one;
  5. else the in-flight sentence coded `run_declined`.
- So `RunAdmission.of` reads `declined` whole: `refusal = info.refusal if info.action is None else declined`. The
  `own` predicate and the `worded_refusal("run_declined", declined)` wrap go.
- Served values stay byte-equal, because the offer's values are the same Refusals. Check: `served-values` unmoved.
**Readers (every one, from the census at r01d's tip):**
- `cycle_acts.py`:
  - `accepted_standing(hold, refusal: Refusal | None, unheld: Refusal | None = None)` raises `RefusalError`.
  - The four press handlers `:127–152`; `set_sample_lookahead`'s `auto` arm passes `None`.
  - The import `:36`.
- `launching.py`:
  - `_start_refused :363–364` raises `RefusalError(refused)`.
  - `launch_cancels :248–249` words `refusal.message`, under its own `task_uncancellable`.
  - `_leave_parent :455`: `contextlib.suppress(ConflictError)` becomes `contextlib.suppress(RefusalError)`. A
    `RefusalError` is no `ConflictError` (`domain/refusal.py:42`): unedited, the parent's refused pause (every
    parent no run holds meets `PAUSE_NO_RUN`) escapes, and every fork off a paused or ended parent fails. No other
    409 reaches that dispatch: its `CommandCall` mints a fresh id and key (`dispatcher.py:72–73`), and every refusal
    the pause's handler answers is now a `RefusalError`. Its cover is every fact that forks off a parent no run
    holds (`test_supersede.py`, `test_fork.py`), green unedited.
- `served_dashboard.py:489` (`run.lookahead_refusal is None`) and `:749` (`skip_refusal` serves `.message`).
  `skip_refusal: str` stays a served `str`, and `RemoteControl.tsx:57` is unchanged.
- `narration.py:68` (`LOOKAHEAD_NO_RUN.message`).
- `hierarchy.py:110–118`.
**Deleted:** `launching.py::launch_cancels`' spawner branch (`:242–243`, `if job.holder.slot == "spawner"`).
- It is unreachable. `launch_cancels` reads only `launched_jobs` (`command_reading.py:168–176`): the jobs a
  command's ack names.
- Every job a command launches holds `CampaignLaunch(slot=dispatched.call.slot)` (`launching.py:372, :396, :473,
  :536, :564`), and `CommandCall.slot` is `Literal["machine","host"]` (`dispatcher.py:76`).
- The spawner slot is asked with no command (`inner/spawn.py:268–271`). No test reaches the branch (grep).
- It was the third "is inner" predicate beside `payload.descend` and `RunState.inner`; the dispatcher's
  `kind.on_inner` (`dispatcher.py:371`) stays the one.
**Facts:**
- `tests/rules/test_cycle_acts.py` table, rewritten. `accepted_standing` raises `RefusalError` whose `.refusal` is
  the given def's, or the unheld one; else it stamps the hold. Red at base: the signature takes `str`.
- `tests/edges/test_command_log.py`, the unheld-press fact (`:507–544`). Each refused press's kept refusal (its
  `CommandBook.end(...).refusal`) has code `run_declined` and the constant's message. Red at base:
  `command_rejected`.
- `tests/edges/test_cycle_holds.py`, beside the queued-launch fact (`:90–102`). A `start-run` asked while its cycle
  is QUEUED keeps the refusal `admitted(stores, at, run).refusal` serves: code `run_queued`, the same message. Red
  at base: `command_rejected`, "A run of this cycle is in flight…".
**Holders that change (census each at base):** `test_escalation.py:176` (`RefusalError`, code `run_declined`) and
`:192`; `test_command_log.py:519–520, :529, :537` (`:537` compares `.message` to the constant, now a `Refusal`);
`test_supersede.py:380` (`RefusalError`, `match=fork.cycle_id`). r29c appends no `test_supersede.py` fact
(dropped, orchestrator 12-12): the file is yours alone. Run `git grep -n "raises(ConflictError" -- tests` and run each
fact it names around a run verb. `test_cycle_holds.py:99` and `test_embedded_run.py:266` hold under `None` unedited
(`test_embedded_run.py` is r29c's: never edit it).
**Probes (old code standing, by def):**
- `git grep -cE "_refusal\(self[^)]*\) -> str" -- promptpotter/domain/phases.py`: 5 → 0.
- `git grep -c 'slot == "spawner"' -- promptpotter/application/commands`: 1 → 0.
- `git grep -c 'worded_refusal("run_declined", declined)' -- promptpotter/domain/hierarchy.py`: 1 → 0.
- `git grep -c 'code="command_rejected"' -- promptpotter/application/commands`: `cycle_acts.py:2`, `launching.py:1`
  → `cycle_acts.py:1` (`delete_cycle :160` stays; it is not a run verb).
- `git grep -c "suppress(ConflictError)" -- promptpotter/application/commands/launching.py`: 1 → 0.
**Five doors:** a refused run verb ends `rejected` with the def's refusal kept, under one `CommandDispatcher`. Every
door reads the kept refusal whole (`host_surface.py:488–489` raises `RefusalError(refusal)`, the CLI's `--json`,
REST). Name the code move in the report: `command_rejected` → `run_declined` / the phase's code.

## Link 5b [no key; SERVED_CONTRACT]. A launch's ask raises what its offer serves; a last launch's refusal is history
**What is wrong at base:** each offer composes a refusal that its handler never asks.
- **Start's offer:** `admission.py::admitted :119–128` composes `campaign_refusal`, then the money's
  `launch_refusal` at `next_launch_budget` (`requested=Budget()`).
  - The ask (`launching.py::start_run :369–373`) raises only the run state's refusal.
  - The campaign's refusal is raised at the ask inside `request_jobs` (`admission.py:220–221`).
  - The money is met only in the job's act (`_start_run_act :376–386`, `admit_alone`), so a start its offer refuses
    is accepted, queues a job and ends refused on its END line.
- **Fork's offer:** `launching.py::fork_preview :145–161` composes steer, the lay (`fork_laid`) and the money at
  `_fork_ask`. `fork_cycle :389–397` raises the steer and the lay at its ask, and meets the money only in `_fork_act`.
- **The CLI's wording:** `views/render/answers.py:81–82` (`cycles`) and `:142–143` (`dashboard`) print `refused:`
  beside `next: start`, which reads as a bar.
**The change:**
- **`admission.py::cycle_launch_refusal(stores, at, requested: Budget) -> PotterError | None`** (new, 0 hits) answers
  `campaign_refusal(stores, at.campaign)`, then the money's `launch_refusal(account_wallet(stores),
  next_launch_budget(config, stores=stores, at=at, requested=requested), campaign_sends(stores, at),
  tier=tier_ceiling(stores), refusing=None)`.
  - `next_launch_budget :598–602` gains `requested: Budget = Budget()`. Its other readers (`bench/fork.py:248`,
    `evidence/head_to_head.py:511`, `admission.py:417`) pass none and are not edited.
  - `config` is `cycle_config(stores, at).config`, as `admitted :124` reads it.
  - `admitted` reads it at `Budget()` (only where `RunAdmission.launches(run)`, as now).
  - `_start_refused(stores, at: CampaignCycle, payload, *, own_job)` (it takes `at`, not `hop`) raises the run
    state's refusal; then, where `own_job is None` (the ask: no job of it holds a claim yet; its existing meaning,
    no new flag), `cycle_launch_refusal(stores, at, payload.budget)`; and only then rewinds (`rewind_enters`): a
    refused ask writes nothing. `start_run` calls it off the loop (`asyncio.to_thread`). The act (`own_job` set)
    never asks the dry def: its `admit_alone` is the live admission, against a wallet that excludes its own hold.
- **`launching.py::fork_refusal(stores, at, payload, config) -> SendRefusedError | None`** (new, 0 hits) answers
  `_fork_ask` → `declare_run_budget` → `launch_refusal(…, refusing=None)`: today's `fork_preview :153–156`, moved.
  `fork_preview` reads it. `fork_cycle` raises it after `fork_laid` and before `library.bank_versions` (a refused
  ask banks no prompt edit), off the loop.
- **One speller for the decision's words:** `domain/hierarchy.py::REFUSED_WITH_WORDS: Worded[Literal["refused_with"],
  str] = Worded({"refused_with": "Last launch refused"})` (0 hits), beside `RUN_ACTION_WORDS :86`.
  - `build_ts_types.py::_word_tables` exports every annotated `Worded` binding into `types.generated.ts`, as it
    exports `AHEAD_LABELS`: no edit of `build_ts_types.py`.
  - `answers.py:82, :143` print `f"{REFUSED_WITH_WORDS['refused_with']}: {refused.message}"`.
  - `webapp/lib/hooks/useRunControl.ts:76` words its note `${REFUSED_WITH_WORDS.refused_with}: ${message}`.
  - The dedupe at `RunControlButton.tsx:23` compares the two refusals' messages, never the worded note.
  - `RunAdmission.refused_with`'s description (`hierarchy.py:97`) says it never withholds the offer.
**Facts:**
- `tests/edges/test_launch_refusals.py`, start: with no key paying the cycle's sends at its ask, a `start-run` ends
  `rejected` at its ask. Its kept refusal has the code, details and acts of the cycle's served
  `admission.refusal`, and no job is asked (`registry.list_queued()` empty, no box line). Red at base: accepted, a
  job asked.
- Same file, fork: a `fork-cycle` with no key paying keeps `fork_preview(stores, hop, overlay).refusal`'s code,
  details and acts, and no job is asked. Red at base.
- An EDGE in `tests/edges/test_launch_refusals.py` (not a rule: `answers.py::cycles` reads the store through
  `latest_launch :73`, and a rule takes no home, `tests/CLAUDE.md` § Three tiers; no fact renders `cycles` today). A
  cycle whose last claim was refused, seated as `test_host_tasks.py:187–211` seats it (`request_jobs`, then
  `Opening.of(...).__exit__` with a `NoApiKeyError`), its listing read through `HierarchyParams` and rendered by
  `answers.cycles`: a line reads `Last launch refused: …` and the cycle's line ends `next: start`. Red at base:
  `refused:`.
- `RunControlButton.test.tsx:80`: the note reads "Last launch refused: …" beside the Start. Red at base.
**Must stay green UNEDITED:**
- `test_job_worker.py:174–204`. Its keys go after the ask, so the job's END line refuses. Its `run_here` now meets
  `no_api_key` at the ask with the same code, details and acts. If it goes red, stop and say so: the ask's refusal
  differs from the act's.
- `test_host_tasks.py:187–211` (it asks through `request_jobs` and never reaches a handler) and `test_fork_steer.py:142`.
**Probes:**
- `git grep -n "refusing=None" -- promptpotter/application` names three sites at base (`admission.py:126`,
  `launching.py:156`, `draft_build.py:161`). After 5b and 6 each sits in a def with two readers, its offer and its
  handler: `cycle_launch_refusal(`, `fork_refusal(` and `draft_launch_refusal(` (link 6) each have two call sites.
- `git grep -c "refused: {" -- promptpotter/application/views/render/answers.py`: 2 → 0.
**Docs in this commit:**
- `roadmap.md:47–50` becomes, in the form of `:45–46`: "**R01 — a last launch's refusal never withholds the offer
  (DECIDED 2026-12-12)**: `RunAdmission.refused_with` is history, cleared by the next claim; what bars a launch is
  its handler's def run dry, served as the admission's `refusal`; the CLI and the webapp word it `Last launch
  refused:` beside `next: start`."
- Ledger § R01: the heading's `needs:` drops "the decision whether a last claim's refusal withholds the offer (…)",
  and the table row drops "decision: a last claim's refusal".
- One `CHANGELOG.md` line: a launch the offer refuses is refused at its ask, and the CLI says `Last launch refused:`.
**Five doors:** one dispatcher and one def under all five. The CLI and the webapp word the refusal through one
exported table, and the host and REST serve the kept refusal.

## Link 6 [no key; SERVED_CONTRACT]. A draft serves its turn's refusal beside its launch's; a Start raises its offer
**What is wrong at base:**
- `IngestConversation.tsx:133` gates Propose (a paid `resolve-origin` turn) on `draft.launch_refusal`. That is the
  Start's composition (`draft_build.py::draft_wire :157–164`: money, then `unrunnable_refusal`, then
  `route_refusal`), so a draft refused only for its routes or its target's money cannot buy the turn that could
  fix them (row **Propose reads the launch refusal, not its turn's**).
- The turn's handler (`campaign_acts.py::resolve_origin :172–178`) raises `unrunnable_refusal` alone. It meets an
  unpaid check-in provider only at its send (`origin_resolve.py:86–88` → `paid_call` → `keyed_client`).
- `start_checkin` (`launching.py:557–572`) asks nothing of the money at its ask: a Start its offer refuses queues
  a job.
**Where this differs from the r01 section (decided):**
- **(a) Where the turn's refusal lives.** It goes on **`DraftReopenResponse`** beside `turn_owed` (`draft_build.py:
  108–116`), NOT on `DraftCampaignWire`. The reason: `resolve-origin` keeps a `ResolveOriginResponse` holding a
  `DraftCampaignWire` in its ack's untyped `answer` (`dispatcher.py::keeps_answer :288–291`, `kept_answer
  :298–299`), and `landing_key_table` does not hash it (`CommandAckRecord.answer: dict[str, Any]`). A required wire
  field would break every kept answer on a retry's replay with no step able to carry it. `DraftReopenResponse` is
  a read (`read_params.py:742`) that no ack keeps. The turn's two facts (owed, refused) then sit together.
- **(b) The turn's refusal includes its own payer.** An unpaid check-in provider bars the turn, and the turn's
  handler raises it (at the send today). Run dry, the offer says it, so a keyless account's Propose stays disabled
  (`ProposeFromRows.test.tsx:10`'s intent) while a draft refused only for launch offers it.
**The change:**
- `origin_resolve.py::checkin_provider(stores) -> str` (new) is the check-in's provider, read once:
  `checkin_manifest(stores.root).config.answered_by()[0]`. Today it is spelled at `origin_resolve.py:86` and
  `launching.py:332`; both read the def.
- `origin_resolve.py::turn_refusal(stores, draft, pipeline, dataset) -> PotterError | None` (new, 0 hits) answers
  `unrunnable_refusal(pipeline, draft.dataset_name, dataset)`, then the check-in provider's unpaid refusal
  (`provider_send(stores.api_keys.load(), checkin_provider(stores))`; `send.unpaid()` where `payer is None`).
  `resolve_origin` raises it in place of `:174–178`, before the paid call, off the loop.
  `DraftReopenResponse.turn_refusal: Refusal | None` (described as "What refuses a check-in turn now; null where
  one may be bought") is set in `_reopened :126–140` from the same def.
- `draft_build.py::draft_launch_refusal(stores, draft, pipeline, requested: Budget) -> PotterError | None` (new, 0
  hits) answers today's `:157–164` composition. The money is declared as the act declares it:
  `declare_run_budget(declared, armed=Budget(), requested=requested)` over the budget `_checkin_act` reads. If
  `pipeline.cycle.config.optimization.budget` and `source_config(stores, draft_source(…)).optimization.budget` are
  two reads of one budget, read one; if they differ, stop and say so.
  - `draft_wire` reads it at `Budget()`; the served `launch_refusal` is byte-equal.
  - `_checkin_served :549–554` returns its `pipeline`. `start_checkin` raises the def at `start.budget` for a
    single-run Start, off the loop, before `_asked`.
  - A head-to-head Start keeps its arms' own ask-time admission (`_arms_asked`), unchanged.
- **Webapp:**
  - `useIngestFlow.ts`: `IngestFlow` (`:79`) gains `turnRefusal: Refusal | null`, read off the held draft's one read
    (`served`, `:207`: `served?.turn_refusal ?? null`), NEVER kept on a phase. A phase field would go stale: the
    read's re-land (`:209–211`) refreshes only a `ready` phase's `draft` (`commitDraftUpdate :200–203`), so a key
    added in another tab would leave Re-run disabled until a reopen.
  - `IngestConversation.tsx:133` passes `flow.turnRefusal` to `ProposeFromRows`.
  - The Re-run button (`:270`) is disabled by it, beside its refusal.
  - `useIngestFlow.test.ts:103–106` and `useLaunch.test.ts:217–220` add `turn_refusal: null` to their bodies.
**Facts:**
- The row's Re-test. A draft refused only for its route (`test_launch_refusals.py:172`'s unlisted model) serves
  `reopen_draft(...).turn_refusal is None` beside `draft.launch_refusal.code == "model_unlisted"`. A draft run init
  refuses serves the `turn_refusal` that `resolve-origin` keeps `rejected` (code and message). Home:
  `tests/edges/test_checkin_draft.py`, beside the `turn_owed` fact (`:429`). Red at base: no field.
- A keyless check-in serves `turn_refusal.code == "no_api_key"`, and its `resolve-origin` is rejected with the same
  refusal before any job is asked (red at base: no field, and `paid_call` asks a job first).
- A `start-checkin` on the unlisted-model draft is rejected at its ask with `draft.launch_refusal`'s code, details
  and acts, and no job is asked. Red at base: accepted, then refused in its act.
- Vitest (`useIngestFlow.test.ts`): the flow serves the read's `turn_refusal` as `turnRefusal`, and a re-read
  serving another moves it with no reopen; in the awaiting-context stage Propose is enabled with
  `draft.launch_refusal` set and `turn_refusal` null. Red at base.
**Must stay green UNEDITED (each files a single-run `start-checkin`, which now meets the def at its ask):**
`test_host_surface.py:202–246` (`draft_held` is raised in `dispatcher.py::_on_draft :483–487`, before the handler),
`test_spend_outlives.py:465–479`, and `test_draft_campaign.py:128–172` but for one line below. If one goes red
otherwise, stop and say which refusal its ask met: the ask refuses what the draft's offer serves.
- **`test_draft_campaign.py::test_an_uploads_start_asks_the_mints_refusals_before_its_dataset_lands`, decided:** its
  slug step (`:156–170`) renames the STARVED draft and expects `SlugTakenError`, which at base its act raises before
  the starve. If the starve is in the draft's served `launch_refusal` (money, run init or routes), the ask now
  raises it first: the slug step then lays back the draft's config without `starved` (one `.patch(config=…)` beside
  its `slug=`), since its point is the collision. That one edit, in this commit; no other line of that file.
**Probes:**
- `git grep -c "launch_refusal" -- webapp/components/ingest/IngestConversation.tsx`: 2 → 1.
- `git grep -c "unrunnable_refusal(" -- promptpotter/application/commands/campaign_acts.py`: 1 → 0.
- `git grep -c "checkin_manifest(stores.root).config.answered_by()" -- promptpotter`: 2 → 1.
**Docs:** delete the row **Propose reads the launch refusal, not its turn's** in this commit.
**Five doors:** a turn and a Start are refused at the ask by one def each, under one dispatcher. The webapp's two
turn doors (Propose, Re-run) read the served `turn_refusal`.

## Link 8 [no key]. Every loop press is taken by the hold it was asked of
**Where this differs from the r01 section (decided):** its leaning (2), arms standing for their gate across a resume,
is reversed by Decision 1 (DECIDED YES, below); its ask (3), a stale one-round press never replacing a standing `auto`, is
REJECTED by the orchestrator (12-12): a one-round press turns `auto` off at its ack, for no run (Decision 2).
**What is wrong at base.** Every press is stamped with its hold (`StandingEffect.hold`, r01d), but only a pause's
stamp is read:
- `Controls.for_hold` (`command_log.py:84–85`) filters `pauses` alone.
- `CommandBook.status :312–315` voids a released hold's PAUSE alone, and `controls :336–341` drops a released hold's
  pauses alone.
- `RunControl` hands skips, submissions and the look-ahead through unfiltered (`run_phase_control.py:149–177`).
- The look-ahead slot's entry names no hold (`LookaheadAsk :65–68`), so no read can drop a one-round press whose
  run released.
- `enter_cycle` keeps the whole inbox when the prior record is an `ArmsGate` (`open_cycle.py:123, :126–129`).
- So a skip, arms or one-round look-ahead accepted under R0's hold is R1's to take, or stands `accepted` and inert.
**Decision 1 — DECIDED (operator, 2026-12-12: "yes"). Arms are asked of the RUN (its hold), not the gate; the
payload names no gate.** A resumed gate is a new gate: an answer given before a crash is given again
(this reverses the carry `open_cycle.py:126–127` states). A gate's close voids every other answer its hold holds.
The evidence:
- **One gate at a time per hold.** An answer is admitted only while a live HELD producer stands at the gate
  (`phases.py:343–348`, GATE derived only then, `run_state.py:74–75`). The gate holds once per round and closes
  with `Running` (`round.py:103–129`, `:128`).
- **A resumed gate is a new gate.** It appends a new `ArmsGate` (`round.py:111`) with a new `held_at`, which names
  the hold (`command_reading.py:62–68`: "each round holds afresh"). The host keys its answer by that stamp and asks
  again (`host_surface.py:216–217`).
- **No field.** A field on `SubmitArmsPayload` is a field of the filed `CommandRecord` (a landing-key move), and no
  step could say which gate an old answer named.
- **Nothing pins the carry.** `git log -S` traces it to `092418bd6` (2026-11-14), before holds were stamped, and no
  test holds it (grep `ArmsGate` in `tests/`).
- **A banked answer is not affected.** A resume finding the round's banked answer uses it with no gate
  (`round.py:107–110`).
- **The second-answer bug.** Two answers accepted for one gate both stand under one hold. The gate takes the first
  (`standing_submission()[0]`), so at base the second answers the run's NEXT gate, whose `keep` indexes another
  round's drafts. The gate's close voids it (`RunControl.void_submissions()` after the `Running` append, below),
  the take's own window included.
**Decision 2 (orchestrator, 12-12): `auto` on or off is a mode change, and a mode change stands for no run.** The
drafter's two-slot design (a voided one-round press leaving `auto` on) is REJECTED: a run dying before its next
round would bring a turned-off "Every round" back at the next launch, a spend surprise.
- **`auto` on stands for no hold.** Its handler accepts it with no run (`cycle_acts.py:147–149`), and
  `hold_released(None)` is False (`holders.py:82–83`).
- **`auto` off is any `set-sample-lookahead` whose filed payload says `auto: false`**
  (`SetSampleLookaheadPayload.auto`, `command_payloads.py:191`, unchanged). It ends the mode at its OWN ack, never
  at its take: a disarm (`armed` false) at its `applied` (`_Inbox.feed :134–137`), a one-round press at its
  `accepted` (`_arm :159–163`), each replacing the slot. That is today's latest-wins, KEPT: no release, void or
  death reaches it, because it is done in the fold at the ack. No field, no new kind, no new ack: `CommandRecord`,
  `CommandAckRecord` and `landing_key.json` do not move. The webapp's "Every round" switch already sends it
  (`components/shell/remote/SamplesInFlight.tsx:131` → `useRemoteModel.ts:44–48`, same folder), and its every other
  press carries the standing `auto` (`useRemoteModel.ts:54, :59, :63–65`), so only that switch (or a press from
  another door with `auto` off) ends it.
- **What a one-round press stands for is its round alone.** Its `LookaheadAsk.hold` is its stamp. Released untaken,
  it reads `voided`, `controls` drops it and the slot reads empty: `UNARMED`, or the outer's followed Max speed;
  never the `auto` its ack ended. So the switch's off-press ITSELF reads `voided` after its run dies (its depth
  stood for that run); what no death voids is its mode change, done at its ack. Say so in the report, plainly.
- **Turning the mode off never needs a run (orchestrator, 12-12; fixed here, not filed).** At base, with no run
  walking, an `auto: false` press at a depth above 1 is refused, so "Every round" stays on: the same spend surprise
  this decision rejects. A no-run `auto: false` press is accepted and ends a standing `auto` at its ack (recorded
  `applied`, arming nothing), and the fold clears the slot on an `applied` ack that follows no accept. Red at base:
  a fact in `test_command_log.py` presses `auto` on, then `auto: false` at depth 3 with no run holding, and reads
  `CommandBook.lookahead` → not `auto`. `r01d`'s `:507` fact stays green unedited (its `cells=2` press precedes its
  `auto` press).
- **One slot stays.** `Controls.lookahead` holds the mode or one one-round press, never both: no `mode` field.
  `LookaheadAsk` gains `hold` (`standing_hold`'s answer: None for the mode).
- **The reads.** `CommandBook.lookahead :343–351` is unchanged: the slot of `controls` (now less a released press),
  else the outer's followed Max speed. It is read by the dashboard (`served_dashboard.py:797`) and the run
  (`run_phase_control.py:167–170`) alike: a cycle has one live holder (`holders.py::holder_of`), so the live hold
  is the run's own. `spend_sample_lookahead` takes through its own hold (`_inbox()`), and `untaken` still spares
  the slot's `auto` alone (`:356–357`): an `auto` the slot replaced is voided at the next boundary, as at base.
**Decision 3: one rule for every press.**
- **One def.** `command_log.py::standing_hold(filed: CommandRecord, effect: StandingEffect) -> str | None` (new, 0
  hits) answers None for an `auto` `SetSampleLookaheadPayload`, else `effect.hold`. It is read at the three raw
  sites (`:131` the fold, `:314` `status`, `:371` `_standing_for`).
- **On-disk autos.** It derives from the filed payload, so an `auto` an earlier ack stamped with a live run's hold
  (`cycle_acts.py:149`; the launch's depth press `launching.py:639–642`) keeps standing with no step.
- **Status.** `status` reads `voided` for every `accepted` command whose end is a `StandingEffect` whose standing
  hold released (no longer `filed.kind == PAUSE`).
- **Every entry names its hold.** Skips become `LoopAsk(command_id, hold)` (new, 0 hits); a submission becomes
  `(LoopAsk, payload)`; `LookaheadAsk` gains `hold`; `PauseAsk` has it.
- **One filter.** `Controls.for_holds(holds: AbstractSet[str | None])` keeps every entry whose hold is in *holds* or
  is None (it stands for no run: on YES, the mode alone). It replaces `for_hold`, at its two readers
  (`run_phase_control.py:106` `{self.hold}`, `run_state.py:123` `{hold}`). `controls` is `for_holds` over the live
  holds of its inbox, asking `hold_released` once per distinct hold.
**The rest of the change:**
- `CommandLog.void(subject, detail, *, sparing)` (`:465–470`) becomes `void(command_ids, detail)`, one mechanism
  with two id sources: `campaign_store.py::void_inbox :181–185` passes `book.untaken(subject, sparing=…)`, and
  `RunControl.void_submissions()` (new, 0 hits; beside `take_submission`, `run_phase_control.py:164–165`) passes
  every answer still standing under its own hold (`self._inbox().submissions`), detail "the gate closed on another
  answer".
- **The gate's close voids the rest.** `round.py::operator_arms` calls `run_control().void_submissions()` right
  after its `Running` append (`:128`), its one new line. Why there, and not at the take nor at the next gate's
  declaration: GATE is derived from the ledger's last record (`run_state.py:74`), so between the take's `applied`
  ack (`:122`) and `Running` (`:128`, past an awaited heartbeat exit) a second answer is still admitted, and a void
  at the take would miss it. At the close, it holds. A gate left by a pause (`StopLoop`, `:126–127`) never closes: its answers are
  its hold's, voided when that hold releases (YES) or carried (NO). `_take :113–123` is unchanged, and
  `standing_submission()` keeps answering `(command_id, payload)`.
- `open_cycle.py:126–129` voids unconditionally (`sparing=hold.control.hold`). The `prior` read `:123`, the comment
  and `ArmsGate` from the import at `:30` go (`PhaseRecord`, `Running`, `RunPhaseRecord` stay).
- `run_phase_control.py::spend_skip` acks `skips[0].command_id`.
- `docs/operations/persistence-and-state.md:87`'s `voided` clause adds: "`auto` is a mode and stands for no run; a
  look-ahead press with `auto` off ends it at its own ack".
- One `CHANGELOG.md` line: a resumed arms gate asks again.
**Facts:**
- **Rules** (`tests/rules/test_command_log.py`): the fold (`_Inbox` fed records and acks) and `for_holds`:
  - an `auto` accepted with a live hold's stamp holds `LookaheadAsk.hold is None`; a one-round press holds its
    stamp. Red at base: no field.
  - `Controls.for_holds({"h"})` keeps a pause, a skip, a submission and a one-round press stamped `h`, and the
    mode; it drops each stamped `g`. Red at base: no def.
  - an `auto` then a one-round press: the slot holds the one-round press alone; then voided, the slot is empty; a
    disarm clears it; a new `auto` replaces it. Green at base: it pins Decision 2.
- **Edges** (`tests/edges/test_command_log.py`, on the `RunBoundary`/`enter_cycle` setup of `:507–544`; the file
  stays under ~800 lines, `tests/CLAUDE.md`). **Where each assertion sits decides its colour at base:** after R0
  releases and BEFORE R1's `enter_cycle`, nothing at base voids an untaken press (status `accepted`, `controls`
  keeps it); AFTER R1's `enter_cycle` on a non-gate ledger, base's `void_inbox` (`open_cycle.py:128–129`) voids it by
  record. So each red half below is read before R1 enters, or at the gate seat (§ Gate), never after a non-gate
  entry.
  - A skip and a one-round look-ahead accepted under R0's hold; R0 releases untaken. Before R1 enters: each reads
    `voided` (`book().status`), `controls(subject)` holds neither, and `read_command` of the skip says `voided`
    (the five-door row). Red at base: `accepted`, and `controls` holds both. After R1 enters, R1's control takes
    neither (`skip_requested()` False, `sample_lookahead()` `UNARMED`): green at base, kept as the guard.
  - **"Every round" off survives a death:** under R0, `auto` pressed, then a one-round press with `auto` off (the
    switch's press); R0 releases untaken. Before R1 enters: that press reads `voided`, and
    `book().lookahead(subject).press` is `UNARMED`, never the `auto`. Red at base: `accepted`, and the read is the
    one-round press. After R1 enters, `sample_lookahead()` is `UNARMED`: green at base, it pins Decision 2 (the
    rejected two-slot design reads the `auto` there).
  - An `auto` asked while R0 held reads `accepted` after R0 releases and stands for R1 after R1 enters. Green at
    base; it guards `standing_hold`.
  - **At the gate seat (§ Gate; in `test_open_cycle.py`, beside the arms fact):** a skip accepted under R0 at a
    gate whose producer died is not R1's:
    after R1 enters, `skip_requested()` is False. Red at base: the `ArmsGate` carry keeps it, and R1 takes it. Green
    on YES and NO alike (a skip's stamp is R0's either way).
- **Gate.** The world has no door for a producer dying at its gate (`World.authored`, `tests/world.py:378`, runs a
  gate to its answer only; r29c § Later links 9 lists the `arm_gate=author` leg and the authored-arms hold):
  seat it as `test_host_tasks.py::_held_at_arms_gate :313–325` does (an `ArmsGate` appended on the cycle ledger,
  `edges/factories.py::run_holding` as R0), R0's death by `edges/security_world.py::_producer_died`, and name the
  seat in the report under R29.
  - `tests/edges/test_open_cycle.py`, on its `launch` fixture (`:72–79`): arms accepted under R0 at a gate whose
    producer died read `voided`; R1 claims (`run_holding`) and enters (`enter_cycle`), and R1's
    `standing_submission()` is None. Red at base: R1 takes them (`open_cycle.py:128`).
  - `tests/edges/test_command_log.py`: two answers accepted at one held gate; `take_submission(first)`; a third
    accepted after the take (the ledger still reads the gate); then `void_submissions()` (the close): the first
    reads `applied`, the second and third `voided`, and `standing_submission()` is None. Red at base: no def, and
    the second stands as `standing_submission()`. The close's call in `operator_arms` is run by every authored
    round (`World.authored`), green unedited.
**Holders that read the shape (census at base):** `test_escalation.py:195` (`inbox.skips == ()` holds),
`security_world.py:177` (`PauseAsk`, unchanged), `test_cycle_holds.py`/`test_reaper.py`'s `controls(...).pause`
reads (unchanged). `scoring/turns.py` calls `skip_requested`/`spend_skip`/`sample_lookahead` by name, unchanged:
never edit it.
**Probes:**
- `git grep -c "filed.kind == CommandKind.PAUSE" -- promptpotter/infrastructure/store/command_log.py`: 1 → 0.
- `git grep -c "isinstance(prior.state, ArmsGate)" -- promptpotter/application/initialization/open_cycle.py`: 1 → 0.
- `git grep -c "effect.hold" -- promptpotter/infrastructure/store/command_log.py`: 3 → 1 (inside `standing_hold`).
- `git grep -c "def for_hold(" -- promptpotter`: 1 → 0 (the closing probe `r01c` reads, below).
- `git grep -c "mode: LookaheadAsk" -- promptpotter/infrastructure/store/command_log.py`: prints nothing before and
  after (one slot; no `mode` field).
- `git grep -c "void_submissions()" -- promptpotter/application/runner/round.py`: nothing → 1 (the gate's close).
**Five doors:** one book answers every press's status (`read_command`, the cancel at `cycle_acts.py:58–59`, the
host's task read), and one control takes it. The webapp's controls read the served state. Behaviour that moves,
said in the report:
- a press of a released run reads `voided` for every kind;
- a resumed arms gate asks again (YES only);
- a second answer reads `voided` once its gate closes, and never answers the next gate;
- unmoved and now pinned: turning "Every round" off holds across a run's death (Decision 2).

## Owns
The defs and holders above, wherever they lie. Whole files: `application/commands/cycle_acts.py`,
`application/run_phase_control.py`, `application/datasets/origin_resolve.py`. Named parts alone:
- **Domain:**
  - `domain/phases.py`: `:263–266` and `RunState`'s five defs.
  - `domain/hierarchy.py`: `REFUSED_WITH_WORDS`, `RunAdmission.of`, `:97`'s description.
  - `domain/narration.py:68`. Shared with `r26d`, which edits `Narration._progress` alone.
- **Application:**
  - `application/commands/launching.py`: `launch_cancels`, `_start_refused`, `start_run`, `fork_preview`,
    `fork_refusal`, `fork_cycle`, `_leave_parent :455`, `_checkin_served`, `_checkin_act :586` (its unpacking of
    `_checkin_served`), `start_checkin`, `framing_paid :332`.
  - `application/commands/campaign_acts.py::resolve_origin`.
  - `application/jobs/launcher/admission.py`: `admitted`, `cycle_launch_refusal`, `next_launch_budget` and nothing
    else. No running chain holds `application/jobs/`: name every other hunk there a bug.
  - `application/datasets/draft_build.py`: `DraftReopenResponse`, `_reopened`, `draft_wire :157–164`,
    `draft_launch_refusal`.
  - `application/served_dashboard.py:489, :749`.
  - `application/views/render/answers.py:82, :143`.
  - `application/initialization/open_cycle.py:30, :123–129`.
  - `application/host_surface.py:487–493`, the Symptom's one edit and only if it applies.
  - `application/runner/round.py::operator_arms`: one line after `:128` (the gate's close).
- **Infrastructure:**
  - `infrastructure/store/command_log.py`: `LookaheadAsk`, `LoopAsk`, `Controls`, `_Inbox`, `standing_hold`,
    `CommandBook.status`/`controls`/`lookahead`/`untaken`/`_standing_for`, `CommandLog.void`.
  - `infrastructure/store/campaign_store.py::void_inbox`.
  - `infrastructure/run_state.py:123`.
- **Docs:** `docs/operations/persistence-and-state.md:87`; `docs/specs/roadmap.md:47–50` (link 5b); ledger § R01,
  its table row and the row link 6 deletes; two `CHANGELOG.md` lines (5b, 8); the generated files, regenerated and
  never hand-edited (**the lander rebases them by regenerating**); `scripts/complexity_ledger.py::BASELINE`
  (`--rebaseline` in the last commit, no row raised unsaid).
- **Tests:**
  - `tests/rules/test_cycle_acts.py`, `tests/rules/test_command_log.py`. No new rules file.
  - `tests/edges/test_command_log.py`, `test_cycle_holds.py`, `test_escalation.py:176, :192`, `test_launch_refusals.py`,
    `test_checkin_draft.py`; `test_open_cycle.py` (one gate fact appended).
  - `test_supersede.py:380` alone (5a).
  - `test_draft_campaign.py`: link 6's one decided line, only if its slug step goes red as named there.
- **Webapp:** `lib/hooks/useRunControl.ts`, `lib/hooks/useIngestFlow.ts`, `components/shell/remote/RunControlButton.tsx`
  and its test, `components/ingest/IngestConversation.tsx`, `lib/hooks/__tests__/useIngestFlow.test.ts`,
  `lib/hooks/__tests__/useLaunch.test.ts:217–220`.
**Abreast (may run beside you); shared files, each on disjoint hunks, regenerated or re-made by whichever lands
second:**
- `r29c-world-rows`: `docs/specs/code-debt-cleanup.md` (its § R29 and table row `:50`; your § R01 `:65–86` and row
  `:31`, lines at r01d's tip), `BASELINE` (each `--rebaseline`s; the second lander re-runs it). It cites your
  start refusal by def and asserts no class or code of it, and appends nothing to `test_supersede.py`. It never touches
  `application/commands/`, `application/jobs/`, `served_dashboard.py`, `runner/`, `webapp/`, `test_command_log.py`
  (read only), `test_open_cycle.py`.
- `r26d-compare-into-leader`: the generated contract (`types.generated.ts`, `served_contract.py`,
  `openapi.generated.json`: regenerated, never merged by hand), the ledger (its R26 section and row and R24's row;
  your R01's), `domain/narration.py` (its `Narration._progress` `arm` line; your `:68`). It never touches
  `commands/**`, `command_payloads.py`, `useLaunch.ts`, `roadmap.md`, `BASELINE` or `served_dashboard.py`. Of your
  webapp list it may edit `lib/hooks/useRunControl.ts` alone, and only if a reader of its Document moves it (its
  Holders): your 5b hunk is the dedupe `:76–77`; disjoint, the second lander rebases.
- `r13c`/`r13d` branches (unlanded) touch only `scoring/turns.py` and `tests/rules/test_turns.py`, which you never
  edit.
**Never touch:**
- **Filed models:** `domain/command_payloads.py`, `domain/command_effects.py`, `domain/command_events.py`,
  `domain/records/**`. Decision 1 adds no field.
- **Command reads and holders:** `application/command_reading.py` (r26d's `RefusedArm`; `ArmsHold` is read),
  `infrastructure/holders.py`, `application/scoring/turns.py`, `inner/spawn.py`.
- **Readers of `next_launch_budget`:** `bench/fork.py`, `evidence/head_to_head.py`.
- **Landing:** `application/maintenance/**` (`landing_key.json` by hand), `tests/edges/step_homes/`,
  `test_landing_steps.py`, `deploy-linux/`.
- **r29c's files:** `tests/world.py`, `test_embedded_run.py`, `test_wiring.py`, `tests/journeys/served_leg.py`,
  `scripts/offline_*.py`.
- **Unedited facts:** `test_job_worker.py`, `test_job_registry.py`, `test_host_tasks.py`, `security_world.py` (read;
  each stays green unedited).
- **Webapp:** `webapp/lib/hooks/{useLaunch, useFiles}.ts`, every r26d webapp file, `ProposeFromRows.test.tsx` (its
  prop-level fact holds), `RemoteControl.tsx`, `SamplesInFlight.tsx`.
- **Elsewhere:** `optimizer_manifest.py`, `optimizers/**`, `variation/`, every `pipeline.yaml`; every `r01c` holder
  (`read_params.py`, the `LIST_API_TOKENS` row, `ApiTokens.tsx`, `lib/api/account.ts`); **the live box**.

## Proof
- **Each link:** its probes, its facts red at base and green after, and `gate.py --changed`. Each link lands green
  alone, in the order 5a, 5b, 6, 8. 5a deletes before the rest reshape, and 8 touches no file of 6.
- **Where a new fact lives** (`tests/CLAUDE.md` § Three tiers): fold and helper rules in `tests/rules/`, everything
  that needs a jobs dir or a dispatcher in `tests/edges/` as named per link.
- **At the tip:** the full gate, then `gate.py --against <your base>`. These stay UNMOVED: the landing key, every
  behaviour key, the built-in fingerprint, the estimator, `WORLD`, every treatment digest, and each leg's round
  decisions and requests (`potter/l4` among the lines). What MAY move, each named and nothing else: the generated
  contract (5b, 6) and `SERVED_CONTRACT`. `served-values.generated.ts` does not.
- **THE CODE SHRINKS** (taken seriously, not literally). The chain's deletions:
  - the spawner branch;
  - the `own` wrap;
  - three inline offer compositions, each moved into the def its handler raises;
  - the `ArmsGate` exception;
  - the PAUSE-only voiding;
  - `for_hold`;
  - one provider spelling.
  For each def a link adds, hunt one deletion, and report `git diff --shortstat <base> HEAD -- promptpotter` per link.
- **Docs in the commit of the code they describe.** Each commit body names its ledger hunks. Link 5b edits R01's
  heading and its table row. Link 6 deletes its row. The last commit sets R01's probe, in the heading AND the table
  row's probe cell (`:31`), to "`Applier(` 0 · `inner_refusal` 0 · `slot == "spawner"` 0 · `-> str` refusal defs 0 ·
  `def for_hold(` 0" (status PARTLY; the last term only where link 8 landed: a chain stopped before link 8 leaves
  it out, and says so); re-points the launch-ending row's "Rides with" from "`r01b` link 7" to "`r01e`
  (designed after R18's box-line step)"; and the table row's needs cell from "r01b: … R18's box-line step" to "r01e:
  R18's box-line step". Its keys cell keeps "L (r01c)": this chain moves no key.

## Closing probes (what reads 0 at this chain's tip; `r01c-listing-is-a-read.md`'s WAITS-ON reads them)
Run at your tip; each `git grep -c` with no match prints NOTHING (and exits 1). Paste each, verbatim, beside its
output in the report.
- `git grep -c "Propose reads the launch refusal" -- docs/specs/code-debt-cleanup.md` → nothing (link 6).
- `git grep -c "Held:\*\* a decision, whether a last" -- docs/specs/roadmap.md` → nothing (link 5b).
- `git grep -c "def for_hold(" -- promptpotter` → nothing (link 8; holds on YES and NO alike: THE link-8 probe
  `r01c` reads).
- `git grep -cE "_refusal\(self[^)]*\) -> str" -- promptpotter/domain/phases.py` → nothing (link 5a).
- `git grep -c 'slot == "spawner"' -- promptpotter/application/commands` → nothing (link 5a).
- `git grep -c "isinstance(prior.state, ArmsGate)" -- promptpotter/application/initialization/open_cycle.py` →
  nothing (link 8, YES only).
- `git grep -q "def standing_hold" -- promptpotter/infrastructure/store/command_log.py` → exits 0 (link 8).

## Symptoms (each assigned; list every other one you meet, fixed in the link where one edit in an owned file closes it)
- **Fixed in 5a:**
  - `RunAdmission.of`'s `own` predicate is a second rule for which refusal a start shows.
  - The unreachable spawner branch, the third "is inner" predicate.
- **Fixed in 5b:** `useRunControl`'s dedupe compares worded notes (it would never match once one is prefixed).
- **Fixed in 6:** the check-in provider is spelled twice (`launching.py:332`, `origin_resolve.py:86`).
- **Fixed in 8:**
  - `open_cycle.py:126–127`'s comment states a carry that no hold rule allows.
  - The second-answer bug (Decision 1).
- **Check in 8; one edit if it applies:** `host_surface.py:487–493` matches a command's end RECORD (`voided` /
  `cancelled` acks), so a press whose hold released (derived `voided`, no record) reads accepted there while
  `read_command` says `voided`. If a loop press reaches that task read, match `read.status`; if none does, say so.
- **Said in the report under R01, NOT built (each needs a filed field, so a key move no link here owns):**
  - **A banked answer reads `voided`.** An arms answer banked before its ack (`round.py:119–122`, the producer lost
    between them) is used by the resume's banked path (`round.py:107–110`) but reads `voided`: the banked
    `RoundProposedRecord` names no command.
  - **A skip names no searchpoint.** A `skip-searchpoint` asked for candidate A and taken after A's walk ended cuts
    the next one.
- **Said in the report under R01, NOT built (not owned, or at base too):**
  - `shared/errors.py:202–203` says "`except ConflictError` reads every 409", false for a `RefusalError` (a kept 409
    raised whole), which 5a makes every run verb's refusal: the cause of `_leave_parent`'s edit.
  - A press the slot's next press replaced (`_Inbox._arm :160–161` drops it from the fold) reads `accepted` until a
    boundary voids it, though nothing stands for it: as at base.
  - With no run walking, "Every round" turned off at a depth past 1 sends a one-round press
    (`SamplesInFlight.tsx:131`), which `RunState.lookahead_refusal` refuses (`phases.py:335–341`), so the mode stays
    on; the switch is not locked then (`served_dashboard.py:480–488`). As at base; only a disarm (`armed` false)
    ends the mode with no run. Its root is in owned files (`cycle_acts.py::set_sample_lookahead`,
    `lookahead_refusal`), and its design is the orchestrator's to write here; until it is, not built.
- **Said in the report under R18, NOT built:** command acks keep answers outside the landing key.
  `resolve-origin`'s kept `ResolveOriginResponse` holds a `DraftCampaignWire` in `CommandAckRecord.answer:
  dict[str, Any]`, which `landing_key_table` does not hash, so any wire field breaks old kept answers on replay
  with no step. Link 6 avoids it; the root is R18's (every file one `KINDS` row).

**Push:** `arc/r01b-offer-is-the-act-dry`, and `wip/r01b-offer-is-the-act-dry` after every commit.
**Report** (`out/r01b-offer-is-the-act-dry-report`, `report.md`, ≤400 words):
- **Per link:** the commit and +added/−deleted under `promptpotter/`.
- **Checks:** probes before → after; each fact red at base → green.
- **Codes:** every kept code that moved (`command_rejected` → `run_declined` / the phase's).
- **Refusals moved to the ask:** every launch refusal that moved from its job's END line to its ask (start, fork,
  single-run Start).
- **Keys and contract:** the landing key unmoved; `SERVED_CONTRACT` old → new; `served-values` unmoved.
- **Behaviour:** link 8's behaviour lines (which Decision 1 answer it was built on).
- **Closing probes:** each command of § Closing probes with its output.
- **Rows:** the row closed (bold title) and the decision recorded; what stays open (link 7 as `r01e`, `r01c`).
- **Symptoms:** each, by the assignment above.
