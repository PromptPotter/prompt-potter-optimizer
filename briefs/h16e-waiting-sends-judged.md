# h16e: the first leg that files a `SendWaiting`: a graded run under a lowered cap, and the rule over what a wait names

## House rules
**Model: Opus** (one world door whose first step decides the leg). **BASE: <BASE>** = `origin/release/next` as it
stands at dispatch, after a fresh fetch (`23e4db010` or later; record the sha). Every `file:line` and every count
below was read at `23e4db010`, and the trial was run there; recount at your base. `briefs/common.md` binds you;
where it differs this brief wins. **It differs:** this is a HOLDOUT chain (`tests/CLAUDE.md` § The holdout): you
write a world door, a knob, a leg, one invariant and its one fact; you edit **no file under `promptpotter/`,
`webapp/` or `examples/`**, nor `CHANGELOG.md`, `docs/specs/*`, `docs/developer/offline-run.md` (their lines ride
your report, verbatim); no paid call; no landing key moves; no existing leg's decisions, requests or derived
files move.
**GREEN at base, by the planner's trial** (below). A rule that reads red on your build is an engine finding, never
a rule to bend: print its line, push the arc as it stands, and the lander freezes it for a fix chain.
**NOT LANDED:** `git grep -c "CAPPED_GRADED" origin/release/next -- scripts/offline_run.py` prints nothing.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/h16e origin/release/next`; if `origin/wip/h16e`
exists, continue from it. **Push:** `wip/h16e` after every commit and a `wip:` commit at least every ~20 minutes
(commit as soon as your first edit compiles); at the end `arc/h16e` and `out/h16e-report`. Never `scn/`, `main` or
`release/next`.
**WAITS-ON (content checks at your base; a false one stops you):**
- `git grep -c "class SendWaiting" -- promptpotter/domain/records/money.py` prints 1;
- `git grep -c "file_wait(" -- promptpotter/infrastructure/llm/spend_book.py promptpotter/application/scoring/turns.py`
  prints 2 for `spend_book.py` (the def and `room`'s call) and 1 for `turns.py` (the phase's call);
- `git grep -c "CAPPED_ROOM_APART" -- scripts/offline_run.py` prints 2 (the capped-room legs are your base);
- `git grep -c "def a_renamed_row_runs_its_member" -- tests/journeys/served_leg.py` prints 1. It is the last
  `INVARIANTS` row at `23e4db010`; yours goes after whatever row is last at your base, and the same holds for
  the last fact, the last `run_one` keyword and the last `potter_legs` row.

**ROOT IT JUDGES:** **R16** · row **No leg files a `SendWaiting`** (`docs/specs/code-debt-cleanup.md` § R16). The
record has been on release/next since `824943d03`; no leg files one, so `SendWaiting.waits_on` has no judge.
**FILE SET (any other is a cut):** `scripts/offline_world.py` (one added def), `scripts/offline_run.py`,
`tests/journeys/served_leg.py`, `tests/journeys/test_served_leg.py`. `scripts/complexity_ledger.py::BASELINE` and
generated files you may regenerate on your branch for your gates; a raise names its reason in the report.
**CHAINS BESIDE YOU:** r16e (code; its frozen judge `scn/r16e` edits, in `scripts/offline_run.py`, `l4_world`,
its callers, `leg_flags`, `run_child_leg`, one mid-list `Leg` and one `INVARIANTS` row) and r13f (its frozen
judge from `wip/h02b` appends at the same two ends). You touch none of their defs. You ADD and APPEND, so the
lander lays their freezes beside yours by hand. Every hunk in an existing def is named here, and there is no other:
- `scripts/offline_world.py`: one new def, placed after `throttled_once` (`:242`). No existing line changes.
- `scripts/offline_run.py`: the constant `CAPPED_GRADED` and its comment (after `CAPPED_ROOM_APART`'s);
  `run_one` (`:760`), three hunks (the keyword `graded: bool = False` appended LAST in its signature, after
  `renamed_rows` at `:797`; one docstring clause; the knob's lines after `Harness.installed(...)` at `:830`);
  one `Leg` row appended LAST in `potter_legs`'s returned list (after `RENAMED_ROWS`'s at `:3450`); the imports
  the knob needs. `leg_flags()` and `run_child_leg` are NOT edited: a `run_one` keyword is its own flag
  (`_run_knobs`), and `run_child_leg` passes `**knobs`.
- `tests/journeys/served_leg.py`: one name added to the `offline_run` import, one new rule def, one `Invariant`
  row appended LAST in `INVARIANTS`.
- `tests/journeys/test_served_leg.py`: one name added to its import, one fact appended LAST.
- **Callers you do not touch, by name:** `l4_world(...)` (def `scripts/offline_run.py:1840`, callers `:1864`
  and `:1901`) and `capping(...)` (def `:1045`, caller `:862`) keep their signatures and every call. You add no
  parameter to either. `run_one` gains a keyword with a default, so its callers (`:2089` and `:2095`, which
  leave it, and `run_child_leg`'s `**knobs` at `:3626`; recount with `git grep -n "run_one(" -- scripts tests`)
  do not change.
- **The name:** the knob is `graded`, its flag `--graded`, its leg `capped-graded`, after the config term it
  lays. `judged` already means "checked by a journey" in these files (`scripts/offline_run.py:2231`,
  `tests/journeys/served_leg.py:437`).

## The rule every link is held to
- **No existing leg moves.** At the tip `python scripts/gate.py --py --web --against <BASE>` reads every existing
  leg `UNMOVED; derived UNMOVED` and prints the new leg `new leg`; `--digests` unmoved both sides. The knob
  defaults OFF and the new def is reached only under it, so a leg that does not set it builds the same config,
  request and `draw` sequence (an edit to `scripts/offline_world.py` or `scripts/offline_run.py` re-keys every
  stored entry, so every leg rebuilds once: the base cost, not a move).
- **The first step is your trial at base, before the rule is written.** Print its readings in the report. Only
  the readings § Link 1 lists under **Stops** stop you; every other reading is reported beside the planner's and
  you go on. Never bend the leg or the rule to a reading, and never reach into `promptpotter/`.
- **A new invariant is two edits** (`served_leg.py`: the rule and its `INVARIANTS` row; `test_served_leg.py`: one
  `_held(otherwise_than_filed, rule)` fact). Every string a rule yields fails its fact
  (`tests/journeys/conftest.py::otherwise_than_filed`), a `held vacuously: …` line included.

## Symptoms at BASE
1. **No leg files a `SendWaiting`.** r16b2's proof counted 0 over 89 traces
   (`git show origin/out/r16b2-report:report.md`). The planner logged every ask at the hold door
   (`spend_book.py::SpendBook.hold`) on **six legs: `potter/capped`, `levi/capped`, `gepa/capped`, a pressed
   billed capo run, `potter/capped-room` with a cell failed once, and this brief's graded leg.** On the five
   ungraded ones no ask met a hold of another node out under its job: a cell asks beside cells alone, and an
   optimizer call beside nothing. On `potter/capped` 4 first sends are held out and handed back (11 on
   `levi/capped`), and none files: on those legs `scoring/turns.py::_ScoringPhase.wait` had calls out each time
   and did not reach its stall branch. Not instrumented: L4, forks, crossover, resumed legs.
2. **A judge's send is the one node send a run makes beside cells' holds.**
   `scoring/sample_measurement.py::measure_sample` (`:449`) sends a cell's judges inside the cell's task, after
   the cell's own hold closed, while its sibling cells still hold. No leg runs a campaign with a judge
   (`git grep -c "JudgeSpec" -- scripts/offline_run.py scripts/offline_world.py` prints nothing).
3. **A wait's close is guessed by kind** (r16b2's note): `domain/cycle_state.py::CycleState.feed` (`:580-586`)
   closes the oldest `SendWaiting` of a kind at the next answered part of that kind, whoever sent it; the wait
   carries no id its send's hold carries. Not this chain's to judge: § Rows to file.

## Link 1: a graded run under a lowered cap files its judges' waits, and each wait names holds that were open (GREEN at base)
**The door (`scripts/offline_world.py`, one added def, off unless a leg wraps with it):** a policy wrapper shaped
as `throttled_once(says, …)` is: a grader's call is answered, every other call goes to *says*.
- **The tell is read off the `Judge` object:** the grader's prompt is `rubric.format(question=…)`
  (`application/scoring/judges/simpleqa.py:127`), so it opens on
  `simpleqa.py::SIMPLEQA`'s `rubric.split("{question}")[0]`. Trialled at `23e4db010`: it picks out every
  grader's call and no other.
- **The answer is the literal `"A"`,** the rubric's letter for CORRECT. The `Judge` object carries no letter map
  (the reply is parsed by the module-private `simpleqa.py::_LETTER_TO_LABEL`; the word "CORRECT" parses to no
  verdict), so this one literal is copied, with a comment naming that table.
- **A wrapper, not a row of `ByCallIdentity.prefixes`,** because the wave rule forbids an edit to an existing
  def. Its cost: the grader's request skips `ByCallIdentity`'s capture, so it is in no `requests/` file and
  equals-main reads no judge request. Without the door `ByCallIdentity.__call__` raises on the grader's prompt.
**The knob (`run_one`, `graded: bool = False`, appended last):** under it the campaign's config gains one judge,
`judges={"graded": JudgeSpec(name="simpleqa", stages=[JudgeStage(role="grade", provider="groq",
model="openai/gpt-oss-120b", temperature=0.0, max_tokens=16)])}` (the world's own cell model, which its rate table
prices; a `max_tokens` so the judge's hold is priced and small), laid with `config.model_copy(update=…)`, and
`harness.router.llm.says` is wrapped with the door. The formula does not read `graded`: the judge is a
measurement banked beside the row, so no decision reads it.
**The leg:** `CAPPED_GRADED = "capped-graded"`; `Leg("potter", CAPPED_GRADED, (*capped, "--graded"), "a graded run
under a lowered cap")`, appended last. `capped` is `potter/capped`'s tuple as it stands (pressed, billed
`CELL_USD`, `--cap-in-walk`, its cells landing `CAPPED_LAG` apart): **no `--hold-room`, no `--capped-lag`**.

**First step: build the leg alone, twice, before the rule is written.** The store is keyed by content, so a
second `python scripts/offline_run.py` on one tree builds nothing: it cannot show two builds. The planner built
the leg by hand, as `scripts/offline_run.py::run_legs`'s `spawn` starts a leg's process, in a scratch workspace
of its own (never the leg store). The harness is not in the repo; write it as a throwaway, never committed:
```python
"""runleg.py <workspace> <optimizer> [knobs...]: one child leg of this tree's offline run, by hand."""
import os, subprocess, sys
from pathlib import Path
tree, (ws, opt, *knobs) = Path.cwd(), sys.argv[1:]
ws = Path(ws).resolve()
sys.path[:0] = [str(tree / "scripts"), str(tree)]
import offline_run as o
ws.mkdir(parents=True)
env = o.child_env() | o.leg_env(o.data_root(ws)) | {"PYTHONPATH": str(tree)}
argv = [sys.executable, "-X", "utf8", str(tree / "scripts" / "offline_run.py"), "--child", opt,
        "--rounds=4", "--rows", "200", "--bench-trigger", "at_end", *knobs]
with (ws / "run.log").open("w", encoding="utf-8") as out:
    print("exit", subprocess.run(argv, cwd=ws, env=env, stdout=out, stderr=subprocess.STDOUT).returncode)
```
Run it from your tree's root, once per scratch workspace (two of them, outside the repo):
`python runleg.py <scratch>/a potter --hardness=4 --press --cell-usd=0.002 --cap-in-walk=2 --graded`. Those are
`potter/capped`'s knobs at the default sizes (`scripts/leg_store.py:40`: 4 rounds, 200 rows, `at_end`); check
them against the `Leg` row you appended. The leg stands on no other entry: its data root is its own. Its ledger
is `<workspace>/data/projects/default/campaigns/<id>/cycles/<cycle>/.runtime/cycle_events.jsonl`; its book is
`<workspace>/data/projects/default/` 's charge file; `trace.json`, `derived.json`, `bill.json` and `run.log` sit
in the workspace.
- **Print:** each `send_waiting` line (its line number, node, kind, each `waits_on` hold's node and dollars), the
  last `run_phase` line's stop reason and cap, `bill.json`, the labels the judge banked
  (`grep -rho '"label": "[A-Z_]*"' <workspace>/data | sort | uniq -c`), and `cmp` of `trace.json` and of
  `derived.json` between the two workspaces.
- **Stops (exactly these):**
  1. the child exits non-zero;
  2. the ledger holds no `send_waiting` line;
  3. no wait whose `node` is not `backend_cell` names a `backend_cell` hold;
  4. the run's last `run_phase` line does not stop `spend_budget`;
  5. the two workspaces differ in `trace.json` or in `derived.json` (a wait line carries fresh ids: one leaking
     into either file would read this leg MOVED on every later `--against`);
  6. the judge banks no `CORRECT` label (the door did not answer the grader).
  Report the reading that stopped you, with the cap, what it counted and the holds out as it moved.
- **Reported, never a stop** (the planner's readings at `23e4db010`, Windows, two workspaces, for comparison):
  exit 0; 858 ledger lines; **3 `send_waiting` lines**, at lines 744, 745 and 747, in round 2, each
  `node: simpleqa:grade`, `kind: judge`, waiting on two, two and one `backend_cell` holds of $0.019284 each;
  stop `spend_budget` at a cap of $0.23897, its words naming `simpleqa:grade … was not sent`; `bill.json`
  billed $0.23951 = cells $0.218 + sends $0.02151; 107 `CORRECT` labels; `trace.json`, `derived.json` and
  `bill.json` byte-equal across the two. Pin none of these in the rule. The same leg with
  `--hold-room --capped-lag=1` filed no wait (at `4af40f697`: 963 lines, cap $0.267896): do not reach for those.
- **Every existing rule stays green on the leg.** The planner ran every `INVARIANTS` rule (29 at `23e4db010`,
  `a_renamed_row_runs_its_member` among them) over the trial leg's data root: none yielded. The other journeys'
  facts were NOT run over it: the full gate at your tip is the proof. The likeliest red is
  `tests/journeys/test_landing.py`'s plan fact: this is the first ledger holding `send_waiting` lines and a
  judge's sends.

**Invariant `a_waiting_send_names_holds_that_were_open`** (`tests/journeys/served_leg.py`), read off each cycle's
own ledger lines raw (`ServedCycle.own`) and the book as written (`ServedCycle.book.holds`), never off a fold.
For each `send_waiting` line:
1. **It names what it waits on.** `waits_on` is not empty, and each entry's `hold_id` is a `hold` line of the
   book whose `node` and `bound` are the entry's `node` and `holds`.
2. **Each hold it names was open when it was filed.** No `token_usage` line whose `money` is a sent part of that
   `hold_id` stands before the wait on its ledger. Its docstring says what this reads: "open = not yet billed on
   this ledger; a hold released unbilled before the wait is not told (the book and the ledger share no order)".
   Compare no clock: `docs/developer/offline-run.md` holds none.
3. **Vacuity, on its own leg alone** (`leg.stores.root.projects_root.parent.parent.name == CAPPED_GRADED`, as
   `a_cost_no_bill_can_be_is_kept_unread` tells its leg): at least one wait whose `node` is not `backend_cell`
   names a `backend_cell` hold, else `held vacuously: no node's send waited on a cell's hold`. Off its leg it
   yields nothing where no wait is filed.
Feed `((FULL, CAPPED_GRADED),)`. Fact `test_a_waiting_send_names_holds_that_were_open`.
**It reads nothing of how a wait closes.** `SendWaiting` promises nothing about its close, and the fold's rule
(the oldest of a kind) is the guess r16f's first row replaces: a clause re-spelling it would pin the guess. "A
wait closes on a part of the hold it names" is r16f's judge's clause, once the record names that hold.
**The loss it is admitted for** (`tests/CLAUDE.md` § When a test exists): a wrong filed record. A `SendWaiting`
is the only record of why a capped run stands still; one naming a hold that was never out, or already answered,
files a reason the run never had, in every reader it is then given. No type, module check or gate check reads a
wait against the book; the leg is the lowest rung.
**Probes:** `git grep -cw CAPPED_GRADED -- scripts tests` 0 → 4 or more;
`git grep -c "Invariant(" -- tests/journeys/served_leg.py` 30 → 31; `git grep -c "def test_" -- tests/journeys/test_served_leg.py` +1.
**Stop-if:** a first-step Stop; an existing rule or another journey's fact reads red on the new leg (name it: do
not edit it); the new rule reads red at base (print the line: an engine finding the lander freezes); any
existing leg moves under `--against`.

## Rows to file (operator, 2026-12-16: both go to ONE code chain, **r16f**, which owns the `SendWaiting` record whole; your report carries them verbatim, and you build neither)
The row **No leg files a `SendWaiting`** is cut to its node-send half, which this chain closes. Under R16, for
**r16f** (WAITS-ON h16e landed; it also takes `r24f-2` link 2, the reader of `SendWaiting.waits_on` and R24's
`p_unread_fields` survivor, so one chain owns the record's shape, its close and its reader):
- "**A wait closes on a sibling's answer, never knowingly its own**: `domain/cycle_state.py::CycleState.feed`
  (`:580-586`) closes the oldest `SendWaiting` of a kind at the next answered part of that kind, whoever sent
  it; `spend_book.py::file_wait` mints a `send_id` no hold carries. On `potter/capped-graded` all three waits
  close on another waiter's answer (h16e's trial at `23e4db010`, each wait's asking task logged beside the hold
  that task then filed). **Root, as the planner believes it:** the wait names the hold its send then takes, and
  closes on that hold. **r16f's planner decides:** (a) the id's path: `room` never calls `hold`, it returns
  `told`, and the hold is taken later by `admitted(...)` in its caller, so the id travels `room` → its two
  callers → `admitted` → `SpendBook.hold`; (b) the close of a wait whose first attempt is released unbilled
  (one `told` spans every attempt of a send, each attempt its own hold), and of one refused before any hold
  (this leg's stop is a judge's send never sent); (c) whether a wait closes at its hold's filing (admitted) or
  at its first bill (answered): a send in flight is no longer waiting; (d) the row below first, since a phase's
  wait has no send and no hold to name. **File set, by def:** `domain/records/money.py::SendWaiting`;
  `infrastructure/llm/spend_book.py::file_wait`, `::room`, `::admitted`, `::SpendBook.hold`; `room`'s two
  callers (`infrastructure/llm/openai_compat.py:375`, `infrastructure/backend.py:385`);
  `domain/cycle_state.py::CycleState.feed`'s three wait arms and `CycleState.waiting`. **Keys:** the field is
  renamed for what it then holds (`send_id` → the hold's id), so the ledger record's shape moves: L, one step in
  `application/maintenance/steps.py::STEPS` renaming the key on each `send_waiting` line; a line written before
  it names no hold, so it closes at its round's close or its run's stop, where today it closes at the next part
  of its kind. Kept as `send_id` with the hold's id in it, no key would move, and the name would lie. P moves
  only at the reader's link. **Re-test:** `a_waiting_send_names_holds_that_were_open` gains the clause "each
  wait a hold closes is closed by the hold it names", green on `potter/capped-graded`; r16f's judge adds it."
- "**`_ScoringPhase.wait`'s stall branch is entered by none of the six legs instrumented** (L4, forks,
  crossover, resumed: not instrumented). The branch is `application/scoring/turns.py:599-618`: its `file_wait`,
  its `until_moved` poll, `_ScoringPhase.waited`. The legs: `potter/capped`, `levi/capped`, `gepa/capped`, a
  pressed billed capo run, `potter/capped-room` with a cell failed once, `potter/capped-graded`. By reading, it
  needs a hold open under the run's job that is no call of the phase, while the phase has none out: a book
  counts only holds under its own job (`spend_book.py::SpendBook._holds_out`); a phase's exit lands every call
  (`turns.py::phase_exit`); a judge's send runs inside its cell's task, so its cell is a call out; an optimizer
  call is sent between phases; an enclosing level refuses, never waits (`SpendBook._reading`). **Root, as the
  planner believes it: delete the branch** (the `RuntimeError` "scoring phase stalled" stays, alone), with
  `_ScoringPhase.waited` and the phase's clause in `SendWaiting`'s and `room`'s docstrings and in
  `infrastructure/llm/CLAUDE.md`. **r16f's first step** counts the branch's entries over the whole offline run,
  the nested entry included; one entry names its sender, and then that sender is the leg to add, not the
  deletion. **Re-test:** `git grep -c "self.waited" -- promptpotter/application/scoring/turns.py` prints
  nothing, every leg UNMOVED."

## Not in this chain (each said in the report, none built)
- **The two rows above:** r16f's. You build no scenario for the stall and add no engine code to make one.
- **`r16b2`'s row "A judge's send parks its cell in `running`".** Your leg is the first graded capped leg, so
  that row's re-test has a home; you write no rule for it.
- **What a surface serves of a wait.** No surface reads `CycleState.waiting` yet: the reader (`r24f-2` link 2)
  moves into r16f.

## Order and refs
One link, one commit on `arc/h16e`. Stopped on its first step, it leaves no commit: the stopped diff rides the
report branch as `h16e/link1-stopped.patch`.

## Lander's checks (on the desk; never the runner's)
1. `git diff --stat <BASE> <arc> -- promptpotter webapp examples docs CHANGELOG.md` is empty.
2. `git diff <BASE> <arc> -- scripts/offline_run.py tests/journeys` shows only the hunks named above, each an
   added line or block; `l4_world` and `capping` and their callers are byte-for-byte.
3. `gate.py --py --web --against <BASE>`: every existing leg `UNMOVED; derived UNMOVED`, `potter/capped-graded`
   a `new leg`, `journeys` green.
4. The report's `offline-run.md` row and ledger lines filed; BASELINE and generated files regenerated after the
   cherry-pick.
5. **h16e lands before r16e**, if both report. r16e's file set holds `scoring/sample_measurement.py`, where the
   judge's send runs, and `domain/spend.py`; this is the first leg through that path. Landed first, the leg is
   r16e's base: r16e's `--against` then names `potter/capped-graded` if it moves, and its report says why.
   Landed second, the leg could file no wait, or stop elsewhere, on a clean merge with nothing to read it against.

## Report (`report.md` on `out/h16e-report`, common.md's form)
**First line, each item `done` or `NOT DONE: <why>`:** (1) base sha and the WAITS-ON checks; (2) the first step:
every reading § Link 1 asks you to print, each Stop read; (3) every existing rule and the other journeys green on
the leg; (4) the new rule green, or its red line verbatim; (5) the knob's default-off read and
`--against <BASE>`: every existing leg UNMOVED, digests unmoved; (6) the full gate.
**Then the lander's lines, verbatim:**
- one `docs/developer/offline-run.md` table row for `potter/capped-graded/`, to go after the
  `potter/capped-room-apart/` row: what it is (`potter/capped/` under one `simpleqa` judge the world answers
  CORRECT), and its `fails unless` (the rule above, by name);
- the ledger, § R16: the row **No leg files a `SendWaiting`** closed (its node-send half is this leg; its other
  half is r16f's second row), and § Rows to file's two rows verbatim, each updated with what your build read;
  `r24f-2` link 2 moves to r16f; r16b2's judge row gains this leg's name in its re-test;
- a row to file under R30: "**The grader's call is answered beside `ByCallIdentity`, uncaptured**
  (`scripts/offline_world.py`, h16e's wrapper): a second 'whose call is this' beside
  `ByCallIdentity._text_node`, its request in no `requests/` file. Root: the grader is a `prefixes` row of
  `ByCallIdentity`, captured as every call is. Re-test: `potter/capped-graded/requests/` holds a grader's
  request, and `--against` reads it.";
- for the lander, once the judges unfreeze: add `(FULL, CAPPED_GRADED)` to `served_leg.py::_BILLED`. This is
  the first leg whose bill holds a judge's sends; `a_bill_is_what_its_world_answered` runs over it (a rule every
  leg is held to) but no bill rule is fed by it, and the wave rule forbids re-pointing `_BILLED` here;
- for r16f's planner, not a ledger row: "a `send_waiting` line carries no `round`";
- CHANGELOG: none; the BASELINE raise (`test_lines`, `test_facts` +1) and its admitted loss.
Then: the commit, +added / −deleted in `scripts/` and `tests/`, `test_lines` and `test_facts` before → after, the
new leg's wall, probes before → after; each smell in a file you own, fixed there, and each elsewhere as one line
(`file:line`, symptom, suspected root).

## CHANGELOG
None: no user-visible change. You do not edit `CHANGELOG.md`; say "none" in the report.
