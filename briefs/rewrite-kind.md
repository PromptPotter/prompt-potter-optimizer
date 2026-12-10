# rewrite-kind: a prompt rewrite is one kind, declared once; a workspace folder is an optimizer

**BASE:** `529c5856a` (origin/release/next). Every file:line was read at BASE. `common.md` binds you; where it differs,
this brief wins.
**Keys:** the peers' window. Links 1 and 2 move `capo` (`d867633c066c3a33`), `capo-pobb` (`67560c03becb8fac`), `gepa`
(`641bf5a3db13e478`) and `levi` (`384153aa1f7aba2d`) in `assets/behaviour_keys.json`, so each one's treatment, through
`offline_run.py::unrun` alone (the AST of lines the world never ran): **no peer's requests or decisions move; one that
does is a bug, never a regeneration.** Link 3 moves none. **Potter (`31851c5d539fdc6d`) and the estimator
(`9938073f025fe11e`) do NOT move:** potter's members import no `optimizers/paper_templates.py` (measured: `fence`,
`descriptors`, `race`, `variation/` only). A link that would edit those four, `row_policy.py` or `potter/**` stops and
is named. **Landing key `b8dc6f35352bd8bf` stays:** no link adds a `data_root.py::KINDS` row or a field to a filed
model. `ManifestNode`, `PipelineManifest` and `NodeKind` are filed (`data_root.py:152` `OPTIMIZER_SHADOW`'s schema): a
link that needs a field or value there stops and is named.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- `decisions.md` § 0013 (:93) and `backbone-v2.md` § An optimizer is yaml: a rewrite is a shared node kind, a third
  party's optimizer is a manifest folder in its workspace, and the plugin entry point is for node kinds only. Today
  the kind has no def and the folder no reader.
- #94–#96 each add a preset: without the kind, each ships another `members.py` restating it (`design-root-moves.md` 10e).

## Where the plan is wrong
- **"Seven Proposers are one thing" was judged by name** (`design-root-moves.md` 10a says so). By body, two are
  template + reply + land and nothing else: `CapoCrossover` (`capo/members.py:264`), `CapoMutate` (:314). Five pick
  their own parents, read or write state, or loop: `CapoInit` (:198, an array reply, shots, `CapoObjective`),
  `GepaReflect` (`gepa/members.py:149`, buys the parent's rows, round-robins its node), `LeviSeed`, `LeviParadigmShift`,
  `LeviRefine` (`levi/members.py:410, 438, 521`). An eighth exists: the example's `Propose`
  (`examples/optimizer-plugin/example_optimizer/members.py:74`). So the kind owns the reply and the landing, never
  "who are the parents": `mating` → `capo_crossover` already splits those.
- **`RewriteKnobs` is at `optimizer_contract.py:93`** (unmoved) and stays in the contract: `unfit_pipeline` (:1080)
  reads it below the toolkit's rank. Three of the seven take it bare, four extend it; `FewShot`, `ShotCrossover`
  and `PopulationRejoin` are no rewrites, so the count's floor is 3, not 0.
- **"A `rewrite` node kind" is no `NodeKind` value** (a filed enum): it is a member kind under `type: llm`, one
  class instantiated by name, as `race.py::Race` is (`Race("paired_t", PairedTTest)`, `capo/members.py:402`).
- **"A manifest row declares template, output form and promise":** the template is already the row's
  (`prompt_family`, `resolved_prompts`). The form and the slots are the member's facts, declared on the kind and
  checked against the row's template at load (link 2). A row naming its kind is a filed-shape move: § Next pass 1.
- **"Read as a dataset is" has one tier today:** the install's `optimizers/<name>/pipeline.yaml`, which
  `optimizer_manifest.py::manifest_file` (:716) already reads as a shadow and `OPTIMIZER_SHADOW` already types. A
  tenant tier needs a writer door and a `KINDS` row: § Next pass 2.
- `code-debt-cleanup.md:765–766` ("registered in the one entry-point registry") contradicts § 0013: fix the row's target.

## Links (one commit each)
**Doors:** all five select through `optimizer_manifest.py::select_optimizer` and list through
`pipeline_responses.py::optimizer_roster` (:335); every link lands at or below them. No route, no served field moves.

### 1. `Rewrite`: the reply form and the landing are the kind's [capo, capo-pobb, gepa, levi keys]
- **Wrong:** the kind is restated per class: `kind = NodeKind.LLM` and `variation_mode = "llm"` 14 times in three
  packages, `sees ⊇ {Calls, Children, Target}` seven times. The reply form is a callable the caller passes
  (`paper_templates.py:59, 72, 84` `parse=`; `gepa/members.py:185` `parse=fenced`), and `CapoInit` parses beside it
  (`seed_instructions` :185, `unmarked` by hand :235). The file holds no template: its name stopped describing it.
- **The decision:** `optimizers/paper_templates.py` becomes `optimizers/rewrite.py`, holding
  `Rewrite(optimizer_contract.Proposer)`: an llm proposer whose knobs extend `RewriteKnobs`, declaring its reply form
  once (the tag, the fence, the array: each one reader, a reply out of form one refused child) and owning `shown`,
  `rewritten` and the child's landing. `capo_crossover` and `capo_mutate` become instances in `capo`'s `MEMBERS`, no
  class, differing in declared DATA alone (each slot's source: the proposal or its parent by position; the change's
  wording); whatever needs a callable is a subclass. The five and the example subclass it and state only how they
  ask. `task_description` stays a toolkit function. `class Rewrite` and `optimizers/rewrite` collide with nothing (0).
- **First, prove the sort:** per proposer, write what its class still states after the kind took the rest. One that
  would override every method of the kind is no rewrite: leave it a `Proposer`, say so, and report the table.
- **Faithful means:** every `changes_description`, `ask` index and failure axis byte-equal (`capo/members.py:340`'s
  "`{was}, rephrased`", :276's two-parent refusal, :326's skip of a failed child).
- **Holders:** `paper_templates.py` whole; `capo/members.py:29, 198–256, 264–289, 314–341, 403–406`;
  `gepa/members.py:32, 85–90, 149–191`; `levi/members.py:38, 90–113, 404–579`; the example's `members.py:20, 70–93` and
  `prompts.py:6`; `tests/edges/test_offline_run.py:22`; `examples/optimizer-plugin/README.md:45`. `NODE_MEMBERS.get`
  by these names (`tests/edges/test_inner_tasks.py:251`, `test_node_context.py:78`) keeps working: no name moves.
  `paper/notes/peer-round-cost.md` cites the old file (:40, :68, :106, two defs already gone): the operator's, report it.
- **Probe:** `git grep -c "optimizer_contract.Proposer" -- promptpotter/application/optimizers/{capo,gepa,levi}`
  10 (6 + 1 + 3) → 3, and `git grep -cE "kind: ClassVar\[NodeKind\] = NodeKind.LLM|variation_mode:
  ClassVar\[VariationMode\] = \"llm\"" --` the same three 14 → 0, both if all seven sort in; `git grep -cE
  "parse=|parse: Callable" -- promptpotter/application/optimizers` 4 → 0; `git grep -c paper_templates --
  promptpotter examples tests scripts docs` 8 → 0.

### 2. The slots are declared on the kind; the fake reads the declared form [same four keys, if a member line moves]
- **Wrong (PLAUSIBLE):** `LlmNode.unknown_slots` (`optimizer_contract.py:565`) returns nothing for every peer; only
  potter's layout answers it (`potter/dispatch/injections/registry.py:72`). So `_refuse_unknown_slots`
  (`optimizer_manifest.py:647`) passes a peer template holding a slot no call fills. The reply form has a third
  holder that sniffs it from the template's text: `scripts/offline_world.py::_text` (:571–579).
- **First, prove the premise:** a fact that selects capo with `capo_mutate`'s `instruction` holding `{{instructon}}`,
  laid as `tests/edges/test_search_point.py:89` lays an edit: red if it selects. If selection or
  `optimizer_template.py::compile_prompt` (:58) already refuses it, the slot half is void: say so, keep the fake's.
- **The decision:** a `Rewrite` declares the slots its call fills and answers `unknown_slots` once, on the kind, so a
  peer's template is held to what potter's is. The fake reads the member's declared form; its replies stay byte-equal,
  so `WORLD` stays `5`. **Not here:** refusing a template that drops the reply FORM. The repo lays such edits on
  purpose (`test_search_point.py:61, 89`; an L4 outer's edit of an inner peer's prompt, `test_inner_tasks.py:224`),
  and today each is a refused child per call (`unmarked`): § Next pass 3.
- **Doors:** the refusal is `_refuse_unknown_slots`'s, so an operator's overlay, an install shadow and an L4 outer's
  edit of an inner peer meet it where potter's already do. No leg lays an unknown slot: the estimator stays. If the
  L4 door needs `inner/tasks.py` (`window-c`'s), stop and name the def.
- **Holders:** `optimizer_contract.py:565`, `optimizer_manifest.py:647–659`, `rewrite.py`, `offline_world.py:567–579`
  and its `templates` (:488, :693); `tests/edges/test_search_point.py:61–122`, `test_inner_tasks.py:218–256`.
- **Probe:** the premise fact, red at BASE, green at the tip; ``git grep -cE '"(<prompt>|```|array)" in template' --
  scripts/offline_world.py`` 3 → 0 (:573's `{{instruction}}` marker rule stays); `git grep -c "def unknown_slots" --
  promptpotter/application/optimizers` 1 → 2.

### 3. A folder in the workspace is an optimizer; the manifest entry point goes [no key]
- **Wrong:** `_located` (`optimizer_manifest.py:721`) reads a workspace manifest only as the shadow of a registered
  name (:723), so `<home>/optimizers/mine/pipeline.yaml` is `optimizer_unknown`. A third party's manifest comes
  through a second entry-point group instead (`optimizer_contract.py:1048–1073`: `MANIFEST_ENTRY_POINT_GROUP`,
  `ManifestDir`, `_validate_manifest`, `_manifests`, `MANIFESTS`), a process-wide registry of what is a `Root`'s fact.
- **The decision:** a name resolves once (`store/dataset_access.py::resolve_dataset` is the model): a shipped name
  keeps its shipped directory, its install file a shadow as today (`Root.shadow`: a file, never its directory, so its
  key stays its fingerprint); a name no shipped folder holds takes the install's `optimizers/<name>/`. One resolver
  and one lister, both taking the `Root`, in `optimizer_manifest.py`; the group, `ManifestDir` and `MANIFESTS` are deleted. The example keeps its node entry points and ships its folder; its README says where it
  goes. `behaviour_key` (:1056) already keys a manifest outside the package by its files and reached engine.
  `resolved_schemas.json` is read beside the shipped folder (:749): a workspace manifest whose node binds a reply
  model none ships for is refused at selection, named. A switch (`extends`, `swap`) resolves through the same resolver.
- **Doors:** `optimizer_roster` (REST, webapp picker; its `origin` is the tier, never an entry-point label), CLI
  `new`, `/potter-run`, `embedded_run.py` and an L4 inner run's optimizer, all through `select_optimizer`. A rule
  fact: a folder of capo's nodes under a new name and its own `capo_mutate/1` text selects, lists and keys, no Python.
- **Holders:** `optimizer_contract.py:1048–1073`; `optimizer_manifest.py:716–734, 749`; `maintenance/landing.py:28,
  121, 153`; `pipeline_responses.py:11, 337–342`; `scripts/offline_run.py:118, 2049, 2073–2074, 2295, 2736`;
  `scripts/offline_world.py:35, 693`; `scripts/build_optimizer_schemas.py:16–19, 37–50`;
  `scripts/gatehouse/optimizer_plugin.py` (where the example's folder is laid); the example's `members.py:15, 41`,
  `pyproject.toml:19`, `README.md:8, 17, 49`; `docs/developer/node-standard.md:65`, `offline-run.md:90`,
  `code-debt-cleanup.md:765–766`.
- **Probe:** `git grep -cE "MANIFEST_ENTRY_POINT_GROUP|ManifestDir|MANIFESTS\b|optimizer_manifests" --
  'promptpotter/*.py' scripts examples` 36 → 0; `land-data --dry-run` on a copied BASE home names nothing.

## Owns
The defs and holders above. **Shared files:**
- `assets/behaviour_keys.json`, `estimator_corpus.json`: every chain regenerates; the lander regenerates once on the
  merged tree. `window-c`'s `race.py` edits re-key capo, capo-pobb and gepa too: report each key's cause apart.
- `pipeline_responses.py`: this chain `optimizer_roster` (:335–342); `knobs-model` `_knob_rows`.
- `capo|gepa|levi/members.py`: this chain the proposer classes and `MEMBERS`; `knobs-model` the `*Knobs` models'
  fields and `couplings`. `optimizer_contract.py`: this chain `LlmNode` (:542–567) and :1048–1073; `RewriteKnobs`'s
  fields are `knobs-model`'s.
**Never touch:** `race.py`, `row_policy.py`, `descriptors.py`, `fence.py`, `variation/`, `potter/**`, `config_map.py`,
`maintenance/steps.py`, `domain/pipeline_manifest.py`'s models, `domain/pipeline_schema.py::NodeKind`; `window-c`'s
`crowning_bar.py`, `statistics.py`, `adaptive_queue_mechanism.py`, `inner/tasks.py`, `run_standing.py`, `mask/load.py`,
`campaign_config.py`, the round vocabulary; `knobs-model`'s `_member_couplings`, `_draw_couplings`, `_starves_shots`.

## Proof
- **Per link:** its probe and `gate.py --changed`; `ladder_edges`, `piece_edges` and the surface ledger, none raised.
- **At the tip:** the full gate, then `gate.py --against 529c5856a`: capo, capo-pobb, gepa, levi MOVE, old → new, each
  with requests and decisions equal; potter, the estimator and `WORLD` UNMOVED. Regenerate `behaviour_keys.json`, the
  optimizer schemas and the generated files from a green build. `--only optimizer-plugin` green on the folder.
- **Docs, same commit:** `node-standard.md` (:65), `offline-run.md` (:90), `candidate-elimination.md` where it names a
  moved def, the example's README. No paid run; no peer data run (held).

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- `unfit_pipeline` asks `isinstance(knobs, RewriteKnobs)` (`optimizer_contract.py:1104`): a knob base standing in for
  what the member declares it writes.
- `Children.refusal` asks `hasattr(member, "variation_mode")` (:360): an attribute sniff for "is a proposer".
- `resolved_schemas.json` is generated beside a shipped manifest and read by path (:749): derivable at selection.
- A node's name IS its member (`NODE_MEMBERS` by manifest node name, 17 reads in `optimizer_manifest.py`).

## Next pass (by def)
1. **A manifest row names its kind** [landing key, one key-only step; peers' keys]: `ManifestNode` (`domain/
   pipeline_manifest.py:46`) gains the kind a row instantiates, so a folder holds two rewrites under its own names
   and `capo_crossover`, `capo_mutate` leave `capo/members.py`. After link 1 proves the kind on eight users.
2. **The tenant tier** [landing key, a `KINDS` row]: an account's own `optimizers/`, its writer door at all five.
3. **A template that drops its node's reply form** [operator's decision: it changes what an overlay and an L4 outer
   may lay]: refused at selection, or a refused child per paid call as today.
4. **Keep-rule and sampler kinds** (move 10 iii): `Pareto`, `MapElites`, `PopulationSelector`; `Blocks`, `Minibatch`,
   `ProxyCss`. Only when #95 or #96 brings each kind's second user.
5. **#94's knobs** on the kind's rows, after `knobs-model`. **Potter's wire batch** is potter's window, never here.

**Push:** `arc/rewrite-kind`. **Report** (`out/rewrite-kind-report`, ≤400 words): links +added/−deleted; probes; link
1's sort table; link 2's premise; every digest and key old → new or unmoved, with its cause; the landing key; gate;
Rows; Symptoms.
