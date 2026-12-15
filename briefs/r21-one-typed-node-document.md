# r21: one typed node document, parsed layer by layer, its knobs a view on it; an authored arm may edit `l1_generate.answer_format`

## House rules
**Model: Opus.** **BASE: <BASE>** (`scn/r21`: release/next `5cd7c7af3` plus the holdout commits that freeze h21's two
invariants). Every `path:line` below was read at `a0b827a36`, which <BASE> equals outside `tests/journeys/served_leg.py`
and one `scripts/complexity_ledger.py` BASELINE row: recount each at <BASE>, and cite ledger rows by bold title.
`briefs/common.md` (read it: `git show origin/brief/wave-5:briefs/common.md`) binds you; where it differs, this brief
wins. **It differs:** (1) you file NO ledger row: what you
cannot close stops that link on a pushed green prefix and is said in the report, under R21; (2) you delete only the
facts a link's census lists, never one you meet; (3) no xdist, no WSL gate; the co-author line names the model you run
as; (4) link 6 edits `docs/specs/roadmap.md`'s R21 fork line; each link strikes the R21 rows it closes, and link 7 sets
the table row and section heading; (5) you
have no real home: every check that needs stored user data is the lander's (§ Lander's checks), never yours.
**NOT LANDED:** `git log --oneline --grep "r21" origin/release/next` prints nothing.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r21 <BASE>`; if `origin/wip/r21` exists, continue from it
instead (common.md § successor); a resume brief is `r21b`.
**WAITS-ON (content checks on <BASE>; a false one stops you):**
- the holdout is frozen: `git grep -c "L1GenerateOutput_" -- tests/journeys/served_leg.py` prints 1 and
  `git grep -c config_overrides -- tests/journeys/served_leg.py` prints nothing (`authored_arm_measured_inner` reads the
  inner cell's captured request, never a cycle start).
- the read half stands: `git grep -c "class NodeCall(_LaidDocument)" -- promptpotter/domain/pipeline_params.py` and
  `git grep -c "def fold_layers" -- promptpotter/domain/layer_fold.py` each print 1.
- the landing key you leave is `2fe054c24283340f` (`promptpotter/infrastructure/landing_key.json` `key`, the `enters`
  of `STEPS`' last `Step`, `steps.py:2386`); if `STEPS`' last `enters` moved on `origin/release/next`, stop and say so.
- **R23 stays out:** `git grep -c "two_valued_observations=session" -- promptpotter/application/initialization/wiring.py`
  prints the same at your tip as at <BASE>; you never edit `scripts/gatehouse/definitions_open.py` nor
  `connectors/protocol.py::serves_pipeline`.
**Every link ends the same way:** `python scripts/gate.py --changed` green, one commit whose subject names `r21 link N`
and whose body keeps common.md's form (three one-line bullets, under 1000 characters: probes before → after; the named
hunks, re-point and ledger; smells fixed), `git push origin arc/r21:refs/heads/wip/r21`. A resume starts at the first link
`git log --oneline origin/wip/r21` lacks. **No paid call.**

**ROOT (R21):** one typed node document, parsed layer by layer; knobs are a view on it. **ROWS IT CLOSES** (ledger
§ R21), each whole:
1. **The node document is typed two ways** (with its two named edges: `_open_checkin_of`, `ArchiveConfig.config_key`);
2. **`PipelineNode`'s per-key fields are the parse-side copy of the knob table**;
3. **One declaration mixes the backend's layer and the operator's**;
4. **An output contract laid in a dataset's overlay is frozen open; an authored one closed**;
5. **A skill's channel is read off the session, not the child**;
6. **Potter's failure panel lists keys the wire withholds**;
8. **A draft patch's versions are checked against every config string**;
and the roadmap's decided fork **R21 — an authored arm cannot reach `l1_generate.answer_format`** (`roadmap.md:55`).
Row 7 (**An inner seat's selection refusal is typed the operator's**) is NOT in this chain (Decision 4).
**FILE SET (every file the chain may edit; any other is a cut):**
- domain: `pipeline_schema.py`, `pipeline_parsing.py`, `layer_fold.py`, `pipeline_params.py`, `pipeline_manifest.py`,
  `optimizer_template.py`, `campaign_config.py`, `checkin_draft.py`, `archive_row.py`, `draft_edit.py`, `l4/cells.py`,
  `records/run_wiring.py`.
- application: `bench/children.py`, `bench/node_context.py`, `datasets/ingest.py`, `datasets/loaders.py`, `free_tier.py`,
  `initialization/wiring.py`, `initialization/mint.py`, `optimizer_contract.py`, `pipeline_resolve.py`,
  `pipeline_responses.py`, `maintenance/steps.py`, `optimizers/potter/dispatch/injections/l1_failures.py`,
  `optimizers/potter/dispatch/injections/layer_state.py`.
- connectors/infrastructure: `connectors/protocol.py`, `connectors/harbor.py`, `infrastructure/store/campaign_store.py`.
- docs, in the commit of the code they describe: `docs/specs/code-debt-cleanup.md`, `docs/specs/roadmap.md`,
  `promptpotter/application/optimizers/potter/CLAUDE.md`, the `CLAUDE.md` of a layer a link edits, `CHANGELOG.md`.
- generated, by their scripts only: `promptpotter/infrastructure/landing_key.json`, `docs/specs/data-root.generated.json`
  (`python scripts/build_specs.py`), `promptpotter/assets/behaviour_keys.json`, `promptpotter/assets/estimator_corpus.json`,
  `complexity_ledger.py::BASELINE` (link 7). No served type moves (§ The keys B), so `openapi.generated.json`,
  `served_contract.py` and `webapp/` stay byte-equal; a move there stops the link that made it, named.
- tests, only these census-listed facts: `tests/rules/test_pipeline_overlay.py:82` (builds `PipelineNode(param_types=…)`,
  link 1), `tests/factories.py:272–273` and `:56` (`filed_under` builds `ArchiveEntry(config_key=…)`, link 1: the
  keyword goes, and `config_key` leaves the `:56` import, which nothing else in the file reads),
  `tests/edges/test_inner_tasks.py:21,67` (reads `OUTER_PROMPT_FIELDS`, link 6).
**THE BAR:** readability first. Every decision is made below; where the tree contradicts one, stop that link on the
green prefix and say which, never redesign.

## Why one chain
Row 1's at-rest typing and row 2's map share `pipeline_schema.py`, `pipeline_parsing.py` and `pipeline_resolve.py` with
rows 3 and 4; rows 5, 6, 8 are small and ride in files this root already opens. One landing key line (links 1, 2) and
one potter key (P) are moved once each. Each link ends green, so a stop leaves a pushed prefix and the rest is `r21b`'s.

## Decisions (each named in the report as taken)
1. **The answer_format link voids existing L4 outer campaigns** (DECIDED by the operator: accepted; a key move never
   defers a root). The outer's synthesized `l1_generate` gains `answer_format` as a prompt field, so an outer origin
   sends one more field, its origin hash moves, and `resolve_resume` (`mint.py:280–310`) refuses an existing L4 outer
   campaign with `config_drift`: it can no longer be resumed; a fresh campaign re-measures its outer cells. INNER cells
   are unmoved: `cells.py::InnerCells.own` (:177–190) drops each field equal to its template, so an unedited
   `answer_format` never reaches `spawn.py::inner_campaign_id` (:129–132) nor the inner config. The lander counts the
   campaigns this strands (§ Lander's checks); the CHANGELOG says so (first bullet).
2. **A draft's opener is DERIVED by link 1's step from the command log beside it, never guessed** (operator,
   2026-12-13). `DatasetBasis` gains `opened_from_origin: str | None = None`: the origin id the draft was opened from
   (`Campaign.origin_id`, the content hash, `campaign.py:322–324`, that `open-origin-draft`'s payload names and
   `origin_listing.py::canonical_origin_campaign` resolves). `draft_from_dataset` (`ingest.py:72`, basis at :101) sets
   it to `origin_campaign.origin_id`. Every draft opens through one of three command doors (`campaign_acts.py:97,102,107`),
   each filing `command_ack` with `DraftOpenedEffect` (`campaign_acts.py:79–81`). The step's join, per `dataset`-basis
   draft, over every APPLIED `draft_opened` ack naming it and each ack's `command` line (by `command_id`):
   - any ack whose command is `open-origin-draft` sets `opened_from_origin = payload["origin_id"]` (an origin open never
     reopens: `ingest.py:81` reopens only where `origin_campaign is None`);
   - two such acks with different `origin_id`s refuse the landing, named (`StepRefusedError`, the draft's path);
   - else an `open-dataset-draft` ack sets `null`;
   - no ack at all refuses the landing, named. An `upload` basis is untouched; a draft already holding the field stands.
   The join reads the draft's own workspace's `.workspace/commands.jsonl`; `_drafts` (`steps.py:242`) also globs
   `.inner/*/*` trees, which hold no draft and no command log, so a `dataset`-basis draft found there refuses, named.
3. **`ArchiveConfig.config_key` is derived, not stored**; link 1's step refuses the landing, named, on any config file
   whose name or stored `config_key`, or index line whose fold key (up to `|`) or stored `config_key`, differs from
   `config_key(<its node_configs>)` (`pipeline_schema.py:75`, the node configs read as `NodeChain`), and otherwise drops
   the stored key. (Operator, 2026-12-15: yes.)
4. **Row 7 leaves r21** (decided; § Report names it): no carrier for the arm's author survives the
   repo's rules. The arm as its own stamped layer adds `"arm"` to `ParamLayer` (`pipeline_schema.py:711`, a served
   literal) and still needs `select_optimizer`'s eleven callers and `runnable_partition`'s pool refusal (`mint.py:112`)
   to read stamps; an author argument into `select_optimizer` is the banned caller-passed flag; a catch that re-types
   by code is the row's own symptom. The precedent a later chain can follow is `optimizer_manifest.py::steered_selection`
   (:1099–1110). `spawn.py:273–276` and the row stand.

## Proof, tests and the holdout
- **No link adds a test function.** The legs are the test: the whole offline run, equals-main, `definitions-open`, the
  step homes (`tests/edges/test_step_homes.py`: the oldest home `437e5045d3700d5a` walks every step, so link 1's
  translator counts its `fold_basis` lines and the second walk counts nothing) and h21's two invariants:
  `authored_arm_applied` (leg `potter/authored-arm`, GREEN at <BASE>, guards links 1–5) and
  `authored_arm_measured_inner` (leg `potter/l4-authored`, RED at <BASE>: the outer refuses the arm `unknown_param`;
  GREEN at link 6). A link proves itself by its probes, `gate.py --changed`, and those.
- **The holdout is not yours** (`tests/CLAUDE.md` § The holdout). It reaches r21's code three ways, all kept: it calls
  `parse_pipeline_response` (`scripts/offline_world.py:47,855`; link 3 keeps the served door's name and return), reads
  `node.param_keys` (`scripts/offline_run.py:945`; link 1 keeps it a view), and puts a `NodeCall` into
  `CampaignConfig.pipeline_overlay` by `model_copy` (`offline_run.py:1540`; the field stays `NodeCall`-typed, link 4).
  No re-point hunk is expected; one that is needed stops that link. The lander checks `git diff <BASE> <arc> --
  tests/journeys scripts/offline_run.py scripts/offline_world.py scripts/gatehouse scripts/gate.py` is empty.
  `tests/edges/conftest.py:49,196` also calls `parse_pipeline_response`: unchanged.
- **The T proof**, a throwaway script you do not commit (§ The keys T).
- **At the tip:** common.md § Proof at the tip (full gate, equals-main against <BASE>'s world, `--digests` both sides).

## Order
Census (no commit), then links 1 to 7. Link 1 moves the key and reshapes `PipelineNode`, which every later link reads.

## The keys
- **L (landing key).** Link 1's `Step("2fe054c24283340f", <build_specs.py's key>, "r21: a node's params are one map; a
  draft names its opener; a config's key is derived", _params_are_one_map)` is appended after `steps.py:2386`'s;
  `_params_are_one_map` is defined after `_bench_read_is_one_sum` (:2219), before `STEPS` (:2244), where `_LEDGER`
  (:1761), `_ledgers` (:43), `_mend_lines` (:148), `_drafts` (:242), `_mend_drafts` (:260) and `_WORKSPACES` (:37) are in
  scope. Run `python scripts/build_specs.py` after link 1's code and before the step: `landing_key.json` moves `key` and
  ONLY the `kinds` rows `cycle ledger`, `draft ledger` (both hold `FoldBasisRecord`), `draft` (`DatasetBasis`),
  `archive config` and `archive index` (`ArchiveConfig`, `ArchiveEntry`). Link 2 appends ONE empty step
  (`Step(<link 1's key>, <the new one>, "r21 link 2: a node document at rest is a NodeCall", translate=None)`):
  expected rows `cycle ledger`, `draft ledger` (`ResolvedRunRecord`), `check-in manifest`, `optimizer manifest`
  (`ManifestNode`, `data-root.generated.json` `$defs`). Links 3 to 7 move no row (a parse function, a validator and
  values are not a schema). At any link, a row outside its named set stops that link, named.
  An empty step holds only where the data loads unchanged: the step homes walk it; a stored file that refuses is never
  translated by guess (the lander's `land-data --dry-run` names it, § Lander's checks).
  - **The translator, one function over three file kinds.** It reads and writes JSON; it may validate with engine
    models, as the steps before it do (`steps.py:19–24` import `LaidSpan`, `NodeCall`, `lay_nodes`, `ResolvedRunRecord`).
    1. **`fold_basis` lines** (`_mend_lines(tree, _LEDGER, …)` over every `cycle_events.jsonl` of `_ledgers`: a
       campaign's cycles, a draft's own ledger, an `.inner/*/*` tree's): each `basis.chain.declared_nodes[i]` is rewritten
       from `param_keys`, `param_keys_held`, `prompt_fields_held`, `param_values_narrowed`, `param_types`,
       `param_descriptions`, `param_allowed_values` to `params: {key: {json_type, description, allowed, open, held,
       narrowed}}` over the UNION of those seven's keys: `open = key in param_keys`, `held = key in param_keys_held |
       prompt_fields_held`, `narrowed = key in param_values_narrowed`, `json_type = param_types.get(key)`,
       `description = param_descriptions.get(key)`, `allowed = param_allowed_values.get(key)`; the seven are removed.
       A node already holding `params` stands; `params` beside any of the seven refuses the landing, named.
       `_drift_reads_the_laid_floor` (:323) reads an older shape and stays.
    2. **`draft.json` files** (`_mend_drafts`): Decision 2's join, reading the workspace's `.workspace/commands.jsonl`.
    3. **Archive config files and index lines** (`archive_glob(ArchiveFile.CONFIG)`, `ArchiveFile.INDEX`; the key of a
       file is `ArchiveFile.CONFIG.key_of`, as `steps.py:1193` reads it): Decision 3. A file or line with no
       `config_key` stands.
  - **Proof:** the step homes (kind 1 bites on `437e5045d3700d5a`; every translated line validates as
    `FoldBasisRecord`), and a throwaway script you do not commit, run on a copy of that home before and after the step:
    for every translated node, each of the seven views of `PipelineNode.model_validate(<translated node>)` equals the
    line's field before the step (lists as sets); print the nodes checked and the nodes differing (0). With `_parsed`
    and `narrow` building `params` over the same key union, a resume's rebuilt basis then equals the filed one wherever it
    did at <BASE> (the equality `scoring/walk.py:160` reads against `filed_basis`), so it files no second basis. No step home holds a draft or an
    archive config and no script opens a draft offline (`git grep -i open_origin_draft -- scripts tests` is empty), so
    kinds 2 and 3 are proven by the lander's twice-walked dry run.
- **P (potter's behaviour key): moves, once, at the tip.** Links 1, 2 and 5 reshape lines potter's run reads. The
  offline run regenerates `behaviour_keys.json` and `estimator_corpus.json`; name potter's old → new key and each other
  built-in's (`capo`, `gepa`, `levi`, `capo-pobb`: old → new or "unmoved").
- **Requests.** Unmoved at links 1 to 4 (every leg's `requests` in equals-main). Link 5 moves potter's L1 requests where a
  failure panel lists fewer keys (row 6) or a parent's delivery differs from the session's (row 5). Link 6 moves the
  `potter/l4-*` legs' outer L1 requests (CURRENT PROMPTS lists the held `answer_format`) and `potter/l4-authored`'s inner
  ones (they carry the operator's text). Name each leg whose requests moved, by link.
- **T (cell addresses, treatment digests, config keys): UNMOVED but for L4 OUTER cells at link 6 (Decision 1), proven.**
  A config key reads `config_key(node_configs)` over each node's `NodeCall.laid_keys()`. Write the script below to
  `/tmp/r21_t_proof.py` and run it from the repo root at <BASE> and at each link's tip from link 2 on, each in its own
  empty home, the tree chosen by `PYTHONPATH`: `git worktree add /tmp/r21_base <BASE>`, then
  `PROMPTPOTTER_HOME=$(mktemp -d) PYTHONPATH=/tmp/r21_base .venv/bin/python -X utf8 /tmp/r21_t_proof.py > /tmp/t_base.txt`,
  the same with `PYTHONPATH=$PWD` into `/tmp/t_tip.txt`, then `diff`. Expect per shipped definition a `laid` and an
  `sp_hash` line, one `overlay-only` line per `serves_pipeline` definition, one `optimizer/<name>` and one
  `levers/<name>` line each (the levers are `inner/tasks.py::_lever`'s dump of the manifest node, `optimizer` block
  included, which link 2 types), and no `refused` line (at `cc20e96e4`, an ancestor of <BASE>, it printed 44 lines,
  before the `levers` lines were added; nine `overlay-only` (termnorm); byte-equal across two runs). **Empty diff is the bar**; a differing line stops the link that caused it, named with the banked cells
  it would void.
  ```python
  import asyncio, json
  from promptpotter.application.datasets.authored import ConfigLayers, runnable_definition
  from promptpotter.application.inner.tasks import cell_optimizer
  from promptpotter.application.maintenance.landing import entry_root
  from promptpotter.application.optimizer_manifest import bench_choice, select_optimizer
  from promptpotter.application.pipeline_resolve import experiment_outside_run, merge_outside_run, pipeline_read, served_pipeline, with_node_templates
  from promptpotter.infrastructure.store.dataset_access import ResolvedDataset, definition_names
  from promptpotter.infrastructure.store.stores import build_stores
  from promptpotter.shared.identity import default_identity

  stores = build_stores(default_identity(), root=entry_root())
  root = stores.root
  for tier, tier_root in (("install", root.install_datasets_root), ("research", root.research_datasets_root)):
      for name in definition_names(tier_root):
          try:
              definition = runnable_definition(ResolvedDataset(name, tier_root / name, tier, tier_root, root.install_datasets_root))
              connector, layers = definition.owner, ConfigLayers.of(root, definition, None)
              layers.config(root)
              if connector.serves_pipeline:
                  overlay = pipeline_read({}, with_node_templates(definition.pipeline)).dataset_overlay
                  print(f"{tier}/{name} overlay-only", json.dumps({k: v.model_dump(mode="json") for k, v in overlay.items()}))
                  continue
              experiment = experiment_outside_run(stores, definition)
              served = asyncio.run(served_pipeline(stores, connector, endpoint=definition.endpoint, experiment=experiment))
              res = merge_outside_run(stores, definition.pipeline, layers, served, bank=None)
              print(f"{tier}/{name} laid", json.dumps(res.params.laid_nodes))
              print(f"{tier}/{name} sp_hash", res.chain.sp_hash(res.params))
          except Exception as exc:
              print(f"{tier}/{name} refused {type(exc).__name__}: {exc}")
  for optimizer in ("capo", "capo-pobb", "gepa", "levi", "potter"):
      selected = select_optimizer(bench_choice(root, optimizer), root)
      print(f"optimizer/{optimizer}", json.dumps([(n, c.model_dump(mode="json")) for n, c in selected.declared_node_configs()]))
      try:
          print(f"levers/{optimizer}", json.dumps(cell_optimizer(selected, None).levers, default=str))
      except Exception as exc:
          print(f"levers/{optimizer} refused {type(exc).__name__}: {exc}")
  ```
  If a link renames an imported function, re-point YOUR copy's import only, never the printed text.
- **B / WORLD / `SERVED_CONTRACT`: unmoved.** No model this chain retypes is served: `openapi.generated.json` names none
  of `MintLaid`, `ResolvedRunRecord`, `PipelineNode`'s fields, `ArchiveConfig`, `DatasetBasis` or `ManifestNode` (it
  serves `ManifestNodeOverlay`, untouched), and link 4's validator is no schema. `python scripts/build_ts_types.py` at
  the tip must leave `webapp/lib/api/types.generated.ts` byte-equal.

## The node document's carriers (read before any link)
The node document at <BASE>: at rest, `NodeCall` (`pipeline_params.py:93`, call keys strict, a backend's keys extra, a
null unset); as a layer, a `Mapping[str, Mapping[str, Any]]` folded by `layer_fold.py::fold_layers`; the declaration,
`Mapping[str, Any]` blocks until `_parsed` (`pipeline_parsing.py:325`); the knobs, seven parallel fields on
`PipelineNode` (`pipeline_schema.py:557–567`). The chain sorts every nested-bag site into one of three classes:
- **Typed at rest (links 2, 4):** a node document a record keeps is a `NodeCall`, as `PipelineRead.dataset_overlay`
  (`run_wiring.py:135`) and `CampaignConfig.pipeline_overlay` (`campaign_config.py:316`) already are:
  `MintLaid.free_tier_overlay` (`run_wiring.py:124`) and `ResolvedRunRecord.model_floors` (:153) join them, and the
  manifest's `optimizer` block and the parse's `_Node` are typed. `CampaignConfig.pipeline_overlay` STAYS
  `dict[str, NodeCall]` (a null there stays unset; the holdout puts a `NodeCall` in it).
- **As sent, typed at its one door (stand, by design):** `domain/CLAUDE.md` line 7, "the mint files it as sent … and
  the lay resolves both at every read (`LaidSpan`), never a converter before the filing". A start's overlay
  (`CycleStart.pipeline_overlay`, `lineage.py:32`; the fork preview's, `read_params.py:794`; the CLI's `--steer` split,
  `launch.py:383–395`, which sends strings by design) is typed by `campaign_config.py::LaidSpan.typed` (:500–525). An
  arm's overlay (`Proposal.overlay`/`_Arm.overlay`, `arms.py:106,125`, "its sparse overlay, and why it is invalid";
  `SubmittedArm.pipeline_overlay`, `command_payloads.py:245`) is typed by `bench/children.py::carried_writes` and
  `overlay_failures` (:25–125), which file each wrong value as a named `ValidationFailure` (`TYPE_MISMATCH`). An
  `optimization.nodes` config (`ManifestNodeOverlay.config`, `pipeline_schema.py:1027`, on a campaign and on a start's
  `ConfigOverrides`; an L4 seat's `spawn.py::Overrides`) is typed by `pipeline_manifest.py::checked_call` (:24–44)
  against its member's knobs, inside `select_optimizer`'s refusal.
- **Out (not a layer):** a cell's identity (`pipeline_params.py::CellIdentity` :27 and its holders), wire dumps
  (`laid_calls`, `laid_nodes`, `keyed_by`, `moved_leaves`, `export.py`), the fold's raw document (`lay_nodes`, a typed
  reader parses its result), prompt and template documents (`origin.yaml` by node, `node_templates`), and the archive's
  laid-chain predicate.
The chain adds no layer type: no carrier keeps a typed clear its reader does not dump straight back.

## Symptoms at BASE
1. `PipelineNode` stores one key's facts in seven fields (`pipeline_schema.py:557–567`), read back as one row
   (`param_row`, :665–692) and composed field by field by `narrow` (:1296–1327).
2. Two at-rest node documents beside typed ones are bags: `MintLaid.free_tier_overlay: dict[str, dict[str, Any]]`
   (`run_wiring.py:124`) beside `PipelineRead.dataset_overlay: dict[str, NodeCall]` (:135), and
   `ResolvedRunRecord.model_floors` (:153); `Resolution._laid` (`pipeline_resolve.py:518–521`) dumps two layers with
   `laid_calls` and takes the free tier's raw.
3. `fold_layers` ignores a value a SUBSET key cannot take: `… if isinstance(value, list) else current`
   (`layer_fold.py:143–144`).
4. `_registered` (`pipeline_parsing.py:231–237`) answers `None` both for no family named and for a family no registry
   holds, so a node naming `schema_family: x` with no `x` registered parses as declaring no schema.
5. `ManifestNode.optimizer: dict[str, Any] | None` (`pipeline_manifest.py:56`); `_Node` carries `Mapping[str, Any]`
   blocks (`pipeline_parsing.py:296–303`).
6. `_refuse` raises `OperatorInputError` for every layer (`pipeline_parsing.py:82–83`), and `ServedPipeline.over`
   (`pipeline_resolve.py:227`) merges the backend's doc and the operator's BEFORE `parse_pipeline_response`
   (`wiring.py:162–163`, `pipeline_resolve.py:693–694`), so a malformed served declaration stops as the operator's input,
   never `backend_answer_refused`.
7. A dataset's overlay `output_schema` reaches `NodeCall` as written (`pipeline_resolve.py::pipeline_read`, :673–675),
   while `draft_edit.py::NodeOutputEdit` (:81) runs `NodeOutputSchema.authored` (`pipeline_schema.py:361`).
8. `BenchTarget.prompt_delivery` reads the SESSION's params (`node_context.py:410–413`) for potter's `_r_skill_tiers`
   (`layer_state.py:199–203`), while `BenchChildren._delivery` reads the child's (:601–603);
   `children.py:176–178` writes `SKILL_BODY_MAX_LINES = 500 - 5` beside `harbor.py::_write_skill`'s five head lines
   (:550–557) by a comment.
9. `l1_failures.py::_writable` (:65–73) takes `schema.node_param_keys()` by kind, not `param_offers`
   (`l1_wire_schema.py:103`).
10. `EditDraftPatch.prompt_texts` walks every string of `config` (`draft_edit.py:140–142`, `_strings(config)`).
11. `OUTER_PROMPT_FIELDS = ("persona", "task_intent", "instruction", "thinking_style")` (`cells.py:77`), a hand-kept
    list, so an authored arm's `l1_generate.answer_format` reads as `config` and is refused `unknown_param`
    (`children.py:74–76`, `_off_carrier`).
12. `_open_checkin_of` matches `draft.basis == DatasetBasis(dataset=name)` (`ingest.py:128`) and an origin-opened draft
    holds the same basis (`ingest.py:101`).
13. `ArchiveConfig.config_key` is stored beside the `node_configs` it derives from (`archive_row.py:17,20`).

## Owns (defs the chain edits, each with every holder; recount with `git grep -nw <name>`)
- `PipelineNode`'s seven fields: built by `_parsed` alone (`pipeline_parsing.py:474–477`) and written by `narrow` alone
  (`pipeline_schema.py:1313–1320`); every other `model_copy(update={"param_…"})` and dict key in the package writes a
  `NodeSearchNarrowing` or a wire block, untouched. The views keep their names, so readers read unchanged:
  `children.py:50`, `free_tier.py:92,95,159`, `layer_state.py:142`, `pipeline_resolve.py:155,209,736,738`,
  `views/render/primitives.py:261`, `campaign_config.py:512,514,589`; `steps.py:308,315` read an older shape's JSON
  and stay. The one constructor passing a field: `tests/rules/test_pipeline_overlay.py:82` (becomes `params=`). Docs name the wire keys and the views, whose names stay. `NodeSearchNarrowing` (`pipeline_schema.py:980`) is the campaign's served declaration: UNCHANGED.
- `MintLaid.free_tier_overlay` (`free_tier.py::free_tier_overlay` :102–104 builds it; read at
  `pipeline_resolve.py:370,520`, `pipeline_responses.py:574`). `ResolvedRunRecord.model_floors` (`ParamLayers._floors`
  and `_layer`, `pipeline_resolve.py:138–157`; `Resolution.model_floors` :551–557; `mint.py:301`; `session.py:175`
  passes it through; `campaign_store.py:681,694`).
- `ManifestNode.optimizer` (`pipeline_manifest.py:56`; read by `parse_manifest`, `pipeline_parsing.py:318`, and dumped
  whole by `inner/tasks.py::_lever` (:267) into `CellOptimizer.levers`, compared only across seats at `cells.py:157`:
  unedited, guarded by the T script's `levers` lines), `_Node`, `_wire_node`, `_parsed` (`pipeline_parsing.py:296–479`),
  `_registered` (:231; callers :392,395), `_laid` (`layer_fold.py:120–171`).
- `_refuse` (`pipeline_parsing.py:82`, every `_refuse(` in the file), `parse_pipeline_response` (:275; holders
  `wiring.py:33,163`, `pipeline_resolve.py:64,694`, `preflight.py:30,333`, `run_wiring.py:12,142`,
  `scripts/offline_world.py:47,855`, `tests/edges/conftest.py:49,196`), `ServedPipeline.over` (`pipeline_resolve.py:227`;
  `wiring.py:162`, `pipeline_resolve.py:693`, `draft_build.py:195` and `draft_patch.py:161` (these two unchanged)).
- `NodeOutputSchema.authored`, `_EDITABLE_TYPES`, `_every_field_said` (`pipeline_schema.py:361–378`; holder
  `draft_edit.py:81`), `CampaignConfig.pipeline_overlay` (`campaign_config.py:316`), `PipelineRead.dataset_overlay`
  (`run_wiring.py:135`), `pipeline_read` (`pipeline_resolve.py:665–683`).
- `Target.prompt_delivery` (`optimizer_contract.py:333–334`; holders `layer_state.py:201`, `node_context.py:410–413`),
  `BenchChildren._delivery` (`node_context.py:601–603`; callers :538,583,587), `skill_body_failures` (`children.py:181`;
  callers `node_context.py:538,583,587`), `SKILL_BODY_MAX_LINES` (`children.py:178,190,194`), `Connector`'s
  `prompt_delivery` neighbour (`protocol.py:264`), `harbor.py::_write_skill` (:550–557).
- `_writable` (`l1_failures.py:65`); `node_param_keys` (`pipeline_schema.py:1392`) keeps its other holders
  (`children.py:85,95`, `optimizer_contract.py:1095`, `l1_wire_schema.py:107`, `views/render/ansi.py:141`,
  `domain/candidate_diff.py` (4), `domain/value_tree.py` (1)).
- `EditDraftPatch.prompt_texts`, `_strings` (`draft_edit.py:140,145`).
- `OUTER_PROMPT_FIELDS` (`cells.py:77`; holders `cells.py:78,221,228`, `tests/edges/test_inner_tasks.py:21,67`),
  `OptimizerPromptTemplate.RENDER_ORDER` (`optimizer_template.py:25–28`; readers `dispatch/layout.py:38`,
  `pipeline_parsing.py:315`, `optimizer_template.py:62`: unchanged; `cells.py:78` goes).
- `DatasetBasis` (`checkin_draft.py:27`; holders, all valid under a defaulted field: `ingest.py:101,128`,
  `startability.py:151,162`, `pipeline_resolve.py:295`, `pipeline_responses.py:507`, `authored.py:366`,
  `draft_patch.py:61`, `mint.py:580,649`, `tests/edges/test_command_log.py:140`, `tests/edges/test_exhibit.py:111`; only
  `ingest.py:101` changes).
- `ArchiveConfig` (`archive_row.py:13`; the builders passing `config_key=` are `loaders.py:350–351` and
  `tests/factories.py:272–273` (`filed_under`, 112 references, all through it; `StrictModel` forbids the stale keyword);
  `measurement_archive.py:500` builds from `described.model_dump()`, which then carries no key; `:367`'s `model_copy`
  updates `name`/`created_at` only, so a cached key stays true; readers of `entry.config_key` read the property:
  `measurement_archive.py:127,354,373,376`, `sample.py:132,163`, `arm_states.py:84`, `archive_queries.py:133,142`,
  `measurement_log.py:519`, `archive_maintenance.py:263`). `FiledAnswer.config_key` (`archive_row.py:73`) is an
  answer's own and stays.

## Probes (grep counts, before → after)
- **The headline:** `git grep -h "dict\[str, Any\]" -- promptpotter | wc -l` and `git grep -l "dict\[str, Any\]" --
  promptpotter | wc -l` (lines/files): **542/125** at <BASE> (the ledger's 522/126 is stale) → the tip's, measured.
- **Nested bags:** `git grep -hE "(dict|Mapping)\[str, (dict|Mapping)\[str, (Any|object)\]\]" -- promptpotter
  ':!promptpotter/application/maintenance/steps.py' | wc -l` **84 → 77**. Link 2 types seven lines (`free_tier.py:104`,
  `pipeline_resolve.py:145,149,551`, `run_wiring.py:124,153`, `campaign_store.py:681`). The 77 that stand, by class:
  - unrelated JSON (15): `shared/errors.py:50,69,76`, `identity/tokens.py:52,62`, `dbllmbench.py:365`,
    `dspy_module.py:108,151`, `harbor.py:879,1206,1244,1279`, `l1_wire_schema.py:34`, `dispatch/schemas.py:78,151`;
  - a start as sent (7): `lineage.py:32,57`, `campaign_config.py:547,554,617`, `read_params.py:794`, `launch.py:395`;
  - an arm's, a selection's or a declaration's wire document (24): `children.py:25,77,91,200`,
    `node_context.py:504,548`, `optimizer_contract.py:389,404`, `arms.py:106,125`, `command_payloads.py:245`,
    `views/render/candidate.py:23`, `dashboard_rows.py:154`, `opt_search_point.py:303,444`, `spawn.py:115`,
    `optimizer_manifest.py:309,321,892,1174,1177`, `l4/cells.py:92,201`, `pipeline_overlay.py:59`;
  - the fold's raw document (6): `pipeline_params.py:248`, `pipeline_resolve.py:130`, `pipeline_overlay.py:35,100,104`,
    `pipeline_manifest.py:87`;
  - a cell's identity or a wire dump (17): `pipeline_params.py:27,45,151,205,226`, `session.py:106`, `loaders.py:345`,
    `wiring.py:243,245`, `spawn.py:401`, `harbor.py:466`, `n8n.py:97`, `protocol.py:312`, `export.py:127,241`,
    `measurement_archive.py:130,513`;
  - prompt and template documents (8): `authored.py:221,294`, `dataset_access.py:262,271,273,325`,
    `data_root.py:212`, `protocol.py:319`.
- Row 2: `git grep -cE "param_(keys_held|values_narrowed|types|descriptions|allowed_values): " --
  promptpotter/domain/pipeline_schema.py` **6 → 1** (`NodeSearchNarrowing.param_allowed_values`); `git grep -c "class
  ParamFacts" -- promptpotter` 0 → 1.
- Row 1 edges: `git grep -c "else current" -- promptpotter/domain/layer_fold.py` **1 → 0**; `git grep -cE "optimizer:
  dict\[str, Any\]" -- promptpotter/domain/pipeline_manifest.py` **1 → 0**; `git grep -c "Mapping\[str, Any\] | None" --
  promptpotter/domain/pipeline_parsing.py` **1 → 0**; `git grep -c "config_key: str" -- promptpotter/domain/archive_row.py`
  **2 → 1**; `git grep -c "opened_from_origin" -- promptpotter` 0 → ≥3 (the field, its setter, the step).
- Row 3: `git grep -c "InputAuthor.BACKEND" -- promptpotter/domain/pipeline_parsing.py` **0 → 1**.
- Row 4: `git grep -c "NodeOutputSchema.authored" -- promptpotter` **1 → 0**; `git grep -cw authored_output_schema --
  promptpotter` names one def (`optimizer_template.py`) and two holders (`pipeline_params.py`, `draft_edit.py`).
- Row 5: `git grep -c "500 - 5" -- promptpotter` **1 → 0**; in `promptpotter/application/bench/node_context.py`,
  `git grep -c "session.pipeline_params)"` **1 → 0** and `git grep -c "def _delivery"` **1 → 0**.
- Row 6: `git grep -cE "node_param_keys\(\)" -- promptpotter/application/optimizers/potter` **2 → 1**.
- Row 8: `git grep -c "_strings(config)" -- promptpotter/domain/draft_edit.py` **1 → 0**.
- The fork: `git grep -c "OUTER_PROMPT_FIELDS" -- promptpotter tests` **6 → 0**; `git grep -c '"answer_format"' --
  promptpotter/domain/l4/cells.py` **0 → 0**; the leg `potter/l4-authored` red at <BASE>, green at link 6.

## Links
All links: the commit body names its probes; `python scripts/gate.py --changed` once per link; the full gate and
equals-main once, at the tip.

### Link 1: the node's params are one map (row 2) + the draft opener + the archive's key derived (row 1's edges)
**Wrong (at base):** Symptoms 1, 12, 13.
**The decision:**
- `PipelineNode` (`pipeline_schema.py:552`) drops `param_keys`, `param_keys_held`, `prompt_fields_held`,
  `param_values_narrowed`, `param_descriptions`, `param_allowed_values`, `param_types`; it gains
  `params: dict[str, ParamFacts] = Field(default_factory=dict)`. `ParamFacts(FrozenModel)` beside it:
  `json_type: str | None = None`, `description: str | None = None`, `allowed: list[str] | None = None`,
  `open: bool = False`, `held: bool = False`, `narrowed: bool = False`. Views, derived on read and named as today (the
  probe counts `param_x: ` declarations, so a property is no hit): `param_keys = {k | open}`;
  `prompt_fields_held = {k | held and k in self.prompt_fields}`; `param_keys_held = {k | held and k not in
  self.prompt_fields}`; `param_values_narrowed = {k | narrowed}`; `param_descriptions`, `param_allowed_values`,
  `param_types` = each key whose fact is not `None`, to it. `param_row` (:665) reads `self.params.get(key)`.
- `narrow` (:1296) composes `params` in one loop per node, deleting the seven-key `model_copy(update=…)`: `open` by
  SUBSET (where `nv.param_keys` is not `None`, a key it drops turns `open=False, held=True`); `held` by UNION over the
  node's prompt fields named in `nv.prompt_fields_held`; `allowed` REPLACED per key by `nv.param_allowed_values`; then
  `narrowed` set where the replacing list differs, as a set, from the node's prior `allowed` (:1320–1325's rule).
- `_parsed` (`pipeline_parsing.py:325–479`) builds `params` from the dicts it builds the seven from today, over the
  union of `pk`, `descriptions`, `allowed` and `types` (config-only keys included), `open = key in pk`.
- `DatasetBasis` and its setter: Decision 2. `_open_checkin_of`'s equality (`ingest.py:128`) then never matches an
  origin-opened draft, and a plain pick builds the same `DatasetBasis(dataset=…)` it matches.
- `ArchiveConfig.config_key` (`archive_row.py:17`) becomes a `functools.cached_property` returning
  `config_key(self.node_configs)` (a hot read: `_file_of`, `measurement_archive.py:127`, reads it per cell); its keyword
  goes from `loaders.py:351` and `tests/factories.py:273` (with `config_key` from the `:56` import). `archive_row.py` imports `config_key` from `pipeline_schema.py:75`; if that cycles, stop
  this clause only, name the cycle, never move `config_key`. `filed_dump(entry, include=set(ArchiveConfig.model_fields))`
  (`measurement_archive.py:375`) and the index row (:377) then write no key.
- The step (§ The keys L).
**Probes:** Row 2's, `ParamFacts`, `config_key: str`, `opened_from_origin` (§ Probes).
**Gate:** every leg's `requests` unmoved; T not yet run (link 2 on).
**Parity:** the schema is the one engine type read by CLI, `/potter-run`, `embedded_run.py`, REST and the webapp rows
(`NodeConfigParam`, built from `param_row`); `NodeParam`/`NodeConfigParam` (`pipeline_schema.py:695,759`) are unchanged.
**Keys:** L, the translator step. **Stop-if:** (a) the throwaway view check (§ The keys L, Proof) names a differing
node; (b) `build_specs.py` moves a row outside link 1's set.
**Ledger:** strike **`PipelineNode`'s per-key fields…** and the two named edges of **The node document is typed two ways**.

### Link 2: a node document at rest is a `NodeCall`; the declaration's blocks are typed; the fold and the registry refuse (row 1)
**Wrong (at base):** Symptoms 2, 3, 4, 5.
**The decision:**
- `MintLaid.free_tier_overlay: dict[str, NodeCall]` (`run_wiring.py:124`); `free_tier.py::free_tier_overlay` returns
  it; `pipeline_resolve.py:520` and `pipeline_responses.py:574` read it through `laid_calls(…)`, as their neighbours
  read `dataset_overlay`.
- `ResolvedRunRecord.model_floors: dict[str, NodeCall]` (:153); `ParamLayers._floors` returns it and `_layer` dumps it
  with `laid_calls` into the fold (`pipeline_resolve.py:138–157`); `Resolution.model_floors` (:551–557) returns it;
  `mint.py:301` compares `moved_leaves(laid_calls(recorded), laid_calls(running))`; `campaign_store.py:681` is typed so.
- `NodeOptimizerBlock(FrozenModel)` in `pipeline_manifest.py`, `model_config = ConfigDict(extra="ignore")`: `param_keys`,
  `param_types`, `param_descriptions`, `param_allowed_values`, `observation_name`, `observation_mappings`, each typed as
  `_parsed` reads it today (`pipeline_parsing.py:343–390`), no stricter (a value `_parsed` coerces is coerced; a key it
  never reads is ignored, as at base). `ManifestNode.optimizer: NodeOptimizerBlock | None`; `_Node.optimizer:
  NodeOptimizerBlock` and `_Node.config: NodeCall`, built by `_wire_node` through `_built` (refused under
  `nodes.<n>.optimizer` / `.config`) and by `parse_manifest` from the typed manifest; `_parsed` and
  `_infer_param_types` read attributes and `config.laid_keys()`.
- `_laid` (`layer_fold.py:120`): where `lay in (Lay.SUBSET, Lay.UNION)` and `value` is not a list, it raises before the
  branch chain (:143) (a null is already cleared above it) `OperatorInputError(f"`{'.'.join(path)}` lays as a
  {lay.value} and takes a list, not {type(value).__name__}", code="pipeline_config_invalid", details={"path":
  '.'.join(path)})`, as `patch_between` (:206) already refuses in this file; the `else current` (:144) goes. The only
  SUBSET/UNION keys are `NodeSearchNarrowing.param_keys` and `.prompt_fields_held` (`pipeline_schema.py:988–989`), an
  operator's layers. **Stop-if:** a leg or the T proof lays a non-list there: stop THIS clause, name the path.
- `_registered(registry, key, where) -> Mapping[str, Any]`: its callers (:392,395) ask `resolved_key(family, version)`
  first and skip the lookup where no family is named; a named key the registry does not hold is refused (`_refuse`,
  `code="pipeline_config_invalid"`, `node=`, `family=`). **Stop-if:** the T proof, `definitions-open` or a leg names an
  unregistered family: stop THIS clause only, report the names.
**Probes:** nested bags 84 → 77; `else current`, `optimizer: dict[str, Any]`, `Mapping[str, Any] | None` (§ Probes);
the T proof empty, its `levers/<name>` lines included (a `levers` diff stops the `NodeOptimizerBlock` clause only, named).
**Gate:** every leg's `requests` unmoved.
**Parity:** engine-level: every door reads the same resolution and manifest; no served type moves (§ The keys B).
**Keys:** L, one empty step, rows as § The keys names. **Ledger:** strike **The node document is typed two ways**.

### Link 3: the served layer is parsed alone before the fold, so a refusal names its author (row 3)
**Wrong (at base):** Symptom 6.
**The decision:**
- `_refuse(message, *, author: InputAuthor, **details)` raises `REFUSED_BY[author]` (`errors.py:512`); `_parsed` and
  its helpers take the author their door was given; `refuse_unreached_prompts`, `refuse_unplaced_variables`,
  `refuse_unowned_models` (`pipeline_parsing.py:498–531`, a dataset's checks) pass `InputAuthor.OPERATOR`.
- `parse_pipeline_response(data) -> PipelineSchema` keeps its name and return: the served door, author
  `InputAuthor.BACKEND`. Its holders keep their calls: `preflight.py:333` (a connector's declaration alone),
  `run_wiring.py:142` (`PipelineRead.declared_schema`, the filed declaration re-read), `scripts/offline_world.py:855`,
  `tests/edges/conftest.py:196`.
- `parse_dataset_declaration(data) -> PipelineSchema` is the one new door, the same parse under `InputAuthor.OPERATOR`.
  `parse_manifest` (`pipeline_parsing.py:313`), the third door, passes `InputAuthor.OPERATOR`, as at base.
- `ServedPipeline.declared(local) -> tuple[dict[str, Any], PipelineSchema]` beside `over` (`pipeline_resolve.py:227`):
  parses `self.doc` alone through `parse_pipeline_response` (skipped where `doc is None`: the whole declaration is then
  the operator's), then parses `self.over(local)` through `parse_dataset_declaration`, and returns both. The served
  layer parsed clean alone, so a refusal of the fold is the operator's layer's. `wiring.py:162–163` and
  `merge_outside_run` (`pipeline_resolve.py:693–694`) call it; `over` and `merge_node_blocks` stay (`draft_build.py:195`,
  `draft_patch.py:161` read the fold raw). `PipelineRead.declaration` stays the raw filed document.
**Stop-if:** a shipped definition whose served doc refuses alone where its fold parsed at <BASE> (a `refused` line in
the T proof, or a leg): stop the link, name the connector.
**Probes:** `InputAuthor.BACKEND` 0 → 1. **Re-test:** in a scratch home with a stand-in `ServedPipeline(doc=…)`, a
malformed served declaration (`nodes` a list; a node `type` that is no kind) stops `backend_answer_refused`, a malformed
dataset block stops `input_refused`: print both stop reasons. T proof empty.
**Parity:** the parse is the engine's (run init, the CLI/REST preflight, the check-in); the webapp shows the stop's
served code and reason as today. **Keys:** none. **Ledger:** strike **One declaration mixes the backend's layer and
the operator's**.

### Link 4: an operator's laid output contract is closed where its `NodeCall` is validated (row 4)
**Wrong (at base):** Symptom 7.
**The decision:**
- The rule moves below both its users: `NodeOutputSchema.authored`, `_EDITABLE_TYPES` and `_every_field_said`
  (`pipeline_schema.py:361–378`) become `authored_output_schema(schema)` in `optimizer_template.py`, beside
  `wire_closed` (:94) (`pipeline_schema.py` imports `pipeline_params.py`, so `pipeline_params.py` cannot import it from
  there; `optimizer_template.py` imports neither).
- `pipeline_params.py` declares `OperatorCall = Annotated[NodeCall, AfterValidator(_closed_contract)]`, where
  `_closed_contract(call)` returns the call with an `output_schema` extra passed through `authored_output_schema` (a
  call without one, unchanged). `CampaignConfig.pipeline_overlay` (`campaign_config.py:316`) and
  `PipelineRead.dataset_overlay` (`run_wiring.py:135`) take `OperatorCall`; `pipeline_read`'s per-node parse
  (`pipeline_resolve.py:673–675`) validates `OperatorCall` inside its `try`: a contract the rule can close is laid
  closed, and an open map or an uneditable type is refused under its path (`pipeline_config_invalid`). A backend's served config and `PipelineParams.nodes` keep `output_schema` an open
  extra (a backend owns its contract).
- `NodeOutputEdit.output_schema` (`draft_edit.py:81`) keeps `AfterValidator(_bounded_schema)` first, then
  `AfterValidator(authored_output_schema)`.
**Probes:** Row 4's (§ Probes). **Re-test:** a check-in draft whose overlay spells the bare schema
(`{"type": "object", "properties": {"answer": {"type": "string"}}}`) reaches `NodeCall` with `required: ["answer"]` and
`additionalProperties: false`: print it. **T:** justlogic's contract (`justlogic/family.yaml:41–58`) is already closed
(every property required, `additionalProperties: false`); any T diff stops this link, naming the dataset.
**Parity:** the webapp edits a contract through `NodeOutputEdit` alone (`webapp/components/node-surface/NodeSurface.tsx:93–96`) and reads an
overlay's back through `lib/derivations/node-config.ts:54`: neither is edited; no generated type moves.
**Keys:** none (a validator is no schema; `build_specs.py` moving a row stops the link, named). Stored overlays the rule
would rewrite on read are the lander's check. **Ledger:** strike **An output contract laid in a dataset's overlay…**.

### Link 5: small point rows (rows 5, 6, 8)
**Wrong (at base):** Symptoms 8, 9, 10.
**The decision:**
- Row 5: the face's `Target.prompt_delivery` (`optimizer_contract.py:333–334`) becomes the method
  `prompt_delivery(individual: OptSearchPoint) -> Delivery`. It is defined once, on `node_context.py::_BenchRead`
  (:212), as `connector.prompt_delivery(individual.pipeline_params)`; `BenchTarget.prompt_delivery` (:410–413) and
  `BenchChildren._delivery` (:601–603) go, and `BenchChildren`'s three reads (:538,583,587) call it. Potter's
  `_r_skill_tiers` (`layer_state.py:201`) reads `b.target.prompt_delivery(b.lineage.parent)`: the parent it proposes
  from (`dispatch/facade.py:325`); the member imports no connector (`application/CLAUDE.md`, `_MEMBER_FENCE`). Harbor adds
  `SKILL_FILE_MAX_LINES = 500` (the spec's `SKILL.md` limit) and `_SKILL_HEAD`, the tuple of the five lines
  `_write_skill` (:550–557) writes above the body (`---`, `name: …`, `description: …`, `---`, blank), and builds the
  file from it byte-for-byte as today. `Connector.prompt_body_max_lines: int | None = None` (beside `protocol.py:264`;
  `None`: the connector bounds no body), set by harbor to `SKILL_FILE_MAX_LINES - len(_SKILL_HEAD)`;
  `skill_body_failures` (`children.py:181`) takes that bound from its callers; `SKILL_BODY_MAX_LINES` goes.
- Row 6: `l1_failures.py::_writable` (:65) reads `param_offers(schema, schema_field_rename=b.generate.schema_field_rename)`
  (`l1_wire_schema.py:103`), as `catalogues.py:67` does (the panel names what the wire offers this run), per node, its
  keys a node's `ParamOffer`s of a plain kind; a key with an empty menu or a locked lever is no longer
  named writable (the ledger row's gate: potter's requests, the operator's word). `node_param_keys` keeps its other
  holders (§ Owns).
- Row 8: `EditDraftPatch.prompt_texts` (`draft_edit.py:140`) reads `origin_prompts` and, of each
  `config.optimization.nodes.<n>.config`, the string values under `PROMPT_FIELDS` keys alone (the keys
  `pipeline_manifest.py::prompt_edits`, :19–21, reads); the `_strings(config)` walk goes.
**Probes:** Rows 5, 6, 8 (§ Probes). **Re-tests:** a child steering `skill_delivery` reads its own channel; a version
whose text matches only a model id is refused (`opt_search_point.py::CarriesSnippetVersions._versions_ride_their_edit`,
:152–158): run both in a scratch.
**Parity:** engine-level; the potter prompt is every entry point's; the CLI and webapp read the same refusal text.
**Keys:** requests move as § The keys names; P at the tip. **Ledger:** strike **A skill's channel…**, **Potter's failure
panel…**, **A draft patch's versions…**.

### Link 6: an outer's levers are the inner node's own prompt fields; the operator's arm may write `l1_generate.answer_format` (the decided fork)
**Wrong (at base):** Symptom 11.
**The decision:**
- `optimizer_template.py` names `INJECTED_FIELD = "problem_description"` once (the field carrying the round's changing
  injection, rendered last) and builds `RENDER_ORDER` (:25–28) from it.
- `cells.py`: `OUTER_PROMPT_FIELDS` and its assert (:75–78) go. The synthesized outer llm node (`InnerCells.pipeline`,
  :193–233) declares `prompt_info.fields` as the inner node's own `prompt_fields` (`parse_manifest` lays
  `RENDER_ORDER`, `pipeline_parsing.py:315`) less `INJECTED_FIELD`, and its `start` (:218–222) keeps the same fields.
  The answer_format field joins through the inner node's declaration, never a literal.
- The path this opens, read in code: `carried_writes` admits the operator's write to a held prompt field (`children.py:50`,
  `writer != "operator"`); `InnerCells.own` keeps an edit that differs from the template; `resolved_overrides`
  (`optimizer_manifest.py:1174`) keeps a non-lever key; `spawn.py::arm_layer` (:207–210) lays it into the inner
  `optimization.nodes.l1_generate.config`; `checked_call` admits a prompt field on a prompt node and `prompt_edits` lays
  it over the template, so the inner `l1_generate` sends it. Potter's `l1_generate.answer_format` holds no `{{…}}` token
  (`assets/optimizers/potter/pipeline.yaml:253–262`), so an edit severs no port.
- `answer_format` is the one field a scorer's reply form takes (`pipeline_schema.py:510`, `REPLY_FORM_FIELD`): an outer
  whose scorer declares a form has it laid on its scored node (`pipeline_resolve.py::laid_reply_form`, :337, which now
  finds the field there), and that node refuses the field (`PipelineNode.taking`, `pipeline_schema.py:612`) as any node
  does. `promptpotter-self` scores `held_out_lift` and declares no form; say so in the report, never route around it.
- **The proposer still never writes it.** `bundle.py::l1_target_schema` (:172–184) holds `L1_HELD_PROMPT_FIELDS`
  (`answer_format`, :115) on every prompt node of the target L1 reads; at an L4 outer that target is the inner
  optimizer's nodes, so the outer's L1 is refused `forbidden_axis` there. Potter's `CLAUDE.md:19` ("L1 never writes
  `answer_format`") binds the proposer, whatever its target: add one clause, "an operator's authored arm may (an L4
  outer's, on the inner node)". Edit the roadmap entry (`roadmap.md:55`) to DONE.
- `tests/edges/test_inner_tasks.py:21,67` re-points to `INJECTED_FIELD` (loop over `RENDER_ORDER` less it); its
  assertions hold (the added field carries no placeholder).
**Probes:** the fork's (§ Probes). **The proof is h21's leg `potter/l4-authored`** (`authored_arm_measured_inner`): red at
<BASE>, green here; run the offline run's journeys for it and print the verdict.
**Parity:** an authored arm is `SubmitArmsPayload` at every door (REST `commands/submit-arms`, the CLI's submit verb,
`embedded_run.py`'s gate answer, `/potter-self`'s AUTHORED MODE, the webapp's Steer & fork panel), all through
`carried_writes`; the webapp renders an outer node's fields from the served `prompt_info.fields` (no hard-coded list:
`git grep -n thinking_style -- webapp ':!webapp/lib/served-values.generated.ts' ':!webapp/lib/api/types.generated.ts'`
is empty), so no TS file moves.
**Keys:** T for L4 OUTER cells (Decision 1); requests as § The keys names; P at the tip. **Ledger:** the roadmap fork
**R21 — an authored arm cannot reach `l1_generate.answer_format`** moves to a DONE line with its Re-test.

### Link 7: close the ledger
Edit `code-debt-cleanup.md`: strike the closed rows by title; R21's table row (:44) and section heading stay
**PARTLY** with row 7 the one open row (Decision 4), their probes set to the measured end state (the headline `dict[str, Any]`
lines/files at the tip's measured count; the nested bags at 77); `roadmap.md:55` as link 6 left it. Rebaseline `complexity_ledger.py` ONLY in this commit (`python
scripts/complexity_ledger.py --rebaseline`); report lines as +added / −deleted (`git diff --shortstat <BASE> HEAD --
promptpotter tests webapp`), never net alone.

## Not in this chain
- Row 7 (Decision 4). The as-sent carriers and the out class (§ The node document's carriers).
- `PipelineRead.declaration` (the backend's filed wire document) and `ManifestNode.member_data` (**R10**'s).
- R23's two rows; R24's served-but-unread fields; the offline legs, journeys and gate (the holdout).
- `prompt_info`'s `extra="ignore"` parse (`pipeline_schema.py:385`): the backend owns that sub-object.
- The two § Nits rows tagged (R21) (`is NodeKind.LLM` 5 → 1; `token_bound_of_bytes`): neither is a § R21 row and each
  spans files outside the set (`inner/tasks.py`, `optimizer_manifest.py`, `infrastructure/llm/base.py`); they stand.

## Shared with running chains
r21 edits no holdout file. `tests/edges/test_inner_tasks.py` (link 6, :21,67) is the one file shared with h29b.
`behaviour_keys.json` and `estimator_corpus.json` are generated: one that conflicts at landing is regenerated, never
hand-merged. r10 follows r21.

## Lander's checks (on the desk, before landing; never the runner's)
1. `python -m promptpotter land-data --dry-run` on a copy of the desk home, walked twice: link 1's step counts
   `fold_basis` lines, drafts and archive configs and index lines, and refuses nothing (a refusal names Decision 2's
   unacked or doubly-opened draft, or Decision 3's key that differs: the operator decides; a second shape is never the
   answer); link 2's empty step loads every stored manifest and resolved run.
2. Link 4: each stored operator overlay `output_schema` (each resolved run's `read.dataset_overlay`, each campaign
   declaration's and each draft's `pipeline_overlay`) equals `authored_output_schema(itself)`: print the count checked
   and the count that differ; one that differs holds the landing for the operator.
3. Decision 1: per campaign whose dataset starts `promptpotter-self/`, its id and its cycles' `"record_type":"sample_scored"`
   line count (the outer cells a fresh campaign re-measures), the command printed beside the number; "none" where there
   is none, never 0 for an unread store.

## Report (`report.md`, pushed to `out/r21-report`, in common.md's form)
**The 400 words:** first line a checklist, each item `run` or `NOT RUN: <why>`: (1) the T script diff at every link from
2 on; (2) the step walked twice on the step homes, and the view check; (3) `authored_arm_applied` through links 1–5 and
`authored_arm_measured_inner` at link 6; (4) equals-main at the tip; (5) any stopped link and its green prefix. Then per
link its commit, +added / −deleted under `promptpotter/` and in test code (`git diff --shortstat`), `test_lines` and
`test_facts` before → after, and its probes before → after; the landing key old → new at each step (links 1, 2);
potter's behaviour key old → new and each other built-in's; Decisions 1 to 4 as taken.
**Appendices (no limit):** "Rows closed" (bold titles); "Standing under R21" (row 7, any stopped `_registered`,
`NodeOptimizerBlock` or archive-key clause, the reply-form note of link 6) in place of common.md's "Rows to file";
"Symptoms"; then each moved `landing_key.json` row's old → new digest, the T script's diff, link 3's two stop reasons,
link 4's printed schema, the equals-main verdict per leg and the legs whose requests moved, by link, the base sha with
`git log -1 --format=%cd origin/main`, and the lander's checks listed as owed.

## CHANGELOG (`### Changed`, plain words; `CHANGELOG.md` under `[Unreleased]`)
- **A hand-written arm can now edit an optimizer's `answer_format`**: an arm you submit for a self-optimization run may
  change the output-format text of the inner optimizer's `l1_generate` node, where it was refused as an unknown param.
  **Self-optimization campaigns you already ran can no longer be resumed; start a fresh one.** (Link 6.)
- **A malformed pipeline declaration from a backend is reported as the backend's, not as your input**: the run stops as a
  refused backend answer and says which node and field. (Link 3.)
- **A node setting that names a schema or prompt family nothing registers is refused, and so is a narrowing that gives a
  list-only key a non-list**: both were ignored before; the refusal names the node and the key. (Link 2.)
- **A dataset's or a campaign's output schema is closed the way a check-in's is**: every field required and every object
  closed; an open map is refused where it was kept as written. (Link 4.)
- **Opening a dataset from the picker no longer reopens a check-in you opened from an origin**: such a draft stays its own,
  including drafts opened before this update, which the update tells apart from the record of how each was opened.
  (Link 1.)
- **A draft's snippet version is checked against the prompt text alone**: a version whose text matched only a model id or
  another config value is refused. (Link 5.)
- **Potter's failure panel names only the keys it may write**: a key with no menu or a locked lever is no longer listed
  as fixable. (Link 5.)

## Symptoms demand
A smell you saw in a file the link owns is fixed there and named in that link's commit-body bullet "smells fixed"; one
that does not fit, and every smell in a file you do not own, is one line of the report's "Symptoms" appendix
(`file:line`, symptom, suspected root), never a ledger row (§ House rules 1).
