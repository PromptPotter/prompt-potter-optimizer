# s3c-store-rowsb: a kept cut costs what its close added; a restart prices only lines past the mark; the keyed hold has a deadline

**BASE:** `7b5e93bae` (`arc/s3c-store-rows`'s tip, on `8eb59bdf0`). Start from it, and from `wip/s3c-store-rowsb` if
that exists. `common.md` binds you; where it differs, this brief wins. Read `git show
origin/out/s3c-store-rows-report:report.md` first. It is the pass this one finishes.
**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

## Why

`s3c-store-rows` closed five rows and left one deferred link, two rows and three Symptoms. Four of the Symptoms are
regressions or loose ends inside the mechanism it built, so they close before it lands. One link each, each with its
probe:

1. **A kept cut costs what its close added** (its own Symptom, `read_model.py::_write_checkpoint`).
   - Each cut pickles the whole kept fold, and every write re-reads and re-writes every cut: crossed-resumed grew
     727 KB → 3.2 MB at 5 closes.
   - On the desk, 96 inner-cycle checkpoints of about 3 MB each would multiply by their closes. The `.cache` that S3 took from 2.2 GB to
     about 280 MB would go back above 1 GB, and every checkpoint write would rewrite it all.
   - Root: a write appends only the cut it adds and never rewrites a kept one. Kept cuts together cost no more than
     the fold once plus what each close changed. If the fold's state cannot be cut by difference, keep the cuts a
     reader can ask for and name the rest's cost.
   - **Probe:** crossed-resumed at 5 closes is at most 1.5× the head-only checkpoint. The write after a close writes
     only that close's bytes. `view(CycleState, until=N)` still folds ≤ 49 lines for every N the base pass measured.
2. **A restart prices only the lines past the mark** (the deferred link 6, now its row, measured on the desk at
   `8eb59bdf0`).
   - The first `GET /api/v1/hierarchy` after a restart took 17.7 s.
     - Spend was 16.6 s: `CampaignStore.spend` → `spans_spend` → `priced_by_round` → `SpendRollup.bank`, called 284,564
       times.
     - `pickle.loads` was 11.6 s: 1,066,443 pydantic `__setstate__` calls, because `MoneyFold._usage` keeps every
       `TokenUsageRecord`, the book's `_parts` keeps every `CallPrice`, and the money book's checkpoint is 62 MB.
   - Root: a line's price is fixed once it lands, so the priced rollups by round are fold state in the same
     checkpoint, resumed from its mark. The fold keeps aggregates, not each line as a model.
   - **Build the home the probe needs:** a scratch script, never committed, that writes a copied home through the
     store's own doors (`tests/factories.py`, `tests/world.py`). It needs a money book above 40k lines and at least 60
     inner cycles of 4 rounds.
   - **Probe:** on that home, the first hierarchy read after a restart is under 2 s and `bank` runs only for lines
     past the mark. Give base and tip.
3. **The keyed hold has a deadline** (its Symptom, `io.py:1156`). The archive's keyed hold waits in the kernel with
   no `LOCK_TIMEOUT`, so a wedged holder blocks every archive write forever. The per-file `write_lock` it replaced had
   a deadline. Root: `KeyedLocks.take(block=True)` takes one, and the refusal names the holder as `write_lock`'s did.
   **Probe:** a held key past the deadline refuses, named.
4. **A release rings only its key's waiters** (its Symptom, `io.py:1071`). Every archive write's release rings
   `keys.lock`, so a claim waiter (`walk.py:204`) wakes for writes that are not claims. Root: one bell per key slot.
   **Probe:** a claim waiter wakes 0 times across N archive writes to other keys.
5. **An archive file kind admits only `keys.lock`** (its row). `file_kinds.py::Kind.lock_patterns` still admits
   `.name.lock` beside archive-scope files. **Probe:** a stray `.cells.lock` under the archive is refused by name.

Also fix the base pass's report nit: `gate.py --against` takes a revision, so pass it one.

## Owns

As `s3c-store-rows`: `infrastructure/store/read_model.py`, `measurement_archive.py`, `io.py`, `draft_store.py`,
`campaign_store.py` (its `spend`), `domain/money_fold.py`, `domain/spend_rollup.py`,
`domain/cycle_state.py::spans_spend`, `infrastructure/store/file_kinds.py`, `application/maintenance/steps.py` (only
if link 1 or 2 moves a filed shape: then ONE step, chained after the base pass's `353f1422993a65fc`), and their facts
under `tests/edges/` + `tests/rules/`.

## Beside it

`fx-day-b` (gate, leg store, CI, `health.py`, `tests/journeys/conftest.py`) and `launch-lines` (`LaunchSpan`,
`RunScope`, `open_cycle.py`, `runner/entry.py`'s launch code, `bench/fork.py`) are running. Never edit their files;
a need there stops the link and is named.

## Proof

- `gate.py --changed` per link, and the full gate at the tip.
- `gate.py --against 8eb59bdf0`: offline-run and equals-main green; every digest unmoved, or each move named with its
  cause.
- **surface-ledger:** give `package_lines` base → tip. The landing raises the ceiling once for both passes, so name
  what the lines carry.

**Push:** `arc/s3c-store-rowsb` (the base pass's five commits plus yours, one commit per link). **Report:**
`out/s3c-store-rowsb-report`, at most 400 words:
- links as +added/−deleted;
- each probe, base → tip;
- the desk-sized home's numbers;
- gate;
- rows closed and filed;
- Symptoms, every one.
