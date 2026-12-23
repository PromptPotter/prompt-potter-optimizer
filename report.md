# w97d: a lever may be a number or a word. Done, one link

BASE `ddcf5af83` (`arc/w97`; not an ancestor of `release/next`, as the brief names it). `origin/main` last commit: Fri Dec 18 12:00:05 2026 +0100. Tip: `arc/w97d` `898b6485f`; `wip/w97d` holds the same tree.

| Link | `promptpotter/` | Test code | `test_lines` / `test_facts` |
|---|---|---|---|
| a union knob is a lever | +45 / -20 | 0 | 17530 / 239, both unchanged |

**LEAN:** `package_lines` 114991 → 115016. The 25 lines are the fix (`param_arm`, `words`, the form's options). No fact added or deleted. `l1_wire_schema.py` needed no edit.

**Gate:** `gate.py --py --web --against ddcf5af83`: 33 checks, 1 red, `test_a_waiting_send_names_holds_that_were_open`, the allowed one. **equals-main:** no leg moved; five `capo` interrupted and gated legs print only `derived UNMOVED`, with no requests or decisions verdict.

**Keys**
- Landing key: `18213f120efdd312`, unmoved. A first build stored `words` on `ParamFacts` and moved it, since `RunWiringRecord` files the declared schema. `words` is now a property derived from `value_schema`.
- Estimator: unmoved.
- All five behaviour keys moved, by `PipelineNode.param_row` (all five), `PipelineSchema.node_config_schema` (all but levi) and `NodeParam` (potter), each swapped alone into the base source. `children.py`, `optimizer_manifest.py` and `pipeline_parsing.py` move none.
- **`--digests` are not equal:** the five treatments moved. Under the base's `behaviour_keys.json` the tip's digests equal the base's, so only the behaviour keys move them. Origins and seats banked under the old treatments are bought again.

| Re-test (scratch shadow with both levers) | Base | Tip |
|---|---|---|
| The manifest loads and the outer parses it | refused at `_knob_fields` | loads |
| `transcript_rounds: 2`, `transcript_chars: unbounded` | not reached | a campaign each |
| The seat's own value (0, 2200) | not reached | no edit, the seat's own campaign |
| `transcript_rounds: "all"` | not reached | the door: `type_mismatch`, allowed `integer`, `unbounded` |
| `transcript_rounds: -1` | not reached | the member's knobs, by row and key |

The arms were resolved to campaign ids through the spawn's own defs; no inner run was walked.

**Decided in-run**
- One rule for a knob and a backend's `param_schemas`. So a backend schema holding a nested `$ref` under a top-level `type`, admitted at base, is now refused by name.
- A pure enum keeps its base behaviour: its values are not `words`.

**Wipes:** none. **Step:** none.

**Lander's lines:** the row "A union knob cannot be a lever" is not filed; `w97b` is unblocked.

# Appendices

## Behaviour keys
| | Base | Tip |
|---|---|---|
| capo | `65bc4542151190a3` | `4a1b04e94fda7fae` |
| capo-pobb | `9c72b9b23eb2f868` | `ba10927e8057ba20` |
| gepa | `911f03092eff8950` | `c314b43068ec9fb1` |
| levi | `6388c16a3fd363c7` | `32d675c4052f3473` |
| potter | `da08cee2ae7d58d2` | `f5b46f7f52f96bb7` |

## Every reader, on a union
| Reader | Base | Tip |
|---|---|---|
| `optimizer_manifest.py::_knob_fields` | drops it | `param_arm` admits it |
| `pipeline_parsing.py::_parsed`, the `param_schemas` check | refuses | the typed arm's type |
| `pipeline_parsing.py::_parsed`, the untyped check | refuses | typed |
| `pipeline_schema.py::PipelineNode.param_row` | not reached | `json_type` and `words` |
| `pipeline_schema.py::PipelineSchema.node_config_schema` (served form) | not reached | `number`, integer, options `unbounded` |
| `bench/children.py::carried_writes` | not reached | the type or a word |
| `dispatch/l1_wire_schema.py::param_offers` | not reached | the stated union, unedited |
| `campaign_config.py::LaidSpan.typed` | not reached | `wire_value` keeps `unbounded`, unedited |
| `pipeline_overlay.py::node_rule` | not reached | no `object`, replaced whole, unedited |
| `l4/cells.py::InnerCells.pipeline` | carries the schema | same, unedited |
| `maintenance/steps.py` | a past shape's reader | untouched |

## The wire sent, `l1_generate` (descriptions cut)
```
"transcript_chars": {"anyOf": [{"anyOf": [{"minimum": 1, "type": "integer"}, {"const": "unbounded", "type": "string"}]}, {"type": "null"}], "description": "Starts at 2200. …"}
"transcript_rounds": {"anyOf": [{"anyOf": [{"minimum": 0, "type": "integer"}, {"const": "unbounded", "type": "string"}]}, {"type": "null"}], "description": "Starts at 0. …"}
```
No provider was asked whether it takes the nested `anyOf`: no paid call.

## Now declarable, none declared
`transcripts`, `transcript_chars` and `transcript_rounds` (`L1Generate`, `L1Critique`), `l3_patience` (`Escalation`). `escalation_ladder` stays undeclarable.

## `param_schemas` shapes parsed at the tip
Refused by name: `$ref`, a list of `$ref`, integer or string, integer or number, `{}`, a list-valued `type`, and a union `param_types` contradicts. Admitted: integer or `unbounded`, a string enum, a plain object, a top-level `type` beside an `anyOf`.

## Shared defs touched
`carried_writes`, `_knob_fields`, `_parsed`, `ParamFacts`, `NodeParam`, `PipelineNode.param_row`, `TypedArm`, `typed_arm`, `PipelineSchema.node_config_schema`; `docs/developer/node-standard.md`, the `param_schemas` bullet. `l4.md` does not say one type and is unedited.

## Rows closed
None: the row was never filed.

## Rows to file
None.

## Symptoms
- `promptpotter/domain/l4/cells.py:110` (`starts_at`): an arm writing `null` on a knob is read as an edit, though the layer clears it to the seat's own value, so it resolves to a second campaign id for the same run. L1's parse drops a null, so only another writer reaches it. Seen at the tip on `transcript_rounds: null`; not run at base, where that def is identical. Suspected root: a null compared as a value, not as a clear.
