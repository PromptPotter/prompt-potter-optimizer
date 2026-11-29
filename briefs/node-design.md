# b5-node link 0: one laid node config (design; read-only at wt-crit @ 86d614e8e)

Counts: `git grep … 86d614e8e -- <path> | wc -l`, mine. `[U]` = not verified. No gate, test or verb was run. Paths under `promptpotter/` unless `webapp/`. Sizes in § 6 are estimates from the spans named.

## 1. The one type
**`domain/pipeline_params.py::NodeCall` is the one type, unchanged**: a node's config as LAID (typed call keys, every other key an extra, laid order kept, a null dropped at `_keeps_order`:119). It sits below `pipeline_schema` (which imports it, :10). It is the survivor (85 lines / 25 files stay).
- **A layer is not this type.** A patch that carries a null clear (`ForkStart`, a start, an `optimization.nodes` overlay) stays `Mapping[str, Mapping[str, Any]]`, typed by the fold's rule (`Lay.CALL`). `NodeCall` is only what a fold leaves.
- **Stamps ride the fold's own output**, `layer_fold.py::Folded` (:89, `document` + `stamps`): `ParamLayers.fold` builds one at `pipeline_resolve.py:153` and splits it into `(PipelineParams, Provenance)`. A stamp on `NodeCall` itself needs a second always-equal private attr (pydantic `__eq__` reads privates, hence `_LaidOrder`): rejected.

| Today | Becomes |
|---|---|
| `search_point.py::NodeConfig` :22 (19 lines) | **deleted**. `extra="forbid"` is dead (`typed_config` passes only call keys and prompt fields; the unknown-key refusal is `pipeline_manifest.py::laid_config` :44-50, which stays). Required `provider`/`model`: a refusal in the same `laid_config` (+2). Float `temperature`/`top_p`: dropped, § 3. `call_settings` → `ManifestSelection.call_settings` (`optimizer_manifest.py:366`, exists) as `model_dump(include=CALL_CONFIG_KEYS)`. `prompt_edits` → a 2-line function in `pipeline_manifest.py` beside `prompt_key` (moved, 2 readers). |
| `pipeline_manifest.py::typed_config` :22 (12) | **deleted**: `PipelineNode.current_config` already is the typed call (`pipeline_parsing.py:373`); `laid_config` checks it and returns it. |
| `ManifestNode` :54 (8) | **stays**, `config: NodeCall` (was `dict[str, Any]`). It is the AUTHORED node before laying. `PipelineNode` cannot replace it: `_infer_param_types` (`pipeline_parsing.py:280`) types each param off the laid config's values, so the parse must follow `_laid` and a swap. `optimizer: dict[str, Any]` stays filed. |
| `node_config_schema` `values`/`sources` (:1086-1087) | one required `laid: Folded[ParamLayer]`; a declared read passes `Folded()`. Rows read `laid.document` and `laid.stamped()`. |
| `pipeline_resolve.py::Provenance` :131, `Resolution.provenance` :575 | **deleted**; `Resolution` keeps the `Folded`. Ends the name collision with `origin_provenance.Provenance`. |
| `datasets/prompts.py::pipeline_node_overlay` :14 (10) | **deleted**. `PipelineRead.dataset_overlay: dict[str, NodeCall]` types itself, and `parse_pipeline_response` already refuses a non-mapping node or config (`_block` :94) one line earlier (`wiring.py:246`, `pipeline_resolve.py:665`). What is left is one comprehension at the two `PipelineRead(` sites. `[U]` edge: a local node the walks displace never reaches the parser, so its bad config would refuse at `PipelineRead(` instead of being skipped. |
| `pipeline_parsing.py::_registered` :260 (7) | **stays**, reading the typed call. Its `None` for a named family the registry lacks has no refusal I can show safe: `[U]` whether a served backend names a family it does not resolve. The row stays filed. |
| `ParamSource` :620 | `Literal[ParamLayer, "unset"]`. `KnobLayer` (23 lines / 7 files) stays: it stamps the campaign-config fold, another document. |
| knobs | a view: `ManifestSelection.node_knobs` (exists) validates the member's model off the same call's extras. No new def. |

## 2. Readers, by def
- **`NodeConfig`** (23 lines / 6 files; tests 2): `bench/llm_call.py` `LLMCallContext.config` :47, `_Call.merged` :103, `_merged_config` :120, `routed` :137, `_sampled_at` :145 · `optimizer_manifest.py` `ManifestSelection.node_configs` :275, `.node_config` :360, `._node_digest` :566, `running_prompt` :621, `_select` :865, `CheckinManifest.config` :1104 · `free_tier.py::model_calls` :48 · `pipeline_manifest.py` `prompt_key` :17, `laid_config` :31, `CheckinPipelineManifest.config` :130 · `pipeline_responses.py::_node_prompts` :439. All re-type to `NodeCall`; `provider`/`model` narrow once where `ChatRequest` is built (fork A).
- **`sources=` from knobs**: `pipeline_responses.py::optimizer_setup` :468 (caller :604) and `campaign_config.py::node_knob_layers` :512 (3 lines, 1 call). No surface reads `source` on an optimizer row: the browser's one read is `NodeConfigEditor.tsx:313` (`=== "evolved"`). After link 1 an optimizer row serves `unset` even where a layer laid the key (fork B).
- **`values=`/`sources=` from params**: `pipeline_responses.py::node_rows` :550 only; :478 and :701 pass none. `RunsWithParam` (:792) reads the `Folded`'s stamps.
- **`JobSearchPoint.sp_hash`**: 9 call lines (`bench/held_out.py:279,474`, `bench/line.py:532,693,786`, `datasets/loaders.py:390`, `origin.py:134`, `domain/arms.py:345,347`) become `schema.sp_hash(point.pipeline_params)`.
- **schema passed to the fold**: `pipeline_resolve.py:153` (`node_rule`), `opt_search_point.py:308` (`lay_nodes(schema=)`), `optimizers/potter/l1.py:313` (`.overlaid`). The 9 schema-less `lay_nodes` callers are untouched.

## 3. Is `NodeCall._dump` byte-equal? Yes for `sp_hash`; one optimizer-side re-key
- `sp_hash` = `stable_hash(laid_chain(...))`, and `shared/hashing.py:76` dumps with `sort_keys=True`: key order never reaches it. Chain order is `PipelineSchema.node_configs` (:1264), untouched. Nulls are dropped before validation (:119), untouched. `temperature`/`top_p` stay `int | float`. `NodeCall` has no edit here, so `sp_hash`, `config_key`, `content_hash` and every `resolved_params` byte are equal.
- **The re-key.** `NodeConfig` types `temperature`/`top_p` as float (`search_point.py:31-33`; the coercion of a laid int is `[U]`, not run); `NodeCall` keeps the int. An optimizer llm node whose folded config lays an INTEGER there changes `ManifestSelection._node_digest` (:566). That digest is `prompt_hashes()` (:550), which is in `Treatment.prompt_hashes` (:585) and is the banked stamp a resume compares (`bench/cycle.py:395`, `bench/resume.py:104,162`). So such a campaign gets a new treatment, a resume of its banked cycle diverges, and its reuse-cache entries miss (`reuse_cache.py::hash_call` reads `ChatRequest.temperature`/`top_p`).
- **Reach.** No shipped asset lays one: `git grep -nE "(temperature|top_p): *-?[0-9]+ *$" -- promptpotter/assets` is 0, and the manifests' 14 lines are decimal. Run data is `[U]`: the builder counts campaigns whose `optimization.nodes.*.config` or L4 lever lays an integer there before landing; above 0 it is a wipe of those, named in the commit. `inner/tasks.py:291` takes `call_settings` in sorted order today: keep `sorted` unless shown unread by a digest `[U]`.

## 4. Cycles 5 and 6, no protocol, no carrier
- **6** (`search_point.py:15`): `JobSearchPoint.sp_hash` only delegates. Delete it; § 2's 9 callers call the schema.
- **5** (`pipeline_params.py:26`): `node_rule` :246 and `PipelineParams.overlaid` :232 move, as free functions, to `domain/pipeline_overlay.py`, which already imports both modules at runtime (:7-8) and holds the other schema-over-params defs (`pin_default_routes`, `output_contract`). `lay_nodes` drops `schema=` and keeps the schema-less rule. `opt_search_point.py:308` and `l1.py:313` become one call (`overlaid`); its refusal of an undeclared node then also covers :308 (`[U]` harmless: its loci are declared). A named move measured by `type_cycles` (10 → 8), as b5-scope link 3's is; `pipeline_overlay.py` 119 → ≤ 140 is the growth.

## 5. The browser
**Served on an existing field** (so the copy goes):
- `configRows`' 17 renamed fields, `ValueType`, `valueType`: `CampaignPipelineResponse.node_config_schema[node][i]` (`NodeConfigParam`) already holds each. `ConfigRow` becomes `NodeConfigParam & {node, text, allowed, locked, inSeed}`; those five are edit state (`inSeed` is the browser-held seed's key set, which `seedOverlayFromRows` reads).
- `knobGroups`, `KnobGroup`: `OptimizerSetup.knobs[]` (`ConfigNodeKnobs`): its `keys: list[str]` becomes the rows themselves, in declared order. A type change of an existing field; `KnobGroup` is then the generated type. No Python reader beside its builder (`git grep -nE "ConfigNodeKnobs|setup\.knobs" -- promptpotter tests`: 5 lines, all `pipeline_responses.py`); CLI and MCP serve the model as it is. The rows also sit in `node_config_schema[node]` (the graph's read): one server build, two reads.
- `observeOptions` (`search-point.ts:20`): 0 outside users; inline at :184.
**Stays (edit state, or a lookup keyed on an edit):** `rowIntents`, `nodeOverlayPatch`, `nodeLockPatch`, `flatConfigKey`, `overlayEdits`, `applyFlatEdits`, `seedOverlayFromRows`, `parseParam`, `ConfigMode` · `pickedRoute`, `effortLadder`, `NodeConfigEditor.tsx::axisMenu` and `nodeLocked` (they follow the model picked in the editor before any save, against the served `model_capabilities`) · `descriptionSubtree`, `knobText`, `knobRange` (wording of served values; a served field for them is growth).
**Not servable on an existing field:** `authoredOutputSchema`, `authoredAnswerFields`, `candidate-search-point.ts::nodeConfigs`: each guards `params` / `ServedArm.resolved_params`, which is the `PipelineParams` dump (`steps` beside the nodes) typed `dict[str, Any]`. Splitting it on the wire reshapes round files: not this chain; the w11-web3 row stays. `prompt-segments.ts` is text editing and stays whole.

## 6. Links (one commit each)
| # | Collapse | Old code → 0 by def | Data |
|---|---|---|---|
| 1 | one stamp | `node_knob_layers`; `optimizer_setup`'s `stamps` param; `KnobLayer` in `ParamSource` | none on disk (a target fold never stamps `default`; `MintLaid.stamps` keeps every layer); the generated `source` enum loses `default` |
| 2 | cycles 5-6 | `JobSearchPoint.sp_hash`; `PipelineParams.overlaid`; `lay_nodes`' `schema=`; both `TYPE_CHECKING` blocks | none |
| 3 | one call type at the bench | `NodeConfig`; `typed_config`; `ManifestNode.config: dict` | § 3's re-key only |
| 4 | rows read the fold | `values`/`sources`; `Provenance`; `Resolution.provenance`; `pipeline_node_overlay` | none: `Resolution.params` is `_params(folded.document)` (:158, :572), nothing is laid after the fold, so rows are equal |
| 5 | knobs served as rows | `ConfigNodeKnobs.keys`; `knobGroups`; `KnobGroup` | wire type; regenerate |
| 6 | the row is the served param | `ValueType`; `valueType`; `ConfigRow`'s renamed fields; `observeOptions` | none |
**Order.** 1 now (its defs are mine alone). 2 after b5-round0 and b5-dataset link 1: it edits one line each in `origin.py:134` (round0 owns the file) and `datasets/loaders.py:390` (b5-dataset's). 3 after b5-scope link 1. 4 after b5-dataset link 1. 5-6 after 4 and b5-fixtures.

**Targets** [now]: `search_point.py` ≤ 126 [152] · `pipeline_params.py` ≤ 246 [263] · `pipeline_manifest.py` ≤ 138 [146] · `datasets/prompts.py` ≤ 81 [93] · `campaign_config.py` ≤ 569 [578] · `pipeline_resolve.py` ≤ 706 [709] · `pipeline_responses.py` ≤ 962 [966] · `pipeline_schema.py` ≤ 1,363 [1,365] · `pipeline_parsing.py` ≤ 577 [577] · `bench/llm_call.py` ≤ 343 [340] (the narrowing) · `pipeline_overlay.py` ≤ 140 [119] (§ 4) · `node-config.ts` ≤ 240 [334] · `search-point.ts` ≤ 187 [199] · the four `.ts` ≤ 558 [664].
The recon's `pipeline_schema.py` ≤ 1,250, `pipeline_params.py` ≤ 230, `node-config.ts` ≤ 170 and four `.ts` ≤ 420 have no deletion behind them in this collapse; reaching them means moving edit state or row-building elsewhere, a relocation.

**Done when** (each fails today; count in brackets):
1. `git grep -n "^ParamSource" -- promptpotter/domain/pipeline_schema.py | grep -c KnobLayer` is 0 [1] · `git grep -nw node_knob_layers -- promptpotter tests | wc -l` is 0 [3].
2. `git grep -c TYPE_CHECKING -- promptpotter/domain/pipeline_params.py promptpotter/domain/search_point.py` is empty [2 and 2] · `git grep -nwE "node_rule|overlaid" -- promptpotter/domain/pipeline_params.py | wc -l` is 0 [4] · `type_cycles` in `scripts/complexity_ledger.py` falls by 2 [10; b5-scope also takes 2].
3. `git grep -nwE "NodeConfig|typed_config" -- promptpotter tests | wc -l` is 0 [27] · `git grep -nE "config: dict\[str, Any\]" -- promptpotter/domain/pipeline_manifest.py | wc -l` is 1 [2; `ManifestSwap.config`, a patch, stays].
4. `sed -n '/def node_config_schema/,/-> dict/p' promptpotter/domain/pipeline_schema.py | grep -cE "(values|sources):.*\| None"` is 0 [2] · `git grep -nw pipeline_node_overlay -- promptpotter | wc -l` is 0 [5] · `git grep -nwE "Provenance|provenance" -- promptpotter/application/pipeline_resolve.py promptpotter/application/pipeline_responses.py | wc -l` is 0 [8].
5-6. `git grep -nwE "ValueType|valueType|KnobGroup|knobGroups|observeOptions|baseValue|neverAxis|movableBy" -- webapp/lib webapp/components | wc -l` is 0 [52] · `cat` of the four `.ts` `| wc -l` ≤ 558 [664].

## 7. Shared files, by def
With `NodeCall` the survivor, four of the eight named files drop out: `datasets/authored.py` (my only hits are `KnobLayer` annotations, which stay), `datasets/draft_build.py` (its `Provenance` is `origin_provenance`'s), `views/measurement_log.py` (:114 `call: NodeCall` stays), `connectors/protocol.py` (names `NodeCall` only).
- `initialization/wiring.py::_session`: mine is the `dataset_overlay=` argument at :260 (link 4); b5-dataset owns the definition read at :250 and the lookups :201, :280.
- `pipeline_resolve.py`: mine are `Provenance` :131, `ParamLayers.fold` :148, `Resolution._folded` :544 and `.provenance` :575, and `merge_outside_run`'s `PipelineRead(` at :667; b5-dataset owns `basis_source` :338.
- `pipeline_responses.py`: mine are `optimizer_setup` :468, `node_rows` :550, `_node_prompts` :429, `node_knobs`/`ConfigNodeKnobs` :870, and line :701 of `resolve_pipeline_for_dataset`; b5-dataset's reach into that def is its `basis_source` call at :697 `[U]`. Name the def as shared.
- `datasets/prompts.py`: mine is `pipeline_node_overlay` and the `NodeCall` import; b5-dataset's region there is `[U]`.
- `datasets/loaders.py:390` (b5-dataset owns the file) and `origin.py:134` (b5-round0 owns the file): link 2's one-line `sp_hash` re-point each. Not in the recon's matrix.
- b5-scope, `bench/llm_call.py`: `_merged_config` (they read the clamp off the context; I re-type its `config` and return) and `LLMCallContext` (they add the clamp; I re-type `config` :47). Link 3 lands after their link 1.

## 8. For the operator
- **Fork A.** May `provider`/`model` be `str | None` on the one type, with the bench's own call narrowing them once where `ChatRequest` is built (≤ 3 lines in `llm_call.py`; selection's refusal in `laid_config`), or must an optimizer llm node keep a class of its own that requires them (`NodeConfig` shrinks to about 4 lines but is not 0)? **Recommend the first**: a routed call is a state of the one type. It accepts § 3's re-key.
- **Fork B.** Link 1 stops serving a layer on optimizer rows. A member knob's layer stays served (`ConfigKnob.source`, `config_map.py::node_decls`), but a call key a layer laid on one node (`optimization.nodes.X.config.model`) is then served nowhere `[U]` and lives only in `MintLaid.stamps` on disk. Drop it (no surface reads it), or keep it by naming `default` in `ParamLayer`, where the target fold lays nothing? **Recommend drop.**
- **Three named items do not reach 0**: `NodeCall` (the survivor), `ManifestNode` (the authored node; only its `config` re-types) and `_registered` (no safe refusal shown). Under the done rule that is your call.

Seen, not taken: `domain/arms.py:167` `resolved_params: dict[str, Any]` is re-parsed into `PipelineParams` at `bench/fork.py:278` and `views/render/ansi.py:171`; `pipeline_resolve.py::laid_config` :428-431 writes call-target stamps onto node paths, read only by link 1's deleted path `[U]`.
