# application/ — orchestration layer

## Layer rule

**The import ladder orders the flat packages: a module imports only ranks to its left.** The table is `scripts/gatehouse/layering.py::_LADDER` (file by file; a module it does not place fails `layering`), and each import against it is a `ladder_edges` row in `scripts/complexity_ledger.py` that no change may raise (`--edges` lists them by knot):

```
shared < domain < config < infrastructure/ (store) < llm/ < projections/, backend.py < data_root.py < connectors/
  < G   grading: scoring/{formula,judges}/, scoring/{classification,evaluators,paired,race_protocol,row_diagnostics,round_analysis}.py,
        intelligence/{rasch,adaptive_queue_mechanism}.py
  < A0  optimizer_contract.py
  < A1  pipeline_resolve.py, optimizer_manifest.py, config_map.py, free_tier.py, the datasets/ readers
  < A2  jobs/, run_stop.py, run_phase_control.py, account.py
  < A3  session.py
  < A4  scoring/, intelligence/, mask/
  < A5  bench/
  < A6  initialization/, origin.py, preflight.py
  < A7  runner/
  < A8  doors (commands/, embedded_run.py, worker.py, inner/, maintenance/, the members)
        and what sits outside the backbone (views/, evidence/, served shapes, dataset editors)
  < presentation/
```

The seven pieces cut across the ladder (`scripts/gatehouse/layering.py::_PIECES`, [`decisions.md`](../../docs/decisions.md) § 0013): a new module joins its piece's row or fails `layering`, and an import against the piece order is a `piece_edges` row that only falls.

A member (`optimizers/**`, the example plugin) imports only `shared`, `domain`, `config`'s types, grading, the contract, the toolkit (`optimizers/`' top-level modules, `variation/`) and its own package (`scripts/gatehouse/layering.py::_MEMBER_FENCE`); a setting reaches it through the face.

- **`intelligence/` imports neither `bench/` nor an optimizer**; both import it at module level. A back-import moved into a function hides the cycle, it does not fix it. Nothing outside `optimizers/` imports an optimizer package (`scripts/gatehouse/layering.py::_IMPORTS_OPTIMIZER`).
- **Init writes `Launch` and `Session`, frozen, and nothing writes either after; a session's scorer derives from its resolution (`Session.scoring`).** A `Session` is a launch bound to one cycle, always (`session.py::Launch.bound`); a fork is a new one. A run's handles (its clock, control, spawner, flight gauge) ride its `RunScope`, the cycle it entered its `open_cycle.py::EnteredCycle`, its budget and its job its cycle's (`Session.run_budget`, `Session.run_grant`). <!-- probe: git grep -cE "LaunchSpan" -- promptpotter/*.py == 0 --> State that survives `new` / `resume` rides the ledger.

## Registries complete at import

**A registry whose members import back up the stack completes in `maintenance/landing.py::complete_registries`, as that module imports**, so every process, landing first, reads complete registries; nothing declares a way around it. A layer below registers a member of the application's here, by its module (`plugin_registry.py::Registry.complete`), never by name. A ledger reader no run imports joins `LedgerIndex`'s roster there, and the roster is checked at every entry.

## Conventions

- **A check-in's config is `pipeline_resolve.py::Resolution`'s `config`, an optimizer resolves through `optimizer_manifest.py::select_optimizer`**: never derive beside them.
- Optimizer LLM calls go through `bench/llm_call.py::llm_call`, never `chat()`. <!-- probe: git grep -cE "\.chat\(" -- promptpotter/application/optimizers/*.py == 0 --> A stop rule's verdict flows by return value (`WalkOutcome.stop_signal`), never an exception.
- **An await that can outlast `RUN_FRESH_S` and writes nothing heartbeats** (`infrastructure/heartbeat.py`), or it is served `wedged`.
- **A run's ambient state is ONE frozen `infrastructure/run_scope.py::RunScope`**, bound once; a verb scoring outside a run takes it through `scoring_scope.py::arm_diagnostic_scoring`, and a move inside a run goes through `rescope`, and a task's own through `scope_context`, never a second ContextVar. <!-- probe: git grep -cE "ContextVar\(" -- promptpotter/*.py == 1 -->
- **A served read is a `ReadKind` row plus its `read_params.py::ReadParams` model, which holds every per-read fact** (route, method, HTTP framing and input stamp, terminal renderer, the bot's relay) but its wire fields, the `domain/read_inputs.py` model it extends, from which its terminal verb, the row's in `presentation/cli/main.py::READ_VERBS`, derives its flags (the lazy `--help` imports no application model); `api/routers/reads.py` mounts it, so no route is written, and no surface keeps a per-read table. Address it by the id of the entity it is a fact ABOUT, resolve it here, never in the router, serve the provenance a client would otherwise diff, and give it its row in [`webapp/lib/CLAUDE.md`](../../webapp/lib/CLAUDE.md) § Display-data sources.
- **`commands/dispatcher.py` is the sole filer of a `CommandRecord`** <!-- probe: git grep -cE "CommandRecord\(" -- promptpotter/application/*.py == 1 --> **and imports no handler** <!-- probe: git grep -cE "^from promptpotter\.application\.commands\." -- promptpotter/application/commands/dispatcher.py == 0 -->: a `CommandKind` row names its `module:handler`, imported at dispatch.
- **Every ingress edits an origin through an `EditDraftPatch`, applied in `datasets/draft_patch.py`**, never in `api/routers/`. A projection reading the draft's connector or criterion lives in `datasets/draft_campaign.py`, never in `jobs/launcher/` (an import cycle through `pipeline_resolve`). A draft is kept only once its response is built.
- **A schemaless pipeline (no `connector`, no nodes) is a typed 422**, never a 500, which reads as `transient` and the webapp retries.

## The bench

- **An optimizer's state rides `Cycle` as typed `slices` (across rounds) and `outputs` (one round), reached through what a member declares on `NodeContext`**; a member's step never gets the `Cycle`.
- **`checkin` is the bench's one llm node: two modes (decomposition, origin resolution), one output schema.** <!-- probe: git grep -cE "class \w*Checkin\w*Output\(" -- promptpotter/*.py <= 1 --> Resolution bills the draft's cycle ledger, decomposition the run's.

## L4's machinery (`inner/`)

L4's law is `domain/l4/`; this package runs it, and the `promptpotter` connector's `in_process_run` delegates to `spawn.py::run_inner_cycle`.
- **The spawn is the session's, never the run scope's**: `session.py::inner_spawn_of`, laid on its client's workload for its scope's block (`scoring_scope.py::session_scope`), so the bench and init reach an inner run only through the connector (`Connector.cell_hop`, `Connector.cell_transcript`).
- **The inner campaign runs in its own `asyncio.Task`**, so the child's context copy carries the outer's pause inward. **The outer L1's mutations are laid into the cell's `optimization.nodes` at spawn**, reaching the inner optimizer only; a mutation no render can apply is banked as the cell's fault (`CellUnscoreableError`), never dropped.
- **Inner trees are a FLAT per-cycle registry** (`<home>/.inner/<campaign>~<cycle>/<tenant>/`, named by the owner's whole path, `store/layout.py::inner_tree_dir`), never nested, so the recursion stays re-entrant and a path stays short, and reached only down one walk, `stores.py::inner_tree`. The tree's owner is the last of `inside`, the asker the last of `enclosing`; a fork moves only the asker.

## Run admission (`jobs/`)

- **Every job is asked at `jobs/launcher/admission.py::request_jobs`** (a launch, the one ask that may queue; a head-to-head's arms, all or none; a scoring pass; an inner or embedded run; a paid call), from `commands/launching.py`, and **its slot is its holder's value** (`domain/job.py::Slot`): a person's launch and a pass take the `machine`'s, an L4 inner run its `spawner`'s (never queued, never `machine_busy`), an embedded run its `host`'s, a paid call none; only `machine` counts in a quota, a meter or `occupied`, and `machine-status` lists every job in flight with its slot. <!-- probe: git grep -cE "promptpotter\.application\.commands" -- promptpotter/application/jobs/*.py == 0 --> A path reserving its own slot is the bug: the machine cannot report occupancy it was not told about. **Admission's money is the hold tree's** (`admission.py::admit_job`, which the door runs for each job asked with its `money_admit.py::LaunchAsk` (an arm, a pass) and a launch's stand runs once its slot is its own, reading the account's money once, `_account_read`, which never opens the account: only a launch's slot door does; `domain/money_admit.py::admit` decides on that read, its job hold `job_hold`'s, filed in one write with its claim and reshare); the door answers each job as its `Opening`, the job's exit by its id alone and its one closer (its hold, then its END; its grant, mode and clock are its job's lines; whether its raise stamps a cycle is `JobRegistry.release`'s, off them), the ask's all withdrawn together and each job as asked (`admission.py::Asked`); its wallet, set-limits and every Start's preflight (`money_admit.py::launch_refusal` on the account's wallet and tier) sit beside it, a pure rule called direct, never through a forwarder.
- **An entry point hands DATA, never a callable**: a `LaunchRequest` (the cycle it asks, a fork or a mint), `Inline` where a person watches; its dispatch admits, stands and mints, closes what its mint opened, and answers its jobs (`stages.py::Launched`, each a `LaunchedJob`). A run's `RunMode` is its job's command's (`runner/entry.py::job_run_mode`), its clock its job's START line.
- **A paid verb outside a run is admitted inside the application function**, a thin door onto `request_jobs`: a scoring pass through `paid_pass` (a slot, refused `machine_busy`, never queued), one LLM call through `jobs/launcher/admission.py::paid_call` (a slotless job, so its hold closes with it or its dead producer); both refuse a taken cycle.
- **Every job's own process is one worker started with its job id alone** (`application/worker.py::work`, spawned by `jobs/launcher/held.py::spawn_job` and `JobRegistry.promote`), and whoever runs a held job (that worker, a terminal, a host, the offline world) opens its cycle off its lines through one opener (`initialization/stages.py::job_cycle`, so an inline mint reads its backend's pipeline and bank again at its run, as a detached one does) and runs it through one entry by its id (`runner/entry.py::run_job`); an L4 seat opens its own session, its layers its spawn context's, and enters the same entry: the job's asked line names its command (`domain/job.py::LaunchCommand`: its id, who asked, `shared/identity.py::Asker`, and by which door, no credential and no rights), its ADMIT or LAND line what its admission granted (`Job.granted`), and the roots are the install's. **A queued launch waits on disk, never in its asker**: its ask is filed beside its job once its command is acked, and whatever frees a slot (a release, the sweep) promotes the queue's head into its own process, which acts the command again on the claimed job, past the money admission, as its asker's account stands then (`identity/accounts.py::identity_of_asker`: a token revoked since refuses it there, a right cut since at the rung, asked again; one granted since applies; one asked through the API with no sign-in refuses while auth is on); the sweep withdraws one queued past `QUEUE_MAX_WAIT_S`.
- **A launch moves only by a `domain/job.py::LAUNCH_MOVES` row, through `JobRegistry.move`** (asked → admitted → held → running → ended), at every door: no other code writes a job's stage, admission, hop or release. **How a launch ended is never its job's**: its cycle's stop, or the refusal its release files on its ended line (`records/box.py::JobEnded`, read by `JobRegistry.refusal`), read by `command_reading.py::_on_cycle` and, as its cycle's last claim, `RunState.refused_with`; every ending its run does not declare is filed there.
- **A job is the fold of its lines in the box log** (`holders.py::BoxLog`, at `config/paths.py::BOX_LOG_FILE`, folded by `records/box.py::BoxFold`), **appended by `JobRegistry` alone, under the admission gate** <!-- probe: git grep -cE "BoxLog\(" -- promptpotter/*.py == 3 -->: each move, a queued ask, an adoption, the landing and each periodic step's last pass is one line, and no job's history is cut: a cold read resumes from its checkpoint (`read_model.py::line_view`), a cache. A line the fold cannot take is refused at append (`BoxLog.append`, by `records/box.py::told_line`); one on disk all the same (written past it) is named by `machine-status` and holds a slot while the producer it names holds (`Box.held_faults`), never dropped. A dead producer's job is released by the sweep (`reaper.py::sweep`), never a read, and **holds nothing from its death on**: a slot, a claim and money (`ChargeBook.money`) are each read through `holders.py::in_flight`, the one death rule, and no process adopts a job read dead. The gate is held for a count and a write, never a scan; only a launch's ask (`launching=True`) refuses `admission_gate_stuck`, and work already admitted waits.

## Backend overlay

- This layer merges the overlay, never authors one ([`promptpotter/assets/datasets/CLAUDE.md`](../assets/datasets/CLAUDE.md) § Sole route).
- **The backend's pipeline is read live through `pipeline_resolve.py::served_pipeline` and stored on no draft** <!-- probe: git grep -cE "fetch_pipeline\(" -- promptpotter/*.py == 2 -->; an unreachable backend raises `BackendUnreachableError` (a 503), never a stand-in schema.
- **Pipeline params are ONE fold, `pipeline_resolve.py::ParamLayers`**, in `ParamLayer`'s order; each subject picks its layers by the data it lays. A point's params hold only what it sends, so its id is that; a cell's identity (`identity_layer`, `Session.cell_identity`) is laid only into its archive key, `PipelineParams.keyed_by`. Every layered document folds through `layer_fold.py::fold_layers`, by its schema's rule per key. <!-- probe: git grep -cE "def (merge_config_layers|apply_node_overlay|lay_node_config|apply_config_overrides)\b" -- promptpotter/*.py == 0 -->
