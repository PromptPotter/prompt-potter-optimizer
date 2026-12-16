# h10d report

**Checklist:** (1) done (2) done (3) done (4) done (5) done (6) done (7) done (8) done

1. **Base** `e6e37aeb838815dd32c9e3c0215ff141a4702556` (origin/release/next at dispatch, holds 527dfedba); `git log -1 --format=%cd origin/main`: Sat Dec 12 01:54:04 2026 +0100. `l4_world(workspace, member, *, rows: int, gated: bool)`: no `origin_only` at this base; the leg passes `rows=` and `gated=True`. WAITS-ON hold: NODE_LAYOUTS 0, `def lay_renamed_rows` 1, ROW_RENAMES 7, `def _lever` 1 (r10e not landed). Not landed: both greps empty.
2. **First step (by hand, at base):** Symptoms 1–3 read as the brief says. The leg exits 0, `nothing_kept`; no catalogue on either `l1_generate` call past the origin, no `pipeline_overlay` in the reply schema; the arm is filed `proposed`, `measuring`, `cut` with `validation_failures: []` and 3 cells `ERR 'optimizer_overlay: '`. **Control** (plain smoke, gated, arm `l1_critique.layout = {problem_description: [no_such_panel]}`): the catalogue renders `  l1_critique: layout`, and the arm reads the same: `proposed`/`measuring`/`cut`, `vf []`, 3 `ERR 'optimizer_overlay: '` cells. 9 inner ledgers on my leg, not 22 (the planner's count differs; the sibling pin leg files 21).
3. **Leg builds** through `offline-run` (green), wall ~30 s by hand. Rule red lines at base: clause 3 once per call (r1, r2: no `  crit: layout` line, no `crit` lever offered), clause 4 (the arm's `proposed`, `measuring`, `cut` lines file no `crit.layout` failure; 3 cells). Clauses 1 and 2 green; every other `INVARIANTS` rule reads 0 lines on the leg.
4. **Clause 2 inner node names:** `crit`, `elect`, `gen`, `llm_only`.
5. **Catalogue:** sibling `l4-pin` reads `  l1_critique: layout` on r1 and r2; mine renders no panel. The rule's schema walk reads pin's `l1_critique.layout.problem_description` enum equal to the member's `layout_spec.possible` (13 panels).
6. **Arm lines at base:** `state` proposed → measuring → cut, `validation_failures: []` on each.
7. **Key lists:** `inner_nodes ['draw', 'elect', 'gen', 'ladder']`; `optimizer_narrowing ['checkin', 'crit', 'gen', 'plan', 'steer']`. `l1_critique`'s layout_spec holds regions `problem_description`, `persona` and panel `task_context` (printed by the leg, a stop otherwise).
8. **`gate.py --py --against e6e37aeb8` at the tip:** 95 legs `UNMOVED; derived UNMOVED`; `potter/l4-renamed-rows: new leg`; `offline-run`, `equals-main` green; `journeys` red on `an_outer_reads_a_renamed_rows_lever` alone (6 lines, clauses 3 and 4). Behaviour keys and landing key: no diff. `--digests` equal at base and tip.

**Lander's lines, verbatim**
- `offline-run.md` row: `| potter/l4-renamed-rows/ | the L4 fixture's smoke outer, gated, over seats running potter's rows renamed (`scripts/offline_run.py::renamed_inner_panel`); at round 1's arms gate the operator lays `TWICE_PLACED` on row `crit.layout` (`run_l4_renamed_rows`): fails unless each `l1_generate` call past the origin is offered `crit`'s layout lever and the arm is refused with a `crit.layout` failure before any cell (`served_leg.py::an_outer_reads_a_renamed_rows_lever`) |`
- CHANGELOG: none.
- BASELINE raise: `test_lines` 17743 → 17823, `test_facts` 237 → 238: the one admitted fact and its rule.

**Commit** `4765e6941` test(h10d): an L4 outer reads a renamed inner row's lever. scripts +54/−2 (offline_run.py +52/−0, complexity_ledger.py +2/−2), tests +80/−0; promptpotter 0. test_lines 17743 → 17823, test_facts 237 → 238. Admitted loss named in the body. Edited lines in offline_run.py / journeys: none (additions only).

**What this rule cannot tell:** it judges what the outer is offered and what it convicts. A fix mapping each inner row back to a library name would read green too; r10e's probe holds the shape. It holds two losses: the offer on a renamed row (R10 row 1), and an authored arm's lever judged before a cell, red at base on any row name (the control).

## Symptoms
- `promptpotter/domain/layer_fold.py:269` (Symptom 7): the seat's own `optimization.nodes` (`adaptive_queue`, `l1_generate`, from `justlogic/family.yaml`) are dropped by `nodes`' `ScopedBy("optimizer")` once `InnerTasks._laid`'s (`inner/tasks.py:144`) panel layer names `potter-rows`; the laid seat reads only the panel's `inner_nodes` (`draw, elect, gen, ladder`). By rule, not silent; noted for r10e's lander.
- `promptpotter/application/optimizers/potter/dispatch/l1_wire_schema.py:76`: `_lever` reads `llm_nodes().get(node.name)`, the inner row name as a library name: no lever on a renamed row (R10 row 1, r10e's).
- `promptpotter/application/optimizers/potter/validators.py:232`: the member's layout validator is reached from L1's parser alone; an authored arm's layout is never judged and is paid as `ERR 'optimizer_overlay: '` cells (r10e's decision).
