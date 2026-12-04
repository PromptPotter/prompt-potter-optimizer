# x26-append: a box line the fold cannot take is refused at append

**BASE:** `29905fe3a` = release/next (wave x25 landed). `common.md` binds you; where it differs, this brief wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**THE BAR (operator, 12-03 and 12-04):** readability and navigability outrank lines, and the package size is
accepted. Never inline a helper whose name states a step, and never write a line a reader must decode.

**Read first:** `git show origin/out/x26-lease-report:report.md`, its two "Rows to file". Both are states the system
can enter and not report, the costliest kind (CLAUDE.md):
1. An unreadable `adopted` line leaves a live run read dead and its money freed (`holders.py::hold_released`).
2. An unreadable asked line holds a slot for good (`Box.held_faults`, plus `JobRegistry.reap_orphans` skipping faulted
   jobs).

**Root (one):** the box log's appender validates each line against the fold's line model before it writes, so a line
the fold cannot take never reaches `jobs/box.jsonl`. A line that was torn on disk (a crash mid-write) is still possible,
and for that one keep store's per-fold block. Then reap a faulted job once its producer's lock is gone, so torn lines
also free their slot.

**Owns:**
- the box log's append door (`domain/records/box.py` and wherever `BoxLog` appends);
- `holders.py::hold_released`;
- `registry.py::reap_orphans` and `occupied`.

**Beside you:** x26-worker owns the launch entry and `admission.py`; x26-limits2 owns money. Touch neither.

## Links

1. **Facts, red at base:**
   - a malformed `JobAdopted` (any line the fold's model refuses) raises at append and leaves `jobs/box.jsonl`
     unchanged;
   - `occupied()` drops a faulted job once its producer's lock is gone.
2. **The fix** for both.

## Proof

- Equals-main: `offline_run.py --against` BASE's home. Every leg's decisions and requests are UNMOVED.
- `gate.py --changed` per link; the full gate once at the tip.
- No wipe.

**Push:** `arc/x26-append`. Your **report** (`out/x26-append-report`, at most 150 words) covers:
- the links, as +/−;
- the facts;
- the gate's result;
- Rows to file;
- Symptoms.
