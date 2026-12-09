# s0b-wake: every wait is woken by the write it waits on; the mute no production code binds goes

**BASE:** `469c355ab` (release/next). `common.md` binds you; where it differs, this brief wins.
**SPEC:** this brief and the ledger rows it names by title; delete each row you close.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

**THE BAR:** readability and navigability outrank lines. Ship the root, never the patch.

## Why

Six waits re-read another process's write on a clock, and two facts exist only because of it: a test patches a poll
to zero, and the authored-round fact cannot hold a round in the world. A wait woken by its write costs no tick and
reads the same on a loaded desk as on an idle one.

## Links, in this order (one commit each)

### 1. `MutedLog` goes
Row: "`MutedLog` has no production binder". Delete `infrastructure/ledger.py::MutedLog`, the `None` returns of
`bound_ledger` / `append_record` it forces, its holders in `initialization/scoring_scope.py` and `run_scope.py`, and
the tests that bind it as a probe render's mute. A probe render that needs a mute brings it when it lands.
Probe: the row's re-test.

### 2. A lock wait blocks in the kernel
Row: "A cross-process wait re-reads on a clock", its lock half. `origin/arc/wr4-wake`'s `669786318` built it (a lock
wait blocks through `flock` or `LockFileEx`), 143 commits behind: rebuild it onto BASE, never rebase.
`store/io.py::_poll_lock`, `_polled`, `_try_lock_at` and `_LOCK_POLL_S` go. Its Windows path was never tested, which
is why it did not land: write the fact so it runs on Windows (the orchestrator lands there) and name the
`sys.platform` branch it exercises on Linux.

### 3. A write no lock spans rings its waiter's doorbell
The row's second half, as it states the design: each waiter listens on a `multiprocessing.connection` address filed
under its subject, and the filer sends one byte after its append. `host_surface.py::_SETTLE_POLL_S`,
`commands/dispatcher.py::_ACTING_POLL_S`, `send_pacing.py::HELD_POLL_S` (`backend.py::MachineSlots._wait`, the
press, `scoring/turns.py::_ScoringPhase.wait`), `scoring/walk.py::_CLAIM_POLL_S` and `runner/round.py::_POLL_S`
(`hold_for_operator` awaits the draft's event) go. With them: "A held scoring phase polls the command log per tick",
"A walk's window type is spelled twice" (`walk.py::Armed` beside `command_log.py::LookaheadWindow`), and "The
authored-round fact still walks a hand-driven round" (the world holds a round for its arms; `execute_round(` leaves
`tests/test_scoring.py`). A lost byte must not hang a wait: the waiter reads the log once on connect, so a write
before it listened is seen. Stdlib only.
Probe: the row's re-test (none of the constants exists and no test patches a poll); each other row's re-test.

## Owns
`infrastructure/store/io.py`, `infrastructure/ledger.py`, `initialization/scoring_scope.py`, `run_scope.py`,
`host_surface.py`, `commands/dispatcher.py`, `infrastructure/llm/send_pacing.py`, `infrastructure/backend.py`
(`MachineSlots._wait` only), `application/scoring/turns.py` and `walk.py` (the waits and `Armed` only),
`store/command_log.py` (`LookaheadWindow`), `application/runner/round.py` (`hold_for_operator`), the offline world's
doors for a held round, their tests and docs, the rows above.
**Shared with s1-store-walk and s-scorer-presets:** `tests/test_security.py`, `tests/test_identity.py`: edit only the
facts your links move. Never touch `infrastructure/store/stores.py`, `campaign_store.py`, `layout.py`,
`application/inner/`, `application/optimizers/`, `application/scoring/formula/`, `research/datasets/`,
`assets/behaviour_keys.json`, `maintenance/steps.py`.

## Proof
- Each link's probe. `gate.py --changed` per link; the full gate once at the tip.
- `offline_run.py --against` BASE's home: every leg's decisions and requests UNMOVED (a wake moves timing only);
  digests unmoved.
- Print each L4 pin seat's `source_pin.instrument` at the tip as `y1-rows` did; it must equal BASE's (`4e2f1338`,
  `b4b90f06`, `e8f1a160`, `a8b76b25`, `991b6190`).

**Push:** `arc/s0b-wake`. **Report** (`out/s0b-wake-report`, at most 400 words): links as +/−; each probe before and
after; the seat instrument print; gate; Rows closed; Rows to file; Symptoms.
