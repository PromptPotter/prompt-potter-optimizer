# Node standard + the `pipeline.yaml` contract

The optimizer loop (`l1_generate`, `l1_critique`, `l2_context`, `l3_plan`) and every backend pipeline step are nodes — **one `pipeline.yaml` declaration shape, one parser** (`domain/pipeline_parsing.py::parse_pipeline_response`) — so warnings, self-healing and patience counters read a backend and the optimizer alike, and the cache reuses a walk up to the node that changed. A backend serves it from `GET /pipeline` (or a local `{dataset}/dataset.yaml::pipeline`); an optimizer's lives in its manifest folder (`optimizer_manifest.py::optimizer_directory`: a built-in's `promptpotter/assets/optimizers/{name}/`, else the install's own `optimizers/{name}/`), each row naming the `member` it instantiates (§ Optimizer node types). Wiring a new node into self-healing: [`../operations/backend-integration.md`](../operations/backend-integration.md) § Self-healing a node.

## Pipeline declaration format

Shown as JSON, the wire form; authored as YAML.

```json
{
  "name": "Ticket triage",
  "version": "v1.0",
  "connector": "termnorm",
  "nodes": {
    "triage": {
      "type": "llm",
      "node_role": "ranker",
      "config": {"model": "openai/gpt-oss-20b", "temperature": 0.0,
                 "prompt_family": "triage", "prompt_version": 1,
                 "schema_family": "triage", "schema_version": 1},
      "optimizer": {
        "param_keys": ["temperature"],
        "observation_mappings": [{"pipeline_key": "final_ranking", "output_field": "final_ranking"}]
      }
    }
  },
  "pipelines": {"default": ["triage"]},
  "resolved_prompts": {"triage/1": {"fields": ["persona", "task_intent"], "template_variables": []}},
  "resolved_schemas": {"triage/1": {"fields": ["urgency"], "json_schema": {}}}
}
```

`node_role` is `cache`, `candidate_source`, `enricher` or `ranker`.

A node may appear in several `pipelines`. An optimizer manifest's `resolved_schemas` is built at selection from the `response_model` each row's member declares (`optimizer_manifest.py::reply_schema`); a row binding a `schema_family` its member declares no model for is refused there.

## The shape, and what PromptPotter reads of it

**Read the required set, the types and the defaults off `domain/pipeline_schema.py`'s models.** `description`, `runtime`, `short_circuit` and `input_schema` are the backend's self-description for a human reader; a key PP does not use still belongs in the file — "required" means *a connector must publish it*.

What the models cannot state:

- **`type` is a closed vocabulary in three families** (`domain/pipeline_schema.py::NodeKind`). A THINKING node runs a model, so a model, a reasoning rung and a temperature are its own; `llm` answers in one call, `agent` works in a tool loop. A retrieval or plumbing node moves data. A GATEWAY node (`measurement`) runs another PIPELINE and carries no config of its own; its `nested_datasets` names each dataset whose pipeline it runs, the served pipeline's `nests` (`pipeline_responses.py::_nests`), and on any other type it is refused at parse.
- **`connector` is required and never a `PipelineSchema` field**: readers take it off the raw overlay; it picks the connector at init (`authored.py::runnable_definition` raises when absent, `plugin_registry.py::Registry.get` when unregistered, naming the registered set). Whether its connector declares `self_optimization` — the ONE test for an L4 campaign — is `Connector.self_optimization` on the connector the campaign minted with (`Campaign.connector`), served as the hierarchy entry's `self_optimization` tag.
- **`pipelines` must contain `default`.** The other names decide whether a node is drawn (`derive_pipeline_view`): a sequence sharing steps with `default` is an ALTERNATIVE a controller picks at the round boundary; one sharing none is a separate PHASE; **a node named by no pipeline is not in the flow** — why the check-in node is a one-step pipeline. **A run sends to, prices and tunes only the nodes its walks reach** (`PipelineSchema.running_nodes`): a backend runs the steps it is sent and nothing else, so a node it serves for another endpoint stays out of every run. A node the graph fires that no walk lists (an escalation, a fallback) declares its walk in `fired_on: ["default"]`, as L4's inner declaration does for potter's escalations (`optimizer_manifest.py::fired_on`).
- **The CONFIG surface follows the declaration, not the run.** `PipelineSchema.declared_nodes` covers every node under `nodes:`; identity follows only where a point CONFIGURES an off-chain node (`node_configs` → `sp_hash`).
- **`runtime` is orthogonal to `Connector.execution`**: where a node runs inside the backend's topology vs how PromptPotter reaches the backend.
- **`output_schema` is declared at `config.output_schema`**, never node-level, and is locked against the optimizer (`SCHEMA_OWNED_FIELDS`).
- **`response_format` is PromptPotter's axis; a connector must not declare it.** The toggle (`SCHEMA_TOGGLE_PARAM`) is synthesized at parse time onto every node `PipelineNode.tunes_llm` names and resolved at the wire seam: `json` sends `output_schema` + `answer_fields`, `text` sends NEITHER. What a connector owes is the READING — a schema on the wire means structured output, its absence means prose; `json` with no schema is a caller error to raise on.
- **`param_allowed_values` drives three things**: L1's prompt guidance, the JSON-schema enum on structured-output generation, and `ValidationFailure` attachment in `overlay_failures`.
- **`param_schemas` states a key's JSON Schema, of any type** (its one typed arm, `pipeline_schema.py::param_arm`, is the key's type, a word beside it, `unbounded` over a count, admitted too; a schema stating no type, two, or a `$ref`, or one `param_types` contradicts is refused at parse), carried as `ParamFacts.value_schema`: it is the OFFER, the property a proposer's wire carries, and a nested key that states none is never offered. It is not the judge: `overlay_failures` reads no schema, and a value's breach is the backend's own to say, free before a cell, through `Connector.arm_refusals` (filed `type_mismatch`). L4's declaration states each lever so (`InnerCells.pipeline`, from the row's `optimizer.param_keys`).

## Node capabilities

Opt-in; a deterministic node declares none.

- **Exit point** — a node producing candidates writes its `pipeline_key`; its cells are filed under the node-chain prefix that produced them.
- **Stop rules** — a verdict flows by return value (`domain/validators.py`), never an exception. The bench's `application/scoring/classification.py::DegradationCheck` stops a walk `broken` on a deprecated-sample rate or on the first row `classify_result()` marks fatal.
- **Warnings** — per-sample warnings pin to the configuration that produced them and reach the optimizer through `evidence_health` / `diagnostics`, never selecting samples.

LLM nodes additionally:

- **Prompt exposure** — `prompt_info.fields` (`domain/pipeline_schema.py::NodePromptInfo`, required) names the elements every individual has there, in render order, and that order sits inside the archive key; an individual may add others under names of its own, but on a node taking its fields one by one (`field_wise`). `prompt_info.rewrite_field` names the field a whole-prompt rewrite (CAPO, GEPA, LEVI's `rewrites: prompt`) lands in; a node declaring none refuses such a peer before the mint. A connector whose backend serves none declares it in its node template.
- **Shots are part of the target prompt, carried by key and rendered last.** `shots` name demo-pool rows (`DatasetSplit.demo`) by `Sample.key`; `OptSearchPoint.scored_prompts(schema, framing, demo=)` resolves them after the fields. The individual never carries a row's text; the export carries the resolved block. A demo row is never scored and never reaches a panel or the bench set. Editors: `l1_generate`'s `shots` slot (`k_max`, `potter/validators.py::l1_shots_in_demo_pool`); an `algorithm` member without a model call (`optimizers/capo/members.py::FewShot`, `cross_shots`).
- **Optimizer-discoverable parameters** — declared accepted values become search axes, hardcoded on neither side.
- **Self-healing** — a `ValidationFailure` at parse time (`bench/children.py::admission_failures`), a `RuntimeFailure` mid-run (`application/scoring/arm_states.py::conclude`).

## Optimizer node types

An optimizer manifest uses `llm` and `measurement` nodes plus five types no backend declares ([`../architecture.md`](../architecture.md) § Bench and optimizer). Each — and every `llm` node the bench walks — states the `member` it instantiates, a name in the entry-point registry `promptpotter.optimizer_nodes` (`optimizer_manifest.py::row_members`; a row stating none is the bench's own, so `measurement` states none). A row naming its member states no `type`: its member's kind is its type, filled at load (`optimizer_manifest.py::_read_manifest`), and a row stating both is refused at the file's door (`pipeline_manifest.py::AuthoredMemberRow`); a row naming none states the `type` the bench runs. The node's `config` is that member's typed knobs, every field required. **Structure is not config**: every row runs an instance of its member under the row's own name (`optimizer_contract.py::NodeMember.built`), so a manifest names its rows freely and may hold two rows of one member; a member built of data (`optimizers/rewrite.py::DataRewrite`, the library's `rewrite`) is made of the row's `member_data` (`rewrite.py::RewriteData`, every key stated), so a folder of rows alone is an optimizer, and any other member takes no `member_data`. A member addressing another by class (`consults`, `steers`, `NodeContext.row`) needs the roster to hold exactly one row of it. No member sees the bench set, a `Cycle`, a store or a live client: each receives a `NodeContext`, typed against the contract (`optimizer_contract.py::NodeContext`; a read of facts is a frozen record there, a costly fact a call on it, an act a Protocol) and filled by the bench (`application/bench/node_context.py`) — the readings it `sees`, the slices it `reads` / `writes`, the members it `consults`; a roster where any of those is not closed by exactly one member is refused at load, as is an act the member cannot take (`Calls` on a node that asks no model, `Children` on one that proposes none). A child is made through `Children.child` / `Children.edit`, so its lineage names every node that wrote it, and its arm the reply items it was built from. A decision a member checkpoints is a typed `DecisionInputs` it declares, re-derived on resume where it is `decision.py::Replayed`. What an optimizer tells the harness — arms, prompt sources, limits, facts — is a declaration of the member that owns it, defaulted on its role's Protocol (`optimizer_contract.py::NodeMember`, `Proposer`, `Sampler` …); a backbone fact no member answers, or two do, is refused at load.

| Type | Reads | Returns | Binds it |
|---|---|---|---|
| `llm` | its prompt, filled through the dispatch hub | its parsed response — for a proposing node, individuals written through `Children.child` / `Children.edit`, the one writer of every locus | every child is admitted by the bench as it is written (`promptpotter/application/bench/children.py::admission_failures`): the door (`children.py::carried_writes`) refuses a key the node offers no search and a value off its type before laying either; `overlay_failures` judges a laid value on its model (the permitted model set, its stated ranges); then the backend's mandatory placeholders |
| `measurement` | the round's candidates, the sampler's panel, the eliminator's checks | the round's rows | the bench's scoring gateway, walked unchanged; `config` stays empty |
| `sampler` | the search split, the bench's per-sample difficulty, prior rows | the round's panel: ordered sample ids, cut into the blocks an eliminator decides between | draws from the search split alone; deterministic given its inputs and seed |
| `eliminator` | the panel, the candidates, rows as they land | a continue or cut per arm per block, each cut a ledger decision stamped with this node | cuts on evidence about the arm, never on a technical failure — that is the bench's `DegradationCheck`; the `none` member walks every arm to the end |
| `selector` | the round's rows, lineage, the population (`ctx.read(Lineage).population`) | a `Selection` — `selected` (one arm's key or `None` to hold), `leading`, `ranked` (the population carried to the next round, `optimizer_contract.py::Selection.ranked`) | its choice is what the optimizer keeps, never a score the bench serves |
| `algorithm` | individuals, and the demo pool when it edits shots | individuals written through `Children.child` / `Children.edit`, no model call | deterministic given its inputs and seed |
| `controller` | the round's envelope and the optimizer's own state | which of the manifest's other `pipelines:` entries runs at the round boundary | whether the run STOPS is the bench's (`application/run_stop.py::standing_tripped`); a manifest without a controller runs `default` every round |

An `llm` node's role is its position: before the measurement it PROPOSES, after the selector it ADAPTS. An `algorithm` node before the measurement proposes too, as do the nodes of `initial_population`, walked in a round entered with no population: in place of `default` (`initial_population_walks: alone`) or ahead of it (`before_default`). An operator's arms are written through the bench's own seat (`optimizer_contract.py::OPERATOR_SEAT`, `runner/round.py`), bounded by `SelectedOptimizer.shot_cap`. **A switch, never a copy**: recombine members by `extends: <manifest>` + `swap: {<node>: {node: <name>, of: <manifest>}}` (`capo-pobb`). An eliminator's `RoundRace` answers one call, `race_protocol.py::Decider.decide`, on a view of every live walk (the stops it cuts, the calls it sends) at the moments its `trigger` names.

**`default` lists its nodes in round order; the bench places them by role at load** (`optimizer_manifest.py::_round_plan`, the roles `RoundPlan`'s fields in order). A node takes the first role at or past the previous node's that admits its type, so an `eliminator` is listed before the `measurement` it races; exactly one `measurement`, at most one `controller`. One structural rule rejects a manifest in `parse_pipeline_response` itself: **an `eliminator` needs a `sampler` before it in the same pipeline**.

## How the prediction is read

`predicted` is the head of the last `ranker` or `candidate_source` node's output that wrote its `pipeline_key` (`application/scoring/classification.py::terminal_ranking`): the pipeline SHAPE decides the source, never the key name. One with no terminal ranker emits no prediction (every sample `NO_RESULT`), and init warns.

## Strict parsing

`parse_pipeline_response()` is the single ingress for every `pipeline.yaml`: a field is required and supplied, or optional and ignored absent — no silent default; a backend's file and every optimizer manifest round-trip through it identically. Worked examples: `direct.py::CONNECTOR`'s `node_templates`, laid under every definition naming no other connector ([`promptpotter/assets/datasets/CLAUDE.md`](../../promptpotter/assets/datasets/CLAUDE.md) § A dataset file is a partial), and [`justlogic/family.yaml`](../../promptpotter/assets/datasets/justlogic/family.yaml), one family's delta.
