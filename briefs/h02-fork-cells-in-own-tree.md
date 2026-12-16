# h02: the holdout r02b meets: a fork of an L4 outer runs its cells in its own inner tree and writes nothing in its parent's

## House rules
**Model: Opus** (link 1 is a trial whose reading picks the door; the runner decides nothing else). **Untrialled; the
runner's first step.** Every reading below was READ off the code at base, never run: each link opens on a "first
step", your own trial at base in the cloud, printed, with its predicted reading and a stop-if.
**BASE: <BASE>** = `origin/release/next` = `838b8db73`. Every `file:line` below was read there; recount at your base.
`briefs/common.md` (`git show origin/brief/wave-5:briefs/common.md`) binds you; where it differs this brief wins.
**It differs:** this is a HOLDOUT chain (`tests/CLAUDE.md` § The holdout): you write scenarios, their knobs and
journeys facts; you edit **no file under `promptpotter/`, `webapp/` or `examples/`**; you edit neither `CHANGELOG.md`,
nor `docs/specs/code-debt-cleanup.md`, nor `docs/developer/offline-run.md`, nor `tests/CLAUDE.md` (the lander's, or
another chain's this wave: their lines ride your report, verbatim); no paid call; no landing key moves
(`git diff <BASE> -- promptpotter/infrastructure/landing_key.json` empty); `scripts/offline_world.py::WORLD` stays as
it is (no existing leg's decisions or requests move). `gate.py --against` takes a REVISION:
`python scripts/gate.py --py --web --against 838b8db73`. No xdist, no WSL gate. The co-author line names the model you
run as.
**NOT LANDED:** `git log --oneline --grep "h02" origin/release/next` prints nothing, and
`git grep -c "L4_FORKED" origin/release/next -- scripts/offline_run.py` prints nothing.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/h02 838b8db73`; if `origin/wip/h02` exists, continue from
it (common.md § successor).
**WAITS-ON (content checks at your base; a false one stops you):**
- `git grep -c "^async def run_l4\|^def l4_world\|^def edited_proposer\|^def forked_at_init\|^async def run_rebasing" -- scripts/offline_run.py` prints 5;
- `git grep -c "def retarget_inner_spawn\|def inner_spawn_of" -- promptpotter/application/session.py` prints 2;
- `git grep -c "def _reclaim_forks_partial\|def _forked_from\|def _ran_where" -- promptpotter/application/inner/spawn.py` prints 3
  (the base r02b removes: where any is gone, r02b landed and this chain is void: stop).
**Push:** `wip/h02` after every commit (a plain fast-forward) and a `wip:` commit at least every ~20 minutes of work;
commit as soon as your first edit compiles. At the end `arc/h02` (link 1: the leg), `arc/h02-2` (link 2 on top, cut
from its tip: the red fact; the lander freezes it) and `out/h02-report`. You may push only `claim/h02`, `wip/h02`,
`arc/h02`, `arc/h02-2` and `out/h02-report`: nothing else, ever.

**ROOT IT JUDGES:** **R02** · *An inner run differs from a run in values, never in mechanism*, its row 4 (**An L4
fork's inner tree is its process's, not a fact of the fork**), which the code chain `r02b` closes on this holdout.
R02 closes at r02 + h02 + r02b. The end state is decided (told to the operator, not asked): **a fork's cells run
fresh in its own inner tree; reused calls replay from the caches; existing forks' cells move at the landing by one
step.**
**FILE SET (every file you may edit; any other is a cut):** `scripts/offline_run.py`; `tests/journeys/test_fork_tree.py`
(NEW). `scripts/complexity_ledger.py::BASELINE` and every generated file you may regenerate on your own branch for
your gates: the lander regenerates them after the cherry-pick and merges none of their hunks, so they are no shared
file; a BASELINE raise names its reason in the report. `scripts/offline_world.py`, `scripts/leg_store.py`,
`tests/journeys/served_leg.py`, `tests/journeys/test_served_leg.py` and `tests/journeys/conftest.py` get NO edit: the
fact is a plain journeys fact over the leg's own dir (as `tests/journeys/test_resume.py` and `test_spend.py` are),
never an `INVARIANTS` row; an edit there is a defect unless a stop-if names it.
**SHARED WITH RUNNING CHAINS: `scripts/offline_run.py` alone**, with each of h16b (judge, base `origin/scn/r16`),
r30g (judge) and h24d (judge). Keep your hunks apart from theirs; every anchor is named by its def or row, find it at
your base:
- h16b edits `run_l4` and `l4_world` (signatures and bodies) and the `elif args.l4:` branch, and inserts after the
  `CAPPED_UNMEASURED` and `CAPPED_LAG` constants, the `FORKED_ORIGINS` constant, `run_forked_origins`, the
  `--authored-outer` and `--forked-origins` flags (its `--dropped-replayed` and `--arms-unread` are listed by hand,
  place unstated), the `f"{L4}-authored"` and `FORKED_ORIGINS` leg rows and the `elif args.forked_origins:` branch.
  **You touch neither `run_l4` nor `l4_world`** (call `l4_world` as it stands; raise the rounds on the config it
  returns).
- r30g's hunks are the derived-file machinery (`file_derived` and below) and the `seed-1` comment above the
  `RESUMED_EDITED` constant; it edits no knob of `run_one`.
- h24d inserts a constant after `WEB_USD`, a builder after `head_to_head_read`, a `Leg` row after `GATE_LOST`'s in
  `potter_legs`' first table, a flag after `("--gate-lost", ...)` and a branch before `elif args.banked_arms:`.
- Your insertion points: the constants after `L4_BENCHMARKS`; the builder between `run_l4`'s last line and
  `def run_terminal`; the flag after `("--child", {})` in `leg_flags()`; the branch before `elif args.rebase:`; the
  leg row after the `f"{CROSSED}-l2"` row.
Code chains r16, r10, r24d and r02 touch no file of yours. `tests/journeys/test_fork_tree.py` is yours alone: no
other chain creates or edits it.

## The end state, and how each clause is judged
| clause | judged by | at base |
|---|---|---|
| a fork's cells run in its own inner tree, so each is read where the cycle that bought it ran it, with no walk up the fork chain | link 2 clause (a) | RED (read off the code; untrialled) |
| a fork writes nothing in its parent's inner tree (no campaign added, resumed or deleted there) | link 2 clause (b) | RED (read off the code; untrialled) |
| reused calls replay from the caches | not judged apart (§ Not in this chain) | - |
| existing forks' cells move at the landing by one step | not a leg: a step home, r02b's (§ Not in this chain) | - |

## Symptoms at BASE (read off the code; the first steps re-read each by a run)
1. **A fork cut in its asker's process runs its cells in its PARENT's tree.** `session.py::inner_spawn_of` (`:276-293`)
   publishes `inside=(…, session.hop)` when the run's scope opens, before a divergence can move the cycle id;
   `initialization/open_cycle.py::close_init` (`:299-300`) then calls `session.py::retarget_inner_spawn` (`:303-311`),
   which moves `enclosing` (the asker) and never `inside` (the tree's owner). `inner/spawn.py::_seated` (`:170`),
   `_run_inner_campaign` (`:310`) and `run_inner_cycle` (`:340`) open `inner_tree(stores, ctx.inside[-1:])`: the
   parent's. The same fork resumed by a new run gets `inside` = its own hop and opens its own tree.
2. **A second walk finds them.** `spawn.py::_ran_where` (`:428-444`) reads a cell's inner run in its buyer's tree and,
   not finding it, walks `_forked_from` (`:422-425`) up the fork chain.
3. **A fork's cancelled fresh cell deletes, in its parent's tree, the campaign the fork itself minted there.**
   `spawn.py::_reclaim_forks_partial` (`:323-330`), run only under `if fresh and minted` (`:359-360`).
4. **No leg forks an L4 outer:** `run_one`'s `diverge` (`:783-793`) and `run_forked_origins` (`:1596`) run on
   `DATASET` alone; `run_l4` (`:1670`) and `run_authored_outer` (`:1560`) cut no fork.
5. **`edited_proposer` (`:547`) edits potter's manifest, which an L4 outer's inner seats also run.** Three readings,
   off the code, untrialled:
   - *The outer's origin should not move.* The edit (`:563`) is to `problem_description`, which is
     `domain/optimizer_template.py:21`'s `INJECTED_FIELD`; `domain/l4/cells.py::InnerCells.pipeline()` builds each
     outer node's start from the template's fields less the one carrying its injection slots (`:213-215`).
     `identity_moved` (`initialization/mint.py:305`, off `wiring.py::identity_layer`) is unread: `config_drift` is
     still possible through it.
   - *The divergence is the predicted fork.* The edit moves `selected.prompt_hashes()`, which
     `bench/resume.py::_stale_generation` reads; `resume_with_divergence_check` then calls `_branch`.
   - *A fork cell may resume its parent's inner run under the edited manifest.* An inner campaign id hashes the
     seat's pin and the arm's edits, never the manifest text (`spawn.py:129-132`,
     `optimizer_manifest.py::resolved_overrides`, `:1174-1183`). A fork cell whose id already stands in the parent's
     tree resumes that campaign under the edited manifest, and the inner run may itself halt as diverged. This is the
     row's own symptom ("resumes its parent's inner run"), reachable only where the outer's archive does not replay
     the cell first. **A fault on SOME fork cells from an inner run refusing to resume is printed with the inner
     campaign's id and tree: the row's symptom, not a stop, while link 2's clause (c) holds.**

## The rule every link is held to
- **No existing leg moves.** At the tip `python scripts/gate.py --py --web --against 838b8db73` reads every existing
  leg UNMOVED (decisions, requests, derived) and the new leg `no base`; `--digests` unmoved both sides. The sources of
  `scripts/offline_run.py` re-key every stored entry (`leg_store.py::reached_keys`), so every leg rebuilds once: the
  base cost of a holdout chain, not a move. **No act is added to an existing leg**; the act below is a NEW leg, its
  flag default-off.
- **Every existing `served_leg.py::INVARIANTS` rule runs over the new leg's data root too**
  (`tests/journeys/conftest.py::otherwise_than_filed` reads every root). Link 1's first step prints each rule's
  reading on it. A red line from an existing rule that names the fork's cycle or an inner campaign under the
  parent's inner tree is the SAME designed red (the borrowed tree, r02b's to turn): print it verbatim and list the rule
  in the report under "designed reds, existing rules". A red for any other reason is not this judge: stop the chain on
  the last green commit and report the line. **`ServedLeg.read`'s own assert (`served_leg.py:303`, "a cycle the leg
  ran, the tree does not serve") failing on the new leg's root for ANY reason stops the chain on the last green
  commit; print the served cycle count and the on-disk count.** It sits inside the one fixture every served rule
  reads, so tripped it errors every served fact on the frozen branch and r02b would gate blind: never a designed red.
- **A fact found GREEN at base is run RED once:** apply its falsifying edit to a file under `promptpotter/` in a
  throwaway `git worktree add` of your tip (never committed; `git diff --stat <BASE> HEAD -- promptpotter` stays
  empty), rebuild the leg, run the fact there, and print its red line beside the edit's `file:line`. A fact that stays
  green under its edit judges nothing: say so in the report and cut that clause.
- **A RED link's fact reads red at base for its designed reason alone:** print the red line verbatim. A crash, or a
  red on a clause the brief predicts green, is not this judge: stop that link and report the reading; never bend the
  rule to it.
- **A fact reads nothing r02b removes.** r02b deletes `SpawnedBy.cycle_id`, `_Hang.asker`, `_forked_from`,
  `_ran_where`'s walk, `retarget_inner_spawn` and `_reclaim_forks_partial`: no fact or builder imports or reads any of
  them, nor a spawn line's `cycle_id`. A fact reads ledger rows, `infrastructure/store/stores.py::inner_tree`, the
  campaign store and the trace files a leg writes.

---

## Link 1: the leg: an L4 outer forks in its asker's process, runs a round, pauses and is resumed (no fact yet)
**The decision:**
- **First step, the door's trial, yours, in the cloud, printed** (a throwaway script on a copy of the data root an
  `--l4` child builds, or the builder below run by hand):
  `dataset, config, harness, stores = l4_world(workspace, <member>, rows=rows, gated=False)`;
  the outer's rounds raised to `L4_FORKED_ROUNDS = 3` on `config` (never in `l4_world`); the outer launched with
  `step_rounds=1` and read `PAUSED` (as `run_one` does, `:751-:770`, its `rounds` checkout removed as `:769` does);
  then **door A**: `with edited_proposer(config):` `run_campaign(paused, stores=stores, readout_sink=print,
  budget=Budget(), mode=RunMode(on_divergence=OnDivergence.FORK))`, as `:783-:790`. **Predicted (unread):** the resume
  cuts a fork at run init and runs on in it (`forked_at_init(stores, paused, session.hop)` passes), each fork cell's
  inner campaign minted under `<home>/.inner/<campaign>~<PARENT cycle>/`. Print: the fork's cycle id, whether
  `forked_at_init` passed, the campaign ids under each cycle's inner tree, each fork-bought inner campaign's spawn
  line as filed (it shows which cycle asked: `retarget_inner_spawn`'s one call site is `close_init`, so a mid-run
  rebase may leave the asker unmoved too), each fork cell that faulted with its inner campaign's id and tree
  (Symptom 5's third reading), the end's stop reason, and `harness.llm.off_script()`.
- **Wall first:** run the trial on the `smoke` member (`L4_SMOKE`) before `pin`. `smoke` is taken only where all four
  hold: it forks; the fork closes two rounds of its own; link 2's clause (c) has its rows; and **the map on `smoke`
  shows fork-bought cells in the parent's tree before the pause and in the fork's own after it** (`smoke` runs one
  variant, `pin` three). Then the leg row reads `--l4-forked=smoke`; else `pin`. Say which in the report.
- **Where door A forks and runs on, door B is never built.** Where it does not (a `config_drift` or
  `ResumeDivergenceError` refusal, a cell fault on EVERY fork cell, an `off_script` stray): print the reading, then
  **door B, a rebase**, set exactly as `run_rebasing` sets it and nothing more: `knobs` `{"escalation": EVERY_L2,
  "pobb": {"stops_on": "off"}}` laid on the outer's `config` (its `optimization.nodes`, as `campaign_config`'s `knobs`
  lays them), the outer paused at round 1 (`step_rounds=1`), then `harness.llm.rebasing = True` and
  `run_campaign(paused, stores=stores, readout_sink=print, budget=Budget(), mode=RunMode(from_round=1))`.
  `run_rebasing` also gives its graph the rename lever (`router.backend.nodes = {"llm_only": RENAMING_NODE}` and
  `SCHEMA_RENAME_PARAM` in the family file's `llm_only`); an L4 outer's graph is `InnerCells.pipeline()` and holds no
  `llm_only`. **Where the fork needs a lever the outer's graph lacks** (no fork is cut, or
  `potter/escalation.py:229`'s unlock refuses), **stop**: never add a node, a lever or a family-file edit to the
  outer. **Neither door forks: stop the chain**, no commit; the report prints both readings (a finding for r02b's
  planner: no door reaches the row offline). Never a third door, never a world knob in `offline_world.py`.
- Constants after `L4_BENCHMARKS`: `L4_FORKED_RESUMED = f"{L4}-forked-resumed"`, `L4_FORKED_ROUNDS = 3`, each with one
  comment line saying what it is.
- Builder `async def run_l4_forked(workspace: Path, member: str, *, rows: int) -> None`, between `run_l4` and
  `run_terminal`, by the door the trial took:
  1. the world and the paused parent as the trial built them; **before the diverged resume**, read the parent's inner
     tree: `{campaign_id: the LINE COUNT of its cycles' ledgers, summed}` over
     `inner_tree(stores, (paused,)).campaigns` (`cycle_hops()` and each `layout(hop).ledger`), kept as `parent_inner`:
     counts only, never a ledger line (the leg's `READ`, `read.json`, is read by `leg_read` alone; check
     `git grep -n "READ\b\|leg_read(" -- scripts tests` shows no trace, derived or `--against` reader before you file
     cycle ids there; where one reads it, file the two ids under the canonical labels that reader uses);
  2. the forking resume, asked to pause at the boundary after the fork's FIRST own round (`step_rounds` is a COUNT
     past the round the resume enters: `jobs/launcher/admission.py::declare_round_allowance`, `:596-599`; whether a
     fork cut at init keeps that allowance is unread: print the round it paused after), its end read `PAUSED`; then
     `run_campaign(fork_hop, stores=stores, readout_sink=print, budget=Budget(), mode=RunMode())` OUTSIDE
     `edited_proposer`'s `with` only if the trial shows the fork resumes there without diverging again; otherwise
     inside it (print which and why). A second call is a new session (`inner_spawn_of` reads `session.hop`), which is
     what "a new process" is to the spawn context. **Fallback, stated:** where the fork does not end `PAUSED` on
     `step_rounds`, build the straight form instead (the forking resume run to its end, no second call, the constant
     and leg named `L4_FORKED = f"{L4}-forked"`): it still reads link 2's (a) and (b) red; say so in the report's
     first line;
  3. `forked_at_init(stores, paused, fork_hop)` (door A; door B: the like check that the parent ended `REBASED` and the
     fork closed a round of its own); `SystemExit` where the fork closed fewer than two rounds of its own;
  4. `banked(stores, session, result, harness, workspace, name=workspace.name, bench_trigger=config.bench_trigger)`
     for the fork's last session, then `file_read(workspace, parent=paused.cycle_id, fork=fork_hop.cycle_id,
     parent_inner=parent_inner, paused_after=<the fork round it paused after, or None>)`, then the `off_script` check
     as `:795`.
- Flag `("--l4-forked", {"choices": (L4_SMOKE, L4_PIN)})` after `("--child", {})` in `leg_flags()`; branch
  `elif args.l4_forked:` before `elif args.rebase:` in `run_child_leg`, calling
  `run_l4_forked(workspace, args.l4_forked, rows=args.rows)`; ONE leg row after `f"{CROSSED}-l2"`'s:
  `Leg("potter", L4_FORKED_RESUMED, (f"--l4-forked={<member>}",), "an L4 outer's fork, paused after a round and resumed")`.
- **First step, the existing rules' readings:** with the leg built, run `python scripts/gate.py --only journeys`
  and print every red line (§ The rule every link is held to decides each). **This step decides link 2's clauses
  first:** a clause of link 2 that an existing `INVARIANTS` rule already reads red on this leg for the borrowed tree
  is that rule's (one tier, never two) and is cut from link 2, named in the report.
**Probes:** `git grep -cw L4_FORKED_RESUMED -- scripts` 0 → ≥3;
`git diff --stat <BASE> HEAD -- promptpotter webapp examples` empty.
**Wall:** one L4 campaign of three outer rounds; the report prints the leg's wall beside `l4-pin`'s, both from
`walls.json`.
**Stop-if:** neither door forks (above); the fork closes fewer than two rounds of its own at three outer rounds (print
the stop reason; raise `L4_FORKED_ROUNDS` once, to 4, and stop if it still does); an existing leg moves under
`--against`; `off_script` strays under the door taken; `ServedLeg.read`'s assert trips on the leg's root. **The
builder forks only through `run_campaign`; it never calls `cut_run_fork`, `onto_fork`, `fork_cycle`, `_branch` or
`retarget_inner_spawn`, and never writes a ledger line, a cycle index or a file under `.inner/`.**

## Link 2: a fork's cells run in its own inner tree and write nothing in its parent's (RED at base, by design)
**The decision:** a new fact file `tests/journeys/test_fork_tree.py` (its docstring: "A fork of an L4 outer: where
its cells run") holding one fact, `test_a_forks_cells_run_in_its_own_inner_tree`, over `legs("potter",
L4_FORKED_RESUMED)`. It opens the leg's stores as `conftest.py::otherwise_than_filed` does (`PROMPTPOTTER_HOME` set to
`offline_run.py::data_root(workspace)` in a `pytest.MonkeyPatch.context()`, `build_stores(default_identity(),
root=Root.from_env())`), reads `parent`, `fork`, `parent_inner` from the leg's read file (the file `file_read` writes),
and holds:
- **(a) each cell is read where its buyer ran it.** For every `sample_scored` row on the fork's own ledger and on its
  parent's whose cell report names an inner campaign (`domain/l4/proxies.py::INNER_CAMPAIGN_KEY`, written at
  `inner/spawn.py:382`): the cycle that bought the row's answer (the row's own cycle where the row is not cached; for a
  cached row, the cycle `infrastructure/store/archive_queries.py::buying_cycle` (`:116`) names for its answer, the
  read `promptpotter/application/bench/node_context.py:392` uses) holds that campaign in ITS
  inner tree: `inner_tree(stores, (buyer,)).campaigns.load_campaign(id)` is not `None` and its `lifecycle_status` is
  not `deleted`. Yield the round, the cell, the campaign id, the buyer and the tree that does hold it. A buyer outside
  the leg's one outer campaign (the archive is filed by dataset), or none, fails `A BUYER OUTSIDE THE LEG`.
- **(b) the fork wrote nothing in its parent's tree.** The parent's inner tree read now, as the builder read it
  (`{campaign_id: ledger line count}`), equals the leg's `parent_inner`: no campaign added, none gone, no ledger grown.
- **(c) no proof unless it could trip:** the fork's own ledger holds at least one uncached row naming an inner campaign
  in each of its own rounds, at least one before its `PAUSED` stop and one after (the straight fallback: in each
  round); the parent's tree held at least one campaign at the cut (`parent_inner` non-empty). A leg that misses (c)
  fails `THE FORK RAN NO CELL OF ITS OWN`, never passes.
Message: `potter <leg>: the fork <fork> of <parent> bought N cells in M inner campaigns, K of them in its parent's
tree` + ` -- A FORK'S CELL RAN IN ANOTHER CYCLE'S TREE` for (a), ` -- THE FORK WROTE IN ITS PARENT'S TREE (+added,
-gone, grown)` for (b). (c) is asserted first, (b) second, (a) last, and each reading is printed, so a red on one hides
no other.
**First step:** run (a)-(c) as a script over the built leg and print the map: per fork round, each cell's campaign id
and which cycle's tree holds it.
**Red at base, by design (read off the code, your trial prints it):** the cells of the fork's first own round lie in
the parent's tree and those bought after the resume in the fork's own ((a) red on the first half alone, (b) red:
campaigns added): one fork, two trees, by a process boundary. (c) green. A red on (c), or (a) red on a row bought
after the resume, is not this judge: stop the link and report the map.
**The loss:** this fact is the row's Re-test (`docs/specs/code-debt-cleanup.md:160-166`), frozen for r02b to meet; the
loss it stands for is a fork cell resuming its parent's inner run, which no leg here reaches.
**Probes:** `git ls-files tests/journeys/test_fork_tree.py` 0 → 1;
`git grep -c "def test_" -- tests/journeys/test_fork_tree.py` 0 → 1;
`git grep -c "spawned_by\|_forked_from\|_ran_where\|retarget_inner_spawn" -- tests/journeys/test_fork_tree.py` prints
nothing.
**Stop-if:** the door link 1 took leaves `inside` already the fork's (the map shows every fork cell in the fork's own
tree: (a) and (b) GREEN at base): then base holds the end state through that door: keep the fact, GREEN, run it RED
once (scratch: `session.py::inner_spawn_of` `:286` reads
`inside=(*session.store.campaigns.inside, session.campaign.root_hop)`, or the nearest edit that seats a fork in its
root's tree), and say in the report's first line that row 4 does not reproduce offline through that door, with door
A's reading beside it; or a row's buyer cannot be read without a symbol r02b removes: stop, name it; or link 1's
existing-rules step cut both (a) and (b): no fact is written, the file is not created, said in the report.

---

## Not in this chain (each said in the report, none filed)
- **Existing forks' cells move at the landing by one step:** a step home (`tests/CLAUDE.md` § Step homes), which the
  L-chain r02b owes with its step; never a leg.
- **Reused calls replay from the caches:** no clause counts replays. A fork whose cell its parent left UNFINISHED
  (the base's "resumes there" half) needs a pause inside an L4 outer's walk and a divergence that re-asks the same arm
  (an inner campaign id is its seat's pin and its arm's edits, `spawn.py::inner_campaign_id`); no L4 leg pauses inside
  a walk today. Clause (b) is the one that would read it (the parent's ledger grown). Named for r02b's planner as
  unjudged.
- **`_reclaim_forks_partial`'s delete:** reached only by a fork's fresh cell cancelled mid-run; no knob cancels an L4
  outer's cell, and it runs only on a campaign the fork itself minted (`if fresh and minted`, `spawn.py:359-360`).
  Clause (b) reads a campaign gone from the parent's tree, but the leg cancels none: unjudged, said.
- **An L4 outer's pause and resume twin** (the fork, or any L4 outer, decides and asks alike paused and resumed as
  straight): a `Twin` row in `tests/journeys/test_resume.py` over `leg_reads.py::resumed_otherwise`, its own root (an
  L4 outer's pause and resume; no L4 leg pauses past its origin today), never row 4's. Named for the lander; not built
  here.
- **An operator's fork of an L4 outer (`fork_cycle`):** its act opens the cut's cycle on a session bound to the fork,
  so its tree is its own at base (read off `inner_spawn_of`; not run). No leg here.
- **Row 5 (the hierarchy's two walks of a nested address):** `served_leg.py::nested_reads_as_top` is its judge, and it
  runs over the new leg's root already.

## Order and refs
1. Link 1: one commit on `arc/h02` (the leg; every check green but each existing rule listed under "designed reds,
   existing rules"). Link 2: one commit on `arc/h02-2`, cut from `arc/h02`'s tip (the fact, RED on (a) and (b) by
   design). A link stopped on its trial leaves no commit.
2. Nothing of this chain lands on release/next before r02b: the lander freezes `arc/h02-2` (or `arc/h02` where link 2
   wrote no fact), r02b bases on that frozen branch, and the lander checks r02b left it byte-for-byte.
3. `scripts/complexity_ledger.py::BASELINE`: regenerate it (`--rebaseline`) for your own gate; the raise is one
   journeys fact and its lines, its reason "frozen judge of R02 row 4" in the commit body and the report.

## Lander's checks (on the desk; never the runner's)
1. `git diff --stat 838b8db73 arc/h02-2 -- promptpotter webapp examples` is empty; `-- scripts/offline_world.py
   scripts/leg_store.py scripts/gatehouse scripts/gate.py tests/journeys/served_leg.py tests/journeys/test_served_leg.py
   tests/CLAUDE.md docs/developer docs/specs/code-debt-cleanup.md docs/specs/roadmap.md CHANGELOG.md` is empty.
2. `gate.py --against 838b8db73`: every existing leg UNMOVED; the new leg `no base`.
3. `arc/h02-2` replayed onto release/next once h16b, r30g and h24d landed (`scripts/offline_run.py` is the one file
   each shares with it; BASELINE and generated files regenerated, no hunk of theirs merged). **The builder's
   `l4_world` call gains `origin_only=False` at the replay where h16b made it required: a reach hunk, named in the
   landing.** Each designed red re-read on that tip for its designed reason alone, then frozen for r02b.
4. The report's `offline-run.md` row, `tests/CLAUDE.md` line and ledger lines filed.
5. After r02b: link 2 green; every rule under "designed reds, existing rules" green; the leg's decisions under
   `--against` the frozen branch named for the operator before the landing (r02b changes where a fork's cells run: a
   fork's later rounds may move). **Once r02b is green and `inside` is the session's hop by shape, the lander deletes
   `tests/journeys/test_fork_tree.py` and keeps the leg for `--against`, unless r02b's report names a door that makes
   the loss reachable.**

## Report (`report.md` on `out/h02-report`, common.md's form)
**First line, each item `done` or `NOT DONE: <why>`:** (1) the door taken (A or B) with both readings where A failed;
(2) the leg built (resumed, or the straight fallback and why), its member (`smoke` on its four conditions, or `pin`),
its wall beside `l4-pin`'s from `walls.json`; (3) every existing rule's reading on the new leg, the designed reds
listed by rule with their lines, and any clause of link 2 cut as an existing rule's; (4) link 2 red at base on (a)
and (b) alone, printed with the map, (c) green; (5) `--against 838b8db73` every existing leg UNMOVED;
(6) `git diff --stat <BASE> HEAD -- promptpotter webapp examples` empty.
**Then the lander's lines, verbatim:** one `docs/developer/offline-run.md` table row for the new leg (after which
existing row it goes); one `tests/CLAUDE.md` line where its tables list journeys files or legs; the ledger's R02 row 4
gains "judged by `tests/journeys/test_fork_tree.py` on `potter/l4-forked-resumed`, frozen for r02b"; the pause-and-
resume twin of § Not in this chain as one line naming its root; CHANGELOG: none; the BASELINE raise and its reason.
**For r02b's planner:** the map link 2 printed, the door and why, each fork cell that faulted on an inner resume (id
and tree), `step_rounds`' behaviour on a fork as read, and each unjudged clause of § Not in this chain.
Then: per link its commit, +added / −deleted (`git diff --shortstat`) in `scripts/` and `tests/`, `test_lines` and
`test_facts` before → after, the probes before → after with their commands; each smell in a file you own, fixed there,
and each elsewhere as one line (`file:line`, symptom, suspected root).

## Symptoms demand
Read every file critically. A shape that feels wrong in `scripts/offline_run.py` inside your own hunks is fixed
there; anywhere else (the other chains' hunks included) it is one report line: `file:line`, symptom, suspected root.
Expected, report only: Symptoms 1-3 and 5 above (r02b's); `run_one`'s diverged act and this builder spell the
pause-then-diverged-resume twice (a shared helper would edit `run_one`, r30g's and h16b's neighbourhood this wave: the
lander's later fold, named).

## CHANGELOG
None: no user-visible change (one leg and one journeys fact). You do not edit `CHANGELOG.md`; say "none" in the report.
