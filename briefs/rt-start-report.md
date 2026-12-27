# rt-start: the engine starts in half the time (NOT reached)

**The doors cost 3–18 % less CPU, not half.** What is left is flat: at base the dearest single module is about 9 % of a door's import at most. The rest is 865 pydantic classes, ~300 dataclasses and ~440 own modules loading. Going further means fewer models and modules.

## Before / after

CPU seconds, 9 interleaved runs a door, one 4-core cloud box. The box drifted between rounds, so trust the minimum.

| door | median | minimum |
|---|---|---|
| import `landing` | 1.89 → 1.42 | 1.30 → 1.18 (−9 %) |
| `--help` | 0.63 → 0.55 | 0.56 → 0.46 (−18 %) |
| API import | 2.44 → 2.41 | 2.08 → 2.02 (−3 %) |
| worker + `landing` | 1.53 → 1.36 | 1.35 → 1.24 (−8 %) |
| leg (`offline_world`) | 1.46 → 1.37 | 1.30 → 1.20 (−8 %) |
| `connectors` | 0.87 → 0.83 | 0.75 → 0.79 (no gain) |

These rows miss the heap freeze, which only a real process runs. Medians of 5:

- a CLI verb refused at entry: 1.53 → 1.13 (−26 %)
- a whole 3-round potter leg: 5.73 → 4.82 (−16 %)

## Links

1. **Census**: no commit; appendix.
2. `e7d07e31e` **what no door reads leaves its import**: `promptpotter/` +29 −45. `logistic`, `WARM_STEP` and `ListingLifecycle` sit with their readers; the open-request-object check runs in the gate's `specs`; `gc.freeze()` runs in the CLI, the worker and a leg's child, never at a host's door. Gone: `_open_request_objects`.
3. `11fb2c863` **a member's knob schema is built once**: +15 −16. Come: `_knob_schema`, `KnobDecl.owner`. Gone: `KnobDecl.prop`, `.defs`.

`promptpotter tests webapp`: +44 −61; `scripts/` +9 −1. No type added. `test_lines` 17052 → 17052, `test_facts` 237 → 237.

**A user notices** speed alone. An open request object now fails the gate, not the server's start.

## Checks

- `gate.py --against 813f927c58`: `32 checks green in 509.1s`; `equals-main` 118 comparisons, all UNMOVED.
- `--digests` equal to base. No wipe.
- Holdout: `offline_run.py` gained `import gc` and one `gc.freeze()` in the child's entry; no `Leg` row or knob.

## Owed

- Halving.
- `new --preview` is untimed: my script hung there and was stopped.
- Windows is unmeasured.

## Rows closed

None.

## Rows to file

- The import cost is model and module count: name the models no door reads.

## Symptoms

- `infrastructure/store/read_model.py:1500`: hashes the package at import, ~14 ms. Outside this chain's files.
- `optimizers/potter/dispatch/schemas.py:638,657`, `l1_wire_schema.py:238`: ship-time schema checks at import, ~25 ms; moving them re-keys potter.
- `infrastructure/data_root.py:396`: ship-time assert at import, ~15 ms.
- `application/optimizer_manifest.py::_chosen`: selects twice where a model has an effort floor. Suspected root: the floor is read off a finished selection.
- `infrastructure/store/tenant_dataset_store.py::put_bank`: re-reads the whole bank to compare it, three times in one start through `wiring.py::_session`.

## Appendix: census at base

One `-X importtime` run a door, own time in ms, dearest twenty. The tracer inflates them. `pp` is `promptpotter`. The leg row imports `offline_run`.

**--help**: pp.domain.command_payloads 55, pp.presentation.cli.main 18, pp.shared.errors 18, pp.domain.scoring 15, pp.domain.pipeline_schema 15, pp.domain.hierarchy 14, pp.config.settings 12, pp.domain.spend 11, pp.domain.pipeline_manifest 8, pydantic_core.core_schema 7, pp.domain.paired_reading 7, pp.domain.records.money 7, numpy._core._multiarray_umath 6, pp.domain.l4.inner_facts 6, pp.domain.dashboard_rows 6, pp.domain.arms 6, difflib 6, pp.domain.phase_acts 6, annotated_types 5, pp.domain.campaign_config 5

**API**: pp.presentation.api.routers.reads 165, pp.presentation.api.routers.commands 140, mcp_types._v2026_07_28 124, mcp_types._v2025_11_25 118, mcp_types._types 115, pp.application.commands.dispatcher 74, fastapi.openapi.models 66, pp.domain.command_payloads 60, pp.infrastructure.store.read_model 58, pp.main 44, pp.application.maintenance.landing 33, pp.application.optimizers.potter.dispatch.schemas 27, pp.application.config_map 26, mcp.shared.auth 23, pp.shared.errors 19, pp.domain.hierarchy 18, pp.infrastructure.data_root 16, pp.domain.scoring 15, pp.application.optimizer_contract 14, uvicorn._types 12

**worker**: pp.infrastructure.data_root 136, pp.domain.command_payloads 116, pp.application.optimizers.potter.dispatch.schemas 38, pp.application.maintenance.landing 34, pp.application.config_map 32, pp.infrastructure.store.read_model 24, pp.domain.records.passes 20, pp.domain.scoring 18, pp.shared.errors 18, pp.application.read_params 16, pp.application.optimizers.potter.dispatch.l1_wire_schema 16, pp.domain.record_kinds 15, pp.domain.pipeline_manifest 14, pp.application.optimizer_contract 14, pp.application.pipeline_responses 13, pp.domain.pipeline_schema 13, pp.domain.hierarchy 13, pp.config.settings 12, pp.domain.l4.proxies 12, pp.domain.campaign_config 11

**leg**: pp.application.jobs.machine_status 67, pp.domain.command_payloads 64, pp.application.optimizers.potter.dispatch.schemas 29, pp.application.maintenance.landing 27, pp.infrastructure.store.read_model 20, pp.application.config_map 20, pp.infrastructure.data_root 16, pp.domain.scoring 14, pp.domain.hierarchy 13, pp.presentation.cli.main 13, pp.application.optimizer_contract 13, pp.application.read_params 12, annotated_types 12, pp.domain.record_kinds 11, pp.application.host_surface 11, pp.application.scoring.formula.compiler 10, offline_run 10, pp.domain.pipeline_schema 10, offline_world 9, pp.shared.errors 9

| module | builds at import | needed at that door |
|---|---|---|
| `domain/command_payloads` | the payload models | yes: verbs spell their flags off them |
| `routers/reads`, `routers/commands` | FastAPI response models per route | yes, at the API |
| `mcp_types` | the protocol's models | yes, the API mounts MCP |
| `config_map` | knob and coupling walks, with a JSON schema per nested model | the walks, not the schemas (gone) |
| `main` | JSON schema of every request body | no (moved to the gate) |
| `read_model` | a hash of the package's code | by fold checkpoints |

The other modules are not itemised, and `new --preview` has no row.

**A campaign's start, up to its first send** (potter leg, 40 rows, one run at tip): 285 file opens, many of them lock, stamp and ledger files opened to append. Read more than once: the bank 9×, one route ceiling 8×, `task.md` 7×, each of three `origin.yaml` 6×, `cuts.jsonl` 3×. CPU from the harness's import to that send: 0.64 s at base, 0.71 s at tip, one run each, so this shows no gain. Under the profiler the largest part was validators built on first use, 0.33 of 1.28 s.
