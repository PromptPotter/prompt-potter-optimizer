# v2-L: one appender for the folded logs, then one writer of the money book (cloud · Opus)

**Binding:** `briefs/common.md` and `briefs/v2-shared.md`. **BASE:** `origin/release/next` at `238b538e1`.

**Read first:**
- `briefs/v2-sequence.md`: § 1 (the rows "Records → all" and "Money lines"), § 5 "L · K2′ → M1′", and § 6's row for
  K2′ and M1′;
- `briefs/v2-attack.md`, attacks 5 and 9;
- `briefs/v2-design-control.md` (K2) and `briefs/v2-design-money.md` (link 1, the writer).

What is measured there is measured; do not re-derive it.

**Link 1, K2′: `Log[R]`.**
- `infrastructure/store/log.py::Log[R]` holds the row adapter, the lock, the tail, the folds, conditional append
  (the shape of `command_log.py:445`) and per-row durable (the shape of `wallet_store.py:189`), built in from the
  start.
- It sits under exactly three folded logs: `CycleEventLog` (`infrastructure/ledger.py`), `CommandLog`
  (`store/command_log.py`) and `ChargeBook` (`store/wallet_store.py`).
- `read_model.py`'s append-then-index (`:572`) and `ledger.py`'s (`:45`) go through it.
- Leaf appenders keep `io.append_jsonl`.
- No handle on `data_root.Kind`: it ranks above the stores, and a handle there is an import cycle.

**Link 2, M1′: one writer of the book.**
- Every money line is built inside `ChargeBook`'s verbs: `hold`, `restate`, `settle`, `release`, `lapse` and
  `refund`. `lapse` covers `spend_book.py:777,790`.
- `settle` returns the `Bill`s it appended (the cycle ledger reuses them at `spend_book.py:781`; M6 deletes that
  return later).
- There is no `grant` verb: `grant.json` is not a line, and it is M4b's.
- The `Hold` that `holds.py:118` writes to the cycle ledger is M6's: leave it, and name it in the commit.

**Files you own:**
- `infrastructure/store/log.py` (new);
- `infrastructure/ledger.py`;
- `infrastructure/store/{command_log,read_model,wallet_store}.py`;
- `application/jobs/holds.py`;
- `infrastructure/llm/spend_book.py`;
- `application/maintenance/landing.py`.

**Pinned:** keep these signatures, and do not edit their callers: `CycleEventLog.open`, `CommandLog(account,
jobs_dir)`, `ChargeBook(account)`.

**Test first** (green before and after), at the right tier in `tests/test_spend.py` or `test_identity.py`:
- a `Hold` and a `Refund` are fsynced before the verb returns, and a `Bill` is not;
- `settle` lands its bills and its close in one locked write;
- a duplicate key refuses inside the write under two writers (409 `idempotency_key_acting`).

**Done when** (counts at BASE in brackets):
- `git grep -cE "append_line\(" -- promptpotter`, outside `store/{io,log}.py`: 1, `readout.py` [5 hits in 4 files,
  the def included];
- `appending\(` outside them: 1, `measurement_archive.py` [4/3];
- `append_jsonl\(` in `ledger.py` and `read_model.py`: 0 [2/2];
- `(charges|book)\.append\(` in `promptpotter/application promptpotter/infrastructure`: 0 [10/3].

**Falsifier:** `v2-shared.md`'s, and `tests/test_spend.py` whole. No byte on disk changes. Legs `warm/` and
`resumed/` are named in your report.

**Wipes:** none.

**Stop** if:
- `Log` needs a per-log branch;
- a verb needs a new line shape;
- `data_root.py` or a leaf appender needs an edit;
- `CycleEventLog.append`'s behaviour changes.
