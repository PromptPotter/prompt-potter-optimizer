# sp2: a scored cell costs the engine's loop as little as it must

You are chain **sp2**. Root: **what a scored cell costs the one event loop is its own work, never a recomputation of what already stood** (file it in the ledger under the store root, closed by you). Read `common.md` and
`wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`), `infrastructure/store/CLAUDE.md`. This stub wins over all.

- **Model: Opus. BASE: `399ab565a`** (`origin/arc/ln11`): `git fetch origin arc/ln11 && git checkout -B arc/sp2 399ab565a`.
- **Measured (12-23, at 9ad6245bf, a four-seat L4 round at Max speed, live and on a stand-in backend at 0.4 s):** all seats together make 11 to 15 racing cells a second, the loop 93 to 96% busy, about 70 ms of loop time a cell. The
  provider, TermNorm, the ceiling of 16, httpx and money waits are ruled out. In scratch: no `keys.lock` writes gave +25%; that and money reads kept in memory and no mid-round checkpoints gave +53%.
  Line numbers below are at 9ad6245bf; ln11 changed the store, so find each by its def.

## Links, one commit each, `wip/sp2` after each
1. **A key's lock byte is its own hash.** `infrastructure/store/io.py::KeyedLocks`: the byte offset is 60 bits of the 128-bit key, so `keys.lock` stays empty. Goes: `_slot`'s read and append path, `_slots`, `_read_off`, the
   torn-tail rule, the room check. Today every hold reopens a file that each new key appends to, twice an answer, and Windows rescans a changed file at each open. Two keys on one byte wait needlessly, about 1 in 10^7 at a
   million keys: say so where the rule stands. Check that a byte lock past the end of an empty file holds on Windows (`msvcrt` or `LockFileEx`) and Linux (`fcntl`), at offsets above 2^32. Same-process holds stay as they are.
   Old and new code lock different bytes: no run may be live at the landing; say it in the report.
2. **The book's room is a fold that moves with its own lines.** `_ScoringPhase.affordable` (`turns.py`) → `SpendBook.fits` (`spend_book.py`) runs about 2.3 times a cell and reads everything again, asking the disk each time whether
   every open job is alive (`wallet_store.py` → `holders.py`). The room moves when a line of the book lands; a holder's liveness is asked when a hold would be refused for room, and at a job's own change, never at each read.
   **A cap must stay exactly as tight:** no path may admit a send the old read refused. State the argument, and prove it on the offline legs that stop at a cap, with two processes sharing one book.
3. **Fold checkpoints** (`read_model.py`, every 500 lines, about 14 ms each on the loop): written off the loop or at a round's close, whichever removes code; a crash still loses no line, since the ledger is the record.
4. **The race's refit** (`race.py::PoBBCheck.check` → `rasch.py`), about a fifth of the loop: only if something is computed twice for one decision. **No change of a number**; `rc1` is changing which decisions are taken, so
   touch `rasch.py` alone, never `race.py`'s rule. Drop this link if the gain is under a tenth of the loop's time.
- **Not yours:** the ceiling of 16, one process a seat (write three lines in the ledger on what it would need: the ceiling is counted per process), `fsync` of money holds.
- **Measure:** before and after each link, one script of about a minute: an offline four-seat L4 round on a stand-in backend with a fixed 0.4 s latency, cells a second and the loop's busy share, two runs each. You are on Linux, where
  link 1 may show nothing; count its file opens and appends instead. I measure it on Windows.
- **Beside you:** `rc1` (`race.py`, `row_policy.py`, `turns.py`'s walk order, `measure.py`), `ln12`, `cv1`, `lb1`, `pl1`. In `turns.py` you own `affordable` alone.
- **Proof:** no treatment, behaviour, estimator or decision may move; if one does, stop at that link. Full gate `--py --web --against 399ab565a` at the tip. Tests only by the repo's own rule. No migration code, no paid call, no
  xdist, no WSL gate, never `--no-verify`. The package should shrink.
- **Push:** `wip/sp2`, then `arc/sp2`, `out/sp2-report`, under 90 lines.
