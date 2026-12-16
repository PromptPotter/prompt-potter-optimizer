# h21b: the holdout r21b meets: an edit its inner seat refuses banks its cell, named; an operator's refusal at a seat stops the outer

## House rules
**Model: Opus** (two legs, two rules; a third only if its world is reachable). **BASE: `<BASE>`** = the sha `git
rev-parse origin/release/next` prints after a fresh fetch (`6638a4e28` or later: r16e link A landed); record it
and use the sha everywhere. Sites in `scripts/offline_run.py` and `tests/journeys/served_leg.py` are cited by
def; every other `file:line` was read at `6638a4e28`: recount each at your base. `briefs/common.md` binds you;
where it differs this brief wins. **It differs:**
1. This is a HOLDOUT chain (`tests/CLAUDE.md` § The holdout). You write legs, their flags, rules and one fact per
   rule. You edit **no file under `promptpotter/`, `webapp/` or `examples/`**.
2. `CHANGELOG.md`, `docs/specs/code-debt-cleanup.md` and `docs/developer/offline-run.md` are the lander's: their
   lines ride your report, verbatim.
3. No paid call; no key moves (`git diff <BASE> -- promptpotter/infrastructure/landing_key.json
   promptpotter/assets/behaviour_keys.json` empty); no existing leg's decisions, requests or derived lines move.
4. **Your commits are RED at base by design** and land nowhere: the lander freezes your tip onto `scn/r21b`, the
   base of code chain r21b, which turns them green. You may not push `scn/`.
5. `--against <REV>` builds the base's legs itself: no `/tmp/base` worktree, whatever `common.md` § Proof says.
6. **Judges add, never edit:** new defs, and rows appended at the END of each registry (`potter_legs`' list,
   `leg_flags`' own list, `INVARIANTS`, the facts file). No existing line moves. **Every `l4_world(` call you
   write passes every keyword its signature holds at your base** (`rows=`, `gated=`, and `origin_only=False`
   where a landed chain has added it: read the signature first).
7. **Each leg carries its member on its OWN flag, as `--l4-forked` does, and passes no `--l4`:**
   `scripts/offline_run.py::run_child_leg` is one `if/elif` chain and `elif args.l4:` would take the leg first
   and build a plain L4 run under its name. Your `elif` branches go **directly above the chain's final `else:`**
   (that is its end for a judge: say so in the report).
8. **A leg's process never exits 1 for the refusal it is built to show:** a leg that dies takes potter's whole
   entry down. Where the run ends refused, the builder files that ending as its `READ` (as `run_one`'s
   `renamed_rows` ending does) and the rule reads it.

**NOT LANDED:** `git grep -c "l4-edit-refused" origin/release/next -- scripts/offline_run.py` and `git grep -c
"an_arm_its_seat_refuses_banks" origin/release/next -- tests/journeys/served_leg.py` both print nothing.
Otherwise stop.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/h21b <BASE>`; if `origin/wip/h21b` exists, continue
from it (`common.md` § successor). Push only `wip/h21b`, `arc/h21b`, `out/h21b-report`. Commit as soon as your
first edit compiles, push `wip/h21b` after every commit, and a `wip:` commit at least every ~20 minutes. No
xdist, no WSL gate.
**WAITS-ON (content checks at `<BASE>`; a false one stops the chain, reported):**
- r21b NOT landed: `git grep -c 'code != "optimizer_overlay"' -- promptpotter` prints 1 (file). It prints
  nothing: the legs are then green at base and land as a green holdout; say so, build them all the same.
- The authored outer stands: `git grep -c "def run_authored_outer" -- scripts/offline_run.py` prints 1.
It waits on no judge chain and runs beside any chain (append sites only): where another judge's appends stand
beside yours, the lander merges them.

**ROOT IT JUDGES: R21** · *One typed node document, parsed layer by layer*: its row **An inner seat's selection
refusal is typed the operator's** (`docs/specs/code-debt-cleanup.md` § R21). Code chain **r21b** (WAITS-ON this
chain frozen as `scn/r21b`, by content; dispatched after r16e2 lands) turns the legs green: the arm is its own
layer, the selection raises its refusal as the optimizer's with what refused it, the seat's catch holds that type
alone, and an operator's refusal leaving a seat stops the outer.
**FILE SET (every file you may edit; any other is a cut):**
- `scripts/offline_run.py`: ADDED defs (the legs' names beside the other leg names; the builders; the new
  gate-loop def of link 2; the refused edit's value); `Leg` rows appended LAST in `potter_legs`' list; flags
  appended LAST in `leg_flags`' own list; `elif` branches directly above `run_child_leg`'s final `else:`.
  `run_l4`, `run_authored_outer`, `answer_gate`, `paused_origin`, `l4_world`, `mixed_panel` and `banked` are
  CALLED, never edited.
- `tests/journeys/served_leg.py`: the rule defs added, their imports of the leg names, and `Invariant` rows
  appended LAST in `INVARIANTS`.
- `tests/journeys/test_served_leg.py`: one fact per rule, appended last.
- `scripts/complexity_ledger.py::BASELINE` and every generated file you may regenerate on your own branch for your
  gates; the lander regenerates them and merges none of their hunks.
`scripts/offline_world.py`, `scripts/leg_store.py`, `scripts/gatehouse/*`, `scripts/gate.py`,
`tests/journeys/conftest.py`: not yours; a need there is a stop, named.

**Names (taken so they collide with nothing):** "refused arm" already names a head-to-head arm that minted no
campaign (`run_refused_arm`, `a_refused_arm_reads_by_its_key`, `command_reading.refused_arms`). Yours say
**edit** and **seat**: `L4_EDIT_REFUSED` = `potter/l4-edit-refused`, flag `--l4-edit-refused`, rule
`an_arm_its_seat_refuses_banks_its_cell_named`; `L4_SEAT_REFUSED` = `potter/l4-seat-refused`, flag
`--l4-seat-refused`, rule `a_seat_refusal_the_operator_owes_stops_the_outer`.

## Symptoms at BASE (the planner's trials, detached copies of `23e4db010` and `6638a4e28`, each its own repo and leg store, nothing committed)

Through `tests/edges/identity_world.py::inner_seat` (the seat's door as the spawn opens it, potter's seat):
1. An arm laying a string `layout`, an unknown config key or a lever the node does not hold on `l1_generate` is
   refused inside `inner/spawn.py::_open_seat` and banked `CellFaultError` whose whole text is
   **`optimizer_overlay: `**: the code and no fact. Its cause is `OperatorInputError`, told the arm's by
   `refused.code` alone.
2. The refusal is raised by the seat's own door (`_laid_seat` → `wiring.py::laid_session` →
   `pipeline_resolve.py::laid_config` → `optimizer_manifest.py::select_optimizer`), before any plan or mint: no
   inner campaign exists for that arm.
3. Under a sketch of r21b's fix the same arms bank `optimizer_overlay: refused=<the member's words>`, for example
   `optimizer_overlay: refused=l1_generate: its layout edit breaks ['l1_layout_unparseable']`, and a valid arm's
   seat keeps its cycle id and inner campaign id.
4. The same catch spans `resolve_cycle_plan` and `_continue_inner_campaign`, so an `optimizer_overlay` refusal
   the OPERATOR owes there (`initialization/mint.py::runnable_partition`, `:112`: a pool naming a pack the
   account does not hold, raised when the seat is PLANNED) is banked as the arm's fault and the outer runs on.
   Read on the code, not run. **Run by a stand-in** (an `OperatorInputError` raised in `_open_seat` below the
   catch, on the nested leg): `scoring/sample_measurement.py::measure_sample` files it as a degraded row, the
   outer's next round reads `[owner=l1] OperatorInputError: …` and runs on, exit 0; with that def handing it up
   (r21b's fix) the outer ends `input_refused`, "Input refused: …", and the leg's process exits 1 unless its
   builder files the ending.
5. **The fixture holds potter seats alone.** `mixed_panel` mixes BENCHMARKS, and the pin's panel lays
   `inner_nodes.potter` only: there is no seat on another optimizer to read.
**Link 1's red, run through the leg at `6638a4e28`** (the `l4-authored` builder with its gate-filed arm swapped,
in a scratch copy; `python scripts/offline_run.py --optimizer potter`):
6. An arm laying `l1_generate: {layout: "nope"}` never reaches a seat: the outer refuses it before a cell
   (`unknown_param`: that row's one lever on the outer's wire is `output_schema_field_names`).
7. **Two gate-filed arms the outer admits and every seat refuses:** `l1_critique: {layout: {thinking_style:
   ["no_such_panel"]}}` and `l1_generate: {output_schema_field_names: {nope: "x"}}`. Each of its three cells
   reads `ERR 'optimizer_overlay: '`, the arm reads `broken (scoring_error_abort) q3/3, 100% degraded
   (optimizer_overlay: )`, round 1 closes with both arms wholly unscoreable, round 2 is proposed and closed, and
   the run ends `SUCCESS · Nothing kept`. So clause 1 is RED at base and clauses 3 and 4 green, **by the gate
   route**. Not trialled: the scripted-reply route, the rule, the fact, the leg under its own flag, clause 2's
   read, link 2's worlds, any gate.

## Link 1 [RED at base]. An edit its seat refuses banks its cell, named, and the outer goes on

**The leg: `potter/l4-edit-refused`** (flag `("--l4-edit-refused", {"choices": (L4_PIN,)})`, `Leg("potter",
L4_EDIT_REFUSED's name, (f"--l4-edit-refused={L4_PIN}",), …)`). One arm of round 1 lays, on an inner row, a lever
value the OUTER admits and the inner seat's selection REFUSES (Symptom 7 names two that do; the rename on
`l1_generate` is the one to take). The run then goes on to its budget's end and
`banked` files it as every L4 leg's is.
**The arm's author, in this order (H: the wire carries no author, r21b's Symptom 8):**
1. **The search's own arm: a scripted outer L1 reply carrying the edit** (`Harness`'s script). This is the arm
   the rule is about.
2. Only if no scripted reply passes the outer's own validators with a refusable edit: **an arm filed at the gate**
   (a new builder shaped as `run_authored_outer`: `paused_origin`, then `answer_gate` with ONE `SubmittedArm`
   whose `pipeline_overlay` lays the edit). That arm is the OPERATOR's, and the report then says the rule is
   "frozen under r21b's Symptom 8, to flip when the wire carries its author".
**First step, before any rule (print it in the report):** at base, build the leg and read what happened to the
arm: which route, which edit, and the banked text. The planner's gate trials (§ Symptoms) say which edits the
outer convicts before a cell.
**The rule: `an_arm_its_seat_refuses_banks_its_cell_named`**, on that leg alone (return at once on any other),
reading only what is filed and served:
1. every cell of that arm is filed unscoreable, and its filed error text starts `optimizer_overlay: ` **and holds
   a fact after it** (a `name=value`, non-empty). **RED at base**: the text ends at the colon;
2. no inner campaign was minted for that arm: the outer cycle's inner tree holds no campaign whose spawn line
   names the arm's individual;
3. the outer did not stop on it: its run ended by its budget (no `input_refused`, no `optimizer_output_refused`,
   no exit code); round 1 closed with that arm's cells unscoreable, round 2 was proposed and closed, and the
   origin's cells keep their scores. (A round whose only arms are wholly unscoreable does close: Symptom 7.)
4. **potter seats only:** each potter seat of the panel holds one cell of that arm and each is the fault: none
   scored, none missing. The rule reads no seat of another optimizer.
Clauses 2 to 4 read green at base; clause 1 is what tells the fix. Yield each failing clause as its own line.
**Probes (before → after):** `git grep -c "L4_EDIT_REFUSED" -- scripts/offline_run.py` nothing → a count; `git grep
-c "an_arm_its_seat_refuses_banks_its_cell_named" -- tests/journeys/served_leg.py` nothing → `:2` or more.
**Proof:** `python scripts/gate.py --only offline-run` builds the leg; `--only journeys` prints the rule red on
clause 1 alone, with the filed text. Print it.
**Stop-if:** the leg's process exits 1; a clause other than 1 reads red at base (print it: it is a finding, and
the rule freezes only what you can state true of the fix); no edit exists that the outer admits and the inner
seat refuses by either route (report what convicted each); the arm's cells are filed under a text you cannot
read from a served or filed field (name the field you would need).

## Link 2 [RED at base]. An operator's refusal at a seat stops the outer, named

**The leg: `potter/l4-seat-refused`** (its own flag, as link 1's). A static fault never reaches a seat: the
outer's every init (launch and resume) plans EVERY seat unarmed (`wiring.py::session_bank` →
`inner/spawn.py::panel_rows`) and refuses first. **The door is the open arms gate:** in `answer_gate`'s shape the
resume has finished its init and waits for the press. A NEW gate-loop def (never `answer_gate` edited) breaks the
seat's instrument there, then presses. What a seat reads live after that: its bank rows (`_seat_rows`), the
manifests, the account's block packs (`mint.py:110`).
**Two worlds, in this order, each with the code it must raise:**
1. **The pool world** (judges both of r21b's hunks: the narrowed catch and the stop): the panel's inner pool
   names a block pack, removed from the account at the gate. The seat's plan refuses at `mint.py:112`:
   `OperatorInputError`, code **`optimizer_overlay`**.
2. **The shrunk bank, the fallback** (judges the stop alone): the inner bank's rows cut at the gate below what a
   round draws. The seat's plan refuses at `mint.py:108`: `OperatorInputError`, code
   **`search_split_below_round`**. At base it passes the catch and is filed a degraded row.
**The validity test, printed before any rule:** at base, the banked cell's cause type and its raise site. **The
world counts only if the cause is an `OperatorInputError` raised inside `_open_seat` before `run_job`.** A
`ConfigDriftError`, a `CampaignRefusedError`, or an inner run that itself ended `input_refused` is another door:
report it, never freeze it here.
**No world passes the test: stop link 2**, report each route and what was raised where, freeze link 1 alone, and
say in the report's first line that **r21b's link 2 is unjudged** (r21b then builds its link 1 alone).
**The rule: `a_seat_refusal_the_operator_owes_stops_the_outer`**, on that leg alone:
1. the outer's run ended `input_refused`, and its filed refusal names the code the world raised and what the
   operator must mend (the pack; the split);
2. no cell of the outer is filed unscoreable under that code, and none is a degraded row naming
   `OperatorInputError`. **RED at base**: the refusal is banked on each cell and the outer runs on to its budget.
The builder files the ending as its `READ` (house rule 8).
**Probes:** as link 1's, on `L4_SEAT_REFUSED` and the rule's name.
**Proof:** the rule red at base on both clauses, printed, with the validity test's two lines.

## Link 3 [only if reachable]. A refused steer stops its run under `optimizer_overlay`

r21b also moves a refused STEER's code (`payload_invalid` → `optimizer_overlay`, the stop
`optimizer_output_refused` unmoved; `optimizer_manifest.py::steered_selection`). No leg refuses a steer today.
**First step:** find a steer its writer's bounding admits (`bounded_steer`) and the selection refuses, scripted on
a potter leg. **None exists: write no leg**, and say in the report that this move is unjudged and why (what
bounds every steer before the selection). One exists: `potter/steer-refused`, rule
`a_refused_steer_stops_under_its_code` (the run ended `optimizer_output_refused`; its filed refusal's code is
`optimizer_overlay`; RED at base on the code).

## Proof at the tip
`python scripts/gate.py --py --against <BASE>`: every existing leg `UNMOVED; derived UNMOVED`; each new leg prints
`no base` or no line (say which, per leg). `journeys` red on the new rules alone, each on the clause this brief
names. `git diff <BASE> -- promptpotter webapp examples` empty.

## Lander's checks
1. `git diff --stat <BASE> arc/h21b` names `scripts/offline_run.py`, `tests/journeys/served_leg.py`,
   `tests/journeys/test_served_leg.py` and generated files alone; no existing line of the three moves.
2. `scn/r21b` = release/next (r16e2 landed) + this tip. r21b's stub names the rules and legs as this report
   spells them, and drops its link 2 if this report says link 2 stopped.
3. `docs/developer/offline-run.md`: one row per leg, from the report, filed with r21b's landing.

## Report (`report.md` on `out/h21b-report`, at most 400 words, then appendices)
First line, a checklist, each `TAKEN` with its number or `STOPPED: <the stop-if>`: [base sha] [link 1's first
step: the route, the edit, the banked text] [link 1's rule, its lines at base] [link 2's validity test: the world,
the cause type, the raise site] [link 2's rule, its lines at base, or "r21b's link 2 is unjudged"] [link 3:
reachable or not, why] [`--against`: legs UNMOVED, count; each new leg's line] [keys unmoved] [the tip's diff].
Then: each commit, +added/−deleted in `scripts/` and `tests/`; `test_lines`, `test_facts` before → after, each
fact's admitted loss (a wrong record filed silently: an operator's fault banked on a candidate, a candidate's
failure banked with no cause).
Appendices: **the names** (each leg, flag, rule and fact, exactly as spelled: r21b's stub cites them);
**offline-run.md rows** (one per leg); **Symptoms** (`file:line`, symptom, suspected root).
