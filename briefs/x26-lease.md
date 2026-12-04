# x26-lease: a cycle's hold is a lease read from the box log and the book (backbone v2, wave 6)

**BASE:** `29905fe3a` = release/next with x25-boxlog and x25-limits landed. `common.md` binds you; where it differs, this
brief wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**THE BAR (operator, 12-03 and 12-04):** readability and navigability outrank lines, and the package size is
accepted. Never inline a helper whose name states a step, and never write a line a reader must decode.

**Read first:**
- `docs/specs/backbone-v2.md` § How it lands, wave 6;
- `git show origin/brief/wave-5:briefs/RECON-backbone.md`: § 1, the wave 6 rows; § 3 "B1 LEASE"; § 5, symptom 2.

x25-limits has already made a cycle's holder its claim on the book, and x25-boxlog made a job the fold of the box log.

**Owns:**
- `opening.py::refuse_taken_cycle` and `slotless_opening`;
- `ChargeBook.money`'s liveness read;
- `holders.py`.

**Beside you:** x26-worker owns `opening.py::ForkCut` and `land_job`'s callers in launching, so `opening.py` is shared,
fenced at the def.

## Links

1. **The fact, red at base,** beside `test_a_taken_cycle_refuses_every_door_that_would_take_or_destroy_it`:
   - With a held cycle's job file and side files hidden from the reader, a delete still refuses, off the box fold and
     the book claim alone.
   - Once the holder's process is killed, the fold shows the lease ended and the delete goes through.
2. **The lease.**
   - A hold is alive while its box-log line is open and its holder's OS lock is held. Liveness stays a lock, not a
     record.
   - `holder_of` reads the fold and the book, never a queued file or the job dir.
3. **An unloadable record holds nothing silently** (symptom 2): a box line the fold cannot read is reported in
   `machine-status` and counted in capacity, and the hold it names is shown as unreadable, not held for good. Test it.

## Proof

- Equals-main: `offline_run.py --against` BASE's home. Every leg's decisions and requests are UNMOVED.
- The taken-cycle test passes at every door.
- `gate.py --changed` per link; the full gate once at the tip.
- **No wipe** (the holder line already left the ledger in x25-limits). Name it if one turns up.

**Push:** `arc/x26-lease`. Your **report** (`out/x26-lease-report`, at most 200 words) covers:
- the links, as +/−;
- the facts;
- the gate's result;
- Rows to file;
- Symptoms.
