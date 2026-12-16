# h10c report

(1) base sha: done · (2) first-step reading: done · (3) leg builds, rule's red line at base: done · (4) alias reading (clauses 1-3 green, clause 4 RED, `steer` fired, node names): done · (5) laid layout, `levers("gen")`, panel text base/alias: done · (6) both overlays' keys: done · (7) `--against <BASE>` at the tip, behaviour keys `unchanged`: done

**Base** `d416abca29166e5393a4b0529a6db2d0f5f271a5` (release/next at dispatch). `origin/main` last commit: Sat Dec 12 01:54:04 2026 +0100. All WAITS-ON checks held (1 / 1 / 3 / 1 / 10). Release/next has since moved to `a866de0d4` (r19b). The leg plus the rule, cherry-picked there, reads the same red line.

**Commit** `4b80143a1` on `arc/h10c`. The diff: `scripts/offline_run.py` +71/−1, `tests/journeys/served_leg.py` +50/−1, `test_served_leg.py` +5, `complexity_ledger.py` BASELINE ±2. `promptpotter/`: 0. `test_lines` 17521 → 17575, `test_facts` 233 → 234. The one fact's admitted loss: a renamed row runs a member that reads another row's levers or none. L2 is then shown the floor layout while L1 renders the laid one, with no error.

**First step (base, by hand).** The leg ran to `adapter_output_owed`, `round 1 crit, run 3x: 'crit'`, as predicted. At base no `llm_call` line is filed before the crash, so the ledger holds no member's node name past the origin. Only `token_usage`/`llm_only` (the backend) appears, 24 lines in round 0. Line keys, read under the alias: `call_id, candidate_idx, node, payload, record_type, round, timestamp, usage`. `payload.template_fields`: `answer_format, instruction, persona, problem_description, task_intent, thinking_style`.

**The leg at base.** It builds (exit 0, `read.json` = `{"end": "adapter_output_owed", "detail": "round 1 crit, run 3x: 'crit'"}`, no trace). Every other INVARIANT reads green on it. The red line: `…/potter/renamed-rows/data: justlogic.d234__edf577::cycle_a64b155c228a ended adapter_output_owed: round 1 crit, run 3x: 'crit'`.

**Alias (scratch, never committed).** `NODE_LAYOUTS` was rebound in `layout.py` to a dict subclass that maps gen/crit/steer/plan in `__missing__`, `__contains__` and `get`. The run reached 4 rounds, `rounds_budget`. Ledger node names: crit 12, gen 12, cut 6, elect 4, steer 3, ladder 1 (L2 fired in round 4). Clauses 1–3 read green. **Clause 4 reads RED:** `steer r4 shows L1's layout as ['rendered_prompt', 'pipeline_param_catalogue', 'measurand', 'confounds', 'demo_pool', 'answer_distribution', 'critique', 'failing_samples', 'mutation_memory', 'escalation_panel', 'budget_state', 'sample_transcripts'], not the one laid on gen`. Every `gen` line r1–r4 renders `ROUND n of N` at offset 0, ahead of `CURRENT PROMPTS` (43–44).

I also sketched the fix (scratch): the alias plus `layout("gen")` at `layer_state.py:95` and `l1.py:97`. Under it, every rule is green and the panel lists `["budget_state", "rendered_prompt", …]`.

**Laid layout.** `problem_description`: `budget_state`, then the floor's other 16 panels in floor order. `levers("gen")` = `{'layout': <the same>}`, equal: True.

**Overlays.** Sibling: `adaptive_queue[sp_budget_round]`, `l1_generate[k_max, n_variants]`, `escalation[l1_patience]`. Renamed: `draw`, `gen`, `ladder`, with the same keys. Every other config value is equal (checked).

**Gates.** `gate.py --changed`: red only on `journeys` (this rule) and on `surface-ledger` before the BASELINE raise. `offline-run` is green. `gate.py --py --against d416abca2`: 26 checks, 1 failed (`journeys`, its one reason). All 90 existing legs read `UNMOVED; derived UNMOVED`, the new leg prints no line, and `equals-main` is ok. The behaviour keys are unchanged (offline-run green, tree clean). `--digests` is equal at base and tip (potter `283d96c52150a752`). Wipes: none. Leg wall: about 8 s.

**Lander's lines.**
- offline-run.md row: `| \`potter/renamed-rows/\` | potter's manifest laid as \`potter-rows\`, every row named apart from its member (\`ROW_RENAMES\`) and row \`gen\` laying \`budget_state\` first, run on potter's config re-keyed (\`scripts/offline_run.py::lay_renamed_rows\`): each row runs its member and L2 is shown the layout L1 renders (\`served_leg.py::a_renamed_row_runs_its_member\`); an ending with an exit code is filed as its \`read.json\`, untraced |`
- CHANGELOG: none.
- BASELINE raise: `test_lines` 17521→17575 and `test_facts` 233→234, for the one admitted fact and its rule.

## Symptoms
- `promptpotter/application/optimizers/potter/dispatch/injections/layer_state.py:95` and `l1.py:97`: `layout("l1_generate")` reads levers by the library name, so a renamed `gen` row's laid layout never reaches L2's panel. Suspected root: R10, row-keyed lever reads fed library literals (r10d's).
- `promptpotter/application/optimizers/potter/dispatch/layout.py:70`: `NODE_LAYOUTS` is keyed by library name, and a renamed row raises `KeyError` at render (via `facade.py:152`). This is R10's root.

## Rows closed / Rows to file
None (holdout chain).
