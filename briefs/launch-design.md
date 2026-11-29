# launch-design: b6-definition, then b6-launch (tree `wt-crit` @ `935d07f6f`; every count is my own `git grep`, `tmp/w/span.py` or `wc -l` there; `[U]` = unverified)

Paths are under `promptpotter/application/` unless they start with `domain/` or `infrastructure/`. One lane: b6-launch's BASE is b6-definition's landing.

## 0. SURVIVOR: no reshape in either chain
- No request is persisted. `jobs/holds.py::LaunchAsk` is an in-memory dataclass holding a `SpendBook` (3 importers: `mint.py`, `holds.py`, `jobs/launcher/admission.py`). `jobs/launcher/held.py::JobSpec` rides stdin (`held.py:66`, `runner/entry.py:478`). `domain/command_events.py::QueuedLaunch` is `LaunchedAs` + `command_id` + `door`; its process re-acts the command and rebuilds the request (`queued_launch.py::act_queued`). Falsifier: `git grep -nE "FreshMint|ExistingCycle|ForkLaunch|InnerSeat|CheckinStart|LaunchRequest|RunnableDefinition|DatasetDefinition" -- promptpotter/domain/{job,command_events,spend}.py` is 0.
- **Three constraints bind both chains.** (a) `Job.holder` stays byte-identical: `CampaignLaunch(dataset_name, draft_id, campaign_id)`, `EmbeddedRun(dataset_name)`, `InnerRun(dataset_name)` (`infrastructure/data_root.py:331`, `:335` are the SURVIVOR rows). (b) Nothing is added to `domain/spend.py::HeldBudget` (it rides `JobSpec`). (c) A `Hold` line's `resource` and a send's `RootFiling` keep their values: the charge book reads as a survivor (`data_root.py:242`). A draft is `Fate.RUN` (`data_root.py:579`), and `draft.json` does not change: `domain/checkin_draft.py::UploadBasis.connector` stays a name (b5-dataset's filed row stands).

## 1. b6-definition: 3 links
**Why b5-dataset's link 3 stopped.** A session reads three side files by directory, so a draft that has not landed cannot plan. The reads today:
- `origin.yaml`: `infrastructure/store/dataset_access.py::read_dataset_origin`, called by `datasets/prompts.py::has_dataset_prompts` (:27) and `::origin_prompts` (:44), which `::declared_origin_prompts` and `::starting_prompts` call.
- `task.md`: `dataset_access.py::read_dataset_framing`, called by `::readable_task_context` (:396), `mint.py::_description_to_decompose` (:783) and `datasets/authored.py::read_authored_dataset` (:233).
- `answer_terms.txt`: `datasets/tabular_ingest.py::read_answer_terms_file`, called by `initialization/wiring.py::session_bank` (:186) and `authored.py:234`.
- The other two holders were outside its Owns: `wiring.py::bind_cycle_session` (:279) and `mint.py::LaunchRequest.connector`/`.endpoint` (:879, :883). The tenant's decomposed framing (`tenant_datasets.load_task_context`, written mid-mint by `bench/task_context.py::commit_task_framing`) is a store read by name, not a side file. It stays a read at plan time.

**Links, in order.**
1. **The definition carries its side files.** `authored.py::DatasetDefinition` gains `origin` (`read_dataset_origin`'s dict), `framing` (`DatasetFraming`) and `answer_terms`, read once in `authored.py::read_dataset_definition`.
   - Goes: `dataset_access.py::readable_task_context` 10; its tier rule moves into `task_context.py::committed_task_context`, its one caller, and reads `dataset.framing`. Lose their disk read: `has_dataset_prompts`, `origin_prompts`, `session_bank`, `_description_to_decompose`, `read_authored_dataset`.
   - `campaign_framing`, `committed_task_context`, `starting_prompts` and `declared_origin_prompts` keep their names and arity; the parameter type narrows to `DatasetDefinition`. Every caller already hands a definition (`session.dataset`; `datasets/ingest.py` hands `offered_dataset`'s), so the call lines `origin.py:295`, `:323`, `pipeline_resolve.py:557` and `ingest.py:165` are untouched. Three annotation lines narrow with it: `origin.py::resolve_origin_opt_search_point`'s `dataset:` parameter and `bench/export.py:26`, `:33`. `[U]`: `export.py`'s builder hands a definition (mypy is the falsifier). No fourth by-directory read stands on the session path: `git grep -nE "\.directory|is_dataset_dir" -- promptpotter/application/initialization/wiring.py promptpotter/application/datasets/loaders.py` hits `wiring.py:186` (the answer terms) and `:234` (a panel's own directory) only. `[U]`: `loaders.py::_loader` on a local source.
2. **Every request carries the definition.**
   - `LaunchRequest` gets one `dataset: RunnableDefinition` on the base. `LaunchRequest.connector` and `.endpoint` lose their by-name reads (mint:879, :883), and `bind_cycle_session` takes the definition.
   - One new seam read, `datasets/startability.py::campaign_dataset(stores, campaign)`, beside `::offered_dataset`. Its callers: `commands/launching.py::{start_run,fork_cycle,fork_preview}`, `runner/entry.py::run_job` (:440) and `initialization/scoring_scope.py::open_diagnostic` (:125), which is itself a door: its three callers hold only a hop.
   - `inner/spawn.py:258` and `:279` stay: they are the panel's and the seat's door reads, and `domain/l4/cells.py` cannot carry a definition. `InnerSeat` takes the one `_open_seat` read.
3. **The check-in plans off its draft.**
   - `mint.py::_land_draft` 45 goes, with its `refuse_unrunnable` loop (the plans ask it) and `mint.py:1202`.
   - New `authored.py::draft_definition(stores, draft, pipeline)`: the slug claim (`claim_own_definition`, still before any refusal), then the definition parsed from the documents `dataset_access.py::write_own_definition` writes. `read_dataset_definition` splits into its file read and a pure parse, and both callers use the parse. So a draft-held definition equals its read-back by construction. Its answer terms pass the same `tabular_ingest.py::_dedup_terms` that `read_answer_terms_file` applies to the one-term-a-line text `tenant_dataset_store.py::write_answer_terms` writes (:193).
   - A `DatasetBasis` draft takes the existing definition with the draft's answer terms where the account owns it. Its origin override stays the plan's `CycleStart`, so those bytes do not move.
   - The landing (`mint.py::commit_upload_definition` and `::persist_origin_answer_terms`) runs after the plans and before `mint`, at `CheckinStart.open` and after `arm_plans` in `stages.py::admit_head_to_head`. Behaviour: a refused Start over an existing dataset no longer writes its answer terms. Decided: correct, it matches "a refused Start takes no slug".

**Owns.** `datasets/{authored,loaders,startability}.py`; `datasets/prompts.py` except `::pipeline_node_overlay` (b5-node's); `dataset_access.py::readable_task_context`; `task_context.py::{campaign_framing,committed_task_context}`; `wiring.py::{bind_cycle_session,session_bank}` (b5-node owns `::_session`'s `dataset_overlay=` argument); `mint.py::{LaunchRequest.connector,.endpoint,_land_draft,open_checkin,CheckinStart.open,_description_to_decompose}` and each subclass's `dataset` field; `stages.py::{checkin_arms,admit_head_to_head}`' landing line; `scoring_scope.py::open_diagnostic`; `launching.py`'s three request builds; `entry.py:440`; `inner/spawn.py::_open_seat`'s `InnerSeat(` line; `bench/export.py:26`, `:33`; every line the done-when greps name.
- **Shared with b5-node:** `pipeline_resolve.py::Resolution.prompted_by`'s annotation, one line, is this chain's; the rest of `Resolution` is b5-node's. `datasets/loaders.py`'s one `sp_hash` line is b5-node's. **b6-seat:** `origin.py` is its file; this chain's is the one `dataset:` annotation line there. **b5-refusal2:** no shared file (`mint.py` is "not yours" there).

**Done when** [today]:
- `git grep -n "resolve_dataset(" -- promptpotter/application/initialization | wc -l` is 0 [4].
- `git grep -nw _land_draft -- promptpotter | wc -l` is 0 [2], and the same grep for `readable_task_context` is 0 [3].
- `git grep -nE "read_dataset_origin\(|read_dataset_framing\(|read_answer_terms_file\(" -- promptpotter | grep -v "def " | grep -v datasets/authored.py | wc -l` is 0 [5].
- `git grep -n "refuse_unrunnable(" -- promptpotter/application/initialization/mint.py | wc -l` is 2 [3]. A trace or test shows one `select_optimizer` call between a draft's Start and its first plan.
- **Sizes** [now], estimates `[U]`: `mint.py` ≤ 1,170 [1,206]; `dataset_access.py` ≤ 434 [444]; `wiring.py` ≤ 391 [391]; `prompts.py` ≤ 93 [93]. Named growth: `authored.py` ≤ 430 [388] (three fields, the parse split, `draft_definition`), `task_context.py` ≤ 277 [267], `startability.py` ≤ 230 [223].

**Data.** Links 1 and 2: none. Link 3: none by construction. If an offline leg's cycle id moves, it is a re-key: name old → new and say RUN wipe (b6-shared accepts both).

## 2. b6-launch: 4 links
**The 17 classes and one def, 525 span** (matches the critic):
- `mint.py`, 324: `LaunchRequest` 76, `CyclePlan` 54, `FreshMint` 50, `CheckinStart` 40, `ForkLaunch` 38, `InnerSeat` 31, `ExistingCycle` 20, `OpenedCheckin` 8, `Hosted` 7.
- `stages.py`, 201: `Admitted` 68, `Arms` 34, `admit_head_to_head` 31, `HeldLaunch` 29, `Launched` 9, `Inline` 8, `DatasetArms` 8, `CheckinArms` 8, `Asked` 6.

**The one shape.** `LaunchRequest` is one frozen dataclass with no subclass and no `NotImplementedError`:
- `dataset: RunnableDefinition`, `budget`, `step_rounds`, `hosted: Hosted | None`, `spawner: Spawner | None`, and `cycle: CampaignCycle | ForkAsk | MintAsk`, which is what it opens.
- `plans: tuple[CyclePlan, ...] = ()` and `source: OpenedSource | None`, set where the door planned before admission: a head-to-head's arms, and an inner seat's mint or resume. With `plans` set, `open` plans nothing: a `CampaignCycle` yields `resumed_session(plans[0])` (the inner seat's resume, which `_open_seat` resolved on its own session), and a `MintAsk` mints them. With none, `open` binds and resolves the resume, or opens the source and plans. `ForkAsk(parent, payload, start)`: `stand` cuts it and answers `replace(self, cycle=child)`. `MintAsk(layers, task_text, checkin: ServedPipeline | None, arms: HeadToHeadRequest | None, campaign_id)`.
- `OpenedSource(session, layers, origin_override, claim: DraftClaim | None, closing)` is the one opened source. It replaces `OpenedCheckin`, `DatasetArms`, `CheckinArms`, `ArmSource`, `_opened`, `dataset_arms`, `checkin_arms` and `open_checkin`. `closing` is set where the door opened it for the admission to close (a head-to-head); `Admitted._source` stays as its one closer, for `withdraw` too, and reads `request.source`. An inner seat's session is closed by `_open_seat`.

Where each subclass's difference becomes a value (`holder`, `declares`, `ask`, `stand` and `open` are each written once, as a `match` on `cycle`):
- `FreshMint`: `MintAsk(layers, task_text)`. `ExistingCycle`: `cycle` is a `CampaignCycle`.
- `CheckinStart`: `MintAsk.checkin` with its `DraftClaim`, which sets `holder.draft_id`, the adopted draft and the claim's release.
- `ForkLaunch`: `ForkAsk`, which sets `holder.campaign_id`, the campaign-ceiling `armed_budget` and the cut.
- `InnerSeat`: `spawner` (so `InnerRun`, no sends, the ask's spawner) and `plans`, over `MintAsk(campaign_id)` or the `CampaignCycle` it resumes.

**Stays, decided.** `CyclePlan`, `Hosted`, `HeldLaunch`, `Launched`, `Inline`, `Admitted`, and `Asked`. The critic lists `Asked` as old code; it is a typed pair with one build (`launching.py:234`) and one read (`stages.py:362`), and two loose parameters are no collapse. The family ends at 11 classes: those seven, `LaunchRequest`, `ForkAsk` + `MintAsk` (two value records) and `OpenedSource`.

**Links, in order. Each is one commit.**
1. **`instrument` leaves `RunScope`** (§ 3). Old code: `RunScope.instrument`, `InstrumentMode` 9, `InnerSeat.ask`'s override 3.
2. **One opened source.** Old code: the eight names above and `isinstance(…, CheckinArms)` (`stages.py:214`, which reads `source.claim`). One `open_source` opens it; `Arms.source`, `FreshMint.open` and `CheckinStart.open` take an `OpenedSource`. It names nothing link 3 adds.
3. **One request.** Old code: `FreshMint`, `ExistingCycle`, `ForkLaunch`, `InnerSeat`, `CheckinStart` (179 span), `LaunchRequest`'s three `NotImplementedError` members, and the two `isinstance(…, CheckinStart)` in `stages.py` (:259, :323). `Arms` still stands, holding its own `source` and `plans`.
4. **One mint-and-hold.** Old code: `Arms` 34, `admit_head_to_head` 31, `stages.py::_admit` 8, `Admitted._holding`'s match and `isinstance(…, Arms)` (:279).
   - A head-to-head is a `LaunchRequest` whose `MintAsk.arms`, `plans` and `source` are set. `stages.py::admit` asks N openings; `hold` mints `plans` on them through the one `mint`. **The admission order does not change.** N > 1 keeps slots and money under one gate and never queues: `admission.py::admit_arms` stays, called from `admit`. `hold` skips `admit_and_hold` where `Opening.held` is already set; `opening.py::slotless_opening` leaves it unset, so an inner seat and a host keep their money ask. A lone launch keeps slot, queue, then money in its holding process.

**Owns.** `initialization/{mint,stages}.py`; `launching.py`'s request builds, `::mint_head_to_head` and `::start_checkin`; `inner/spawn.py::_open_seat`; `inner/tasks.py::enter_inner_cell`; `infrastructure/run_scope.py::{RunScope.instrument,InstrumentMode}`; `jobs/holds.py::{hold_job,LaunchAsk.spawner,admit_money}`' `spawner`; `infrastructure/llm/spend_book.py::{SpendBook.root_filing,.enclosing}`; `open_cycle.py::arm_run_controls`; `session.py::LaunchSpan`; `domain/run_handles.py`; `entry.py::run_job`'s request line; `embedded_run.py`, `commands/dispatcher.py` and `queued_launch.py` at their import lines; every line the done-when greps name (`bench/fork.py:212`'s comment among them).
- **b5-node:** no shared def. **b5-refusal2:** no shared def; `jobs/launcher/opening.py` and `run_stop.py` are untouched, since the nested book is linked in `arm_run_controls`. **b6-seat:** `open_cycle.py` is shared; this chain's region is `::arm_run_controls`, and `::open_launch` and `::PreparedRun` are b6-seat's.

**Done when** [today]:
- `git grep -nE "^class (FreshMint|ExistingCycle|ForkLaunch|InnerSeat|CheckinStart|OpenedCheckin|DatasetArms|CheckinArms|Arms)\b" -- promptpotter | wc -l` is 0 [9], and `git grep -nwE "FreshMint|ExistingCycle|ForkLaunch|InnerSeat|CheckinStart" -- promptpotter tests scripts | wc -l` is 0 [31].
- `git grep -nwE "admit_head_to_head|ArmSource|dataset_arms|checkin_arms|open_checkin" -- promptpotter | wc -l` is 0 [18].
- `git grep -n "raise NotImplementedError" -- promptpotter/application/initialization/mint.py | wc -l` is 0 [3], and `git grep -nE "isinstance\([^)]*(CheckinStart|CheckinArms|Arms)\)" -- promptpotter/application/initialization | wc -l` is 0 [4].
- `git grep -nE "run_scope\(\)\.instrument|InstrumentMode" -- promptpotter | wc -l` is 0 [8], and `RunScope` has 11 fields [12]. `git grep -nE "require_spend_book\(" -- promptpotter/application/initialization | wc -l` is 0 [2].
- `git grep -nE "^class " -- promptpotter/application/initialization/{mint,stages}.py | wc -l` is at most 13 [19: the 17 and two error classes].
- **Sizes** [now], estimates `[U]`: `mint.py` ≤ 1,090 [1,206; ≤ 1,170 after b6-definition]: 263 span of request classes becomes about 140, and `open_checkin` 19 leaves. `stages.py` ≤ 330 [421]: 118 span leaves, about 27 arrives. `run_scope.py` ≤ 122 [133]. `launching.py` ≤ 529 [529].

**Data.** None in any link. No record, key or digest moves; every leg and the six digests are unmoved. A moved digest is a defect in this chain, not a re-key.

## 3. `RunScope.instrument`'s carrier
- **The carrier is the seat's ask, and the nested book holds it for the run.** One value, `domain/run_handles.py::Spawner(book, kind, root_round)`; the name is free (`git grep -nw Spawner` is 0).
- **Bound before the inner round.** `inner/tasks.py::enter_inner_cell` builds it in the cell's own task and returns it. It reads `run_scope().round`, the root's, and `filed_kind(CELL.kind)` before the same def nulls `filed_as`. The inner run binds its own round later, at `runner/entry.py:203` (`scoped(round=0)` inside `run_optimization`), after admission and open.
- **Reader 1, `holds.py::hold_job`** (admission, no nested book yet): `_open_seat` puts the value on `LaunchRequest.spawner`; it rides `LaunchAsk.spawner` and `admit_money` to `hold_job`, which writes `parent=draws_on(spawner.book)` and `resource=spawner.kind`.
- **Reader 2, `open_cycle.py::arm_run_controls`**: the request's `open` lays the value on `session.span.spawner` (`LaunchSpan`, which every fork's `Session` shares). The arm sets `book.enclosing = spawner.book` and `book.root_round`. Its `require_spend_book` call goes. A fork re-arms off the same span (`onto_fork`), so a rebase keeps the link.
- **Reader 3, `spend_book.py::SpendBook.root_filing`**: `RootFiling(kind=self.nested_kind(), round=self.root_round)`. The book lives to the run's end, so FINALIZE's late bills name the root's round. The `current_round()` branch is dead today: `enclosing` is set only where `instrument` is.
- **No persisted record changes.** `Hold.resource` gets the same kind, read at the same point; `nested_kind` still reads it off the hold; `RootFiling` gets the same pair. `HeldBudget` and `Job` are untouched. This answers b5-scope2's link 4: drop that link there.

## 4. Forks for the operator
1. **Should a lone mint plan before it takes its slot, as a head-to-head does?** It would put every refusal before the ack and make link 4 one order, not two. It opens a backend session before the queue, and `claim_machine` for a connector whose cells hold the machine. **Recommendation: no, not in this chain.** The note keeps both orders, so neither chain waits on this.
2. **None other.** Decided here, in operator mode: `Asked` stays; `UploadBasis.connector` stays a name; the answer-terms write moves behind the refusals; `inner/spawn.py`'s two door reads stay; b5-scope2 loses its link 4.
