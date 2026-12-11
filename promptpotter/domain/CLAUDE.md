# domain/ — frozen models + pure types

No I/O, no async (`scripts/gatehouse/layering.py::_LADDER`). Every model inherits `StrictModel` / `FrozenModel`; a lax one says why on itself.

- **A target prompt has no class**: field order is the node's (`NodePromptInfo.fields`), never a shared constant.
- **A child `OptSearchPoint` is made by `derive` / `edited` alone**; `loci()` is the one roster of its parts and its `id` is its content, never stored. <!-- probe: git grep -cE "OptSearchPoint\(" -- promptpotter/*.py <= 5 -->
- **A cut takes one ask, a `fork.py::ForkSpec` its asker builds** (an operator's, a divergence's, a layer's) **and `bench/fork.py::cut_fork` files as given**; what the cut resolves (its parent, its cut, the arm it branches from) is the mint's own (`records/lineage.py::CycleMintedRecord`). <!-- probe: git grep -cE "(trigger|reason|issued_by)=" -- promptpotter/application/bench/fork.py == 3 -->
- **Two θ are differenced only through `AbilityReading.comparable_to` / `.lift_over`**, and a θ lift (an `Estimate`) decides nothing: the crown reads the paired fitness lift (`crowning_bar.py::CrowningBar`) <!-- probe: git grep -cE "\.theta - " -- promptpotter/*.py <= 1 -->; a cell the `DeltaRuler` does not carry enters no θ.
- **`CycleHop` is the `(campaign, cycle)` address** (`Session.hop`, `Job.hop`), never re-paired from two `str`s.
- **`pipeline_params.py::PipelineParams` is built only by reading the laid document it dumps back to**, so whatever it builds reads back; `STEPS_KEY`, `NodeCall`'s fields and `call_rule` are the one spelling of the key, the call-key rosters and the node fold's rule (`pipeline_overlay.py::node_rule` lays a schema's `object` params over it). <!-- probe: git grep -cE "== .steps." -- promptpotter/*.py == 0 -->
- **`spend.py::TokenAccount` IS the carrier**: never hand-convert it at a call site.
- **`deprecated` names the fatal-warning sample lifecycle only** (`is_deprecated`, `CellFold.deprecated`), never a back-compat shim: do not delete it as one.
- **A command kind is ONE `command_kinds.py::CommandKind` row** (here because the lazy CLI `--help` and a ledger fold cannot import the dispatcher), below every model a payload carries, so an act (`NextAct`) names its kind by the row: its payload model declares the kind (`command_payloads.py::PAYLOAD_MODELS`), and its `Row` holds every other per-kind fact (`handler`, `capability`, `press`, `replay`, `run_actions`, …), which every surface derives its verbs and rules from, never a table of its own; spec, TS types and `BrowserKind` are generated, and a kind the browser presses takes no hand-written sender (`webapp/lib/api/commands.ts::commands` folds `BROWSER_BODIES`).
- **Target for a record:** a pass that measures is one record with an arm; no record holds a value another derives; no field without a reader.

## Tolerance is scoped by what a payload is FOR

`extra="forbid"` reaches every model nested in a `RoundClosedRecord`, `CampaignConfig` and `Campaign`, so **renaming a field moves the landing key, and its step translates what was written before** (`application/maintenance/steps.py::STEPS`). A file written before the rename meets: **scoring** (`ArmState`, `StopSignal`, `OptSearchPoint`), required, since a tolerant read hands back a silently defaulted winner; **ledger** (`CycleRecord` subclasses, `records/__init__.py::RECORDS`, read through `record_kinds.py`), never tolerant (`FileKind.LEDGER`).
