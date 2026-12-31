# nx-faces: census

Base `f8988914e` (`origin/base/roots84`). Counted with `git grep -w` on that tree; f = files, l = lines.

## Root 1: the read faces (`application/optimizer_contract.py:190-484`, 295 lines)

One implementer each, all in `application/bench/node_context.py`; no test, script or second implementer builds one.

| Face | Implementer | Read by members | Example plugin | What it is |
|---|---|---|---|---|
| `Lineage` | `BenchLineage` | 12f / 54l | 5l | facts, a few of which cost a fold |
| `Dropped` | `BenchDropped` | 1f / 3l | 0 | one fact of the lineage |
| `Parent` | `BenchParent` | 6f / 14l | 0 | two facts and a measurement |
| `Ruler` | `BenchRuler` | 3f / 11l | 0 | facts |
| `Bounds` | `BenchBounds` | 3f / 14l | 0 | facts |
| `Target` | `BenchTarget` | 10f / 47l | 7l | facts and readings of a cell |
| `Progress` | `BenchProgress` | 2f / 11l | 0 | two lines filed |
| `RoundPanel` | `BenchRoundPanel` | 1f / 3l | 0 | one fact |
| `Parts` | `BenchParts` | 3f / 9l | 0 | an act with keywords |
| `Calls` | `BenchCalls` | 6f / 26l | 6l | an act, generic in its reply |
| `Children` | `BenchChildren` | 7f / 27l | 3l | an act; `child` and `edit` repeat five parameters, twice each |
| `Replay` | `BenchReplay` | 7f / 37l | 4l | an act, generic |
| `NodeContext` | `BenchContext` | 12f / 82l | 9l | the declarations' fence |

Named outside: `scripts/offline_run.py:882` (a citation of `Dropped`), `docs/developer/node-standard.md`,
`docs/concepts/dispatch-hub.md`, `scoring/round_analysis.py:29`, `pyproject.toml` (`type-abstract`).
`runner/round.py` and `runner/measure.py` build `BenchContext`, `BenchChildren`, `BenchParent`.

## Root 2: a setting

What a type adds to "a name, its value, what values it may take, who may change it, what it means":

| Type | Lines | Readers | Name | Value | May take | Who | Means | Adds |
|---|---|---|---|---|---|---|---|---|
| `ParamFacts` | 20 | 1f / 6l | the map's key | | x | x (`open`, `held`) | x | nothing |
| `NodeParam` | 14 | 3f / 6l | x | | x (its `ParamFacts`) | | x | a copy: `kind` is asked of its node |
| `Setting` | 15 | 2f / 4l, web 11l | x | x | x | x | x | the row a page draws |
| `NodeConfigParam` | 24 | 4f / 20l, web 23l | x | x | x | x | x | the same row, of a node |
| `AxisValue` | 5 | 1f / 4l, web 1l | | | x | | | two flags on a word, which its one reader splits again |
| `KeyLock` | 12 | 3f / 9l, tests 2l | | | x (ticks) | x (lock) | | an ask that moves a setting, no setting |
| `ManifestNodeOverlay` | 4 | 5f / 10l, web 10l | | x | | | | the campaign file's own shape |
| `KnobText` | 13 | 1f / 4l | | x | | | | a compiled formula, no setting |
| `PipelineNode.knob_schema` + lever functions | 51 | 2f / 3l and `optimizer_manifest.py` | x | x | x | x | x | a member's knobs told a second way beside `params` |

Read through: `param_row` 5f / 13l, `param_types` 4f / 7l, `param_allowed_values` 11f / 22l,
`lever_schemas` 3f / 8l, `declared_levers` 2f / 2l (both read by `inner/` and `domain/l4/`: meaning kept).

## Ledger rows
`docs/specs/code-debt-cleanup.md` names none of these types.

## Tests to delete
None: no test builds a face. `tests/rules/test_pipeline_overlay.py` reads `KeyLock`, which stays.

## Paths
Owned: `application/optimizer_contract.py`, `bench/node_context.py`, `domain/pipeline_schema.py`,
`application/optimizer_manifest.py`. Moved with them: the members' call sites, `runner/{round,measure}.py`,
`pipeline_resolve.py`, `pipeline_responses.py`, `bench/children.py`, `domain/pipeline_parsing.py`,
`webapp/components/node-surface/`, the docs above, `examples/optimizer-plugin/`.
