# wr4-money: a nested run's money has one filing and one book (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr4-shared.md`.

**Why (map N10r).** An outer run folds its inner ledgers (`domain/cycle_line.py::enclosing`). Three money paths
still predate that fold:
- the spawner's book reaches a hold through the run mode;
- a provider hold is filed on two ledgers;
- the outer's stop may read its own ledger alone.

A resume's divergence check rides along by file.

**Old code. Account for every item: deleted, or re-homed (where, and why).**
- `infrastructure/run_scope.py::InstrumentMode.enclosing`. It is narrowed to the spawner's `SpendBook` at three sites:
  - `infrastructure/llm/spend_book.py::SpendBook.nest`;
  - `application/jobs/holds.py::admit_money`;
  - `application/jobs/holds.py::hold_job`.

  `open_cycle.py::drain_cycle` calls `rescope(book=book.enclosing)`.
- `infrastructure/llm/send_pacing.py::Backpressure._announce`. It appends a `ProviderHoldRecord` onto the sending
  ledger and again onto the root's, and `_heard` is keyed by ledger only for it.
- `application/runner/entry.py::declare_run_stop`, and `close_cycle`'s result. Each reads `StopSpend.spent` over the
  run's own ledger (`LEDGER_SPEND`). Beside them, `domain/cycle_state.py`'s `LINE_SPEND` and `CYCLE_SPEND` read
  the enclosing fold, and `domain/money_fold.py` keys `overshot` by `call.ledger`.
- `application/bench/resume.py::resume_with_divergence_check`. It runs whole under `asyncio.to_thread` in
  `open_cycle.py::open_line_cycle`, only because its cut takes the gate.

**The collapse.** Four links, one commit each:
1. **The spawner's book is an argument.** An inner run's admission takes the spawner's book as an argument of
   its ask. `InstrumentMode` keeps only `root_round` and `kind`.
2. **A hold is filed once, on its sender.** The outer reads the hold through its fold.
3. **The outer's stop reads the spend it caps.** First trace the cap counts through an inner hold, including
   `jobs/holds.py::spend_counts`. Write a test: an outer whose inner rounds pass its ceiling.
   - If it overruns, the stop reads the enclosing spend, fixed at the fold rather than at the reader.
   - If it halts at its ceiling, close the row with the trace and keep the test.
4. **A resume decides on the loop and cuts off it.** The divergence decision runs on the loop, and only the cut,
   which takes the gate, goes to a thread.

Close these rows:
- **The spawner's book rides `InstrumentMode` only to reach a hold**;
- **A provider hold is filed twice under a nested run**;
- **An outer run's overshoot may read its own ledger alone**;
- **A resume's divergence check and its cut are one off-loop function**.

Correct the last row's re-test: its grep no longer matches the current spelling.

**Data.**
- The L4 leg's root ledger loses each `ProviderHoldRecord` copy. Name the move and its judge rule.
- Every other leg is unmoved, and decisions and requests are unmoved on every leg.
- If link 3 changes when an outer halts, name the leg and the record.

**Owns:**
- `application/jobs/holds.py`;
- `infrastructure/run_scope.py::InstrumentMode`;
- `spend_book.py::SpendBook.nest` and the inner admission;
- `send_pacing.py::Backpressure._announce` and `_heard`;
- `runner/entry.py::declare_run_stop` and `close_cycle`'s stop spend;
- `domain/money_fold.py`;
- `application/bench/resume.py`;
- `open_cycle.py::drain_cycle` and `open_line_cycle`'s resume call;
- their tests.

**Done when:**
- every item is accounted for;
- `git grep -c "held(nested.enclosing" -- promptpotter` is 0;
- the L4 leg holds one `ProviderHoldRecord` per hold across its ledgers;
- the overshoot test stands;
- `git grep -n "to_thread(resume_with_divergence_check" -- promptpotter` is empty;
- every leg moves only as named;
- package lines are measured;
- the full gate is green.
