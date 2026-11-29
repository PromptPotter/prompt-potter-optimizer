# wr4-params: params are final once folded, and the scorer compiles with the run's connector (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr4-shared.md`.

**Why (row 61, map N9r).** `ParamLayers.fold` is meant to be the one fold of a node's params. Two facts are still
laid after it. Starting prompts go on after the fold, and the output contract is folded again at three readers.

**Old code. Account for every item: deleted, or re-homed (where, and why).**
- `domain/pipeline_overlay.py::fold_output_contract` and its three callers:
  - `application/pipeline_resolve.py::resolved_output_schemas`;
  - `application/preflight.py::refuse_off_contract`, which calls it inside its loop;
  - `domain/opt_search_point.py::OptSearchPoint.configured`, which `application/origin.py` and
    `application/bench/node_context.py` call.
- `application/initialization/wiring.py::_starting_prompts`, laid after the fold inside `wiring.py::bind_resolution`.
- `application/pipeline_resolve.py::graded_scorer`. It compiles from `Grading` and its judges only, through
  `two_valued_terms(grading.judges)`, although `Resolution.connector` sits beside it.
  - `scoring/formula/matchers.py::fitness_scale_of`;
  - `scoring/formula/compiler.py`'s `two_valued_terms` input. `Scorer.two_valued` exists.

**The collapse.** Two links, one commit each:
1. **Params are one fold.** Starting prompts and the output contract are `ParamLayer`s, so a node's params are final
   once folded and no reader folds again. `domain/` cannot import `pipeline_resolve`, so `configured` moves into
   `application/` (row 61's w11-config3 cut).
2. **The scorer compiles with the run's connector.** A connector declares which of its observation keys are
   two-valued (per panel where it varies). The compile reads that declaration, so `Scorer.two_valued` holds for
   harbor's clamped `env_reward`. If the declaration needs a connector contract beyond your Owns, skip this link
   and report its design.

Close these rows:
- **Params are not one fold**;
- **A connector's two-valued term reaches no scorer**.

**Data.** No re-key. Decisions, requests and derived files are unmoved on every leg. If a param digest moves, stop
and report: a fold that changes a value is a bug, not a move.

**Owns:**
- `domain/pipeline_overlay.py`, `domain/opt_search_point.py`;
- `application/pipeline_resolve.py`: `resolved_output_schemas`, `graded_scorer` and the `Resolution` compile;
- `application/initialization/wiring.py`: `bind_resolution` and `_starting_prompts`;
- `application/preflight.py::refuse_off_contract`;
- `application/origin.py`'s and `application/bench/node_context.py`'s `configured` calls;
- `scoring/formula/*`, `domain/cell_terms.py`, and the connector declaration link 2 needs;
- their tests.

Not yours: `infrastructure/store/dataset_access.py` (wr4-hub), and row 62 "A resolved dataset is resolved again
past the seam", which is next batch's.

**Done when:**
- every item is accounted for;
- `git grep -c "fold_output_contract(" -- promptpotter` is at most 1 (the def), or the name is gone;
- a test compiles harbor's clamp under its connector and reads `Scorer.two_valued`;
- every leg is unmoved;
- package lines are measured;
- the full gate is green.
