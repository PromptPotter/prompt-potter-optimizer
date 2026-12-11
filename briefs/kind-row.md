# kind-row: a manifest row names the member it instantiates; two rewrites in a folder need no Python

**BASE:** `8a8925e17` (origin/release/next). Every file:line was read there. `common.md` binds you; where it differs,
this brief wins: **a reshape ships ONE step in `application/maintenance/steps.py::STEPS`, a pure translator, never a
wipe** (operator, 12-04), and `gate.py --against` takes a revision (`--against 8a8925e17`), no `/tmp/hb` home.
**Keys at BASE** (`assets/behaviour_keys.json`, `maintenance/landing_key.json`): capo `a8a298a7d73a54ab`, capo-pobb
`c90fe928be629e64`, gepa `6c2f6c39bb100b89`, levi `0e04b1de3b4c74cd`, potter `8a4054bdd07e414c`, estimator
`3f9308d1ccaa0e83`, `WORLD` `5`, landing key `973c27ee2973b68d`. The five `treatment:<name>` digests are in no file:
your first command is `python scripts/offline_run.py --digests` at BASE, kept. **Link 1 moves none of these.** Link 2
moves the landing key, all five treatment digests, and the capo and capo-pobb fingerprints; gepa and levi move only
through `rewrite.py`'s keyed AST. Potter's fingerprint has no path to this chain: a move of it is a failed proof.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- `decisions.md` § 0013 (:93) and `backbone-v2.md` § An optimizer is yaml (:65–71): an optimizer is yaml over one
  library, and a user's own is a folder. c6b5d59a6 landed the rewrite kind and the folder reader, but the library's
  key is still the manifest's node name (`optimizer_contract.py:1012–1013`), so a folder cannot hold a second rewrite
  under its own name: `capo_crossover` and `capo_mutate` are two registered instances differing in data alone
  (`capo/members.py:323, 325`), and every #94–#96 preset would add another.
- An llm row naming no registered member is silently no member (7 name sniffs in `optimizer_manifest.py`): a state
  the system enters and never reports.

## Where the plan is wrong
- **The step is no key-only step.** Once the two names leave the registry, a BASE-written
  `<home>/optimizers/*/pipeline.yaml` holding those rows stops selecting: a shadow of capo, and an own folder of
  capo's rows, which the landed fact lays (`tests/rules/test_optimizer_manifest.py:135–148`). `landing.py::_shadow_why`
  (:464) runs exactly those files at a landing. So the one step translates, and its body is the same decision as
  "what a row with no member means".
- **"All five behaviour keys move, potter's included" names two things as one.** The manifest dump feeds
  `Treatment.manifest` alone (`optimizer_manifest.py:557–571`): all five `treatment:*` digests move. A fingerprint
  hashes decisions, requests and the unrun AST of member files and the toolkit they import
  (`offline_run.py:2096, 2135–2157`); potter's members, `race.py` and `variation/` import neither `rewrite.py` nor a
  manifest module (measured: 0 files). Potter's stored rows re-key by its treatment digest, never by its fingerprint.
- **The field cannot be called `kind`.** `PipelineNode.kind` (`pipeline_schema.py:555`) and `NodeMember.kind`
  (`optimizer_contract.py:470, 1027`) are the `NodeKind` the yaml spells `type`. § 0013's "node kind" is the library
  entry, which the code calls a member (`NODE_MEMBERS`, `NodeMember`, `member_nodes`). The field is `member`.
- **rewrite-kind's symptom counted 17 reads; the fact has 30**, plus 8 `llm_nodes()` reads by node name. The field
  at 38 sites would be a patch: link 1 gives node → member one owner first, and moves no key.
- **Dropped, each a Next pass:** every member taking its row's name (potter's nodes are named in its own code), the
  row-built race (`race.py` is `accept-knobs`'s), `type` leaving a member row, the tenant tier.

## Links (one commit each)
**Doors:** all five entries select through `optimizer_manifest.py::select_optimizer` and list through
`pipeline_responses.py::optimizer_roster`; both links land at or below them. No route and no served type moves
(`ManifestNode` is in `docs/specs/data-root.generated.json` alone: expect no ts or openapi diff, and say what moved).

### 1. The selection owns node → member [no key]
- **Wrong:** the 30 reads above ask a process-wide registry "which member is this node" by the node's name, and
  `resolved_overrides` (`optimizer_manifest.py:1135`) asks it with no selection at all, dropping the levers of a name
  it does not find (`inner/spawn.py:100–103::inner_campaign_id`, the L4 door).
- **The decision:** one builder in `optimizer_manifest.py` turns a manifest's rows into `{node: member}` (at this
  link still by the row's name), and `ManifestSelection` holds it. Every read of a node's member asks the selection:
  `SelectedOptimizer` (`optimizer_contract.py:175`) gains the read, so `unfit_pipeline` (:1099), `node_context.py:712`,
  `config_map.py:75, 174` and `pipeline_responses.py:328` stop importing the registry. `_round_plan`, `_reach`,
  `_knobs`, `_carrying_knobs` and `_steer_levers` run before a selection exists and take the built map.
  `resolved_overrides` takes the inner's selection; every inner campaign id stays byte-equal. If no caller of
  `inner_campaign_id` holds one, stop and name the def. `NODE_MEMBERS` stays the library, read whole where the
  question is "every registered member".
- **Holders:** `optimizer_manifest.py:218, 220, 238, 292, 377, 385, 434, 455, 488, 500, 584, 593, 616, 657, 690–715,
  874–902, 957–996, 1063, 1138`; `optimizer_contract.py:175, 1078–1079, 1099`; `scripts/offline_world.py:571`,
  `offline_run.py:2143`, `build_optimizer_schemas.py:20–33`; `tests/rules/test_optimizer_manifest.py:106`.
- **Probe:** `git grep -cE "NODE_MEMBERS\.(get|table)" -- 'promptpotter/*.py' scripts` 30 lines in 10 files → 7 (the
  builder, and six registry-wide reads: `landing.py:127`, `tree_lens.py:40`, `optimizer_contract.py:1079`,
  `complexity_ledger.py:926, 961`, `offline_run.py:2296`); `git grep -c "llm_nodes()" -- 'promptpotter/*.py' scripts`
  11 → 2 (the def, `potter/validators.py:225`: untouched); `git grep -cE "in (NODE_MEMBERS\.)?table\b" --
  promptpotter/application/optimizer_manifest.py` 7 → 1 (the builder's, which link 2 takes to 0).

### 2. A row names its member; capo's two rewrites are rows [landing key + step; treatments ×5; capo, capo-pobb]
- **Wrong:** as § Why. `member` collides with nothing on a manifest row (`^\s+member:` in domain models: 1,
  `records/passes.py:73`, another model; in any yaml: 0). `member_data`: 0 hits in the repo.
- **The decision:**
  - `ManifestNode` (`domain/pipeline_manifest.py:46`) gains `member: str | None` and `member_data: dict | None`.
    `member` is the library name the row instantiates; the registry's key is that name
    (`ENTRY_POINT_GROUP`'s docstring), and the builder reads `row.member`, never the row's name.
  - **No `member` means one thing: the bench runs the row itself.** It is required on every row typed llm or one of
    `MEMBER_KINDS` (`pipeline_schema.py:169`) in an optimizer manifest, and refused on a measurement or gateway row
    and on the check-in's one llm row. No name fallback. The halves a `type` decides are `ManifestNode`'s own
    validator; the llm half is the builder's (an optimizer's) and `_one_checkin`'s (:119), since both manifests
    share the row. A row typed other than its member's `kind` is refused in the builder (nothing compares them at
    BASE).
  - **Structure is not config.** `config` is what an overlay, a steer and an L4 arm lay, typed by the knob model and
    served as knob rows. What a data-built member is made of sits beside `member`, typed by a model the member
    declares, validated in the builder and refused by the row's path. A member declaring none refuses a row that
    carries it; `rewrite` refuses a row without it. For a rewrite, every key is stated (as a knob is,
    `optimizer_contract.py:1061–1069`):
    ```yaml
    capo_mutate:
      type: llm
      member: rewrite
      member_data:
        form: tag                      # tag | fence | array (`rewrite.py:66`)
        slots: {instruction: proposal} # each slot: `proposal`, or a parent's position (`rewrite.py:70`)
        changes: '{was}, rephrased'    # null: the child keeps its proposal's wording (capo_crossover)
    ```
  - `rewrite` is registered once, by the landing's loader beside the packages' (`landing.py:126`, as :120 registers
    the recursion's connector): `builtin_members` reads packages alone, and `optimizers/__init__.py`, `pools/` and
    `variation/` are files potter's key may reach. `capo_crossover` and `capo_mutate` leave
    `capo/members.py::MEMBERS`. Every other member stays
    one instance under its own name: a row naming it under another name is refused, named (Next pass 1). The
    subclasses (`CapoInit`, `GepaReflect`, levi's three, the example's `Propose`) keep their class and their name.
  - **The step** (`"973c27ee2973b68d"` → the new key): in each `optimizers/*/pipeline.yaml` under the home that
    holds `nodes`, every row typed llm or a member kind gains `member: <its name>` (at the key it leaves, a row's
    name was its member); `capo_crossover` and `capo_mutate` gain `member: rewrite` and the data
    `capo/members.py:323, 325` held (`tag`; `{mother: 0, father: 1}`, null; `{instruction: proposal}`,
    `'{was}, rephrased'`). A switch (`extends`) holds no rows; the check-in shadow needs nothing. **It inserts lines
    and never re-emits the file**: `steps.py:1140` re-emits an origin through `yaml_text`, but a manifest's
    comments are its operator's (the shipped ones cite the paper per value). The lines take the file's own line
    ending; the step proves the result parses to the BASE document plus the new keys, and refuses a file it cannot
    do that to, named. A row whose name no member answers is then refused by `_shadow_why`, named.
- **Faithful means:** capo's and capo-pobb's requests and decisions equal BASE: every `changes_description`, the
  two-parent refusal (`rewrite.py:161–162`) and the skip of a failed child (:164) byte-equal.
- **Holders:** `pipeline_manifest.py:46–53`; the builder; `optimizer_contract.py:1012–1013` and `NodeMember` (:464);
  `rewrite.py:107–128`; `capo/members.py:29, 318–328`; the four shipped manifests and
  `examples/optimizer-plugin/example/pipeline.yaml`; `steps.py:1478–1484`; `landing.py:464–475`;
  `scripts/offline_world.py` (its `templates` by node); `tests/edges/test_inner_tasks.py:251`,
  `tests/rules/test_optimizer_manifest.py:135–148`, `tests/edges/test_landing_steps.py`; docs
  `developer/node-standard.md:3, 65`, the example's `README.md:9`, `code-debt-cleanup.md:753–754`.
- **Probe:** `git grep -cE "capo_crossover|capo_mutate" -- 'promptpotter/*.py'` 2 → 0;
  `git grep -cE "^\s+member: " -- promptpotter/assets examples` 0 → 36 (33 shipped rows: capo 12, gepa 4, levi 5,
  potter 12; the example 3; the 4 measurement rows and the check-in's row none).
- **The rule fact** (red at BASE: `'reword' is not registered`): `<home>/optimizers/mine/pipeline.yaml`, capo's rows
  with its two rewrites renamed `merge` and `reword`, each `member: rewrite` with its own `member_data` and
  template, and no `.py` beside it. It selects; `optimizer_names` and `optimizer_roster` list it; `reword` proposes
  under a seated context as `tests/edges/test_inner_tasks.py:234–251` seats capo's (if a folder's optimizer cannot be
  seated there, stop and name the def) and its child lands with its row's `changes`; `behaviour_key` differs from
  capo's and moves when a `member_data` value does. **The step's fact:** a BASE home holding a commented CRLF capo
  shadow, an own folder of capo's rows, a capo-pobb switch shadow and a check-in shadow lands, each selects after,
  and every byte outside the inserted lines is the operator's.

## Owns
The defs and holders above. **Shared files** (edit only your defs):
- `application/maintenance/steps.py::STEPS`, `landing_key.json`, `assets/behaviour_keys.json`,
  `estimator_corpus.json`, `docs/specs/data-root.generated.json`: this chain appends its own step and regenerates
  them for its own proof. Five sibling chains land in the same merged landing; the lander re-chains the steps and
  regenerates every one of these once on the merged tree. Report your step's body and each key's cause apart.
- `optimizer_manifest.py`: yours the builder, the member reads, `resolved_overrides`; `_carrying_knobs` changes only
  where its member comes from (what it writes onto `PipelineNode` is `node-document`'s). The couplings reads
  (:457–475, `_refuse_couplings`) and `config_map.py:174`'s `coupling_decls` are `accept-knobs`'s but for the member's
  source expression.
- `inner/spawn.py`: yours `inner_campaign_id` (:100–103); `_cell_transcript` is `replayed-cell-reads-its-run`'s.
- `optimizer_contract.py`: yours `SelectedOptimizer`'s one read, `NodeMember`'s builder hook, :1012–1013, :1099.
**Never touch:** `race.py` and `gepa/members.py` (`accept-knobs`); `domain/pipeline_schema.py`, `potter/dispatch/**`,
`l4/cells.py` (`node-document`); `archive_queries.py`; `potter/escalation.py`, `CycleMintedRecord` (`fork-ask`);
`jobs/launcher/opening.py`, `runner/entry.py` (`opening-exit`); `potter/**`, `variation/`, `pools/`, `levi/members.py`
(each moves a fingerprint this brief says stays); `domain/pipeline_parsing.py`; `scripts/gate.py`, `gatehouse/*`
(`optimizer_plugin.py` is read; if it spells a row, stop and name it).

## Proof
- **Per link:** its probe and `gate.py --changed`; `ladder_edges`, `piece_edges` and the surface ledger, none raised.
- **At link 1's tip:** `gate.py --against 8a8925e17`: every fingerprint, treatment digest, the estimator, the landing
  key, `WORLD`, every decision and request UNMOVED.
- **At the tip:** the full gate, then `--against 8a8925e17`. MUST be named old → new: the landing key; `treatment:`
  capo, capo-pobb, gepa, levi, potter (cause: the row's two fields in the dump); fingerprints capo, capo-pobb
  (cause: `MEMBERS`). Named moved or not, with its cause: gepa, levi (`rewrite.py`), the estimator. UNMOVED:
  potter's fingerprint, `WORLD`, every optimizer's requests and decisions. `land-data --dry-run` on the step fact's
  home names this step and its counts and nothing else; `--only optimizer-plugin` green.
- **Docs, same commit.** No paid run; no peer data run (held). The live box's shadows are the lander's dry run.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- A row's `type` restates its member's `kind`; § 0013's "node kind" and the code's `NodeKind` are two things.
- `Race("paired_t", …)`, `Race("pobb", …)`, `Race("minibatch_gate", …)` (`capo/members.py:321`,
  `potter/members.py:688`, `gepa/members.py:271`): the same instance-by-name shape, its datum a class.
- Potter names its own nodes in code (`potter/escalation.py:257`, `potter/validators.py:225`).
- `_schemas` binds an install folder to every shipped registry's reply models (`optimizer_manifest.py:750–756`).
- `Rewrite.form` defaults to `tag` on the class (`rewrite.py:120`): a code default beside a declared one.
- `member_data` is filed as a bare `dict`, as `ManifestNode.optimizer` is (`code-debt-cleanup.md:602`): the landing
  key cannot see a later reshape of what a member declares.

## Next pass (by def)
1. **Every member takes its row's name** [potter's fingerprint]: after potter's code names no node.
2. **`type` leaves a member row** [landing key, a step]: derived from the member; kept where the bench runs the row.
3. **A race is a row** [capo, gepa, potter]: its test named in `member_data`; after `accept-knobs` lands.
4. **The tenant tier** [landing key, a `KINDS` row]: an account's own `optimizers/`, its writer door at all five.
5. **A template that drops its reply form** [operator's decision]: refused at selection, or per paid call as today.

**Push:** `arc/kind-row`. **Report** (`out/kind-row-report`, ≤400 words): links +added/−deleted; probes before →
after; the step's body and its fact; every fingerprint, treatment digest and the landing key old → new or unmoved,
with its cause; the estimator; shared files touched by def; gate; Rows; Symptoms.
