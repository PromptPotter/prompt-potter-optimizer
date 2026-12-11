# r29b: the world's new legs and doors are paid for once, proven on r30's tree (R29, follow-up to r29)

**OVERRIDES (2026-12-11; these win over every line below):**
1. **Names.** The parent arc is exactly `origin/arc/r29-offline-world-doors` and its report
   `origin/out/r29-offline-world-doors-report`; `arc/r29-world-doors` below is wrong. r30b's arc is
   `origin/arc/r30b-gate-critique-amendments` (absent: stop, "waiting on r30b"). **Push your result to
   `arc/r29b-world-critique-amendments`** (the only arc your runner may push), never a `-2` or `-3` of the parent.
2. **You FINISH the parent, you do not only amend it.** The parent built links 1, 3 (the registry door only) and 4
   (marks and name) of 5. Build what its report names unbuilt (link 3's other doors, link 4's shared dead run, the
   world's act stepping, link 5) as `git show origin/brief/wave-5:briefs/r29-offline-world-doors.md` states them,
   corrected by this brief. Its link 2 premise is false (the wire names only the reply model): take the parent's
   "Rows to file" root instead, the call names its node where the world reads it, and close it here; the fork's
   random cycle id row likewise. Nothing is filed as a new row.
3. The parent raised `package_lines` by 2 against its brief: keep the fix, and take the two lines back elsewhere in
   an owned file, or say why not.

**What this is:** an independent critique read `r29` after it was dispatched. You run on `r29`'s finished arc and
make it right BEFORE it lands. The lander squashes `r29` and you into ONE commit, so you may undo what a link of
`r29` built; nothing you undo needs a transition. Same root (R29), same rows, same Owns.
**BASE:** the tip of `origin/arc/r29-world-doors` (`git fetch origin` first). Absent: the parent has not
finished; stop and report that, build nothing. If `origin/arc/r29-world-doors-2` already exists (the parent's
own second push), BASE is that tip and you push `-3`: say so in the report's first line.
**ALSO NEEDED: `r30b`'s arc** (link 1 merges it). Its name is the `ARC:` line that opens `git show
origin/out/r30b-gate-critique-amendments-report:report.md` (`arc/r30-gate-answers-2`, or `-3`); below it is
written `<r30b arc>`. Report absent, or `ARC: none`: stop and report "waiting on r30b", build nothing. Never
merge an `arc/r30-gate-answers*` branch that report does not name. Dispatch order is `r30b`, then this chain.
**Read first:** `git show origin/out/r29-world-doors-report:report.md`, `r30b`'s report, `git log
8b05fe366..BASE`, then the parent brief
(`briefs/r29-offline-world-doors.md` on `origin/brief/wave-5`): its Owns, Never touch and data rule bind you
unchanged. `common.md` binds you; where it differs, this brief wins. **It differs:** your base is an arc tip, so
skip its ancestor-of-`release/next` check (check instead that `8b05fe366` is an ancestor of BASE); no wipe, no
step; `gate.py --against` takes a revision; **no xdist, no WSL gate**; the report is ≤300 words; the co-author
line names the model you run as.
**The release/next base is `8b05fe366`.** Every file:line below was read THERE (and re-read at `d1526bc71`, which
differs from it in docs only). The parent moved code: find each def by `path::symbol`, never by line.
**Keys:** potter `e843554d9d68b483`, capo `a3e741dc8bb01677`, capo-pobb `d1ee8a76e7548dac`, gepa
`7388a61ecd16a781`, levi `9a14d5c1888471d6`, estimator `3f9308d1ccaa0e83`, `WORLD` `5`; landing
`9ab505120376e654`. You move none. Link 2 may put `WORLD` BACK to 5.
**ROOT (unchanged):** the offline world owns its clock and its order, has a door for every fact, and a leg files
what it read. Sharpened by the critique: **a door or a leg is paid once.** A fact rides a leg already built
before it adds one, and the suite is not slower for the doors.
**FINDINGS CLOSED (critique numbers):** 5, 6 (your half), 8, 9 (Owns and the order), 10 (your two), 12 (re-read
as probes). Dropped, with reasons: § Dropped.
**Each link is a TARGET STATE with its probe.** It holds whether the parent built the old shape, stopped short of
it, or never reached it: state per link which of the three you found, then make the target true.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.
**Model:** Fable.

## Why (the critique's evidence, verified at `8b05fe366`)
- The parent adds legs in links 1, 3 and 5 (a stepped-pause leg; "each a `run_one` knob and a leg" for eleven
  parked facts I2 … S25; a C0-only cut leg; a `vote: overlap` leg): about fourteen, every one into the FULL
  entry. That build's last wall on the 16-core desk is 451.3 s (`.gate_cache/legs/walls.json`, `offline-run`);
  legs there run 12–84 s each. No parent probe reads the build. Its link 3 pytest line says "census → not above
  it; report the number either way": "either way" makes it a report. The parent's own filed price of a door is
  16.4–19.4 s through the world against 3.4–3.5 s hand-seated, for one file.
- The parent's `WORLD` paragraph names the wrong reader. `domain/l4/cells.py::cell_key` (:65–70) hashes the root
  cycle id, the depth and the treatment: no `WORLD`. The reader is
  `application/optimizer_contract.py::BehaviourKeys.cell_estimator` (:683–685, `stable_hash([estimator, world])`),
  read at `inner/tasks.py:141`. A fingerprint hashes decisions, requests and `unrun`
  (`offline_run.py::behaviour_keys` :2097): no `WORLD`; a moved `WORLD` only drops the held ones (:2085) and
  recomputes them. And `offline_legs.py::trace_moved` (:160) prints `world` for every leg when it differs. So a
  bump re-keys NO fingerprint by itself, voids every banked L4 cell by itself (last paid, filed: two C0s $0.83,
  an authored origin ~$0.36), and turns every abreast chain's `--against 8b05fe366` to `MOVED world`.
- `r30` owns `tests/journeys/conftest.py::legs` and rewrites it; the parent's link 5 routes around it.

## Census first (no commit)
1. Per parent link: built, stopped, or not reached. `WORLD` at BASE. Every `Leg` row and `run_one` knob the
   parent added (`git diff 8b05fe366 BASE -- scripts/offline_run.py`, `leg_table` and `potter_legs`), by name.
2. How the world's clock reaches `LaunchClock`. It is built at `runner/entry.py:308` from `time.monotonic()`,
   a file the parent may not edit. If the parent edited `entry.py`, patched `time`, or added a second carrier:
   that is the parent brief's "name it and stop the link" case. Undo it, leave `scoring/walk.py`'s clock read
   as at `8b05fe366`, and report the one line `entry.py` needs, for lane A. No route-around.
3. **Walls, same box, same session** (name it: cores, OS), by `git checkout --detach <rev>` in this clone, at
   `8b05fe366`, at BASE, and later at your tip:
   - `python scripts/gate.py --only pytest` cold, three runs: `secs`, `cpu_secs`; `pytest --durations=25`.
   - `python scripts/gate.py --only offline-run`, once each: the wall, and `walls.json` per leg. Remove
     `.gate_cache/legs` ONCE, before the first of the three; each revision keys its own entries, so every one
     builds cold, and the `8b05fe366` entries are what `--against` reads later.

## Links (one commit each, in this order)
### 1. The arc stands on `r30`'s tree (finding 9: the landing order, made physical)
- **Why:** `r30` lands first (it moves no key). Both arcs edit `scripts/offline_run.py`,
  `tests/journeys/conftest.py`, `docs/specs/code-debt-cleanup.md`, `docs/operations/gate-readings.md` and
  `complexity_ledger.py::BASELINE`. The chain that knows both halves joins them, under a gate, never the lander.
- **Holders:** the five shared files above; nothing else conflicts by the parents' Owns.
- **The decision:** `git merge origin/<r30b arc>` (one merge commit; no rebase, no force-push).
  Conflicts by owner, as both parent briefs split the files: `r30`'s are the store, the plan, the pool, `main`,
  `behaviour_keys`, `legs`/`Legs`, `scripts/gatehouse/**` less `optimizer_plugin.py`; yours are every `run_*`,
  `Harness`, `run_one`, the invariants, `BehaviourTrace`, `leg_table`, `potter_legs` (less its one `L4` row,
  which `r30` deleted or kept: take theirs), `unrun`, `traced`, `scripts/offline_world.py`, `tests/**` else.
  Ledger rows: the union. `BASELINE`: take `r30`'s block, then run the flag its link 5 added, never a hand edit.
- **Probe:** `python scripts/gate.py --changed` green on the merge · `git merge-base --is-ancestor
  origin/<r30b arc> HEAD` · `git grep -c -- "--entry" tests/journeys/conftest.py` ≥ 1 (else the branch is not
  `r30b`'s: stop).

### 2. `WORLD` moves only for a moved trace, and its reader is named right (finding 8)
- **Wrong (if the parent bumped it):** a `WORLD` 6 no trace earned; and wherever the parent wrote that
  `cell_key` reads it or that a bump "re-keys all five fingerprints".
- **The decision:** with `WORLD` set back to `5` in the tree, read `python scripts/gate.py --against 8b05fe366`.
  The bump is EARNED only if a straight run's (`<name>`, the leg with no directory) or the walk's `potter/l4`
  decisions or requests read `MOVED`: those are what the fingerprints and the estimator hash. A move in a
  pressed, paused or resumed leg alone keys nothing: it is named in the report and `WORLD` stays 5.
  Unearned: `WORLD` is 5, and `behaviour_keys.json` and the estimator corpus are byte-equal to `8b05fe366`'s.
  Earned: `WORLD` 6 stands, once. Either way every doc line and docstring names the reader as
  `BehaviourKeys.cell_estimator` and says what a bump does: it drops the held fingerprints for recomputing and
  voids banked L4 cells.
- **Holders:** `scripts/offline_world.py::WORLD`; `promptpotter/assets/behaviour_keys.json` and the estimator
  corpus (regenerated by the builder, never by hand); `docs/developer/offline-run.md`; the parent's docstrings.
- **Probe:** `git grep -n "cell_key" -- docs scripts tests promptpotter | grep -i world`: the parent's count → 0
  · `git diff 8b05fe366 -- promptpotter/assets/behaviour_keys.json`: empty, or exactly the keys the named legs
  moved.

### 3. A parked fact rides a built leg before it adds one (finding 5)
- **Wrong:** about fourteen added legs, each a full run, where several facts need only a value a standing leg
  already files or could file (the parent's own link 5 rule: "each builder files what it read beside its trace").
- **The decision:** for each leg census 1 lists, in the report's table: the fact it carries, and the standing
  leg that could NOT carry it and why (a different knob that changes the run's decisions is a reason; "its own
  leg is tidier" is not). A leg with no such reason goes: its fact reads the standing leg, which files the value
  the fact needs. Legs that differ only in a knob no decision reads share one run. No fact is weakened or
  dropped to save a leg, and none moves back to a hand-seated record.
- **Holders:** `offline_run.py::leg_table`, `potter_legs`, `run_one`'s knobs and the builders that file;
  the `tests/journeys/` facts reading each leg.
- **Probe (before → after, census 3's build):** added legs, count and summed wall at BASE → tip · the cold
  `offline-run` wall at `8b05fe366` → BASE → tip · every kept added leg has its row in the table.

### 4. The suite is not slower for the doors (finding 5, the bound)
- **The decision:** census 3's pytest median at your tip is not above its median at `8b05fe366`. If it is:
  `--durations=25` at both names the doors that paid; their facts move onto a `shared_run` shape another fact
  already pays (`tests/world.py::shared_run`, one run per shape, adopted per fact), largest first, until the
  bound holds. This is a bound, not a report: see Proof for what a miss does.
- **Holders:** `tests/world.py::World` and `shared_run`; the `tests/edges` files the parent's link 3 re-seated.
- **Probe:** `gate.py --only pytest` `secs`: `8b05fe366` → BASE → tip, medians and min–max · runs minted through
  `World` per session (count `shared_run` builds and un-shared `campaign` calls) BASE → tip.

### 5. The example's entry reaches its facts through `legs` (finding 6)
- **Wrong:** parent link 5: "`legs` cannot hold it … the check hands the fact its entry": a second route from a
  leg to a journeys fact. The row's root says the opposite: "the example's leg is a journeys entry like the five
  built-ins'".
- **The contract (the same sentence stands in `r30b`):** `tests/journeys/conftest.py` registers one pytest
  option, `--entry NAME=HOME` (repeatable). Given it, `legs` answers a `Legs` over the handed homes alone, kind
  `straight`, and reads no plan; without it, the default plan as today. `r30b` owns `legs`, `Legs` and the
  option. `r29b` reads them: its check spawns, in its scratch venv, ONE journeys file of its own, selected by
  path (`pytest tests/journeys/<its file> --entry example=<home>`), whose facts ask `legs(name,
  kind="straight")`. No second fixture, no second invariants runner (`otherwise_than_filed` runs over
  `Legs.roots()` either way).
- **Your half:** `scripts/gatehouse/optimizer_plugin.py` keeps finding its entry as at `8b05fe366`:
  `offline_legs.stored(out)["example"]` off the builder's `leg <name> <home>` lines (:12, :66). `r30b` keeps
  both by decision (a base revision's entries are read the same way); change neither the import nor the parse.
  The check then runs that one file: every invariant over the handed entry (`otherwise_than_filed`) and the
  straight run's grading (`test_straight.py`'s rule, called with `kind="straight"`; the built-ins' facts ask
  `legs` bare, kind `full`, and are not run here). Whatever the parent built to hand an entry another way is
  deleted.
- **Holders:** `scripts/gatehouse/optimizer_plugin.py`; the one new file under `tests/journeys/`; the row.
- **Probe:** breaking the example's straight run turns `gate.py --only optimizer-plugin` red, naming the rule
  (the row's Re-test) · `git grep -n "INVARIANTS" -- scripts`: 0 (the runner stays in `tests/journeys/`).

### 6. The parent's order, re-read as probes; one poll (findings 10, 12)
- A run chain cannot be re-ordered. What the order protected is read again at your tip:
  - parent link 5's grep over EVERY builder, the legs link 3 added included: `assert` / `raise SystemExit`
    judging live state inside a `run_*` builder → 0;
  - parent link 4's greps over every file link 3 re-seated: `usefixtures("served_home")` → 0, `Opening(` in
    `tests` → 0, `JobRegistry(tmp_path` → 0.
  Anything above 0 is fixed here, in the shape the later link filed.
- `tests/world.py::vanished` holds a second `asyncio.sleep(0.01)` poll (:346–353), after `child.wait()` has
  returned: it waits for the OS to release the killed run's hold ("Windows releases a killed process's token
  when it gets to it"). No event exists for that, so do not invent one. Read on Linux how often the loop body
  runs (count it over the suite): never → the wait is Windows' alone, gated by `sys.platform` and said so in
  `tests/CLAUDE.md` § The world beside "no test waits on the wall clock"; sometimes → it stays, with the count.
  The `walking` poll (:307) is the parent's link 1: an event, as its brief says; fix it if it still sleeps.

## Owns / Never touch
The parent's, unchanged, plus `docs/operations/gate-readings.md` (your `R29`-tagged lines only; finding 9).
After link 1 the tree holds `r30`'s files: `tests/journeys/conftest.py::legs`, `Legs` and the `--entry` option,
`scripts/gatehouse/**` less `optimizer_plugin.py`, the store, the plan and the pool stay `r30`'s. Read them; a
defect you find there is one line in the report, never an edit.

## Proof
- Per link: its probe and `python scripts/gate.py --changed`.
- **The wall bound:** link 4's. State the command and the three medians (`8b05fe366`, BASE, tip) with min–max.
  Still above after link 4's moves: stop, push `wip/`, and the report's first line is the two numbers and the
  doors that paid. Where the runs' own spread exceeds the difference, say so; do not call it met.
- **The changed gate, once, on the merged tree:** `r30b`'s command (a comment with a fresh number appended to
  `promptpotter/shared/statistics.py`, `python scripts/gate.py --changed`, revert) at `8b05fe366` and at your
  tip: not slower. The parent's legs are full-entry legs, so a rise here is pytest's and goes to link 4.
- At the tip, once: the full gate green on the combined arc; `python scripts/gate.py --against 8b05fe366`: every
  leg's decisions and requests `UNMOVED`, or the ONE earned move with `WORLD` 6 and `behaviour_keys.json` a
  fixpoint (one more run writes nothing); `landing_key.json` unmoved; the surface ledger raises no row.
- Two full offline runs of the tip: byte-identical traces and ran-lines (the parent's proof, on the merged tree).
- A fact you add holds on Windows (`common.md`).

## Dropped
- Finding 12's re-ordering of the parent's links: not possible after the run; link 6 re-reads its probes.
- Finding 11's unification of `tests/world.py::shared_run` with the leg store: another cut, not R29's rows.
- Finding 10's "poll on an event" for `vanished`: the wait is the OS's release, which has no event (link 6).

## Symptoms (fix inside your files; else one line under its root; list every one you meet)
- `trace_moved` prints `world` for every leg on a bump, so one bump hides which legs' decisions moved behind
  the same word: the report separates them by hand today (`offline_legs.py`, `r30`'s).

## Push / Report
**Push:** `wip/r29b-world-critique-amendments` after every link; at the end `arc/r29-world-doors-2`, then
`out/r29b-world-critique-amendments-report` (`report.md`, ≤300 words): first line, the pytest bound met or not
with the three medians, and `WORLD` (5 kept, 5 restored, or 6 earned by which leg); per link the parent's state
found, +added/−deleted, probe before → after; link 3's leg table; per key, the leg whose decisions moved it, and
whether the estimator's corpus moved or only `WORLD` did; `LaunchClock`'s verdict; gate and `--against`.
**For the lander, verbatim in the report:**
1. **Order: `r30` first, then `r29`.** This arc holds `<r30b arc>` by a merge (name both branches here). Land
   `r30` as its own commit; `r29`'s commit is this tip's TREE over it (`git diff origin/<r30b arc>
   origin/<this arc>`), one commit, never a squash of its range. If `r30` changed at its landing, re-run the
   full gate on the result.
2. If `WORLD` is 6: every chain landing behind `r29` (`r04`, `r13`, `r23`) re-proves `--against` `r29`'s landed
   tip, not `8b05fe366`; banked L4 cells are void.
3. `BASELINE`: run `r30`'s flag on each merged tree; never merge the block by hand. `potter_legs`: `r30` deletes
   the `L4` row, `r13` adds one beside it.
4. The parent report's two desk commands, unchanged.
