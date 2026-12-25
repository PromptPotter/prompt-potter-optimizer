# oc1: a write wakes its waits on the loop's next turn

Base `74877d51f` (`origin/arc/ln30`); `origin/main` stands at Fri Dec 18 12:00:05 2026 +0100. One commit, `1a309951`, on `arc/oc1`.

**Row closed:** "A capped leg's cell count follows the machine" (R29, its last; the root reads DONE, 0 rows).

**Cause, from two base ledgers of `graders-capped` (155 and 156 cells), equal up to record 1125.** A grader's send waits for room; a sibling's
bill frees some. In one run `send_admitted` comes next; in the other `flight`, `sample_scored` and `sample_started` do, then
`send_admitted`. The waiter is told by the listening thread (`store/io.py::_hear`), its phase reads the same room in process at once.

**Fix.** `scripts/offline_world.py::_turned`: at each loop turn the world stats what every open wait listens to and wakes those that moved;
the kernel's word only turns the loop.

**The engine is undecided there too.** A product run near its cap may measure a cell more or less by that thread's speed. The world now always
runs the order where the waiter hears first; it does not show the other. Said in `docs/developer/offline-run.md`, filed below.

| Under load | base | tip |
|---|---|---|
| `graders-capped`, 12 runs, 4 at once | 155 x10, 156 x2 | 155 x12 |
| `graders-capped-reversed` | 155 x5, 157 x1 (6 runs) | 155 x12 |

**Every other leg that could move, six base runs each: none does** (trace and derived files equal; `bill.json`, `read.json`, `new.json` and
`resume.json` differ by ids and stamps alone; `served.json` was left out of my comparison, equals-main reads it). Base, 41 legs: capped (7), lagged, unanswered,
paused, resumed, pressed, forked, limits, gate-lost, banked-arms, both Ctrl+C legs, six L4. Tip, 16 of them again (capped, lagged, stepped, limits-moved,
pressed-resumed, Ctrl+C, two L4): one value each. The other 25 ran once at the tip, in the gate.

**Wall,** cold `offline_run.py`, quiet machine, once each: 225 s before, 227 s after.

**Proof.** `gate.py --py --web --against 74877d51f`: 32 green, 1 unchanged since green; equals-main `UNMOVED; derived UNMOVED` on every leg.
`--digests` equal; behaviour keys and corpus unchanged; `WORLD` stays 6.

**Lines.** `promptpotter/` 0, tests 0 (`test_lines` 16,892, `test_facts` 232, both unmoved), `scripts/` +46/-1, docs +6/-9. The growth is the fix.
No fact, leg, invariant or knob added. No wipe.

**Decided in-run.** It patches the private `BaseEventLoop._run_once`: the one place a wake lands before anything else in a turn. A wait's
subjects are read by inode, size and mtime; those a run waits on are append-only logs, so size alone tells. Not run on Windows. My first two edits of `offline_world.py` went
in by script, against wave-9's rule; the rest by Edit.

## Rows to file

- **Who takes the room a bill frees near a cap is the kernel's timing** (oc1, 12-25; under R16): a send held out waits in `spend_book.py::room`,
  told of the bill by the listening thread (`store/io.py::_hear`), while its own phase reads the freed room in process at once
  (`scoring/turns.py::_ScoringPhase.affordable`) and may send a new cell into it first, so one run near its cap measures 155, 156 or 157
  cells. Root: a book's own write wakes that process's waits in the turn that wrote it, or a phase sends no new cell while a send of its run
  waits for room. **Re-test:** `potter/graders-capped` with `offline_world.py::_hear` not laid, twelve runs, four at once, files one count.

## Symptoms

- `promptpotter/application/scoring/turns.py` `_ScoringPhase.fill`: room is read with no regard to a sibling send already waiting for it; the row above.
