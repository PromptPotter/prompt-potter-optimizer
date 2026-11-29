# wr4-wake: no wait reads a clock; a waiter is woken by the write it waits on (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr4-shared.md`.

**Why (move E5).** Five waits poll a constant where a write they wait on could wake them. A poll is latency, CPU,
and a test that patches the constant to 0. A wait on a deadline (a rate limit's cooling, a stop's timeout) is a
timer, not a poll: it stays.

**Old code. Account for every item: deleted, or re-homed (where, and why).**
- In-process:
  - `infrastructure/llm/send_pacing.py::Backpressure._hold` returns `HELD_POLL_S` when `_out >= _at_once`: the
    release in its `finally` is the write it waits on.
  - `application/scoring/turns.py::_ScoringPhase.until` polls `HELD_POLL_S` for a room another run's cell frees.
    `infrastructure/backend.py::_SENDING` knows every phase on the machine, so a cell landing or a phase leaving
    `sending` can wake them. Its docstring also names the press, a command another process files: that wait is
    the cross-process link below.
  - `HELD_POLL_S` itself, once no in-process wait reads it.
- Cross-process:
  - `infrastructure/backend.py::MachineSlots._wait` polls the slot locks every `HELD_POLL_S`;
  - `application/host_surface.py::_task_result` sleeps `_SETTLE_POLL_S` on a command another process acts on;
  - `application/commands/dispatcher.py::_settled` sleeps `_ACTING_POLL_S` on a first call's end;
  - `infrastructure/store/io.py::_poll_lock`, the poll under `take_lock(wait_s>0)`;
  - `tests/test_security.py::_held_at_arms_gate` patches `_SETTLE_POLL_S` to 0.

**The collapse.** Two links, one commit each, in this order:
1. **In-process.** One wake on the write: the release, the cell's landing, a phase's exit. Use an `asyncio`
   primitive the writer owns, never a new registry beside `_SENDING`.
2. **Cross-process.** One mechanism for every wait on another process's write: the command log's end write
   (`store/command_log.py`), a slot's release, a lock's release. Prefer a blocking OS lock handoff (the actor
   holds the command's lock while it acts; the waiter blocks on taking it, off the loop) over a file watch. Use
   stdlib only, on Linux and Windows. If a platform's primitive polls inside (`msvcrt.locking` retries each
   second), name it and pick the one that blocks (`LockFileEx` via `ctypes`, or `fcntl.flock`).

If a wait has no write to ride (the press is a ledger record another process files, with no lock to hand off),
report its design: what write would carry it, and who files it. Never shorten a constant as the fix.

**Data.** None. No re-key. Decisions, requests and derived files are unmoved on every leg. The offline world's
waits get faster, so name any leg whose wall time moves.

**Load: row "Two wounded legs move under load".** Its path is traced:
- a projection's write (`append_line`, `write_json`) takes `io.py::write_lock`;
- `write_lock` waits through `_holding(_poll_lock(lock_path, LOCK_TIMEOUT))`, which raises `TimeoutError`;
- `read_model.py::LedgerIndex.shielded` catches it as an `OSError` and appends `derived_file_stale`;
- that warning is a `round_warnings` entry, which the judge reads as a decision.

After link 2, run the row's re-test: every leg alone, then every leg beside a busy `pytest -n auto`, keeping both
homes.
- If a leg still moves, report the timed trace (who held the lock, and for how long) and the design that keeps a
  decision from reading a desk's load.
- Never raise `LOCK_TIMEOUT` as the fix.

**Owns:**
- `infrastructure/llm/send_pacing.py`, except `Backpressure._announce` and `_heard` (wr4-money's);
- `infrastructure/backend.py`;
- `infrastructure/store/io.py`'s lock helpers;
- `application/scoring/turns.py::_ScoringPhase.{until,wait}`;
- `application/host_surface.py::_task_result` and `application/commands/dispatcher.py::_settled`;
- `infrastructure/store/command_log.py`'s end write;
- the tests that patch a poll.

Close the rows **A freed slot idles up to `HELD_POLL_S`** and **A command's settle and a retry's wait re-read on
a clock**. Also close **Two wounded legs move under load** if its re-test holds; otherwise restate it with your
trace.

**Done when:**
- `git grep -nE "HELD_POLL_S|_SETTLE_POLL_S|_ACTING_POLL_S|_LOCK_POLL_S" -- promptpotter tests` is empty;
- every `asyncio.sleep(` left in `promptpotter/` waits on a deadline (list them);
- no test patches a poll;
- every leg is unmoved, both alone and beside a busy pytest;
- package lines are measured;
- the full gate is green.
