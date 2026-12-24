# A measured row costs fewer trips to the disk

Base `276af8ceb`, tip `arc/io1` (4 commits). Every number is counted or timed offline on Linux, nothing paid.

System calls on run data per scored cell, by `strace` on the process that walks the leg:

| | ordinary run, base | tip | L4 self-optimization, base | tip |
|---|---|---|---|---|
| scored cells | 262 | 262 | 1,324 | 1,324 |
| stats | 127.6 | 86.7 | 181.5 | 122.5 |
| opens | 42.4 | 33.2 | 61.8 | 45.8 |
| closes | 42.1 | 32.9 | 61.4 | 45.3 |
| writes | 29.6 | 28.7 | 40.3 | 36.9 |
| fsyncs | 2.08 | 2.08 | 1.85 | 1.85 |
| lock and unlock calls | 27.7 | 31.7 | 33.6 | 32.8 |

**Speed did not move on Linux.** Offline self-optimization leg, whole command, three each, alternating: base 45, 50, 48 s; tip 49, 50, 47 s, so about 28 cells/s (1,324 cells over the wall, start-up and the straight leg included) on both. Whether Windows gains is unmeasured: nothing here ran there.

**Taken**
- An append-only file is its own lock: one open, not two; one stat feeds the next append and every fold.
- A replay's claim and usage lines are one append; so are a settle's usage lines. Its book lines are one write.
- Windows: a directory's notice wakes a wait only when its own file moved, at one stat a waited name.

**Left, and why**
- The two stamps (campaign, `campaigns/`): half of the opens left. One file would wake every campaign's readers falsely, or have the store's reader stat every campaign.
- The pause check stats the command log about 16 times a cell: another process writes it, so each read must ask.
- Hold, send, bill, start and score stay separate appends: each is on disk before the next act.
- A lock handle kept open between appends: on Windows it blocks a directory's move or delete.

**Proof**
- `gate.py --py --against 276af8ceb`: 26 green, every leg UNMOVED; digests equal base's. `--changed` was green at each commit.
- `hammer.py` (here; 6 processes x 4 threads on one log, a seventh waiting): 19,176 of 19,176 rows, ordered, waiter heard all; base 4.5 s, tip 3.3 s, one run each. 12 writers killed, each tail then torn by hand: cut, never read, on both.
- No fact asserts anything new: `test_send_hold.py` spies the renamed lock taker, `test_run_bill.py` calls the new `file_replay`. No holdout file touched.
- Package lines 112,773 -> 112,772 by the ledger (+207 -208).

**Never run on Windows** (`store/io.py`; type-checked for win32 only)
- `_lock_at` / `_unlock_at` defaults and the `_lock, _unlock` alias; `hear()`'s call of `_wake_moved` (that function was run on Linux by a scratch script, 11 cases).
- `_APPENDED_FILE`: `LockFileEx` on a write-only append handle, at byte `1 << 62`; `KeyedLocks` already locks past the end, on a read-write handle.
- `_compact_stamp` without its two seeks: the lock names its offset. **Run the hammer on a Windows desk before landing.**

Lock calls rose on the ordinary run: an archive file's append takes its archive's key and its own handle's lock.
