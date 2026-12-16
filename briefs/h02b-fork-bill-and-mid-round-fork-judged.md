# h02b: a leg's bill against its world is a journeys fact on a leg that builds; an L4 fork leaves its parent's inner tree as it found it, and replays unpaid what its parent scored, on a fork paused after a round and on one paused inside a round

## House rules
**Model: Opus.** **BASE: `<BASE>`** = `origin/release/next` after a fresh fetch, holding r02b and r30i (WAITS-ON).
Every `file:line` below was read on `818388667` (release/next with r02b): recount each at your base.
`briefs/common.md` binds you; where this brief differs, this brief wins. **It differs:**
1. **THE HOLDOUT IS YOURS here, `promptpotter/` is not.** This is a JUDGE chain (`tests/CLAUDE.md` § The holdout).
   It edits `scripts/offline_run.py`, `tests/journeys/served_leg.py` and `tests/journeys/test_served_leg.py`, only
   through the hunks the links name, each named in its commit body. `git diff --stat <BASE> HEAD -- promptpotter
   webapp scripts/offline_world.py scripts/gatehouse scripts/gate.py` is empty at every commit (a regenerated
   file apart). The proofs' throwaway edits are made in a scratch worktree and never committed.
2. **One leg, two rules, two facts.** No new world door: `scripts/offline_world.py` is not in the file set.
3. **Each rule names its loss** (`tests/CLAUDE.md`), in its docstring and in the `BASELINE` raise's reason.
4. The co-author line names the model you run as.

**NOT LANDED:** `git log --oneline --grep "h02b" origin/release/next` prints nothing, `git grep -c "offline run
billed" origin/release/next -- scripts/offline_run.py` prints 1, and `git grep -c "forked-in-walk"
origin/release/next -- scripts` prints nothing. Otherwise stop.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/h02b <BASE>`; if `origin/wip/h02b` exists, continue from
it. ENV as `common.md`. Push only `wip/h02b`, `arc/h02b`, `out/h02b-report`. Commit as soon as a link's first edit
compiles, push `wip/h02b` after every commit, and a `wip:` commit at least every ~20 minutes. No xdist, no WSL
gate, no paid call. **Every link ends the same way:** its probes read, `python scripts/gate.py --changed` green,
one commit `test(journeys): title` whose body names `h02b link N`, each judge hunk and the loss, house rule 1's
diff empty, `git push origin HEAD:refs/heads/wip/h02b`.

**WAITS-ON (content checks on a fresh fetch; a false one stops the chain):**
- r02b landed (it has: `818388667`): `git grep -c "_campaigns_lie_with_their_asker" origin/release/next --
  promptpotter/application/maintenance/steps.py` and `git grep -c "parent_inner" origin/release/next --
  scripts/offline_run.py` each print a count.
- **r30i landed** (its link A names the builder's tree to every process; its link C turns a new leg from `no base`,
  red, to `new leg`, green): `git grep -c 'environ\["PYTHONPATH"\]' origin/release/next -- scripts/offline_run.py`
  prints 1 and `git grep -c "new leg" origin/release/next -- scripts/gatehouse/offline_legs.py` prints a count.

**RUNS BESIDE. ONE named shared file: `scripts/offline_run.py`**, with judge h24e and any judge then running. Your
hunks there, and no other existing line: `banked`'s bill compare and its raise (`:1019-1024`) and the line after
`BehaviourTrace(...).write(out, cycle)` (`:1063`); `run_l4_forked` (`:1786-1827`); the existing `elif
args.l4_forked:` branch of `run_child_leg` (`:3287`), which gains one argument; the `BILL` and `L4_FORKED_IN_WALK`
names beside `READ` and `L4_FORKED_RESUMED`; one leg row appended at the END of potter's rows. In
`tests/journeys/served_leg.py` and `test_served_leg.py` you ADD two rules and two facts and append at the END of
`INVARIANTS` and of the `_held` facts, editing no existing line (the judges' wave rule). Those END appends collide
with h24e's: the lander re-places them by hand.
**LANDER FILES:** `CHANGELOG.md`, `docs/specs/*`, `docs/developer/offline-run.md`'s leg table: never edit them; the
report carries each line, verbatim. `scripts/complexity_ledger.py::BASELINE` and every generated file you may
regenerate on your branch for your gates; the raise (`test_facts` +2) names both losses.

## ROOT IT CLOSES

**R02 · "No rule reads an L4 fork's inner tree"** (`docs/specs/code-debt-cleanup.md` § R02; the open half of "An
L4 fork's inner tree is its process's": r02b closed the mechanism, and the fork cases hold no fact).
`potter/l4-forked-resumed` builds and files `parent_inner`, which nothing reads, and no leg pauses an L4 outer
inside a round, so a fork's cell filed in its parent's tree, or a scored cell paid twice, is read by `banked`'s
bill check alone, a raise that leaves no leg. **Link 2 closes the row. Link 1 is its precondition:** with r02b's
link 2 reverted, `banked` exits 1 before any rule reads the leg, so link 2's falsifier needs the fork leg to
build when its bill is wrong.
- r02b's holdouts (its brief, § Lander's checks 6): (d) is link 1, (a) and (e) link 2; (b) and (c) are out, not
  filed (the lead, 2026-12-16: nothing in them is a silent loss link 2's rules miss).
- **One row to file, under R30, never built here** (its text in the report, verbatim): "**`banked` holds four
  engine verdicts as builder raises** (h02b, 12-16): `scripts/offline_run.py::banked` raises where a manual launch
  sent or serves bench cells, where inner campaigns share a cell, and where a bank row left the fence. Each is a
  verdict on the engine that leaves no leg to read when it fires, as its bill check did until h02b. Root: a
  builder checks its script, a rule judges the engine. Chain: r30j, file `scripts/offline_run.py`,
  `tests/journeys/served_leg.py`. **Re-test:** `git grep -c "raise SystemExit" -- scripts/offline_run.py` inside
  `banked` reads 2 (the two script checks)."

**The file set (any other is a cut):** `scripts/offline_run.py`, `tests/journeys/served_leg.py`,
`tests/journeys/test_served_leg.py`; beside them `BASELINE` and regenerated files.

## Symptoms (read on `818388667`)

1. `scripts/offline_run.py::banked` (`:983`) raises `SystemExit("offline run billed $…")` (`:1021-1024`) where the
   cycle's ledger spend is not what its world answered. The leg then files no entry: its owner's whole entry
   fails (`FAILED (exit`), under `--against` the base "filed no base", and no journey reads anything. r02b's
   census met exactly this (the frozen fork leg exited 1: "billed $0.02268 … LLM $0.02844 of sends"). The world's
   half (`backend.measured_usd`, `router.llm.billed`) lives only in the builder's process; `world_half` (`:1348`)
   spells part of it for a lost launch, without `measured_usd` and `unmeasured_cost`.
2. `banked`'s other raises: two check the leg's script (`:995` the run's ending, `:1004` an arm searching beside
   its prompt) and four judge the engine (`:1030`, `:1032` a manual launch sent or serves bench cells; `:1040`
   inner campaigns share cells; `:1054` a bank row outside the fence).
3. `banked` has 11 call sites (`git grep -c "await banked(" -- scripts/offline_run.py`), which are not 11 legs
   (`:819` alone is every `run_one` leg), and it writes per `out`, not per data root (criteria `:1619`, two outs
   in one root; the arms `:1930`, `:1969`). `BehaviourTrace.write` has a second caller with no bill check
   (`:1184`, the rebase leg's line).
4. `file_read` (`:452`) OVERWRITES the leg's `read.json`, and builders call it after `banked` (`run_l4`,
   `run_l4_forked` `:1823`, the arms): the halves cannot ride `read.json`.
5. `tests/journeys/conftest.py:115-117` fails a rule on a missing leg only when the store holds NONE of its row's
   legs: a many-leg row enforces no single one. A rule is handed one `ServedLeg` per data root.
6. `run_l4_forked` (`:1786`) files `parent_inner` (`:1801`, `:1824`: per campaign of the parent's inner tree, its
   ledgers' line count as the fork found it), and nothing reads it (`git grep -n parent_inner -- tests` prints
   nothing). Its first launch pauses at round 1's boundary (`step_rounds=1`, `:1795`), so every inner run of the
   parent is finished when the fork starts.
7. `pause_in_walk` is already a `run_one` knob (`:679`) and, absent from `_STATED` (`:3232`), already a flag
   `leg_flags()` emits (`--pause-in-walk`); `run_l4_forked` does not take it. Its act, `pausing_in_walk` (`:873`),
   reads `current_round()`, the SENDER's round (`offline_world.py:900`): under L4 the senders are inner runs,
   while `_walk_banked` (`:835`) indexes the outer's proposals by that number.
8. `backend.measured_usd` moves only where `cell_usd` or `web_usd` is set (`offline_world.py:971`); only the rows
   at `:3053`, `:3102`, `:3105`, `:3131` pass `--cell-usd`, and `l4_world` (`:1729`) passes none.

## What the planner trialled (desk, scratch worktree of `818388667`, nothing committed)

The fork leg run as `offline_run.py --child potter --l4-forked=smoke` under `child_env() | leg_env(...)` and
`PYTHONPATH=<the worktree>`, `run_l4_forked`'s first launch patched (throwaway) to run with no `step_rounds` and to
be paused by a press of `_paused(_run_hop(stores), …)` through `_pressed`. No edit to `scripts/offline_world.py`.
- **The mid-round pause is cheap.** A watcher task beside the launch (polling the outer's ledger and
  `_inner_runs(stores)`) pressed the pause once round 1 was entered and an inner run spawned after that had
  scored its first cell. The launch ended `PAUSED` with rounds entered `[0, 1]`, closed `[0]`.
- **The parent's inner runs at the pause: 6.** 5 finished (`nothing_kept`, 12 cells scored each), 1 unfinished
  (`paused`, 10 cells scored): `justlogic.d234-held__fd83972444a8`.
- **The rest ran as the builder scripts it:** the forking resume `REBASED` onto the fork at run init
  (`forked_at_init` passed), the fork paused after its round 1 and a second session resumed it, `banked` passed
  (its bill check among them), exit 0. `parent_inner` then and after the fork: 6 campaigns, 940 ledger lines, key
  for key equal. The fork's own inner tree: 24 campaigns.
- **Wall: 170 s** for this leg alone on the desk, a gate running beside it. The same builder run to its end with
  no pause: 148 s.
- **A `before_answer` act did not press.** The first attempt hung the press on `harness.backend.before_answer`
  (the door `pausing_in_walk` uses), conditioned on the outer's ledger holding round 1: the hook ran (60 calls in
  the paused launch) but the launch ran to its end unpaused. Why is unread (Symptoms 7 is one candidate, a
  swallowed exception another). The watcher is what worked.
- **Not trialled:** link 1; rule 2's replay clause (whether the fork's fresh run of the unfinished inner run
  replays its 10 scored cells unpaid was not read); the three throwaways.

## Link 1 [store key: every entry rebuilds]. The bill check is a rule; the builder's raise goes

**The loss it holds:** "money misbilled on the filed bill (a ledger's spend differing from what its world
answered); the builder's raise that held it is deleted here".
**The decision.**
- `banked` no longer raises on the bill. The halves ride `bill.json` (a name `BILL` beside `READ`), written by
  `banked` on the line after `.write(out, cycle)` (`:1063`), from the compare's own locals as they stood at the
  compare (the held-out pass a manual launch asks later moves the ledger again): `billed`, `priced - sends`,
  `sends`, `backend.unmeasured_cost`, and the cycle's name. Nothing is summed or re-read. Its one writer is
  `banked`; its one reader is the rule below. It is no `BehaviourTrace` field, so no leg's decisions move.
- One rule, `a_bill_is_what_its_world_answered(leg: ServedLeg)`: per data root its outs are `root.parent` and each
  child directory holding a `served.json` whose `campaign` is the root's. Each out that holds `trace.json` holds
  `bill.json`, else the rule is red ("banked filed no bill"), but `REBASED`'s line, written by the second caller
  that never compared, named in the rule. Where it holds one, the rule compares clause for clause as `banked`
  did (`≥` where a cost was unmeasured, else equal within 1e-9) and yields the builder's sentence with the out
  and its cycle named.
- Its row: `Invariant(a_bill_is_what_its_world_answered, (*_BILLED, (FULL, L4_FORKED_RESUMED)))`, appended at the
  END; one `_held` fact appended in `test_served_leg.py`. The row's legs only say who must be stored
  (Symptoms 5): the "no bill" red on every out is what keeps the guard on every leg.
- `banked`'s other raises stay, each listed in the report as script (`:995`, `:1004`) or engine verdict (`:1030`,
  `:1032`, `:1040`, `:1054`). The bill moves alone because link 2's falsifier needs the fork leg to build when its
  bill is wrong. The engine verdicts left are the one row to file under R30, never built here.
**Owns:** `banked` (11 call sites, none edited); `BILL` (writer `banked`, reader the rule).
**Probes:** `git grep -c "offline run billed" -- scripts/offline_run.py` 1 → nothing; `git grep -cw BILL --
scripts/offline_run.py tests/journeys/served_leg.py` nothing → counts; `test_facts` +1.
**Proof:** `python scripts/gate.py --only offline-run,journeys` green. Three throwaways, uncommitted:
(i) on `potter/arrived`, `measured_usd +=` twice for one cell: the leg builds, exit 0, and the fact reads red
naming the leg and both figures; at `<BASE>` the same edit exits 1 in `banked`. (ii) On
`potter/l4-forked-resumed`, one send appended to `router.llm.billed` under the fork's ledger: red. (iii) The
`bill.json` write deleted: red on every banked out. `--against <BASE>`: every leg `UNMOVED; derived UNMOVED`.
**Stop-if:** the rule reads red on an unedited leg: an engine finding. Leave the fact red, name the leg and both
figures first in the report, push `wip/h02b` and stop; never `arc/`.
**Keys:** L, T, P, B unmoved. The store key moves: every entry rebuilds once.

## Link 2 [store key: every entry rebuilds]. An L4 fork leaves its parent's tree as it found it and replays what its parent scored

**The loss it holds:** "a fork's cell billed on its parent's ledger, or a scored cell paid twice; silent, on the
filed bill".
**The decision (ONE leg, ONE rule of two clauses).**
- `run_l4_forked(..., pause_in_walk: int | None = None)`: where given, its first launch runs with no
  `step_rounds` and is paused inside that round, once the round is entered and an inner run spawned in it has
  scored a cell (the planner's trial: a watcher on the outer's ledger and `_inner_runs`, pressing `_paused`
  through `_pressed`). **Try `pausing_in_walk` on `harness.backend.before_answer` first**, since that is the door
  the knob already has; the trial's attempt on that hook did not press and its cause is unread (Symptoms 7), so
  the watcher is the proven form. Use whichever pauses, say which and why in the report, and add no second act
  for one purpose. The builder checks its own script: the launch ended `PAUSED` with the round entered and not
  closed, at least one inner run unfinished and at least one with scored cells, else a `SystemExit` naming it.
- The existing `elif args.l4_forked:` passes `args.pause_in_walk`. One row at the END of potter's rows:
  `Leg("potter", L4_FORKED_IN_WALK, (f"--l4-forked={L4_SMOKE}", "--pause-in-walk=1"), "an L4 outer paused inside a
  round, its fork resumed")`, `L4_FORKED_IN_WALK = f"{L4}-forked-in-walk"`. No new flag: `leg_flags()` already
  emits `--pause-in-walk`. Its `read.json` carries what the existing leg's does.
- One rule, `a_fork_leaves_its_parent_and_replays_its_cells(leg: ServedLeg)`, judged on the two fork legs alone,
  row `((FULL, L4_FORKED_RESUMED), (FULL, L4_FORKED_IN_WALK))` appended at the END, one `_held` fact:
  1. `offline_run.py::inner_ledger_lines(stores, parent)` now equals `read.json`'s `parent_inner`, key for key
     (the loss: a paused cycle's records written after its pause, an unbilled replay included).
  2. For each inner run the parent left unfinished, every cell the parent's run scored is, in the fork's fresh
     run of it, replayed from the archive with no bill. `held vacuously` where the parent left none unfinished
     (`potter/l4-forked-resumed`); on `potter/l4-forked-in-walk` an unfinished inner run is the clause's guard, and
     none found is red.
**Owns:** `run_l4_forked` (one caller, `run_child_leg`'s branch); the leg row; the rule.
**Probes:** `git grep -c parent_inner -- tests/journeys` nothing → a count; `git grep -c "forked-in-walk" --
scripts` nothing → a count; leg rows +1; `test_facts` +1; the leg's wall (the planner read 170 s on the desk).
**Proof:** `python scripts/gate.py --only offline-run,journeys` green, link 1's rule green on the new leg. Under
`--against <BASE>` the new leg reads `new leg`, every other `UNMOVED; derived UNMOVED`
(`potter/l4-forked-resumed` among them: its script did not move). Two throwaways, uncommitted, each red with the
leg named and link 1's bill rule read beside it: for clause 1, the fork replays one archived cell into its
parent's inner campaign (bill rule green, clause 1 red); for clause 2, the archive read skipped for the
unfinished inner run's first cell (clause 2 red). r02b's link 2 reverted at the cell's asker read: both rules
red, the leg built.
**Stop-if:** clause 2 reads a cell the fork PAID again that the archive holds: an engine finding, not a judge
defect. Leave the fact red, name the cell's key on both sides first in the report, push the red rule as
`wip/h02b`, never `arc/`, and stop.
**Keys:** L, T, P, B unmoved. The store key moves; the full build gains one L4 leg.

## The tip's proof (once)

`python scripts/gate.py --py --web --against <BASE>`: green; `potter/l4-forked-in-walk: new leg`; every other leg
`UNMOVED; derived UNMOVED`. `--digests` equal both sides; `behaviour_keys.json`, `estimator_corpus.json`
unchanged. House rule 1's diff empty.

## Lander's checks

1. `git diff --stat <BASE> arc/h02b` names three files (and `BASELINE`). `scripts/offline_run.py` is shared with
   h24e; the END appends in the three files are re-placed by hand.
2. `--against <its base>` on the desk: every leg `UNMOVED; derived UNMOVED`, the new leg `new leg`.
3. Throwaway (i) of link 1, re-run on the desk: exit 0 and the fact red.
4. The ledger: the R02 row "No rule reads an L4 fork's inner tree" is struck, and § R02 with it if it is the
   last; one R30 row is filed (§ ROOT, verbatim), its chain r30j.
5. `offline-run.md`'s table row for `potter/l4-forked-in-walk` rides the report. `BASELINE`: `test_facts` +2,
   each raise naming its loss.
6. r30j recounts the sites that spell a leg's directory with this chain's two rules.

## Report (`report.md` on `out/h02b-report`, at most 400 words, then appendices)

First line, a checklist, each `TAKEN` with its number or `STOPPED: <the stop-if>`: [link 1 probes] [throwaways
(i), (ii), (iii): the red line each; (i) at `<BASE>` exits 1] [`banked`'s raises listed, script or engine] [link 2:
which act pauses, why] [the paused launch: rounds entered and closed; inner runs finished, unfinished, cells
each] [the leg's wall] [clause 1 and clause 2 green; both throwaways red; r02b link 2 reverted: both rules red]
[`--against <BASE>`: legs UNMOVED, count; the new leg `new leg`] [`--digests` and key files equal] [house rule 1's
diff empty]. Then per link: the commit, +added/−deleted in `scripts/` and `tests/`; `test_lines`, `test_facts`
before → after; each probe before → after; decided in-run.
Appendices: **CHANGELOG line** (a user's view, or "none: judge only"); **offline-run.md row**; **Rows closed**
(bold titles); **Rows to file** (the R30 row, verbatim, and any other with its root); **Symptoms** (`file:line`,
symptom, suspected root), among them `offline_run.py::counted_in` (`:1356`), which never carries `measured_usd`
(harmless at `cell_usd` 0).
