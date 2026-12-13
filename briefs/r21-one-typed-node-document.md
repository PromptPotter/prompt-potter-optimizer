# r21: one typed node document, parsed layer by layer, its knobs a view on it; an authored arm may edit `l1_generate.answer_format`

## House rules
**Model: Sonnet.** **BASE: <BASE>** (the orchestrator fills it). Every `file:line` and count below was read at
`cc20e96e4`, release/next's tip when this was planned: recount each at your base, and cite ledger rows by their bold
title. `briefs/common.md` binds you; where it differs, this brief wins. **It differs:** (1) you file NO ledger row and
no "rows to file": what you cannot close stops that link on a pushed green prefix and is said in the report, under
R21; (2) you delete only the facts a link's census lists, never one you meet; (3) no xdist, no WSL gate; the
co-author line names the model you run as.
**NOT LANDED:** `git log --oneline --grep "r21" origin/release/next` prints nothing.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r21 <BASE>`; if `origin/wip/r21` exists, continue from it
instead (common.md § successor). A resume brief is `r21b`; there is no a-b split by rows (§ Why one chain).
**WAITS-ON (content checks on your base; a false one stops you):**
- **R23 stays out of this chain** (no R23 chain exists; its two rows stand): you never edit `wiring.py`'s `two_valued_observations=session` line (`git grep -c "two_valued_observations=session" -- promptpotter/application/initialization/wiring.py` prints the same number at your tip as at your base), nor `scripts/gatehouse/definitions_open.py`, nor `connectors/protocol.py::serves_pipeline`. Neither R23 row is closed by one edit in a file r21 owns (the first is the backend repo's schema, the second a model change: a resume binds the draw's reading), so you leave both and say nothing more of them.
- the read half stands: `git grep -c "class NodeCall(_LaidDocument)" -- promptpotter/domain/pipeline_params.py` prints 1 and `git grep -c "def fold_layers" -- promptpotter/domain/layer_fold.py` prints 1.
- **h21 landed or frozen** (its own brief, `h21-authored-arm-edits.md`; it lands AFTER h29 and h31e and BEFORE r21): `git fetch origin scn/r21` succeeds, and your base contains it or you base on it (the orchestrator says which in the prompt). If neither, STOP and say so.
- the landing key you leave is `2fe054c24283340f` (`promptpotter/infrastructure/landing_key.json` `key`; it is the `enters` of the last `Step` at `steps.py:2386`); if `STEPS`' last `enters` moved on `origin/release/next` since your base, stop and say so.
- **Every link ends the same way:** `python scripts/gate.py --changed` green, one commit (the link's body names its probes), `git push origin arc/r21:refs/heads/wip/r21`. A resume brief `r21b` therefore starts at the first link `origin/wip/r21` lacks (`git log --oneline origin/wip/r21` names each link's commit by its `r21 link N` subject: use that subject).

**ROOT (R21):** one typed node document, parsed layer by layer (dataset/pipeline file, overlay, authored arm, run
knobs); knobs are a view on it. **ROWS IT CLOSES** (ledger § R21, `code-debt-cleanup.md:357–416`), every one, whole:
1. **The node document is typed two ways** (with its two named edges: `_open_checkin_of`, `ArchiveConfig.config_key`);
2. **`PipelineNode`'s per-key fields are the parse-side copy of the knob table**;
3. **One declaration mixes the backend's layer and the operator's**;
4. **An output contract laid in a dataset's overlay is frozen open; an authored one closed**;
5. **A skill's channel is read off the session, not the child**;
6. **Potter's failure panel lists keys the wire withholds**;
7. **An inner seat's selection refusal is typed the operator's**;
8. **A draft patch's versions are checked against every config string**;
and the roadmap's decided fork **R21 — an authored arm cannot reach `l1_generate.answer_format`** (`roadmap.md:55`,
DECIDED 2026-12-11: the operator seat may write the output contract's prose; its Re-test: an arm editing it measures).
R21's table row (`code-debt-cleanup.md:44`) goes DONE with its section; the heading's probe is struck to zero rows.
**FILE SET (every file the chain may edit; any other is a cut):**
- domain: `domain/pipeline_schema.py`, `pipeline_parsing.py`, `pipeline_overlay.py`, `layer_fold.py`, `pipeline_params.py`,
  `pipeline_manifest.py`, `campaign_config.py`, `arms.py`, `opt_search_point.py`, `command_payloads.py`,
  `dashboard_rows.py`, `export.py`, `draft_edit.py`, `checkin_draft.py`, `archive_row.py`, `l4/cells.py`,
  `records/lineage.py`, `records/run_wiring.py`; `shared/errors.py` only if a refusal's type needs a name (it does not
  at base: `OperatorInputError`, `OptimizerOutputError`, `BackendAnswerError` exist, `errors.py:500–513`).
- application: `bench/children.py`, `bench/node_context.py`, `datasets/authored.py`, `datasets/loaders.py`,
  `datasets/ingest.py`, `datasets/draft_patch.py`, `datasets/draft_build.py`, `datasets/draft_campaign.py`, `free_tier.py`,
  `initialization/wiring.py`, `initialization/mint.py`, `inner/spawn.py`, `inner/tasks.py`, `optimizer_contract.py`,
  `optimizer_manifest.py`, `pipeline_resolve.py`, `preflight.py`, `read_params.py`, `session.py`,
  `views/render/candidate.py`, `maintenance/steps.py`, `optimizers/potter/dispatch/bundle.py`,
  `optimizers/potter/dispatch/injections/l1_failures.py`, `optimizers/potter/dispatch/injections/layer_state.py`,
  `optimizers/potter/dispatch/l1_wire_schema.py`.
- connectors/infrastructure/presentation: `connectors/protocol.py`, `connectors/harbor.py`, `connectors/n8n.py`,
  `infrastructure/store/dataset_access.py`, `infrastructure/store/measurement_archive.py`,
  `infrastructure/store/campaign_store.py`, `infrastructure/data_root.py`, `presentation/cli/commands/launch.py`.
- docs and generated, in the commit of the code they describe: `docs/specs/code-debt-cleanup.md`, `docs/specs/roadmap.md`,
  `promptpotter/application/optimizers/potter/CLAUDE.md`, the `CLAUDE.md` of a layer a link edits, `CHANGELOG.md`;
  generated: `promptpotter/infrastructure/landing_key.json`, `docs/specs/data-root.generated.json`,
  `docs/specs/openapi.generated.json` (`python scripts/build_specs.py`), `promptpotter/presentation/api/served_contract.py`
  and `webapp/lib/api/types.generated.ts` (`python scripts/build_ts_types.py`: only link 2 moves them, § The keys B),
  `webapp/lib/served-values.generated.ts` (regenerated by the gate's `served-values` check, only if link 6 moves a served
  prompt), `promptpotter/assets/behaviour_keys.json`, `promptpotter/assets/estimator_corpus.json`,
  `complexity_ledger.py::BASELINE` rows. No hand-written `webapp/` file is edited by this chain (§ Parity of links 2, 4, 7).
- tests: only the facts a link's census lists (`tests/rules/test_pipeline_overlay.py:82` builds `PipelineNode(param_types=…)`;
  `tests/edges/test_inner_tasks.py:67` reads `OUTER_PROMPT_FIELDS`; `tests/edges/test_step_homes.py` walks the step homes).
**THE BAR:** readability first. Every decision is made below; where the tree contradicts one, stop that link on the
green prefix and say which, never redesign. **No paid call.**

## Why one chain (not r21a / r21b)
The rows cannot split by disjoint file sets. Row 1's `dict[str, dict[str, Any]]` sites sit in the files of every other
row (`pipeline_resolve.py` rows 1, 2, 3; `spawn.py`, `optimizer_manifest.py` rows 1, 7; `children.py` rows 1, 2, 5;
`harbor.py`, `protocol.py` rows 1, 5; `authored.py` rows 1, 3, 4). Cutting the small rows (5, 6, 7, 8) out as r21a leaves
row 1's sites in their files for r21b, which then cannot reach its zero probe; two chains would also move potter's key
twice. The size is carried by links: each ends green, a stop leaves a pushed prefix, and the remainder is `r21b`'s
resume brief, never a re-plan. Keys are one root's: L moves at link 1 (the translator) and again, as an empty step, at each
typing link whose `build_specs.py` run says so (link 2; link 3 if it does; § The keys), P moves once (at the tip).

## Decisions (all taken by the operator; the report names each as taken)
1. **The answer_format link voids existing L4 outer campaigns' banked outer cells.** `OUTER_PROMPT_FIELDS` gains
   `answer_format` (`domain/l4/cells.py:77`), so every L4 outer dataset's synthesized pipeline declares one more prompt
   field and its origin prompts hold the inner node's `answer_format` text: an existing L4 outer campaign's origin
   reads as drifted on resume and its banked OUTER cells are not reused. INNER cells are unmoved (`cell_key`,
   `cells.py:64`, hashes the inner root cycle, rounds and treatment digest; an unedited `answer_format` leaves all
   three). **DECIDED by the operator: accepted, a key move never defers a root.** The report names the voided cells BY
   COUNT: on the copy of a real home, per campaign whose dataset name starts `promptpotter-self/` (an L4 outer), its id and
   the number of `"record_type":"sample_scored"` lines in its cycles' `.runtime/cycle_events.jsonl` (the outer cells its
   next resume would re-measure), with the one command you ran printed beside the number (e.g. `grep -c
   '"record_type":"sample_scored"' <each ledger>`), and a CHANGELOG line says so plainly (§ CHANGELOG, first bullet). If
   there is no copy of a real home, or no such campaign, say "none on the copy" or "unknown"; never write 0 for an unread
   store.
2. **A draft's `opened_from_origin` is DERIVED by the landing step from what is on disk beside the draft, never guessed** (operator,
   2026-12-13: CLAUDE.md "a file a step cannot translate refuses the landing, named; no guessing and no second shape").
   `DatasetBasis` gains `opened_from_origin: str | None = None` (the origin campaign id it was opened from; the name is
   free at base, `git grep -c opened_from` is 0, and `origin` alone already names a dataset's prompt block and the
   campaign root, so it is no field name here). Every draft is opened
   through one door, the command log (`.workspace/commands.jsonl` of its workspace; `draft_from_origin` is reached only by
   `open-origin-draft`, `campaign_acts.py:107`), and that log files a `command` line (`kind`, `payload.origin_id`) and its
   `command_ack` (`effect.kind == "draft_opened"`, `effect.draft_id`, `command_ack.command_id`). The step joins them
   (§ The keys, the translator): a `dataset`-basis draft whose opener is `open-origin-draft` gets `basis.opened_from_origin =
   payload.origin_id`; whose opener is `open-dataset-draft` keeps `opened_from_origin: null`; an `upload`-basis draft is untouched. A
   `dataset`-basis draft that NO applied `draft_opened` ack names refuses the landing, named (`StepRefusedError`, the
   draft's path): the step never picks a side. **Stop-if:** the real-home copy holds such a draft: stop link 1 and report
   its path (the operator then decides; a second shape is never the answer).
3. **`ArchiveConfig.config_key` is derived, not stored** (link 1's archive clause; operator-decided): the step drops the
   stored key from each `measurements/configs/<key>.json` whose stored key equals its file name (`ArchiveFile.CONFIG.key_of`,
   the way `steps.py:1190` reads it) and from each `index.jsonl` line, and refuses the landing, named, on one that
   differs. On the copy of a real home you ALSO run a throwaway check (not committed) that `stored key ==
   config_key(node_configs)` (`pipeline_schema.py:75`, over the file's `node_configs` read as a `NodeChain`) for every
   config file and index line; any one that differs STOPS THIS CLAUSE ONLY: the real-home copy then still holds the
   field, the row's edge stands, and the report names it under R21; the rest of link 1 lands. With no real-home copy the
   clause lands on the step's refusal alone and the first report line says the check was not run.

## Proof, tests and the holdout
- **No link adds a test function** (the one named exception: § Link 7's fallback fact, only where the orchestrator says
  h21 landed without its L4 leg). The legs are the test: the whole offline run, `equals-main` (`gate.py --against
  <BASE>`), `definitions-open`, the step homes (`tests/edges/test_step_homes.py`: its oldest home walks every step, so the
  new step's `fold_basis` translator must count there, and the second walk must count nothing) and h21's two invariants
  (above). A link proves itself by its probes, `gate.py --changed`, and those.
- **The holdout is not yours.** You never edit `scripts/offline_run.py`, `scripts/offline_world.py`,
  `tests/journeys/`, `scripts/gate.py`, `scripts/gatehouse/`. **No re-point hunk is expected:** the offline world builds
  wire DICTS (`offline_world.py:307–346`: `optimizer.param_keys`, `param_types`, `param_allowed_values`) and the one
  call it makes is `node.param_keys` (`offline_run.py:919`), which stays a derived property of `PipelineNode` (link 1).
  If a hunk is needed there, STOP that link and report; the lander checks `git diff <h21's branch> <arc> -- tests/journeys
  scripts/offline_run.py scripts/offline_world.py scripts/gatehouse scripts/gate.py` is empty.
- **h21** (`h21-authored-arm-edits.md`, its own chain) judges the one behaviour no leg reaches at base: an authored arm
  editing a node's prompt field and overlay key is measured (leg `potter/authored-arm`, invariant
  `authored_arm_applied`: GREEN at base, guards links 2 to 4), and an L4 outer's authored arm editing
  `l1_generate.answer_format` is measured (leg `potter/l4-authored`, invariant `authored_arm_measured_inner`: RED at base with the
  `unknown_param` refusal, GREEN at link 7). Do not edit them; they turn green when your link is right. **If h21 landed
  without its second leg** (its brief's fallback: the L4 fixture would not hold the outer's gate; the orchestrator's prompt
  says which case you are in), link 7 is proved by the ONE edge fact § Link 7's Probes names, and by nothing else new.
  This is the only test function this chain may add.
- **The key proof (T), a throwaway script you do not commit** (§ The keys): config keys over every shipped dataset and
  optimizer, base against tip, byte-equal.
- **At the tip:** the full gate, then `gate.py --against <BASE>`: landing key moved as § The keys says (link 1's
  translator step, then each empty step of links 2 and 3: name each old → new) and nothing else of it; `potter`'s key moved (P) and every other built-in's key, estimator, `WORLD`, treatment digest and every
  leg's round decisions and requests UNMOVED but where link 6's and link 7's behaviour moves them (§ The keys names
  them; potter's L1 request bytes move where a failure panel lists fewer keys, link 6). Say each leg's verdict.

## Order
Census (no commit), then links 1 to 8 (each ends green on `--changed`; a stop leaves a green pushed prefix).
Link 1 first: it moves the key and the order of everything after it reads the new `PipelineNode`. Link 2 is the bulk.

## The keys
- **L (landing key): link 1's step is the translator; link 2 adds an empty step (and link 3 only if `build_specs.py`
  moves the key) (below).** Link 1: `Step("2fe054c24283340f", <build_specs.py's
  key>, "r21: a node's params are one map; a draft names its opener; a config's key is derived", _params_are_one_map)`
  appended after `steps.py:2386`'s `Step` (its `enters` is today's key; the new Step LEAVES it), the translator
  `_params_are_one_map` defined after `_bench_read_is_one_sum` (`steps.py:2219`) and before `STEPS` (`:2244`), where
  `_LEDGER` (`:1761`), `_ledgers` (`:43`), `_mend_lines` (`:148`), `_mend_drafts` (`:260`) and `_WORKSPACES` (`:35`) are all
  in scope; `_drift_reads_the_laid_floor` (`:323`) is the precedent that reads `fold_basis` lines'
  `basis.chain.declared_nodes` (of an OLDER shape: it stays untouched). Run `python scripts/build_specs.py` after
  link 1's code and BEFORE the step; `git diff <BASE> -- promptpotter/infrastructure/landing_key.json` must move `key` and
  ONLY the `kinds` rows `cycle ledger` and `draft ledger` (both read `cycle_events.jsonl` through one adapter, so both
  hold `FoldBasisRecord`), `draft` (`DatasetBasis.opened_from_origin`) and, only if Decision 3's clause lands, `archive config` and
  `archive index` (the index's rows are `ArchiveEntry`).
  Any other row moving at link 1 (`commands`, `members`, the command log, the workspace ledger, a round file, an
  export) stops the link: name it.
  **L MOVES AGAIN at the typing links, one empty `Step` each (verified at `cc20e96e4`: `dict[str, dict[str, Any]]` and
  `dict[str, NodeCall]` generate different JSON schema, the second a `$defs`/`$ref` to a `NodeCall` component, and
  `scripts/build_specs.py:96–104,130` hashes each command's payload schema and each row's schema; a typed carrier is
  never pinned to the old inline schema, that would be a label over the shape).** After link 2's code (and link 3's) run
  `python scripts/build_specs.py`: where `promptpotter/infrastructure/landing_key.json` moved, append ONE `Step(<the key
  the tree leaves>, <the new one>, "r21 link N: <what is typed>")` with `translate=None`, naming each moved row in the
  commit body. Expected at link 2: the `commands` rows whose payload holds an overlay (`submit-arms`, `start-run`, and the
  others `git diff` shows) and the `kinds` rows `cycle ledger`, `draft ledger`, `draft` (a `CycleStart` or an arm's
  overlay), and any `kinds` row reaching `ManifestNode` (`data-root.generated.json:3322,4964` hold it; link 2 types its
  `optimizer` block). Link 3 types parse models no row holds: expected to move none. **A step is empty only if the data loads unchanged**: on the step homes
  (`tests/edges/test_step_homes.py`, which walks the new step) AND on the copy of a real home with `python -m promptpotter
  land-data --dry-run` printing no refusal (every stored overlay, arm and manifest then validates under its typed
  shape); a file that refuses is NOT translated by guess: stop that link and name the file and the key. Links 4 to 7
  move no row (a validator and values are not a schema): a link that moves one stops, named.
  - **The translator: a pure translator from the shapes the left key wrote, one function, three file kinds** (it
    imports no engine model of the new shape: it reads and writes plain JSON, as every other step does):
    1. **`fold_basis` lines** (every `cycle_events.jsonl` of `_ledgers(tree, _LEDGER)`: a campaign's cycles, a draft's
       own ledger, an `.inner/*/*` tree's; use `_mend_lines(tree, _LEDGER, …)`): each `basis.chain.declared_nodes[i]` is
       rewritten from `param_keys`, `param_keys_held`, `prompt_fields_held`, `param_values_narrowed`, `param_types`,
       `param_descriptions`, `param_allowed_values` to `params: {key: {json_type, description, allowed, open, held,
       narrowed}}` over the UNION of those seven's keys: `open = key in param_keys`, `held = key in param_keys_held |
       prompt_fields_held`, `narrowed = key in param_values_narrowed`, `json_type = param_types.get(key)`,
       `description = param_descriptions.get(key, "")`, `allowed = param_allowed_values.get(key)`; the seven are then
       removed. A line already holding `params` stands (a second walk counts nothing). A node holding a key outside the
       seven's shapes, or a `params` beside any of the seven, refuses the landing, named (`StepRefusedError`).
       Other holders of a serialized `PipelineNode` on disk: none (the census: `FoldBasis.chain` is the only filed
       `PipelineSchema`; `build_specs.py`'s diff is the proof, the stop rule above names any other row).
    2. **`draft.json` files** (`_mend_drafts`, `_drafts(tree)`): a `basis.kind == "dataset"` draft gets `basis.opened_from_origin` from
       its workspace's `.workspace/commands.jsonl` as Decision 2 says (the `command_ack` whose
       `effect == {"kind": "draft_opened", "draft_id": <the draft's directory name>}` and `status == "applied"`, then the
       `command` line of that `command_id`: `kind == "open-origin-draft"` → `payload["origin_id"]`, `kind ==
       "open-dataset-draft"` → `None`); no such ack refuses the landing, named. A draft already holding `basis.opened_from_origin`
       stands. An `upload` basis is untouched.
    3. **Archive config files AND index lines** (only where Decision 3's clause lands; `ArchiveEntry` extends
       `ArchiveConfig`, so `measurements/index.jsonl` rows, `_register` at `measurement_archive.py:377`, hold the key
       too, and `archive index` is a row `build_specs.py` moves beside `archive config`): in each
       `measurements/configs/*.json` (`archive_glob(ArchiveFile.CONFIG)`) drop `config_key` where it equals the file's own
       key (`ArchiveFile.CONFIG.key_of`); in each `measurements/index.jsonl` line (`ArchiveFile.INDEX`) drop it where it
       equals the line's fold key `k` up to `|`; a stored key unequal to its file's or line's refuses the landing,
       named. A file or line with no `config_key` stands.
  - **Proof:** (a) the step homes (`tests/edges/test_step_homes.py`: the oldest home
    `437e5045d3700d5a` holds `param_keys_held` in its cycle ledgers today and walks every step through this one; it holds
    no draft and no archive config, so kinds 2 and 3 are proven only by (b)); (b) on a copy of a real home (the
    orchestrator's prompt names its path; if none is named, say so in the report's first line, still ship the step, and
    the operator's `python -m promptpotter land-data --dry-run` walks it): walked twice (the second walk counts
    nothing) with every kind above counted; after the walk every `fold_basis` line validates as `FoldBasisRecord` and
    equals the `FoldBasis` the new `_parsed` builds from the same declaration (`cycle_state.py:639`'s `filed_basis`
    equality, so a resume files no second basis); every `dataset` draft validates as `DraftFile`.
- **P (potter's behaviour key): moves, once, at the tip.** `behaviour_key` hashes potter's run lines' AST
  (`optimizers/potter/CLAUDE.md:43`): link 1 and 2 re-shape lines potter's run reads, and link 6 changes a request.
  The offline run regenerates `behaviour_keys.json` and `estimator_corpus.json` at the tip; name potter's old → new key
  and say the origins it voids (banked potter origins re-key; no other optimizer's moves unless its run lines read
  `PipelineNode`: `capo`, `gepa`, `levi`, `capo-pobb` are named in the report with their old → new or "unmoved").
  **Gate on link 1 and link 2: potter's request BYTES unmoved** (every leg's `requests` in `equals-main`); only the key
  moves there. Link 6 alone moves a request (below).
- **T (cell addresses, treatment digests, config keys): UNMOVED, proven, not assumed.** A config key reads
  `config_key(node_configs)` (`pipeline_schema.py:75,1347`) over each node's `NodeCall.laid_keys()`
  (`pipeline_params.py:139`). The typed layers change no value and no key order (`_LaidOrder`, `pipeline_params.py:67`,
  carries the laid order through `NodePatch`). **The proof (run at BASE and at each link's tip from link 2 on, diffed;
  empty is the bar; the script is not committed).** Write the script below to `/tmp/r21_t_proof.py` (it was run at
  `cc20e96e4` and printed 44 lines, byte-equal across two runs: per shipped definition a `laid` line and an `sp_hash`
  line, nine `overlay-only` lines for the `serves_pipeline` (termnorm) definitions, one `optimizer/<name>` line each for
  `capo`, `capo-pobb`, `gepa`, `levi`, `potter`; no `refused` line). Run it from the repo root, once in a worktree of
  BASE and once at your tip, each in its own empty home, with the clone's one interpreter and the tree chosen by
  `PYTHONPATH` (it precedes the venv's editable install): `git worktree add /tmp/r21_base <BASE>`, then
  `PROMPTPOTTER_HOME=$(mktemp -d) PYTHONPATH=/tmp/r21_base .venv/bin/python -X utf8 /tmp/r21_t_proof.py > /tmp/t_base.txt`
  and the same with `PYTHONPATH=$PWD` into `/tmp/t_tip.txt`. Then `diff /tmp/t_base.txt /tmp/t_tip.txt`. **Empty diff is the bar.** A line that
  differs: if it is link 4's `authored` rewrite (an overlay's `output_schema` laid bare, now every-field-said), that
  link stops and names the dataset; any other diff stops the link that caused it. T moving is never accepted by this
  brief: state which banked cells it would void and stop.
  ```python
  import asyncio, json
  from promptpotter.application.datasets.authored import ConfigLayers, runnable_definition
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
  ```
  If a later link renames one of the imported functions, re-point the import in YOUR copy of the script only (it is
  not committed), never the printed text.
- **B / WORLD:** unmoved. **`SERVED_CONTRACT`** (`presentation/api/served_contract.py:4`, the hash of the OpenAPI `paths` +
  `components`, `scripts/build_ts_types.py:277–280`): **MOVES at link 2, and only there**: `NodeOverlay = dict[str,
  NodePatch]` puts a `NodePatch` component (`{"type": "object", "additionalProperties": true}`, as `NodeCall`'s is at
  `openapi.generated.json:12255`) into `components` and the overlay-carrying payloads (`SubmittedArm.pipeline_overlay`,
  `StartRun`, `CycleStart`, …) reference it where they inlined an object. The generated TS spells both the same
  (`Record<string, Record<string, unknown>>`, `types.generated.ts:1239,1954,3220,3608,4266,4880,5234`), so after
  `python scripts/build_specs.py && python scripts/build_ts_types.py` the diff of `webapp/lib/api/types.generated.ts`
  against BASE is **exactly the one `SERVED_CONTRACT` line** and `served_contract.py` its one constant; any other hunk
  stops link 2 and is named. Links 1 and 3 to 7 move no served type; link 1's `DatasetBasis.opened_from_origin` is not a served
  model (`grep -c "DatasetBasis\|UploadBasis" docs/specs/openapi.generated.json` prints 0 at base): if `build_specs.py`
  moves any other generated file, name it. A webapp tab built before the move reads the new contract as a mismatch and
  reloads: that is the contract working, so no CHANGELOG line.

## The shape (read before any link)
The node document at base is four overlapping things:
- **at rest, typed:** `NodeCall` (`pipeline_params.py:93`, call keys strict, a backend's keys `extra="allow"`, a null
  = unset), `PipelineParams` (`:177`, `steps` + `nodes: dict[str, NodeCall]`).
- **as a layer, untyped:** a patch is `Mapping[str, Mapping[str, Any]]` with a null meaning clear, folded by
  `layer_fold.fold_layers` (`layer_fold.py:111`) under `node_rule` (`pipeline_overlay.py:23`) or `call_rule`
  (`pipeline_params.py:243`). Its carriers: the campaign's `pipeline_overlay` (`campaign_config.py:547–561`,
  `CycleStart.pipeline_overlay`, `lineage.py:32`), an arm's overlay (`arms.py:106,125`, `command_payloads.py:245`'s
  `SubmittedArm`), the free tier's (`run_wiring.py:124`), a manifest node's (`ManifestNodeOverlay.config`,
  `pipeline_schema.py:1027`), an L4 seat's (`spawn.py::Overrides`, `:115`).
- **the declaration, untyped until parsed:** `parse_pipeline_response(doc)` (`pipeline_parsing.py:275`) reads a raw merge
  `ServedPipeline.over(local)` (`pipeline_resolve.py:226`) of the backend's served doc and the dataset's local one, then
  `_parsed` (`:325`) builds `PipelineNode`s from `_Node` NamedTuples of `Mapping[str, Any]` blocks.
- **the knobs, stored as seven parallel fields** on `PipelineNode` (`pipeline_schema.py:557–567`), read back as one row by
  `param_row` (`:665`) and composed by `PipelineSchema.narrow` (`:1296`).
`PipelineRead.declaration: dict[str, Any]` (`run_wiring.py:130`) is the BACKEND'S OWN wire document, filed as read: it
stays a raw document (out of this root), parsed by the typed layer door of link 3.

**The decision, in the types you write** (names grep-checked free at base: `NodePatch`, `NodeOverlay`,
`NodeOptimizerBlock`, `ParamFacts`, `WireDeclaration` have 0 hits in `promptpotter/`; re-grep at your base):
- `NodePatch(NodeCall)` in `pipeline_params.py`: a layer's node, the call keys typed as `NodeCall`'s, a backend's and a
  prompt field's keys as extras, and a null KEPT as a clear (a `None` laid stays in `model_fields_set` and dumps as
  `null`; `NodeCall._keeps_order` drops it, `NodePatch` overrides that one validator). It inherits `_LaidDocument`.
- `NodeOverlay = dict[str, NodePatch]`, the one type of every layer carrier above.
- `NodeOptimizerBlock(FrozenModel)` in `pipeline_manifest.py`: `param_keys`, `param_types`, `param_descriptions`,
  `param_allowed_values`, `observation_name`, `observation_mappings`, each as `_parsed` reads them today
  (`pipeline_parsing.py:343–390`), `extra="forbid"`; `ManifestNode.optimizer` and the wire node's `optimizer` block are
  this one type.
- `ParamFacts(FrozenModel)` in `pipeline_schema.py`: `json_type: str | None`, `description: str = ""`,
  `allowed: list[str] | None`, `open: bool = False`, `held: bool = False`, `narrowed: bool = False`.

## Symptoms at BASE
1. `PipelineNode` stores one key's facts in seven fields: `param_keys`, `param_keys_held`, `prompt_fields_held`,
   `param_values_narrowed`, `param_descriptions`, `param_allowed_values`, `param_types` (`pipeline_schema.py:557–567`),
   read back as one row (`param_row`, `:665–692`) and composed per field by `narrow` (`:1308–1327`).
2. A layer's patch is a bag: `pipeline_overlay: dict[str, dict[str, Any]]` (`lineage.py:32`), `overlay: dict[str, dict[str,
   Any]]` (`arms.py:106,125`), `Overrides = dict[str, dict[str, Any]]` (`spawn.py:115`), 69 lines of the nested pattern
   (§ Probes), and text a `NodeCall` refuses reaches it before any schema types it.
3. `fold_layers` ignores a value a SUBSET key cannot take: `out[key] = _list_laid(...) if isinstance(value, list) else
   current` (`layer_fold.py:143–144`).
4. `pipeline_parsing.py::_registered` answers `None` for a family no registry holds (`:231–237`), so a node naming
   `schema_family: x` with no `x` registered parses as a node declaring no schema.
5. `ManifestNode.optimizer: dict[str, Any] | None` (`pipeline_manifest.py:54`), `ManifestNodeOverlay.config:
   dict[str, Any]` (`pipeline_schema.py:1027`), `ManifestSwap.config: dict[str, Any]` (`pipeline_manifest.py:~118`).
6. `_refuse` raises `OperatorInputError` for every layer (`pipeline_parsing.py:82–83`), and `ServedPipeline.over` merges a
   backend's doc and an operator's by `merge_node_blocks` (`:66`) BEFORE `parse_pipeline_response` (`wiring.py:162–163`,
   `pipeline_resolve.py:693–694`, `preflight.py:333`), so a malformed served declaration stops as the operator's input,
   never `backend_answer_refused` (`phases.py:91,792`).
7. An overlay's `output_schema` reaches `NodeCall` as written; `draft_edit.py:76–81`'s `NodeOutputEdit` runs
   `NodeOutputSchema.authored` (`pipeline_schema.py:361`) on the same key.
8. `BenchTarget.prompt_delivery` reads the SESSION's params (`node_context.py:411–413`) for `_r_skill_tiers`
   (`layer_state.py:200–203`), while the child's own is read at `node_context.py:603`; `children.py:176–178` writes
   `SKILL_BODY_MAX_LINES = 500 - 5` beside `harbor.py::_write_skill`'s five head lines (`:550–560`) by a comment.
9. `l1_failures.py::_writable` (`dispatch/injections/l1_failures.py:66–74`) takes `schema.node_param_keys()` by kind, not
   `param_offers` (`l1_wire_schema.py:103`).
10. `spawn.py:273–276` tells an arm's refusal by `refused.code != "optimizer_overlay"`; the raise sites type it the operator's
    (`optimizer_manifest.py:1081–1083`, `mint.py:112`).
11. `EditDraftPatch.prompt_texts` walks every string of `config` (`draft_edit.py:140–142`, `_strings(config)`).
12. `OUTER_PROMPT_FIELDS = ("persona", "task_intent", "instruction", "thinking_style")` (`cells.py:77`), so an authored arm's
    `l1_generate.answer_format` is read by `carried_writes` as `config` and refused `unknown_param`
    (`children.py:61–64`, `_off_carrier`).
13. `_open_checkin_of` matches `draft.basis == DatasetBasis(dataset=name)` (`ingest.py:127–128`) and an origin-opened draft
    holds the same basis (`ingest.py:101`).
14. `ArchiveConfig.config_key` is stored beside `node_configs` (`archive_row.py:17,20`) and the file's name already holds
    it (`ArchiveFile.CONFIG.key_of`, `steps.py:1193`).

## Owns (defs the chain edits, each with every holder; recount at your base with `git grep -nw <name>`)
- `PipelineNode.param_keys_held / prompt_fields_held / param_values_narrowed / param_descriptions / param_allowed_values /
  param_types` (+ the set field `param_keys`): holders at base: `pipeline_schema.py` 5/8/3/2/12/2, `pipeline_resolve.py`
  (param_keys_held 1, param_allowed_values 2), `pipeline_parsing.py` (3 each of types, descriptions, allowed),
  `campaign_config.py` (prompt_fields_held 1, param_types 2, param_allowed_values 6), `children.py:50`
  (prompt_fields_held), `optimizer_contract.py:1104` (prose), `dispatch/bundle.py:175,180` (prompt_fields_held),
  `steps.py` (the `_effort_floor` reads of the OLD shape: they stay, they read an older key's lines),
  `free_tier.py` (param_allowed_values 2), `draft_patch.py` (2), `connectors/dspy_module.py` (1), `l4/cells.py` (param_types 1),
  `pipeline_overlay.py` (param_allowed_values 2), `tests/rules/test_pipeline_overlay.py` (param_types 1;
  param_allowed_values 2), `tests/edges/test_fork_steer.py:22`, docs: `docs/developer/node-standard.md`,
  `docs/developer/stable-api.md`, `docs/operations/gate-readings.md`, `promptpotter/application/optimizers/potter/CLAUDE.md`.
  `NodeSearchNarrowing.param_keys / prompt_fields_held / param_allowed_values` (`pipeline_schema.py:988–990`) is the
  campaign's own declaration (served, `types.generated.ts:3299–3304`): UNCHANGED; its `param_allowed_values` is the one
  survivor of the probe.
- `NodeCall` (26 files name it), `PipelineParams`, `lay_nodes` (`pipeline_params.py:248`, holders: `campaign_config.py`,
  `pipeline_manifest.py:93`, `pipeline_resolve.py`), `laid_calls`, `laid_nodes`, `moved_leaves` (`:44`), `CellIdentity`
  (`:27`), `Session.cell_identity` (`session.py:106`).
- `fold_layers` / `_laid` (`layer_fold.py`): holders: every `Layer(`; `CAMPAIGN_RULE`, `node_rule`, `call_rule`, `_block_rule`.
- `parse_pipeline_response` (holders: `wiring.py:33,163`, `pipeline_resolve.py:64,694`, `preflight.py:30,333`,
  `RunWiring.declared_schema` `run_wiring.py:140`), `merge_node_blocks` (holders: `authored.py:27,272,311`,
  `draft_campaign.py:16,46`, `pipeline_resolve.py:63,239`), `ServedPipeline.over` (`pipeline_resolve.py:226`; holders:
  `wiring.py:162`, `pipeline_resolve.py:693`, `draft_build.py:195`, `draft_patch.py:161`, `head_to_head_price.py:150` via
  `layers.over`), `_registered`, `_Node`, `_wire_node`, `parse_manifest`.
- `select_optimizer` (`optimizer_manifest.py:1075`; holders: recount), `runnable_partition` (`mint.py:96`), `_open_seat`
  (`spawn.py:250`), `_laid_seat` (`:219`), `arm_layer` (`:207`).
- `BenchTarget.prompt_delivery` (`node_context.py:411`; holders: `layer_state.py:201`), `skill_body_failures`
  (`children.py:181`), `SKILL_BODY_MAX_LINES` (`children.py:178,190,194`), `Connector.prompt_delivery` (`protocol.py:264`).
- `_writable` (`l1_failures.py:66`), `node_param_keys` (`pipeline_schema.py:1392`; holders: `children.py:85,95`,
  `optimizer_contract.py:1095`, `l1_failures.py:70`, `l1_wire_schema.py:107`, `views/render/ansi.py:141`).
- `EditDraftPatch.prompt_texts`, `_strings` (`draft_edit.py:140,145`), `OUTER_PROMPT_FIELDS` (`cells.py:77`; holders:
  `cells.py:221,228`, `tests/edges/test_inner_tasks.py:21,67`), `DatasetBasis` (holders, all constructors or
  `isinstance`/`case` matches that stay valid under a defaulted `opened_from_origin`: `ingest.py:101,128`, `startability.py:151,162`,
  `pipeline_resolve.py:295`, `pipeline_responses.py:507`, `authored.py:366`, `draft_patch.py:61`, `mint.py:580,649`,
  `tests/edges/test_command_log.py:140`, `tests/edges/test_exhibit.py:111`; only `ingest.py:101,128` change),
  `ArchiveConfig` (holders: `data_root.py:29,334`, `measurement_archive.py:15,303,354,375`, `loaders.py:351` (the one
  place that passes `config_key=` to build one: the keyword goes), readers of `entry.config_key` that stay as the
  property: `sample.py:132,151,163`, `arm_states.py:84`, `archive_queries.py:133,142`, `measurement_log.py:162,519`,
  `archive_maintenance.py:250,263`).

## Probes (grep counts, before → after)
- **The headline:** `git grep -c "dict\[str, Any\]" -- promptpotter` (the ledger read 522 / 126 files; at `cc20e96e4` it
  sums to 542 / 125: state your base's two numbers). Of these the chain **owns the node document's sites, by file** (the
  nested pattern, below, plus these single-level ones): `pipeline_params.py` 7, `pipeline_parsing.py` 10, `pipeline_schema.py`
  3 of 9 (`knob_schema:585`, `ManifestNodeOverlay.config:1027`, and the `narrow` kwargs; `NodeOutputSchema.json_schema:328`
  and `authored:361,370` are a JSON Schema and stay), `pipeline_manifest.py` 3 of 4 (`member_data:50` is R10's),
  `layer_fold.py` 2 (`Folded.document:88`, `wire_value`'s `Any` is not a dict: stays; `Folded.document` stays, a fold is
  generic), `pipeline_overlay.py` 2. **Unrelated JSON, out of this root, not counted:** the other ~440: `steps.py` 75
  (raw old-shape JSON), `harbor.py` 28 of 29 (a task's docs and spend bills), `dbllmbench.py` 24, `openai_compat.py` 14,
  `dspy_module.py` 14, `backend.py` 13, `dataset_access.py` 10 of 14 (raw yaml before a model parses it), `sample_measurement.py` 10,
  `l1_wire_schema.py` 10, `schemas.py` 9, `behavior_checks.py` 9, `tabular_ingest.py` 9, `errors.py` 8, the rest of the
  125 files.
- **The node document's nested bags (the chain's bar):** `git grep -hE "(dict|Mapping)\[str, (dict|Mapping)\[str,
  (Any|object)\]\]" -- promptpotter ':!promptpotter/application/maintenance/steps.py' | wc -l` **84 → 15**. The 15 are the
  named unrelated: `shared/errors.py` 3 (a failed cell's `spent`), `infrastructure/identity/tokens.py` 2, `connectors/dbllmbench.py:365`
  1, `connectors/dspy_module.py:108,151` 2, `connectors/harbor.py:879,1206,1244,1279` 4 (token bills),
  `dispatch/l1_wire_schema.py:34` 1 (`$defs`), `dispatch/schemas.py:78,151` 2 (one-script wire values). A site you cannot type
  stays and is NAMED in the report with its reason; the bar then rises by exactly the named sites. The 69 owned lines by
  file: `bench/children.py` 4, `bench/node_context.py` 2, `datasets/authored.py` 2, `datasets/loaders.py` 1, `free_tier.py` 1,
  `initialization/wiring.py` 2, `inner/spawn.py` 2, `optimizer_contract.py` 2, `optimizer_manifest.py` 5, `pipeline_resolve.py` 4,
  `read_params.py` 1, `session.py` 1, `views/render/candidate.py` 1, `connectors/harbor.py:466` 1, `connectors/n8n.py:97` 1,
  `connectors/protocol.py` 2, `domain/arms.py` 2, `campaign_config.py` 3, `command_payloads.py` 1, `dashboard_rows.py` 1,
  `export.py` 2, `l4/cells.py` 2, `opt_search_point.py` 2, `pipeline_manifest.py` 1, `pipeline_overlay.py` 4, `pipeline_params.py` 6,
  `records/lineage.py` 2, `records/run_wiring.py` 2, `infrastructure/data_root.py` 1, `store/campaign_store.py` 1,
  `store/dataset_access.py` 4, `store/measurement_archive.py` 2, `presentation/cli/commands/launch.py` 1.
- Row 2: `git grep -cE "param_(keys_held|values_narrowed|types|descriptions|allowed_values): " -- promptpotter/domain/pipeline_schema.py`
  **6 → 1** (`NodeSearchNarrowing.param_allowed_values`).
- Row 3: `git grep -c "BackendAnswerError" -- promptpotter/domain/pipeline_parsing.py` **0 → ≥1**; `git grep -c "def merge_node_blocks" --
  promptpotter/domain/pipeline_parsing.py` **1 → 0**.
- Row 4: `git grep -c "NodeOutputSchema.authored" -- promptpotter/domain` counts the one rule's holders: `draft_edit.py:81` and
  `pipeline_params.py` (the `NodePatch` field) after: **1 → 2**, and the same function.
- Row 5: `git grep -c "500 - 5" -- promptpotter` **1 → 0**; `git grep -c "def prompt_delivery" -- promptpotter/application/bench/node_context.py`
  **1 → 0**.
- Row 6: `git grep -cE "node_param_keys\(\)" -- promptpotter/application/optimizers/potter` **2 → 1**.
- Row 7: `git grep -c 'code != "optimizer_overlay"' -- promptpotter` **1 → 0**.
- Row 8: `git grep -c "_strings(config)" -- promptpotter/domain/draft_edit.py` **1 → 0**.
- Row 1 edges: `git grep -c "else current" -- promptpotter/domain/layer_fold.py` **1 → 0**;
  `git grep -nE "optimizer: dict\[str, Any\]" -- promptpotter/domain/pipeline_manifest.py` **1 → 0**;
  `git grep -c "def _registered" -- promptpotter/domain/pipeline_parsing.py` stays 1 but its `None` answer is gone: no
  `-> Mapping[str, Any] | None` signature (**1 → 0**: `git grep -c "Mapping\[str, Any\] | None" -- promptpotter/domain/pipeline_parsing.py`);
  `git grep -c "config_key: str" -- promptpotter/domain/archive_row.py` **2 → 1** (`ArchiveEntry`'s filed answer row at
  `:73` is the answer's own; the config's is derived) if Decision 3 lands.
- Row 12 (the decided fork): `git grep -c '"answer_format"' -- promptpotter/domain/l4/cells.py` **0 → 0** (the field joins
  the tuple through `PROMPT_FIELDS`' name, not a literal): its probe is the leg `potter/l4-authored` (§ h21), red at base,
  green after.

## Links
All links: the commit body names its probes; `python scripts/gate.py --changed` once per link, the full gate and
equals-main once at the tip.

### Link 1: the node's params are one map (row 2) + the draft opener (row 1's edge) + the archive's key derived (row 1's edge)
**Wrong (at base):** Symptom 1, 13, 14.
**The decision:**
- `PipelineNode` (`pipeline_schema.py:552`) drops `param_keys_held`, `prompt_fields_held`, `param_values_narrowed`,
  `param_descriptions`, `param_allowed_values`, `param_types` AND the stored `param_keys`; it gains
  `params: dict[str, ParamFacts] = Field(default_factory=dict)`. Its views, all derived on read and named as today so no
  reader outside the file set moves: `param_keys -> set[str]` (`{k for k, p in params.items() if p.open}`),
  `param_keys_held`, `prompt_fields_held`, `param_values_narrowed` (a property each, returning the same `set[str]` as
  the field did), `param_descriptions`, `param_allowed_values`, `param_types` (a property each returning the same `dict`).
  **The probe counts `param_x: ` field declarations, so a property named so is no hit.** `param_row` (`:665`) reads
  `self.params.get(key)`, never the seven.
- `ParamFacts` is declared once; ONE table says how `narrow` composes each attribute (`PipelineSchema.narrow`, `:1296`):
  `open`: SUBSET (`n.open and key in nv.param_keys`; a key `nv.param_keys` drops sets `open=False, held=True`);
  `held` (a prompt field): UNION with `nv.prompt_fields_held`; `allowed`: REPLACE by `nv.param_allowed_values`;
  `narrowed`: set where the replaced list differs from the held one (`pipeline_schema.py:1320–1325`'s rule). Write the table as
  a mapping from attribute to `Lay` (`layer_fold.Lay.SUBSET/UNION/WHOLE`) next to `ParamFacts` and read it by the one
  loop in `narrow`; delete the seven-key `model_copy(update=…)`. `NodeSearchNarrowing` is untouched.
- `_parsed` (`pipeline_parsing.py:325–479`) builds `params` from the same dicts it builds the seven from today: key set
  = the union of `pk`, `named`, `descriptions`, `allowed`, `types` (config-only keys included), `open = key in pk`.
  Every holder of the old fields in the Owns list reads the view or `params`.
- `DatasetBasis` (`checkin_draft.py:27`) gains `opened_from_origin: str | None = None` (the origin campaign id the draft
  was opened from); `draft_from_dataset` (`ingest.py:73`, its basis at `:101`) sets it to `origin_campaign.campaign_id`
  when `origin_campaign` is given; `_open_checkin_of`'s existing equality (`:128`) then never matches an origin-opened
  draft, and a plain pick builds the same `DatasetBasis(dataset=…)` it matches. No other holder changes
  (`startability.py:151,162` match by `dataset=`). The legacy drafts are the step's (§ The keys, item 2), never a reader's.
- `ArchiveConfig.config_key` (`archive_row.py:17`) becomes a derived `functools.cached_property`
  `config_key(self.node_configs)` (a hot read: `_file_of`, `measurement_archive.py:127`, reads it per cell, and `config_key`
  hashes the laid chain); its keyword goes from its one builder `loaders.py:351`, while `FiledAnswer`'s own
  `config_key=entry.config_key` (`measurement_archive.py:354`) stays. `archive_row.py` imports `pipeline_params` today
  and `config_key` is at `pipeline_schema.py:75`: import it there; if that cycles, STOP this clause only (Decision 3's
  stop; never move `config_key`). `filed_dump(entry, include=set(ArchiveConfig.model_fields))`
  (`measurement_archive.py:375`) writes no key, nor does `filed_dump(entry)` (`:377`, the index row); `ArchiveEntry` and its
  readers (`sample.py:132,151,163`, `arm_states.py:84`, `archive_queries.py:133,142`, `measurement_log.py:162,519`,
  `archive_maintenance.py:263`) read the property unchanged.
- One step (§ The keys). The step homes' fold bases, and a draft, an archive config file and an index line of the
  real-home copy, are the proof.
**Holders:** § Owns, the first bullet and `DatasetBasis`, `ArchiveConfig`.
**Probes:** Row 2's 6 → 1; `git grep -c "class ParamFacts" -- promptpotter` 0 → 1; `config_key: str` as above;
`git grep -c "opened_from_origin" -- promptpotter` 0 → ≥3 (the field, its one setter, the step).
Gate: **potter's request bytes unmoved** (every leg's `requests` equal in `equals-main`); `behaviour_keys.json` moves (P, named).
**Parity:** the schema is the one engine type read by CLI, `/potter-run` (the skill drives the CLI), `embedded_run.py`, REST
and the served webapp rows (`NodeConfigParam`, built from `param_row`): `NodeParam` and `NodeConfigParam` (`pipeline_schema.py:695,759`)
are unchanged, so no generated type moves; `webapp/components/node-surface/NodeConfigEditor.tsx:460` quotes `param_keys` in
prose only (the manifest's wire word): unchanged.
**Keys:** L moves once, here: the one `Step` (§ The keys). **Stop-if:** (a) the translated `fold_basis` is not equal to
the rebuilt `FoldBasis` on any step-home line; (b) `build_specs.py` moves a row other than those named; (c) a stored archive
key differs from its derivation (Decision 3: drop only that clause, keep the field, name the row's edge standing); (d) the
real-home copy holds a `dataset` draft no applied `draft_opened` ack names (Decision 2: stop link 1, name the path; a
second shape or a guess is never the answer).
**Ledger:** strike **`PipelineNode`'s per-key fields…** and the two named edges of **The node document is typed two ways**
(`_open_checkin_of`, `ArchiveConfig.config_key`).

### Link 2: a layer is a `NodePatch`; the bags go (row 1)
**Wrong (at base):** Symptoms 2, 3, 4, 5.
**The decision:**
- Add `NodePatch` and `NodeOverlay` (§ The shape) in `pipeline_params.py`; `lay_nodes` (`:248`) takes `NodeOverlay`s and
  returns `dict[str, NodeCall]`-ready folded documents through the same `call_rule`; delete `CellIdentity` (`:27`) for
  `NodeOverlay`; `laid_calls`/`laid_nodes` keep returning laid dicts only where a hash or a wire reads one (the key
  `config_key`, `laid_chain`, `PipelineParams.dump`, the backend request), each of those named in the commit body.
- Every nested-bag site in the Probes list takes `NodeOverlay` (a layer's patch), `NodeCall` (a node at rest) or
  `dict[str, NodeCall]` (a chain's nodes at rest); `CycleStart.pipeline_overlay`, `Proposal.overlay`, `_Arm.overlay`,
  `SubmittedArm.pipeline_overlay`, `StartRun`'s `pipeline_overlay` (`command_payloads.py:245`), `MintLaid.free_tier_overlay`,
  `ResolvedRunRecord.model_floors`, `Session.cell_identity`, `Overrides`, `CycleConfig.start_overlay`,
  `CampaignConfig.pipeline_overlay` (via `read_params.py:794`) are `NodeOverlay`/`dict[str, NodeCall]`. A key's
  on-disk BYTES are unchanged (the typed layer dumps as laid, nulls kept: `lineage.py:48–62`'s `cleared`/`laid` read
  `NodePatch` fields' `None`, not dict values).
- `ManifestNode.optimizer` is `NodeOptimizerBlock | None`; `ManifestNodeOverlay.config`, `ManifestSwap.config` are
  `NodePatch` (laid by `Lay.CALL`); `_Node` (`pipeline_parsing.py:296`) carries `NodeOptimizerBlock` and `NodeCall`, not
  `Mapping[str, Any]`; `WELL_KNOWN_PARAM_TYPES` (`:40`) reads them.
- `_laid` (`layer_fold.py:143–144`): a SUBSET key given a non-list value raises `ValueError` (named by path), never
  `else current`; delete the branch. A UNION likewise (`:145`).
- `_registered` (`pipeline_parsing.py:231`): a node naming a `schema_family`/`prompt_family` its registry does not hold is
  refused (`_refuse`, `code="pipeline_config_invalid"`, `node=`, `family=`); it never answers `None`. **Stop-if:** the proof
  script or `definitions-open` or any leg names an unregistered family: stop THIS clause only, report the names, keep the
  rest of the link.
**Holders:** § Owns (`NodeCall`, `lay_nodes`, `fold_layers`) and the 69 lines by file.
**Probes:** the nested-bags 84 → 15; `else current` 1 → 0; `optimizer: dict[str, Any]` 1 → 0; the T proof empty.
Gate: potter's request bytes unmoved, T proof empty, `build_specs.py` moves NO `landing_key.json` row (typed layers
serve as the map they dump to; a moved row stops the link) and moves `docs/specs/openapi.generated.json` (the
`NodePatch` component) and `SERVED_CONTRACT` as § The keys B says, `python scripts/build_ts_types.py` rerun in this link's
commit.
**Parity:** one `NodePatch` is read by every door's parse: the CLI's `--steer`-style overlays and `/potter-run`
(`launch.py:395`), `embedded_run.py` (a `ConfigLayers`), REST (`SubmittedArm`, `StartRun`, `CycleStart` payloads and
reads: `NodePatch` is one new OpenAPI component spelled `Record<string, unknown>`, so `webapp/lib/api/types.generated.ts`
keeps its text at the seven hits above and changes ONLY its `SERVED_CONTRACT` line, § The keys B) and the webapp, which
READS the served overlay and WRITES one back: `SteerForkPanel.tsx:69,119` (the Steer & fork panel sends
`pipeline_overlay` in the fork payload), `SearchpointDocument.tsx`, `SubjectDiff.tsx`,
`lib/derivations/node-config.ts`, `lib/derivations/candidate-search-point.ts`, `lib/api/reads.ts`: none is edited (a
`Record` in, a `Record` out), and a wrongly typed value the panel sends is now refused at the REST door as
`pipeline_config_invalid`, which the panel already shows as the refusal text. A refusal a typed layer now raises at the
door keeps its served code (`pipeline_config_invalid`); its CHANGELOG line is the second bullet below.
**Keys:** L moves here as an empty `Step` (§ The keys: the typed overlay is a `$ref` where the bag was inline), proven on the
step homes and by `land-data --dry-run` on the copy of a real home; T: proven by the script.
**Ledger:** strike **The node document is typed two ways** (both edges struck at link 1).

### Link 3: each layer is parsed before the fold, so a refusal names its author (row 3)
**Wrong (at base):** Symptom 6.
**The decision:** `pipeline_parsing.py` gains `parse_served_declaration(doc)` (raises `BackendAnswerError`,
`code="pipeline_config_invalid"`) and `parse_dataset_declaration(local, *, dataset)` (raises `OperatorInputError`); each
validates its own layer as a typed `WireDeclaration` (nodes: `type`, `config: NodeCall`, `optimizer: NodeOptimizerBlock`,
`description`, `node_role`, `accepts`, `nested_datasets`, `fired_on`, `prompt_info`, `spend_bound`; `pipelines`,
`resolved_schemas`, `resolved_prompts`, `available_models`) and `_refuse` takes the author's type as an argument of
the layer's door (`_refuse(message, *, author, **details)` raising `REFUSED_BY[author]`, `errors.py:512`), never a global
`OperatorInputError`. `ServedPipeline.over(local)` (`pipeline_resolve.py:226`) folds the TWO PARSED layers (served first)
by the one rule `_block_rule`, which `merge_node_blocks` stood for; **delete `merge_node_blocks`** and re-point its three
holders (`authored.py:272,311`, `draft_campaign.py:46`, `pipeline_resolve.py:239`) to the typed fold. `parse_pipeline_response`
is deleted; its four holders (`wiring.py:163`, `pipeline_resolve.py:694`, `preflight.py:333`, `run_wiring.py:140`) call the
typed doors: the first three parse a LIVE served doc and the local layer; `RunWiring.declared_schema` re-reads the filed
merged `declaration` (already validated at mint; the document is the backend's as filed) through the served door, since
`PipelineRead.declaration` is the backend's wire document merged under the operator's keys at the mint: if a filed
declaration refuses on re-read, its author is the BACKEND'S (the stop it files is `backend_answer_refused`,
`phases.py:792`). `PipelineRead.declaration` stays a raw `dict[str, Any]` (the backend's document, § The shape): no
stored shape moves.
**Holders:** § Owns (`parse_pipeline_response`, `merge_node_blocks`, `ServedPipeline.over`, `_Node`).
**Probes:** Row 3's `BackendAnswerError` 0 → ≥1, `merge_node_blocks` def 1 → 0; **Re-test:** a malformed served
declaration (a `nodes` block that is a list; a node `type` that is no kind) stops `backend_answer_refused`, a malformed
dataset block stops `input_refused`: run both through a scratch home (the same `_PROBE` imports, a stand-in
`ServedPipeline(doc=…)`), print the two stop reasons in the report. T proof empty (the layers fold the same keys).
**Parity:** the parse is the engine's (`wiring.py` at every run init, `preflight.py` at the CLI/REST preflight,
`draft_build.py:195`/`draft_patch.py:161` at the check-in); the webapp shows the stop's served code and reason as today
(`REFUSAL_STOPS`, `phases.py:789–794`), no generated type moves.
**Keys:** none expected (`WireDeclaration` is a parse model no row holds; link 2 typed `ManifestNode.optimizer`, whose row
move link 2's step carries); if `build_specs.py` moves the key here, the same empty-step rule applies. **Ledger:** strike **One declaration mixes the backend's layer and the operator's**.

### Link 4: a laid output contract is closed where `NodeCall` is validated (row 4)
**Wrong (at base):** Symptom 7.
**The decision:** `NodePatch.output_schema` is a typed field: `Annotated[dict[str, Any] | None,
AfterValidator(NodeOutputSchema.authored)]` (`pipeline_schema.py:361`, the rule `NodeOutputEdit` runs at `draft_edit.py:81`),
so one function closes a contract at every operator or arm layer, by every door. The backend's served `config`
(`WireDeclaration` nodes, link 3) and an at-rest `NodeCall` keep `output_schema` as an extra: a backend owns its contract
(an open map there must not raise). `NodeOutputEdit.output_schema` (`draft_edit.py:81`) keeps its `AfterValidator` NOT as
a second copy: it takes the `NodePatch` field's type.
**Holders:** `NodeOutputSchema.authored` (`draft_edit.py:81`, and the new field).
**Probes:** Row 4's 1 → 2 holders of one function; **Re-test:** a check-in draft whose overlay spells the bare schema
(`{"type": "object", "properties": {"answer": {"type": "string"}}}`) reaches `NodeCall` with `required: ["answer"]` and
`additionalProperties: false`: print it. **T:** the proof script's justlogic line is unchanged (its `family.yaml:41–58`
schema already lists every property in `required` and closes `additionalProperties`); any shipped dataset whose
overlay is not already authored-closed makes THIS link stop and name it. **Stop-if (stored data: no key moves here, so a
file this rule would rewrite on read is a silent change, never allowed):** on the copy of a real home, every stored
`output_schema` an overlay lays (`pipeline_overlay.<node>.output_schema` in each `cycle_start` ledger line, each
`draft.json` `config.pipeline_overlay`, each campaign config) must equal `NodeOutputSchema.authored(itself)`; print the
count checked and the count that differ. Any that differs stops this link and names the file (the operator decides: a
second landing key and a translator are his call, not yours). With no real-home copy the first report line says the
check was not run.
**Parity:** the one rule runs wherever a `NodePatch` is parsed (CLI, REST, embedded, webapp's draft edits:
`NodeOutputEdit`). The webapp edits an output contract through the draft door alone (`NodeSurface.tsx:93–96` sends
`node_output: {node, output_schema, answer_fields}` = `NodeOutputEdit`, whose contract is already closed) and reads an
overlay's one back through `lib/derivations/node-config.ts:54` (`authoredOutputSchema`): neither file is edited; a
dataset overlay's bare contract is now closed before the webapp reads it, so the editor shows it closed.
**Keys:** none (T by the script). **Ledger:** strike **An output contract laid in a dataset's overlay…**.

### Link 5: a selection refusal carries its layer's author (row 7)
**Wrong (at base):** Symptom 10.
**The decision:** `Layer` (`layer_fold.py:80`) gains `author: InputAuthor = InputAuthor.OPERATOR`; `arm_layer`
(`spawn.py:207`) is `Layer("arm", …, author=InputAuthor.OPTIMIZER)`; `Folded` (`:87`) stamps the author beside `stamps`
(the last layer that laid a path, `Folded.authored_by(path) -> InputAuthor`). `select_optimizer` and `runnable_partition`
(`optimizer_manifest.py:1075`, `mint.py:96`) raise `REFUSED_BY[author]` where `author` is the author of the layer that last
laid `optimization.nodes` (read off the plan's folded config; the fold already runs in `CampaignConfig.overlaid`,
`campaign_config.py:404`, which returns `CampaignConfig` today: it returns the `Folded`'s `authored_by("optimization",
"nodes")` beside it as the one carrier). `spawn.py:273–276` becomes `except OptimizerOutputError as refused:` and deletes
the `code` comparison. **Stop-if:** `selected_config`/`select_optimizer` cannot read the layer's author without a
caller-passed flag (the root-fix rule): stop this link, report where the fold's result is dropped, the row stands.
**Holders:** `select_optimizer` (`optimizer_manifest.py:1075`; callers: `authored.py selected_config`, `mint.py`,
`spawn.py`, `head_to_head_price.py`, tests via `bench_choice`), `Layer(` (every holder, constant default).
**Probes:** Row 7's 1 → 0; **Re-test:** an L4 seat whose arm sets an unknown optimizer knob banks the cell
`CellUnscoreableError` with code `optimizer_overlay` and the stop reads `optimizer_output_refused`; the same on an
operator's `optimization.nodes` stops `input_refused`: print both (scratch home).
**Parity:** the typed refusal is the engine's; CLI/REST/webapp show its served code (`optimizer_overlay` stays a served
code, `errors.py:157`).
**Keys:** none. **Ledger:** strike **An inner seat's selection refusal is typed the operator's**.

### Link 6: small point rows (rows 5, 6, 8)
**Wrong (at base):** Symptoms 8, 9, 11.
**The decision:**
- Row 6: `l1_failures.py::_writable` (`:66`) reads `param_offers(schema, schema_field_rename=…)` (`l1_wire_schema.py:103`) per
  node, its keys a node's `ParamOffer`s of a plain kind; a key with an empty menu or a locked lever is no longer named
  writable. **This moves potter's request bytes** where a round has a runtime failure naming such a key: name each leg whose
  `requests` moved in `equals-main` (expected: none or few), and the operator's word is on record (the ledger row: "Gate:
  potter's requests (the operator's word)"). Delete `node_param_keys`'s holder there; `node_param_keys` itself stays for its
  other holders (`children.py:85,95`, `optimizer_contract.py:1095`, `ansi.py:141`).
- Row 5: delete `BenchTarget.prompt_delivery` (`node_context.py:411–413`); `_r_skill_tiers` (`layer_state.py:200`) reads
  `connector.prompt_delivery(parent.pipeline_params)` for the PARENT the layer proposes from (the line's own individual, the
  seed every child mutates; `node_context.py:603`'s `_delivery(individual)` is the child's). Add `Connector.prompt_body_max_lines:
  int | None = None` (`connectors/protocol.py:264`'s neighbour; "`None`: the connector bounds no body") set by harbor to
  `SKILL_FILE_MAX_LINES - len(_SKILL_HEAD)`, with `_write_skill` (`harbor.py:550`) building its file from the same `_SKILL_HEAD`
  tuple (the five lines `---`, `name:…`, `description:…`, `---`, blank), so the ceiling is derived from what is written;
  `skill_body_failures` (`children.py:181`) reads the connector's field, and `SKILL_BODY_MAX_LINES = 500 - 5` is deleted.
- Row 8: `EditDraftPatch.prompt_texts` (`draft_edit.py:140`) reads `origin_prompts` and the `PROMPT_FIELDS`-keyed values of
  `config.optimization.nodes.*.config` alone (a prompt field a node's config lays, `pipeline_manifest.py:44`'s rule); delete
  `_strings(config)`'s walk of every string.
**Holders:** `BenchTarget.prompt_delivery` (1 holder: `layer_state.py:201`), `SKILL_BODY_MAX_LINES` (`children.py:178,190,194`),
`prompt_texts` (`draft_edit.py:140`; its abstract in `opt_search_point.py:149`; holders of the check `:154`).
**Probes:** Row 6's 2 → 1; Row 5's `500 - 5` 1 → 0 and `def prompt_delivery` 1 → 0; Row 8's 1 → 0. **Re-tests:** a
child steering `skill_delivery` reads its own channel (`_delivery(individual)`, unchanged); a version whose text matches only
a model id is refused (`snippet_versions`, `opt_search_point.py:154`): run the second in a scratch.
**Parity:** engine-level; the potter prompt is every entry point's; the CLI/webapp read the same refusal text.
**Keys:** P moves with the tip's regeneration; potter's requests move only for Row 6's keys (named).
**Ledger:** strike rows **A skill's channel…**, **Potter's failure panel…**, **A draft patch's versions…**.

### Link 7: the operator seat may write `l1_generate.answer_format` (the decided fork)
**Wrong (at base):** Symptom 12. The arm's `prompt_fields {"l1_generate": {"answer_format": …}}` reads as `config` and is
refused `unknown_param` because the outer's synthesized `prompt_info.fields` omits it (`cells.py:221–231`).
**The decision:** `OUTER_PROMPT_FIELDS` (`cells.py:77`) becomes `("persona", "task_intent", "instruction", "thinking_style",
"answer_format")` and its comment (`:75–76`) says only `problem_description` is absent (it carries the injection slots).
`carried_writes` (`children.py:50`) already admits the operator's write to a held field (`writer != "operator"`), and
`bundle.py::l1_target_schema` (`:172`) holds `answer_format` against the proposer (`L1_HELD_PROMPT_FIELDS`, `:115`): an
optimizer's own L1 still never writes it (the outer's L1 refuses `forbidden_axis`), the authored seat does. Update
`optimizers/potter/CLAUDE.md:19` ("L1 never writes `answer_format`: …") to add the operator seat, and the roadmap entry
(`roadmap.md:55`) to DONE. `tests/edges/test_inner_tasks.py:67` reads `OUTER_PROMPT_FIELDS`: its `severed_potter` loop now
includes the field; its census-listed fact is edited only to the extent that `assert severed_potter` stays true (it holds
without answer_format; name the hunk, or none).
**Holders:** `OUTER_PROMPT_FIELDS` (`cells.py:221,228`, `tests/edges/test_inner_tasks.py:21,67`).
**Probes:** `git grep -c "answer_format" -- promptpotter/domain/l4/cells.py` **1 → 1** (the comment only: unchanged);
`git grep -c "OUTER_PROMPT_FIELDS" -- promptpotter` unchanged (the name and its holders stay; only the tuple grows).
**The proof is h21's leg `potter/l4-authored`** (invariant `authored_arm_measured_inner`): red at base, green here; run
the offline run's `journeys` for it and print its verdict. **If the orchestrator's prompt says h21 landed WITHOUT that leg**
(its brief's fallback), the proof is instead ONE new edge fact, the only test this chain adds, in
`tests/edges/test_inner_tasks.py` beside the fact at `:67` (its `l4_outer` fixture, `_l4_round`, `BenchContext`,
`parse_population` are in scope there): `test_an_authored_arm_may_write_the_outer_answer_format`, which builds the child with
`prompt_loci={Locus("l1_generate", "answer_format"): "<text>"}` as the OPERATOR seat (`carried_writes(..., writer="operator", …)`,
`children.py:50`) and asserts `validation_failures == []` for it and, for the same locus under the proposer's writer
(`writer="llm"`, `VariationMode`, `opt_search_point.py:56`), a `forbidden_axis` failure (`ValidationReason.FORBIDDEN_AXIS`): the charter admits it (a write silently refused, its answer lost,
reachable by no leg). Never both.
**Parity:** the one door: an authored arm is `SubmitArmsPayload` (REST `commands/submit-arms`, the CLI's submit verb,
`embedded_run.py`'s gate answer, `/potter-self`'s AUTHORED MODE, the webapp's Steer & fork panel): all call
`carried_writes`; the webapp renders the outer node's prompt fields from the served schema's `prompt_info.fields`
generically (no hard-coded list: `git grep -n thinking_style -- webapp ':!webapp/lib/served-values.generated.ts'
':!webapp/lib/api/types.generated.ts'` is empty at base; the one `answer_format` in a hand-written file is
`NodeSurface.tsx:85`'s `p.role === "answer_format"`, the schema toggle row of a DATASET node, unrelated to this field), so no
hand-written TS file and no generated type moves.
**Keys:** T for L4 OUTER cells (Decision 1); inner cells and every non-L4 key unmoved. P by regeneration.
**Ledger:** strike the roadmap fork **R21 — an authored arm cannot reach `l1_generate.answer_format`** (moves to a DONE
line with its Re-test).

### Link 8: close the ledger
Edit `code-debt-cleanup.md`: the table row (`:44`) to DONE with probe "`dict[str, Any]` nested bags 15, 0 rows", the section
heading and its probe line to the measured end state, rows struck by title (or, where a clause stopped, the standing clause
stated under the same root), `roadmap.md:55`. Rebaseline `complexity_ledger.py` ONLY in this commit
(`python scripts/complexity_ledger.py --rebaseline`; a rise held by a ceiling above the base's); report lines as +added /
−deleted (`git diff --shortstat <BASE> HEAD -- promptpotter tests webapp`), never net alone.

## Not in this chain
- `PipelineRead.declaration` (a backend's raw wire document, filed as read): not a node document; untyped by design.
- `ManifestNode.member_data` and optimizer manifests' member rows: **R10**'s (a manifest of library members).
- `two_valued_observations=session` in `wiring.py`, `definitions_open.py`'s 9 `short` lines: **R23**'s two rows, which no
  chain closes now; neither is closed by one edit in a file r21 owns (§ House rules, WAITS-ON), so r21 leaves both.
- R24's served-but-unread fields (`p_served`): unchanged.
- The offline legs, journeys and gate: the holdout (h21 is its own chain).
- Every `dict[str, Any]` in the unrelated JSON files of § Probes (steps.py, harbor bills, dbllmbench, openai_compat,
  dspy_module, backend, sample_measurement, l1_wire_schema, schemas, tabular_ingest, errors, tokens).
- Rewording `prompt_info`'s parse by `extra="ignore"` (`pipeline_schema.py:385`): the backend owns that sub-object.

## Shared with running chains
**Filled by the orchestrator.** Known at planning: h29, h31e and h21 edit `scripts/offline_run.py`,
`scripts/offline_world.py`, `tests/journeys/served_leg.py`, `tests/journeys/test_served_leg.py` (h21 last, on `scn/r21`);
r21 edits none of them (the judge reaches r21's code through wire dicts and `node.param_keys`, kept). Those chains and r21
regenerate `behaviour_keys.json` and `estimator_corpus.json`: the later lander regenerates. No R23 chain exists; r10
follows r21.

## Report
**First line, a checklist, each item `run` or `NOT RUN: <why>`:** (1) T script diff at every link from 2 on; (2) the step
walked twice on the step homes; (3) the step walked twice, `land-data --dry-run` clean, on a copy of a real home (kinds:
`fold_basis` lines, drafts, archive configs and index lines counted); (4) Decision 2's draft join: drafts translated /
refused; (5) Decision 3's `stored key == config_key(node_configs)` check; (6) link 4's stored-overlay fixed-point count;
(7) Decision 1's voided-cell count; (8) h21's two invariants (or the fallback fact) at link 7; (9) `equals-main` at the tip;
(10) any stopped link and its green prefix. A runner that leaves an item off the line has not reported. Then: the base sha and `git log -1 --format=%cd origin/main`; per link the probes
before → after with the command; `git diff --shortstat <BASE> HEAD -- promptpotter tests webapp` as +added / −deleted per link
and the two ledger rows (`test_lines`, `test_facts`); the landing key old → new at EACH step (link 1, link 2, link 3 if any)
and each moved row of `landing_key.json` with old → new digests; potter's behaviour key old → new and each other built-in's (moved or unmoved); `SERVED_CONTRACT`
old → new; the T script's diff (empty); the two stop reasons of Link 3 and Link 5's Re-tests; Link 4's printed schema; the
equals-main verdict per leg with the legs whose requests moved (Link 6's); each site left in the nested-bags probe with its
reason; the Decisions 1 to 3 as taken; the standing clauses (a stopped `_registered`, Decision 3, link 5) under R21.

## CHANGELOG (`### Changed`, plain words; `CHANGELOG.md` under `[Unreleased]`)
- **A hand-written arm can now edit an optimizer's `answer_format`**: an arm you submit for a self-optimization run may
  change the output-format text of the inner optimizer's `l1_generate` node, where it was refused as an unknown param.
  **Self-optimization campaigns you already ran re-measure their outer cells: the outer cells they banked are not reused.**
  (Link 7.)
- **A malformed pipeline declaration from a backend is reported as the backend's, not as your input**: the run stops as a
  refused backend answer and says which node and field. (Link 3.)
- **A node setting that names a schema or prompt family nothing registers is refused, and so is a narrowing that gives a
  list-only key a non-list**: both were ignored before; the refusal names the node and the key. (Link 2.)
- **A dataset overlay's output schema is closed the way a check-in's is**: every field required and every object closed;
  an open map is refused where it was kept as written. (Link 4.)
- **A self-optimization arm's rejected optimizer knob is reported as the optimizer's output, not as your input**: the
  refusal is typed `optimizer_output_refused`, where it was typed as your input; an operator's own bad `optimization.nodes`
  still stops as your input. (Link 5.)
- **Opening a dataset from the picker no longer reopens a check-in you opened from an origin**: such a draft stays its own,
  including drafts opened before this update, which the update now tells apart from the record of how each was opened.
  (Link 1.)
- **A draft's snippet version is checked against the prompt text alone**: a version whose text matched only a model id or
  another config value is refused.
- **Potter's failure panel names only the keys it may write**: a key with no menu or a locked lever is no longer listed
  as fixable.

## Symptoms demand (for every link's commit body)
Under each link, name every smell you saw in a file the link owns and fixed there, and every smell in a file you do not own
as one line in the report (a file and a grep), never a ledger row: the chain files none (§ House rules 1).

