# r02b: an inner run differs from a run in values: a cell's inner tree is its asking cycle's, read at the cell, so a fork's cells run and bill in its own tree; the asker is filed nowhere else

## House rules
**Model: Opus.** **BASE: <BASE>** = `origin/scn/r02b` as you fetch it, never a fixed sha: the lander re-freezes it on
`origin/release/next` after `arc/r02` lands: release/next plus ONE holdout commit (h02's leg builder: +66 lines in `scripts/offline_run.py`, nothing
else). At planning it is `aba2adcc3` on release/next `5ed2016cf` (r02 landed). **<REL>** = `<BASE>^`, the
release/next commit under it. Every `path:line` and count below was read on `fdecd1c57` with `arc/r02` (`a70ed0591`)
and the holdout commit applied, and re-counted by the critic on `222b9bce7` (`promptpotter/` unmoved between them
but for r02's own landing); find each by its def at your base.

`briefs/common.md` (`git show origin/brief/wave-5:briefs/common.md`) binds you; where it differs, this brief wins.
**It differs in six ways:**
1. **The ledger and the CHANGELOG are the lander's.** You never edit `docs/specs/code-debt-cleanup.md`,
   `docs/specs/roadmap.md` or `CHANGELOG.md`: the report carries each row closed and each CHANGELOG line. Two symbols
   the ledger's § R02 cites are deleted here (`session.py::retarget_inner_spawn` at link 2, `inner/spawn.py::_ran_where`
   stays): if `gate.py --only doc-claims` goes red on a ledger citation, that ONE citation is re-pointed in the link's
   commit (common.md's own rule), named in its body; nothing else there.
2. `gate.py --against` takes a REVISION, and yours is **<REL>, never <BASE>**: at <BASE> the frozen leg cannot build
   (`banked` refuses it, by design), so <BASE>'s world is not a base. Against <REL> the new leg reads `no base`.
3. No xdist, no WSL gate. The co-author line names the model you run as.
4. Save every ~20 minutes: a `wip:` commit pushed to `wip/r02b`; commit as soon as a link's first edit compiles.
5. **Generated files and `scripts/complexity_ledger.py::BASELINE` are regenerated, never merged**, by their scripts
   (`webapp/lib/**/*.generated.ts`, `docs/specs/*.generated.*`, `served_contract.py`, `landing_key.json`); the lander
   regenerates them after the cherry-pick. A `BASELINE` raise names its reason in the commit body and the report.
6. **The holdout is frozen under you.** `scripts/offline_run.py` is byte-for-byte <BASE>'s at every commit
   (`git diff <BASE> HEAD -- scripts/offline_run.py scripts/offline_world.py scripts/leg_store.py scripts/gatehouse
   scripts/gate.py tests/journeys` is empty). The leg `potter/l4-forked-resumed` is RED at <BASE> on purpose; link 2
   turns it green.

**NOT LANDED:** `git log --oneline --grep "r02b link" origin/release/next` prints nothing, and
`git grep -c "def retarget_inner_spawn" origin/release/next -- promptpotter/application/session.py` prints 1.

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r02b origin/scn/r02b`. If `origin/wip/r02b` exists, continue
from it (common.md § successor); a resume brief is `r02c`'s, never this one re-run. Push only `wip/r02b`, `arc/r02b`,
`out/r02b-report`.

**WAITS-ON (content checks on <BASE>; a false one stops you, named):**
- `git merge-base --is-ancestor <REL> origin/release/next` holds, and `git diff --stat <REL> <BASE>` names
  `scripts/offline_run.py` alone.
- r02's links are under you: `git grep -c "_round_lead" origin/scn/r02b -- promptpotter/domain/narration.py` prints
  1 or more, and `git grep -c "def on_enclosing_ray" -- promptpotter/domain/narration.py` prints 1. Where it prints
  nothing, `scn/r02b` is not re-frozen yet: stop, say so, build nothing.
- r16's lines are under you: `git grep -c "usd_sum(before.at_most_usd" -- promptpotter/domain/money_fold.py` prints 1
  and `git grep -c "def usd_room" -- promptpotter/domain/spend.py` prints 1.
- the frozen leg is under you: `git grep -c "L4_FORKED_RESUMED" -- scripts/offline_run.py` prints 3.
- what you remove still stands: `git grep -c "def _reclaim_forks_partial\|def _forked_from\|def _ran_where" --
  promptpotter/application/inner/spawn.py` prints 3; `git grep -c "asker" -- promptpotter/application/hierarchy_subtree.py`
  prints 8.
- the landing key you leave is `promptpotter/infrastructure/landing_key.json`'s `key` at <BASE> (`88d7a519e9b05eae`
  unless an L-chain landed first: print it; it is `<KEY>` below).
- the ledger's § R02 holds three rows, by bold title (§ ROWS).

**Every link ends the same way:** `python scripts/gate.py --changed` green, `python scripts/gate.py --only
served-values` leaving `webapp/lib/served-values.generated.ts` unchanged, one commit whose subject names `r02b link N`
and whose body keeps common.md's form (three one-line bullets, under 1000 characters: probes before → after; the
ledger row it closes, by title, for the lander; smells fixed), then `git push origin arc/r02b:refs/heads/wip/r02b`. A
resume starts at the first link `git log --oneline origin/wip/r02b` lacks. **No paid call.**
**One admitted red, at link 1 alone:** the frozen leg is still red there. `gate.py --changed` builds the nested
entry alone, so it should not build `potter/l4-forked-resumed`; if yours does and reads its exit 1 with the `banked`
line above, that ONE line is admitted (print it) and every other red stops you. From link 2 on nothing is admitted.

**ROOT.** R02 (`docs/specs/code-debt-cleanup.md` § R02): **an inner run differs from a run in values, never in
mechanism.** Which cycle a line runs on is ONE fact, and the run's scope already owns it: its control
(`run_phase_control.py::RunControl.cycle`, with the runs `enclosing` it and the commands it is `acting` for), which
`open_cycle.py::onto_fork` re-arms when a line moves onto a fork (`arm_run_controls`). At base that fact has three
more copies, each a snapshot taken before a fork can move it: `InnerSpawnContext.inside`, `.enclosing` and `.acting`
(`session.py:259-264`), patched afterwards by `retarget_inner_spawn`, which moves one copy of the three and is
called at one of `onto_fork`'s two doors. Everything else in the three rows follows from the stale copy:
- a fork minted in its asker's process runs its cells in its PARENT's inner tree (row 4);
- a cycle's spend already follows the tree (`read_model.py::enclosed_spans` reads the inner cycles' ledgers of the
  cycle's own tree), so those cells bill the parent: the mis-billed fork is the SAME root, and needs no edit of
  its own (§ The trial);
- a spawn line files the asker's cycle id (`SpawnedBy.cycle_id`) only so a read can find a campaign that does not
  lie in its asker's tree; `_Hang.asker`, `unplaced_reason(asker_listed=…)`, `_forked_from` and `_ran_where`'s walk
  exist only for that case (rows 4 and 5);
- an overshoot is filed on the call's ledger alone while its bill is filed up its job chain (row 3): the inner
  call's fact read by the outer through the outer's own def.

**R02 CLOSES WITH THIS CHAIN.** After it: the asker is read off the scope's control at the cell; an inner campaign
lies in its asker's tree and nowhere says so twice; no read walks a fork chain.

**ROWS IT CLOSES** (ledger § R02, each by bold title; all three, so the section is struck):
- **An outer's served overshoot shows its own calls alone** (row 3): link 1.
- **An L4 fork's inner tree is its process's, not a fact of the fork** (row 4): links 2 and 3. Its judge is the
  frozen leg `potter/l4-forked-resumed`, which cannot be built at <BASE>.
- **A nested address's walk is spelled twice** (row 5): link 4. "The asker" that row waits on is
  `hierarchy_subtree.py::_Hang.asker` (`:439`), fed by `SpawnedBy.cycle_id` (`records/lineage.py:95-99`); it is NOT
  gone at <BASE>, and link 3 removes it.

**ROWS THAT STAY:** none under R02. **Not yours:** R21's **An inner seat's selection refusal is typed the operator's**
(`inner/spawn.py::_open_seat`'s `except PayloadInvalidError`, `r21b`'s); R16β's replayed outer cell
(`run_inner_cycle`'s `data` dict, `r16b`'s).

**FILE SET (every file the chain may edit; any other is a cut):**
- link 1: `promptpotter/domain/money_fold.py` (in `MoneyFold._cost_of` ONLY the two lines that file the overshoot
  and the `call.ledger is not None` test; `Money.overshot`'s comment; never the compare, r16b's), `promptpotter/application/served_dashboard.py` (the ONE `overshot` description, `:277`); regenerated:
  `docs/specs/openapi.generated.json`, `webapp/lib/api/types.generated.ts`, `served_contract.py`.
- link 2: `promptpotter/application/session.py` (`InnerSpawnContext`, `inner_spawn_of`, `retarget_inner_spawn`),
  `promptpotter/application/initialization/open_cycle.py` (`close_init`'s last two lines and the import),
  `promptpotter/application/run_phase_control.py` (`RunControl`, one property),
  `promptpotter/application/inner/spawn.py` (`_spawn_provenance`, `_InnerCell`, `_resolve_inner_cell`, `_seated`,
  `_run_inner_campaign`, `_open_seat`'s `minted` parameter, `_reclaim_forks_partial`, and in `run_inner_cycle` ONLY
  the `fresh` and `minted` lines, the `minted` argument of the task it creates and the two-line `if fresh and minted`
  call), `tests/edges/identity_world.py` (`inner_seat`'s `InnerSpawnContext(…)` and its `_open_seat(…)` call, `:44-65`),
  `promptpotter/domain/connector.py` (`CellHop`'s comment, `:140`), `domain/records/llm_calls.py:41`,
  `domain/records/passes.py:150` (two comments), `promptpotter/application/CLAUDE.md` (`:54`),
  `docs/concepts/l4.md` (`:125-127`).
- link 3: `promptpotter/domain/records/lineage.py` (`SpawnedBy.cycle_id`), `inner/spawn.py` (`_spawn_provenance`'s
  `cycle_id` line, `_forked_from`, `_ran_where`, the `CYCLE_FACTS` and `sibling_cycle_id` imports if unread after),
  `promptpotter/application/hierarchy_subtree.py` (`unplaced_reason`, `_Hang`, `_Build._hang` and its two callers'
  argument lists), `promptpotter/application/maintenance/steps.py` (one translator, one `Step` row),
  `tests/edges/step_homes/<KEY>/` (NEW files: § Link 3), `docs/concepts/l4.md` (the same paragraph); regenerated:
  `landing_key.json`, `docs/specs/*.generated.*`.
- link 4: `promptpotter/application/hierarchy_subtree.py` (`_Hang`, `_Build.holding`, `_Build._hang`,
  `_Build._inners`).
- tests: only facts the census names (§ Proof); none is expected to change but `identity_world.py`.
- **NOT in the set:** the judge (`tests/journeys/`, `scripts/offline_run.py`, `scripts/offline_world.py`,
  `scripts/leg_store.py`, `scripts/gatehouse/`, `scripts/gate.py`); `tests/edges/test_step_homes.py` and
  `tests/edges/test_landing_steps.py` (h10b's); `docs/specs/roadmap.md`; `CHANGELOG.md`;
  `domain/narration.py`, `domain/cycle_state.py`, `hierarchy_listing.py`, `cycle_reads.py`, `read_params.py`,
  `webapp/**` by hand (r24d's); `infrastructure/llm/spend_book.py`, `scoring/turns.py`, `backend.py` (r16b's).

**CHAINS BESIDE YOU (each pair shares at most the named files, never a def):**
- **r16b (code):** `inner/spawn.py`: r16b owns ONLY `run_inner_cycle`'s `data` dict literal (the replayed outer
  cell's bill). You own the defs named above and, inside `run_inner_cycle`, only the lines named (all above its
  `while`'s end, none in `data`); never reflow that function. `maintenance/steps.py::STEPS` (accepted as a second
  shared file, operator 12-16): each chain appends ONE `Step` row at the tail and one translator def of its own;
  both rows leave `<KEY>`, and the lander re-chains the from-key of each later one (§ Lander's checks 2).
  `domain/money_fold.py` (the third shared file, decided by the lead 12-16): **`_cost_of`'s compare and its
  `usd_room` are r16b's** (running; its link 6, with `_replayed`). Yours there is only WHERE the overshoot is filed
  (§ Link 1): the two filing lines and the `call.ledger is not None` test; the `was` / `past` lines and the `>` are
  left byte-for-byte for r16b.
- **r10b (code):** appends at `STEPS`' tail too (a third L-chain) and owns `maintenance/landing.py`,
  `optimizer_manifest.py`, `assets/optimizers/**` and harbor's recipe keys: none of them yours.
- **r24e (code, planning; r24d has finished):** `application/hierarchy_subtree.py`: r24e may own `_descent` and
  `_candidate` there. Yours is `_Hang` alone: the class, `unplaced_reason` (its caveat's words), its constructor
  (`_Build._hang`, which becomes `_Hang.of`) and the lines of `_Build.holding` and `_Build._inners` that build or
  place one. Never `_descent`, `_candidate`, `_placed`, `campaign`, `_outline` or the `GeneSource(` build.
- **The step-home key directory `tests/edges/step_homes/<KEY>/` is written by three chains** (h10b: an install
  manifest, with `tests/edges/test_step_homes.py`; r16b: one outer row and its inner campaign; you). Decided (lead,
  12-16): **each chain writes its own named subtree under it and touches no other's.** Read how the test at your
  base walks that directory: where it walks named homes under the key, yours is `<KEY>/r02b/`; where it walks
  `<KEY>/` as ONE home, your subtree is the paths you create (your outer campaign's directory, its inner trees, and
  the account files your campaign needs), and an account-level file another chain's home already holds at the same
  path (`money_book.jsonl`, `jobs/box.jsonl`) stops the home, named: you never edit or replace it. Either way the
  merged directory is walked by every step, r16b's and r10b's included (§ Lander's checks 3).
- r30h (judge) and h16c (judge) share nothing with you.

**THE BAR:** readability first; names distinct and self-describing; every decision is made below. Where the tree
contradicts one, stop that link on the green prefix and say which, never redesign.

## Proof, tests and the holdout
- **No link adds a test function** (`tests/CLAUDE.md`: the default is none). Each link proves itself by its probes
  (throwaway scripts, printed in the report, never committed), `gate.py --changed`, the legs and equals-main. The one
  test artefact this chain adds is link 3's step home, which `tests/CLAUDE.md` § Step homes makes every L-chain owe;
  `tests/edges/test_step_homes.py` walks it as it stands.
- **The frozen leg is the judge of row 4.** `python scripts/offline_run.py --optimizer potter` builds
  `potter/l4-forked-resumed`; at <BASE> it prints `FAILED (exit 1)` with `offline run billed $0.02268: its backend
  answered $0.0 of cells, its LLM $0.028439999999999997 of sends` in its `run.log`. After link 2 it builds, and
  `python scripts/gate.py --only journeys` reads every `served_leg.py::INVARIANTS` rule over its root.
  **A red there from an existing rule is yours to read, never to bend:** print it; a red that names the fork's
  cycle or an inner campaign stops link 2 (§ Link 2 Stop-if).
- **One leg alone, for your trials** (a throwaway driver, never committed): in an empty directory `<at>`, run
  `python scripts/offline_run.py --child potter --rounds=2 --rows <offline_run.ROWS> --bench-trigger
  <offline_run.BENCH_TRIGGER> --l4-forked=smoke` with `cwd=<at>` and the env `offline_run.child_env() |
  offline_run.leg_env(offline_run.data_root(<at>))`; its data root is `<at>/data`, its outputs (`trace.json`,
  `derived.json`, `read.json`, `requests/`) beside it. The planner ran it this way three times.
- **Facts that pin a replaced mechanism:** census `git grep -n "overshot" -- tests`
  (`tests/rules/test_money_admit.py:132,189`: one overshoot under one run hold, expected unmoved);
  `git grep -n "InnerSpawnContext\|spawned_by\|SpawnedBy\|unplaced_reason\|asker" -- tests scripts`
  (at base: `tests/edges/identity_world.py:19,44` alone, and prose). A fact whose expected value moves by a link's
  rule is rewired in its setup only; one that pins the old rule in its assertion is deleted and named.
- **At the tip:** common.md § Proof at the tip, with `--against <REL>` and `--digests` both sides.

## Symptoms at BASE (read before link 1)
1. `money_fold.py:456-460` files an overshoot under `call.ledger`, while `_file` (`:469-485`) files the same call's
   bill under `_filings(call.ledger, call.resource, call.parent)`. `served_dashboard.py:810-812` reads the cycle's own
   ledger key, so an L4 outer never shows an inner call past its hold. `:458` counts a call on a raw `past > was`.
2. `session.py::inner_spawn_of` (`:276-293`) copies `run_control()`'s `enclosing` and `acting` and the session's hop
   into the spawn context when the run's scope opens (`scoring_scope.py::session_scope`, `:55`).
   `open_cycle.py::onto_fork` (`:165-190`) then moves the line onto a fork and re-arms the scope's control
   (`arm_run_controls`, `:70-90`: `cycle=` the fork's subject), and nothing re-reads the copies but
   `retarget_inner_spawn` (`session.py:303-311`), which moves `enclosing[-1]` alone and is called from `close_init`
   alone (`open_cycle.py:299-300`). So after a run-init fork the cells' tree is the parent's
   (`spawn.py:170,310,340` read `ctx.inside[-1:]`); after a MID-RUN rebase (`runner/entry.py:274`, the second
   `onto_fork` door, which never reaches `close_init`) the asker, the tree and the pause a cell hears are all
   still the parent's.
3. `spawn.py::_reclaim_forks_partial` (`:323-330`) deletes, in another cycle's tree, the campaign a fork minted
   there; `_ran_where` (`:428-444`) walks `_forked_from` (`:422-425`) up a buyer's fork chain to find it.
4. A cycle's spend reads its own tree's inner ledgers (`read_model.py::enclosed_spans`, `:1485-1493`), so a fork's
   round-1 cells, minted in the parent's tree, bill the parent: on the frozen leg the parent's spend is `0.00972`
   at its pause and `0.01548` after the forking resume (+8 cells × `0.00072`), and the fork's is `0.02268` against
   `0.02844` of sends. The book's holds are right (they name the fork's ledger); only the tree is wrong.
5. `hierarchy_subtree.py::_Hang` (`:433-456`) carries `asker`, found by `spawned.cycle_id` among the owner's
   siblings (`_hang`, `:505-514`); `parent` (`:445`) spells `host or asker or cycle` and `_inners` (`:549-552`)
   spells the same order again as an `if`/`else`; `unplaced_reason` (`:359-372`) has a branch for an asker that is
   not listed.
6. The tree a campaign lies in is stored three ways besides its directory: every hold of its calls in the
   account's `money_book.jsonl` (`ledger`, and `hold_id`, which embeds the ledger's path), and its jobs' `workspace`
   in `jobs/box.jsonl`. On the frozen leg's base data root: 357 `ledger` and 21 `hold_id` values and 37 box lines
   spell the two trees.

## The keys
- **L (landing key): MOVES at link 3, named; unmoved at links 1, 2, 4.** `SpawnedBy` loses `cycle_id`, which
  re-hashes the `cycle ledger` and `draft ledger` rows of `landing_key.json` (planner's trial on release/next with
  r02: `88d7a519e9b05eae` → `0502274c00ecab27`; yours is what `python scripts/build_specs.py` writes: print it).
  **One step** (§ Link 3) leaves `<KEY>`. At links 1, 2 and 4 `build_specs.py` leaves `landing_key.json` unchanged;
  a move there stops the link, named.
- **P (`SERVED_CONTRACT`): MOVES at link 1, named** (one `Field` description, `served_dashboard.py:277`); the diff of
  `docs/specs/openapi.generated.json` and `webapp/lib/api/types.generated.ts` is that description and nothing else.
  Unmoved at links 2-4 (`SpawnedBy` is in no served model: `git grep -c "SpawnedBy" --
  docs/specs/openapi.generated.json` prints nothing); a move there stops the link.
- **Served values: unmoved at every link** (`gate.py --only served-values`, the file unchanged).
- **T (`--digests`): unmoved** (`estimator e0fa60466fbdbb3b`, `capo 0a6ea75d84178122`, `capo-pobb 44d724e3ee2a5d44`,
  `gepa d3748ff6df94af4d`, `levi 17e3ff89e80866a3`, `potter 10e1bcb7f16170d4` at r02's tip: re-read yours at
  <BASE>). An inner campaign's id hashes its seat's pin and its arm's edits, never its asker
  (`spawn.py::inner_campaign_id`); no cell key reads the tree. A moved digest is a failed proof: stop, named.
- **B: unmoved.** No prompt, node, member or optimizer file is in the set.
- **Legs under `gate.py --against <REL>`:** every existing leg UNMOVED (decisions, requests, derived), the four L4
  legs included: no existing leg forks an L4 outer, and for a run that never forks the control's cycle IS the
  session's hop. `potter/l4-forked-resumed` reads `no base`. **What an optimizer DECIDES does not move, on the fork
  either** (planner's trial: the leg's 158 requests are byte-equal, name and body, between <BASE>'s failed build
  and the trial's). What moves is where a fork's cells lie, which cycle they bill, and a fork's and its parent's
  served spend. A moved decision, request or derived file on any existing leg stops that link, named.
- **One spend move, named for the operator before it runs** (the frozen leg cannot see it: it pauses at a round
  boundary): at base a fork made in process RESUMES an inner run its parent left unfinished (`_seated` loads it from
  the parent's tree; `_continue_inner_campaign`). After link 2 the fork finds none in its own tree and mints that
  run fresh, from its round 0. Its cells replay from the archive, which is filed by dataset, so they should replay
  unpaid; its optimizer calls are sent again unless the reuse cache holds them. A parent is normally paused
  mid-cell, so this is the ordinary fork on resume. § Link 2 measures it.

## The trial (the planner's)
On release/next `fdecd1c57` with `arc/r02`'s two commits and the holdout commit applied, the one leg
(`--l4-forked=smoke`, § Proof's driver), three builds:
| | <BASE> | trial A | trial B (link 2 as decided) |
|---|---|---|---|
| the leg | exit 1 in `banked` | builds | builds |
| parent's spend | `0.01548` | `0.00972` | `0.00972` |
| fork's spend / its line's sends | `0.02268` / `0.02844` | `0.02844` / `0.02844` | `0.02844` / `0.02844` |
| parent's tree against `parent_inner` | +8 campaigns | +0 −0, none grown | +0 −0, none grown |
| inner campaigns in parent's / fork's tree | 21 / 16 | 13 / 24 | 13 / 24 |
| campaigns whose spawn line names another cycle than their tree's | 8 | 0 | 0 |
| fork's round-1 fresh rows: tree holding their campaign | parent 8 | fork 8 | fork 8 |
| requests against <BASE>'s | - | 158 of 158 byte-equal | 158 of 158 byte-equal |
- **Trial A** (NOT the decided shape): `onto_fork` re-laid the spawn by a second `inner_spawn_of`, `retarget_inner_spawn`
  deleted. It proves the tree is the whole cause of the bill. It is a second writer of the workload's spawn and it
  re-resolves `ruler`, `cells` and `definitions` at a fork, which the context forbids ("resolved ONCE at publish"):
  rejected.
- **Trial B** (link 2 as decided below): `inside`, `enclosing`, `acting` off `InnerSpawnContext`; the asker read off
  `run_control()` in `_resolve_inner_cell`; `retarget_inner_spawn` and `_reclaim_forks_partial` deleted; `_ran_where`'s
  walk cut. `promptpotter/` +19 −44 over four files. In both trials every fork-bought campaign lies in the fork's
  tree; the 4 rows per round whose campaign lies in the parent's tree are read as the origin arm's replays, bought
  by the parent, on h02's map (the planner's reader did not tell a replay from a fresh row: print `buying_cycle` per
  row in your proof). One caveat: the trial's worktree was stashed and restored for a few seconds while trial B's
  process ran; its readings are impossible on base code, but re-run it as your link 2 proof.
  Trial B named the property `spawn_enclosing` (decided name: `around_spawn`), kept `minted` everywhere, read
  `run_control()` twice and did not touch `tests/edges/identity_world.py`: "+19 −44" is without those.
- **Its rules pass:** every `served_leg.py::INVARIANTS` rule read over trial B's leg root as
  `conftest.py::otherwise_than_filed` reads one (`ServedLeg.read`, then each rule), with the judge files of
  `aba2adcc3`: **27 rules, 0 red** (`a_send_never_bills_past_its_hold` among them), and `ServedLeg.read`'s own
  assert holds.
- **The landing key** with `SpawnedBy.cycle_id` deleted: `88d7a519e9b05eae` → `0502274c00ecab27`.
- **The desk's home, read only** (per inner tree, each campaign's spawn lines against the tree's owner): 4 inner
  trees, 112 inner campaigns, every spawn line names its tree's owner, none names two cycles: the step moves no
  campaign there and rewrites its spawn lines. The frozen leg's base data root: 8 of 29 campaigns borrowed, none
  mixed.
- **A step home with an inner tree is deeper than the lander's Windows allows** (measured): from the repo root, a
  borrowed campaign's ledger under `tests/edges/step_homes/<KEY>/.inner/…` is 202-207 characters; the lander's
  repo root is 59, so 262-267 against a limit of 260, with long paths off there in both Windows and git; the
  longest path tracked today is 157. Decided (operator, 12-16): no committed home path exceeds 200 from the repo
  root, so the home is built with short ids (§ Link 3); you build on Linux and see it only by the probe.
**Not trialled:** the mid-run rebase door (`entry.py:274`; no leg rebases an L4 outer); a diagnostic verb's L4 cell
(`scoring_scope.py::open_diagnostic`); `cell_hop` outside the leg; each fork row's transcript read through
`Connector.cell_transcript` (the planner read which tree holds each campaign, never the transcript); link 1 (r02's
planner trialled it on the lines before r16's); the step and its home; link 4; the journeys FACTS over the built
leg (`gate.py --only journeys`: only the invariants were read); the `pin` member; the full `gate.py --against`;
the `minted` removal; `identity_world.py::inner_seat` and the eight edge modules over it; `gate.py --changed`; **a
fork of an outer paused MID-round** (the unfinished inner run a fork re-runs: § The keys' spend move).

## Order
Census (no commit; it also builds the step home's source at <BASE>, § Census), then link 1 (the overshoot: one file,
independent, so the green prefix closes row 3 whatever follows), link 2 (the asker read at the cell: the leg turns
green), link 3 (the asker filed nowhere: the step), link 4 (`_Hang`). Links 1 and 2 are each landable alone; link 3
needs link 2; link 4 needs link 3.

## Census (no commit; its output opens the report)
- **Build the frozen leg at <BASE> FIRST and keep its data root:** § Proof's driver into `<at>`; it exits 1 in
  `banked` (print the line) and leaves `<at>/data`. That root is the only home that holds a borrowed campaign: link
  3's step home is cut from a COPY of it (§ Link 3), and links 2-3 read it for their before figures. Once link 2 is
  in your tree the builder no longer writes one, so keep `<at>/data` untouched until link 3 is pushed.
- Each row's re-test at <BASE>, printed: row 3: `money_on(stores.charges.path).overshot` on the `nested/potter`
  leg's copied data root (r02's census: `{}`; link 1's throwaways build it); row 4: the map over `<at>/data` (per
  cycle of the outer campaign: its spend by `stores.campaigns.spend(hop, LEDGER_SPEND)`, the campaigns its inner
  tree holds, and for each campaign the cycle ids its `spawned` lines name: planner's table above); row 5:
  `git grep -c "asker" -- promptpotter/application/hierarchy_subtree.py` (8) and
  `git grep -c "self._hang(" -- promptpotter/application/hierarchy_subtree.py` (2).
- **Every holder**, printed: `git grep -n "\.inside\b\|\.enclosing\b\|\.acting\b" -- promptpotter/application/inner
  promptpotter/application/session.py`; `git grep -n "InnerSpawnContext(" -- promptpotter tests scripts`;
  `git grep -n "retarget_inner_spawn\|_reclaim_forks_partial\|_forked_from\|_ran_where" -- promptpotter tests scripts docs`;
  `git grep -n "spawned_by\|SpawnedBy" -- promptpotter tests scripts webapp`;
  `git grep -n "inner_host(\|unplaced_reason(\|\.asker\b" -- promptpotter tests`;
  `git grep -n "arm_diagnostic_scoring\|session_scope(" -- promptpotter tests`;
  `git grep -n "overshot" -- promptpotter tests`. A holder outside the file set that a link's decision would have
  to change is a cut (common.md § Census).
- `python scripts/offline_run.py --digests` at <BASE>, `landing_key.json`'s `key` (`<KEY>`), `SERVED_CONTRACT`, and
  `python scripts/complexity_ledger.py`'s `package_lines`, `test_lines`, `test_facts`.

## Link 1: an overshoot is filed where its bill is (row 3)
**Wrong (at base):** Symptom 1.
**Owns:** in `money_fold.py::MoneyFold._cost_of` the two lines that file the overshoot (`:459-460`) and the
`and call.ledger is not None` of `:456`; `Money.overshot`'s comment (`:155-157`); `served_dashboard.py:277` (the
description). **Not yours:** the `was` and `past` lines and their compare (`:457-458`), the `spend` import, and
`_replayed`: r16b's link 6 (lead, 12-16). Readers of `Money.overshot`, unchanged:
`served_dashboard.py:383`, `:710`, `:810-812` (reads the cycle's own ledger key: now right for an outer too);
`dashboard_rows.py:324`; `views/render/answers.py:133-134`.
**The decision:**
- In `_cost_of`, the excess a call moved (`was` → `past`) is filed under every ledger its bill is filed under:
  `for ledger, _ in self._filings(call.ledger, call.resource, call.parent)`, skipping a `None` ledger per filing (so
  the `call.ledger is not None` test goes), each `self._overshot[ledger] = ….past(was, past)`. `_filings`
  (`:487-496`) is the one walk up a call's job chain to each spawned job's spawner; nothing new is spelled.
  `Money.overshot`'s comment says it in one line: by each ledger a call's bill is filed on, its own and each
  spawner's above it.
- **WHETHER a call counts as past its hold is not this link's.** The compare (`past > was`, and its `usd_room`
  reading) is r16b's link 6: leave `:457-458` byte-for-byte, so the two chains' hunks are different lines of one
  def. If r16b's lines are already under you (`git grep -c "usd_room" -- promptpotter/domain/money_fold.py` prints
  a count), build on them as they stand.
- `served_dashboard.py:277`: "The cycle's calls billed past their hold" → the cycle's calls and its inner runs'
  calls billed past their hold; then `python scripts/build_specs.py` and `python scripts/build_ts_types.py`
  (`SERVED_CONTRACT` old → new in the commit body).
**Probes:** `git grep -c "self._overshot.get(call.ledger" -- promptpotter/domain/money_fold.py` **1 → 0**;
`git grep -c "_filings(" -- promptpotter/domain/money_fold.py` **3 → 4**;
`git diff <BASE> HEAD -- promptpotter/domain/money_fold.py` touches no line holding `was =` or `past :=` but to
re-indent nothing: those two lines are unchanged.
**Proof, two throwaways, each printed at <BASE> and here:**
1. The fold alone: a `MoneyFold` fed a run hold on ledger A, a spawned job hold under it whose ledger is A, a call
   hold under that on ledger B bound at $0.02, and a $0.05 bill of that call (`tests/rules/test_money_admit.py:132`'s
   helpers show the record shapes): before `overshot` = `{B: 1 call, 0.03}`, here `{B: …, A: 1 call, 0.03}`; the
   same call with no spawned hold above it files on its own ledger alone, both sides.
2. The row's re-test, on a copy of the `nested/potter` leg's data root (`python scripts/offline_run.py --optimizer
   potter --straight --l4`): pick a real inner call's hold on the copy's charge book, append one bill of it past
   its bound, read the OUTER cycle's served dashboard: `overshot.calls` **0 → 1**.
**Stop-if:** the second throwaway stays 0 here (the row is not closed by the fold alone: say which hop of the hold
chain is missing); a served overshoot on any leg is non-empty before or here (then a leg judges it: name the leg
and both figures, go on only if the outer's figure is its own plus its inner runs'); the generated diff holds more
than the one description.
**For the lander's ledger:** strike **An outer's served overshoot shows its own calls alone**.

## Link 2: a cell's asker is its run's own cycle, read off the control once, where the cell is resolved (row 4, the mechanism; the leg turns green)
**Wrong (at base):** Symptoms 2, 3, 4.
**Owns:**
- `session.py::InnerSpawnContext` (`:251-273`): fields `inside`, `enclosing`, `acting`. Holders, every one:
  `inner_spawn_of` (`:286-288`), `retarget_inner_spawn` (`:303-311`), `spawn.py:124` (`_spawn_provenance`), `:170`
  (`_seated`), `:310`, `:314` (`_run_inner_campaign`), `:326`, `:328` (`_reclaim_forks_partial`), `:340`
  (`run_inner_cycle`'s `fresh`), `tests/edges/identity_world.py:44-53`.
- `session.py::retarget_inner_spawn`: its one caller `open_cycle.py:300` and its import `:21`; cited in
  `spawn.py::_ran_where`'s docstring and the ledger's row 4.
- `spawn.py::_reclaim_forks_partial` (`:323-330`): its one caller `run_inner_cycle` (`:359-360`) and the `fresh`
  local (`:340`) only it reads.
**The decision:**
- **`RunControl` says which runs enclose a run it spawns.** One property on `run_phase_control.py::RunControl`,
  `around_spawn: tuple[Subject, ...]`: its `enclosing`, then its own `cycle` where it has one (a run's control has;
  a diagnostic verb's, `scoring_scope.py::open_diagnostic`, names its cycle in `enclosing` and has none), outermost
  first. Its last is THE asker. Docstring, one line, saying exactly that.
- **`InnerSpawnContext` keeps what is the session's and constant over a line** (`stores`, `purpose`, `ruler`,
  `cells`, `definitions`), each resolved once as now. `inside`, `enclosing` and `acting` go; `inner_spawn_of` stops
  reading `run_control()`; the class comment on `stores` stays true.
- **`retarget_inner_spawn` goes**, with `close_init`'s call and comment and the import. Nothing replaces it:
  `onto_fork` already re-arms the control.
- **`spawn.py` reads the asker once, in the OUTER task** (`_resolve_inner_cell`, which already reads
  `run_scope().measured` there): `run_control().around_spawn`; empty → the `RuntimeError` `_spawn_of` raises today
  for a run with no cycle to spawn under (one message, one place: move the raise if that reads better, never two).
  `_InnerCell` gains `tree: Stores`, `inner_tree(ctx.stores, (<the asker's hop>,))`, built there and nowhere else:
  `_seated`, `_run_inner_campaign` read `cell.tree`; `git grep -c "inner_tree(" -- promptpotter/application/inner/spawn.py`
  falls 5 → 2 (that one build and `_ran_where`'s; the import line spells no call). The asker's `CycleHop` is built from the `Subject`'s
  `campaign_id` and `cycle_id` (use an existing accessor if `git grep -n "def hop" -- promptpotter/domain/cycle_paths.py`
  shows one).
- **The control is read ONCE**, in `_resolve_inner_cell`: `_InnerCell` carries, beside `tree`, the control's
  `around_spawn` and `acting` (two fields, named for what they are: the runs around the cell, the commands it acts
  for). `_run_inner_campaign` builds its own control from the cell,
  `RunControl(commands=store.commands, enclosing=cell.<around>, acting=cell.<acting>)`, and reads no
  `run_control()`. Its comment ("its pause hears every run enclosing it") stays. (Trial B read it twice.)
- `_spawn_provenance` files `cycle_id` as the asker's (the tree owner's `cycle_id`) for THIS link, so no key moves;
  link 3 deletes the field.
- **`_reclaim_forks_partial` goes**, with `fresh` and the `if fresh and minted` call: a fork's cancelled cell leaves
  its campaign in the fork's own tree, as every cycle's cancelled cell does (base returns early for them): the
  next ask of that cell resumes it, and the tree is reclaimed with its owner
  (`jobs/reaper.py::reclaim_orphan_inner_trees`). The `except asyncio.CancelledError` block keeps its cancel and
  re-raise. **`minted` goes with it**: only `_reclaim_forks_partial` read the list, so the local, the parameter of
  `_run_inner_campaign` and of `_open_seat`, and `_open_seat`'s `minted.append(seated.hop)` go (census:
  `git grep -n "minted" -- promptpotter/application/inner/spawn.py`; `_forked_from`'s own `minted` is link 3's).
- `_ran_where`'s walk STAYS in this link (old homes still hold borrowed campaigns until link 3's step); only its
  docstring drops `retarget_inner_spawn`.
- `tests/edges/identity_world.py::inner_seat`: the `InnerSpawnContext(…)` loses the three arguments, the block
  scopes `pause=RunControl(commands=stores.commands, enclosing=(stores.campaigns.subject(owner),))`, as
  `open_diagnostic` builds one, and its `_open_seat(…)` call loses the `[]` it passed for `minted`. Eight edge
  modules import this world: run them all (`git grep -l "identity_world" -- tests`), untrialled by the planner.
  Name the hunk in the commit body.
- Docs, same commit: `application/CLAUDE.md:54` re-said (the spawn context is the session's and constant over its
  line; WHICH cycle asks is the scope's control, read at the cell, so a fork moves it by re-arming);
  `docs/concepts/l4.md:125-127` (a fork's cells run in its own tree; the fork-chain clause stays until link 3);
  `connector.py:140`, `llm_calls.py:41`, `passes.py:150`: "the tree its process entered" → the asking cycle's tree.
**Probes:** `git grep -n "retarget_inner_spawn" -- promptpotter | wc -l` **4 → 0**;
`git grep -c "ctx\.inside\|ctx\.enclosing\|ctx\.acting" -- promptpotter/application/inner/spawn.py` **7 → 0**;
`git grep -n "_reclaim_forks_partial" -- promptpotter | wc -l` **2 → 0**;
`git grep -n "around_spawn" -- promptpotter | wc -l` **0 → 2** (the def, the one read);
`git grep -c "run_control()" -- promptpotter/application/inner/spawn.py` **nothing → 1**;
`git grep -c "minted" -- promptpotter/application/inner/spawn.py` falls to `_forked_from`'s own;
`git diff --shortstat <BASE> HEAD -- promptpotter` net negative for this link (planner's trial, without the
`minted` removal: +19 −44).
**Proof:**
1. The frozen leg builds (§ Proof's driver, then the whole `python scripts/offline_run.py --optimizer potter`):
   print the table's rows for your build: parent's spend at its paused figure, the fork's equal to its line's
   sends, `parent_inner` unmoved, 0 campaigns whose spawn line names another cycle than its tree's, the fork's
   requests byte-equal to the census build's, and per fork row its `buying_cycle` and the tree holding its
   campaign. **The script that prints the table is in the report's appendix, source whole:** the frozen judge's
   only tooth is `banked`'s bill, which a wider spend read could also satisfy; your table is what shows the cells
   lie in the fork's tree until the lander's fact reads it (§ Lander's checks 1).
2. `python scripts/gate.py --only journeys`: every rule over the new leg's root, printed.
3. Row 4's re-test: with `_ran_where`'s `buyer = _forked_from(…)` line replaced by `buyer = None` in a throwaway
   worktree, every cell row of the fork still reads its transcript (`Connector.cell_transcript` over the fork's
   `sample_scored` rows: none `GONE`).
4. **The spend move, measured** (§ The keys), on a throwaway home, never committed: an L4 outer paused MID-round
   (a pause filed while a round's cells are in flight, so at least one inner run is unfinished and at least one
   has scored cells), then the forking resume as the frozen builder does it. Print, at <BASE> and here: the inner
   runs the parent left unfinished; for each, the cells its parent had scored; how many of those the fork's fresh
   run REPLAYS from the archive unpaid and how many it PAYS again; its optimizer calls sent again against replayed
   from the reuse cache; and the fork's bill for it, both sides. The figures ride the report's first lines.
**Stop-if:**
- an L4 cell runs where `around_spawn` is empty on a path that worked at base (the census's
  `arm_diagnostic_scoring` holders: `scoring_scope.py:95` scopes a control first; `tests/world.py:329` does not, and
  `git grep -n "promptpotter-self\|self_optimization\|InnerTasks" -- tests/world.py` is empty at base, so it runs no
  L4 cell: re-run that grep). A production caller that spawns with no armed control stops the link, named: the fix
  is that caller arming its control, a decision for the planner.
- `cell_hop` (`sample_measurement.py:487`) is called where the scope's control is not the run's: print the caller.
- an existing rule reads red on the new leg naming the fork's cycle or an inner campaign: print it, stop.
- `ServedLeg.read`'s own assert trips on the new leg's root: print the served and on-disk cycle counts, stop.
- any existing leg's decision, request or derived file moves.
- **proof 4 shows the fork PAYING again for a cell the archive holds** (a cell its parent scored and filed, re-asked
  of the backend at a cost): stop link 2, named, with the cell's key on both sides and why the archive did not
  answer; the root rule does not decide a paid re-measurement. Optimizer calls sent again where the reuse cache
  holds none are NOT a stop: print both counts and go on.
- proof 4's throwaway cannot pause mid-round offline (no knob reaches it without a judge edit): say so, print what
  you tried, go on; the lander's holdout (§ Lander's checks 6e) is then the first reading.
**For the lander's ledger:** row 4 stays until link 3 (its data half).

## Link 3: the asker is filed nowhere; one step moves each borrowed campaign to its asker's tree (row 4, the data; L)
**Wrong (at base):** Symptoms 3, 5 (its `asker` half), 6.
**Owns:**
- `records/lineage.py::SpawnedBy.cycle_id` (`:95-99`). Holders: `spawn.py:124` (the write), `hierarchy_subtree.py:513`
  (the one read). `SpawnedBy`'s other fields and readers (`cycle_state.py:199,793`, `narration.py::on_enclosing_ray`,
  `hierarchy_listing.py:240`) are untouched.
- `spawn.py::_forked_from` (`:422-425`) and `_ran_where`'s loop (`:438-444`); `_ran_where`'s one caller
  `_cell_transcript` unchanged.
- `hierarchy_subtree.py::_Hang.asker` (`:439`): holders `parent` (`:445`), `caveat` (`:451`), `_Build._hang`
  (`:505-514`, its `siblings` parameter and both callers' last argument, `:482`, `:546`), `_inners` (`:552`);
  `unplaced_reason`'s `asker_listed` (`:359-372`) and its one caller.
- `maintenance/steps.py::STEPS`: one row, one translator.
**The decision:**
- `SpawnedBy.cycle_id` is deleted; `_spawn_provenance` files no `cycle_id`. The class docstring stays.
- `_ran_where` reads the buyer's own tree and nothing else: found → the campaign (or `GONE` where deleted), not
  found → `GONE`; `_forked_from` goes, with the imports only it read. Its docstring: the inner run the buying
  cycle's cell ran, in that cycle's own inner tree.
- `_Hang` loses `asker`: `parent` is `(self.host or self.cycle).address`; `caveat` calls
  `unplaced_reason(self.spawned)`; `_hang` drops `siblings` and reads `inner_host(spawned, cycle.ran)`; `_inners`
  appends an unplaced campaign to `cycle.unplaced`. `unplaced_reason` loses `asker_listed` and the branch "the cycle
  its record names is not among this campaign's cycles". (Link 4 then unifies what is left.)
- **The step** `Step("<KEY>", "<the key build_specs.py writes>", "r02b: an inner campaign lies in its asker's tree;
  a spawn line names no cycle", _campaigns_lie_with_their_asker)`, appended to `STEPS`, in the form of its
  neighbours (`_mend_lines`, `_WORKSPACES`, `StepTree.move`). A pure translator from what `<KEY>` wrote:
  1. Per inner tree `.inner/<campaign>~<owner cycle>/<tenant>/` and per campaign dir under its `campaigns/`: read the
     `spawned` lines of its cycles' ledgers that carry a `cycle_id` key. Their non-null values name the askers.
  2. **No asker, or the owner alone:** the campaign stays; each such line loses its `cycle_id` key
     (`tree.did["spawn line(s) that named their asker"]`).
  3. **One asker, another cycle C:** the campaign is BORROWED. Every file under its directory moves to the same
     path under `.inner/<campaign>~<C>/<tenant>/` (`StepTree.move`, its spawn lines rewritten as in 2);
     `tree.did["inner campaign(s) moved to their asker's tree"]`. Then every stored spelling of its old directory is
     re-pointed to the new one, in the files the census shows spell it (measured on the frozen leg's base root:
     the account's `money_book.jsonl`, in `ledger` and inside `hold_id` and wherever a line names a hold by that id;
     `jobs/box.jsonl`, the `workspace` of each job whose lines name a hop of that campaign). **Before writing the
     translator, run `grep -rl` for one borrowed campaign's directory name and for its tree's name over the kept
     base root and print every file that spells either**: each is translated or named in the report as a cache the
     landing voids (`.cache/fold-checkpoints/` is one; say what voids it). A moved campaign's own ledgers spell no
     tree path (measured: its 14 files but `readout.log` hold none), so the move is bytes; its `readout.log` prints
     its old directory in prose: it moves as bytes, named in the report as a printed log no read parses (say so
     only after `git grep -n "readout.log" -- promptpotter` shows no reader that parses a path out of it). A
     spelling in a file this list does not cover stops the link, named.
     **The leg's root is not every home.** A home the API wrote can spell a moved tree where the leg files nothing
     (a command filed on an inner campaign's address spells its owner path; so may any account- or install-level
     kind). So the step is written over the kinds table, never over the grep: for each moved campaign it reads
     EVERY file kind `infrastructure/data_root.py`'s table lists at the account and the install level for the old
     tree's name; a kind that spells it and that the step does not translate REFUSES the landing, named (the
     migration rule). Print, per kind, "translated", "cannot spell a tree (why)" or "refuses". Reuse what stands:
     `steps.py::_repointed` (a path replaced in a line's text, `:53-58`) for the spellings, `_mend_lines` for the
     key drop (it walks drafts' ledgers too: the key's `draft ledger` row moves). **Proof over every spelling:** on a
     copy of the kept root, add by the product's own doors (a command filed on a borrowed campaign's address, and
     one line of each further kind the table shows can spell a tree) before the walk, and show each re-pointed
     after it.
     **Tree names the pattern must read as `store/layout.py::inner_tree_dir` writes them:** a NESTED owner path
     (`<campaign>~<cycle>~<campaign>~<cycle>…`): the owner is the LAST pair, and a move replaces that pair's cycle
     alone; a name spelling NO owner (`inner_tree_owner` → `None`, a tree every caller keeps): its campaigns stay
     and their lines lose the key. Read both off `layout.py`, never a second parser.
     **`index.json`** spells `spawned_by.cycle_id` too (the fold written out, never read back): the step drops the
     key there as on the ledger, so no stored file names the deleted field.
  4. **The ordinary states TRANSLATE (lead, 12-16); each by the root rule, the cycle a spawn line names owns the
     campaign:**
     - *Two askers* (base wrote it: a parent's unfinished inner run resumed by its fork appends a second spawn
       line): the campaign moves whole to the tree of the cycle its LAST spawn line names, the
       cycle that ran it last and the one base's own fold reads (`cycle_state.py:199`). Counted apart
       (`tree.did["inner campaign(s) two cycles ran, moved to the last"]`).
     - *The id already lies in the asker's tree* (base wrote it: a fork paused mid-cell and resumed in a new process
       mints the same content-addressed id in its own tree): the fork's own copy is where the rule puts the fork's
       run and is what its rows read, so it stands; the borrowed copy STAYS in the tree it lies in, its lines
       losing the key, counted apart (`tree.did["inner campaign(s) left where they lie: their asker holds that
       id"]`). Nothing is deleted and no figure moves for it: it keeps billing the tree it lies in, as at base.
       Say in the report what it then reads as on the hierarchy.
     - *A deleted fork* (base wrote it: an in-process fork later deleted leaves its borrowed campaigns in the
       parent's tree): FIRST print what the cycle's delete leaves of a fork (its directory, its tombstone, its
       inner tree). The campaign follows the fork's own deletion rule: it moves to that owner's tree as any other,
       where `jobs/reaper.py::reclaim_orphan_inner_trees` takes it as it takes a deleted cycle's tree. If the
       delete rule you print differs (a deleted cycle's inner tree is removed at once), the step does to the
       borrowed campaign what that rule does to the tree, counted, and the report names it.
     **Only a file nothing can place refuses**, each `StepRefusedError` naming the path AND the act that clears it
     (the command, by kind): a `cycle_id` that is no cycle id of the tree's owning campaign's form; a spawn line
     that is not readable as one; a target path that holds files but no campaign of that id (a torn move).
  5. A second walk counts nothing and moves no byte: a line with no `cycle_id` key stands, and a moved campaign's
     lines name no cycle.
- **The step home** (`tests/CLAUDE.md` § Step homes; without it `test_step_homes` fails "no home … makes these steps
  count"): `tests/edges/step_homes/<KEY>/`, cut from a COPY of the census's kept base root: the smallest tree on
  which the step counts BOTH things and the walked root still loads (`plan_landing(root, reset=False).refused is
  None`, the test's own check): the outer campaign with its parent and fork cycles, ONE borrowed inner campaign and
  ONE the parent owns, the account's `money_book.jsonl` and `jobs/box.jsonl` as written (bytes untouched; a file is
  kept whole or left out, never edited). Start from the whole root, confirm the test passes, then leave out
  directories until it would not. Print its size (`du -sh`) and file count; the existing homes are 1.3 MB and 4 KB.
  Yours is your own named subtree of the key directory (§ Chains beside you); you touch no other chain's.
  **No committed path under `tests/edges/step_homes/` exceeds 200 characters from the repo root** (operator,
  12-16: a committed path past Windows' 260 is a repo defect, since a Windows user's clone fails; never a machine
  setting). The frozen leg's own names do not fit (§ The trial: 202-207), so the home's source is built with SHORT
  ids: a throwaway driver, never committed, that runs the frozen builder's act (`run_l4_forked`'s steps, called
  from your script, the judge file unedited) at <BASE> over a short dataset name, or else the smallest tree of the
  census root whose paths fit (the shortest-named borrowed and owned campaigns, every lock file `.*.lock` and
  `.stamp` left out). Bytes stay as the code at `<KEY>` wrote them: never rename a file or edit a line to fit.
  **Probe:** `git ls-files tests/edges/step_homes | awk '{print length($0)}' | sort -n | tail -1` **157 → ≤ 200**,
  printed in the commit body; print too the longest path under the walked copy from its root (the moved campaign
  lies in the fork's tree, a longer name).
- `docs/concepts/l4.md:125-127`: a cell's transcript is read in the buying cycle's own inner tree; the fork clause
  goes. `python scripts/build_specs.py` (the key old → new in the commit body).
**Probes:** `git grep -c "cycle_id" -- promptpotter/domain/records/lineage.py` falls by the field's own lines;
`git grep -n "_forked_from" -- promptpotter | wc -l` **2 → 0**;
`git grep -c "asker" -- promptpotter/application/hierarchy_subtree.py` **8 → 0** (`_Hang`'s and `inner_host`'s
docstrings say "asking cycle": re-say them as the cycle whose inner tree holds it);
`git grep -n "asker_listed" -- promptpotter | wc -l` **3 → 0**;
`git grep -c "_campaigns_lie_with_their_asker" -- promptpotter/application/maintenance/steps.py` **0 → 2**.
**Proof:**
1. The step over a COPY of the census's whole base root (`land-data --dry-run` on it, or `walk_steps` as
   `tests/edges/test_step_homes.py` calls it): it prints 8 campaigns moved and the spawn lines rewritten; then on
   the walked copy, read by YOUR code: the table's rows equal the leg built at link 2 (parent's spend `0.00972`,
   the fork's `0.02844`, 13 / 24 campaigns, 0 borrowed), every fork row's transcript reads (none `GONE`), and the
   hierarchy read of the outer campaign hangs the 8 moved campaigns under the fork's candidates.
2. `python -m pytest tests/edges/test_step_homes.py` green with your home; a second walk moves no byte.
3. Each ordinary state on a throwaway copy, with its count line and the copy's readings after: two askers (append
   one spawn line by hand); the id already in the asker's tree; a deleted fork. Then each refusal, printing its
   named path and the act that clears it.
4. The frozen leg still builds; `gate.py --only journeys` green over it.
**Stop-if:** no home on which the step counts both things fits 200 characters, because an id the code makes is
long by construction (name the id, its length and the longest path): stop link 3 on the green prefix of links 1-2,
never commit a longer path; the grep in 3 finds a spelling in a file whose shape the step cannot translate without reading a
model (then name the file and its reader: the planner decides); the walked copy's spends differ from the link 2
leg's; the smallest home that passes is larger than the whole inner tree of one cycle (then commit that, and say
why in the report); `landing_key.json` moves a row other than the ledgers' (print the rows).
**For the lander's ledger:** strike **An L4 fork's inner tree is its process's, not a fact of the fork**.

## Link 4: `_Hang` owns where an inner campaign hangs; `holding` and the descent read it (row 5)
**Wrong (at base, after link 3):** `_Build.holding` places a campaign by `_Hang.parent`; `_Build._inners` places
its outline by its own `if hang.host is not None … else …`: the host → cycle order, spelled twice. `_Build._hang` is
the constructor of a `_Hang` and reads no `_Build` state but `moment`. The depth is bounded by two spellings
(`len(inside) >= MAX_CYCLE_DEPTH`, `:480`; `depth > 0`, `:541`).
**Owns:** `hierarchy_subtree.py::_Hang` (`:433-456`), `_Build._hang` (`:505-514`; callers `:482`, `:546`),
`_Build.holding` (`:467-488`), `_Build._inners` (`:540-552`). NOT `_candidate`, `GeneSource`, `_placed`, `campaign`,
`_outline`, `_descent` (r24e's or untouched).
**The decision (the two the earlier planner left open are made here):**
- `_Build._hang` becomes `_Hang.of(tree, listed, cycle, moment)`, a classmethod, `None` where the root is unread, as
  now. Both callers call it.
- `_Hang` gains the one placement of an outline: `lists(nested: InnerCampaignOutline) -> None`, appending to
  `host.inner` where a candidate holds it, else to `cycle.unplaced`; `_inners` calls `hang.lists(nested)`. `parent`
  and `lists` sit together and are the only spellings of host → cycle.
- **The depth is one reading:** `holding` computes the remaining `depth = MAX_CYCLE_DEPTH - len(inside)` at each
  hop and opens the hop's tree only where `depth > 0`, the test `_inners` makes; its last `depth` is what it passes
  to `campaign` (`:486-487`), unchanged in value.
- **`holding` keeps `load_campaign(name)`; `_inners` keeps its walk.** No def walks a tree and lets `holding` pick:
  that would build a `_Hang` (a `campaign_cycle_reads`) per sibling for a read of one, and would turn an unreadable
  manifest's `FileUnreadableError` into "No hierarchy entry". (Asked by the earlier planner: a deleted-lifecycle
  campaign `load_campaign` returns IS in `walk_campaigns(None, lifecycle="all")`, which filters only where
  `lifecycle != "all"`; the two differ on an unreadable manifest alone.) What is shared is `_Hang.of` and the
  placement, which is the row's re-test: "`holding` places an inner campaign through the call the descent uses".
**Probes:** `git grep -c "self._hang(" -- promptpotter/application/hierarchy_subtree.py` **2 → 0**;
`git grep -c "_Hang.of(" -- promptpotter/application/hierarchy_subtree.py` **0 → 2**;
`git grep -c "\.unplaced\.append" -- promptpotter/application/hierarchy_subtree.py` **1 → 1** (inside `_Hang.lists`);
`git grep -c "len(inside) >= MAX_CYCLE_DEPTH" -- promptpotter/application/hierarchy_subtree.py` **1 → 0**;
the file's `git diff --shortstat` over links 3-4 net negative.
**Proof:** on the `nested/potter` leg's copied data root and on the frozen leg's (link 2's build), before (link 3's
tip) → here: the hierarchy read of the outer campaign and `_Build(None).holding(stores, <one inner campaign's
address>)`, each `model_dump_json`, byte-equal; `tests/journeys/served_leg.py::nested_reads_as_top` green; no derived
file moved.
**Stop-if:** a dump differs (print the first differing path); another chain's hunks have landed in a def you own
(then rebase on them, never rewrite them).
**For the lander's ledger:** strike **A nested address's walk is spelled twice**; R02's section is struck whole.

## Told to the operator (decided by the root rule and the migration rule; nothing here is asked)
- **A forked self-optimization run keeps its inner runs in its own tree, and pays for them.** Today a fork made
  during a resume runs its first cells in its parent's tree and bills them to the parent, until it is next resumed.
  After this chain a fork's cells run and bill in its own tree. Where no inner run was unfinished at the fork,
  what the optimizer decides does not move.
- **A spend move: a fork no longer continues its parent's unfinished inner run.** Today a fork made during a
  resume picks up an inner run its parent was stopped in the middle of. After this chain it starts that inner run
  again in its own tree: the cells its parent already measured should replay from the archive unpaid, and its
  optimizer calls are sent again unless the reuse cache holds them. The chain measures both counts on a run paused
  mid-round; a cell paid for twice stops it.
- **Existing forks' inner runs move at the landing**, by one step, and a moved fork's served spend rises by what its
  parent's falls. The desk's home holds none to move (112 inner campaigns, all in their asker's tree).
- **The step translates the states an ordinary run writes**: an inner run two cycles ran (a parent's unfinished one
  its fork resumed) goes to the cycle that ran it last; one whose fork already holds a run of that id stays where
  it lies; a deleted fork's follow the fork's own deletion. It refuses, named with the act that clears it, only a
  file nothing can place. The desk holds none of these. The live box is not read by this chain: its own landing dry
  run names any refusal at its deploy.
- **One served description changes its words at link 1** (the overshoot: its calls and its inner runs'), which
  moves the served contract, named.

## Lander's checks
1. **The re-freeze is done:** `scn/r02b` = `aba2adcc3` on release/next `5ed2016cf`. **Write the tree fact BEFORE
   cherry-picking link 2** (6a below), so the link lands against a judge that reads where the cells lie: until
   then the frozen leg's only tooth is `banked`'s bill, and link 2's own table (its script is in the report's
   appendix) is the evidence.
2. **Three L-chains this wave (r16b's link 4, r10b, this link 3) all leave `<KEY>`** (decided, lead 12-16: each
   appends at `STEPS`' tail). Land one, then re-chain each later one's `Step` row, in landing order, to leave the
   one before's `enters`, regenerating `landing_key.json` each time; never merge the key's hunk. The homes under
   `tests/edges/step_homes/<KEY>/` stay where they are: each is walked through every step.
3. **`tests/edges/step_homes/<KEY>/` is written by three chains** (h10b, r16b, r02b), each its own named subtree,
   none touching another's. After each lands, `python -m pytest tests/edges/test_step_homes.py` on the MERGED
   directory, through all the wave's steps, and a second walk that moves no byte; r16b's step and this one both
   rewrite inner campaigns' ledger lines, so read the merged walk's counts against each chain's own. **Path depth is decided (operator,
   12-16):** no committed path under `tests/edges/step_homes/` exceeds 200 characters from the repo root; check
   link 3's probe before the cherry-pick and refuse a longer one. The walked copy under pytest's `tmp_path` is
   deeper than the committed home (the fork's tree, the temp prefix): if the test's plain `shutil.copytree` fails on
   the desk for that, the fix is a judge hunk in `tests/edges/test_step_homes.py` (h10b's file), never a machine
   setting; a link 3 that stopped on its length leaves links 1-2 landable and R02 open on its data half.
4. `git diff <BASE> <arc> -- tests/journeys scripts/offline_run.py scripts/offline_world.py scripts/leg_store.py
   scripts/gatehouse scripts/gate.py webapp/lib/served-values.generated.ts` is empty; the generated hunks are link
   1's one description and link 3's key.
5. **`land-data --dry-run` on the desk before entry** (expected: 0 campaigns moved, every spawn line rewritten,
   no refusal). The live box was read by neither the planner nor the runner: its own landing dry run names any
   refusal at its deploy, and the step's message names the act that clears it.
6. **Holdouts to brief apart, for judge chain r30i (named, never built here, never r02b links):** (a) h02's
   link 2 fact, never written: a rule reading `parent_inner` (each fork cell lies in its buyer's tree; the fork
   wrote nothing in its parent's; the leg's `read.json` carries `parent_inner` and nothing reads it today), now a
   plain regression fact, green; (e) **the missing mid-round leg**: an L4 outer paused MID-round, then forked on
   resume, with the fact that the fork's fresh inner run replays every cell its parent scored from the archive
   unpaid (link 2's proof 4 is its first reading, a throwaway); (b) an L4
   outer's MID-RUN rebase (`entry.py:274`): no leg reaches it, link 2 fixes it by construction and nothing judges
   it; (c) a world knob that bills one inner send past its hold, and the rule that the outer's served `overshot`
   counts it; (d) `banked`'s bill check is a builder `SystemExit`, so a bill defect crashes a leg instead of reading
   as a journeys fact.
7. Ledger: the three rows struck, § R02 struck, its table row DONE; the report's "Rows to file" lists what it found.

## Report (`out/r02b-report`, ≤400 words, then appendices)
Opens with a checklist, each item `run` or `NOT RUN: <why>`: the census (the leg at <BASE>, its refusal line, the
map, the holders); per link its probes before → after, `gate.py --changed`, `gate.py --only served-values`,
`build_specs.py` / `build_ts_types.py` (link 1: the one description, `SERVED_CONTRACT` old → new; link 3: the
landing key old → new and its moved rows); link 2's table; link 3's step counts, its ordinary states and refusals, its per-kind table; link 2's spend move (proof 4), the home's size
and file count; link 4's dumps; `gate.py --against <REL>` at the tip (every existing leg, the new leg `no base`);
`--digests` both sides. Then per link: the commit, +added/−deleted under `promptpotter/` and in test code,
`test_lines` and `test_facts` before → after, any `BASELINE` raise with its reason; per optimizer whether decisions,
requests and derived moved (expected: none). **LEAN:** links 2 and 4 remove more than they add; the step is the
fix's own substance, named.
**Appendices (no limit):** "Rows closed" (bold titles); "Rows to file" (full text, each naming its root);
"Symptoms"; every throwaway's output before and after; each fact deleted or rewired, with why; the CHANGELOG lines;
the base sha, `<REL>`, `<KEY>` and `git log -1 --format=%cd origin/main`; the lander's checks listed as owed.

## CHANGELOG (the lander's; the report carries these lines; `### Fixed`, plain words, under `[Unreleased]`)
- **A forked self-optimization run pays for its own inner runs.** A run that forked while resuming kept its first
  inner runs in the folder of the run it forked from, which was billed for them. A fork now keeps and pays for its
  own; existing forks are moved when the update lands.
- **Calls billed past their hold show on the outer run too.** An inner run's call that billed more than was held
  for it showed only on the inner run's page; the self-optimization run above it now counts it.

## Symptoms demand
A smell you saw in a file the link owns is fixed there and named in that link's commit-body bullet "smells fixed"; one
that does not fit, and every smell in a file you do not own, is one line of the report's "Symptoms" appendix
(`file:line`, symptom, suspected root). Already seen while planning, outside this chain's set (report them, do not
fix):
- `scripts/offline_run.py::banked`: the bill check is a `SystemExit`, so a bill defect leaves no leg to read
  (lander's check 6d).
- `domain/narration.py::on_enclosing_ray`: an inner row names its outer arm by its 16-hex id. The earlier plan filed
  the arm's label on `SpawnedBy`; it is NOT done here: `_spawn_provenance` holds no label (`MeasuredPass` is an id
  and a role), a filed one would copy what the outer's round already names, and old lines could never carry it.
  Suspected root: the family ray words an inner row by joining the outer's arms (R24, a surface words nothing).
- `scoring_scope.py::open_diagnostic` names its cycle in `RunControl.enclosing` while a run names its own in
  `cycle`: two spellings of "the cycle this control is for", which `around_spawn` has to read both of.
- `infrastructure/store/wallet_store.py`: a `hold_id` embeds its ledger's path, so moving a directory rewrites ids.
  Suspected root: a hold's id is its own, its ledger a field.
- `inner/spawn.py::_open_seat` appends a `SpawnedRecord` on every seat, a resume's included, so one inner cycle's
  ledger can hold several spawn lines and the fold keeps the last (`cycle_state.py:199`).
