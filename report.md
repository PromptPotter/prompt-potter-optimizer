# ld1: the landing documents, the deploy's way back, retired plugin groups, the nits

Base 17b139f02; origin/main at Fri Dec 18 12:00:05 2026 +0100. Tip 68ff9bd90 on `arc/ld1`; `wip/ld1` holds the same tree.
Full gate `--py --web --against 17b139f02`: 32 checks green, equals-main UNMOVED on every leg.

## Rows
1. Closed, c689ad2af. A call's schema states each key's type, so a retyped key moves the landing key (seed as `str`: base stays c5ead3cd, tip
   moves). A filed reply loads by its shape; the checks run once, at the door. The 12 wire schemas are byte for byte equal.
2. Closed, c9c0288d3. The printed way back moves contents, never the root. Base: folder 0, bind mount 1 ("busy"). Tip: 0 and 0, data restored.
3. Closed, 6494e83fb. A plugin on an unread `promptpotter.*` group refuses the start by name, naming where it moves. Base: starts in silence.
4. Nits closed, 68ff9bd90. The printer is `primitives.py::served_lines`, `render/evidence.py` is gone, its output is byte-equal on a sample
   model. The paper's runner already named its release. `rates.json` states gpt-4o-mini's 16384 output tokens as upstream lists it; no price or
   default moved.

## Keys and digests
- Landing key c5ead3cd → 7afd530a: a root the base landed lands again, and only a file that no longer loads would refuse it (none known;
  no real root was tried).
- **Potter's behaviour key moved, e6cc577f → f8a888ad**, treatment e1543ee8 → 98b59367. No decision or request moved. The key also hashes code
  the run never ran: the reply checks in `dispatch/schemas.py`, and `pipeline_params.py`, which they reach. Other optimizers, estimator: unmoved.

## Lines
Package `.py` +222 −195, net **+27**: row 1 +9, row 3 +28, row 4 −10. The growth is row 3's refusal and its table of retired groups;
`package_lines` is raised 111706 → 111733 for it. `test_lines` 16841 and `test_facts` 230 stand; no test was added.

## Shared files touched
- `kinds.py::KindTable.context`, `llm_calls.py::ReplyKindTable`, `optimizer_template.py::{FILED, on_arrival}`, `task_context.py`,
  `main.py::_open_request_objects`, `pipeline_resolve.py` (one call; `with_steps` is gone), `landing.py::complete_registries`,
  `views/render/{answers,primitives}.py`.
- `scripts/complexity_ledger.py::_walked_fields`: it looked for the deleted view file; it now credits a view that calls `served_lines`. For review.

## R23, looked at, nothing built
1. It can ship one: `connectors/served/termnorm.json`, the `GET /pipeline` answer with the backend revision that gave it.
2. No second truth while only `definitions_open.py::_PROBE` reads it; `served_pipeline` stays live and never falls back to it.
3. The nine lines would then read "opened as served at <revision>", never plain "opened"; one command, off a live answer, writes the file.
4. Blocker: `termnorm.py::_EXPECTED_REVISION` is `None`, so nothing can say the file is stale until TermNorm serves `GET /version`.
5. R23's row forbids "a recording kept here": that is the operator's to lift. The backend's repo shipping it stays the cleaner root.

## Symptoms
- `infrastructure/llm/data/rates.json`: no other bundled row states an output limit, so with no network only gpt-4o-mini's is bounded.

## Rows to file
- **The bundled price list was cut before `Rate.max_output_tokens`** (R10, or the lander's pick): a refresh through
  `pricing.py::_strip_upstream` fills it, and moves about 180 prices with it. **Re-test:** `grep -c max_output_tokens` on it is over 1.
