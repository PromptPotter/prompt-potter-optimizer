# r16b2: a scoring cell's wait for room is its phase's, so room that opens goes to the cell its walk reads next

## House rules
**Model: Opus.** **BASE: `<BASE>`** = the sha `git rev-parse origin/land/r16b-held` prints after a fresh fetch: the
held r16b landing, which is release/next (holding r10b and r24e) plus r16b's code (links 1-3) and h16c link 1's
two legs, restacked, r16b's empty Step re-chained after landing key `2cabee657cab06b5`. It carries no
`CHANGELOG.md` and no ledger line. **`<REL>`** = `git merge-base <BASE> origin/release/next`: every base reading
below is taken at it. Every `file:line` below was read at the landing as first staged (`dd1ec897f`, on no remote,
so not fetchable): recount each at `<BASE>`. `briefs/common.md` binds you; where this brief differs, this brief
wins. **It differs:**
1. **No new test, no step, no judge hunk.** The proof is probes, throwaway scripts printed in the report (never
   committed), `gate.py --changed`, `--digests`, the full gate, and the two-sided leg reading of § The proof.
2. **No key moves.** The landing key, the served-contract key and every digest at your tip equal `<BASE>`'s.
3. **BASE FIRST differs.** `<BASE>` is not an ancestor of release/next (it is the landing being held). The checks
   are `git cat-file -e <BASE>` and `git merge-base --is-ancestor <REL> origin/release/next`.
4. **`gate.py --against` is not your proof**: it is red here until chain r30i lands (§ The proof, "Why not
   `--against`"). common.md's `/tmp/hb` recipe is replaced by that section.
5. **One link.** r16b's stopped link 4 (the replayed outer cell, D3) is another chain's: touch nothing of it.
6. The co-author line names the model you run as.

**NOT LANDED (by content):** `git grep -c "await room(" origin/release/next -- promptpotter/infrastructure/backend.py`
prints nothing (r16b is still held). If it prints 2, r16b landed without this chain: stop and say so.
**WAITS-ON (content checks on a fresh fetch). Base absent, or any check false: stop, report NOT RUN. Never build
the base yourself.**
- `git rev-parse --verify origin/land/r16b-held` names a commit;
- `git grep -c "await room(" origin/land/r16b-held -- promptpotter/infrastructure/backend.py` prints 2;
- `git grep -c "CAPPED_ROOM" origin/land/r16b-held -- scripts/offline_run.py` prints 6;
- `git diff --stat <REL> <BASE> -- promptpotter/application/maintenance/steps.py
  promptpotter/infrastructure/landing_key.json` names both files (r16b's Step, re-chained);
- `git diff --stat <REL> <BASE> -- CHANGELOG.md docs/specs/roadmap.md docs/specs/code-debt-cleanup.md` prints
  nothing.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r16b2 <BASE>`; if `origin/wip/r16b2` exists, continue
from it (read `git log` and `git show` on it first). ENV as `common.md`. Push only `wip/r16b2`, `arc/r16b2`,
`out/r16b2-report`. Commit as soon as the first edit compiles, push `wip/r16b2` after every commit, a `wip:` commit
at least every ~20 minutes. No xdist, no WSL gate, no paid call. **Before any edit: § The proof, step 0.**

**RUNS BESIDE** other chains; it shares no file. **LANDER FILES:** `CHANGELOG.md`, `docs/specs/roadmap.md`,
`docs/specs/code-debt-cleanup.md`: never edit them; the report carries each line, verbatim.
`scripts/complexity_ledger.py::BASELINE` and generated files as `common.md`. The lander folds your one commit into
the held landing, so r16b lands once.

## ROOT IT CLOSES

**R16 · One book; a hold is what the node's declared caps can spend; a door reads money once**
(`docs/specs/code-debt-cleanup.md` § R16). This chain's part, in one sentence: **r16b link 1 put the wait for room
at the cell's own door, where waiters are admitted in wake order, while the one orderer of a phase's cells is the
phase (`scoring/turns.py::_ScoringPhase`: the turn's walk first); so the wait for a cell's room belongs to its
phase, and the door hands a held-out cell back unsent.**

Why this layer. Three facts, each read in the code:
- The phase already owns the order: `launch` fills the turn's walk first (`turns.py:549-558`), `sent` is read in
  the order decisions sent it (`:392-406`), and `affordable()` (`:273-277`) is its plan of the book's room.
- The phase already owns a wait on the book: link 1 added one in its stall branch (`turns.py:589-610`,
  `read_moved`). Beside it link 1 added `spend_book.py::room` (`:701`), awaited per cell in `backend.py:361` and
  `:385`. Two waits for one room, with two orders: that is the wrong shape.
- A cell parked in the door's wait is still in its walk's `running`, so `_ScoringPhase.out()` (`:297-300`) counts
  it and `affordable()` stays at 0 for the turn's own next row, though the parked cell holds nothing in the book.
  When room opens, only the parked cells can take it.
- `HeldOut` rises only from `SpendBook.hold` for an asker holding nothing on the book's own level
  (`spend_book.py::_reading`), so at a cell's hold (`backend.py:402`, `:486`, `:488`), before anything of that send
  is billed, and never from inside an in-process cell's `run()`. A hand-back leaves no hold, ticket, slot or claim
  open (`CellEnvelope.__aexit__`, `walk.py::_acquire`'s `finally`).

**Not the fix (each is a patch over the wrong owner; none is offered):** a priority or a callable passed into
`room()` so the phase steers the door's order; dropping parked cells from `out()`; sending no look-ahead near a
cap; cancelling look-ahead cells when a cap moves; a FIFO in the book (the turn's next row is not even launched,
so no queue holds it).
**The look-ahead itself is right.** It sends ahead on the plan `affordable()` allows; what is wrong is only what
happens to a sent-ahead cell the book cannot take yet. A node send outside a cell's task (`openai_compat.py:375`,
an optimizer's call) has no orderer above it: its wait at its door stays as link 1 built it.

Rows, each in or out:
- **R16β D1** as the held landing words it ("a send held out only by others' holds waits on its book's own
  level"): **IN, corrected by this link.** The lander rewords it from your report: a node's send waits at its
  door; a scoring cell is handed back and its phase waits.
- **A judge's send parks its cell in `running`** (`sample_measurement.py::measure_sample` awaits
  `materialize_sample_values` inside the cell's task after the cell's hold closed; a judge send held out then
  waits at `openai_compat.py:375` while `out()` counts its cell, so `affordable()` falls for the turn's next row,
  the same shape as § Symptoms 4): **OUT, a row to file** under R16 (text in § Report). No leg has a judge near
  a cap.
- **A wait's close is guessed by kind** (`domain/cycle_state.py:579-585`): **OUT, to chain `r24f-2` link 2**,
  which rewrites the closing rules in one def. Not a ledger row: the report hands it to the lander for that brief.
- **A run stopped inside a walk rests with `active` naming a node** (`potter/capped`'s `dashboard.json` reads
  `active: {"node": "l1_score"}` at rest, before r16b as after): **OUT, a row to file** under R24. On
  `levi/capped` the held landing shows it only because its walk was cut short; this link restores `active: null`.
- **A job worker runs the venv's tree, not its spawner's** (`application/jobs/spawning.py:25`): **OUT**, the
  defect behind `--against`; r30i's. Report it under Symptoms only.

**The file set (every file this chain may edit; any other is a cut):**
`promptpotter/infrastructure/backend.py`, `promptpotter/application/scoring/sample_measurement.py`,
`promptpotter/application/scoring/walk.py`, `promptpotter/application/scoring/turns.py`,
`promptpotter/infrastructure/llm/spend_book.py`, `promptpotter/domain/cycle_state.py` (the comment at `:536-538`
alone), `promptpotter/infrastructure/llm/CLAUDE.md` (line 6), `docs/developer/offline-run.md` (only if a sentence
of it goes stale). Beside them `BASELINE` and regenerated files. Read, never edited:
`promptpotter/infrastructure/llm/openai_compat.py`, `scripts/offline_run.py`, `tests/journeys/test_spend.py`,
`tests/edges/test_send_hold.py` (re-point an import only if a name you move forces it, named in the commit body).

## Symptoms (the held landing's gate against the release/next of its day, `818388667`, 12-16)

1. `potter/capped`: MOVED `decisions.ledger.standings`. Round 2, base → held landing: `sample_scored` 6 → 4,
   `sample_started` 10 → 8, `flight` 7 → 4, `race_standing` 1 → 0, `send_waiting` 0 → 4. Billed equal ($0.219 of a
   $0.221 share). C2.1 is scored on 4 cells (fitness 25%) where base scored 6 (50%).
2. `levi/capped`: MOVED `decisions.ledger.arms`, `.decisions`, `.phases`. Round 2: `sample_scored` 16 → 4,
   `sample_started` 27 → 15, `phase` 6 → 3, `arm` 14 → 12, `decision` 1 → 0, `send_waiting` 0 → 11. Billed equal
   ($0.293). No round-2 decision is filed; the dashboard rests on `active.node: "score"` (base `active: null`).
3. Both legs' banks hold as many cells as base's: the two C2.1 cells the walk never scored are replaced by two
   cells banked under another candidate's configuration, sent ahead and read by no turn.
4. The sequence on `potter/capped`, read off its ledger: the press sends C2.1's 4 cells and the next candidate's
   4 ahead; the ahead cells queue for a backpressure ticket; the cap falls with 2 of C2.1's out (their two
   $0.0193 holds fill the $0.008 of room); the ahead cells reach the door and wait (`send_waiting` ×4, each
   waiting on those 2 holds); `flight` reads `out 4, affordable 0`, so C2.1's 5th row is never sent; C2.1's
   holds settle; two waiters take the room and bill it; the share is spent; the stop reads "counted $0.219
   billed".
5. Before r16b the same ahead cells were REFUSED at the door at that moment (the stop detail: "$0.191 billed …,
   $0.0386 in calls still out"), held nothing and left `out()`, so `affordable` read 1 and C2.1 took its 5th
   and 6th rows one at a time. That order was right by accident; its stop text was the stale refusal.
6. `backend.py:361`, `:385`: `await room(CELL, …)` before the ticket; `:375`, `:443`: `HeldOut` loops back to it.
   `sample_measurement.py:457-461`: only `SendRefusedError` passes the cell's catch-all, so a `HeldOut` let
   through `backend.py` would become an errored ROW.
7. `turns.py:589-610`: the phase's own wait on the book, a second spelling of `room`'s poll, filing no
   `SendWaiting`: a wait the system enters and no record reports.
8. `sample_started` means launched, not sent: a row handed back unsent, and a held launch line `Walk.end` →
   `release()` files for a cell never sent, both read "started". Tallies equal the pre-r16b ones (a refused cell
   was "started" too), so it is no move. Report it; do not fix it.
9. The held landing's CHANGELOG line ("A run near its spend cap no longer stops early …") is false on legs 1
   and 2: at an equal bill the run measured less and decided less. r16b's report read "Decisions unmoved
   everywhere" off no measurement (its `--against` was red).

## What the planner trialled (desk, scratch worktree of `dd1ec897f`, nothing committed)

The trial diff, +13/−12 in three files:
- `backend.py`: both `await room(CELL, …)` deleted; the three `except HeldOut` arms let it pass.
- `sample_measurement.py:457`: `HeldOut` passes beside `SendRefusedError`.
- `walk.py::Walk.collect`: a done cell whose exception is `HeldOut` leaves `running` and enters nothing, so
  `unsent` offers its row again; `Walk.launch` files or holds a row's start only on its first launch
  (`launched_at` already keys it) and keeps the first launch time.
- `turns.py` and `spend_book.py`: NOT edited in the trial.

What it printed, each leg against `818388667`'s stored leg by the script of § The proof:
- `levi/capped`: trace `[]`, derived `[]`. The ledger tally equals base line for line; `active: None`.
- every other levi leg (`warm`, `pressed`, `pressed-resumed`, `resumed`, `skipped`, `skipped-resumed`,
  `every-adoption`, `unhealed`): trace `[]`, derived `[]`.
- `potter/capped`: trace `[]`; derived `['readout.log', 'served.json']`; tally: `flight` round 2 7 → 6, nothing
  else. Terminal detail base → trial: "backend_cell was not sent: the $0.221 cycle's share … ($0.191 billed …,
  $0.0220 set aside for the bench, $0.0386 in calls still out)" → "the cycle's $0.221 share counted $0.219
  billed + priced at our rate". This is r16b's own intended move, the only one.
- potter's straight run and its 32 other legs with a base (`capped-unmeasured`, `pressed`, `arrived`, the L4
  legs, the forks, …): trace `[]`, derived `[]`. With levi's 9: 42 lines unmoved.
- `potter/capped-room` and `capped-room-apart` (no base holds them): both stop `spend_budget` on "the cycle's
  $0.250 share counted $0.249 billed", equal counts (121 `sample_scored`, 104 `race_standing`, 3 `decision`).
- The judge on the trial's legs (its two capped facts called over the trial's stored potter entry by a
  throwaway, unedited): both green. `capped-room` as the judge words it: "a cap lowered to $0.2496 as 3 sends
  out held $0.0579 over $0.0389 of room, spend_budget inside round 2 as its search counted $0.2507 …, +0.0011
  on the cap", `capped-room-apart` the same. Past the cap by one admitted send's bill: the door's stated rule.
- `send_waiting` is filed on none of the four capped legs in the trial: no node's send is held out on them, and
  no phase reached its stall branch.
- **The worktree defect, reproduced and cured.** Built from a worktree with the venv installed from another
  tree, `potter/gate-lost` and `potter/banked-arms` FAILED: "the data root was written under landing key
  2cabee657cab06b5, which no step leaves" (the venv's tree's key: `jobs/spawning.py:25` starts a worker with
  `python -m`, which imports the venv's tree). Re-run with `PYTHONPATH=<the worktree, absolute>`: exit 0,
  every leg built. This is r16b's report item 9. Proven on the desk only: step 0 proves it where you run.
- **Not trialled:** decisions 4-7 below; the full gate; `--digests`; capo, capo-pobb, gepa (`gepa/capped`
  among them) and the controlled entry; anything at `<BASE>` (the trial stood on `818388667`).

## Link A [no key]. The door hands a held-out cell back; its phase sends it in its own order

**The decisions.**
1. `backend.py`: no cell waits at its door for its FIRST send. `_in_process_until_admitted` loses its
   `await room(CELL, …)`, its `told` and its `except HeldOut` arm: `HeldOut` leaves it as raised, the ticket and
   the machine slot given back by their own context managers. A throttled in-process cell that is held out on
   its re-run is handed back too: it carries nothing across.
2. **A held-out RESEND waits at its door, as a node send does** (decided from the code). `_post_until_answered`
   keeps one `CellSends` per cell (`backend.py:382`): its resend budget and its outage clock (`down_since`). A
   hand-back ends the cell's task, so they could ride it only as a backend object kept on the walk per row, an
   infrastructure state the application would hold; and restarting them would let a flapping backend resend
   without bound. So: the first `_post_once` of a cell is not preceded by `room` and its `HeldOut` leaves
   `_post_until_answered` as raised; every later one (after a `_Resend`) is preceded by `await room(CELL, …)` as
   today and loops on `HeldOut`. Such a cell is mid-flight, rightly in `out()`: it has begun. One site, one
   comment saying why.
3. `sample_measurement.py::measure_sample`: `HeldOut` is no fault of the cell, so it is never a row: it passes
   as the refusal does.
4. `walk.py`: `collect` hands a held-out cell back (out of `running`, into nothing). A row is started once: its
   `SampleStartedRecord`, or its held launch event, is filed at its first launch only, and `launched_at` keeps
   that first time (it is the `since` a flight serves). The predicate "this call was held out" is ONE def, read
   as `walk.py::_returned_row` reads a call (done, not cancelled, then its exception).
5. `turns.py`, a held-out catch-up: it is relaunched on ITS OWN walk (`Walk.collect` hands the cell back,
   `walk.launch(0, …)` sends it again, the `_CatchUp`'s call replaced), never through `discard` and a second
   `_catch_up`: a new walk files a second `sample_started`. The phase reads the predicate in `collect()`, before
   `turn_state` reads `settled` (`:473-484`: a done call reads settled, and `commit()` would raise `HeldOut` in
   the turn); until it is sent again the catch-up counts as unstarted there. `came` (`:577`) appends no
   held-out call to `returned`, or `arrive()` seats a walk on a cell that never returned.
6. **One poll, two callers.** The shared def is the poll alone, in `spend_book.py`: until the reading of
   (bound, label, paid_by) differs from `waits_on`, returning on admit, refusal or a moved hold set, raising
   nothing (today's `read_moved`, moved). `room` (a send) wraps it: it files, raises its pause, and lets its
   next `reading` raise the refusal. The phase's stall branch calls the same poll and files ONE `SendWaiting`
   per stall, keyed on the `waits_on` it last filed for, so a wait re-entered by a press poll or `freed` files
   nothing new. The phase keeps both of today's behaviours: a pause ends as its own graceful stop at its next
   step, and a refusal returns to the step loop whose stop read names it. `room`'s, `hold`'s and `HeldOut`'s
   docstrings say who waits where.
7. **A handed-back row and the plan. Census first, build only if a case is reachable.** The plan
   (`affordable`: `fits` less this phase's own calls out) may read room where the door holds out; the phase
   would then re-launch the row in a tight loop, and the stall branch (`turns.py:593-600`) would raise "scoring
   phase stalled" on `affordable() != 0`. Name each case where `affordable() >= 1` and the door holds out. Two
   candidates, both unverified: a prior's catch-up dearer than `phase.cell` (`turns.py:149`, `_dearest` over
   the walks only); a second bounded phase on one book (`run_walks` has one caller,
   `search_point_scorer.py:73`; `bench/node_context.py:489` gathers). An unbounded phase is never held out.
   - None reachable: build nothing, and say so with the census in the report.
   - One reachable: name it in the commit body, then: after a hand-back the stall branch asks the door alone
     (the `self.affordable() != 0` clause goes for a phase holding a handed-back row; the `RuntimeError` stays
     where `reading` answers `()`), and a phase that had a cell handed back sends that row again only after the
     poll returns or one of its own calls lands.
8. Words: `cycle_state.py:536-538`'s comment and `infrastructure/llm/CLAUDE.md` line 6 say where each wait lives.
   `SendWaiting`, `WaitedOn`, `CycleState.waiting` and r16b's Step keep their shape (no key moves).
**Shrink.** The trial is +13/−12 before decisions 2 and 5-7. Hunt the rest: `room`'s `whole` branch if no caller
passes it, the in-process `told`.
**Owns:** `spend_book.py::room` and the poll (callers after the link: `openai_compat.py:375`, the resend in
`backend.py::_post_until_answered`, `turns.py::wait` for the poll); `HeldOut` (raised `spend_book.py:484`; read at
`openai_compat.py:423`, the resend's arm and the one predicate; passed at `sample_measurement.py`);
`Walk.collect`, `Walk.launch`; `_ScoringPhase.wait`, `.collect`, `.came`, `_catch_up`.
**Every cell is a walk's** (census at `dd1ec897f`: `git grep -n "measure_sample(\|run_query(\|_acquire(" --
promptpotter` prints one caller each: `walk.py:236`, `sample_measurement.py:499`, `walk.py:360`), so no caller
receives a `HeldOut` with no phase to hand it back to. Recount; a second caller is stop-if 6.
**Probes (base → link):**
- `git grep -c "await room(" -- promptpotter/infrastructure/backend.py` 2 → 1 (the resend's);
- `git grep -c "except HeldOut" -- promptpotter/infrastructure/backend.py` 2 → 1;
- `git grep -c "read_moved" -- promptpotter` 2 → nothing, the poll being one def in `spend_book.py` with its two
  callers named in the report; or 2 → 2 with the reason decision 6 could not be built (then a row under R16);
- `git grep -n "await room(" -- promptpotter` prints `openai_compat.py` and `backend.py`, once each.
**Proof (the two-sided reading of § The proof; this link is the tip):**
1. `potter/capped`: trace `[]`; the terminal `spend_budget` on "counted … billed", naming no call still out.
2. `levi/capped`: trace `[]`, derived `[]`; `active: null` at rest.
3. `potter/capped-room` and `capped-room-apart`: `tests/journeys/test_spend.py` green in the full gate
   (`test_a_send_held_out_by_holds_out_waits_for_them_and_never_stops_the_run`), both stopping on one count.
4. Every other leg: trace `[]` and derived `[]`.
5. Throwaway, printed: on the four capped legs, per leg, how many (walk, row) were launched twice and the most
   launches any one had, counted by a temporary counter in `Walk.launch`. **Run this counter build first, before
   § The proof step 1, and revert it: it files store entries of its own.** No row launched twice on
   `capped-room`: say so, and reword the CHANGELOG line to what that leg does show.
6. Throwaway, printed: `sample_started` per (individual, walk, draw, position) across the four capped legs'
   ledgers is 1 everywhere, catch-ups included.
7. `python scripts/gate.py --changed` green; `--digests` equal to `<BASE>` on every line.
**Stop-if:**
1. A leg other than `potter/capped` moves in trace or derived, or `potter/capped` moves in trace: a defect.
   One more build, then stop with the first moved entry printed.
2. `potter/capped`'s derived files move beyond `readout.log` and `served.json`: name the file and its first
   moved entry (`gatehouse/offline_legs.py::moved_entries` prints it); the stop's words are the intended move,
   anything else is stop-if 1.
3. Proof 5 prints a loop (one row launched more than a handful of times), or proof 6 prints a 2.
4. `python scripts/build_specs.py` or `--digests` moves a key.
5. A journey other than those green at `<BASE>` turns, either way: report, never edit it.
6. A cell is sent outside a walk (the census finds a second caller).
7. A hand-back files a second row for its cell, anywhere.
**In the report, not a stop:** which of decision 7's cases you found; that a held-out resend waits at its door.
**Keys:** L, T, P, B unmoved. Legs: `potter/capped` derived (the stop's words), nothing else.

## The proof (step 0 before any edit; steps 1-6 once, at the tip)

**Why not `--against`.** `gate.py --against <rev>` builds `<rev>`'s legs from a scratch worktree with the clone's
interpreter. A leg that starts a job worker (`jobs/spawning.py:25`, `python -m`) then runs the venv's installed
tree, yours, inside the base's leg: your tree lands the leg's data root at its own landing key and the base's
code refuses it ("which no step leaves"; r16b's report item 9). It is red wherever the two trees' landing keys
differ, as here, until r30i lands. Do not edit the gate. Read the base yourself.

**The leg store keeps the 3 newest entries per kind and owner** (`scripts/leg_store.py::STORE_KEPT`). `<REL>`,
`<BASE>` and your tip are three; any other tree that builds legs (proof 5's counter build, a mid-link build)
evicts one. So each reading builds its two sides right before it reads them.

**The base build** (used by steps 0 and 2): `git worktree add --detach /tmp/r16b2-rel <REL>` once, then in it
`PYTHONPATH=/tmp/r16b2-rel python scripts/offline_run.py > /tmp/r16b2-rel.out 2>&1`. An absolute `PYTHONPATH` makes
every child, a job worker included, import that tree. It must exit 0 with no `FAILED (exit` line; its
`leg <name> <home>` lines name each workspace's stored home.

0. **Before any edit: the route reads a base here, or stop.** Run `python scripts/gate.py --py --web` at
   `<BASE>` (its `equals-main` does not run; a journey red at `<BASE>` is reported, not fixed), then the base
   build, then `python scripts/offline_run.py > /tmp/r16b2-base.out` in your tree (it builds nothing), then the
   comparator `python /tmp/legcmp.py /tmp/r16b2-rel.out /tmp/r16b2-base.out`. It MUST print § Symptoms 1 and 2:
   `potter/capped` and `levi/capped` with a moved trace (`decisions.ledger…`) and tallies showing fewer
   `sample_scored` and `send_waiting` lines at `<BASE>`. Not printed, or the base build fails with "which no
   step leaves" (print the failing leg's `run.log` tail): stop, NOT RUN, the route does not read a base here.
   Paste the two legs' blocks in the report: they are this chain's red.
1. **Your tip's legs:** `python scripts/gate.py --py --web` (no `--against`), green. Then
   `python scripts/offline_run.py > /tmp/r16b2-tip.out`, which builds nothing.
2. **The base's legs again**, right after step 1: re-run the base build (a hit where its entries stand, a
   rebuild where yours evicted them), then step 1's second command again, so both `.out` files name homes that
   stand.
3. **The two-sided reading**, this throwaway (printed in the report, never committed), run from your tree as
   `python /tmp/legcmp.py /tmp/r16b2-rel.out /tmp/r16b2-tip.out`:

```python
"""Per leg both builds hold: the trace fields and derived files that moved, as equals-main reads them."""
import json, sys
from collections import Counter
from pathlib import Path

sys.path[:0] = ["scripts", "."]
from gatehouse.offline_legs import _traces, derived_moved, stored, trace_moved

base, tip = (stored(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3])
assert base and tip, "a build printed no `leg` line"
same = sorted(n for n in tip if base.get(n) == tip[n])
assert not same, f"base and tip name one home for {same}: nothing is compared"


def tally(leg: Path) -> tuple[Counter, object, object]:
    counts, last = Counter(), None
    for events in leg.glob("data/projects/*/campaigns/*/cycles/*/.runtime/cycle_events.jsonl"):
        for line in events.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            r = r.get("record", r)
            counts[f"{r.get('record_type')} r={r.get('round')}"] += 1
            if r.get("record_type") == "run_phase":
                last = (r["state"].get("stop_reason"), r["state"].get("detail"))
    active = [json.loads(d.read_text(encoding="utf-8")).get("active") for d in leg.glob("data/projects/*/campaigns/*/cycles/*/dashboard.json")]
    return counts, last, active


traces = compared = unbased = 0
for name, home in sorted(tip.items()):
    for trace in _traces(home / name):
        traces += 1
        at = trace.parent.relative_to(home).as_posix()
        then = base.get(name, Path("-")) / at
        if not (then / "trace.json").is_file():
            unbased += 1
            print(f"{at}: no base")
            continue
        compared += 1
        now_t, then_t = (json.loads((p / "trace.json").read_text(encoding="utf-8")) for p in (trace.parent, then))
        now_d, then_d = (json.loads((p / "derived.json").read_text(encoding="utf-8")) for p in (trace.parent, then))
        moved, files = trace_moved(now_t, then_t), derived_moved(now_d, then_d)
        print(f"{at}: trace {moved}; derived {files}")
        (a, la, aa), (b, lb, ab) = tally(then), tally(trace.parent)
        waits = sum(n for k, n in b.items() if k.startswith("send_waiting"))
        if moved or files or waits or at.endswith("/capped"):
            print(f"  base: {la} active={aa}\n  tip:  {lb} active={ab}  send_waiting={waits}")
            print("\n".join(f"  {a[k]:5d} {b[k]:5d}  {k}" for k in sorted(a.keys() | b.keys()) if a[k] != b[k]))
print(f"{len(tip)} leg lines, {traces} traces: {compared} compared, {unbased} no base")
assert compared + unbased == traces
```

   It imports the judge's own comparators and edits nothing (the planner ran an earlier form of it on the desk's
   stored legs: 42 lines unmoved, `potter/capped` as § trialled).
4. **Green means:**
   - the last line counts every trace of the tip, with exactly 2 `no base` (the two `capped-room` legs; `<REL>`
     holds no such leg). `no base` on any other leg, or an assertion, is NOT RUN, never green: rebuild, re-read;
   - every line `trace []; derived []`, except `potter/capped` (`trace []`, derived `readout.log`,
     `served.json`);
   - the tally under a leg prints only the record counts that differ: on `potter/capped` `flight r=2` alone, on
     `levi/capped` nothing. With `trace []` that IS link A's proofs 1 and 2: the same cells scored, the same
     decisions filed, the same bill. A `sample_scored`, `race_standing` or `decision` line there is a failed
     proof. Where the base's stop detail is a refusal's, read its bill off that leg's `readout.log` and say
     which line;
   - a `send_waiting` count above 0 on any leg means it reached the stall branch or a node send waited: not a
     failure, report the leg and its count.
   The numbers in § Symptoms are `818388667`'s; yours are `<REL>`'s.
5. `python scripts/offline_run.py --digests` in both trees: equal on every line. `git diff --stat <BASE> HEAD --
   promptpotter tests webapp scripts docs` names only the file set.
6. Also run `python scripts/gate.py --py --web --against <REL>` once and paste its `equals-main` verdict lines
   as they print. Red there for the worktree defect is expected and is NOT your failure.

## Lander's checks

1. `git diff --stat <BASE> arc/r16b2` names only the file set; nothing under `tests/journeys`, `scripts/`,
   `CHANGELOG.md`, `roadmap.md`, `code-debt-cleanup.md`. Fold it into the held landing: one r16b commit.
2. Re-run the held gate (`gate.py --py --web --against <REL>`, on the desk, as for the held landing):
   `potter/capped` decisions UNMOVED with derived `readout.log`, `served.json`; `levi/capped` UNMOVED; the two
   `capped-room` legs `no base`; every other leg UNMOVED.
3. Write the CHANGELOG line and R16β D1 from the report; file the report's rows.
4. The first-staged landing's commit body said "potter/capped sends on to its cap". After this link it scores
   the cells release/next scores and stops on the stop read: word the landing so.
5. The planner's trial built three entries in the desk's leg store under a scratch tree's keys (levi once,
   potter twice), and the keep-list dropped the first-staged landing's `levi` and `potter` entries. They match
   no committed tree and rebuild on the next gate (about 1 and 4.5 minutes).
6. **`SendWaiting`, its Step and its fold stay.** After this link no leg files the record: no leg holds a node's
   send out or stalls a phase on another's holds. Owner: `r24f-2` link 2 reads it, and takes the row "a wait's
   close is guessed by kind". A judge chain adds the scenario first (a node send held out by cells' holds; a
   phase stalled on another's holds). `r24f-2` stays held until a leg files a `SendWaiting`.

## Report (`report.md` on `out/r16b2-report`, at most 400 words, then appendices)

First line, a checklist, each `TAKEN` with its number or `STOPPED: <the stop-if>`: [base sha; `<REL>`] [step 0:
base build exit, the two Symptoms blocks printed] [probes ×4] [decision 6: one poll, or kept] [decision 7:
census, built or not, the case] [`potter/capped`: trace, derived, terminal detail, bill both sides]
[`levi/capped`: trace, derived, `active`] [`capped-room` ×2: stop, counted, cap, the journey] [the count line:
traces, compared, no base] [`send_waiting` per leg] [launched twice per capped leg; most launches of one row]
[`sample_started` per row: max] [`--digests` and keys equal] [full gate] [`--against`: verdict as printed].
Then: the commit, +added/−deleted under `promptpotter/` and in test code; `test_lines`, `test_facts` before →
after; decided in-run.
Appendices:
- **CHANGELOG line** (for the held landing, which carries none; a user's view, true on the legs; adjust only
  to what your legs print): "**A run near its spend cap spends up to it.** A cell that did not fit only because
  calls still out were holding money was refused, and the run could stop with budget left. Such a cell is now
  sent once those calls settle, and the run stops once what it spent reaches the cap, past it by at most its
  last call's bill." Its evidence is `capped-room` alone: quote your leg's counted and its cap beside the line.
  Before r16b that leg stopped having counted $0.2207 under a $0.2496 cap: that number is h16c's report
  (`git show origin/out/h16c-report:report.md`), cite it as such, never as yours.
- **R16β D1, reworded** for the ledger: one sentence saying where each wait lives (a node send and a cell's
  resend at the door; a cell's first send with its phase).
- **Proof scripts** (verbatim) and their output.
- **Rows to file**, verbatim, plus any cut:
  "**A judge's send parks its cell in `running`**: `scoring/sample_measurement.py::measure_sample` sends its
  judges inside the cell's task after the cell's hold closed, so a judge send held out waits at its door while
  `_ScoringPhase.out()` counts its cell and `affordable()` falls for the turn's next row. Root: a judge's send
  is ordered by its phase, as its cell is. Under R16. **Re-test:** a judged dataset's capped leg scores the
  cells its uncapped twin scores up to the cap."
  "**No leg files a `SendWaiting`** (under R16, a judge chain's): a scenario where a node send is held out by
  cells' holds, and one where a phase stalls on another's holds. `r24f-2` link 2 waits on it."
  "**A run stopped inside a walk rests with `active` naming a node**: `potter/capped`'s `dashboard.json` reads
  `active: {"node": "l1_score"}` after its terminal `run_phase` (before r16b too). Root: the fold closes
  `active` at the terminal record. Under R24. **Re-test:** `potter/capped` rests on `active: null`."
- **For `r24f-2` link 2** (not a ledger row): "a wait's close is guessed by kind:
  `domain/cycle_state.py::CycleState` closes the oldest `SendWaiting` of a kind at the next answered part of
  that kind, whoever sent it; the wait carries no id its send's hold carries."
- **Symptoms** (`file:line`, symptom, suspected root): `jobs/spawning.py:25`; "`sample_started` means launched,
  not sent"; any you meet.
