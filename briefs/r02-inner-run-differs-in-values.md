# r02: an inner run differs from a run in values, never in mechanism: its bytes, its steps' words and its overshoot are read by the outer's own mechanisms

## House rules
**Model: Opus.** **BASE: <BASE>** = `origin/release/next` = `838b8db73`. Every `path:line` and count below was read at
`838b8db73`.

`briefs/common.md` (`git show origin/brief/wave-5:briefs/common.md`) binds you; where it differs, this brief wins.
**It differs in six ways:**
1. **The ledger and the CHANGELOG are the lander's.** You never edit `docs/specs/code-debt-cleanup.md`,
   `docs/specs/roadmap.md` or `CHANGELOG.md`, with no exception: the report carries, verbatim, each ledger row closed
   or reworded and each CHANGELOG line (§ Report, § CHANGELOG). No link here moves or deletes a symbol the ledger
   cites (`git grep -n "_inner_parts" -- docs` prints nothing): if `gate.py --only doc-claims` still goes red on a
   ledger citation, stop that link on the pushed green prefix and name the citation for the lander. What you cannot close is said in
   the report, under R02.
2. `gate.py --against` takes a REVISION: `python scripts/gate.py --against 838b8db73`.
3. No xdist, no WSL gate. The co-author line names the model you run as.
4. Save every ~20 minutes (not 30): a `wip:` commit pushed to `wip/r02`.
5. **Generated files and `scripts/complexity_ledger.py::BASELINE` are regenerated, never merged.** Regenerate them
   on your branch for your gates, by their scripts (`webapp/lib/**/*.generated.ts`, `docs/specs/*.generated.*`,
   `served_contract.py`, `landing_key.json`); the lander regenerates them after the cherry-pick and never merges
   your hunks, so they are a file shared with no chain. A `BASELINE` raise names its reason in the commit body and
   in the report.
6. **Link 1 is last and has its own base** (§ Link 1): it is built on r16's landed lines, on a second branch.

**NOT LANDED:** `git log --oneline --grep "r02 link" origin/release/next` prints nothing, and
`git grep -c "def on_enclosing_ray" -- promptpotter/domain/narration.py` prints nothing.

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r02 838b8db73`. If `origin/wip/r02` exists, continue from it
instead (common.md § successor); a resume brief is `r02c`'s, never this one re-run (`r02b` is taken: § Successor).
Push only `wip/r02`, `arc/r02`, `out/r02-report` and, for link 1, `arc/r02-2` (its `wip:` saves go there too: the runner may push no other `wip/` ref).

**WAITS-ON (content checks on <BASE>; a false one stops you):**
- `git merge-base --is-ancestor 838b8db73 origin/release/next` holds.
- the landing key you leave is `88d7a519e9b05eae` (`promptpotter/infrastructure/landing_key.json` `key`);
  `SERVED_CONTRACT` is `b979041b414e63df` (`promptpotter/presentation/api/served_contract.py:4`).
- R02's probe is at zero: `git grep -cE "sandbox_store|descend_store|slotless_opening|InnerRun" -- promptpotter` prints
  nothing.
- the ledger's § R02 holds the six rows named below, by bold title.
- link 1 alone waits on more: r16's lines on `origin/release/next` (§ Link 1).

**Every link ends the same way:** `python scripts/gate.py --changed` green, `python scripts/gate.py --only
served-values` leaving `webapp/lib/served-values.generated.ts` unchanged (§ The keys), one commit whose subject names
`r02 link N` and whose body keeps common.md's form (three one-line bullets, under 1000 characters: probes before →
after; the ledger row it closes, by title, for the lander; smells fixed), then
`git push origin arc/r02:refs/heads/wip/r02` (link 1: `arc/r02-2:refs/heads/arc/r02-2`). A resume starts at the
first link `git log --oneline origin/wip/r02` lacks (link 1: `origin/arc/r02-2`). **No paid call.**

**ROOT.** R02 (`docs/specs/code-debt-cleanup.md` § R02, six rows): **an inner run differs from a run in values, never
in mechanism.** An inner tree is a workspace an account owns, and an inner cycle is a cycle. Whatever the outer reads
of itself (the bytes it holds, the calls that billed past their hold, the words of its steps, where a campaign hangs)
it reads of its inner runs through the SAME def, fed the inner address. This chain closes the three reads that stop
at the account's own tree or word the inner case as the outer's:
- the storage total walks `projects/<tenant>` and never `.inner/<owner>/<tenant>` (row 2);
- an outer cycle's steps read serves an inner cycle's rows in the words of the inner's own readout ("Round 1"), which
  on the outer's read name a round the outer did not run (row 6);
- the money fold files a bill up its job chain (`money_fold.py::MoneyFold._filings`) but an overshoot on the call's
  ledger alone (row 3).

**R02 closes at r02 + h02 + r02b; it is open until r02b lands.** The read where the mechanism itself differs is
**where a fork's cells run** (row 4: a fork minted in-process runs its cells in another cycle's tree, and a second
walk finds them). That is the root's own row, and the root rule and the migration rule decide it (§ Told to the
operator); it is not built here only because no leg forks an L4 outer and a code chain adds no scenario. So the
judge chain `h02` is planned now, beside this chain, and frozen on `scn/r02b`; `r02b` bases there (§ Successor).
The hierarchy's two spellings of a nested address's walk (row 5) follow row 4: the one def is written once a hop's
asker is its tree's owner. This chain leaves TWO rows standing under R02, rows 4 and 5, both r02b's (and row 3 too
if link 1's WAITS-ON is not met: then `r02c`'s).

**ROWS IT CLOSES** (ledger § R02, each by bold title):
- **The storage total omits the inner trees an account owns** (row 2): link 2, struck whole. Measured by the
  planner on a copy of the `nested/potter` leg's home at base: `workspace_storage` serves `total_bytes` 5,630,343
  while the account's part of its one inner tree (`.inner/promptpotter-self.smoke__bd91d2~cycle_62e00830a34a/default`)
  holds 8,661,661 bytes that no figure counts: the report shows 39% of what the account holds.
- **An inner run's steps read as the outer's rounds** (row 6): link 3, struck whole. Measured at base on the same
  home: the L4 outer's steps read (132 steps over 22 family cycles) labels 63 inner steps `Round 0`, `Round 1` or
  `Round 2` (21 each).
- **An outer's served overshoot shows its own calls alone** (row 3): link 1, struck whole.
- **A new inner tree is unseen until its owner moves; evidence locates its subject twice** (row 1): struck from R02
  whole, by the census and no code. Its FEED half is closed at base (the census re-runs the planner's proof):
  `_Owned.stores_found` (`cycle_reads.py:282-298`) keeps a `Stores` for the inner tree of EVERY cycle hop, written
  or not, and stats each one's directory on every read (`:296`), so a tree that appears under an owner whose version
  did not move is found, and the feed serves it as a new subject that moved (§ The trial). `io.py::stamp` stamping
  an owner for a write under `.inner/` is therefore NOT built: it would move the outer store's version at the inner
  runs' write rate for a read that is already right. Its EVIDENCE half (`evidence/read.py::evidence_version` runs
  `_at` per subject at `:483` and `subject_evidence` runs it again at `:338`, `:346`; the validator is built at
  `read_params.py:720`) is no fact of an inner run: `_at` runs twice for any subject, inner or not. It is re-homed
  under R24 ("one wire model per subject; a surface words nothing") as: **a `Validated` hands its body what it
  located**. The report carries the cut row's text under that title (§ Lander's checks 6).

**ROWS THAT STAY, with the reason the ledger keeps:**
- **An L4 fork's inner tree is its process's, not a fact of the fork** (row 4): successor `r02b`, on holdout `h02`
  (§ Successor). No leg or edge world forks an L4 outer, so this chain's `--against` cannot show the move. Never
  edit `inner/spawn.py`, `session.py::retarget_inner_spawn` or `initialization/open_cycle.py` in this chain.
- **A nested address's walk is spelled twice** (row 5): `r02b`, after the asker goes. The one def would take a
  hop's siblings only to find an asker that is not its tree's owner (`hierarchy_subtree.py:505-514`), a signature
  r02b deletes; built here, one file would be opened twice for one root.

**R21's open row is not yours:** **An inner seat's selection refusal is typed the operator's**. Its catch is
`inner/spawn.py:273-277`, and both raises it re-types are the selection's (`optimizer_manifest.py::select_optimizer`
`:1078-1083`, and `initialization/mint.py:112` through `ManifestSelection.pool_refusals`). It is R21's, closed by a
later chain `r21b` after r10 and r02 land (it edits `select_optimizer`, `initialization/mint.py:112` and
`inner/spawn.py`); R02 neither needs nor touches it.

**FILE SET (every file the chain may edit; any other is a cut):**
- link 2: `promptpotter/application/maintenance/storage_report.py`, `promptpotter/infrastructure/store/layout.py`
  (one new def), `promptpotter/application/maintenance/reset.py` (`_inner_parts` `:55-60` and its one caller
  `:134`); regenerated by their scripts, for your gates only: `docs/specs/openapi.generated.json`,
  `webapp/lib/api/types.generated.ts`, `promptpotter/presentation/api/served_contract.py`.
- link 3: `promptpotter/domain/narration.py` (two new defs), `promptpotter/domain/cycle_state.py`
  (`CycleState.ray_page` `:788-789` and the `RAY_INNER_KINDS` comment `:399`),
  `promptpotter/infrastructure/store/family_ray_queries.py` (only if a docstring there goes stale).
- link 1: `promptpotter/domain/money_fold.py` (`MoneyFold._cost_of`, the `spend` import and `Money.overshot`'s
  comment `:155`, nothing else).
- docs, in the commit of the code they describe: `docs/concepts/l4.md` and a layer `CLAUDE.md` only where a
  sentence a link makes false stands (`git grep -n "overshot\|total_bytes\|Round N" -- docs promptpotter/*/CLAUDE.md`,
  the lander's files excepted).
- tests: only facts the census names (§ Proof); none is expected to change.
- **NOT in the set:** the judge (`tests/journeys/`, `scripts/offline_run.py`, `scripts/offline_world.py`,
  `scripts/leg_store.py`, `scripts/gatehouse/`, `scripts/gate.py`); `docs/specs/roadmap.md`; `CHANGELOG.md`;
  `docs/specs/code-debt-cleanup.md`; `promptpotter/application/inner/**`, `session.py`,
  `initialization/open_cycle.py`, `promptpotter/application/hierarchy_subtree.py` (r02b's);
  `promptpotter/application/served_dashboard.py`, `cycle_reads.py`, `read_params.py`, `domain/hierarchy.py`,
  `webapp/**` by hand (r24d's); `evidence/read.py`, `domain/spend.py` (r16's); `optimizer_manifest.py` and
  `application/optimizers/**` (r10's: the `layout.py` there is not link 2's).

**CHAINS BESIDE YOU:** r16 (code) edits `domain/money_fold.py` too, at its link 2: `MoneyFold._cost_of`'s two
differences (`:456-457`, now `usd_sum(…, -held)`), `NodeCalls.plus` (`:110`) and the `spend` import (`usd_sum`
added); it does not touch `_file`. Those are the lines link 1 rewrites around, so link 1 is LAST and is built on
them once they are on `origin/release/next` (§ Link 1): `money_fold.py` is the ONE file you share with r16, and
never while both edit it. You share no file with r24d (`hierarchy_subtree.py` left this chain's set; r24d cites it
only as a source), r10, h16b or r30g. `r16b` later owns `inner/spawn.py:364-386` (the outer row's bill): you never
open that file.

**THE BAR:** readability first; names distinct and self-describing; every decision is made below. Where the tree
contradicts one, stop that link on the green prefix and say which, never redesign.

## Proof, tests and the holdout
- **No link adds a test function** (`tests/CLAUDE.md`: the default is none). Each link proves itself by its probes
  (throwaway scripts, printed in the report, never committed), `gate.py --changed`, the legs and equals-main.
- **The holdout is not yours.** No leg judges rows 2, 3 or 6 today (the planner looked: the legs serve no storage
  read; no offline call bills past its hold, `money_on(...).overshot` is `{}` on `nested/potter`; no rule reads a
  step's label). The invariants that would judge them are named for the lander (§ Lander's checks 3), not built.
  Nothing in the judge calls a def this chain renames; a re-point that seems needed stops that link. The lander
  checks `git diff 838b8db73 <arc> -- tests/journeys scripts/offline_run.py scripts/offline_world.py
  scripts/leg_store.py scripts/gatehouse scripts/gate.py` is empty.
- **Facts that pin a replaced mechanism:** census `git grep -n "overshot" -- tests` (at base
  `tests/rules/test_money_admit.py:132,189`, one overshoot case under one run hold: expected unmoved, since a call
  whose job chain holds no spawned hold files on its own ledger alone, as before) and
  `git grep -nE "workspace_storage|campaign_storage|total_bytes|_inner_parts|build_family_ray|ray_page" -- tests scripts`
  (at base: no hit on any of the six). A fact whose expected value moves by a link's rule is rewired in its
  setup only; one that pins the old rule in its assertion is deleted and named.
- **At the tip of links 2-3:** common.md § Proof at the tip, with `--against 838b8db73` and `--digests` both sides,
  BEFORE link 1 takes r16's lines (after them, `--against 838b8db73` would show r16's own moves). Link 1 has its
  own proof (§ Link 1).

## Symptoms at BASE (read before link 2)
1. `money_fold.py:458-459` files an overshoot under `call.ledger`, while eight lines below `_file` (`:468-484`) files
   the same call's bill under `_filings(call.ledger, call.resource, call.parent)`: one call, two rules for whose
   ledger it lands on. `served_dashboard.py:810-812` reads the cycle's own ledger key, so an L4 outer never shows an
   inner call past its hold. And `:457` counts a call as overshooting on a raw `past > was`: r16 makes both sides
   `usd_sum(…, -held)` and brings no compare rule there, so a float residue can still count a call (link 1 fixes it).
2. `storage_report.py::workspace_storage` (`:128-162`) reads `inner_trees(stores.shared_root)` only for the trees
   whose name spells NO owner (`:153-161`); `campaign_storage` (`:81-84`) splits the campaign's own dir alone. Yet a
   campaign's delete removes its inner trees with it (`campaign_store.py:439-451`): the row a person deletes by shows
   less than the delete frees. `reset.py::_inner_parts` (`:55-60`) already spells "the tenant's part of each inner
   tree"; nothing else reads it.
3. `family_ray_queries.py::_page` (`:32-41`) asks an inner cycle's fold for the inner kinds' rows
   (`CycleState.ray_page(inner=True)`), and `_step` (`:86-101`) serves each row's `Said` as the inner readout
   composed it. The fold knows whose cell it is (`CycleFacts.spawned_by`, `cycle_state.py:135`) and says none of it.
   `narration.py:199`, `:289`, `:294` each spell the lead `f"Round {record.round}…"` on their own.
4. (r02b's, report only) `hierarchy_subtree.py::_Build.holding` (`:476-485`) and `_Build._inners` (`:541-552`) each
   open `inner_tree(stores, (hop,))`, load what lies in it and call `_hang`.
5. (r02b's, report only) `session.py::retarget_inner_spawn` (`:303-311`) moves `enclosing` and never `inside`, so
   `spawn.py::_ran_where` (`:428-444`) walks a buyer's fork chain and `_reclaim_forks_partial` (`:323-330`) reclaims in
   another cycle's tree; `SpawnedBy.cycle_id`'s description (`records/lineage.py:95-99`) and `_Hang.asker`
   (`hierarchy_subtree.py:439`) exist only for that case.

## The keys
- **L (landing key): unmoved** (`88d7a519e9b05eae`) at every link. No model's fields or types change; values and
  words only. Check at every link: `python scripts/build_specs.py` leaves
  `promptpotter/infrastructure/landing_key.json` unchanged. A moved row stops that link, named. **Stored data:
  no step.** Nothing filed changes shape or place; every fold checkpoint (`<ledger>.<fold>.pickle`) is voided by the
  package-source hash it is filed under (`read_model.py::_code_key`), so no checkpoint carries an overshoot folded
  under the old rule past the landing. (The ledger's table says R02 moves L: that is row 4's, r02b's.)
- **`SERVED_CONTRACT`: MOVES at link 2, named; unmoved at links 3 and 1.** The contract hashes the OpenAPI
  components, descriptions included (`scripts/build_ts_types.py::_served_contract`), and link 2 rewords three
  `Field` descriptions in `storage_report.py`. Link 2 runs `python scripts/build_specs.py` and
  `python scripts/build_ts_types.py`: `b979041b414e63df` → the new value, printed in the commit body and the
  report, and the diff of `docs/specs/openapi.generated.json` and `webapp/lib/api/types.generated.ts` is those
  three description lines and nothing else (anything else there stops the link). The lander regenerates all three
  files after the cherry-pick (House rules 5). At links 3 and 1 both scripts leave every generated file unchanged;
  one that moves stops the link.
- **Served values: unmoved at every link.** A served value lives in `webapp/lib/served-values.generated.ts`, which
  only `build_ts_types.py --served <roots>` writes, and the contract does not hash it. At base its `HierarchyStep`
  is the straight run's and `overshot` is `{calls: 0}`, so no link should move it: `python scripts/gate.py --only
  served-values` per link, the file unchanged; a move stops the link, named.
- **T (`--digests`): unmoved.** At base and under the planner's trial of links 1 and 3: `estimator e0fa60466fbdbb3b`,
  `treatment:capo 0a6ea75d84178122`, `capo-pobb 44d724e3ee2a5d44`, `gepa d3748ff6df94af4d`,
  `levi 17e3ff89e80866a3`, `potter 10e1bcb7f16170d4`. A moved digest is a failed proof here: stop, named.
- **P, B: unmoved.** No prompt, node, member or optimizer file is in the set.
- **Decisions, requests, derived, under `gate.py --against 838b8db73` (link 1: `--against <BASE-1>`): UNMOVED on
  every leg, the L4 legs included**
  (`potter/l4-pin`, `potter/l4-authored`, `nested/potter/l4`, `nested/potter`). What moves is served only, and in no
  judged file (measured on the nested smoke and pin entries, § The trial; `potter/l4-authored` expected, not
  measured): an outer cycle's steps read words its inner rows (link 3); an account's and a campaign's storage
  figures grow by the inner trees they own (link 2); an outer's served `overshot` counts its inner calls, which is
  `{}` → `{}` on every leg, since no offline call bills past its hold (link 1). No link changes what an inner run
  or an outer DECIDES. A moved decision, request or derived file on any leg stops that link, named (leg, file,
  before → after).

## The trial (the planner's, at <BASE>)
Link 1 as decided below and link 3 in a first form (the cell named by its task's tail, a pattern match on the
label), in a scratch worktree, on `python scripts/offline_run.py --optimizer potter --straight --l4` and
`--l4 pin` (the straight potter entry and the nested L4 entry over it, smoke and pin), base against trial:
- both runs: `trace.json`, `derived.json`, `l4/trace.json`, `l4/derived.json`, `l4/read.json` byte-equal;
  `requests/` 9 of 9 and `l4/requests/` 89 of 89 byte-equal. `served.json` differs in clocks alone (`ts`, `heard`,
  `timestamp`, `started_at`, `finished_at`, `duration_s`, and four `detail` lines that spell a duration) and in the
  campaigns' minted ids.
- `--digests`: the six above, unmoved.
- the L4 outer's steps read on the trial code, over the base smoke leg's home: 132 steps, 65 of them another
  cycle's; labelled `Round …` 63 at base, 0 on the trial (`seed-0 for the origin arm c349ac51b60f9edf · inner round
  0` …). 30 of the trial's 35 labels were shared by two inner cycles: hence link 3 names the whole task and the role.
- `money_on(stores.charges.path).overshot` is `{}` on both sides.
- row 1's feed half, at base: with the leg's inner-tree part renamed away a reader stands on `{"store:": 1}`; with
  it back, `feed_versions(stores, jobs, "store:")` adds `store:promptpotter-self.smoke__bd91d2::cycle_62e00830a34a`
  and `feed_moves_said` names it moved, the owner's `store:` version unmoved.
**Not trialled:** link 2; link 3's final wording and its `_round_lead`; link 1 on r16's lines and with `usd_room`
(it was trialled on base's lines); the `potter/l4-authored` leg (expected unmoved, not measured); the full
`gate.py --against`.

## Order
Census (no commit), then link 2 (storage), link 3 (the steps' words), the tip proof of those two and the push of
`arc/r02`, then link 1 LAST (the overshoot), on its WAITS-ON and its own branch. Each link is landable alone; links
2-3 are the green prefix, and the chain ends green there if link 1's WAITS-ON is not met.

## Census (no commit; its output opens the report)
- Each row's re-test at base, by a throwaway script over a COPY of the `nested/potter` leg's data root (build it
  with `python scripts/offline_run.py --optimizer potter --straight --l4`; its two `leg … <path>` lines name the
  entries; copy `<nested entry>/potter/data`, set `PROMPTPOTTER_HOME` to the copy, open
  `build_stores(default_identity(), root=Root.from_env())` after importing `application.maintenance.landing`):
  - row 2: `workspace_storage(stores).total_bytes` against the bytes under each
    `inner_trees(stores.shared_root)` tree's `<tenant>` part (planner: 5,630,343 and 8,661,661 uncounted);
  - row 3: `money_on(stores.charges.path).overshot` (planner: `{}`; the leg cannot show it, so link 1's two
    throwaways build it);
  - row 6: `build_family_ray(iter_family_cycles(stores, (root_hop,)), limit=100000, before=None)` on the
    `promptpotter-self` campaign: of the steps whose `parent` is not the root cycle (planner: 65), count those whose
    label or detail matches `Round \d` anywhere (planner: 63 by label) and those whose label contains `inner round`
    (0). **Print the label, kind and detail of every one of the 65 that is not a `Round …` row** (planner: 2): they
    are `RAY_INNER_KINDS`' other kinds (`cycle_minted`, `round_warning`, `error`, `provider_hold`,
    `provider_eased`), and link 3 prints the same rows after. A `round_warning`'s held row words its round too
    (`narration.py:426`, `activity.py:102`: `f"Round {live}"`): if the leg serves one, print it before → after;
  - row 1's feed half: `stood = cycle_reads.feed_versions(stores, JobRegistry.attach(stores.jobs_dir), "store:")`
    with the leg's inner-tree part renamed away, then renamed back: `feed_versions` gains the tree's `store:…`
    subject and `feed_moves_said(stores, jobs, stood)` names it, with `store:` itself unmoved (planner: so, § The
    trial). **Stop-if:** it does not: the feed half is open; say so under R02 and report row 1 as standing, not
    struck.
- **Every holder**, printed: `git grep -n "overshot" -- promptpotter tests`;
  `git grep -nE "workspace_storage|campaign_storage|LeafBytes|inner_trees\(|_inner_parts" -- promptpotter tests scripts`;
  `git grep -nE "ray_page|RAY_INNER_KINDS|build_family_ray" -- promptpotter tests scripts`;
  `git grep -n 'f"Round {' -- promptpotter`. A holder outside the file set that a link's decision would have to
  change is a cut (common.md § Census).
- `python scripts/offline_run.py --digests` at base (numbers above) and `python scripts/complexity_ledger.py`'s
  `package_lines`, `test_lines`, `test_facts`.

## Link 2: an account's bytes are its tree's and every inner tree's it owns (row 2)
**Wrong (at base):** Symptom 2.
**Owns:** `storage_report.py::workspace_storage`, `campaign_storage`, `_campaign_split`, `LeafBytes`,
`WorkspaceStorageResponse` and every holder: `read_params.py:823,835` (the two served reads, unchanged calls);
`promptpotter/infrastructure/store/layout.py::inner_trees` (`:140`, the one walk of the registry, unchanged) and
the new def beside it; `reset.py::_inner_parts` (`:55-60`) and its one caller (`:134`).
**The decision:**
- **One def says "an account's part of each inner tree".** `layout.py::inner_parts(projects_root, tenant_id)`
  yields `(part, owner)` for each `inner_trees(projects_root)` entry whose name spells an owner and whose
  `tree / tenant_id` is a directory (its docstring takes `_inner_parts`' two lines). `reset.py::_inner_parts` goes:
  its caller reads the parts off `inner_parts` (`:134`), and `storage_report.py` reads the same def with
  `stores.shared_root` and `stores.base_dir.name`. A tree whose name spells no owner stays `inner_trees`' to say
  (`unowned_inner_trees`, unchanged).
- An account's part is counted under the ROOT campaign of its owner path (`owner[0].campaign_id`): what a delete of
  that campaign frees (`campaign_store.py:439-451`).
- A campaign's `LeafBytes` (`WorkspaceStorageEntry.on_disk`, and `campaign_storage`'s answer) is its own dir's
  split PLUS each owned part's, leaf by leaf: a file under a part's `campaigns/<inner id>/` by the rule
  `_campaign_split` applies today (`_leaf_of` against that inner campaign's dir, the connector split included); any
  other file of the part (its `.workspace/`) as `Leaf.UNCLASSIFIED`. "Every byte lands in exactly one leaf" (the
  module's first line) holds over the wider set. One def builds it, read by both `campaign_storage` and
  `workspace_storage`.
- A part whose root campaign the account does not list (an orphan the sweep has not reclaimed,
  `jobs/reaper.py::reclaim_orphan_inner_trees`) is counted in `other_bytes`, so `total_bytes` holds every byte under
  the account's tree and its parts exactly once. `unowned_inner_trees` is unchanged.
- **Three descriptions in this file go false by the above and are reworded here**, then regenerated (§ The keys):
  `LeafBytes.total` (`:53`, "The whole campaign dir: the sum of `leaves`." → the campaign's dir and its part of
  each inner tree it owns: the sum of `leaves`); `WorkspaceStorageResponse.total_bytes` (`:103`, "campaigns +
  other" → say the campaigns' figures hold the inner trees they own); `other_bytes` (`:119`, "Everything else under
  the tenant: …" → add the account's part of an inner tree whose root campaign it does not list). No field is
  added or renamed. `served_dashboard.py:277`'s `overshot` description is r24d's file: the lander's (§ Lander's
  checks 2).
**Probes:** `git grep -n "tree / tenant" -- promptpotter` names `reset.py:59` alone at base and the new def in
`layout.py` alone here (spelled once, both sides, in the file that owns the registry);
`git grep -cw "_inner_parts" -- promptpotter` **2 → 0**; `git grep -c "inner_parts(" -- promptpotter` **2 → 3**
(the def, the reset's read, the report's); `git grep -c "inner_trees(" --
promptpotter/application/maintenance/storage_report.py` stays **1** (the unowned trees'); the three descriptions
before → after, and `SERVED_CONTRACT` `b979041b414e63df` → its new value; the census throwaway on the leg copy:
`total_bytes` **5,630,343 → 14,292,004** (its own plus the 8,661,661), the
`promptpotter-self.smoke__bd91d2` entry's `on_disk.total` grown by exactly the part's bytes, `sum(leaves) == total`
on every entry, and "bytes under the account's parts that no figure counts" **8,661,661 → 0**. (The byte counts are
the planner's leg entry's; yours may differ by a few bytes of stamps: the equalities are the bar.)
**Gate:** decisions, requests, derived UNMOVED on every leg.
**For the lander's ledger:** strike **The storage total omits the inner trees an account owns**.

## Link 3: an inner row on an enclosing cycle's ray names its cell, its outer arm and its inner round (row 6)
**Wrong (at base):** Symptom 3.
**Owns:** `cycle_state.py::CycleState.ray_page` (`:788-789`) and its one caller, `family_ray_queries.py::_page`
(`:40`, unchanged: it already passes `inner=cycle.depth > 0`); `narration.py` (the words' owner; `Said`: "every
medium renders it as served, none rewords it", `domain/said.py:16`, so the wording is the domain's, never
`family_ray_queries.py`'s nor the webapp's), its three composers of a round's lead (`:199`, `:289`, `:294`);
`RAY_INNER_KINDS` (`:400-402`).
**The decision:**
- **One def spells a round's lead:** `narration.py::_round_lead(n) -> str` (`f"Round {n}"`), read by the three
  composers (`:199` `… restated`, `:289`, `:294` `… · your arms`) and by `on_enclosing_ray`, so the lead the second
  reader strips is the one the composers wrote, and a wording change moves all four. The arms gate's held row
  (`:426`, `f"Round {live}"`, a sentence's subject, not a row's lead) stays as it is.
- `narration.py::on_enclosing_ray(line: Narrated, by: SpawnedBy) -> Said`: an inner run's line as its enclosing
  cycle's ray says it, composed by the domain for that second reader (`Said`'s "none rewords it" binds the media;
  this is the words' owner saying a second line, as `_restated` words a close a second way). Label:
  `"{by.task} · {host} · {own}"`:
  - `by.task` WHOLE, never its tail: on the leg, `justlogic/d234/seed-0` and `justlogic/d234-held/seed-0` are two
    cells of one arm, and the planner's first trial, which named the tail, gave 30 of 35 labels to two inner cycles;
  - `host` is `"{by.role} of outer round {by.round}, arm {by.individual_id}"` (`origin`, `panel`, `bench`: on the
    leg the origin arm buys a `bench` cell beside its `origin` cells), and `"outside a measured pass"` where
    `by.role` and `by.individual_id` are unfiled (their descriptions, `records/lineage.py:86-94`);
  - `own` is the line's label, a leading `_round_lead(line.round)` read as `f"inner round {line.round}"`
    (`str.removeprefix` on the round the line itself names, `Narrated.round`; no pattern match, and no second
    spelling of the lead).
  Every other field of the `Said` is unchanged. The arm is named by its 16-hex id: the inner ledger files no arm
  label, and joining the outer's labels in would be a second read. Filing the label is r02b's (§ Successor).
- `CycleState.ray_page`: where `inner` and `self.facts.spawned_by` is filed, each row's `said` is
  `on_enclosing_ray(row.row, by)`; a cycle in an inner tree that filed no spawn line (a rebase pair,
  `hierarchy_listing.py:231`) keeps its rows as they are: nothing is known of its host, and nothing is invented.
- The inner cycle's OWN readout, chat, dashboard and steps read (asked at its own address, `inner=False`) are
  untouched: there "Round 1" is its round.
- `StepFacts.round` stays the round the record names (the inner's), `parent` the inner cycle: no shape moves.
  `_CURATION_TAG` (`family_ray_queries.py:23-29`) hashes `narration.py` and `cycle_state.py`, so every ray validator
  moves at the deploy: no stale 304.
**Probes:** the census throwaway on the leg copy: of the 65 steps of another cycle, those whose label or detail
matches `Round \d` anywhere, case-sensitive (the new labels say `outer round N` and `inner round N`), **63 by
label at base, the detail count the census's to print → 0**, and those whose label contains `inner round`
**0 → 63** (a count of labels
STARTING `Round ` would read 0 even if the lead were never matched: it is no probe); the 2 that are not round rows
printed before → after (each now led by its task and host, its own label kept); labels shared by two inner cycles
**0** (the 21 inner cycles' spawn lines are 21 distinct `(round, arm, role, task)`); the same read asked at one
inner cycle's own address serves `Round 0/1/2` as at base.
`git grep -c 'f"Round {record.round}' -- promptpotter/domain/narration.py` **3 → 0** and
`git grep -c 'f"Round {' -- promptpotter/domain/narration.py` **4 → 2** (`_round_lead`'s own and `:426`);
`git grep -c "def on_enclosing_ray" -- promptpotter/domain/narration.py` **0 → 1**;
`git grep -c "on_enclosing_ray" -- promptpotter` is 3 (the def, the import, the call).
**Gate:** decisions, requests, derived UNMOVED on every leg (§ The trial).
**Stop-if:** a journeys fact reads a step's label and goes red: stop, named (the holdout is not yours). An inner
step still serves `Round \d` in its detail after the link (a line whose detail words its own round): stop, named
with the row; the root rule does not say how a detail is re-said.
**For the lander's ledger:** strike **An inner run's steps read as the outer's rounds**.

## Link 1 (LAST): an overshoot is filed where its bill is (row 3)
**WAITS-ON (content; checked after link 3's push, the tip proof of links 2-3 and the push of `arc/r02`):**
`git fetch origin`, then `git grep -c "usd_sum(before.at_most_usd" origin/release/next --
promptpotter/domain/money_fold.py` prints 1: r16's link 2 has landed its two differences in `_cost_of`. **If it
does not, do not build this link:** the chain ends green at links 2 and 3, the report says `link 1 NOT RUN: r16's
lines are not on release/next`, row 3 stands under R02, and a later chain `r02c` carries this section as written.
**Its base:** r16's lines, never `838b8db73`'s: `git checkout -B arc/r02-2 origin/release/next`, and that commit is
`<BASE-1>` (print its sha). This link edits one file that links 2-3 do not touch, so its branch carries it alone;
push `arc/r02-2` (its `wip:` saves too). Lines below are cited at `838b8db73`; on `<BASE-1>` find them by name (at least one
lower: r16's import line). If `origin/arc/r02-2` exists, continue from it.
**Wrong (at base):** Symptom 1.
**Owns:** `money_fold.py::MoneyFold._cost_of` (`:449-465`), the `spend` import (`:23-38`) and every reader of
`Money.overshot` (`:156`), unchanged: `served_dashboard.py:810-812` (reads the cycle's own ledger key: now right
for an outer too), `:277`, `:383`, `:710`; `dashboard_rows.py:324`; `views/render/answers.py:133-134`.
**The decision:**
- In `_cost_of`, the excess a call moved (`was` → `past`) is filed under every ledger its bill is filed under:
  `for ledger, _ in self._filings(call.ledger, call.resource, call.parent)`, skipping a `None` ledger per filing
  (so the `call.ledger is not None` test at `:455` goes), each `self._overshot[ledger] = ….past(was, past)`.
  `_filings` (`:486-495`) is the one walk up a call's job chain to each spawned job's spawner; nothing new is
  spelled. `Money.overshot`'s comment (`:155`) says it in one line: by each ledger a call's bill is filed on, its
  own and each spawner's above it.
- **A call counts as past its hold by r16's compare rule, not a raw `>`.** r16 leaves `was` and `past` as
  `max(0.0, usd_sum(…, -held))` and the test as `past > was`; this link fans that count onto every spawner's
  ledger, so it fixes the test where it stands: `usd_room(usd_sum(past, -was)) > 0` (`spend.py::usd_room`, the room
  a compare reads; add it to the `spend` import beside r16's `usd_sum`). No other line of r16's is reworded.
**Probes:** `git grep -c "self._overshot.get(call.ledger" -- promptpotter/domain/money_fold.py` **1 → 0**;
`git grep -c "_filings(" -- promptpotter/domain/money_fold.py` **3 → 4** (a bill's, a replay's, the def, and now an
overshoot's); `git grep -c "> was" -- promptpotter/domain/money_fold.py` **1 → 0**;
`git grep -c "usd_room" -- promptpotter/domain/money_fold.py` **nothing → 2** (the import, the compare).
**Proof, two throwaways, each printed at `<BASE-1>` and here:**
1. The fold alone: a `MoneyFold` fed a run hold on ledger A, a spawned job hold under it whose ledger is A, a call
   hold under that on ledger B bound at $0.02, and a $0.05 bill of that call (`tests/rules/test_money_admit.py:132`'s
   helpers show the record shapes): before `overshot` = `{B: 1 call, 0.03}`, here `{B: …, A: 1 call, 0.03}`; the
   same call with no spawned hold above it files on its own ledger alone, both sides; and a call billed to exactly
   its hold in parts whose float sum leaves a residue counts 0 calls here.
2. The row's own re-test ("an L4 outer's dashboard serves its inner calls' overshoot"), on the leg copy: pick a
   real inner call's hold on the copy's charge book, append one bill of it past its bound, then read the OUTER
   cycle's served dashboard: `overshot.calls` **0 at `<BASE-1>` → 1 here**. This proves what the first cannot: that
   a real inner call's hold chain on the outer's book carries a spawned hold whose ledger is the key the dashboard
   reads (`stores.charges.held_on(<outer ledger>)`, `served_dashboard.py:810-812`).
**Gate:** `python scripts/gate.py --against <BASE-1>` and `--digests` both sides: decisions, requests, derived
UNMOVED on every leg (§ The trial); `build_specs.py`, `build_ts_types.py` and `gate.py --only served-values` leave
every generated file unchanged.
**Stop-if:** the second throwaway stays 0 here: stop link 1, named; the row is not closed by the fold alone, and
the report says which hop of the hold chain is missing. A served overshoot on any leg is non-empty before or here
(then a leg does judge it: name the leg and both figures, and go on only if the outer's figure is its own plus its
inner runs'). `<BASE-1>`'s `_cost_of` does not read as the WAITS-ON grep implies: stop, named.
**For the lander's ledger:** strike **An outer's served overshoot shows its own calls alone**.

## Successor r02b (NOT this chain; planned here so nobody re-derives it)
**Root, same R02:** the tree a cell's inner campaign lies in is its ASKER's, so a fork's cells run in the fork's own
tree as every other cycle's do, and the asker is the tree's name, filed nowhere else. **R02 closes when r02b
lands.** No operator gate stands before it: the root rule and the migration rule decide it (§ Told to the operator).
- **Why not here:** no leg or edge world forks an L4 outer, and a code chain adds no scenario, so r02's `--against`
  cannot show the move. Holdout `h02` first, on its own branch.
- **The map h02 proves, a fact per case.** READ off the code, never run: at base a fork minted in-process
  (`resume --on-divergence fork`, the spawn context published before the fork moved the cycle id,
  `open_cycle.py:299-300`) opens its seats in its PARENT's tree (`spawn.py:170,310,340` read `ctx.inside[-1:]`), so
  a cell whose inner campaign its parent left unfinished is RESUMED there (`_open_seat` `:259-272`), while the same
  fork resumed in a new process (`session.py::inner_spawn_of` `:286` takes `session.hop`) opens its seats in its
  own tree and MINTS that campaign fresh; only the transcript read still finds the first one, by `_ran_where`'s
  walk up the fork chain. So base is already no rule: one fork resumes or mints by a process boundary. After r02b
  both mint fresh in the fork's tree, and reused calls replay from the caches. Run data moves: one step.
- **Decided shape:** the spawn context is published once the cycle id is final (or `retarget_inner_spawn` re-reads
  `inner_spawn_of`), so `inside[-1]` is the asker; `session.py::retarget_inner_spawn`, `spawn.py::_forked_from`,
  `_ran_where`'s chain walk and `_reclaim_forks_partial` go; `SpawnedBy.cycle_id` (read only to find an asker that
  is not the tree's owner) and `_Hang.asker` / `unplaced_reason(asker_listed=…)` go with it, which moves the
  landing key and carries the step: each inner campaign whose spawn line names a cycle other than its tree's owner
  moves to that cycle's tree; one the target tree already holds by that id refuses the landing, named.
  `docs/concepts/l4.md:126` and `application/CLAUDE.md`'s "a fork moves only the asker" are re-said.
- **Then, in the same chain, row 5: one def opens a cycle's inner tree and hangs what lies in it** (after the asker
  goes, so the def takes no siblings). At `838b8db73`, `hierarchy_subtree.py::_Build.holding` (`:467-488`) and
  `_Build._inners` (`:540-552`) each open `inner_tree(stores, (hop,))`, load what lies in it and call `_hang`
  (`:505-514`), bounding the depth by two spellings. `_Hang` (`:433-456`) owns the walk of one hop of a nested
  address: today's `_Build._hang` becomes its constructor (a classmethod taking the tree, the campaign, its cycle
  and the moment); ONE def on `_Build` yields, for a cycle, its inner tree and each readable campaign in it with its
  `_Hang`; `_inners` reads it for every cycle and keeps what it does with the result (`hang.host.inner.append`,
  `unplaced`, `cycle.unreadable`); `holding` reads it for the hop its address names and raises
  `NotFoundError("No hierarchy entry at …")` where it yields nothing. No served value moves. Probes:
  `git grep -c "inner_tree(" -- promptpotter/application/hierarchy_subtree.py` 4 → 3; `git grep -c "self._hang("`
  there 2 → 0; the file's `git diff --shortstat` net negative. Proof:
  `tests/journeys/served_leg.py::nested_reads_as_top` green, no derived file moved, and the hierarchy read of the
  L4 campaign and `_Build(None).holding(stores, <one inner campaign's address>)` dump equal before and after
  (`model_dump_json`). **Two decisions r02b's planner makes, not its runner:**
  1. *The depth.* `:480` (`len(inside) >= MAX_CYCLE_DEPTH`) is the absolute bound; `:541` (`depth > 0`) is a
     caller's budget, which `:785` (`_Build(None).campaign(…, depth=0, hang=None)`) sets to 0 to build a campaign
     without its inners; they meet only through `:486`. The one def takes the remaining `depth` (`holding` passes
     `MAX_CYCLE_DEPTH - len(inside)`), and `:712`, `:785` join its Owns.
  2. *Every campaign, or the one an address names.* The def walks (`walk_campaigns`, whose unreadable manifests
     `_inners` reports), and `holding` picks its name from the walk; a flag its callers pass to steer it is what
     the root rule forbids. Say whether a deleted-lifecycle campaign that `load_campaign` returns is in
     `walk_campaigns(None, lifecycle="all")`: if it is not, that is the link's stop.
- **The arm's label on an inner row.** r02's link 3 names an inner row's outer arm by its 16-hex id, to a person.
  `spawn.py::_spawn_provenance` (`:118`) knows the arm's label when it writes the spawn line and `SpawnedBy` does
  not file it. Filing it moves the landing key, and r02b already moves it for `SpawnedBy.cycle_id`: r02b files the
  label there and `narration.py::on_enclosing_ray` reads it.
- **Files:** `inner/spawn.py` (shared with r16b, which owns `:364-386`; and off `:273-277`, R21's row, `r21b`'s),
  `session.py`, `initialization/open_cycle.py`, `domain/records/lineage.py`, `hierarchy_subtree.py`,
  `domain/narration.py`, `maintenance/steps.py`, `connector.py::CellHop`'s comment. Keys: L (one step), T unmoved
  expected.
- **Holdout `h02` (a judge chain, planned NOW beside r02, never a link; it touches no `promptpotter/` file):** a
  leg where an L4 outer diverges on resume and forks in-process, runs a round, pauses and resumes in a new process;
  rules: every cell row of the fork reads its transcript (none `GONE`); no inner campaign whose spawn line names
  the fork lies in another cycle's tree; the fork's requests and decisions are equal whether its second half ran in
  one process or two. It is frozen on `scn/r02b`, red by design where base borrows the parent's tree; `r02b` bases
  on `scn/r02b` and turns it green.

## Told to the operator (decided by the root rule and the migration rule; nothing here is asked)
- **A forked self-optimization run keeps its cells' inner runs in its own tree.** Today a fork made during a resume
  continues its parent's unfinished inner run only until it is next resumed, then starts it fresh in its own tree.
  After r02b a fork's cells always run fresh in its own tree; reused calls replay from the caches. Keeping the
  borrowed tree would be a second walk beside the one mechanism: the root rule decides.
- **Existing forks' cells move at the landing**, by one step; a file the step cannot translate (an inner run of
  the same id already in the fork's tree) refuses the landing, named. The lander counts them on the desk and the
  box first (`land-data --dry-run`); only a real collision found there is asked.
- **Three served descriptions change their words at link 2** (a campaign's size, the account total, "everything
  else": each now also counts inner runs), which moves the served contract, named.

## Lander's checks
1. **Row 2 on the desk:** the account's storage read (`read_params.py:835`) before and after: the
   total grows by the bytes under `.inner/*/<tenant>`; each L4 campaign's row by its own trees'.
2. **One description is yours to reword, after link 1 and r24d's landing, then regenerate:**
   `served_dashboard.py:277` `overshot` ("The cycle's calls billed past their hold" → its calls and its inner
   runs'). **Regenerate, never merge**, after the cherry-pick: `build_specs.py`, `build_ts_types.py`
   (`docs/specs/openapi.generated.json`, `webapp/lib/api/types.generated.ts`, `served_contract.py`) and
   `complexity_ledger.py::BASELINE`; link 2's three reworded descriptions in `storage_report.py` are the only
   reason the contract moves.
3. **Invariants for a judge chain (holdouts, not built here):** on the nested legs, no step of an outer cycle's
   steps read whose `parent` is another cycle has a label or detail matching `Round \d` anywhere (case-sensitive), and every such
   round row's label contains `inner round`; an account's storage `total_bytes` is no less than the bytes under
   its inner-tree parts; a world knob that bills one inner send past its hold, and the rule that the outer's
   served `overshot` counts it.
4. `git diff 838b8db73 <arc> -- tests/journeys scripts/offline_run.py scripts/offline_world.py scripts/leg_store.py
   scripts/gatehouse scripts/gate.py promptpotter/infrastructure/landing_key.json
   webapp/lib/served-values.generated.ts` is empty, and its `webapp/` and `docs/specs/*.generated.*` hunks are
   description lines alone (regenerated at 2). The same for `arc/r02-2` against its `<BASE-1>`, with no generated
   hunk at all.
5. **Link 1 and r16:** `arc/r02-2` is cut on r16's landed lines (`_cost_of`'s two `usd_sum(…, -held)` differences,
   `NodeCalls.plus`, the `usd_sum` import), so it cherry-picks with no conflict; after it, `_cost_of`'s loop reads
   `_filings` as `_file` does and its test is `usd_room(usd_sum(past, -was)) > 0`. If the report says
   `link 1 NOT RUN`, row 3 stands and `r02c` carries the link.
6. Ledger (yours; the report carries each row closed or reworded, verbatim): rows 2 and 6 struck; row 3 struck if
   link 1 ran; row 1 struck from R02 (its feed half closed at base) and its evidence half filed under R24 as **A
   `Validated` hands its body what it located** (keep `evidence/read.py::evidence_version`, `subject_evidence`,
   `_Located`, "the validator hands its location to the body" and the `_at` spy re-test; drop the `stores_found` /
   `io.py::stamp` clause, the first root clause and the first re-test clause). R02's heading reads "2 rows stand"
   and its table row "PARTLY · 2 rows (the fork's tree and the nested walk, r02b) · L" (3 rows, with row 3 for
   `r02c`, if link 1 did not run). **R02 closes at r02 + h02 + r02b; it is open until r02b lands.**

## Report (`out/r02-report`, ≤400 words, then appendices)
Opens with a checklist, each item `run` or `NOT RUN: <why>`: the census (four re-tests at base, printed); each
link's probes before → after; `gate.py --changed` and `gate.py --only served-values` (unchanged) per link;
`build_specs.py` and `build_ts_types.py` per link (link 2: the three description lines and `SERVED_CONTRACT`
old → new; links 3 and 1: nothing moved); `gate.py --against 838b8db73` at the tip of links 2-3 and
`--against <BASE-1>` at link 1's; `--digests` both sides; link 1's WAITS-ON, its result and `<BASE-1>`'s sha. Then
per link: the commit, +added/−deleted under `promptpotter/` and in test code (`git diff --shortstat`),
`test_lines` and `test_facts` before → after, any `BASELINE` raise with its reason; per optimizer whether
decisions, requests and derived moved (expected: none).
**Appendices (no limit):** "Rows closed" (bold titles) and each ledger row closed or reworded, verbatim (row 1's
text under its R24 title); "Standing under R02" (rows 4 and 5 with § Successor's shape as found; row 3 if link 1
did not run) in place of common.md's "Rows to file"; "Symptoms"; the leg-copy throwaways' output before and after;
each fact deleted or rewired, with why; the one description left for the lander; the CHANGELOG lines; the base
sha and `git log -1 --format=%cd origin/main`; the lander's checks listed as owed.

## CHANGELOG (the lander's; the report carries these lines; `### Fixed`, plain words, under `[Unreleased]`; the third only if link 1 ran)
- **Storage counts self-optimization runs.** The storage page left out the inner runs a self-optimization campaign
  holds, so a campaign could show far less than deleting it frees. A campaign's size and the account total now
  include them.
- **A self-optimization run's steps say which inner run they belong to.** On the outer run's step list an inner
  run's rounds read "Round 1", as if they were the outer run's. Each now names its task, the outer candidate it
  measures and its own inner round.
- **Calls billed past their hold show on the outer run too.** An inner run's call that billed more than was held
  for it showed only on the inner run's page; the self-optimization run above it now counts it.

## Symptoms demand
A smell you saw in a file the link owns is fixed there and named in that link's commit-body bullet "smells fixed"; one
that does not fit, and every smell in a file you do not own, is one line of the report's "Symptoms" appendix
(`file:line`, symptom, suspected root), never a ledger row (§ House rules 1). Already seen while planning, outside
this chain's set (report them, do not fix): Symptoms 4 and 5 above (r02b); `spawn.py:273-277` tells an arm's
refusal by its `code` string (R21's row, `r21b`); `evidence/read.py:338,346,483` locates a subject twice per read
(row 1's half, under R24); an inner row names its outer arm by a 16-hex id (the label is unfiled: r02b);
`served_dashboard.py:810` reads the charge book per dashboard for one key.
