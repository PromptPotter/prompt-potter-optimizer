# b9-doors-3: a world cell has a price, and the budget cut's hand walks go (cloud · Sonnet; tests only)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `94820ce74e6b`.

**Why.** This is the first door of the §14 row "A fact the world has no door for is hand-seated" (read it).
`tests/test_scoring.py::_cut_by_budget` (`:4441`, 3 cases at `:4539,4547,4557`) and the θ cut (`:4562`) drive
`execute_round` and `post_round` by hand, because no declared budget cuts a world round. A world cell reports
`"cost_usd": 0.0` (`scripts/offline_world.py:887`), so USD never binds offline.

**Decided** (recon at BASE; re-check each line):
- **The cut's election is already a table.** `runner/round.py::panel_gate_on` is pure, and `test_scoring.py:3276`
  tables it. Every per-arm assertion of `_cut_by_budget` that the election decides belongs in that table, as a row.
  This covers strict vs off, the short arm, the full offspring, and the parent's arm reaching the δ fit. Add any row
  the table lacks.
- **What only a walk shows is coarse:** the stop reason, the rounds that stood, and the ledger's rows. A world leg
  reaches those through `World.campaign(cell_usd=...)`:
  - `cell_usd: float = 0.0` is stored on `FakeBackend` beside `hardness` and emitted as the cell's `cost_usd` at
    `:887`.
  - A fact declares `Budget(usd=(origin_cells + n) * cell_usd - cell_usd / 2)` and reads the `Ran`.
  - Choose `cell_usd` above a cell's worst-case hold (`scoring/sample_measurement.py::cell_bound`), or admission cuts
    early. Name both numbers in the report.
  - With 16 cells in flight, the cut lands somewhere in the round, not at its nth cell. The facts assert the stop and
    the rounds that stood, never a cell count.
- `scripts/offline_run.py:804`'s "a fake answered with a cost" guard stays: offline legs declare no `cell_usd`.
- The proposer's calls stay at $0 (their model is unlisted). Say so in the fact's docstring, since it is what keeps
  the cut on the cells.

**Links.** One commit.
- The door.
- The θ cut and `_cut_by_budget`'s stop and standing assertions as world facts.
- The election assertions as table rows.
- Delete `_cut_by_budget`, its three callers and the θ fact's walk.

**Done when:**
- `git grep -n "_cut_by_budget" -- tests` is empty.
- `git grep -c "execute_round(" -- tests/test_scoring.py` falls by the deleted walks' count. Name the before and after.
- Each deleted assertion is named in the report beside the fact or table row that now holds it, or as dropped with
  its reason.
- The §14 row's "A cell's budget" bullet is rewritten to what still stands (S3, S6, S13: say whether the door now
  serves them).
- The full gate is green, every leg reads UNMOVED, and the digests are equal at base and tip.

**Owns:** `tests/world.py`, except lines `440` and `452`, which are b9-selection's. Also `scripts/offline_world.py`'s
`FakeBackend` and `:887`, `tests/test_scoring.py`'s budget-cut facts and `panel_gate_on` table, and the §14 row's
bullet.

**Not yours:** every `promptpotter/` file. If a door needs one, stop and say which.

**Data.** None.
