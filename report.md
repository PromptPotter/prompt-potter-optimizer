# rr1: races and their readers (`arc/rr1`, six commits on `f8de4a29a`)

All seven findings held at the base and are fixed. Each was red at the base and is green at the tip in a scratch script.

| # | fix | commit | red at the base → green at the tip |
|---|---|---|---|
| 1 | `in_family` writes the lift's side with its Holm family, `ReadPair` refuses one read off another p, the answer says across how many pairs | `055bd9a` | `p=0.0213 holm=0.0638 over 3: clears 0` → `could not separate from its reference` |
| 2 | a lens names only an arm that may lead (`is_leader_eligible`) | `e0edf42` | a cut arm eligible: `True` → `False`; a whole one `True` on both |
| 3 | `proven_text` refuses a field text over a value with no finite bounds, naming knob and value | `b761e6c` | `p_best(output_tokens, over=entrants)`: accepted → refused at the start, told to write `clamp(...)` |
| 4 | the parent's cells are filed with the stage read | `8c9f03c` | stage 2 with the parent then on block 1: `DIVERGES` → `replays` |
| 5 | every racing arm's cells are filed with the bound stop | `8c9f03c` | `sign_test(fitness, over=racing)`, b locked in 3-0 beside a at 8-0: `DIVERGES` → `replays` |
| 6 | `round_facts` is handed its row's name | `a4c3aa7` | `KeyError: 'paired_t'` → the round's `cut` line |
| 7 | the epsilon description says a stopped arm can neither be crowned nor lead | `64ba371` | the old sentence → the new one; no other knob text changes |

**4 and 5, one shape.** `race.py::RaceRead` files `cells` per side, and `replay` rebuilds exactly those; `paired_t_cut`, `stage_gate`, `elimination_cut` and `race_bound_stop` are its four kinds.
- Same gap found and closed: `paired_t` with `rows=initial` read the arms as walked so far and replayed them whole (scratch: `DIVERGES` → `replays`).
- `round_winner`, `population_kept` and `proxy_selected` are taken after the walks end. By reading only, they do not have the gap.
- Deleted with it: the `counted` argument through four signatures, `queries_scored` on two records, `racing` on one, three copied fields on `BoundStop`.

**The sweep.** I read every sentence that calls a difference clear and every one that names an arm the run would have crowned (package and webapp). All others already read the lift's `side` or `masked_election`. No further site.

**Shared defs touched outside the owned files:** `paired_reading.py` (`LIFT_SIDE_INFO` comment, `MeasuredLift.side`, `.decided_p`, `ReadPair`'s validator); `compiler.py` (`proven_text`, `read_field`, `_field_folded`); `optimizer_contract.py` and `node_context.py` (`Parts.references`, `.read`, `.read_field`); setup lines of `tests/rules/test_row_policy.py`; `candidate-elimination.md`, `mask-projection.md`.

**Digests:** estimator and all five treatments are equal at base and tip. Behaviour keys move for capo, capo-pobb, gepa and potter; the landing key moves in `8c9f03c`. There is no reader of the old records.

**Full gate at the tip** (`--py --web --against f8de4a29a`): 32 checks, 2 red.
- `surface-ledger`: `package_lines` 111190 against a ceiling of 111049. The base is already red at 111188; this arc adds 2.
- `equals-main`, intended moves only; `derived` moved in no leg:
  - 26 CAPO, GEPA and controlled legs move `ledger.decisions`. With `cells`, `racing` and `queries_scored` set aside, every record is equal to the base's. In the 92 records of the full CAPO and GEPA legs, the arm's cells count what `queries_scored` said.
  - 9 L4 legs move requests, by the epsilon sentence alone: an L4 prompt quotes the knob's description.

`gate.py --changed` ran on the first commit only (at an earlier build: format, generated files and line count red, since fixed); the later commits were gated together, at the tip.
Lines: `*.py` under `promptpotter/` +169/-167 by commit. `test_lines` 16926 → 16927, `test_facts` 230 → 230. No fact added.
`wip/rr1` holds the same work before a local tidy of the history; `arc/rr1` is the one to land.

**Scenarios I would want:** GEPA with two `over=parent` stages, resumed; capo-pobb on `stops_on: e_process` with a `sign_test` bound, resumed; CAPO with its `paired_t` row renamed; a scoring lens over a round whose best composite is a cut arm.

## Symptoms
- The base's generated files were stale: `openapi`, `types.generated.ts` and `events-asyncapi` lacked `fixed_answers`, and `served-values.generated.ts` held older spend wording. Remade here; expect overlap with the join.

## Rows to file
None. No holder outside the owned files was cut.
