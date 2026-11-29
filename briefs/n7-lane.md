# n7-lane: one fold of a cycle; the readout is a view, and a round is entered once (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `f9522e9b1`. Your BASE holds n7-judge, so the judge reads `served.json` and `export.json`.

**Design.** `briefs/n7-design.md` is N7's design note, written at `935d07f6f`. It is decided. Re-count every grep at
your BASE, and report both counts.

**Links,** one commit each, in this order:
1. **A1 and A2:** a line's outputs ride its queue entry; the readout is a view.
2. **B1–B3:** one cursor, one holder of the closes, one formula.
3. **C2:** liveness and the ledger's clock become record folds in `cycle_state.py`, so the ledger is parsed once.

**Decided:**
- **Fork 3:** a fork's first calls audit under its cut round. B1 names the moved `served.json` audit on a fork leg.
- **Fork 4:** a round's notice survives a re-entry of the same round.
- **`cycle_state.py` ≤ 1,395.** C2 adds about 35 lines there and deletes about 49 in `infrastructure/`. The
  earlier ≤1,250 is not reachable.
- **Stops:** A2 stops if `readout.log` moves. B1 stops if `dashboard.json` moves on a check-in or fork leg. Either
  one reports the read that moved.

**Shared:**
- b7-io owns `views/readout.py::_mirror` and `read_model.py::file_sig`.
- w-rest owns `_handle_cycle_final` and `CycleFacts`' `final` read.

**Done when:** every link's grep reads its target, the sizes hold, every leg is `derived UNMOVED` except fork 3's named
move, and the full gate is green.
