# r29e: a cell's seconds are read off one stopwatch, and the offline world hands every cell the seconds it serves

## House rules
**Model: Sonnet.** **BASE: <BASE>**. Every `file:line` below was read at `8baa95678`; recount each at your base and cite
ledger rows by their bold title. `briefs/common.md` binds you. **No paid call.** Landing key `L` and every other key
unmoved. This chain is CODE (one engine def) plus the world's one-line fill; it is not a world-only change (§ Decision 3).
**Not landed:** `git log --oneline --grep "r29e" origin/release/next` prints nothing.
**FRESH BUILD:** `git fetch origin && git checkout -B arc/r29e-world-times-a-cell <BASE>`; if
`origin/wip/r29e-world-times-a-cell` exists, continue from it.
**Waits-on (content check; a false one stops you):** r29d landed: `git grep -c "beats\[\"sleep_measuring_suspend\"\] = parked" -- scripts/offline_world.py` prints 1.

## ROOT IT CLOSES
**R29 · The offline world owns its clock and order and has a door for every fact; no test seats a record by hand**, its row
**An L4 cell's latency is the wall's**, whole. Rows it dissolves: that one (R29 goes 3 rows to 2 and stays PARTLY; recount
the table row's "rows" cell). It also unblocks, and does NOT edit, R30's **`equals-main` leaves derived files out unless
`--derived`** (its "Waits on" names this row: say in your report that the lander applies that bullet's edit after this lands;
it is the judge's, `scripts/gate.py` / `scripts/gatehouse/`).
**File set (every file you may edit):** `promptpotter/infrastructure/backend.py`, `scripts/offline_world.py`,
`promptpotter/connectors/CLAUDE.md` (one line), `docs/developer/offline-run.md` (the **The clock** bullet),
`docs/specs/code-debt-cleanup.md` (the R29 row and table count). Nothing else. A hit outside this set stops you; say which.

## Symptoms (at base)
1. An outer cell whose target is an inner run reports the wall's seconds. `promptpotter/infrastructure/backend.py:465` opens
   `started = time.monotonic()`, `:481` stamps `_clock(data, time.monotonic() - started)` after `run_inner_cycle`
   (`application/inner/spawn.py:333`, the `promptpotter` connector's `in_process_run`, `spawn.py:463`; it returns `data`
   with no `step_timings`: its seconds are core's, `connectors/CLAUDE.md:13`). `_clock` (`backend.py:91-93`) writes
   `data["total_time"] = spent_s` and `data["step_timings"] = {data["terminal_node"]: spent_s}`.
2. That stamp is the cell's `cost_s`: `domain/scoring.py:281-284` `sum(step_timings.values())`, and the `latency` channel,
   `domain/fitness_fold.py:53` `"latency": lambda facts, _grade: facts.cost_s`, so `potter/l4-pin`'s and the nested entry's
   `potter/l4` readouts read `lat=9.496` on one build and `lat=9.737` on the next of one tree (the ledger's measurement).
3. The failure path reads the wall too: `backend.py:473` `timings = dict.fromkeys(exc.spent, time.monotonic() - started)`.
4. The remote path has the same shape: `backend.py:383` `started = time.monotonic()`, `:410`
   `_clock(data, time.monotonic() - started)` for a connector with `round_trip_is_latency` (n8n alone, `connectors/n8n.py:117`;
   `connectors/__init__.py:49` allows it on `remote_http` only). The world declares none, so it never fires there.
5. An ordinary backend cell in the world reports no wall at all: `FakeBackend`'s reply says `"step_timings": {terminal: 1.0}`
   (`scripts/offline_world.py:935`), a number the world serves, read by `cost_s` unchanged (the engine does not restamp a
   `remote_http` reply without `round_trip_is_latency`). So the offline world's only wall-timed cell is the in-process one:
   the inner run. The world serves the cell its seconds in one place and the engine reads the wall in another.

## Decision 3 first: code or world
Code. The engine reads the wall directly at five sites in `backend.py` (`:383, :410, :465, :473, :481`), and the world cannot
fill what no seam reads. r29d's pattern is the exemplar (the world rebinds a module name through `vars(...)`, the engine
reading one binding): this chain gives the engine that one binding and the world its one-line fill.

## Owns
- `backend.py::_clock` (def `:91`; holders: `backend.py:410`, `:481`; 3 hits, `git grep -nw "_clock" -- promptpotter/infrastructure scripts tests docs`
  prints those three; the other `_clock` defs, `matchers.py:157`, `render/answers.py:249`, are unrelated).
- `backend.py`'s five `time.monotonic()` reads (`:383, :410, :465, :473, :481`); `time` stays imported only if another read
  remains in the file (`git grep -n "time\." -- promptpotter/infrastructure/backend.py` after the edit says).
- `scripts/offline_world.py::install_network` (`:1222`; holders: `scripts/offline_run.py:97,615,1041,1192,1524`,
  `tests/world.py:24,399`, `offline_world.py:1320`) and `FakeBackend`'s reply at `:935`.
- No name `stopwatch` or `CELL_SECONDS` exists today (`git grep -nw "stopwatch\|CELL_SECONDS" -- promptpotter scripts tests docs` prints nothing): free.

## Link 1 (the only one): one stopwatch the cell's seconds are read off
**Wrong (at base):** Symptoms 1, 3, 4: five wall reads in one file feed one number the world already serves elsewhere.
**The decision:**
- In `backend.py` add, beside `_clock`, one module def and bind every read to it:
  ```python
  def stopwatch() -> Callable[[], float]:
      """A cell's seconds so far: the one read of the wall a cell's `step_timings` and `total_time` come from."""
      started = time.monotonic()
      return lambda: time.monotonic() - started
  ```
  `_post_once` (`:383`) takes `lap = stopwatch()` and `:410` becomes `_clock(data, lap())`; `_in_process_cell` (`:465`) takes
  `lap = stopwatch()` and `:473` reads `dict.fromkeys(exc.spent, lap())`, `:481` `_clock(data, lap())`. After the edit
  `time.monotonic` is read in `backend.py` inside `stopwatch` only (probe below); `_clock`'s signature is unchanged.
  **The seam is a cell's DURATION, never a shared clock.** `stopwatch()` returns that one cell's own `lap`; the world's
  `lap` takes no reading of any clock, so a cell's seconds cannot depend on which cells interleave on the loop (an L4
  outer's inner runs and its sibling cells run concurrently on one loop; a counter read at start and end would make a
  cell's duration a function of the scheduling, and the flake would move, not go). Exact shape, the five sites after:
  ```python
  # :383 _post_once, inside `with admitted(...)`, where `started = time.monotonic()` stood
  lap = stopwatch()
  # :410
  _clock(data, lap())
  # :465 _in_process_cell, where `started = time.monotonic()` stood
  lap = stopwatch()
  # :473
  timings = dict.fromkeys(exc.spent, lap())
  # :481
  _clock(data, lap())
  ```
- In `scripts/offline_world.py`, a module constant `CELL_SECONDS = 1.0` beside `FakeBackend`; `FakeBackend`'s reply `:935`
  reads `"step_timings": {terminal: CELL_SECONDS}`; `install_network` binds the engine's stopwatch to the world's:
  ```python
  from promptpotter.infrastructure import backend as engine_backend   # next to `heartbeat` (:49)
  # inside install_network, beside `wire = vars(send_pacing)` and `beats = vars(heartbeat)`:
  cells = vars(engine_backend)
  real = (..., cells["stopwatch"])                                     # appended to r29d's `real` tuple (:1281)
  # A world cell's seconds are what the world serves, read off no clock: no load, no interleaving moves one.
  cells["stopwatch"] = lambda: (lambda: CELL_SECONDS)
  # restore():  ..., cells["stopwatch"] = real                          # beside beats["sleep_measuring_suspend"]
  ```
  The alias `engine_backend` is mandatory, not "if it collides": `backend` is a parameter of `Router.__init__`
  (`offline_world.py:1079`) and an attribute (`self.backend`); `git grep -nw "engine_backend" -- scripts` prints nothing
  (free). One value for every world cell, the inner run's included: the seconds the world serves, never the machine's,
  never a zero.
- What an L4 outer cell's `cost_s` is, traced: `_clock` (`backend.py:91-93`) REPLACES `step_timings` with the one entry
  `{terminal_node: spent_s}` (the inner run's own steps are discarded there), and `MeasuredCell.cost_s` (`domain/scoring.py:281-284`)
  sums that one entry. So at base an outer cell's `cost_s` is the inner run's WALL, and after the edit it is exactly
  `CELL_SECONDS`, a constant of the world that no inner step, no schedule and no load can move (so two builds file equal
  `cost_s`, `total_time`, and every file that carries them). The ledger's phrase "its inner run's step seconds" is loose; do not
  copy it into the docs. A replay is unchanged (`replayed()` zeroes `total_time`, `cost_s` keeps the first run's).
- The readers of that number, all closed by the same stamp, none edited: `domain/fitness_fold.py:53` (`latency`),
  `domain/dashboard_fold.py:71-84` (`cost_s`), `application/views/measurement_log.py:113,149` (`seconds=`, a key
  `_UNSHARED_KEYS` at `offline_run.py:2176-2192` does NOT strip, so a file carrying it is where a base pair can differ),
  `application/scoring/sample_measurement.py:264` (`CellPrice.seconds`, the archive's mean `cost_s`).
- Wall reads that stay, and why (each is not a cell's seconds): `unworked_s` (`sample_measurement.py:433`, the suspend a
  parked beat already gives back as 0 at r29d); an LLM call's `duration_s` (`infrastructure/llm/reuse_cache.py:104-113`,
  `spend_book.py:710`, `bench/llm_call.py:105`, `scoring/judges/call.py:26`: a call's seconds, key stripped by
  `_UNSHARED_KEYS`, not read by `cost_s`); `scoring/walk.py:363` `launched_at` (a flight's `since`, a launch clock, not filed in a
  derived file); `views/readout.py:477` and `heartbeat.py:61` (prose clocks, stripped; the beat is r29d's); `connectors/harbor.py:1181`
  (a real connector, never in the world). A reader finding any of these in a derived file the proof moves is reported, not fixed here.
- Edit only `install_network` and `FakeBackend`'s reply in that file, one import line, one constant; h29 (holdout) shares
  `offline_world.py`: stay inside those defs, touch no `Router`, `ByCallIdentity`, `Heal` or knob.
- Production: `stopwatch()` is the wall as before; no caller steers it, no parameter, no flag, no field. Every cell's
  timings in production are byte-for-byte what they were.
**Holders:** `backend.py` (`_post_once`, `_in_process_cell`); the world's `install_network`; tests that stand `install_network`
(`tests/world.py:399`) get the same binding; no test reads a cell's wall seconds as a value (`git grep -n "total_time\|step_timings" -- tests` read first, report any
that asserts a measured duration; one that does is the world's number now, never a reason to keep the wall).
**Probes (before → after):** `git grep -c "time.monotonic" -- promptpotter/infrastructure/backend.py` 5 → 2 (the `stopwatch` def's two);
`git grep -nw "_clock(" -- promptpotter/infrastructure/backend.py` 3 → 3; `git grep -nw "stopwatch" -- promptpotter scripts` 0 → 5 (def, the two `lap = stopwatch()` uses, the world's `cells["stopwatch"]` bind and its restore).
**Parity:** one infrastructure def under every entry: CLI, `/potter-run`, `embedded_run.py`, the API and the webapp all open a
client at `application/initialization/wiring.py:151` and send through `BackendClient`; none edited, none read the wall elsewhere for a cell.
**Keys:** none moves. `WORLD` unbumped (no leg's decisions or requests move, § Proof); landing key unmoved; no step.
**Docs, same commit:** `docs/developer/offline-run.md`'s **The clock** bullet gains: "and every cell, an inner run's too, takes the one
`CELL_SECONDS` the world serves, so a leg's `lat=` is the world's, never the machine's"; `connectors/CLAUDE.md:13` gains "(`backend.py::stopwatch`, the one wall read)".
**CHANGELOG:** none; nothing a user reads moves.
**Ledger:** strike **An L4 cell's latency is the wall's** (R29 3 rows to 2; the table row's count), in this commit.

## Proof
1. The row's re-test, run and printed. A build is a leg-store entry keyed by content, so a second build on one tree is a cache
   HIT unless the store is cleared between them. Commands (bash, repo venv), once at BASE (before your edit, on a clean checkout of it)
   and once at your tip:
   ```
   store="$(cd scripts && python -c 'import processes; print(processes.clone_cache() / processes.LEG_STORE)')"
   rm -rf "$store"; python scripts/offline_run.py --optimizer potter --straight --l4=pin       # build A, idle
   cp -r "$store" "$HOME/legs-A"
   for i in $(seq 24); do python -c 'while True: pass' & echo $! >> "$HOME/busy.pids"; done     # 24 busy loops, 6 per core
   rm -rf "$store"; python scripts/offline_run.py --optimizer potter --straight --l4=pin       # build B, beside the load
   xargs kill < "$HOME/busy.pids"; rm "$HOME/busy.pids"                                          # stop only the loops you started
   find "$HOME/legs-A" "$store" -path '*l4*' -name derived.json -exec sha256sum {} +            # the pair; also diff the two `readout.log` `lat=` values
   ```
   (find the nested entry's `derived.json` path from the `find` output; name it in the report). Equal digests at the tip are
   the proof. At base the pair is expected to differ, but `derived.json` already strips `cost_s`, `latency` and `lat=` (`offline_run.py:2176-2203`),
   so a base pair that is EQUAL is possible: then report it, and the discriminating check is the raw files: at base the two builds' `readout.log`
   `lat=` values and the `seconds` fields differ, at the tip they are byte-equal (`diff` the two builds' `readout.log` and report each
   `lat=` value). A tip pair unequal in either reading stops the link. Report both pairs, with the command lines.
2. `python scripts/gate.py --py --web --against <BASE>` (`--against` takes a revision, your base): every leg's decisions and requests UNMOVED,
   `WORLD` and the landing key unmoved. **Expected to move once, and named:** the derived files of the two L4 legs only
   (`potter/l4-pin`, and `potter/l4` under the nested entry), whose `lat=` value becomes the world's; every other leg's derived file UNMOVED.
   Any other leg's derived file moving, or any decision or request moving, stops the link on the base: say which.
3. A second `--against <the tip you built>` of the same tree reads those two legs' derived files UNMOVED (the order-free proof).
4. No test function is added or changed; the legs are the proof (`tests/CLAUDE.md`). The holdout is not touched: no `Leg` row, knob or journey invariant.

## Not in this chain
- **R30's `equals-main` leaves derived files out unless `--derived`** edit (`scripts/gate.py`, `gatehouse/selection.py`, `gatehouse/offline_legs.py::equals_main`,
  `offline-run.md` § Proving parity): the judge's; the lander applies it after this lands, on the re-test the row names.
- The comparator's maskings this chain makes unneeded (`offline_run.py::_UNSHARED_KEYS`'s `cost_s` and `latency`,
  `_PROSE_CLOCK`'s `lat=`): the judge's; the lander removes them after this lands. Your report says, from your tip
  pair, whether each of the three now reads equal unmasked, so the lander knows they can go.
- A world cell served as unknown rather than `CELL_SECONDS`: `FakeBackend` already serves `1.0` and a latency-weighted fitness needs a number; one value for every cell is the same
  honesty the served cell has today.
- n8n's `round_trip_is_latency` (`connectors/n8n.py:117`): production behaviour, unchanged, now through `stopwatch`.
- r15b (`pass_kinds.py`, `search_point_scorer.py`, `measure.py`, `node_context.py`, `optimizer_contract.py`, `origin.py`, members) and r31d (`bench/line.py`,
  `hierarchy_subtree.py`, `landing.py`, `embedded_run.py`, `cli/main.py`, `reaper.py`, `health.py`): no file shared.

## Shared with running chains
h29 (holdout: `offline_run.py`, `offline_world.py`, `served_leg.py`, `tests/edges/`) shares `scripts/offline_world.py` alone: this chain edits `install_network`,
`FakeBackend`'s reply at `:935`, one import and one constant; filled by the orchestrator (landing order and any conflict).

## Report
First line, a checklist answered yes/no each: [1] two-build pair at base and tip, with the load loop, run; [2] `--against <BASE>` green with only the two L4 legs' derived files moved;
[3] second `--against <tip>` UNMOVED; [4] probes counted; [5] production read unchanged (`stopwatch`'s two `time.monotonic()` are the only reads left in `backend.py`). Any "no": why. Then, each with its command: the base pair and the tip pair of `l4/derived.json` digests for proof 1; the `--against <BASE>`
verdict line per leg (the two L4 legs named as the only derived moves); the probe counts before and after; the ledger hunks struck; and the line "R30's `equals-main`
`--derived` bullet is the lander's to apply now". Lines as +added / -deleted.
