# r21e: a key a node does not offer is refused once, at the door, and is never laid on the child

**ROOT:** R21, one typed node document; knobs are a view on it (`docs/specs/code-debt-cleanup.md` § R21).
**Row it dissolves:** "An undeclared knob is refused twice", the last one. R21 is DONE with it.
**One link.** Model: Opus. Chain id `r21e`. Push only `wip/r21e`, `arc/r21e`, `out/r21e-report`. No paid call, no new
test, no holdout patch, no landing step.
**BASE:** `cd194af15`, or a later `origin/release/next` that contains it. Record it after a fresh fetch. `8044062e3`
below is b1b2's unlanded first link, where the counts were read; this chain's files are the same in both.

**FILE SET** (any other file is a cut):
- `promptpotter/application/bench/children.py`: `carried_writes`, `overlay_failures`, `_off_carrier`, the imports.
- `promptpotter/application/optimizers/potter/l1.py`: `l1_generate`, `parse_population`, `propose_l1_population`, and one
  new def, `offered_writes`.
- `tests/edges/test_inner_tasks.py:75`, `tests/rules/test_l1_edits.py:28`: each drops one keyword. Neither passes an
  overlay nor asserts on an unoffered key.
- Docs: `docs/developer/node-standard.md`, `docs/concepts/scoring-and-memory.md`,
  `.claude/skills/potter-self/SKILL.md`, `docs/specs/code-debt-cleanup.md`.
- Generated: `promptpotter/assets/behaviour_keys.json`, `potter`'s line alone (§ Keys).

**FENCE.** Chain b1b2 runs beside this one and owns `application/scoring/`, `domain/scoring*.py`, `potter/members.py`,
`bench/{cycle,difficulty,fork,node_context,export,held_out,line,resume}.py`, the generated contract files,
`potter/dispatch/injections/{panels,layer_state}.py`, `behaviour_keys.json` and `complexity_ledger.py`'s `BASELINE`.
- `node_context.py` needs **no edit**: the three defs it imports from `children.py` keep their signatures. If you find you
  need one, stop and name the def.
- The one shared file is `behaviour_keys.json`: the second chain to land regenerates it, never merges it. `BASELINE` is not
  edited; a `surface-ledger` raise you cannot remove goes in the report.

**WAITS-ON**, `git grep -c` at `<BASE>` (any other count: stop, build nothing, say which):
- r21d2: `"stated_range_breaches"` in `promptpotter/application/bench/children.py` is 2.
- The row stands: `"An undeclared knob is refused twice"` in `docs/specs/code-debt-cleanup.md` is 1.

## What stands today (`8044062e3`; the measured table below shows each)
`carried_writes`' docstring promises "a refused write is a failure on the child, never a config write". For a config key
that is false: an undeclared or never-axis key is carried, laid on the child, and refused up to three times by
`overlay_failures` and `parse_population`. A value off its key's type is worse: `derive` lays it before any judge runs, and
`NodeCall` is strict, so `max_tokens: "many"` is a pydantic `ValidationError` out of `Children.child`. By reading, nothing
in `bench/`, `runner/` or `optimizers/` catches it, so one L1 reply or one operator arm ends the run.

## Decided
1. **`carried_writes` is the one door for a config key.** It asks what the node's document alone answers, in this order,
   before anything is laid. A key that meets one is one failure and is not carried:
   - `never_axis(key)` → `forbidden_axis`, `allowed` stays `[]`;
   - not in `node_param_keys()` → `unknown_param` (through `_off_carrier`), `allowed` the sorted movable keys;
   - a non-null value its row's `json_type` does not admit → `type_mismatch`, `allowed` that type.

   `value` is cut at 300 characters in all three. `schema.locus_kind` leaves the overlay loop, since `param_keys` never
   holds a prompt field. The prompt loop is untouched, its `forbidden_axis` for a field the operator holds included.
2. **`overlay_failures` keeps only what the model decides:** `param_options` on the child's running model, and the stated
   ranges. Its three key and type branches go, with `SCHEMA_OWNED_FIELDS` and `PARAM_FORBIDDEN_KEYS`. It keeps its name.
3. **L1 refuses what its own wire withheld before the door,** beside `applied_edits` and `l1_shots_in_demo_pool`, which do
   so for its edits and shots: `offered_writes(overlay, offers, schema) -> (written, withheld)`.
   - *offers* is `param_offers(view.pipeline_schema, schema_field_rename=…)`; *schema* is `view.target.schema`, the one the
     bench's door reads.
   - Withheld is a key in `schema.node_param_keys()` that *offers* lacks (the locked rename lever, an empty menu, a node
     `l1_target_schema` holds whole): `unknown_param`, `allowed` the offered keys, value cut at 80, as today. Every other
     key passes to the door, so the door's reason stands.
   - Each node of *overlay* stays in *written*, emptied or not: the door still reports a node the pipeline lacks.
   - `l1_generate` hands *written* to `children.child` and adds *withheld* to `failures`. `parse_population` loses
     `offered`, `convicted`, its `UNKNOWN_PARAM` comprehension, `schema_field_rename` and its docstring's second sentence.
4. **The refusal stays fatal.** Letting the arm run without the key would move choices, and no row asks for it.
5. **Doors that keep their own question, unedited:**
   - The arms gate (`runner/round.py::author_arm`) and `Children.edit` pass this door already.
   - A fork's or launch's `pipeline_overlay` is the operator's config layer: `preflight.py::refuse_off_contract` asks
     whether the backend reads the key, and one no search may move is theirs to set.
   - `config_overrides` and an L4 seat's arm meet `select_optimizer`, which holds each member's declared knobs;
     `node_context.py::_refused_overlay` asks the connector about carried keys, now declared keys alone.

## A refused key's arm, before and after
| | Before | After |
|---|---|---|
| Runs, is sent | no: cut `invalid`, no cell | the same |
| `validation_failures` | one to three entries for the key | one: axis, value, allowed, reason |
| `overlay`, `lineage.variations[-1].loci`, `resolved_params` | hold the key as refused | do not: the parent's value stands |
| `individual.id`, `sp_hash`, `config_key`, `ArmKey` | hash the refused value | hash the child without it: the parent's own id where nothing else moved |
| A value off its type | the call raises | an `invalid` arm |

- A child equal to its parent is already a legal refused arm (`arms.py::arm_key` keys it by position).
- `detect_invariants` runs after `l1_generate`, so an arm refused for a withheld key leaves the duplicate and repeat
  counts. `l1_rejected` counts an arm's first fatal reason, and a key's refusal now precedes a value's.
- No record shape and no `ValidationReason` changes, so no step: an old refused arm reads as it was filed.

## Legs: none is expected to move
Read over the newest built entry of every kind and owner in the desk's leg store (`built.json` of 12-21): **no leg files
`unknown_param`, `forbidden_axis` or `not_accepted_by_model`.** The one refused config key is
`potter/l4-renamed-rows`' `crit.layout`, a `type_mismatch` in the connector's words on a declared key whose value has its
declared type: admitted and refused as today. `potter/authored-arm` lays `temperature` on a node that opens it.
Re-check on your base's entries: `grep -rlE "unknown_param|forbidden_axis|not_accepted_by_model|type_mismatch"
.gate_cache/legs | grep -v l4-renamed-rows` prints nothing. So `--against` reads **UNMOVED**, derived too, on every leg.

## Keys
- **`potter`'s behaviour key moves, commanded, and `treatment:potter` in `--digests` with it** (the treatment folds the
  key). Its straight run never enters `parse_population`'s `if pipeline_overlay:` body, so that body is keyed by its AST
  (`offline_run.py::_unvouched`). Run `python scripts/offline_run.py` at the tip and commit `potter`'s line alone.
- Every other line of `--digests` and `behaviour_keys.json` holds: no other built-in has a member in `potter/`, and
  `children.py` declares none. `WORLD`, the landing key and the served contract hold.

## Probes (at `8044062e3` → after)
- `git grep -c "ValidationReason.UNKNOWN_PARAM" -- promptpotter`: `children.py` 2, `l1.py` 2 → 1 and 1.
- `git grep -cE "SCHEMA_OWNED_FIELDS|PARAM_FORBIDDEN_KEYS" -- promptpotter/application/bench/children.py`: 3 → nothing.
- **The row's re-test**, at base and at tip. Save as `/tmp/r21e_probe.py`, never commit it; from the repo root:
  `PYTHONPATH=. .venv/bin/python -X utf8 /tmp/r21e_probe.py`.

```python
import sys, tempfile
from pathlib import Path
sys.path.insert(0, "scripts")
from offline_world import RENAMING_NODE
from promptpotter.application.bench.children import admission_failures, carried_writes
from promptpotter.application.optimizers.potter import l1
from promptpotter.application.optimizers.potter.dispatch.l1_wire_schema import param_offers
from promptpotter.application.pipeline_resolve import configured
from promptpotter.domain.arms import Proposal
from promptpotter.domain.opt_search_point import OptSearchPoint, Variation, loci_of
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.pipeline_parsing import parse_pipeline_response
home, cfg, tuned = Path(tempfile.mkdtemp()), RENAMING_NODE["config"], RENAMING_NODE["optimizer"]
(home / "model_catalogue.yaml").write_text(
    f"models: {{{cfg['model']}: {{accepts: {{ranges: {{temperature: {{low: 0, high: 2}}}}}}}}}}\n", "utf-8")
node = RENAMING_NODE | {"optimizer": {**tuned, "param_keys": [k for k in tuned["param_keys"] if k != "temperature"]}}
schema = parse_pipeline_response({"nodes": {"llm_only": node}, "pipelines": {"default": ["llm_only"]},
                                  "available_models": [cfg["model"]]})
parent = configured(home, OptSearchPoint(pipeline_params=PipelineParams().with_nodes({"llm_only": cfg})), schema)
new = hasattr(l1, "offered_writes")
def refused(mode, keys):
    asked, own = {"llm_only": keys}, []
    if new and mode == "llm":
        asked, own = l1.offered_writes(asked, param_offers(schema, schema_field_rename=False), schema)
    _, config, carried = carried_writes(schema, writer=mode, prompt_loci={}, overlay=asked, demo=())
    by = Variation(node=mode, mode=mode)
    child = configured(home, OptSearchPoint.derive([parent], schema=schema, variation=by, changes=loci_of(config)), schema)
    failed = [*own, *admission_failures(child, config, schema, carried=carried, home=home)]
    if mode == "llm":
        arm = Proposal(individual=child, overlay=config, validation_failures=failed, built_from=[])
        knob = {} if new else {"schema_field_rename": False}
        failed = l1.parse_population([arm], parent, schema, runtime_failures=[], **knob)[0].validation_failures
    return [str(f.reason) for f in failed], "carried", config
for keys in ({"temperature": 5}, {"temperature": "hot"}, {"max_tokens": "many"}, {"max_tokens": True}, {"provider": "openai"},
             {"output_schema_field_names": "x"}, {"temperature": 5, "max_tokens": 4096}, {"max_tokens": None}):
    for mode in ("operator", "llm"):
        try:
            print(mode, keys, *refused(mode, keys))
        except ValueError as exc:
            print(mode, keys, "RAISES", type(exc).__name__)
```
Measured at `8044062e3`, and on a prototype of this decision:
| Keys on `llm_only` | Operator, before | L1, before | After: failures; carried |
|---|---|---|---|
| `temperature: 5` (not opened; range 0..2) | `unknown_param`, `not_accepted_by_model` | the same two | `unknown_param`; `{}` |
| `temperature: "hot"` | RAISES | RAISES | `unknown_param`; `{}` |
| `max_tokens: "many"`, `max_tokens: True` | RAISES | RAISES | `type_mismatch`; `{}` |
| `provider: openai` | `forbidden_axis` | `forbidden_axis`, `unknown_param` | `forbidden_axis`; `{}` |
| `output_schema_field_names: "x"` (lever locked) | `type_mismatch` | `type_mismatch`, `unknown_param` | operator `type_mismatch`, L1 `unknown_param`; `{}` |
| `temperature: 5, max_tokens: 4096` | the row's two | the same two | `unknown_param`; `{max_tokens: 4096}` |
| `max_tokens: None` | none | none | none; carried |

## Docs, in the same commit
- `node-standard.md:70`: the door refuses a key the node offers no search and a value off its type before laying either;
  `overlay_failures` judges a laid value on its model. At `:62`, `scoring-and-memory.md:102` and `potter-self/SKILL.md:99`,
  `overlay_failures` → `admission_failures`.
- `code-debt-cleanup.md`: delete the row; § R21's status and its row in the table at the top read DONE (r21e), 0 rows.

## Stop-if
**A moved choice stops you:**
- an arm elected, adopted or cut, an order, a stop, a score value or a count of cells or arms, on any leg;
- a request body or a derived file on a leg that holds no arm with a refused key;
- a behaviour key or a `--digests` line that is not `potter`'s; or `WORLD`, the landing key, the served contract.

**A commanded move does not:** `potter`'s behaviour key and `treatment:potter`.
- If your re-check does find a leg with a refused key: that arm's fields as the before/after table says, `l1_rejected`, the
  duplicate and repeat counts, and the panel text a later prompt shows of it. Name the leg and the fields, and go on.
- **Stop, though,** if a node's `param_keys` holds a prompt field, or a value the door carries still raises in `derive`.

## Symptom to confirm by reading and report, never fix here
`optimizers/variation/members.py::crossable` offers every config locus two parents differ on, those the fold lays included
(the `route_order` that `pin_default_routes` writes beside a moved `model`). `LocusCrossover` then spends an arm on
`forbidden_axis`, and `Children.child(take=…)`, L1's recombination, lays it past the door. Read, not run.

## Report
As `common.md` says, plus the probe at base and tip, both `potter` digests old → new, the re-check, and one CHANGELOG
line: a setting a node does not offer is refused once, before it reaches the candidate, and a value of the wrong type
refuses the candidate instead of ending the run.
