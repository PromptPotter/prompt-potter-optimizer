# h21: an authored arm that EDITS is measured, judged by a leg and an invariant the code chain (r21) never wrote

## House rules
**Model: Sonnet.** **BASE: <BASE>** (the orchestrator fills it: release/next after h29 and h31e landed). Every `file:line`
and count below was read at `cc20e96e4`: recount each at your base, and cite ledger rows by their bold title.
`briefs/common.md` binds you; where it differs, this brief wins. **It differs:** (1) you file NO ledger row; what you cannot
close stops and is said in the report; (2) no xdist, no WSL gate; the co-author line names the model you run as.
**This is a holdout chain** (`tests/CLAUDE.md` § The holdout): it writes the judge of r21 and edits no file under
`promptpotter/`, `webapp/` or `examples/`. r21 (`r21-one-typed-node-document.md`) is the code it judges and is never edited
here.
**NOT LANDED:** `git log --oneline --grep "h21" origin/release/next` prints nothing.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/h21 <BASE>`; if `origin/wip/h21` exists, continue from it
(common.md § successor).
**WAITS-ON (content checks on your base; a false one stops you):**
- h29 and h31e landed (they edit the same judge files): `git log --oneline --grep "h29" origin/release/next` and
  `--grep "h31e"` each print at least one line.
- the judge's shape stands: `git grep -c "def banked_answer_applied" -- tests/journeys/served_leg.py` prints 1 and
  `git grep -c "def run_banked_arms" -- scripts/offline_run.py` prints 1 (recount their line numbers below at your base).

**ROOT:** the judge of one behaviour no leg reaches: an authored arm (`SubmitArmsPayload(arms=[SubmittedArm(...)])`) that
EDITS a prompt field or an overlay key is measured as written. **ROWS IT DISSOLVES:** none (a holdout dissolves no ledger
row; it is the judge `code-debt-cleanup.md` § R21 links 2, 3, 4 and 7 and the roadmap fork **R21 — an authored arm cannot
reach `l1_generate.answer_format`** (`roadmap.md:55`, its Re-test: "an arm editing it measures") are measured against).
**FILE SET (every file this chain may edit; any other is a cut):**
- `scripts/offline_run.py`: `Leg` rows in `potter_legs` (`:2700–2740`), their name constants beside `BANKED_ARMS` (`:341`),
  their knobs (`parser`'s flag table, `:2850–2862`, and the dispatch at `:2880–2893`) and the `run_*` functions beside
  `run_banked_arms` (`:1411`) and `run_l4` (`:1484`). Nothing else in the file.
- `scripts/offline_world.py` only for a stand-in answer the new legs need (expected: none).
- `tests/journeys/served_leg.py` (two `Invariant` functions and their rows in `INVARIANTS`, `:887–911`, and the `offline_run`
  import list, `:16–38`) and `tests/journeys/test_served_leg.py` (one `_held(...)` fact per invariant, as `:96`'s).
- `docs/developer/offline-run.md`: one table row per new leg (the table at `:50–60` lists every leg; a leg with no row is
  an undocumented leg, in the commit of the leg it describes).
**THE BAR:** readability first. Every decision is made below; where the tree contradicts one, stop and say which, never
redesign. **No paid call.**

## Why a holdout is needed
No leg presses an authored arm that EDITS anything: the one press is `SubmitArmsPayload(..., keep=[0])` (`run_banked_arms`,
`offline_run.py:1425`, leg `potter/banked-arms`); the one overlay leg is a campaign's start overlay (`CRITERIA`, `:1450`);
`tests/journeys/served_leg.py::INVARIANTS` (`:887–911`) holds none for an arm's edit (`banked_answer_applied` `:667` reads
only that a banked answer was acked). So r21's links 2 (the typed layer a `SubmittedArm.pipeline_overlay` parses through), 4
(the overlay's output contract) and 7 (an outer's `answer_format`) are judged by NONE at base.

## What the judge can read (decided by reading, so no option is left)
`ServedLeg` (`served_leg.py:225`) reads a leg's STORES: every cycle's ledger lines (`ServedCycle.own`, an L4 outer's inner
cycles included), the account's command log, the archive (`MEASUREMENTS_DIR`: `configs/<key>.json`, `cells/<key>.jsonl`). It
holds NO request trace (`git grep -c requests -- tests/journeys/served_leg.py` prints nothing: requests are `equals-main`'s). So
both invariants read **ledger lines and archive rows**, never requests:
- the round's banked answer: a `round_proposed` line (`records/rounds.py:105`: `proposals: list[Proposal]`, `submitted`,
  `command_id`), each proposal's `overlay`, `validation_failures` and `individual` (`domain/arms.py:99`);
- the arm's measured half: its `arm` records (`records/rounds.py:129`) and the `sample_scored` lines of its cells, as
  `closed_as_lined` (`served_leg.py`) already pairs them; the archive config the arm sent under (`node_configs`);
- the inner half of an L4 leg: the inner cycles' own `cycle_start` lines (`CycleStart`, `records/lineage.py`).

## Legs and invariants
1. **Leg 1, GREEN at base: `AUTHORED_ARM = "authored-arm"`.** `Leg("potter", AUTHORED_ARM, ("--authored-arm",), "an arm the
   operator wrote")`, a flag `--authored-arm` (store_true) and `run_authored_arm(workspace, *, rows)`: `run_banked_arms`'s
   first half exactly (`reviewed_world`, `run_campaign(..., step_rounds=0, ...)` to the origin's pause, `origin = session.hop`),
   then ONE resume in this process, with a sibling task that polls `leg_ledger_path(workspace)`'s last line with `at_gate`
   (`:1244`) and files the press by `_pressed(stores, SubmitArmsPayload(campaign_id=origin.campaign_id,
   cycle_id=origin.cycle_id, arms=[SubmittedArm(prompt_fields={"llm_only": {"instruction": AUTHORED_TEXT}},
   pipeline_overlay={"llm_only": {"temperature": 0.2}}, changes_description="the operator's arm")]))` (`command_payloads.py:233–262`;
   the offline world's `llm_only` declares `temperature` and the prompt fields, `offline_world.py:307`), then
   `banked(stores, session, result, harness, workspace, name=AUTHORED_ARM, bench_trigger="at_end")`. `AUTHORED_TEXT` is one
   unique sentinel sentence no template, origin or answer holds (grep it before use). **Invariant `authored_arm_applied`,
   registered on `((FULL, AUTHORED_ARM),)`**: the round whose `round_proposed` reads `submitted` holds a proposal with
   `validation_failures == []`, `overlay == {"llm_only": {"temperature": 0.2}}` and `AUTHORED_TEXT` inside
   `json.dumps(proposal["individual"])`; that arm reaches a measured end (its `arm` record is not `invalid`, and at least one
   `sample_scored` line carries its key); and the archive holds a `configs/*.json` whose `node_configs` last call has
   `temperature == 0.2`, with a `cells/<key>.jsonl` under that key. It yields one sentence per violation, as its neighbours do.
2. **Leg 2, RED at base: `f"{L4}-authored"`.** `Leg("potter", f"{L4}-authored", (f"--l4={L4_PIN}", "--authored-outer"), "an L4
   outer's authored arm")`, a flag `--authored-outer` (store_true) read by `run_l4` (`:1484`) as a parameter
   `authored: bool = False`. With it, `run_l4` lays `opt["arm_gate"] = "review"` beside its other `opt.update(...)` lines
   (`:1498–1500`), launches to the outer's origin pause (`step_rounds=0`) and resumes to round 1's gate with the same press
   task as leg 1, pressing `SubmitArmsPayload(arms=[SubmittedArm(prompt_fields={"l1_generate": {"answer_format":
   AUTHORED_TEXT}}, changes_description="the operator's arm")])`; the world answers the outer's L1 as it does in `l4-pin`
   (`arm_gate: review` runs the proposers first, so no stand-in is new). The shared part of `run_l4`'s world build is one
   helper both modes call, never a second copy. **Invariant `authored_arm_measured_inner`, registered on `((FULL,
   f"{L4}-authored"),)`**: the outer's submitted round holds a proposal with `validation_failures == []` and `AUTHORED_TEXT` in
   its `individual`; that arm reaches a measured end; and some INNER cycle's `cycle_start` line lays `AUTHORED_TEXT` under
   `optimization.nodes.l1_generate.config.answer_format` (the arm's edit laid last over the cell, `spawn.py::arm_layer`). **RED at
   base**: the arm's proposal carries a `validation_failures` row `unknown_param` (`children.py::_off_carrier`) because the
   outer's synthesized `prompt_info.fields` omits `answer_format` (`domain/l4/cells.py:77,221–231`): print the invariant's
   base verdict in your report and it must name the proposal's `unknown_param`, never another failure (a leg that reds for a
   crash is not this judge).
**Why leg 2 is feasible (settled by reading; the fallback below is only for a read that proves wrong at the run):**
`arm_gate` is an ordinary outer campaign knob (`campaign_config.py:178`, `ArmGateMode = off | review | author`;
`defaults.yaml:26` is `off`, which is all `L4_PIN`'s fixture ever used it as); `run_l4` builds the outer's config from the
dataset block and already overwrites `optimization.budget`/`determinism`/`nodes` the same way; the inner seats run
`arm_gate: off` whatever the outer holds (`inner/tasks.py:148`'s last `Layer("seat", ...)`), so a gated outer never gates an
inner cell; `reviewed_world`, `at_gate` and `_pressed` are the machinery leg 1 uses. `author` is NOT used: its roster closure
refuses members reading parts before any member writes them (`optimizer_manifest.py:1040–1056`).
**Stop-if (leg 2 only):** after two attempts the L4 outer still does not hold at round 1's gate, or the press is refused for
any reason but the `unknown_param` above. **Then leg 2 is DROPPED, leg 1 lands alone, and the report says so first:** r21's
proof of its link 7 is ONE new edge fact in `tests/edges/test_inner_tasks.py` that r21's brief names (§ Link 7's Probes), which
the orchestrator tells r21's runner; you edit no `tests/edges` file.

## Order
1. Commit A: leg 1 + `authored_arm_applied` + its fact in `test_served_leg.py` + its `offline-run.md` row. Gate:
   `python scripts/gate.py --changed`, then the offline run for this leg and `journeys` (print the verdict of
   `authored_arm_applied` at BASE: it must be GREEN, since the behaviour exists at base). Push `arc/h21` to `origin/wip/h21`. It lands
   on release/next first.
2. Commit B, on a branch cut from that landing: leg 2 + `authored_arm_measured_inner` + its fact + its row. It is RED at base
   by design and must stay red for the `unknown_param` reason only: the gate's every other check green, the offline run's
   other legs green. **Push it to `origin/scn/r21`** (never to release/next): r21 bases on that branch.
3. The lander checks `git diff --stat <BASE> origin/scn/r21 -- ':!tests/journeys' ':!scripts/offline_run.py'
   ':!scripts/offline_world.py' ':!docs/developer/offline-run.md'` is empty, and, after r21, `git diff <scn/r21> <r21's arc>
   -- tests/journeys scripts/offline_run.py scripts/offline_world.py` is empty (r21 left every hunk byte-for-byte).

## Probes (before → after, each with its command)
- `git grep -c "authored_arm_applied\|authored_arm_measured_inner" -- tests/journeys`: 0 → 4 (each name in `served_leg.py`
  and `test_served_leg.py`), or 0 → 2 where leg 2 was dropped.
- `git grep -c "AUTHORED_ARM" -- scripts/offline_run.py`: 0 → ≥4 (constant, leg row, flag dispatch, function).
- `git diff --name-only <BASE> HEAD` lists only the file set above.
- the offline run's leg count: before → after (print `potter/authored-arm` and, if kept, `potter/l4-authored` in its leg list).

## Not in this chain
- r21's code (`promptpotter/`, `webapp/`): never edited here.
- A request-level proof (`equals-main` reads requests; a new leg has no baseline in main, so its requests are read by the
  next landing's `equals-main`, not this one).
- Any change to an existing leg, knob default or invariant (h29's and h31e's rows stand).

## Shared with running chains
**Filled by the orchestrator.** Known at planning: h29 and h31e edit `scripts/offline_run.py`, `scripts/offline_world.py`,
`tests/journeys/served_leg.py` and `test_served_leg.py` (this chain runs after both); r21 edits none of them; both
regenerate nothing (`behaviour_keys.json`, `estimator_corpus.json` are the code chains').

## Report
**First line, each item `done` or `NOT DONE: <why>`:** (1) leg 1 landed green at base with its verdict printed; (2) leg 2 red
at base for `unknown_param` with the invariant's message printed, or DROPPED and why; (3) `scn/r21` pushed (or not, with the
reason). Then: the base sha; per commit the probes before → after with the command; the files touched
(`git diff --shortstat <BASE> HEAD` as +added / −deleted); the leg's wall time in the offline run; each smell you saw in a
file you own, fixed there, and each in a file you do not own as one line (a file and a grep), never a ledger row.

## CHANGELOG
None: no user-visible change (a test leg and its invariant).
