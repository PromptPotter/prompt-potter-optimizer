# Stable API surface — what forks can rely on

> **Stable API v1**

What downstream forks build on. Anything not listed is **internal** — free to rename or delete in any PR. Breaking changes here bump the major; pre-release the version is informational only.

## 1. Connector protocol

The frozen dataclass `promptpotter/connectors/protocol.py::Connector`: **the dataclass is the roster and its field docstrings are the contract.** Five fields are required (`name`, `wire_adapter`, `cell_envelope_s`, and the money each cell draws: `sent_spend_bound`, `cells_priced`), so core infers no price, and who pays a cell is `infrastructure/llm/wallet.py::cells_paid_by`'s (the box, unless it keys its own sends: `holds_own_sends`); every other one defaults, and `connectors/__init__.py::_validate` raises on a combination that cannot run. Four declarations whose omission yields WRONG NUMBERS rather than a missing feature: `required_observation_keys`, `identity_config` (what every cell is measured WITH when the wire payload does not say), `sent_spend_bound` (an unbounded cell cannot run under a ceiling) and the answer shape — owned by [`connectors/CLAUDE.md`](../../promptpotter/connectors/CLAUDE.md). `SessionProtocol` is `promptpotter/domain/connector.py`'s. `in_process_run` is handed the measured `Sample`, an `InProcessWorkload` carrying `experiment` (parsed to the connector's `experiment_model`) and `program` (§5b), and the pairs core priced the cell's nodes as; per-run state rides that workload ([`connectors/CLAUDE.md`](../../promptpotter/connectors/CLAUDE.md) § Execution mode).

**Registering one from your own package — no fork.** `promptpotter.connectors` is a published entry-point group:

```toml
[project.entry-points."promptpotter.connectors"]
anything = "my_package.connector:CONNECTOR"
```

The object must be a `Connector`; **its `name` field is the registry key**, so a package cannot claim a key its connector does not declare. Reference impls: [`connectors/termnorm.py`](../../promptpotter/connectors/termnorm.py), [`application/inner/spawn.py`](../../promptpotter/application/inner/spawn.py). A plugin is trusted code, not sandboxed ([`connectors/CLAUDE.md`](../../promptpotter/connectors/CLAUDE.md) § A connector is trusted code, not sandboxed); v1 promises entry points never become one. A package on a `promptpotter.*` group no registry reads stops the start by name (`plugin_registry.py::refuse_unread_groups`). Built-ins are not entry points. Beyond `protocol.py`: wire adapters MUST be pure `(sample, PipelineParams) → dict` over the typed carrier (`promptpotter/domain/pipeline_params.py::PipelineParams`), the `identity_config` layer removed before the call · `extract_experiment` MUST return the panel's rows in panel order.

---

## 2. Scoring formula DSL

Configured per dataset via `{dataset}/dataset.yaml::campaign.evaluator`, one map of named parts, and the knob `campaign.graded_parts` naming which part plays each role:

```yaml
evaluator:
  fitness: "label_match(predicted, ground_truth)"     # was this cell RIGHT
  objective: "clamp(fitness * 5 / max(5, latency))"   # what it was WORTH (full up to 5 s) — θ is fit on this
  hit: "fitness >= 1"
graded_parts: {fitness: fitness, composite: objective, hit: hit}
```

**The evaluator id is derived, never declared** — `evaluator.py::evaluator_id` over each part's closure id (`evaluator.py::closure_id`: its closure's texts, each called function's revision, each binding's source, its bound values) and the knob; a run stamps the one it graded under at its `cycle_final` record's `final.evaluator_id`.

Addressable namespace (`application/scoring/formula/compiler.py`): **functions** — `matchers.py::FUNCTIONS`, one table every formula calls by name: arithmetic and `math` (`functions.py::ARITHMETIC`) and the rows reading an answer · **bindings** — every name a graded cell binds, one row each with its source: the core's `domain/cell_bindings.py::CELL_BINDINGS` (served as is), the connector's own `Connector.cell_bindings`, read off the row's `PipelineData.cell_report`, the pipeline's observation keys, one table per campaign (`compiler.py::campaign_bindings`), a name declared twice refused; a row the webapp's sliders may weigh states the factor its weight is written in (`CellBinding.factor`) · **answer contracts** — the rows of that table stating a `Function.contract` (`functions.py::AnswerContract`): the LABEL arm that reads answer prose and decides HIT/MISS. Names are stable, implementations may change — read the registry: a matcher whose `call` or `answer` would read some gold and reply otherwise raises its `Function.revision`, which moves the id of every grader calling it, so a reading filed under the old one is re-read, never carried. Calls outside it are rejected at compile time, and so is every construct past the grammar (`compiler.py::validate_ast`): a string or a list of constants sits only as a call's argument, and one generator (one plain `for`, its run capped at `functions.py::SERIES_CAP` items) only as the sole argument of a row stating `Function.series`; a value a JSON reply lacks (`field`) is `functions.py::ABSENT`, which makes the cell unscorable wherever it is read as a number. A third party ships one with no edit here through the `promptpotter.functions` entry-point group: the object is a `functions.py::Function`, whose fields are its whole contract (for a matcher, the gold it grades and how a row's gold is told to be one: `AnswerContract.grades` admits only a gold its `call` can tell from another answer, and a bank holding one it does not admit is refused `gold_outside_contract` where a run is bound and where the dataset is listed, `matchers.py::refuse_gold_outside_contract`, the reply form it asks, whether it reads a closed label set, its field verdicts, the grader it ports with each departure), and every reader asks it: an upload's check-in drafts the first member whose gold fits its bank (`matchers.py::fitting_texts`), over object golds the share of their fields and the verdict on each, and says why in its recap, and a bank's closed labels are enumerated under a label reader's form alone (`AnswerContract.equates`).

One stable signal every measurement carries: **`fitness`** — continuous, `[0,1]`, written only by `Evaluator.grade`; a surface needing the discrete word reads the `hit` role's part (`domain/scoring.py::CellSheet.hit`).

---

## 3. Dataset config schema

The layout (`dataset.yaml` with `source:` / `pipeline:` / `campaign:` / `panel:`, `task.md`, `origin.yaml`, `README.md`) is owned by [`promptpotter/assets/datasets/CLAUDE.md`](../../promptpotter/assets/datasets/CLAUDE.md). What v1 promises:

- **`pipeline`** is the wire shape of [`node-standard.md`](node-standard.md) plus an operator overlay; `available_models` is the dataset's model MENU and the fallback bound on `model` for a node declaring no `optimizer.param_allowed_values.model` — that per-node list is the PERMITTED set.
- **`campaign`** is `domain/campaign_config.py::CampaignConfig` (`extra="forbid"`). Its `optimization` knobs are `Annotated[T, Knob(*estimands)]` fields — the bench's on `OptimizationConfig`, an optimizer's on its member's knob model — walked by `application/config_map.py`, which refuses at import a leaf carrying no `Knob`; read defaults off the fields and the manifest. <!-- probe: git grep -cE "def __init__\(self, \*estimands: Estimand\) -> None" -- promptpotter/domain/campaign_config.py == 1 --> <!-- probe: git grep -cE "carries no Knob\(\.\.\.\)" -- promptpotter/application/config_map.py == 1 --> An optimizer node's provider / model / temperature / `reasoning_effort` / `max_tokens` and each field of its prompt move through `optimization.nodes.{node}.config`.
- **A grader is text or a function**: an LLM grader is two `evaluator` parts, a rubric and the `score_of(model(…))` part that sends it ([`datasets.md`](../operations/datasets.md) § A grader is two parts), its model inherited from nothing; a plugin ships either that text or a function row (`promptpotter.functions`, §2).
- **`origin.yaml`** fields must be ones the node declares (`application/datasets/prompts.py::declared_origin_prompts`); **`task.md`** front matter is the committed framing (`promptpotter/application/datasets/authored.py::committed_task_context`).

---

## 4. DispatchHub injection keys

The contract is the mechanism, not the slot list: `dispatch/facade.py::injection_table()`, per-slot detail in [`dispatch-hub.md`](../concepts/dispatch-hub.md) § Reference.

## 4b. Roots — where the package reads and writes

Four roots, owned by `promptpotter/config/paths.py`; the resolution rules are stable, the constants internal.

| Root | Resolves to | Contents |
|---|---|---|
| **Install content** | `promptpotter/assets/` inside the package | optimizer manifests + the check-in's `resolved_schemas.json` + `sets/{name}.yaml`, the exported dashboard; ships in the wheel |
| **User data** | `$PROMPTPOTTER_HOME` → the checkout's `.promptpotter/` from a source tree → the OS app-data dir | campaigns, sessions, measurements, jobs, identity |
| **Configuration** | `$PROMPTPOTTER_ENV_FILE` → the checkout's `.env` from a source tree → the user-data root's `.env` | keys and postures (`PROMPTPOTTER_AUTH`); a process variable outranks the file |
| **Templates** | `promptpotter/assets/datasets/` (`config/paths.py::install_datasets_root`) | read-only dataset definitions; anything DERIVED lands in the user-data root ([`infrastructure/store/CLAUDE.md`](../../promptpotter/infrastructure/store/CLAUDE.md) § Dataset content has three tiers); a checkout's `research/datasets/` (`config/paths.py::research_datasets_root`; a wheel has none) resolves after both and is never listed; a name reads from the first tier holding it |

`PROMPTPOTTER_ENV_FILE` is read once at import, `PROMPTPOTTER_HOME` once at a process's entry (`infrastructure/store/root.py::Root.from_env`). `$PROMPTPOTTER_HOME/optimizers/{name}/pipeline.yaml` and `$PROMPTPOTTER_HOME/checkin/pipeline.yaml` are stable: present, one replaces the packaged manifest of that name, or is an optimizer of its own where none ships (`application/optimizer_manifest.py::optimizer_directory`); a node's reply schema is its member's `response_model`, never a file. `$PROMPTPOTTER_HOME/block_packs/{name}/pack.json` is stable (`infrastructure/store/root.py::Root.block_packs`): a pack the `block_pool` node's `packs` knob may name, shaped `domain/prompt_block.py::BlockPack`, read-only to every account; an account's own sit at `projects/{tenant_id}/block_packs/{name}/pack.json` (`config/prompt_blocks.py::PackShelf`), and one name held by both is refused. `scripts/build_release.py` is the supported way to build a wheel — a bare `uv build` serves no dashboard. Nothing resolves to `site-packages/`.

## 5. CLI flags — `new` and `resume`

The loop-mint verbs. The flag set is `presentation/cli/main.py::VERBS` and what each does to the tree is [`../operations/persistence-and-state.md`](../operations/persistence-and-state.md)'s; v1 promises the two verbs and their declared flags keep their meanings. Not readable off `--help`: every `new` mints a fresh `campaign_id`, but two `new` calls on an unchanged declaration SHARE their content-addressed root `cycle_id` and its origin score, then diverge from round 1 (`initialization/mint.py::root_cycle_id_of`); a launch flag SETS an axis of the cycle's budget over what the dataset declares and stays on the standing budget for later resumes (`set-limits` moves it mid-flight). Maintenance and diagnostic verbs are not part of v1.

## 5b. Embedded launch entry (Python)

Every name `application/embedded_run.py`'s `__all__` exports (`run_roots` starts a comparison's roots in one act) — signatures there; every other verb (arms, `pause`, `cancel`, a bench grade, a compaction) is a command the host files as every door does: `(await host_dispatcher(stores)).dispatch(CommandCall(payload, door=Door.HOST))`, or `.answer(handler, call)` to read its typed result; every call names its door, and the host's refuses a kind whose `Press.host` is false. Every name lands the data root off the loop and sweeps what a dead producer left first (`enter`, a coroutine like the run: a sync host calls it through `asyncio.run`), so a host's own definition rides `run_campaign` as `embedded_run.py`'s `DefinitionDocuments`, written past that one `enter`. What a host cannot read off a signature:

- **One call opens its own session**: on a dataset name it mints through the same `initialization/mint.py::mint` prologue `new` and the web mint run, so the cycle is resumable, forkable and diagnosable by the §5 verbs; on a `CycleHop` it resumes that cycle. The session it answers is bound to the cycle the run ended on, a fork included.
- **`config` is what a MINT changes of the dataset's own** (`domain/campaign_config.py::ConfigPatch`, one patch by `CampaignConfig`'s own paths, a `null` the clear, refused by its path where it would change nothing that runs), refused on a resume. A dataset file, `--config`, a root's `config.` paths and a fork's start take the same shape; which paths each sets is `campaign_config.py::MAY_SET`.
- **A run measures its bank and nothing else**; `rows` hands the host's samples in as it on a mint. `program` rides the backend client as `InProcessWorkload.program` (§1).
- **`budget`** is `domain/spend.py::Budget`, admitted through the one admission every launch takes; `mode` is `domain/run_mode.py::RunMode`.
- **`origin_gate` defaults to `strict`**: `run_campaign` ends `origin_gate` on an unhealthy round 0, before the bench spends; resumed still unhealthy, it passes. Under `arm_gate` `review` / `author` every round blocks until a `submit-arms` command answers; one arm that cannot run refuses the whole answer (`payload_invalid`), and the round still holds.
- The readout lands in the cycle's `readout.log` whatever the host passes; `readout_sink=print` shows it as written.

Nothing on this path imports a server: `pip install promptpotter` is the engine, `[api]` adds the API and the dashboard. `ConfigLayers(dataset.campaign_layers, {…}).config(root)` (`application/datasets/authored.py`) shapes a dataset's `campaign` for one launch: a sparse edit merged before validation, so an unknown knob raises — the merge every door's patch gets.

## 5c. The export artifact

`cycles/{id}/export.json` answers *what the run found, and how good it is*, for a reader that never opens the campaign tree; written by `bench/export.py::ExportProjection` as the run drains, off the ledger whose `cycle_final` record banks the result.

```python
from promptpotter.domain.export import parse_prompt_export
export = parse_prompt_export(Path("…/export.json").read_text())
fields = export.prompts["solve"]      # per prompt node, its fields by name, as scored
prompt = export.render("solve")       # that node's prompt as scored: those fields, then its shots
export.measurement.own.composite      # under export.measurement.formula, never a bare number
```

Four rules hold it (`domain/export.py` argues them): **fields by name** · **provenance inside the file** — the fitness under its named formula as the winner's `own` level with its n, the paired lift + CI over the adopted, the last crowned candidate (`vs_reference`) and the origin (`measurement.vs_origin`: read where `origin_panel_cells` is above 0 or the winner's own rounds held every row the origin answered, otherwise carrying the `state` that says why not), the held-out lift as `bench.vs_origin`, the default answer to "better than the origin?", θ, the rows' hash, the optimizer manifest · **an `artifact_version` a reader refuses on** · **JSON and scalars, never pickle**. `tuned_params` carries the winner's node config minus each rendered prompt. `lineage` is one entity per candidate — the origin whole, every other only its `changes` over its parent — joined by PROV-O's `wasDerivedFrom` / `wasGeneratedBy`, JSON-LD through its `@context`. Write it with `export.to_json()`; the `export` verb and route serve it, and its `package` tier wraps it as an Agent Skill. The node config names the model the winner was won on, and a reader treats it as binding: a model swap is a new run ([`../research/external-constraints.md`](../research/external-constraints.md) § Direction — where optimization pays, and where it does not). Absent when no round ever closed.

## 6. Ledger event types

Typed records on the per-cycle ledger (`.runtime/cycle_events.jsonl`; the workspace-scoped `.workspace/events.jsonl` carries workspace lifecycle, not cycle records). The record family is `domain/records/__init__.py::RECORDS` (walked at the import of `domain/record_kinds.py`), every `CycleRecord` subclass a module under `domain/records/` declares; each record's fields are its model.

Forks within a family share one event stream through `read_model.py::fork_chain` (a line read over `CHAIN`): the forked cycle's FILE holds only its own appends, the chain spans the parent's records up to `offset` in front of them (a `LedgerSpan` each), and the parent carries a `DecisionRecord` of kind `FORK_CUT`; the cut address is `index.json::forked_at_offset`. A cut is `(cycle, offset)` (`read_model.py::Moment`): `offset` is the 0-based line in that cycle's OWN ledger — the one space `ProjectionEnvelope.sequence`, `StepFacts.offset` and every artifact's `at_offset` share — and the inherited prefix rides its `LedgerSpan`'s `until`, outside it. A cut names a `CycleHop`, not a `CyclePath` (the WIRE address). Every artifact stamps the cut it is of, so the ledger is the truth and each file a cache: `?at=<offset>` on the dashboard route re-folds any past moment (`read_model.py::Moment`). Address a record as `(path, offset)`, never by an integer alone. Projections are fed by their ledger's `LedgerIndex` via `read_model.py::Projection.feed` and write no campaign artifact beyond their declared allowlist.

### The event stream

`GET /api/v1/feed?address={cycle}` (`text/event-stream`) is a reader's one stream: the lines of the cycle it names, tailed off that ledger, among what moved in the account's stores. A frame's shape is in `/docs`: a cycle's line (`application/cycle_reads.py::StampedEnvelope`, told by its `kind`) or a move (`::StampedFeedFrame`, told by its `subject`); `domain/projection_envelope.py::ProjectionKind` is derived from `RECORDS` plus the synthesized `stream_snapshot`. Code path: `infrastructure/projections/event_stream.py::CycleLedgerTail` → `application/cycle_reads.py::feed_frames` → `routers/reads.py::_framed`. Following another cycle is another request. An address with no cycle yet answers no line until its first write, then its snapshot. The contract of a cycle's lines, permanent ([`decisions.md`](../decisions.md) § 0001):

1. **Snapshot first**: a `stream_snapshot` whose `payload` is the cycle's served dashboard (`"warming_up": true` before a launch declared what the cycle runs with) and whose `sequence` is the head it read, the offset of the last line it stands on (one less than it once was; null where the ledger holds no line).
2. **Live tail**: every later record as one bodiless envelope (`payload` null; its step is the step window's), `sequence` = its ledger offset, dense and in append order; a jump from N to N+2 is a gap, and the recovery is a reopen without a cursor, a fresh snapshot (reopened at `since=N` the tail answers N+2 again). Density is why `kind` must cover every `record_type`: an unmapped kind reads as a gap and drives a reconnect.
3. **Heartbeat**: an SSE comment every 15 s; clients key on its arrival, never its text. A finished cycle serves its snapshot, then idles on heartbeats.
4. **Resume** — `?since=<sequence>`, never `Last-Event-ID` (a browser sends it only on its own retry of one `EventSource`). A cursor answers only the lines past it, no snapshot: a ledger is append-only and no landing rewrites one. The moves resume beside it on `?stood=<process>:<n>`, the last move's `version`. History before the tail is the step window, `GET /hierarchy/{cycle}/@`, one merged chronology across a cycle, its forks and inner runs; a live frame's `sequence` IS a step's `facts.offset`.

Every cycle frame carries `activity` whole — `status`, `notices`, and `decision` with each answer as the command to send — folded by the tail from the ledger (`domain/cycle_state.py::CycleState.chat`, keeping each `domain/narration.py::Narration` row while its `Lifetime` lives), never by a client, so a client keeping only the newest frame's `activity` is current. A client assumes no mutation succeeded before its door answered it; a loop command's take shows in the run state it moves. The webapp's implementation is `webapp/lib/live-stream.ts`. A new kind: `ProjectionKind`, the record on `CycleRecord`, then its arm in `NarratedRecord` and its row in `Narration._line` — a skipped step raises at import, and `gate.py --only ts-types` refuses stale browser types. Any process sharing the filesystem streams any run.

## 7. Per-cycle artifact paths

What each file holds is [`../operations/persistence-and-state.md`](../operations/persistence-and-state.md) § File reference. v1 promises only: inside `campaigns/{campaign_id}/cycles/{cycle_id}/`, **`rounds/round_NNNN.json` + `index.json` + `readout.log`**, and `export.json` (§5c). Everything under `.runtime/` may change shape between minor versions — §6 promises the record family, not the file layout. Sibling cycles (forks) live flat under `cycles/`, each with its own `dashboard.json`, seeded from the parent at the cut.

## 7b. A program's door: an API token

A program reaches the campaign surface as an account, on a token that account minted in the webapp's API keys tab: `pp_` and 32 random bytes, shown once, kept as its SHA-256 (`infrastructure/identity/tokens.py`). It reads what its account reads but its tokens, and commands only within the scopes it was minted with (`application/account.py::mint_token`); it never mints, lists or revokes a token, nor sets the account's keys, and a host account's token is refused. Every request names it the same way:

```bash
H='Authorization: Bearer pp_…'                       # one credential: never beside the session cookie
curl -sH "$H" -H 'Idempotency-Key: k1' -H 'Content-Type: application/json' \
  -d '{"dataset_name":"email-tagging"}' $BOX/api/v1/commands/mint-campaign   # submit: 202 + command_id
curl -sH "$H" $BOX/api/v1/commands/$COMMAND_ID       # poll: the command's status, then its answer
curl -sH "$H" "$BOX/api/v1/cycles/$CAMPAIGN::$CYCLE/export?tier=deploy"   # fetch export.json, once a round closed
```

The same token opens an MCP session at `$BOX/mcp/` (Streamable HTTP), serving the host registry the `mcp` verb serves over stdio ([`../operations/access-model.md`](../operations/access-model.md) § The perimeter). A client that declares the `io.modelcontextprotocol/ui` extension is offered, once the page is built, `ui://promptpotter/run` with `show-run`, which draws a run's views in it, and `read`, the page's own: a read's address, and the validator held, answered by its body and validator (a null body is "unchanged"). Neither is offered to any other client.

A malformed, unknown or revoked token is a 401 naming its next act (`code` `token_malformed`, `token_unknown`, `token_revoked`); a revoke also ends the token's open streams within seconds (`cycle_reads.py::feed_frames`). The token draws its account's rate buckets as a session does.

## 8. What is NOT stable

- **Internal module structure, private names, and runtime dataclass shapes** beyond §1–§7; package `__init__` files re-export nothing — this document is the public surface. In-memory caches. Prompt templates at `promptpotter/assets/optimizers/potter/pipeline.yaml::resolved_prompts` — data, tunable on any release. The optimizer node types (`application/optimizer_contract.py`) and the `NodeContext` a member is handed. Test helpers and the `webapp/` layout.
- **The REST API** (`/docs`) beyond §6's stream and §7b's door: identity is a browser session cookie (`promptpotter_session`) or §7b's bearer, one resolver for both (`presentation/api/middleware/oidc.py`); a route's payload may move between minor versions.
