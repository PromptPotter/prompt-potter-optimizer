# b7-io: an appended line costs one file, and a settle is no fsync (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `17aa10e78`.

**Why.** `origin/out/b6-tests-diag-report:report.md` § 3 measured this at `935d07f6f`; read it first. One pytest
suite takes 67.6 s on Linux and 644 s on the desk (Windows). Most of that is per-append file syscalls, which a
round walk multiplies. This is a production shape, and the live box pays it per cell.
- **Every append is a lock-file round trip** (`store/io.py::appending` → `write_lock`): about 10 syscalls and 2 file
  opens per line. The budget-cut test does this for 3,103 lines.
- **`views/readout.py::_mirror` appends `readout.log` line by line:** 642 locked appends in one test.
  `readout.log` is the headless UI (a device reads the run folder), so it stays written.
- **Every spend-book `hold` and `settle` is a durable, fsynced wallet line**
  (`llm/spend_book.py` → `store/wallet_store.py::append`, `data_root.py::Kind.durable`): 2.05 fsyncs per priced send.

**Operator decision (11-29).** A hold is made durable before its send. Its settle is written and flushed, with no
fsync. A crash between them leaves the hold as the bill, never less than was spent.

**Links.** Each link is one commit.
1. **One file per appended line.** An append takes its exclusion on the target file itself: an OS byte-range lock
   on the open target, or one held `KeyedLocks` handle per ledger. It does not open a `.X.lock` file per line.
   - **Cross-process exclusion is a fact here, and stays one.** The API, a runner and a CLI append to one ledger.
   - If exclusion between processes cannot be kept without the lock file, stop this link and report the def.
   - Delete `.X.lock` files nothing takes any more.
2. **`readout.log` takes one append per event.** `_mirror` writes an event's lines in one locked append, not one
   per line. The file's bytes are unchanged: the same lines in the same order.
3. **A settle is not fsynced.** Durability is chosen by the record, not the path: a hold line is durable, a settle
   line is flushed. `Kind.durable` keeps the files that need it whole, such as job files and accounts.
   - Name every other line kind on the charge book and its choice. A `Refund` stays durable.

4. **A read stats once per change, not per read.** `infrastructure/read_model.py::file_sig` makes 15.4k of the
   budget-cut test's 45k stats, and `layout.py::inner_cycle_ledgers` 1.7k (report § 3). A read reuses the signature
   that its own append or fold already took, or one walk per read. The read's answer stays the same.
   - N7 owns `read_model.py`'s other defs; `file_sig` and its callers' stat path are yours.

**Old code reaches 0 by def** (links 1–3; link 4 is measured below):
- `write_lock`'s per-append lock-file open, if nothing else takes it;
- `_mirror`'s per-line append;
- the fsync on a settle line.

**Data.** None: every file's bytes stay the same. The SURVIVOR files' durability is unchanged. Every leg must read
UNMOVED, derived files included, and the six digests equal.

**Measure (the done-when).**
- Re-run the report's profile on the budget-cut test
  (`tests/test_scoring.py::test_a_round_the_budget_cuts_elects_only_past_the_panel_gate_and_stands_once_closed`).
  Report opens, stats and fsyncs per priced send, before and after. They are about 28, 183 and 2.05 at
  `935d07f6f`. The targets are opens ≤ 14, fsyncs ≤ 1.05 and the test's stats ≤ 30k (45k today).
- Report the suite's wall time and the offline run's wall time, before and after, on your machine.

**Owns:**
- `infrastructure/store/{io,wallet_store,data_root}.py`'s append, lock and durability defs;
- `views/readout.py::_mirror`;
- `infrastructure/llm/spend_book.py`'s `hold` and `settle` write calls;
- `read_model.py::file_sig` and `layout.py::inner_cycle_ledgers`;
- their tests.

**Not yours:** `scripts/`, `tests/` beyond those defs' own facts, and every record's shape.

**Done when:** the three items are at 0 by def, the three counts are at their targets, every leg is UNMOVED, and the full
gate is green.
