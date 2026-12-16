# h10d: the holdout r10e meets: an L4 outer over a potter whose rows are renamed is offered each row's lever, and a layout it lays there is judged at that row

## House rules
**Model: Opus** (one leg, one rule). **BASE: `<BASE>`** = the sha `git rev-parse origin/release/next` prints after a
fresh fetch, as it stands at dispatch (`527dfedba` or later: r10d and h10c landed); record it and use the sha
everywhere. Sites in `scripts/offline_run.py` and `tests/journeys/served_leg.py` are cited by def; every `file:line`
was read at `23e4db010`: recount each at your base. `briefs/common.md` binds you; where it differs this brief wins.
**It differs:**
1. This is a HOLDOUT chain (`tests/CLAUDE.md` § The holdout). You write one leg, its flag, one rule and its one
   fact. You edit **no file under `promptpotter/`, `webapp/`, `examples/` or `research/`**.
2. `CHANGELOG.md`, `docs/specs/code-debt-cleanup.md` and `docs/developer/offline-run.md` are the lander's: their
   lines ride your report, verbatim.
3. No paid call; no key moves (`git diff <BASE> -- promptpotter/infrastructure/landing_key.json
   promptpotter/assets/behaviour_keys.json` empty); no existing leg's decisions, requests or derived lines move.
4. **Your one commit is RED at base by design** and lands nowhere: the lander freezes it onto `scn/r10e`, the base
   of code chain r10e, which turns it green. You may not push `scn/`.
5. `--against <REV>` builds the base's legs itself: no `/tmp/base` worktree, whatever `common.md` § Proof says.
6. **You add defs and append rows; you edit no existing line.** No existing def of `scripts/offline_run.py` or
   `tests/journeys/served_leg.py` is edited, re-pointed or re-ordered: not `l4_world`, `run_l4`, `mixed_panel`,
   `lay_renamed_rows`, `answer_gate`, `paused_origin`, `banked`, `run_one`. Each registry takes one row at its END
   (§ File set). An edit to an existing line is a stop.
**Trialled by the planner** (§ Symptoms): the leg below, written as added defs in a scratch worktree of `23e4db010`
and run as one child process by hand, at base and under a sketch of r10e's fix; the sibling `--l4=smoke` leg at
base and under the sketch. **Not trialled:** the rule and its fact as code; the leg through the build's own door
(`offline_run.py`'s store) and `journeys`; how every other rule of `INVARIANTS` reads the new leg; any gate. Each
has a stop-if.

**NOT LANDED:** `git grep -c "l4_renamed_rows" origin/release/next -- scripts/offline_run.py` and `git grep -c
"an_outer_reads_a_renamed_rows_lever" origin/release/next -- tests/journeys/served_leg.py` both print nothing.
Otherwise stop.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/h10d <BASE>`; if `origin/wip/h10d` exists, continue from
it (`common.md` § successor). Push only `wip/h10d`, `arc/h10d`, `out/h10d-report`. Commit as soon as your first edit
compiles, push `wip/h10d` after every commit, and a `wip:` commit at least every ~20 minutes. No xdist, no WSL gate.
**WAITS-ON (content checks at `<BASE>`; a false one stops the chain, reported):**
- r10d landed: `git grep -c "NODE_LAYOUTS" -- promptpotter | wc -l` prints 0.
- h10c landed: `git grep -c "def lay_renamed_rows" -- scripts/offline_run.py` prints 1 and `git grep -c "ROW_RENAMES"
  -- scripts/offline_run.py` prints a count.
- r10e NOT landed: `git grep -c "def _lever" -- promptpotter/application/optimizers/potter/dispatch/l1_wire_schema.py`
  prints 1. It prints nothing: the leg is then green at base and lands as a green holdout; say so, build it all the
  same.
It waits on **no judge chain**. Other judges append beside you (h16d's legs, h21b's among them): the lander merges
the append sites. h21b's link 1 (`potter/l4-edit-refused`, an arm whose cells its seat refuses) is DROPPED (lead,
2026-12-16: r10e removes that state and lands before r21b): do not read that leg, do not align to it; this rule's
clause 4 stands as written. **`l4_world`'s signature is whatever your base holds**: read it (`git grep -n "def l4_world" --
scripts/offline_run.py`) and pass EVERY keyword it requires. At `23e4db010` they are `rows` and `gated`; a base
holding h16d's legs also requires `origin_only`, which you pass `False`. A call missing a required keyword broke a
freeze on 12-16.

**ROOT IT JUDGES: R10** · *An optimizer is a manifest of library members*: its row **An outer's layout edit of an
inner row is shaped and judged by that row's name** (`docs/specs/code-debt-cleanup.md` § R10). Code chain **r10e**
(WAITS-ON this chain frozen as `scn/r10e`, by content) turns the rule green: the cell optimizer states each
lever's wire schema as its member declares it, the outer reads it off the target node, and every proposal is
judged by the seat's own selection before a cell.
**FILE SET (every file you may edit; any other is a cut):**
- `scripts/offline_run.py`, ADDED lines only:
  - the leg's name `L4_RENAMED_ROWS` and the arm's layout `TWICE_PLACED`, beside `RENAMED_ROWS`'s block;
  - two defs, placed right after `run_l4_forked`: `renamed_inner_panel` and `run_l4_renamed_rows` (§ The link);
  - `potter_legs`: one `Leg` row appended LAST in the returned list, after whatever row your base holds last;
  - `leg_flags`: one flag row appended LAST in its returned list, after whatever row your base holds last;
  - `run_child_leg`: one `elif` branch appended as the LAST `elif` (right before the closing `else`, after
    `elif args.l4`). The flag is the leg's own (`--l4-renamed-rows`, `action: store_true`), never `--l4`: an `--l4` leg would be taken by `elif args.l4` first.
- `tests/journeys/served_leg.py`: one rule def added right before `class Invariant`, its two imports
  (`L4_RENAMED_ROWS`, `TWICE_PLACED`), and one `Invariant` row appended LAST in `INVARIANTS`.
- `tests/journeys/test_served_leg.py`: its one fact, appended last.
- `scripts/complexity_ledger.py::BASELINE` and every generated file you may regenerate on your own branch for your
  gates; the lander regenerates them and merges none of their hunks.
`scripts/offline_world.py`, `scripts/leg_store.py`, `scripts/gatehouse/*`, `scripts/gate.py`,
`tests/journeys/conftest.py`: not yours; an edit there is a stop.
**SHARED WITH RUNNING CHAINS: `scripts/offline_run.py` and `tests/journeys/served_leg.py`, by append site only**
(other judges append their own defs and rows; the lander merges the sites). No code chain holds a judge file.

## Symptoms at BASE (the planner's trials, scratch worktree of `23e4db010`, nothing committed)
1. **A seat runs a renamed potter by the panel alone.** With `potter-rows` laid at the leg's data root
   (`lay_renamed_rows`), the materialized panel naming it (`inner_campaign.optimization.optimizer: potter-rows`)
   and `inner_nodes` re-keyed under `potter-rows` by `ROW_RENAMES`, and the outer's `optimizer_narrowing` re-keyed
   by the same map, the `promptpotter-self/smoke` outer runs to its end at base: exit 0, `nothing_kept`, `banked`
   holds, 22 inner ledgers whose records name `gen`, `crit`, `elect` and the solver's `llm_only`. No library name.
2. **The outer is offered nothing on the renamed rows.** Its two `l1_generate` ledger lines past the origin render
   NO `PIPELINE PARAM CATALOGUE` panel, and its request's reply schema holds no `pipeline_overlay` field at all
   (a panel that renders nothing withdraws its field). The sibling `--l4=smoke` and `--l4=pin` legs render
   `PIPELINE PARAM CATALOGUE:` with the line `  l1_critique: layout`. Root:
   `dispatch/l1_wire_schema.py::_lever` reads `llm_nodes().get(node.name)`, the inner ROW name as a library name.
   Silent.
3. **A layout the operator lays on a renamed row is not judged.** An authored arm placing one panel in two
   regions, `pipeline_overlay: {crit: {layout: {problem_description: ["task_context"], persona:
   ["task_context"]}}}` (and, in a second run, one naming an unknown panel), filed at round 1's arms gate, is banked with
   `validation_failures: []`, reaches `measuring`, and its three cells each read `ERR 'optimizer_overlay: '`; the
   arm ends `cut`, `broken (scoring_error_abort)`, `100% degraded`. The inner seat refused it, below every failure
   channel; the proposal was never convicted. **A control, the same arm on the UNRENAMED `l1_critique.layout`
   (plain `smoke`, gated; run with the unknown-panel arm), reads the same at base:** potter's layout validator is called from its L1 parser alone,
   which an authored arm never passes. So clause 4 below is red at base on any row name; it holds that a layout
   laid on a row is judged where EVERY proposal passes, and r10e's brief takes that as its decision. Run the
   control once yourself and print its arm lines.
4. **Under the planner's sketch of r10e**, same leg: the catalogue renders `  crit: layout` in both lines, the
   reply schema offers `pipeline_overlay.crit.layout`, and the twice-placed arm is filed at `proposed` with one
   validation failure, axis `crit.layout`, reason `type_mismatch`; the readout says `never measured; refused
   before a cell`; no `ERR` cell. Exit 0. **The twice-placed arm is the leg's arm on purpose** (lead, 2026-12-16:
   no check moves from free to paid): no JSON Schema states "one panel, one region", so a fix that judged by the
   offered schema alone would leave it to the seat, paid.
5. **The sibling leg does not move under the sketch:** `--l4=smoke`, base beside sketch: `trace.json` equal, all 89
   request files byte-equal.
6. The world's outer never proposes a `pipeline_overlay` (`L1GenerateOutput_0.json`'s reply holds `null` for each
   variant, at base on the sibling too), so the proposal the rule judges is the operator's authored arm, the door
   `run_authored_outer` already uses.
7. Not read by the planner: how the seat datasets' own `optimization.nodes` (keyed `adaptive_queue`,
   `l1_generate`) read under `potter-rows`, a manifest holding no such row (its selection refuses an overlay node
   it does not declare). The leg ran, so something drops or replaces them. **A first-step print with a stop:**
   print the laid seat's `optimization.nodes` keys; if they still name a library row, say which code dropped it
   before the selection; a silent drop is a Symptom for r10e's lander, not yours to fix.

---

## The link: an L4 outer over renamed inner rows (RED at base by design)
**First step, your own trial at base:** Symptoms 1 to 3, by hand. Another reading stops the chain, reported.
**The decision.** One leg, `Leg("potter", L4_RENAMED_ROWS, ("--l4-renamed-rows",), "an L4 outer over inner rows
named apart from their members")`, `L4_RENAMED_ROWS = f"{L4}-renamed-rows"`, on member `L4_SMOKE`, run by:
- **`renamed_inner_panel(stores, dataset, config) -> CampaignConfig`**, one added def:
  - calls `lay_renamed_rows(config)` for the manifest it lays at the data root and drops the config it answers
    (the outer stays potter; say so in the def's docstring);
  - reads the panel `mixed_panel` materialized (`stores.tenant_datasets.materialized_panel_dir(dataset)`,
    `MATERIALIZED_PANEL_FILE`) and writes it back with `inner_campaign.optimization.optimizer:
    RENAMED_OPTIMIZER` and `inner_nodes: {RENAMED_OPTIMIZER: <potter's block, each row re-keyed by ROW_RENAMES>}`;
    no other value of the panel moves;
  - answers `config` with its `optimizer_narrowing` keys re-keyed by `ROW_RENAMES` (a name the map lacks,
    `checkin`, stays). Print both key lists.
- **`run_l4_renamed_rows(workspace, *, rows)`**, one added def, in `run_l4`'s authored form: `l4_world(workspace,
  L4_SMOKE, rows=rows, gated=True, …every other keyword its signature requires)`, then `renamed_inner_panel`,
  `paused_origin`, and `answer_gate` with `SubmittedArm(pipeline_overlay={"crit": {"layout":
  TWICE_PLACED}}, changes_description="the operator's arm")`, then `banked` as `run_l4` calls it. `TWICE_PLACED =
  {"problem_description": ["task_context"], "persona": ["task_context"]}`: one panel its member may place, in two
  of its regions (each name is legal alone; print that the member's `layout_spec` holds both regions and the
  panel; if it does not hold all three, STOP: the arm would be refused for a reason the offered schema states, and
  the rule could not tell the member's validator from a schema walk).
**The leg BUILDS at base** (Symptom 1: exit 0, a trace filed) **and a rule reads red.**
**The rule:** one invariant, `an_outer_reads_a_renamed_rows_lever` in `served_leg.py`, fed by `(FULL,
L4_RENAMED_ROWS)` alone (it returns at once off that leg, as `a_renamed_row_runs_its_member` does, by
`leg.stores.root.projects_root.parent.parent.name`), with its one `_held(otherwise_than_filed, rule)` fact. On the
leg's OUTER cycle it yields one line per breach:
1. **the run ended with no exit code** (the last `run_phase` stop, through `stop_reason_outcome`, as
   `a_renamed_row_runs_its_member` reads it). Where it yields, the rule yields that line alone.
2. **the inner ran the renamed rows:** the inner lines the outer cycle nests (the field `served_leg.py`'s cycle
   read names for an L4 outer's inner ledgers; read its docstring) name `gen` and `crit`, and no name `ROW_RENAMES`
   renamed. This holds the leg's own setup: an inner that ran `potter` would read clause 3 red for another reason.
3. **the outer is offered the lever on the row:** each `llm_call` line of node `l1_generate` past the origin
   (`cycle.own`, `record_type == "llm_call"`; the clause yields one line per call, naming the call) renders, in `payload.template_fields.problem_description`, a
   `PIPELINE PARAM CATALOGUE` panel holding a line that opens `  crit:` and lists `layout`, and no line opening
   `  l1_critique:`; and the same line's `payload.response_schema` offers `pipeline_overlay` a property `crit`
   holding `layout`, whose `problem_description` items enum is the panels its member may place (the
   member `ROW_RENAMES` maps to `crit`, read off `llm_nodes()` and its `layout_spec`; never a list written in the
   rule), so a lever offered from another member's layout reads red. First step for this clause: print that panel at base on the sibling `l4-pin` leg (it reads
   `  l1_critique: layout`) and on yours (no panel).
4. **the layout laid on the row is judged there, before a cell:** the arm whose `overlay` holds `crit.layout`
   (the outer ledger's `arm` lines, `state.overlay`) carries a `validation_failures` entry whose `axis` is
   `crit.layout` on every one of its lines, its `proposed` line among them, and no cell of that arm is filed (no
   cell line of the outer ledger names the arm's individual; read how `served_leg.py`'s cycle read serves an arm's
   cells and use that). Its reason is NOT read: which reason a breach files is r10e's to decide.
**The loss it holds** (`tests/CLAUDE.md` § When a test exists): an outer steering an inner optimizer whose rows an
operator renamed is offered none of its levers and searches a smaller space than it reports, with no error; and an
edit laid on such a row is paid for as a broken arm, never convicted (a wrong input enters a round's decision).
**RED at base on clauses 3 and 4, and no other clause, each line printed:** clause 3 (no catalogue line for
`crit`, no `crit` property in the reply schema) once per `l1_generate` call past the origin, and clause 4 (the arm files no failure and three cells). Clauses 1 and 2 read green. Every other rule reads green
on the leg or holds vacuously; every existing leg builds and reads UNMOVED; potter's entry files; the behaviour
keys file prints `unchanged`.
**What this rule cannot tell, said once in the report:** it judges what the outer is offered and what it convicts.
A fix that maps each inner row back to a library name and keeps the name-keyed reads would also read green; r10e's
probes hold the shape (`git grep -c "llm_nodes" -- promptpotter/application/optimizers/potter` 2 → nothing). And it holds two losses, not one: the offer on a renamed
row (R10 row 1), and an authored arm's lever judged before a cell, which is red at base on ANY row name.
**Stop-if.**
- The seat refuses the renamed panel, or the inner files a library name (clause 2 red at base): report the
  refusal's words and the laid seat's `optimization` block; lay the form the door accepts once; refused again:
  stop.
- The origin gate, the arms gate or `answer_gate` does not open on the renamed outer, or the gate refuses the arm
  at submission (an operator's refusal, no arm banked): STOP and report the refusal; never soften the arm into a
  valid layout (a valid layout reads the same judged or skipped).
- `build` does not file potter's entry with the leg in it, or another rule of `INVARIANTS` reads red on the new
  leg at base (its round 1 holds a broken arm, 100% degraded): report the rule and its line; never edit that rule.
  One that a leg knob of yours can satisfy without weakening clauses 3 and 4 is yours to satisfy once; a second
  stops the chain.
- Any wall in a file not yours: its traceback, sorted by owner (a stop if `offline_world.py`; r10e's if under
  `promptpotter/`, named).
**Proof.** `python scripts/gate.py --changed`: green but `journeys`' `an_outer_reads_a_renamed_rows_lever` on
`potter/l4-renamed-rows` (`offline-run` itself is green: the leg builds). `python scripts/gate.py --py --against
<BASE>` at the tip: every existing leg `UNMOVED; derived UNMOVED`; the new leg reads `no base`. One commit whose
subject names `h10d`; push `wip/h10d`, then `arc/h10d`, then `out/h10d-report`.

## Lander's checks (on the desk; never the runner's)
1. `git diff --stat <BASE> arc/h10d -- promptpotter webapp examples research scripts/offline_world.py
   scripts/leg_store.py scripts/gatehouse scripts/gate.py tests/journeys/conftest.py docs CHANGELOG.md` is empty;
   `git diff <BASE> arc/h10d -- scripts/offline_run.py tests/journeys` shows added lines only (no `-` line).
2. Every `l4_world(` call on `arc/h10d` passes each keyword the def requires at the freeze's base.
3. `gate.py --against <BASE>` on `arc/h10d`: every existing leg `UNMOVED; derived UNMOVED`; `journeys` is red on
   the rule's clauses 3 and 4, and no other clause.
4. Freeze: `scn/r10e` = release/next's tip plus `arc/h10d`'s commit, append sites merged by hand; nothing of this
   chain lands on release/next before r10e does. Append sites shared with h21b, merged by hand, both rows kept,
   h21b's first: (a) the leg-name constants block; (b) `potter_legs`' last rows; (c) `leg_flags`' last rows; (d)
   `run_child_leg`: BOTH chains' `elif`s sit directly above the final `else:`, order free, none above `elif
   args.l4`'s own line edited; (e) `served_leg.py`'s import tuple from `offline_run` (one line, both chains add
   names: the only true same-line conflict); (f) the rule defs right before `class Invariant`; (g) `INVARIANTS`'
   last rows; (h) `test_served_leg.py`'s last facts; (i) `complexity_ledger.py::BASELINE` (`test_lines`,
   `test_facts`: regenerated, never merged). BASELINE and every generated file regenerated on `scn/r10e`.
5. The ledger (R10): row 1's "judged by h10d" reads "judged by h10d, frozen as `scn/r10e`". No row is filed. The
   report's `offline-run.md` row is filed with r10e's landing.

## Report (`report.md` on `out/h10d-report`, common.md's form)
**First line, each item `done` or `NOT DONE: <why>`:** (1) base sha and `l4_world`'s signature there; (2) the
first-step reading; (3) the leg builds, its wall, and the rule's red lines at base (clauses 3 and 4, no other); (4) clause 2's inner node
names; (5) the catalogue panel on the sibling leg and on yours; (6) the arm's lines (`state`, `validation_failures`)
at base; (7) both key lists `renamed_inner_panel` printed; (8) `--against <BASE>` at the tip, the behaviour keys
`unchanged`. **Then the lander's lines, verbatim:** the `offline-run.md` table row for `potter/l4-renamed-rows`;
CHANGELOG: none; any BASELINE raise and its reason. Then the commit, +added / −deleted in `scripts/` and `tests/`,
`test_lines` and `test_facts` before → after (the one fact, its admitted loss named in the commit body).
**Symptoms** (`file:line`, symptom, suspected root): yours, Symptom 7's line among them.

## CHANGELOG
None: a leg, a rule and the judge's own script. You do not edit `CHANGELOG.md`; say "none".
