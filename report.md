# sd1: a send that left and never answered is counted off the book

`arc/sd1` = `75e42f3e`, one commit (both rows share one mechanism). Base `74877d51` (`arc/ln30`). `origin/main` dated Fri Dec 18 12:00:05 2026 +0100.

**Closed.** A send's close (`Release`, `Bill`) says `unanswered`; its hold names the cell; `Money.unanswered_under` counts, for a cell or an inner campaign. The counters in `backend.py`, `errors.py`, `send_failure.py` and `LLMResponse` are gone.

Scratch probe of `measure_sample`, base → tip (a stand-in seat and a real DSPy program, not a whole L4 run):
1. Seat, send timed out, ends typed: **0 → 1**. With a 5xx beside an unread bill: 1 → 2. Timed out, ends untyped: None → 1. Answered, never left: 0 → 0.
2. DSPy, first ask times out, second answers: **0 → 1**. First 500, resent: 0 → 1. Clean, or a 400: 0 → 0.

**What each reader shows now**
- Cell's row: the count, on success or error. A cut cell states it too (was unknown); at 0 it stays unknown.
- Bill and dashboard: money unchanged; a dropped send still costs nothing.
- Outer cell: its inner campaign's count, dropped sends included.
- Resume/replay: a row counting any reads every step unread, at (count + 1) × its node's bound. Now true of DSPy, Harbor and seat rows. **With no bound (a seat, DSPy without `max_calls`), a cap that prices replays refuses `no_rate`.**
- A send whose process died before its close counts.
- A grader's own asks are not in the row's count, as before.

**Net** (+/−): `promptpotter/` 168/170, `tests/` 18/27, `webapp/` 1/1 (generated). `package_lines` 113327 → 113325, `test_lines` 16892 → 16883, `test_facts` 232 → 232.

**Proof**
- Full gate `--against` base: 32 checks green. `equals-main`: every leg UNMOVED.
- `--digests`: all six identical. The landing key moves.
- Holdout untouched. `--changed` was not run apart: the full gate covers the one commit.

**Decided in-run**
- Harbor reads the count through `spend_book.py::cell_unread_sends`; a direct run-scope import raised `piece_edges`.
- The DSPy test child's duplicate engine is gone.
- `wip/sd1` holds the unsquashed history, before that Harbor move.

**Rows closed** (R16): "A send dropped with no bill…", "A cell that holds its own sends…".

**Rows to file** (R16)
- **A typed seat row with no step reads as having sent nothing** (sd1, 12-25): `sample_measurement.py::recorded_amount` takes 0 unread sends and no step as no spend, though the inner run's sends were answered and billed. Root: the row says what its inner run spent. **Re-test:** a seat whose inner send answered and that ends typed is not read as nothing sent.

**Symptoms**: none beyond that row (`sample_measurement.py:215`).
