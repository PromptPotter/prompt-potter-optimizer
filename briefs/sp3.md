# sp3: a seat's end never stops the other seats

You are chain **sp3**. Root **R37** (what a scored cell costs the one event loop is its own work, never a recomputation of what already stood). Measured on two paid L4 pilots: at the end of each inner run's origin bench pass the whole process stands still; 1,257 s of 141 minutes in one pilot, 171 s of 45 in the other, growing about 0.4 s for each inner run already in the home. While it stands, no seat sends. Read `common.md`, `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus. BASE: `81e7d346c`** (`release/next`): `git fetch origin release/next && git checkout -B arc/sp3 81e7d346c`.

## Links, one commit each, `wip/sp3` after each
1. The suspected cause, read in the code and not profiled: `bench/line.py::_pair_origins` walks EVERY campaign of the store on the event loop, folding each one's bench passes (`line_passes`) before it asks whether the draw is the same. **Profile first** on an offline home with 10, 30 and 60 finished inner runs; if the cause is another function, fix that one. Ask in order:
   does an inner L4 seat need this pairing at all (who reads `OriginBenchPairedRecord` for an inner campaign)? If nobody, a seat files none. Else: the cheap question (instrument and bench rows) before the costly read, and the read off the loop if it is still long.
2. The same measurement over the rest of a run's end and a round's end (election, round file, readout, export): name each stretch over 100 ms at 60 finished inner runs, and remove those that recompute what stood. No new cache beside the one weight that bounds what a process keeps.
- Proof: seconds the loop stands still per inner run end, at 10, 30 and 60 runs, before and after; decisions unmoved.
- Running beside you on this base: `cm1` (`head_to_head.py`, `domain/bench.py`), `ac1` (accounts, `jobs/quota.py`), `mc1` (call and bill records, the set-aside in `bench/line.py`), `gt1` (`scripts/`, `tests/`), `st1` (type cycles). Delivered, not yet joined: `rs1`, `er1`, `wm1`:
  read their diffs (`origin/arc/<id>`) where you share a file. A file of another chain is touched only where you cannot close without it; name it in the report.
- **Proof:** a measured before and after. Full gate `--py --web --against 81e7d346c`, every moved leg and key attributed. LEAN: the package shrinks or the report says what grew it. Tests only by the repo's own rule. No paid call, no migration code, no
  xdist, no WSL gate, never `--no-verify`. Edit with the Edit tool, never by scripts.
- **Push:** `wip/sp3`, `arc/sp3`, `out/sp3-report`, under 60 lines; ledger rows closed or filed, CHANGELOG in the user's words where a user can see it.
