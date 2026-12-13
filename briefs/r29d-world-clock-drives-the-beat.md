# r29d-world-clock-drives-the-beat: the offline world ticks no wall-clock heartbeat, so a leg's ledger and readout file the same lines under any load

## House rules
**Model: Sonnet.** **BASE: 7f99a0a37**. Every `file:line` and count below was read at `d34d53dd2` (release/next's tip then;
`7f99a0a37` differs from it by one ledger line only): recount each at your base, and cite ledger rows by their bold
title. `briefs/common.md` and `briefs/RUNNER.md` bind you; where this differs, this brief wins.
**Not landed (stop if it prints anything):** `git log --oneline --grep "r29d" origin/release/next`.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r29d-world-clock-drives-the-beat 7f99a0a37`; if
`origin/wip/r29d-world-clock-drives-the-beat` exists, continue from it (common.md successor rule).

**ROOT IT CLOSES (R29):** **The offline world owns its clock and order and has a door for every fact; no test seats a
record by hand**. This chain closes ONE row of it and says so: R29 stays open (its three other rows stand).
**ROW IT DISSOLVES:** **`potter/l4-pin`'s derived digest moves with load**.
**FILE SET (every file the chain may edit):** `scripts/offline_world.py`, `docs/developer/offline-run.md`,
`docs/specs/code-debt-cleanup.md` (the one row, nothing else). NO file under `promptpotter/` is edited: the engine
already reads its beat's wait through one name (below), and production timing is the engine's untouched code.

## Symptoms (at base)
1. The beat is a wall interval. `promptpotter/infrastructure/heartbeat.py:20` `HEARTBEAT_INTERVAL_S = 10.0`; `:55`
   `lateness = await sleep_measuring_suspend(HEARTBEAT_INTERVAL_S)` in the loop `_beats` (`:53`), which files a
   `CellBeatRecord` (`:75–86`, a `CallBeat` files `LLMCallProgressRecord`, `:62–72`) every tick while a block is open,
   its `elapsed_s` read off `time.monotonic()` (`:50`, `:61`). `shared/clock.py:45–48` `sleep_measuring_suspend`
   is `asyncio.sleep` plus `time.time()` lateness.
2. The world's L4 outer cell runs a whole inner campaign inside `heartbeat(CellBeat(sample.id), ...)`
   (`application/scoring/sample_measurement.py:490`; the claim wait `application/scoring/walk.py:203`), which takes
   wall seconds, so a loaded pool beats more often. Every other world cell answers in-process and finishes before a
   first tick, which is why only `l4-pin` shows it.
3. A beat lands in the readout and in every ledger offset. `domain/narration.py:476–487` `_progress` prints
   `since {start:%H:%M:%S}Z` and says a wait again where `(detail, inner)` moves; `offline_run.py::derived_files`
   (`:2246`) digests `readout.log` as a set of `_prose` lines and every file through `_addressed(…, own, above)`, which
   names a ledger line by its offset, so one extra beat line shifts the offsets of everything after it. `_ledger`
   (`:2047`) picks no beat record, so the decisions and requests never see it: that is why `--against` reads UNMOVED
   while `--derived` does not.
4. The world already frees one wait from the wall clock and leaves this one: `offline_world.py:1270–1281`, inside
   `install_network`, swaps `send_pacing.held_wait` (`vars(send_pacing)["held_wait"] = unslept`, restored by
   `restore`, `:1283–1286`); nothing swaps the beat's wait. The `RunScope.launch_clock` / `LaunchClock`
   (`infrastructure/run_scope.py:56`, `domain/run_handles.py:52`) is a launch instant, not a tick: it is no seam for this.

## Owns (each def the chain edits, with every holder; recount with `git grep -nw`)
- `scripts/offline_world.py::install_network` (`:1221`), its docstring and its one swap block. Holders: `offline_world.py`
  def `:1221` and `held` `:1312`; `scripts/offline_run.py` import `:97` and calls `:601`, `:1027`, `:1177`, `:1483`;
  `tests/world.py` import `:24` and `:399`; `docs/developer/offline-run.md:60` (the `gated/` row, prose only) and a
  comment at `tests/edges/dspy_child.py:115` (neither edited). Every offline entry (a leg, a served
  home, a child process through `held`, the suite's `offline` fixture) reaches it: that is the reason the swap sits
  there and nowhere else.
- READ, NEVER EDITED: `promptpotter/infrastructure/heartbeat.py::sleep_measuring_suspend` (the name `heartbeat`
  imports, `:14`, uses once, `:55`) and its def `promptpotter/shared/clock.py:45`. `git grep -nw sleep_measuring_suspend`
  holds exactly these three lines at base; recount.

## Settled by the orchestrator (not yours to reopen)
Offline, the beat's wait is PARKED (the world files no `cell_beat` / `llm_call_progress` line), not driven by a
deterministic world tick, because a world cell has no wall duration. No new leg and no new ledger row for beat
coverage: a beat is narration, recoverable, and no leg reached it deterministically before. Nothing in `tests/`,
`scripts/` or `tests/journeys/served_leg.py::INVARIANTS` names a beat record (critic grep at `d34d53dd2`), so
parking breaks no invariant. The swap rides the module-attribute door the world already uses (`vars(send_pacing)
["held_wait"]` and `termnorm.env_block.ENDPOINTS` in this same function): the world owning its clock by binding the
engine's one named wait, not a monkeypatch beside a second mechanism.

## The decision (the one link; no key moves)
**Wrong (at base):** symptoms 1–3: a beat is filed per wall interval, so the offline legs' ledger and readout depend on
how long the machine took.

**The decision.** The seam already exists: `heartbeat.py` reads its wait through the module-level name
`sleep_measuring_suspend`, the way every sender reads `send_pacing.held_wait`. Production binds it to
`clock.sleep_measuring_suspend` (unchanged); `install_network` binds it, for the offline world, to a wait that never
returns, so a beat's task sits parked until the block's `finally` cancels it (`heartbeat.py:96–101`). In the world a
cell has no wall duration, so no beat is a fact of it ("the unobserved is unknown, never a default"): the world files
NO `cell_beat` and NO `llm_call_progress` line, under any load. Concretely, in `install_network`:

- add a nested `async def parked(seconds: float) -> float:  # noqa: ARG001 -- sleep_measuring_suspend's signature`
  whose body is `await asyncio.Event().wait()` followed by `raise AssertionError("a parked wait returned")`
  (so the return type holds without a value; do not return 0.0, which would read as "on time");
- beside `wire = vars(send_pacing)` (`:1274`) add `beats = vars(heartbeat)`; extend `real` (`:1275`) to
  `(wire["held_wait"], termnorm.env_block.ENDPOINTS, beats["sleep_measuring_suspend"])`, set
  `beats["sleep_measuring_suspend"] = parked` beside `wire["held_wait"] = unslept` (`:1281`), and extend `restore`'s
  unpack (`:1285`) to put the third back. Import the module as `from promptpotter.infrastructure import heartbeat` beside the existing
  `send_pacing` import, and extend the docstring `:1222` to "and sleeps no backend resend's wait, and ticks no heartbeat";
- comment the swap in one line: `# A world cell has no wall duration: a beat would file how long this machine took.`

No flag, no second clock, no change to `heartbeat()`, `HEARTBEAT_INTERVAL_S`, `CellBeatRecord` or any reader of a beat
(`narration.py:269`, `cycle_state.py:436,1014`, `dashboard_fold.py:382`, `readout.py:113`): they stay, and production
reaches them. A parked wait ends nothing early: `on_suspend` (`heartbeat.py:57`) is only called past
`SUSPEND_GRACE_S` and no world has a suspend.

**Holders of what is deleted:** nothing is deleted from the engine; the "per wall interval" mechanism is the engine's
production behaviour and stays. The offline world's beat is removed by binding, and no test or leg reads a beat today
(`git grep -lE "cell_beat|CellBeatRecord|LLMCallProgressRecord" -- tests scripts` prints nothing at base; recount).

**Census of other wall reads on the offline path** (critic's audit at `d34d53dd2`; `heartbeat.py`'s wait is NOT the
only wall read a leg runs, it is the only one that changes a LINE COUNT). Audited: `llm_call.py:211` `duration_s`,
`backend.py:383-481` `_clock`, `reuse_cache.py:104-113`, `spend_book.py:676-710` (all `duration_s` / `step_timings` /
`total_time`, cut by `offline_run.py::_UNSHARED_KEYS`); `readout.py:477` round elapsed (prose, cut by `_PROSE_CLOCK`);
`walk.py:363` `launched_at` -> `FlightWaiting.since` (live-only, `None` at a run's end); `sample_measurement.py:93`
`CellEnvelope` `asyncio.timeout` (a cell's wall budget, none tripped at world scale; a trip moves decisions and
`--against` reads it); `rung_until` (`io.py:990`, "no clock"); `heartbeat.py:50,61` and `clock.py:45-49`
(`lateness` -> `on_suspend` -> `unworked_s`: parked away with the beat). NOT cut by a digest key and filed with wall
values: `send_pacing.py` cooldown (`send()` `:253-262` sleeps `held_slice` real wall, `loop_now()`; `:285,297`
`since` / `resumes_at` epochs on `ProviderHoldRecord`; `:306` `ProviderEasedRecord.held_s`). `run_l4` throttles its
first send (`offline_run.py:1459`, `throttled_once`, a 429 with `Retry-After: 0` = a 1 s cooldown), so `l4-pin` files
these. They change a value, never a line count (`_announce` is once per strike), and only `since`/`resumes_at`/`held_s`
of them could reach a digested string; if the post-edit pair still differs, look here FIRST. Procedure: run the
Probe's two builds first WITHOUT the edit and diff each `derived.json`; after the edit, if the two builds still
differ, name the file and key (`python - <<EOF` over the two JSONs, print the differing names), then find the wall read
that files it (`git grep -nE "time\.monotonic|time\.time\(|datetime\.now|asyncio\.sleep|loop_now|asyncio\.timeout" --
promptpotter/application promptpotter/infrastructure/llm promptpotter/infrastructure/backend.py`). **It is this
chain's root too (the offline world owns its clock): fix it here**, through the same module-attribute door
(`vars(send_pacing)` already holds `held_wait`; bind the world's own value for the read that files the stamp, e.g.
`loop_now` or `held_slice`, restored with the rest), then rebuild the pair and show it equal. Only if no module
attribute reaches the read (an engine edit would be needed), stop the chain and name the read and its file:line
in the report's first line.
A second wall read outside the file set is cut: say it under "rows to file" and stop the link (common.md: three cuts
stop the chain). Do not widen the swap to hide it.

**Probes** (counts before → after):
- `git grep -nE 'vars\(heartbeat\)|heartbeat\.sleep_measuring_suspend|"sleep_measuring_suspend"' -- scripts` 0 → 1 pair
  (swap and restore), and `git grep -c "sleep_measuring_suspend" -- promptpotter` stays 3 lines in 2 files.
- **The Re-test, as the ledger writes it** (two builds of one tree, one beside a loaded pool). Offline legs are cached
  by tree content (`scripts/leg_store.py`), so a second build of one tree is a cache hit: delete the entry's home the
  first build printed (`leg <name> <home>` lines) between the builds, or run the second under a second
  `PROMPTPOTTER_HOME`/worktree of the same commit, and say which you did. Steps, shell named (bash):
  1. `python scripts/offline_run.py --straight --optimizer=potter --l4=pin` → note the printed `leg ... <home>`;
     `find <home> -path '*l4-pin*' -name derived.json` → `sha256sum` each (`derived.json` is a per-cycle map of file digests:
     diff the JSONs, not only the hashes); also count `grep -c "waiting —" ` over the outer cycle's `readout.log`,
     `grep -cE '"record_type": "(cell_beat|llm_call_progress)"'` and `wc -l` of its `.runtime/cycle_events.jsonl`
     (the ledger's counts the stored homes read 232/239/239 lines and 14/21/21 waiting lines at r30d).
  2. Start the load: `for i in 1 2 3 4 5 6; do python - <<'EOF' & done` with `while True: pass` as the body (six busy
     Python processes on a 4-core runner), record their pids, run the second build beside them, then stop ONLY those pids
     (`kill $pids`). Never kill another process.
  3. Print both digests, side by side, and both line counts. They must be EQUAL, and the beat-record count 0 in both
     ledgers (14 to 21 waiting lines before the edit: run the same pair WITHOUT the edit first and print them, so the
     proof is falsifiable). If the loaded base build already reads equal to the idle one, the load was too light: raise
     it (more busy processes) and rerun; if no load makes the base pair unequal, report "not falsified" in the first
     line, never "proven".
- `python scripts/gate.py --py --against 7f99a0a37`: every leg UNMOVED (decisions and requests), `potter/l4-pin` READ (its
  entry built and compared, not skipped); then `python scripts/gate.py --against 7f99a0a37 --derived` is expected to read
  `potter/l4-pin` derived MOVED where the base's l4-pin home holds beat lines (print that home's beat count; with
  zero beats it reads UNMOVED, which is fine, and `derived no base` where a base home filed none) and every other
  leg's derived UNMOVED: print the verdict lines verbatim. A leg other than `l4-pin` moving derived is a finding: it files a
  beat in the base, so name it.

**Parity:** one door. The five entry points share it because the swap sits in `install_network`, which every offline
entry reaches (CLI legs, `/potter-run`'s world, `application/embedded_run.py` tests, the served app's world `served()`
-> `held`, the webapp's journeys); the REST API and webapp run production timing. No entry point gains or loses a
capability.

**Keys:** none. **`WORLD` (key B) does NOT bump**: `offline_world.py:67–71` bumps it for "an edit to an edge's answer
that moves a straight run's or the nested L4 leg's decisions or requests", and a beat is neither (`_ledger` picks no beat
record; `--against` must read UNMOVED, which is the proof). If a leg's decisions or requests DO move, stop: WORLD would
bump and the premise is wrong, so report which leg. **No engine-served value moves for a real run**: `promptpotter/` is
untouched, so `HEARTBEAT_INTERVAL_S`, `RECENT_STEP_S`, `WEDGED_AFTER_S` and the served `fmtGap` input are byte equal;
prove with `git diff --stat 7f99a0a37 HEAD -- promptpotter webapp` printing nothing. No landing key, no step, no
`SERVED_CONTRACT`, no behaviour key, no treatment digest, no cell address. Run data on disk: old homes keep their
beat lines and read as they did (no reshape, no reader of two shapes).

**Ledger:** in `docs/specs/code-debt-cleanup.md` delete the bullet "**`potter/l4-pin`'s derived digest moves with load**"
(`:572–577`) whole, and in R29's header probe line (`:533`) and its table row (`:50`, `none yet · 4 rows`) change `4 rows` to `3 rows`
(recount the top-level bullets: hand-seated, cut-in-flight, admitted-loss stand). R30's
second row (`equals-main` reads derived money always; `--derived` deleted, `:634`) stays: it is the follow-up below.

**Docs (same commit):** `docs/developer/offline-run.md` "What is faked, and how": one sentence that the world answers a
wait of a held send unslept and ticks no heartbeat, so a leg's ledger carries no `cell_beat` or `llm_call_progress` line
and two runs of one tree stay byte identical under load; in the `l4-pin/` row (`:66`) nothing else changes.

## Not in this chain
- **R30's "`equals-main` reads derived money always; `--derived` deleted"** (`:634`): it needs every leg's derived digest
  stable, which this row closes for `l4-pin`; its own chain deletes the flag (`scripts/gate.py:79`,
  `gatehouse/selection.py:19`, `offline_legs.py:82–98`, the docs line `offline-run.md:80`). Not here: another root's
  files.
- **A leg that reaches a beat** (an outer cell open past a world-defined tick, so `narration.py::_progress`,
  `cycle_state.py:436`, `dashboard_fold.py:382` and `readout.py:113` are judged by a leg): no leg reaches them today
  (they were reached by accident under a slow machine), and a world tick is a new knob, a holdout change briefed apart,
  under R29's "legs nobody wrote". Add that one bullet there; do not build the knob. Name in it that parking also
  leaves no offline append for `run_state.py::RUN_FRESH_S` / `_beating` (`application/CLAUDE.md:39`: "an await that
  can outlast `RUN_FRESH_S` heartbeats or is served wedged"): no leg or journey reads a live run's state
  (`tests/edges/test_reaper.py` seats its own ledger mtime), so nothing reds.
- Any other wall read the census finds outside the file set (named in the report).

## Report
First line: any owed proof not run, and why (a loaded build that read equal at base; a leg that moved). Then, each with
its command: the base's two `l4-pin` derived digests and counts (before the edit, loaded vs idle), the same after, the
`--against 7f99a0a37` and `--derived` verdict lines, the `git diff --stat 7f99a0a37 HEAD -- promptpotter webapp` (empty), +added /
-deleted lines by file, `test_lines` and `test_facts` unchanged, and the pids you started and stopped.
