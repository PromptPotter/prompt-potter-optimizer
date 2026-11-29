# wr3-chain: a ledger's CycleState is its chain's fold; the dashboard, feed and ray are its views (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr3-shared.md`.

**Why.** wr2-fold made `CycleState` the one fold of a cycle's OWN ledger. Three readers still fold apart, because a
fork's own file holds only its branch:
- the dashboard folds the fork's chain from its parent's prefix;
- the ray narrates every line;
- the feed narrates the fork's closes with no origin.

Read wr2-fold's report (`origin/out/wr2-fold-report:report.md`), § "Old-code accounting", for the design it left.

**Old code. Account for every item: deleted, or re-homed (where, and why).**
- `infrastructure/projections/live_dashboard.py::fold_at` and `::_start`, the dashboard's chain fold;
- `infrastructure/store/family_ray_queries.py::_RayTail` and its own `Narration()`. `git grep -c "Narration()" --
  promptpotter` is 2; the target is 1;
- `live_dashboard.py::_AT_ONCE`'s per-record writes: 4,098 dashboard writes over 84 offline cycles, 2,578 of them
  from `PhaseRecord`.

**The collapse.** A ledger's `CycleState` is the fold of its chain: started from the parent's state at the cut, and
folding its own span. Every `CHAIN` line reads its last span alone. The dashboard, the chat feed and the ray are
views of that one state, and none folds again.
- **The ray's clock** reads every line's stamp (`EVERY_ARM`). Decided (operator mode): the state folds the stamp of
  every line it is fed, its envelope, and the content of the kinds it knows. An unknown kind refuses no stamp. If
  this cannot hold, stop and report why.
- **`CYCLE_FACTS`** resets at the own mint.
- **The dashboard** is written at a round's close and at its drain alone. That moves a killed leg's
  `dashboard.json`: name it as an expected derived move, with that leg's judge rule.

Close these rows:
- **Two narrations beside the fold**;
- **The dashboard folds a fork's chain beside the ledger's own fold**;
- **The feed and the ray narrate a fork's close without its standing**;
- **A restated close seats no arms in the narration folds**;
- **The dashboard is rewritten ≈49 times a cycle**.

**Data.** Every `CHAIN` and `CYCLE` line's `then` reshapes. Name each kind and derived file that moves. The
fold-snapshot cache drops by its code key. Decisions and requests stay unmoved on every leg. Derived files move
only as named here.

**Owns:**
- `domain/cycle_state.py`, `domain/cycle_line.py`, `domain/narration.py`;
- `infrastructure/projections/{live_dashboard,event_stream}.py`;
- `infrastructure/store/{family_ray_queries,read_model}.py`;
- `application/served_dashboard.py`: its fold reads only.

**Done when:**
- every item is accounted for;
- each row's re-test holds;
- every leg's decisions and requests are unmoved;
- package lines are measured;
- the full gate is green.
