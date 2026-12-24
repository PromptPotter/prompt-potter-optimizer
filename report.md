# hz2 report · R14: only an error its arm answers for may break an arm

Base `3ef17e1c8` (`arc/ln16`). `origin/main` last commit: Fri Dec 18 12:00:05 2026 +0100. Arc tip `a5aabaf`; `wip/hz2` holds the same tree.

| link | commit | `promptpotter/` | tests, `scripts/` | test_lines | test_facts |
|---|---|---|---|---|---|
| 1 case | `655bd16` | 0 | +99 -6 | 16863 → 16911 | 230 → 231 |
| 2 root | `b294985` | +34 -32 | 0 | same | same |
| 3 inner refusal | `cc0e31a` | +25 -12 | 0 | same | same |
| 4 ledger, changelog | `a5aabaf` | 0 | 0 | same | same |

**LEAN: not met.** `promptpotter/` grows 15 lines net: 2 for `WalkEnd.UNMEASURED`, 13 for the refusal that names what the arm wrote.
**Fact added:** `an_arm_its_backend_failed_is_not_broken`. Loss: a false finding about an unmeasured arm, filed and told to L1, silently.

**Re-test (leg `arm-unanswered`).** Before: arm `broken`, L1 told, round 1 closed, resume bought nothing. After (potter, capo, capo-pobb, levi): stops `backend_hole` (`panel_hole` is for unnamed errors), resume buys the cells. gepa stays red on this probe, before and after (Symptoms 1); the gate's leg is potter's.
**Calls before the stop**, backend all down: 60 (potter), 90 (capo), the same before and after.

**Link 3: yes, it can still happen.** The mint door reads only a child's config. A prompt with an unknown slot, or a reply layout out of order, passed it and became a hole (`UNKNOWN`, `UNSCOREABLE`). Both are now `PARAMETER_REFUSED`, arm `refused`. Shown by a throwaway probe through a real L4 round; no leg carries it.

**Gate:** `--py --web --against 3ef17e1c8`: 31 of 32 green; `equals-main` is red on one leg, for the lander to accept. No behaviour key moved.
- `capo/gated`, link 2: the operator overrides the origin gate while the backend is still down. Before, round 1 ran all arms and ended `nothing_kept`. Now it stops `backend_hole`. Round 0 still closes on the override, and the leg's journey fact passes.
- `potter/arm-unanswered`: new leg.

**Digests** (`--digests`): identical. **Landing key:** moves in link 2, one more walk end; no value is removed. **Wipes:** none.

**Decided in-run:** an unknown slot is its author's fault (an operator's overlay gets 422 `optimizer_overlay`, was a 500); a refusal on a walk's last cell files `refused`, not `broken`; link 1's leg first resumed on a non-zero exit code, which a halt never has, so it now resumes on the hole stop (no assertion moved, still red on base).

## Rows closed
- R14, "Three holes in a row are blamed on the arm". R14 reads DONE, 0 rows.

## Rows to file
- **An edit its seat refuses costs a cell** (hz2, 12-24): `node_context.py::_refused_overlay` judges only the config keys a child newly wrote, so a prompt edit or a reply layout its seat refuses passes the mint and is refused at `spawn.py::_resolve_inner_cell`. Root (R33): the mint door judges the arm's whole edit, as the seat does. **Re-test:** an outer arm whose prompt names an unknown slot has a validation failure at the mint and sends no cell.

## Symptoms
1. `runner/round.py:280`: the panel gate reads only proposed arms, so holes on an adopted or parent read (gepa's minibatch) stop nothing. R14 or R15.
2. `inner/spawn.py:465`: `_overlay_refusals` does not catch the `OperatorInputError` a refused coupling raises (`pobb.stops_on: e_process` on capo-pobb). Read in code, not run through a round. R33.
3. `panel_gate: off`: an arm ended on holes stands `Measured` on fewer cells. R32.
