# x12-steer: an optimizer's own steer is checked where it is written, never at the operator's door

BASE 0291300fc (`origin/release/next`). SPEC is this brief, not a ledger section; `common.md` binds the rest.
Run alongside: x12-stop, x12-chart (cloud) and two local chains. Touch only your Owns.

## The root (traced at 8089a8b29 by a reviewer; re-trace it)
L2 accepts a layout at its own boundary, then writes it into its steer (`optimizers/potter/members.py`). The next
round's selection lays the steer through `application/optimizer_manifest.py::select_optimizer`, which turns any
`ValueError` into `PayloadInvalidError("optimization.nodes refused by optimizer ...")`; `application/run_stop.py`
maps that class to `INPUT_REFUSED`. So a steer the selection refuses ends the run a round late, worded as the
operator's fault. This happened on a real run ("its layout edit breaks ['l1_layout_unparseable']"). baa195323 made
writer and reader use one form (`NodeLayoutSpec.edit`); the shape stands.
Variants: `optimizers/potter/dispatch/layout.py::resolve_node_layout` drops the breaches and returns the floor
without saying so (its docstring says a breaching layout never arrives); `LayoutNode.lever_refusals`
(`dispatch/injections/registry.py`) is a refusal `_select` can raise, and a steer's `l1_overrides` may take the
same path (not read per lever: check).

## Single change
A steer is checked where it is produced, by the same function the selection uses, and a refused steer is the
layer's own failure (L2 already has `guard_breaches` and `l1_layout_refused` -> L3). The round's selection can then
never raise on a steer. A breach is never a silent floor: `resolve_node_layout` raises, or the breach is said on
the step's record.

## Facts, red first, through L2's own writer (never a steer built by hand)
1. L2's reply names an unknown region in `l1_layout`: the run goes on, L2's step record carries the breach, no
   stop is `input_refused`, the next round's L1 renders the last accepted layout.
2. L2 moves one panel: the next round's L1 request renders the moved layout.
`tests/test_identity.py` has a steer fact that builds the steer with `spec.edit`, so it passes whatever L2 writes:
replace it with these.

## Owns
`application/optimizers/potter/**`, `application/optimizer_manifest.py` (the select path only),
`application/optimizer_contract.py::lever_refusals` if the check moves there, `tests/test_identity.py`.
Not yours: `run_stop.py`, `domain/phases.py`, `domain/dashboard_rows.py` (x12-stop), `scripts/offline_world.py`,
`scripts/offline_run.py`, `tests/{test_spend,test_gate,test_world_edges,test_scoring}.py`, `CHANGELOG.md`,
`behaviour_keys.json` by hand, `complexity_ledger.py` BASELINE (report the numbers).
A behaviour key that moves is named per leg with why. The repo is public: no box campaign or job id anywhere.
