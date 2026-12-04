# x25-potter: potter's readable levers, two false knob texts, and one render per panel

**BASE:** `93006d946` = release/next, at Python 3.14. `common.md` binds you; where it differs, this brief wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**THE BAR (operator, 12-03 and 12-04):** readability and navigability outrank lines, and the package size (~99k) is
accepted. A link stands because it reads better or fixes a fault, never for its line count alone. Never inline a helper
whose name states a step, and never write a line a reader must decode.

**Source:** a blind critique, read at 93006d946, measured each lever below by rendering it through ruff. Re-measure at
your base.

**Owns:**
- `promptpotter/application/optimizers/potter/**`;
- `promptpotter/domain/failures.py` (link 4 only);
- `docs/concepts/dispatch-hub.md`;
- the tests that build the defs you change (`tests/test_scoring.py` builds `EscalationInputs`).

## Links, one decision each, in order

1. **`trusted()` everywhere.** Each exploded `Item(TrustedText(...))` becomes the existing `trusted()`:
   - `panels.py::_r_diagnostics`, `_r_answer_distribution`, `_r_failing_samples` (3 sites), `_r_mutation_memory`;
   - `catalogues.py::_r_demo_pool`.

   Measured −33. Every literal stays byte-identical.
2. **`@signal` rows on one line.** A comment inside the decorator call keeps four calls exploded over seven lines
   (`_r_rendered_prompt`, `_r_task_context`, `_r_pipeline_param_catalogue`, `_r_l1_failures`). Lift each comment above
   its call. Measured −20.
3. **Two plain renderers.** The `_l3_says` factory (`layer_state.py`) becomes `_r_plan` and `_r_l3_to_l2_note`,
   written like the 29 `@signal` renderers: grep finds them, and the orphan check covers them. The bytes stay the same
   (`PLAN:\n`, `L3 NOTE TO L2:\n`). Measured −6.
4. **`ValidationFailure.allowed` defaults to empty,** as its own description says ("empty on a mode-based failure"):
   - the five sites in `validators.py`/`l1.py`, plus the three outside potter (grep them);
   - the served TS type moves, so regenerate it;
   - the JSON L2 reads must still dump `allowed: []`.
5. **One counter shape** (`escalation.py`):
   - `LayerReading` is `LayerCounters` less `fires`: use the one shape;
   - `EscalationInputs`, built at one site for one reader, becomes keyword arguments;
   - `NEXT_ACTION_STOP` is a one-row table.

   The persisted `EscalationReading` stays flat, so there is no wipe. Measured −27.
6. **Knob descriptions say the contract** (`knobs.py`):
   - `rebase_capability` and `terminate_capability` say "the schema field itself is invariant (default None)", which
     is FALSE: `schemas.py::_controls` adds `Forking`/`Terminating` only where the view offers them. Fix it first, as a
     fact red at base: a test reads each knob's description against `_controls`, or states the offer rule plainly.
   - Then cut `per_round_resubset`, `schema_field_rename` and `escalation_ladder` to their contract. These are served
     text only: the catalogue panel prints `param_descriptions` from the YAML alone, so no prompt byte moves.
7. **Facts computed once per prompt** (CPU, no bytes). The root: `PotterView` caches the cycle reads but not the row
   facts derived from them.
   - `PotterView.silent_l1_panels` renders every L1 panel, and `DispatchHub.fill` renders them again. Render each once.
   - `_edits`/`_repeatedly_lost` run in `_transcript_plan`, `_r_mutation_memory` and `clustered_sample_ids`.
     `_ordered_misses` runs twice inside `_r_failing_samples`. `l1_target_schema` is computed in
     `PotterView.pipeline_schema` and again in `l1.py::propose_l1_population`.
   - Each becomes a cached fact on the view. A test counts the renders per `fill`: red at base, green after.
8. **One window rule.** The rotation is `(round_num - 1) * k` in `block_window` and `_r_demo_pool`, but
   `round_num * shown` in `_transcript_plan`.
   - Read why: commit history (`git log -L`) and `docs/`.
   - If the offset is deliberate, name it in one helper with its reason; no bytes move.
   - If it is a slip, make it one rule. Potter's requests then move, so name the move, regenerate
     `behaviour_keys.json`, and state the rows that read differently.
9. **`DispatchHub.render` is a test-only door,** with three callers, all in `tests/`. Point those tests at the real
   door (`fill`) and delete `render`.

**Not in this chain:**
- the `TransitionResult` fold: the operator's call, unruled;
- renaming the four words for a panel: the persisted `l1_layout_*` ids would wipe; file it as a row.

## Proof

- **Offline run:** `offline_run.py --against` BASE's home at the tip. Potter's requests must be byte-identical on every
  leg, except link 8 if it changed the rule; then name exactly which requests moved and why.
- **Keys:** potter's behaviour key re-keys once, since its AST moved. Regenerate `behaviour_keys.json` and name
  old → new.
- **Gate:** `gate.py --changed` per link; the full gate once at the tip. Known flakes: `test_security`'s parallel one
  and `webapp/e2e/cold/launch.spec.ts:34`.
- **Wipes:** none expected.

**Push:** `arc/x25-potter`. Your **report** (`out/x25-potter-report`, at most 250 words) covers:
- links, as +/−;
- the two red-at-base facts (links 6 and 7);
- link 8's ruling and evidence;
- the key moves;
- the gate's result;
- Rows to file;
- Symptoms.
