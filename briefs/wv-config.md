# wv-config: a launch carries its config once (cloud · Opus)

**Binding.** `briefs/wv-shared.md` binds you (BASE `3c3fde9bb`).

**Root.** A launch's config rides beside `session.bound_resolution.cycle` in four carrier classes and in doubled
`config` parameters, so a fork's or a preflight's config can differ from the one the session holds.

**Kill list** (spans at BASE): `PreparedRun` 10, `OpenedCycle` 16, `LaidConfig` 6, `FoldedParams` 4, and every
`config: CycleConfig` parameter beside a session (`runner/entry.py::run_optimization`,
`initialization/open_cycle.py::open_launch`). `DraftPipeline` (readers in 8 files) stays out.

**Closes:** **A launch's config is carried twice**, **Preflight is handed a selection beside the config it selects
from**, **A check-in's cycle plan selects beside its landing's refusal**, **A stamp per knob path is three
hand-kept maps** (one stamp map on `run_wiring.py`).

**Owns:** `runner/entry.py`, `initialization/{open_cycle,mint}.py`, `preflight.py`, `pipeline_resolve.py`,
`pipeline_responses.py`, `domain/records/run_wiring.py`, `initialization/session.py`, `domain/pipeline_schema.py`.

**Done when** `git grep -cE "class (PreparedRun|OpenedCycle|LaidConfig|FoldedParams)\b" -- promptpotter` is 0 (4 now),
each row's re-test passes, every leg unmoved, full gate green.
