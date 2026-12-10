# s3c-store-rows: the read-model chain's five open rows, closed at their roots

**BASE:** `8eb59bdf0` (release/next with `s3-read-modelsb` landed: one checkpoint per subject, resumed
from its mark; appenders feed their own tails). `common.md` binds you.
**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

## Why

perf-S3 made derived state resume from a kept mark. Its two passes and two reviews left five rows in
`docs/specs/code-debt-cleanup.md` § 02. Each is a place where the store still re-reads, refolds or leaks what the
mark already holds. Close each at its root, one link per row, each with its row's **Re-test** as its probe. Read
the five rows first; they bind as written:

1. **A cold cut folds its ledger from line 0.** `read_model.py::LedgerIndex._prefix` starts from a kept cut only
   inside one process, so `view(CycleState, until=N)` is cold after a restart. Keep a fold checkpoint at each round
   close beside the tail's (in the subject's one checkpoint file, not a second file), and start a cut from the
   nearest one at or below it.
2. **The archive re-reads its own appends.** `measurement_archive.py`'s `RowTail`s re-open `cells` after this
   process's own appends (236 of ~358 opens on two edge files). The archive's appender hands its lines to its
   tails, through the same door `read_model.py::Log.append` uses. Do not build a second one.
3. **Archive write-lock files are never retired** (1,937 on the desk). `io.py::write_lock` makes one `.name.lock`
   per file. The archive's writes lock one byte per key in one file (`io.py::KeyedLocks`). The old lock files go in
   a landing step (a pure delete of `*.lock` under the archive, listed, removed and counted as one set), never by a
   reader.
4. **A tail that first met an absent file re-opens it after its own append.** An `ABSENT` mark carries no inode, so
   `_take` refuses the next own append. Give the mark what it needs to vouch, or let the first own append create
   the mark.
5. **A checkpoint write can outlive its subject's delete.**
   - A checkpoint is written only while its subject's anchor stands. `io.py::_created` must not recreate a
     checkpoint's mirrored parents for a gone subject.
   - Every move or delete of a subject goes through the one door that takes its checkpoint:
     `draft_store.py:87`'s `Path.rename`, `unlink_robust`, `StepTree.remove`/`move`. Grep every holder.
6. **A restart re-prices every spend line and unpickles a million models** (measured on the desk at S3's tip,
   2026-12-10; not yet a row, file it as you fix it). The first `GET /api/v1/hierarchy` after a restart took
   **17.7 s**, with every checkpoint kept; a warm re-read took 0.09 s. The same read under cProfile (30.5 s profiled)
   splits as follows:
   - **Spend, 16.6 s:** `campaign_store.py:285` `spend` → `cycle_state.py:1186` `spans_spend` →
     `money_fold.py:531` `priced_by_round` (192 calls) → `spend_rollup.py:156` `bank`, **284,564 calls**. "Priced
     once per view" holds within a process only, so every restart re-prices the whole log.
   - **Checkpoint load, 11.6 s:** `read_model.py:361` `_resumed` → `pickle.loads` over 97 checkpoints, which runs
     **1,066,443 pydantic `__setstate__`** calls. `projects/default/money_book.jsonl.ledger.pickle` alone is
     62 MB; the inner cycles' `cycle_events` checkpoints are about 3 MB each (282 MB in all).
   - **Root:** a checkpoint holds the fold's state, not the log re-expressed as models. The priced spend is part of
     that state, resumed from the same mark, so a restart prices only the lines past it. Decide by reading what
     the 62 MB holds. **Probe:** on a copied desk-sized home (the money book above 40k lines, at least 60 inner
     cycles), the first hierarchy read after a restart is under 2 s and `bank` runs only for lines past the mark.

## Owns

`promptpotter/infrastructure/store/read_model.py`, `measurement_archive.py`, `io.py` (`write_lock`, `KeyedLocks`,
`_created`), `draft_store.py`, `campaign_store.py` (its delete and `spend` only), `domain/money_fold.py`,
`domain/spend_rollup.py`, `domain/cycle_state.py::spans_spend`, `application/maintenance/steps.py` (one new
step and the landing key), `config/paths.py` and `infrastructure/data_root.py` (only if the lock file's path moves),
their tests under `tests/edges/` and `tests/rules/`, the § 02 rows.

## Beside it

`launch-lines` (a launch is its job's lines: `LaunchSpan`, the box log, notices) may run at the same time. It owns
the job and box files; never edit `infrastructure/holders.py`, `records/box.py` or `application/jobs/`. If a link
needs one of them, stop that link and name it in the report.

## Proof

- `gate.py --changed` per link; the full gate at the tip.
- `gate.py --against <BASE>`: offline-run and equals-main green, digests unmoved (or each move named).
- The step dry-run on a copied home with lock files present: it lists, removes and counts one set.
- Measure on the same copied `crossed-resumed` home as perf-S3: a cold `view(CycleState, until=N)` (lines folded),
  `read_tail` opens on `test_fork` + `test_store_writes`, and the archive home's lock-file count. For link 6, use a
  desk-sized home: the first hierarchy read after a restart, and its `bank` calls.
- surface-ledger: if `package_lines` is red, state the number and the reason; the landing raises the ceiling.

**Push:** `arc/s3c-store-rows`. **Report:** `out/s3c-store-rows-report`, at most 400 words:
- links as +added/−deleted;
- each Re-test;
- the four measurements, base against tip;
- gate; LEAN;
- rows closed;
- Symptoms (list every one).
