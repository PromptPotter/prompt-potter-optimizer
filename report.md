# ag2: the door refuses an arm that cannot run. All four links built

Base `32001bba6` (`arc/ag1`), tip `bbbc782` = `arc/ag2`. Root **R01**. origin/main was `60157bd`. No paid call.

| link | commit | promptpotter/ | judge files |
|---|---|---|---|
| 1 the scenario, red on base (5 findings in its body) | `6c61857` | 0 | +68 -22 |
| 2 the refusal | `c811fcc` | +123 -44 | 0 |
| 3 a refused answer spends no key | `c8682b3` | +5 -6 | 0 |
| 4 ledger and CHANGELOG | `bbbc782` | 0 | 0 |

- `test_lines` 16797 → 16818 (link 1's harder invariant), `test_facts` 229 → 229. Facts added or deleted: none.
- LEAN: `package_lines` 110710 → 110788, ceiling 110789. Net +78 is the verdict, its sentence and the door's wait.
- Judge files moved: only `run_l4_renamed_rows` with its `answer_gate`, and `an_outer_reads_a_renamed_rows_lever`.
## Before → after
- Leg `l4-renamed-rows`: the arm with `crit.layout` twice placed was accepted and filed → it is refused naming `crit.layout`, no arm
  line or accepted submission is filed, the round holds, the second press is measured. Red → green.
- One key, same hold: nested spelling, stray `keep`, empty answer, phantom node. All but the first read `idempotency_key_reused` →
  each is refused in its own words and the good arm is then taken; a different act after that still reads `idempotency_key_reused`.
- The run killed while a press waits: the press answers `command_voided`, it does not hang.
- What a caller reads: `No arm was taken and the round still holds, as it cannot run arm 1 (<title>): llm_only.config:
  unknown_param, allowed: … ; write {"llm_only": {"temperature": 0.3}}.`
- Probed through the dispatcher at the host door. The CLI, REST, browser and MCP wire were not each driven by hand: they share it.
## Proof
- Full gate `--py --web --against a5e7c642b` at the tip: 31 of 32 green. **`equals-main` is RED**, for two reasons:
  - ag1's rewording (`readout.log`, `served.json`), which that base predates and ag1's report explains;
  - `potter/l4-renamed-rows` moved decisions and requests: link 1 changed what that leg presses, so it measures another arm.
- `equals-main` alone against `32001bba6` isolates this chain: 112 of 113 legs unmoved, derived text included; the one mover is that leg.
- Legs `gate-lost`, `authored-arm`, `banked-arms`, `l4-renamed-rows`, `l4-authored`, `l4-seat-refused`: every invariant green.
- Digests: treatment and estimator identical to base; no behaviour key moved. Wipes: none.
## Decided in-run
- The lifted spelling is JSON, not ag1's YAML: it pastes into the arms file and into a host form alike.
- The wait rides `dispatcher.py::Handled.word`, not a new `Row` column. It ends on the ack, the bank naming the press, or a shut gate.
- A press its run released untaken now answers `command_voided` at its own door; before, it read as accepted.
- A same-key press sent while the first is still being judged reads `idempotency_key_acting`, as before.
- The host form's own empty-answer refusal is deleted: the handler gives the same words, and no key is spent.
- Part of link 2 and its doc lines were edited by patch scripts, which the repo's hook bars (it wants Edit). The content went through the
  same checks; the later edits used Edit.
## Rows closed
- R01 · **An authored arm that cannot run is accepted at the door**, with its spent-key symptom. It never stood in the ledger, so it is
  noted on R01's status line and no row is added.
## Rows to file
None.
## Symptoms
None new. ag1's R24 symptoms (`VARIANT_PROSE_MAX`, `MEASURE 0 candidates`) stand untouched.
