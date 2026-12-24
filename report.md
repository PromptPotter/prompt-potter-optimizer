# pd1: an optimizer is read by its gain and its price

Base `81e7d346c`; `git log -1 --format=%cd origin/main` = Fri Dec 18 12:00:05 2026 +0100. Tip `bdc21044f` (`arc/pd1`). All three links built. `wip/pd1` holds link 3 before its key was folded in; land `arc/pd1`.

| link | commit | `promptpotter/` | tests |
|---|---|---|---|
| 1 model calls per outer cell | `5b68690ba` | +17/-3 | 0 |
| 2 the charge | `78158ebdd` | +45/-16 | 0 |
| 3 the levers | `bdc21044f` | +24/-9 | 0 |

- **Weight: 0.2 a dollar** = 1.2 points per $0.06 seat: under the 5-point goal and the 5-point pair noise, enough to order equal lifts.
- **Before/after** on the offline world's real outer cells, potter's shipped crown: double price, same lift: -1.2 points, loses. Half price, same lift: +0.6, wins (before: no crown). Double price needs over 1.2 points: +1.0 loses, +1.5 wins. Weight 0: every fitness and crown as before. Unpriced: unscored.
- **Consequence to accept:** an equal arm that is only slightly cheaper is now crowned. The charge includes the inner run's bench passes.
- **Menus:** `sp_budget_round` 20/40/80/120 (120 fills the seat's 600 rows exactly), `n_variants` 2-5, `recombine` 0-2. Offline campaigns at (20,2,0), (40,2,1), (120,5,2) held their rounds; no recombined child was measured there (Symptoms).
- **LEAN: grew.** `package_lines` 110908 -> 110956; ceiling 110965 -> 110966 (link 1). Growth: the seat price reading, the call count, the menus. `test_lines` 16912, `test_facts` 231: unchanged. No fact added.
- **Gate:** 31 of 32 green. `equals-main` is red on the ten L4 legs alone: `nested/potter/l4`, `potter/l4-{authored,forked-in-walk,forked-resumed,levers-reversed,pin,renamed-rows,replayed,seat-refused,seat-unreached}`: new formula, `cost` binding, task text and lever list. Every other leg's decisions are unmoved; their `dashboard.json` gains `seats_said: null`.
- **Digests:** `treatment:potter` f1cc8406 -> 7908517e, behaviour key 21db0fe0 -> 5d14a163, both link 3 (its knob texts). Others unmoved.
- **Wipes:** landing key ccd586e8 -> 152992d2, so a root needs `land-data --reset`; archived L4 answers without `model_calls` drop; potter's banked origins are re-bought.
- **Not seen:** the webapp line in `OuterSignalPanel` passes types and tests but was not looked at in a browser. The terminal readout was. Nothing ran against a paid model.
- **Shared defs:** `arm_reading.py::ArmReading.on_line` (`wm1`), `dashboard_fold.py::served_rounds`, `fitness_fold.py::step_cost` (renamed from `_step_cost`).

## Rows closed
- **No spend knob is a lever** (R33): narrowed, re-test rewritten. Before: no shipped `param_keys` names one. After: three do; `mating.offspring` is left.

## Rows to file
None.

## Symptoms
- `promptpotter/application/optimizers/potter/dispatch/facade.py:212`: the recombination pool offers a pair differing on one locus, where `variation/members.py::most_donated` is 0, so the child is always refused (`recombination_take_out_of_range`). It costs an arm slot, no cells. Suspected root: the offer and the refusal state the rule twice. Older than this chain; not fixed because it re-keys potter again.
- `research/datasets/promptpotter-self/{smoke,pin}`: seats run a round size off the new menu (2 and 8), so an arm that writes the knob there jumps to 20 or more, or is refused by the split.
