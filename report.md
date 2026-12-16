# r10d report: a layout is its member class's declaration

[base `fe749377e062dc485da7c9ff7c58e1414680e79b` TAKEN (`origin/scn/r10d`; parent `a866de0d4` = release/next; `origin/main` last commit Sat Dec 12 01:54:04 2026 +0100)] [census TAKEN: class 1 41 lines (31 in 10 package files); class 2 6 hits, 2 this root; class 3 2 literals, 7 call sites; no new hit, no cut; `roster_one(L2Context)`'s raise: `L1Generate.round_facts` takes the L2 row as `next(...)` over `selected.member_nodes` / `selected.member`, `None` where none, so no L2 block is read] [probes, seven, TAKEN] [rule TAKEN: base red, tip green] [review read TAKEN] [`--against`: 90 legs `UNMOVED; derived UNMOVED`; `potter/renamed-rows: no base`] [keys TAKEN: potter `f896d8b1067b169b` → `4544ae90bb20fa73`, no other; `estimator` unmoved] [`--digests` TAKEN: `treatment:potter` `b9df6d98f1c1b213` → `22aada3276381376`, the others equal] [landing key unchanged] [`doc-claims`: its one red, `docs/specs/roadmap.md` § R27 → `dispatch/layout.py::L1_CRITIQUE_LAYOUT`] [tip diff: § File set plus `BASELINE` and `behaviour_keys.json`; judge files and `optimizer_manifest.py` empty]

**Commit** `e52cd1312` `refactor(potter): a layout is its member class's layout_spec` (`arc/r10d`): `promptpotter/` Python +266 / −227, plus 1 line of keys (`--shortstat` over promptpotter tests webapp: +269 / −230); tests +2 / −2 (the re-point). `package_lines` 107657 → 107696, BASELINE raised and named in the body (a spec's validator replaces the loop, four `layout_spec` bindings, `PotterView.generate_layout`, `LayoutNode.complete`, the review's two rows). `test_lines` 17575 → 17575, `test_facts` 234 → 234. No test added or deleted.

**Probes** (base → tip): `NODE_LAYOUTS` in promptpotter tests docs/concepts 12 files → 0; `layout("l1_generate")` 2 → 0; `node.name not in NODE_LAYOUTS` 1 → 0; `class LayoutNode` 1 → 1; `build_optimizer_schemas` in schemas.py 1 → 0; the four `_LAYOUT = ` 0 → 4; `nodes.get("l[12]_` 2 → 0.

**Rule** `a_renamed_row_runs_its_member`, leg `potter/renamed-rows`. Base: `…justlogic.d234__df9008::cycle_a64b155c228a ended adapter_output_owed: round 1 crit, run 3x: 'crit'` (1 failed, 43 passed). Tip: `journeys` ok, 44 passed, the `l1_layout` clause included.

**Review read** (renamed leg, tip `readout.log`): rounds 1–3 `behaviour check targets_a_cluster: ✓ 3/3 …` … `mechanism_english: ✓`, `behavior_pass_rate: 1.00`, read at `gen`; round 4 `l2_behavior_pass_rate: 0.67`, `l2_fires: 1`, read at `steer`. The base cannot run it: the leg ends owed in round 1.

**Gate** `python scripts/gate.py --py --web --against fe749377e…`: 32 checks, 2 red, both expected: `doc-claims` (above), `equals-main` only for `potter/renamed-rows: no base`. The rest green, `layering` included.

**Operator:** a banked L4 outer cell of a potter seat is asked again, paid; a standing potter campaign with a closed round diverges on a plain `resume`. Run no paid potter L4 between this landing and r19c's. Wipes: none. Decided in-run: `PotterView.layout` / `generate_layout` are cached properties; `resolve_node_layout`'s raise no longer names the node (it holds a spec).

## CHANGELOG lines

- An optimizer whose rows you renamed in your own manifest now runs: each row shows and steers the layout laid on it.
- Potter's banked L4 cells are measured again, and a potter campaign started before this release reports on resume that its optimizer changed.

## Rows closed

None whole. Closed half of **A renamed potter row dies at render; a lever read by library name gets the floor layout**: the render (`DispatchHub.fill`, `PotterView.layout`), the floor read (`l1.py`, `injections/layer_state.py`), the review's audit reads (`behavior_checks.py`'s four block readers, at `ValidatorContext.l1_row` / `l2_row`), the table itself and the `dispatch/schemas.py:1` docstring. The four `recombination_host` literals (`injections/catalogues.py:195,201`, `l1.py:107,169`) stand: they compare a knob's value, a `Literal` of member names, and look no row up.

## Rows to file

- **An outer's layout edit of an inner row is shaped and judged by that row's name** (r10d, 12-16): potter's `dispatch/l1_wire_schema.py::_lever` and `optimizers/potter/validators.py::l1_inner_layout_applies` find an inner node's layout by reading its row name as a library name (`optimizer_contract.py::llm_nodes`), since the L4 dataset's schema carries a lever's name and JSON type alone (`domain/l4/cells.py::CellOptimizer`); an inner row named apart from its member is offered no `layout` and its proposal goes unjudged, silently. Root: the cell optimizer states each lever's wire schema as its member declares it, and the outer reads it off the target node. Chain r10e (files: `optimizer_contract.py::LlmNode.outer_levers`, `optimizer_manifest.py::ManifestSelection.outer_levers`, `inner/tasks.py::cell_optimizer`, `domain/l4/cells.py`, `domain/pipeline_schema.py::ParamFacts`, potter's `dispatch/l1_wire_schema.py` and `optimizers/potter/validators.py`; every symbol resolves at `d416abca2`), WAITS-ON r10d and r19b landed and its judge h10d frozen (a nested leg whose inner panel holds a renamed potter). `promptpotter/application/optimizers/potter/dispatch/l1_wire_schema.py:71` holds a second private `_lever` beside `inner/tasks.py::_lever`, two concepts under one word (r19b's report): r10e renames or deletes it. **Re-test:** that leg's outer request offers `layout` on the renamed inner row.

Ledger hunk for the lander: the row at `docs/specs/code-debt-cleanup.md:377-381` is cut to the open half above. `docs/developer/offline-run.md`: h10c's `potter/renamed-rows` row is filed with this landing.

## Symptoms

- `dispatch/l1_wire_schema.py:71-77`, `validators.py:212-220`: they read `llm_nodes().get(<row name>)` and its `layout_spec` where a `LayoutNode`; what they answer is unmoved, the name is still a library name (r10e's, above).
- `dispatch/layout.py::resolve_node_layout`: its refusal no longer names the node; a caller that wants the row in the message has none to hand. Suspected root: the raise is an invariant breach (a writer's check failed), so the traceback carries the row's frame.
