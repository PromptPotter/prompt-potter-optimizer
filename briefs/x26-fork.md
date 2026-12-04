# x26-fork: a fork is its two records; an opening's cleanup faults are reported states

**BASE:** `4ace4210b` = `arc/x26-worker`'s tip (one worker entry, built on release/next 29905fe3a). `common.md` binds you;
where it differs, this brief wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**THE BAR (operator, 12-03 and 12-04):** readability and navigability outrank lines, and the package size is
accepted. Never inline a helper whose name states a step, and never write a line a reader must decode.

**Read first:**
- `git show origin/out/x26-worker-report:report.md`: its link 3 (cut), its row "A fork is a two-phase `ForkCut`
  beside its records", and its two Symptoms;
- `docs/specs/backbone-v2.md` § How it lands, wave 4 ("forks as two records").

**Owns:**
- `opening.py::ForkCut` and `Opening.__exit__`;
- `commands/launching.py::parse_cycle_start`;
- `bench/resume.py::resume_with_divergence_check`;
- `initialization/open_cycle.py::onto_fork`;
- `bench/fork.py`, `domain/fork.py`, and `lineage.py`'s two records.

**Beside you:**
- **x26-limits2** owns money, including any money def in `open_cycle.py`;
- **x26-append** owns the box log's append;
- **x26-envdoor** owns `home_from_env` readers.

`open_cycle.py` is shared, fenced at the def.

## Links

1. **Forks as two records.**
   - **Fact, red at base:** a fork files exactly `CycleMintedRecord` (with `parent`, `forked_at_offset`, `cut_round`,
     `fork`) and `CycleSupersededRecord`, and nothing else describes it. `git grep -c "class ForkCut" -- promptpotter`
     1 → 0, and `parse_cycle_start` 6/3 → 0.
   - A crash between the two leaves a state the fold reports: a minted fork whose parent is not yet superseded is
     named, not a stub swept silently.
2. **Cleanup faults are reported states.**
   - `Opening.__exit__`'s failed stop-declare (`opening.py:72` at the worker tip) is only an exception note today.
     Root: the stamp is written outside the release's own write. Make it ride that write.
   - The failed stub withdrawal (`opening.py:248`) is still listed by `deletable_stubs`. If link 1 removed stubs, say
     so. Otherwise name its reported state.
   - Each gets a test.

## Proof

- Equals-main: `offline_run.py --against` BASE's home. Every leg's decisions and requests are UNMOVED, the resumed and
  forked legs included.
- `gate.py --changed` per link; the full gate once at the tip.
- **Wipe:** if a fork stub's or a record's on-disk shape moves, name the rows. This is pre-L4, so a wipe is allowed.

**Push:** `arc/x26-fork`. Your **report** (`out/x26-fork-report`, at most 200 words) covers:
- the links, as +/−;
- the facts;
- the wipe;
- the gate's result;
- Rows to file;
- Symptoms.
