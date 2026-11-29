# wr2-resolve: one resolution, bound once; the restating types go (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr2-shared.md`. Your section is
`briefs/recon-standing.md` § 3 item 5 (N9). About 160 named lines stand, at most 440. wr-config (folded into `c2fa59f04`'s last commit) made
a knob's provenance its layer stamp. Read the rows it filed: "The L2 steer is a layer of no fold" and "A stamp
per knob path is three hand-kept maps". They are context, not your collapse.

**Old code.** Account for every item:
- `application/pipeline_resolve.py::RunResolution` (≈66 lines), `::DraftPipeline` (≈18), `::LaidConfig` (≈6) and
  `::FoldedParams` (≈3);
- `domain/cycle_state.py::ResolvedRun` and `::_ResolvedRun` (≈39);
- `application/pipeline_responses.py::resolve_pipeline_for_dataset` (≈19);
- the forwards `draft_served`, `mint_facts` and `campaign_connector` (≈9).

**The collapse.** A run has one resolution, `pipeline_resolve.py::Resolution`, bound once through
`initialization/wiring.py::bind_resolution`. Every reader, whether a draft, a served shape, the mint or a
dashboard, takes that one. No type restates it.

**The carriers it also ends.** A launch's config rides beside `session.bound_resolution` in two more classes and
in doubled parameters. Account for:
- `PreparedRun` (≈10) and `OpenedCycle` (≈16);
- each `config: CycleConfig` parameter beside a session: `runner/entry.py::run_optimization` and
  `initialization/open_cycle.py::open_launch`.

Close these rows: **A launch's config is carried twice**, **Preflight is handed a selection beside the config it
selects from**, **A check-in's cycle plan selects beside its landing's refusal**, and **A stamp per knob path is
three hand-kept maps** (one stamp map on `run_wiring.py`).

**Data.** None in the plan. No re-key: config keys and `sp_hash` bytes are unmoved. Decisions, requests and
digests are unmoved on every leg.

**Owns:**
- `application/pipeline_resolve.py`, `application/pipeline_responses.py`, `application/initialization/wiring.py`;
- `domain/cycle_state.py`: wr2-shared's region;
- `initialization/{open_cycle,mint,session}.py`, `preflight.py`, `domain/records/run_wiring.py`,
  `domain/pipeline_schema.py`;
- `runner/entry.py`: `run_optimization`'s signature and its callers' config arguments only.

**Done when:**
- every item is accounted for;
- every leg is unmoved;
- package lines are measured;
- the full gate is green.
