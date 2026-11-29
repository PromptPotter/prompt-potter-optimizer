# b6-launch: one launch request, one opened source, one mint-and-hold (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `b07d0efb2`. Above `935d07f6f`, it holds b6-clock, b6-gate link 1, b6-definition and
b5-node. Read `git log --oneline 935d07f6f..b07d0efb2` first: b6-definition's three commits are your predecessor.

**Design.** `briefs/launch-design.md` § 2 (b6-launch) and § 3 (the `instrument` carrier) are this chain's design. It
is decided: follow its four links in order, with their old code, Owns, done-when greps and sizes as written. Its
counts were taken at `935d07f6f`. Re-count each at your BASE and report both.

**Decided (beyond the note).**
- `Asked` stays; the family ends at 11 classes.
- A lone mint does not plan before its slot, so both admission orders stay (the note's § 4 fork 1).
- The carrier is `domain/run_handles.py::Spawner(book, kind, root_round)`, built in `inner/tasks.py::enter_inner_cell`
  before the inner run binds its round. It rides `LaunchRequest.spawner` → `LaunchAsk.spawner` → `hold_job`, and
  `LaunchSpan.spawner` → `arm_run_controls` → the nested book. `RunScope` goes 12 → 11.

**SURVIVOR.** No reshape (§ 0):
- `Job.holder`'s bytes, `HeldBudget`, `Hold.resource` and `RootFiling` stay.
- A moved digest is a defect in this chain, not a re-key (§ 2 Data).
- If a link would move one, stop that link and report it.

**Shared (regions by def):**
- **b6-seat** runs beside you, at `935d07f6f`. It owns `open_cycle.py::{PreparedRun,open_launch,_enter_init,open_line_cycle}`,
  `origin.py`, `bench/cycle.py` and `runner/round.py`. Yours in `open_cycle.py` is `::arm_run_controls`.
- **b5-refusal2** runs beside you. It owns `jobs/launcher/opening.py::Opening.{__exit__,_stamp}` and
  `run_stop.py`. Neither is yours (§ 2 Owns).
- **b6-pool** owns `scripts/offline_run.py` and `scripts/processes.py`. Neither is yours.

**Done when:**
- The note's § 2 done-when reads, at your BASE's recount: every grep at 0 or its stated count, and `RunScope`
  at 11 fields.
- The sizes hold.
- Every leg is UNMOVED, derived files included, and the six digests are equal to BASE's.
- The full gate is green.
