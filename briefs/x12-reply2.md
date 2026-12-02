# x12-reply2: land x12-reply green: the replay keeps a skip its arm's earlier walk did not take, and potter's pressed move is named

BASE `origin/wip/x12-reply` (45bfeed81, x12-reply's built link on a3e2a239b), rebased onto `origin/release/next`
(1bb0fb685) first. SPEC is this brief plus `origin/brief/wave-5:briefs/x12-reply.md` (the link's own brief) and
`origin/out/x12-reply-report:report.md` (read both). `common.md` binds the rest. Push your commits on top; the
integrator lands the whole stack. Runs beside x12-world and x12-chart2b (cloud) and a local chain.

## Why x12-reply stopped (its report; re-trace each)
The full gate at its tip was green but for two offline legs:
1. **gepa's skip twin**: backend cells `(142,146,106) -> (148,152,106)`. gepa's child now carries the laid reply
   form, so its minibatch gate turns false and the skip lands on the parent's second walk in round 1. On resume the
   parent's first walk is re-filed as `Measured`, and `domain/cycle_state.py` (~l.652) pops the skip keyed by
   (round, arm), so the resumed parent re-buys 6 cells. The same origin text at base stays UNMOVED only because there
   the skip hits the child. **This is a replay bug the reply form exposed, not caused**: a skip keyed by (round, arm)
   is erased when an earlier walk of the same arm is replayed. Fix it at the root in the replay: a skip is the walk's
   it was filed on, so a replayed earlier walk of that arm leaves it standing. A guard at the pop site that tests
   "earlier walk" is a patch unless the key itself names the walk; say which you built and why it is the root.
   Fact first, red at base: the offline leg itself (gepa skip twin under the laid form) is the journey; if a pure rule
   of the fold carries it, add its table row in the fold's test file (`tests/test_archive.py`).
2. **potter's pressed run: the record MOVED** (base UNMOVED). Not diagnosed. Diagnose it: is it the same replay key
   (a press re-files a walk), a cell the laid form now answers differently on purpose (then the record moving is
   expected: name the field and why, and the leg's assertion is what is stale), or a third cause. Fix a bug at its
   root; never relax the leg to pass.
Also from its report, review these two edits outside its Owns and keep or reshape them at their root:
`domain/opt_search_point.py::with_params(prompts=)` and `domain/strict_model.py::model_copy` (it raised "id Extra
inputs" once `id` was cached).
Then: full `scripts/gate.py` green, equals-main on every leg (name each that moves with why), digests base vs tip.

## Owns
x12-reply's Owns (its brief) plus `domain/cycle_state.py` (the replay's skip only), `domain/opt_search_point.py`,
`domain/strict_model.py` (`model_copy` only), `scripts/offline_run.py` (a leg's assertion only where you show it is
stale). Not yours: `domain/{dashboard_rows,dashboard_fold}.py`, `application/served_dashboard.py`, `mask/**`,
`webapp/**` (x12-chart2b), `scripts/offline_world.py`, `webapp/e2e/**` (x12-world), `application/jobs/**`,
`tests/{test_spend,test_security,test_world_edges}.py`, `CHANGELOG.md`, `behaviour_keys.json` by hand,
`complexity_ledger.py` BASELINE (x12-reply measured 113860 on a3e2a239b: report yours). Public repo: no box id.
