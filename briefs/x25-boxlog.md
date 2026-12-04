# x25-boxlog: one box log; a job is the fold of its lines (backbone v2, wave 3)

**BASE:** `93006d946` = release/next, at Python 3.14. `common.md` binds you; where it differs, this brief wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**THE BAR (operator, 12-03 and 12-04):** readability and navigability outrank lines, and the package size is
accepted. Never inline a helper whose name states a step, and never write a line a reader must decode.

**Read first:**
- `docs/specs/backbone-v2.md` (§ The spine; § How it lands, wave 3);
- `git show origin/brief/wave-5:briefs/RECON-backbone.md`: § 1, the wave 3 and wave 6 rows; § 3 "A1 BOXLOG"; § 5,
  symptoms 1, 2, 3 and 5. The recon is a read at 93006d946: re-check every count at your base.

**The demonstration:** "What is job X doing?" today spans eight files and locks:
- `jobs/<id>.json` and its `ended/`, `refused/`, `queued/` and `unswept/` side dirs;
- `.live-jobs`, `.landing` and `producers/*.lock`.

After this chain it is one log, in order.

**Owns:**
- `application/jobs/{registry,reaper,interlock,machine_status}.py`;
- `infrastructure/producer_lock.py`;
- in `holders.py`: `job_path`, `queued_path`, `refused_path`, `ended_path`, `read_job`, `in_flight`. The holder defs
  `holder_of` and `hold_released` are x25-limits', so `holders.py` is the one shared file;
- `domain/job.py`, `config/paths.py`, the Host rows of `data_root.py::INSTALL_KINDS`, and new `domain/records/box.py`.

The readers must keep working: `maintenance/{landing,reset}.py`, `notices.py`, `run_phase_control.py`,
`infrastructure/run_state.py` and `main.py`. You may edit only their job-read lines, and you must name each one.

## Links

1. **The fact, red at base,** beside the registry's tests in `tests/test_security.py`: a launch queues, is promoted,
   runs and ends. The lines naming its job id in `jobs/box.jsonl` then read, in order: asked, queued, claimed,
   admitted, landed, started, ended. The jobs dir holds no per-job file.
2. **The log:**
   - One append-only box log, written through the package's one appender type (wave 1's).
   - Each `LAUNCH_MOVES` move is an appended line, and `Job` is its fold.
   - The side dirs, `.live-jobs` and `.landing` become events.
   - `JobRegistry`'s public methods keep their names.
   - Each launch line carries its command id, which x25-worker needs.
   - The OS locks that prove a process alive stay locks: liveness is not a record.
3. **States the fold must report:**
   - a book hold with no admit line, for a crash between the money write and the admit stamp;
   - an unreadable line, which is reported and counted in capacity, never silently dropped;
   - a promoted queued launch, which gets its log;
   - an ended job, whose history stays in the log: no seven-day deletion of a job's record. Cut the log by an append
     rule if it must be bounded, and say which.

   Each gets a test.
4. **The landing's wipe, decided:**
   - The `job` and live-jobs-index rows are SURVIVOR rows today, so an old job file would refuse the landing.
   - Ship the drop: make them WIPE rows (or the row the data root's grammar names for a counted drop), so a landing
     drops the old jobs dir, counted and named.
   - The daily launch quota restarts with it: say so in CHANGELOG.

## Proof

- Equals-main: `offline_run.py --against` BASE's home. Every leg's decisions and requests are UNMOVED. Name any
  derived move.
- `gate.py --changed` per link; the full gate once at the tip. The landing key moves (expected): name it.

**Push:** `arc/x25-boxlog`. Your **report** (`out/x25-boxlog-report`, at most 250 words) covers:
- the links, as +/− by area;
- the red-at-base fact;
- each state from link 3 and its test;
- the wipe, as rows and what goes;
- the readers you edited;
- the gate's result;
- Rows to file;
- Symptoms.
