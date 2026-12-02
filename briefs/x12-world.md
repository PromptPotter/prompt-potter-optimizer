# x12-world: the offline world reports no cost where no rate prices the model, with every check green

BASE `origin/wip/x12-world` (d6e59437f, one commit on `origin/release/next` 436112d9f). SPEC is this brief;
`common.md` binds the rest. The commit is built and its offline run is green locally, but CI went red on it and it
was taken off `release/next`. Your job: make it land green, fixing each red at its root. Push your commits on top of
d6e59437f (the integrator folds them). Runs beside x12-reply, x12-chart2b (cloud) and a local chain.

## What the commit does (read it: `git show d6e59437f`)
`scripts/offline_world.py::_wire` used to send a reported $0.00 for every model the rate table does not list, so every
leg and every world-backed fact read an unpriced send as free. It now reports no cost, as a provider that bills none
does, and the call reads unpriced: counted at its bound against every ceiling. Moves it named: `behaviour_keys`
estimator fb614a67932c8f8a -> 0e78b5eac62febe0; `tests/test_spend.py::
test_a_raised_ceiling_is_reshared_over_every_live_cycle_never_handed_whole_to_one` reads A's room off its own count.

## CI's three reds (run 46865795288 on d6e59437f; `gh run view 46865795288 --log-failed`)
1. **mypy**: `tests/test_spend.py:1797` `room // eighth.usd`, `eighth.usd` is `float | None`. Mine; fix it plainly.
2. **offline-run**: `webapp/lib/served-values.generated.ts stale — regenerated`. The served values moved with the
   world (a money sentence, presumably). Regenerate through the gate's check, and name in your report which served
   values moved and why each is the honest reading (an unpriced send shown as unreported, never $0.00).
3. **playwright** `e2e/cold/launch.spec.ts` "Start runs the round live": `the launched round is never live` (no
   "Pause run" within 120 s; the campaign was minted). Green at 436112d9f. Find why at the root before touching the
   spec: the likely suspect (NOT verified) is that the check-in's and the optimizer's unpriced sends now count at their
   bound and use up the e2e campaign's budget, so the run stops (or is refused) before it is ever live. If that is
   it, decide where the truth is: is the bound itself far above any bill (see `docs/specs/code-debt-cleanup.md` § 05
   "A cell is held far above its bill": the hold-size root), is the e2e world's budget below what a real start needs,
   or should the world price the models it serves? A spec edit that waits longer or a budget raised only for the
   test is a patch, not the root: say why your fix is the root. A run that stops before it is live must SAY so on the
   page (a served stop); if it says nothing, that is a second finding: report it.
Run the full gate (`--web` included: playwright) before you report; every check green.

## Owns
`scripts/offline_world.py`, `scripts/offline_run.py`, `docs/developer/offline-run.md`, `webapp/e2e/**`,
`webapp/lib/served-values.generated.ts` (by the gate), `promptpotter/assets/behaviour_keys.json` (by the offline run,
never by hand), `tests/test_spend.py` (the one fact named above only).
Not yours: everything under `promptpotter/` but the keys file. If the root is in `promptpotter/` (a hold size, a
budget default, a stop that says nothing), build nothing there: report the root with file::def and a proposed fix,
and stop. Also not yours: `CHANGELOG.md`, `complexity_ledger.py` BASELINE. Public repo: no box campaign or job id.
