# b5-node: a node's laid config is one type, and the browser reads the served row (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `935d07f6f` (main + batch 5's scope, refusal, dataset and round0). b6-definition,
b6-seat and b5-refusal2 run beside you; the regions you share are named under **Shared**.

**Design.** `briefs/node-design.md` is this chain's design note (read-only, at an older tip: re-find each line by
its def). Its § 8 forks are decided:
- **Fork A:** `provider`/`model` are `str | None` on the one type. The bench narrows them once, where `ChatRequest`
  is built (`bench/llm_call.py`), and selection's refusal lives in `pipeline_manifest.py::laid_config`.
- **Fork B:** link 1 drops the layer stamp on optimizer rows. No surface reads it.

Paths are under `promptpotter/` unless they start with `webapp/`.

**Why.** `domain/pipeline_params.py::NodeCall` is already a node's config as laid. Beside it sit:
- a second class, `domain/search_point.py::NodeConfig`, re-typing the same keys;
- a second stamp type (`KnobLayer` inside `ParamSource`);
- two import cycles (`pipeline_params` ↔ `pipeline_schema`, `search_point` ↔ `pipeline_schema`);
- optional `values`/`sources` on `node_config_schema` that act as fallbacks;
- a browser copy of the served row (`configRows`, `knobGroups`, `ValueType`).

This closes "A node's param stamp admits a knob stamp" and w11-web3's `knobGroups` half, and narrows "The node
document is typed two ways" to its L2-steer half.

**Links.** Each link is one commit, in this order.
1. **One stamp.** Optimizer rows stop serving knob stamps as param stamps.
   - `domain/campaign_config.py::node_knob_layers` and `optimizer_setup`'s `stamps` parameter go.
   - `ParamSource` becomes `Literal[ParamLayer, "unset"]`. `KnobLayer` stays: it stamps the campaign-config fold.
2. **Cycles 5 and 6 close.**
   - `JobSearchPoint.sp_hash` goes. Its 9 call lines call `schema.sp_hash(point.pipeline_params)`:
     `bench/held_out.py` ×2, `bench/line.py` ×3, `datasets/loaders.py` ×1, `origin.py` ×1, `domain/arms.py` ×2.
   - `PipelineParams.overlaid` and `node_rule` move as free functions into `domain/pipeline_overlay.py`, which
     already imports both modules.
   - `lay_nodes` drops `schema=`. Both `TYPE_CHECKING` blocks go. This is a named move, measured by `type_cycles`.
3. **One call type at the bench.**
   - `NodeConfig` goes, and so does `pipeline_manifest.py::typed_config`.
   - `ManifestNode.config` becomes `NodeCall`.
   - `call_settings` moves to `ManifestSelection.call_settings`, and `prompt_edits` to a function beside
     `prompt_key`.
4. **Rows read the fold.**
   - `node_config_schema` takes one required `laid: Folded[ParamLayer]`; a declared read passes `Folded()`.
   - `pipeline_resolve.py::Provenance` and `Resolution.provenance` go, and `Resolution` keeps the `Folded`.
   - `datasets/prompts.py::pipeline_node_overlay` goes. `PipelineRead.dataset_overlay: dict[str, NodeCall]` types
     itself at its two `PipelineRead(` sites.
5. **Knobs are served as rows.** `ConfigNodeKnobs.keys` becomes the rows themselves, in declared order.
   `node-config.ts::knobGroups` and `KnobGroup` go. Regenerate the wire types.
6. **The row is the served param.**
   - `ConfigRow` becomes `NodeConfigParam & {node, text, allowed, locked, inSeed}`.
   - `ValueType`, `valueType` and the renamed fields go.
   - `search-point.ts::observeOptions` is inlined (it has 0 outside users).

**Old code. Each item reaches 0 by def:**
- `node_knob_layers`, `KnobLayer` in `ParamSource`;
- `JobSearchPoint.sp_hash`, `PipelineParams.overlaid`, `node_rule` in `pipeline_params.py`;
- `NodeConfig`, `typed_config`;
- `values`/`sources` on `node_config_schema`;
- `pipeline_resolve.py::Provenance`, `pipeline_node_overlay`;
- `knobGroups`, `KnobGroup`, `ValueType`, `valueType`, `observeOptions`, `baseValue`, `neverAxis`, `movableBy`.

Three named items stay, by design: `NodeCall` (the survivor), `ManifestNode` (the authored node; only its
`config` re-types) and `pipeline_parsing.py::_registered` (no safe refusal shown; its row stays filed).

**Data.**
- **Links 1, 2, 4, 5 and 6:** none.
- **Link 3:** `NodeConfig` coerced `temperature`/`top_p` to float, and `NodeCall` keeps an int. An optimizer llm
  node whose folded config lays an integer there moves `ManifestSelection._node_digest`. That moves the
  treatment: a resume diverges, and its reuse-cache entries miss.
  - No shipped asset lays one: `git grep -nE "(temperature|top_p): *-?[0-9]+ *$" -- promptpotter/assets` is 0.
  - Count the offline legs and the six digests that move. A moved digest is a re-key, which is accepted: name
    old → new in the commit.
  - Run data that lays one is wiped at landing: a RUN wipe, with no reader of two shapes.

**Owns:**
- `domain/{search_point,pipeline_params,pipeline_manifest,pipeline_overlay,pipeline_schema,pipeline_parsing}.py`;
- `domain/campaign_config.py::node_knob_layers`;
- `application/pipeline_resolve.py::{Provenance,ParamLayers.fold,Resolution,merge_outside_run}`;
- `application/pipeline_responses.py::{optimizer_setup,node_rows,_node_prompts,ConfigNodeKnobs,node_knobs}` and
  `resolve_pipeline_for_dataset`'s `node_config_schema` call;
- `application/bench/llm_call.py::{LLMCallContext.config,_Call,_merged_config,routed,_sampled_at}`;
- `application/optimizer_manifest.py`'s `NodeConfig` readers;
- `application/free_tier.py::model_calls`;
- `application/datasets/prompts.py::pipeline_node_overlay`;
- `application/initialization/wiring.py::_session`'s `dataset_overlay=` argument;
- the one `sp_hash` call line in each of `bench/held_out.py`, `bench/line.py`, `datasets/loaders.py`,
  `origin.py` and `domain/arms.py`;
- `webapp/lib/derivations/{node-config,search-point}.ts`, `webapp/components/node-surface/NodeConfigEditor.tsx`;
- every importer and test the done-when greps name, at the lines that name them.

**Shared (regions by def):**
- **b6-definition** owns `datasets/prompts.py::declared_origin_prompts`, `datasets/loaders.py` (except your one
  `sp_hash` line) and `wiring.py::{bind_cycle_session,session_bank}`. Yours there are only
  `datasets/prompts.py::pipeline_node_overlay` and `wiring.py::_session`'s `dataset_overlay=` argument.
- **b6-seat** owns `origin.py`. Yours there is the one `sp_hash` call line. If its def is gone at landing, the
  landing re-points it.
- Data: link 3's re-key is accepted (b6-shared). Name each moved digest old → new.
- The generated files (`openapi`, `types.generated.ts`, `served-values.generated.ts`) are regenerated by every
  chain. Regenerate yours; the landing regenerates the combination.

**Not yours:**
- `candidate-search-point.ts::nodeConfigs`, `authoredOutputSchema` and `authoredAnswerFields`: they guard
  `ServedArm.resolved_params`, and splitting that reshapes round files.
- `prompt-segments.ts`;
- the L2 steer (`L2Memory.steered`).

**Done when** (each fails at BASE; today's count is in brackets):
1. `git grep -n "^ParamSource" -- promptpotter/domain/pipeline_schema.py | grep -c KnobLayer` is 0 [1].
   `git grep -nw node_knob_layers -- promptpotter tests | wc -l` is 0 [3].
2. `git grep -c TYPE_CHECKING -- promptpotter/domain/pipeline_params.py promptpotter/domain/search_point.py` is
   empty [2 and 2].
   `git grep -nwE "node_rule|overlaid" -- promptpotter/domain/pipeline_params.py | wc -l` is 0 [4].
   `type_cycles` in `scripts/complexity_ledger.py` is 7 [9].
3. `git grep -nwE "NodeConfig|typed_config" -- promptpotter tests | wc -l` is 0 [26].
   `git grep -nE "config: dict\[str, Any\]" -- promptpotter/domain/pipeline_manifest.py | wc -l` is 1 [2]:
   `ManifestSwap.config`, a patch, stays.
4. `sed -n '/def node_config_schema/,/-> dict/p' promptpotter/domain/pipeline_schema.py | grep -cE "(values|sources):.*\| None"`
   is 0 [2].
   `git grep -nw pipeline_node_overlay -- promptpotter | wc -l` is 0 [5].
   `git grep -nwE "Provenance|provenance" -- promptpotter/application/pipeline_resolve.py promptpotter/application/pipeline_responses.py | wc -l`
   is 0 [8].
5–6. `git grep -nwE "ValueType|valueType|KnobGroup|knobGroups|observeOptions|baseValue|neverAxis|movableBy" -- webapp/lib webapp/components | wc -l`
   is 0 [52].
- **Sizes** [now]:
  - Python: `search_point.py` ≤ 126 [152], `pipeline_params.py` ≤ 246 [263], `pipeline_manifest.py` ≤ 138 [146],
    `datasets/prompts.py` ≤ 81 [93], `campaign_config.py` ≤ 569 [578], `pipeline_resolve.py` ≤ 702 [705],
    `pipeline_responses.py` ≤ 952 [956], `pipeline_schema.py` ≤ 1,363 [1,365], `pipeline_parsing.py` ≤ 577 [577].
  - The named growth: `bench/llm_call.py` ≤ 340 [337] (the narrowing) and `pipeline_overlay.py` ≤ 140 [119]
    (link 2's move).
  - The four `.ts` (`node-config`, `search-point`, `candidate-search-point`, `prompt-segments`) ≤ 558 [664], with
    `node-config.ts` ≤ 240 [334] and `search-point.ts` ≤ 187 [199].
- Every leg is unmoved except what link 3's data line names. The full gate is green.
