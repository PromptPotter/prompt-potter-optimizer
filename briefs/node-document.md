# node-document: a node's keys are read as one table (the read half of the typed node document)

**BASE:** `8a8925e17` (origin/release/next). Every file:line was read there. `common.md` binds you; where it differs,
this brief wins: a reshape of filed data ships ONE step in `maintenance/steps.py::STEPS`, never a wipe (operator,
12-04), and THIS chain ships none; `gate.py --against` takes a revision (`--against 8a8925e17`), not a home.
**Keys at BASE** (`assets/behaviour_keys.json`, `maintenance/landing_key.json`): potter `8a4054bdd07e414c`, capo
`a8a298a7d73a54ab`, capo-pobb `c90fe928be629e64`, gepa `6c2f6c39bb100b89`, levi `0e04b1de3b4c74cd`, estimator
`3f9308d1ccaa0e83`, world `5`, landing key `973c27ee2973b68d`.
- **Link 1 moves NO key**: it edits no member package and no toolkit file (`offline_run.py::unrun` :2135 keys
  `member_files`, a built-in's whole package, `optimizers/__init__.py:22–30`, and the toolkit, `_toolkit` :2130).
- **Link 2 may move POTTER alone, by unrun AST alone** (`_unvouched` :2163: a statement the straight run never
  reached, a module-level statement, a scope's bound import names). Name it old → new or unmoved, with the statement
  that moved it. Its requests and decisions are byte-equal: one that moves is a bug, never a regeneration.
- **The estimator cannot move**: it hashes `inner_half()` (:938–940), the inner decisions and requests, no AST. No
  peer's keyed file (its package, the toolkit) is edited, so the four stay. `WORLD` stays `5`.
- **The landing key stays.** Any pydantic field added to or taken off `PipelineNode` moves it (see below): a link
  that needs one stops and is named. No served type moves: `openapi.generated.json` has no diff.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- Target, `code-debt-cleanup.md` § 07 (:568–572): "one typed node document every door parses", knobs a view on it.
  `backbone-v2.md:57`: anything with tunables is one shape.
- A key's facts are assembled per reader. `PipelineNode` (`domain/pipeline_schema.py:552`) stores seven per-key
  fields (:557–567) beside `knob_schema` (:585), and `node_config_schema` builds a `NodeConfigParam` from the seven,
  then overwrites eleven of its facts with `knob_row` where a member declares the key (:1233–1252).
- Potter derives "what L1 may write on this node" at four renders, each its own way (link 2). Two of them disagree
  on the key set today (Symptoms).
- The filed half (the stored fields become one map, with its step) then edits one def and no reader.

## Where the plan is wrong
- **The rows moved:** "The node document is typed two ways" is `code-debt-cleanup.md:594–606`; "`PipelineNode`'s
  per-key fields are the parse-side copy of the knob table" is `:647–652`.
- **"The seven fields go" IS the filed half; it cannot ride link 1.** `FoldBasis.chain` is a `PipelineSchema`, dumped
  whole (`domain/fitness_fold.py:362–367`) into every cycle ledger's `fold_basis` line (`records/passes.py:112–116`)
  and parsed back (`cycle_state.py:593`). The landing key hashes every record kind's schema (`domain/kinds.py:38–43`,
  `scripts/build_specs.py:85–88`); `882efc640` added `reply_form` and moved it. `steps.py:300–307, 329` reads four of
  the seven off filed lines. So the row's re-test (6 at BASE) stays 6 here, and the row stays open, re-scoped.
- **No served shape holds the seven:** `PipelineNode` is in no route (`param_types` 0 lines in
  `openapi.generated.json`). The served half is narrower than planned: sending every row through `knob_row` would
  fill `summary` and plain `description` (:845–846) on rows that serve `""` and raw text today. Not here.
- **Two of the planner's four holders are no holders.** `potter/dispatch/bundle.py:179, 184` writes
  `NodeSearchNarrowing` (the campaign's declaration, which the row keeps). `domain/l4/cells.py:234–235` writes the
  DECLARATION (`optimizer.param_keys`, `param_types`) the outer files as `resolved_run.read.declaration`: the seat's
  half, never touched. Read by attribute, the node's fields have 20 reading lines outside the schema file, in 11
  files (sorted by hand from two greps: recount in your census): potter 5 (`catalogues.py:72`,
  `l1_wire_schema.py:135, 142`, `layer_state.py:136, 220`), the engine 15.
- **`knobs-model` § Next pass 1 tagged this [none].** Link 2 edits `potter/dispatch/**`, which potter's key reads.
- **"After `fork-ask`" holds for the typed bag, not here.** `ForkStart` (`command_payloads.py:342`; 7 lines, 3
  files) holds no per-key field; its `pipeline_overlay: dict[str, dict[str, Any]]` is the "typed two ways" row's
  (§ Next pass 2). `launching.py::_typed_steer` (:92, :94) reads `param_types` in a file `fork-ask` rewrites: it is
  LEFT, so this chain shares no file with `fork-ask` and runs abreast of it.
- **A detour, dropped:** moving the set readers (`"model" in node.param_keys`: `free_tier.py:94, 153`,
  `preflight.py:264`, `primitives.py:261`, `pipeline_resolve.py:144`, `offline_run.py:833`). The row's root keeps
  "its readers' set views derived", so they read the same name before and after the filed half.

## Links (one commit each)
**Doors:** both links land below every door. Link 1 is under `node_config_schema`, which every row read serves
(`pipeline_responses.py:315, 392, 513`: REST, the webapp's rows, `launching.py:113`). Link 2 is under potter's
dispatch hub, which every entry's round reaches. No route, no CLI verb, no served field moves.

### 1. A node's keys are one table; a row is built once [no key]
- **Wrong:** two sources of one key's facts, joined by an overwrite. `:1233–1249` builds the row from
  `param_kind` (:665–676), `param_types` (:1237) and `param_descriptions` (:1241); `:1250–1252` then replaces
  `kind`, `integer`, the four bounds, `nullable`, `options`, `permitted`, `description`, `summary` and sets
  `declared` off the knob's JSON Schema property. `bench/children.py:99, 121, 135` and `pipeline_overlay.py:28`
  read the same facts off the maps again.
- **The decision:** one def in `pipeline_schema.py` answers a node's keys as rows: the key, its kind (today's
  `param_kind`, which becomes a column), its JSON type, its description, its declared values, open or held, and
  the knob property where its member declares one. It is DERIVED on read from what the node stores: no pydantic
  field (the ledger), no cache (`model_copy` carries a cached value across `narrow`, `_carrying_knobs` and
  `schema_as_run`; :1032 says so). `node_config_schema` builds each `NodeConfigParam` once from the key's one
  source, no `model_copy`. `children.py::overlay_failures` and `pipeline_overlay.py::node_rule` read the row.
  What depends on the schema, not the node, stays where it is: `param_options`, `pinned`, `model_options`.
  Grep the new names first. `knob_row`, `typed_arm` and `pipeline_responses.py::_knob_rows` are unchanged.
- **Holders:** `pipeline_schema.py:557–567, 585, 665–676, 1184–1255`; `bench/children.py:95–135`;
  `domain/pipeline_overlay.py:23–30`; `tests/rules/test_layer_fold.py:118`, `test_node_surface.py:34`,
  `tests/edges/test_served_reads.py:146`.
- **Probe:** `git grep -c 'model_copy(update={"declared"' -- promptpotter/domain/pipeline_schema.py` 1 → 0;
  `git grep -cE "\.param_(types|descriptions)\b" -- promptpotter/application/bench
  promptpotter/domain/pipeline_overlay.py` 2 (two files) → 0; the same pattern in `pipeline_schema.py` 4 → only
  inside the table def.
- **First, pin the bytes:** at BASE dump `node_config_schema` as JSON for each of the five optimizers' own rows
  (`pipeline_responses.py:315`, the knob rows and their `declared`) and for the offline world's potter campaign
  (:392). The same dump at the tip is byte-equal.
- **PLAUSIBLE, prove it before the row build:** `:1252` is a `model_copy(update=…)`, which validates nothing, and
  `StrictModel` (`strict_model.py:12`) is lax. A knob's integer bound in `minimum: float | None` may serve `1`
  today and `1.0` once a constructor validates it. If the dump moves, the row build is the served half (§ Next
  pass 5): keep the overwrite, land the table and its two readers, and say so. Never coerce around it.

### 2. Potter's offer is read once [potter, by unrun AST alone]
- **Wrong:** "the keys L1 may write on a node, and each one's form" has four readers and no def.
  `l1_wire_schema.py:129–147` takes `node_param_keys()` ∩ `offers_param`, splits nested by `param_types`, described
  by `description_keys`, and types the rest by `param_options` or `param_types`. `catalogues.py:64–103` takes the
  same set and splits it again. `layer_state.py::critique_axes` (:125–139) walks `param_keys` of `running_nodes`
  instead. `_r_rebase_capability` (:220) asks for one key. A lever's facts sit in two name switches:
  `bundle.py:36–37` (who is offered `layout` and the rename) and `l1_wire_schema.py:64, 66` (its property).
- **The decision:** one def in `bundle.py`, beside `offers_param`, yields link 1's rows that a proposal may write
  on a node under `schema_field_rename`: each row's group (plain, nested, described), its options and its wire
  property. The wire, the catalogue and the unlock read it; `_nested_param_property` and the name switch meet in
  it. `critique_axes` is LEFT on its own walk (:136): it reads a wider key set, so moving it either narrows the
  prompt or passes a flag that steers the callee. It is § Next pass 3.
- **First, pin what the world never runs** (the code that moves the key is unrun, so no `requests/` diff sees it):
  at BASE dump `build_l1_response_schema`, the catalogue's text and the unlock for schemas that reach each branch:
  a described key with no menu (`desc[:40]`), the rename locked and unlocked, a node with a layout, an indistinct
  rung, a toggle. `tests/rules/test_pipeline_schema.py:48, 74–80` builds such schemas. The tip's dump is equal.
- **Faithful means:** every request byte-equal. The catalogue's `desc[:40]` (:90), the enum preview and its
  `identical here` note (:82–88), the wire's field order (:137–149: plain sorted, nested sorted, described in
  declared order) and its assert (:150) are the contract.
- **Holders:** `potter/dispatch/bundle.py:32–38`; `l1_wire_schema.py:24, 61–73, 129–150`;
  `injections/catalogues.py:62–104`; `injections/layer_state.py:214–222` (the `unlockable` expression alone;
  `fork-ask` owns what `rebase_offered` reads); `injections/l1_failures.py:70` (the third caller of
  `node_param_keys()` in potter: read it, move it only if it asks the same question);
  `tests/rules/test_pipeline_schema.py:13–14, 48, 74–80`; `docs/concepts/dispatch-hub.md:215, 220` (the signal
  table names the reads).
- **Probe:** `git grep -cE "\.(param_keys|param_types|param_descriptions)\b" --
  'promptpotter/application/optimizers/potter/*.py'` 5 (three files) → 1 (`layer_state.py:136`, left); `git grep -cE 'param in \("layout"|param
  == ("layout"|SCHEMA_RENAME_PARAM)' -- promptpotter` 4 (two files) → one def's lines, in one file;
  `git grep -cE "node_param_keys\(\)" -- promptpotter/application/optimizers/potter` 3 → 1 or 2 (say which).

## Owns
The defs and holders above. **Shared files** (five chains land with you in one merge; edit only your defs):
- `domain/pipeline_schema.py`: yours the table def, `param_kind`, `node_config_schema`. Never `NodeKind`,
  `NodeSearchNarrowing`, `ManifestNodeOverlay`, `narrow`, the seven fields' declarations.
- `assets/behaviour_keys.json`, `estimator_corpus.json` and every generated file: you regenerate them from a green
  build for your own proof and say so; the merge regenerates them once on the merged tree.
**Never touch:** `PipelineNode`'s stored fields and anything `FoldBasis` dumps; `domain/pipeline_parsing.py` (the
declaration's reader); `domain/l4/cells.py`; `NodeConfigParam`'s fields; `maintenance/steps.py`;
`commands/launching.py`, `domain/command_payloads.py`, `escalation.py::rebase_request`, `CycleMintedRecord`
(`fork-ask`); `domain/pipeline_manifest.py`, `optimizer_manifest.py`, capo's members (`kind-row`); `race.py`, gepa's
gate, every knob model (`accept-knobs`); `inner/spawn.py`, `archive_queries.py` (`replayed-cell-reads-its-run`);
`jobs/launcher/opening.py` (`opening-exit`); `scripts/gate.py`, `scripts/gatehouse/*`.

## Proof
- **Per link:** its probe and `gate.py --changed`; `ladder_edges`, `piece_edges` and the surface ledger, none
  raised (link 1 adds a `dict[str, Any]` reader in `domain/`: check `domain_any_maps` before you build).
- **At link 1's tip:** `gate.py --against 8a8925e17`: every fingerprint, the estimator, `WORLD`, every optimizer's
  decisions and requests UNMOVED; the row dump byte-equal; `openapi.generated.json`, `served-values.generated.ts`
  and `landing_key.json` with no diff; `land-data --dry-run` on a copied BASE home names nothing.
- **At link 2's tip:** the full gate, then `gate.py --against 8a8925e17`. Beyond the digests, `diff -r` each leg's
  `requests/` between a BASE home and the tip's, the L4 leg's outer and inner halves and the rebasing leg (its wire
  withholds the rename lever, `offline_run.py:956`): no byte differs. Potter old → new or unmoved, with its cause;
  the estimator, the four peers, the landing key UNMOVED. Regenerate from the green build.
- **Docs, same commit:** `dispatch-hub.md:215, 220`; `code-debt-cleanup.md:647–652` cut to its open half (the stored
  fields and their step; its re-test stays 6 → 1). No paid run.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- `critique_axes` walks `param_keys` of `running_nodes` (`layer_state.py:136`); the wire and the catalogue walk
  `node_param_keys()` (no never-axis, no pinned key). The critique may name an axis the wire withholds.
- A lever is two strings and two name switches: `outer_levers` is `{name: json type}` (`potter/members.py:215`,
  `injections/registry.py:63`), re-declared as `param_types` in `cells.py:235`, its property rebuilt by name.
- `param_options` reads `param_values_narrowed` to tell a campaign's list from the dataset's (:1114): a flag
  keeping two layers of one map apart.
- `steps.py::_effort_floor` restates `PipelineSchema.effort_floor` over filed dicts (:297–312): a step's own
  history, it stays.

## Next pass (by def)
1. **The stored table** [landing key, ONE step; no behaviour key, no served type]: `PipelineNode`'s seven fields
   become one key → facts map with one attribute → composition table under `narrow` (:1268–1303), the set views
   derived. The step translates each `fold_basis` line's `basis.chain.declared_nodes`. Proof: a BASE home lands, no
   line refused; no instrument id moves (`session.py:148` reads the bank and the params, never the schema).
2. **The typed bag** [after `fork-ask`]: the row at `:594–606`. `ForkStart.pipeline_overlay`, `CycleStart`'s bags
   and `_typed_steer`'s two reads; proven by banked `config_key`s recomputed equal.
3. **The critique names only what the wire offers** [potter's requests: the operator's word]: the first Symptom.
4. **A lever declares its property** [the outer's declaration: the seat's half]: `outer_levers` carries the JSON
   Schema property; `cells.py` and the two switches read it.
5. **Every row through `knob_row`** [served `NodeConfigParam`]: `summary` and plain `description` on every row.

**Push:** `arc/node-document`. **Report** (`out/node-document-report`, ≤400 words): links +added/−deleted; probes
before → after; the row dump and the `requests/` diff; potter old → new or unmoved with its cause; the estimator,
the peers and the landing key; gate; Rows; Symptoms.
