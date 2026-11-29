# bb-cycle: move N7 step b, a cycle is one fold and each written file its view (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Spec: `briefs/backbone.md`
§ 4 row **N7** (step b), § 8's rows mapped to N7, and § 10.1. N7 step a has landed: `Line` names its
scope, the cycle's pure folds live in `domain/cycle_state.py`, the line algebra in `domain/cycle_line.py`,
and `ledger_scan.py` is gone. § 10.1's measurement held: `--derived` was unmoved on all 53 legs after
step a, so step b is this chain's, not W's.

**The root.** One cycle is still folded three times. `projections/live_dashboard.py::LiveDashboardProjection`
(≈400 lines of `_handle_*`) rebuilds round summaries, arms and the election off records that
`cycle_state.py::_StandingFold` and `domain/narration.py::Narration` already fold, and
`cycle_state.py::_IndexFold` feeds a second `_StandingFold` for `index.json`. So `dashboard.json`,
`index.json` and the round file read three folds of one cycle. Make ONE fold, `CycleState`, in `domain`,
and make the dashboard, the index, the readout, the audit and the round file views of it: a new ledger
fact edits the fold, never a projection.

**Carry these:**
- (bb-fold's row) "A cycle's dashboard folds rounds beside the standing fold". Re-test:
  `git grep -cE "def _handle_round_(closed|entered)" -- promptpotter` is 0.
- `cycle_state.py::_IndexFold` keeps no second `_StandingFold`.
- `promptpotter/infrastructure/CLAUDE.md:11`: the `CycleEventLog(` probe points at a `domain` file the
  ladder already forbids it, so it proves nothing. Point it where a second fold could grow, or delete it.
- § 8's "A line's spent rounds at three sites" (N7 †), if it is still open: one site.
- § 5 V9: the round folds rebuild the same rounds. Test it: the fold's rounds equal the round files'
  for every offline leg.

**Every written file stays byte-identical.** `gate.py --against <BASE> --derived` must read
`derived UNMOVED` for every leg. The fold-snapshot CACHE alone may drop. No wipe, no re-key:
equals-main shows decisions AND requests unmoved for every leg, and every digest is unmoved. If one
moves, stop and report it with the leg.

Owns: § 4 N7's file set for step b (`projections/*`, `domain/{cycle_state,cycle_line,narration,
dashboard_rows,cycle_index,run_standing}.py`, `views/readout.py`, `served_dashboard.py`, `hierarchy.py`,
`hierarchy_subtree.py`, `cycle_reads.py`, `scoring/closed_rounds.py`), with tests and docs. Running
beside you:
- `bb-walk` (N8's walk) may change a flight or call record's READER in a projection: it edits import and
  call lines there only, and names them.
- `bb-inner` (N11) and `bb-mint` touch none of your files.
- W (the fold's one reader) waits for you: add no record field.

Done when:
- one function folds a cycle, and `git grep` names its one definition;
- the re-tests above pass;
- `--derived` and equals-main are unmoved for every leg;
- the package lines are given against step b's share of ≈ −670 (step a landed −14), with `type_cycles`
  and `ladder_edges`;
- the full gate is green.
