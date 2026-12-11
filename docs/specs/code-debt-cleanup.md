# Code-Debt Cleanup — debt by root

Debt is filed under the root that dissolves it (root `CLAUDE.md` `<root-sequencing>`, `<root-fix>`). Progress is open
roots and the sum of their probes; the row count under them is a reading aid.

1. A chain's brief is one root and all its rows, re-tested in its census. It ends on the root's zero probe, or says
   which rows stand and why, under the same root: never a new title. A row ships by being deleted.
2. A landing that leaves a row it spawned is not done; transition code kept "until he decides" means the decision is
   asked first.
3. A new row names its root, or argues a new one in two lines. A second sighting of a root's symptom edits its row.
4. A nit in a file the chain owns is fixed; in any other file it goes to § Nits (a file and a grep, never prose), which
   the next owner of that file empties. A landing's diff may only shorten § Nits.
5. Measurements, flakes and unreproduced sightings live in [`gate-readings.md`](../operations/gate-readings.md); they
   enter here only when a root is named. Decisions live in [`roadmap.md`](roadmap.md) § Forks left to the operator,
   each with the root it blocks; a blocked root is asked before any free chain is picked.
6. Order: dependency, then centrality to the end state, then file-disjoint roots abreast (four lanes; `→` inside a
   lane is serial). "Free of keys" never picks, defers or batches: a key move rides with its root.
7. A root's heading carries its probe and today's count (`git grep -cE` hits / files over `promptpotter/` unless a path
   is named); a landing that raises one is not done. A step is proven on a copy of a real home, walked twice.
8. Each row: `file::symbol`, the defect, the root, **Re-test:** the command or question that says it still stands; run
   it before acting. A row's own "Rides with: area NN's chain" tag is superseded by the root it sits under.

Keys a root's landing moves: **P** potter's behaviour key · **B** every built-in's key or `WORLD` · **L** the landing
key (one step) · **T** a treatment digest, cell address or bank cut (voids seats and banked cells) · "unv." = no row
or plan states it. Decisions: [`roadmap.md`](roadmap.md) § Forks left to the operator.

| Lane | Root | Invariant | Status | Probe today | Keys | Needs / operator decision |
|---|---|---|---|---|---|---|
| A 1 | R04 | a launch is its job's lines | PARTLY | `LaunchRequest`, `Launched` 64/8 | L | decided 12-11: the two carriers go |
| A 2 | R05 | a fork's ask is its start | PARTLY | `class ForkStart` 1 | L | decided 12-11: the `cycle_minted` lines are wiped |
| A 3 | R01 | a command is decided by its handler | OPEN | `Applier(` 18/5 · `inner_refusal` 21/4 | L | R04; decision: a last claim's refusal |
| A 4 | R06 | `Stores` is the opened account | OPEN | `Stores` 491/78 · `type_cycles` 6 | none | R01; alone, last |
| A | R03 | every holder is a job; one gate per jobs dir | PARTLY | `hold_cycle`, `hold_pass` 0 · 5 rows | none | rides the first link opening `interlock.py` |
| A | R02 | an inner run differs in values | PARTLY | four retired names 0 · 6 rows | L | rides the first link opening `inner/` |
| A 5 | R07 | who an account is, is a log | PARTLY | `_append_audit` 5/1 | L | the one confirmed box step |
| A 6 | R08 | a box fact is a box line | OPEN | `NOTICES_FILE`, `bulletin_board` 14/5 | L | decided 12-11: notices stay; its two rows |
| B 1 | R13 | a fact is filed once; state is its fold | PARTLY | none yet · 16 rows | L, B unv. | — |
| B | R14 | a fault is a filed fact | OPEN | none yet · 5 rows | L unv. | beside R13 where files allow |
| B 2 | R15 | a stop is declared at one door | OPEN | none yet · 5 rows | L, B unv. | R13; decision: a run's budget read live |
| B 3 | R16 | a hold is what the caps can spend | PARTLY | none yet · 4 rows | B unv. | R15 |
| B 4 | R17 | a served code is a type | PARTLY | `code="…"` literals 145/56 | L | — |
| B 5 | R18 | every file one `KINDS` row; a landing waits on what it reads | PARTLY | none yet · 4 rows | L | decided 12-11: charges and definitions survive a wipe |
| C 1 | R23 | one `Resolution` reads a run | OPEN | none yet · 9 rows | B unv. | decision: a cycleless log's scorer |
| C 2 | R21 | one typed node document | PARTLY | `dict[str, Any]` 522/126 | L, P (T unless proven) | decision: `answer_format` |
| C 3 | R10 | an optimizer is a manifest of library members | PARTLY | `Proposer` subclasses 7/4 | L, T, P, B | — |
| C 4 | R19 | an identity names what was measured | OPEN | none yet · 6 rows | T | decided 12-11: each stratum seeded by its key |
| C 5 | R22 | a bench read is one type; the panel is a monitor | PARTLY | none yet · 5 rows | L, B unv. | decided 12-11: the defaults stand |
| C 6 | R27 | potter's wire is declared | PARTLY | none yet · 5 rows | P (paid) | decided 12-11: critique sees task and prompt; lists capped; derived text untrusted |
| C 6 | R28 | a matcher declares its contract | PARTLY | none yet · 2 rows | T unv. | — |
| D 1 | R29 | the offline world owns its clock and doors | PARTLY | none yet · 17 rows | B | first: every chain pays it |
| D 1 | R30 | the gate answers from what changed | PARTLY | none yet · 8 rows | none | first: every chain pays it |
| D 1 | R20 | env, home and public host read once | PARTLY | none yet · 3 rows | none | — |
| D 1 | R25 | a served value is its aggregate plus the live round | PARTLY | none yet · 5 rows | none | — |
| D 2 | R24 | one wire model per subject | PARTLY | `p_served` 34 · `p_unread_fields` 1 · 37 files | none | R01, R13; decision: the served-unread fields |
| D 3 | R26 | every pane through `Pane` and `ReadState` | OPEN (unpaused 12-11) | none yet · 11 rows | none | decision: two tones |

Done, no heading: R09 knobs are served from their model (its leftover is in § Nits) · R11 the gate states the piece
order (`piece_edges` 402, a count that only falls) · R12 the browser's command door is generated.

## R04 · A launch is its job's lines: the mint runs in the job's process; no carrier

Lane A, first · **PARTLY** · probe: `git grep -cE "\b(LaunchRequest|Launched)\b" -- promptpotter` 64 / 8 files
(`HeldLaunch` 0) · keys: L if a box-line kind is added · files: `initialization/stages.py`, `open_cycle.py`,
`jobs/launcher/`, `runner/entry.py`, the four doors · needs: the decision first, `LaunchRequest`/`Launched` go
([`roadmap.md`](roadmap.md) § Forks left to the operator).

- **A held job has no exit between its dispatch's answer and `job_cycle`** (carriers-go, 12-10): `stages.py::launched`
  closes its guard on answering inline jobs and the caller reopens one at `job_cycle`; a crash between leaves a HELD
  job to the sweep. Root: the mint runs in the job's process (the operator's call: it moves a REST mint's refusal
  to the job's ended line; `LaunchRequest` and `Launched` go with it).
- **`Launched.exits` has one reader** (carriers-go, 12-10): `cli/commands/launch.py`; a job's end is already a box
  line.
- **The carry past a launch's ack is spelled at four doors** (carriers-go, 12-10): `routers/commands.py`,
  `host_surface.py`, `cli/commands/launch.py`, `worker.py`.
- **`stages.py` is named for stages its classes no longer are** (carriers-go, 12-10): it holds the request, the
  answer, `hold` and `job_cycle`. Root: a rename with its doc rows.
- **`enter_cycle` closes its dead bench outside the `try` that lets its projections go** (start-in-the-run,
  12-11): `open_cycle.py::enter_cycle` calls `close_dead_bench` after its `except BaseException`, so a raise there
  leaves the ledger's index pinned in the process, with RUNNING appended. Root: the entry's every statement past
  `projecting()` sits in the one `try`. **Re-test:** the `entered` rows of
  `test_how_a_raise_in_each_window_of_a_held_jobs_run_reads` read let-go `True`.
- **A cancel at a fork's move is unsaid** (start-in-the-run, 12-11; read, not reproduced):
  `open_cycle.py::onto_fork` awaits `asyncio.to_thread(_rebased, …)` bare, reached from `entry.py::_run_line` and
  `open_line`. A cancel surfaces there while the thread supersedes the parent and appends RUNNING on the fork; the
  job's exit reads a started job's interrupt as its runner's. Root: every off-loop step that writes a line runs to
  its end (`completing`), its cancel raised where the region declares. **Re-test:** a cancel during `_rebased`
  reads as a pause on the fork.
- **The job's exit decides the stamp a second time** (start-in-the-run, 12-11): `JobRegistry.release` answers the
  cycle, then `Opening.__exit__` drops it where `stop == self.fork`. Root: an untaken fork is on the job's lines,
  so `release` answers none for it. **Re-test:** `git grep -c "stop != self.fork" -- promptpotter` is 0.
- **A head-to-head's end lines name no arm key** (x23-launchverbs, 12-03): `views/render/answers.py::command` says
  each job by its `what` (campaign/cycle), so a terminal reader maps arms by campaign. Root: `LaunchedJob`/`Job.what`
  carries no arm seat. **Re-test:** `head-to-head`'s end text names each arm key.

## R05 · A fork is its mint and its supersede; its ask is its start

Lane A, after R04 · **PARTLY** (`2dc5b6916`) · probe: `git grep -c "class ForkStart" -- promptpotter` 1 · keys: L;
arm labels unv. (P if a label reaches a request) · files: `command_payloads.py`, `commands/launching.py`,
`records/lineage.py`, `cycle_index.py`, `cycle_state.py::_index_of` · needs: the decision first, the wipe of
`cycle_minted` lines ([`roadmap.md`](roadmap.md) § Forks left to the operator).

- **A fork's ask and its start are two kinds, its start spelled twice** (wr2-twins, 11-29; x21-payloads, 12-03; one
  fact, filed twice until the reshape): `domain/command_payloads.py::ForkStart` is the operator's ask: null clears,
  untyped wire strings and drawn `ParamIntent` rows. It mirrors `records/lineage.py::CycleStart`, and
  `commands/launching.py::fork_start` freezes it against the served pipeline into
  `domain/records/lineage.py::CycleStart`, converting one into the other. One kind needs a pure "as asked" layer
  that `CycleConfig.laid` resolves without I/O, which means the served row menu is frozen on the mint. Root: one
  wire model validated into the record. Data: a wipe of `cycle_minted`. **Re-test:**
  `git grep -n "def fork_start" -- promptpotter` is 0; `git grep -c "class ForkStart" -- promptpotter` 1 → 0.
- **A fork's audit of a parent round reads the parent at its head** (x20-linewalk, 12-03, a symptom):
  `read_model.py::round_audits` reads the parent's audit as it stands now, not as of the fork's cut, so a parent that
  re-ran a round after the cut audits its re-run. **Re-test:** a fork's audit of a round below its cut is unchanged
  by the parent re-running that round.
- **An arm's label is reused across a fork's branches** (EP 08, 12-02): `domain/arms.py::arm_name` labels
  `C{round}.{index}` by position in the cycle, so two branches of one line both hold a "C11.3". Root: a label is
  unique per line, not per cycle. **Re-test:** no two arms of one line share a label.
- **The tree re-derives a parent's supersede forks from its children** (x14-reads, 12-02; its line half closed
  by store-callers): `hierarchy_subtree.py::_superseding` collects EVERY supersede-direction fork of a superseded
  parent off the child indexes, a relation `cycle_index.py::line_ending_at` (the latest successor alone) does not
  carry, while `CycleFacts.taken_forks` holds it and `CycleIndex` does not. Root: `CycleIndex` carries
  `taken_forks` (check `data_root.py::KINDS` for a landing-key move first). **Re-test:**
  `git grep -c "ForkDirection.SUPERSEDE" -- promptpotter/application/hierarchy_subtree.py` is 0.
- **A remembered pin is restored on its root hop alone, so a fork strands it** (operator, EP 08 live, 12-02; the
  viewed campaign is its line now, the leaf its served `live_cycle`): a cycle row a person clicked is
  remembered, and a campaign switch restores it where its root hop is listed (`workspace.tsx::resumed`), so a cycle
  a fork retired since passes; a pin moves onto a fork only with the latest-launch pointer (`followPointer`). Same
  fact in the store: `read_model.py::supersede_line` walks a line forward and `CampaignStore.line_to` walks it back
  on a loop of its own. **Rides with:** area 12's chain. **Re-test:** pin a live cycle, fork it (an offline run),
  switch away and back: the page reads the live cycle; one supersede walk serves both directions.

## R01 · A command is decided by its handler; an offer is the same function run dry

Lane A, after R05 · **OPEN** · probe: `git grep -cE "Applier\(" -- promptpotter` 18 / 5 files;
`git grep -c "inner_refusal" -- promptpotter` 21 / 4 files · keys: L (the command log) · files: `commands/`,
`command_kinds.py`, `command_payloads.py`, `phases.py` · needs: R04; the decision whether a last claim's refusal
withholds the offer ([`roadmap.md`](roadmap.md) § Forks left to the operator).

- **A pause's reason is filed and never read** (EP 08, 12-02): `pause --reason "…"` files its reason on the
  command, but `run_phase_control.py::RunControl.take_pause` words the stop `pause by {issued_by.display}`,
  so the readout's stop and the dashboard print "Paused by command: pause by default". Root: a commanded
  stop's detail is its command's reason and author. **Re-test:** a run paused with `--reason x` reads x in
  its stop.
- **A queued launch's ending files where an unasked one does** (w10-jobs): a released queued launch
  files on its box log ended line though its ask carries its command id. Root: a launch's ending is its command's,
  filed once by kind. **Rides with:** area 06's chain. **Re-test:** a released queued launch's ending is read off its
  command.
- **Propose reads the launch refusal, not its turn's** (x14-refuse, 12-02): a check-in's Propose is disabled
  by the draft's served `launch_refusal`, which also holds refusals that bar a launch but not a check-in turn,
  so a draft a turn could serve can read refused. Root: the draft serves its turn's own refusal beside the
  launch's. **Re-test:** a draft refused only for launch offers Propose.
- **An inner run's refused act says "not yours to set"** (webapp-v2 landing fix pass, 12-05).
  - `webapp/lib/hooks/useFiles.ts::useFiles` reads the path's own campaign (S1c), whose deep read serves `filable`
    without the kinds whose payload declares an `inner_refusal` (`hierarchy_subtree.py`), so no such control is
    offered. Its one `filable_refusal` still says "not yours to set" for those kinds, which is wrong for them.
  - Root: the offer and its reason are one domain rule, read by the dispatcher (`dispatcher.py::_inner_refusal`) and
    the served `filable` alike. The refusal is served per reason, as groups of kinds with their sentence, on the
    account read and the deep read. It reaches `command_payloads.py` (each payload's `inner_refusal`, this root's row
    "A command kind's inner refusal and retry match ride its payload") and `phases.py` (its `INNER_*_REFUSAL`).
  - **Re-test:** on a drilled-in inner run, no control for an inner-refused kind looks operable, and each says its
    kind's own refusal.
- **A command kind's inner refusal and retry match ride its payload** (x21-payloads, 12-03):
  `command_payloads.py::CyclePayload.inner_refusal` and `CommandPayload.unmatched` are per-kind facts beside
  `command_kinds.py::Row`, read by `dispatcher.py::_inner_refusal`, the dispatcher's retry match and `command_log.py`.
  Root: two `Row` fields, read by `kind`. **Re-test:**
  `git grep -cE "inner_refusal: ClassVar|unmatched: ClassVar" -- promptpotter` 14 → 0.
- **A read is filed as a command** (g3-schedule, 12-09): `list-api-tokens` appends `commands.jsonl` and moves the
  workspace feed, which is why the walk needs a writer project (`touch-writes`). Root: a read goes through a read
  route. **Re-test:** after the walk, the walk home's `commands.jsonl` is unchanged.

## R06 · `Stores` is the opened account; each part is handed the part it reads

Lane A, after R01, alone and last · **OPEN** · probe: `git grep -cE "\bStores\b" -- promptpotter` 491 / 78 files;
`complexity_ledger.py`'s `type_cycles` 6 · keys: none (the embedding API changes) · files: the 78 · needs: R01.

- **The layering is fictional at runtime**: the package holds no function-local import and its
  runtime file graph is acyclic, but 6 `TYPE_CHECKING` imports lie on a file-level cycle, so a
  type-only block hides each knot rather than cuts it. The knots left:
  - the store hub, three: `account_trail` and `dataset_access` type `stores.Stores`, while
    `spend_book` types `campaign_store.CampaignStore`. Each takes the whole hub
    where it reads one part. A protocol per part only renames the hub (wr4-hub was built that way and
    dropped). The root is that each part is handed the part it reads, which goes with `RunScope`'s
    fields. `account_trail` cannot be handed `campaigns` (b5-scope stopped there): `workspace_lines` reads
    seven `CampaignStore` members, and `campaign_store.py` imports `account_trail.py::bank_before_removal`
    back. Its cut is `workspace_lines` moving to its one caller, `application/account.py`;
  - `datasets/origin_readiness.py` types `pipeline_resolve.py::Resolution`, and no move names it;
  - potter's dispatch, two: `bundle.py` types `facade.py`, and `compose.py` types `bundle.py`.

  Action: each knot is cut at its root, held by `complexity_ledger.py::_type_cycles`. **Rides with:**
  the move that owns its files. **Re-test:** the `type_cycles` row of `BASELINE` falls to 0 with no
  module added to cut it.
- **The account feed never re-asks an exhibit's reads when the host's store moves**: a follower's
  view stands still. Action: the feed's subject includes the exhibit's. **Re-test:** the host's
  round closes; the follower's dashboard moves without a reload.
- **`ActiveSessionResponse` carries `hop` and `said` together only for an exhibit**: two shapes in one
  response. Action: one shape, the follow read as its own row. **Re-test:** every
  `/sessions/active` answer has one shape.
- **A follower reads with the host's whole `Stores`** (tv-2's access review): `exhibit.py::exhibit_stores`
  serves every host store, so the exhibit's ETag folds the host's command log, drafts and every
  campaign (`application/hierarchy_listing.py::entries_version`), an activity side channel; the raw cycle and campaign
  files a follower reads carry the host's `issued_by` principal (`ForkSpec`, `RebaseRequest`). The
  descent, the moment and the root are refused off the exhibit (landing 89's fix pass), each a
  check. Action: a `Stores` narrowed to the exhibit's campaign, so no read can name another, and the
  served files carry no principal a follower may not see. **Rides with:** the next access chain.
  **Re-test:** the exhibit's hierarchy ETag holds while the host edits a draft. w11-reads (11-28): this
  row is the root of the two above it. `exhibit.py::read_stores` hands the follower the host's
  `Stores`, so the feed, the session's shape and the follow check are each spelled per reader. The
  narrowed `Stores` lives in `infrastructure/store/stores.py`, and the three rows ride it (areas 13
  and 02). x16-acct (12-03): a follower's `Account` now reaches one campaign and the exhibit's listing, load
  and `store:exhibit` feed version stand on it; open are the descent (`Account.descend` carrying `reaches`)
  and `exhibit_stores` rebuilt on every `feed_versions` read (each reads the host user and the settings).

## R03 · Every holder is a job; one admission gate per jobs dir

Lane A, its rest rides the first link that opens `interlock.py` · **PARTLY** (mostly done) · probe:
`git grep -cE "hold_cycle|hold_pass" -- promptpotter` 0; 5 rows stand · keys: none · files: `jobs/interlock.py`,
`jobs/registry.py`, `store/io.py::ring`.

- **A registry's admission gate is its instance's, not its jobs dir's, and its OS lock per open file** (s2-holders,
  12-09; x23-box, 12-03; one fact, filed twice until the reshape): `interlock.py::AdmissionGate` nests by an `RLock`
  per `JobRegistry` and counts re-entry per instance, and `JobRegistry.attach` makes a new one per call (23 sites).
  Two registries on one jobs dir in one process do not nest: the second `take_lock` re-enters a per-process OS lock
  (fcntl) or waits on itself (msvcrt); a non-launching gate taken inside another instance's on the same jobs dir, in
  one thread, waits forever on `flock`. No path does today (whole suite under a nesting probe: 0). Root: one gate
  per jobs dir per process. **Re-test:** two `attach`es on one dir, nesting under one thread, return: they neither
  deadlock nor let a second thread in.
- **A doorbell rings only the tmp namespace it shares** (s0b-wake, 12-09, symptom): `store/io.py::ring` puts its bells
  in the machine tempdir, so under `PrivateTmp=true` (`deploy-linux/hardening.sh`) another unit's waiter is not rung.
  A claimant that dies holding its claim wakes its waiter only at the next release or a pause. Suspected root: the bell
  lives beside the subject it rings for; a waiter also wakes when the holder's lock dies. **Re-test:** two units
  with `PrivateTmp` on one store wake each other; killing a claimant wakes its waiter.
- **A resumed run's cycle is emptied under it** (W parity, 11-29): at `a94f68ad0` under a loaded desk, offline
  `capo/pressed-resumed` exited 1 at `runner/entry.py::close_cycle` → `bench/line.py::bench_line` →
  `pipeline_resolve.py::drawn_partition`: "cycle_cb299c43893b holds no bank partition". The cycle's directory was
  empty while the run held it. The same leg is green at each of W's six remainder commits run alone. Suspected
  root: a resume's opening or a landing deletes a cycle it reads as a stub (`jobs/launcher/opening.py::deletable_stubs`,
  `destroying`) while the press's process still writes it. **Re-test:** the leg run 20× beside a CPU load
  stays green, and a delete under a held cycle refuses.
- **A faulted job is never filed ended** (x26-append, 12-04): `jobs/registry.py::JobRegistry.reap_orphans` skips it
  and `get` raises on it, so `machine-status` names it until a wipe, though it holds nothing. Root: the sweep ends a
  fault whose producer is gone. **Re-test:** the sweep files an end for a faulted job whose producer is gone.
- **A steered fork is refused while its paused sibling's hold stands** (x14-gate, 12-02): `cold/launch.spec.ts:34`
  went red 1 in 3 `--web` runs, the fork refused `campaign_ceiling_held` with $0.0236 of a $0.0250 ceiling still
  held by the line's other cycle. Suspected root: a paused cycle's hold is released after the fork's admission
  reads it (`jobs/launcher/admission.py`). **Re-test:** `gate.py --web` green three runs running.

## R02 · An inner run differs from a run in values, never in mechanism

Lane A, its rest rides the first link that opens `inner/` · **PARTLY** (mostly done) · probe:
`git grep -cE "sandbox_store|descend_store|slotless_opening|InnerRun" -- promptpotter` 0; 6 rows stand · keys: L if
the fork's owner is filed · files: `inner/`, `store/io.py::stamp`, `storage_report.py`, `money_fold.py`.

- **A new inner tree is unseen until its owner moves; evidence locates its subject twice** (x15-feed, 12-03):
  `cycle_reads.py::_Owned.stores_found` re-walks an owner's inner trees only when its version moves, because
  `io.py::stamp` stamps no owner for a write under `.inner/`; `evidence/read.py::evidence_version` runs `_at` per
  subject and `subject_evidence` runs it again (`_Located` is not carried from the validator to the body). Root: a
  write under `.inner/` stamps its owner; the validator hands its location to the body. **Re-test:** a new inner tree
  under an unmoved owner is found; a spy on `_at` counts one call per subject per read.
- **The storage total omits the inner trees an account owns** (x16-acct, 12-03; its unlisted half closed by
  s1-store-walk): `storage_report.py::workspace_storage`'s `total_bytes` leaves out the inner trees an account owns.
  Root: every inner tree is a row counted under its owner. **Re-test:** a minted inner tree's bytes are in its
  owner's `total_bytes`.
- **An outer's served overshoot shows its own calls alone** (wr4-money, 11-29): `domain/money_fold.py` keys
  `overshot` by `call.ledger`, and `served_dashboard.py` reads the cycle's own ledger key, so an inner call
  that passes its hold shows only on the inner's dashboard. Its money is counted; only the display misses it.
  Root: the fold files an overshoot under its job chain. **Re-test:** an L4 outer's dashboard serves its
  inner calls' overshoot.
- **An L4 fork's inner tree is its process's, not a fact of the fork** (replayed-cell, 12-11):
  `session.py::retarget_inner_spawn` moves only the asker, so a fork minted in-process runs its cells in the tree
  of the cycle its process entered; `inner/spawn.py::_ran_where` finds that tree by walking up the buyer's sibling
  chain, and `domain/connector.py::CellHop`'s comment still says "the measuring cycle's own inner tree". No leg or
  edge world forks an L4 outer, so the fork cases hold no fact. Root: the owner is filed, or it follows the asker
  (a step). **Re-test:** an L4 outer forked in-process and later resumed reads each of its cells' transcripts
  with no chain walk.
- **A nested address's walk is spelled twice** (land/v2-a, 12-05): `hierarchy_subtree.py::_Build.holding` and the
  descent through `_inners` each spell an inner campaign's host → asker → cycle order. Root: one walk of a nested
  address's hops, owned by `_Hang`, read by both. **Re-test:** `holding` places an inner campaign through the call
  the descent uses; `tests/journeys/served_leg.py::nested_reads_as_top` stays green.
- **An inner run's steps read as the outer's rounds** (12-04, an L4 run on :8001): the outer cycle's steps read
  (`GET /hierarchy/{cycle}/@`) interleaves 86 of 200 inner-cycle steps worded "Round 0/1/2", their inner
  ledger's rounds, among the outer's own; the candidates' time lane hangs them under their host by the served
  `parent` chain, but their words name no host. Root: an inner step's served activity names its host arm and
  its inner round. **Re-test:** no step on an outer cycle's read says "Round N" for a round the outer did not run.

## R07 · Who an account is, is a log; `user.json`, grants and tokens are folds

Lane A, after R06 · **PARTLY** (consent is on `Log`, `c36aa08f1`) · probe:
`git grep -c "_append_audit" -- promptpotter` 5 / 1 file · keys: L; survivors: the one confirmed box step · files:
`store/user_store.py`, `identity/`, `wallet_store.py`.

- **`UserStore` keeps its document by hand** (x25-store, 12-04): `user_store.py::UserStore` reads, locks and
  rewrites `user.json` beside `doc.py::Doc`, dumping `model_dump()` (not JSON mode). Root: it is a `Doc`, once its
  bytes are proven unmoved (SURVIVOR). **Re-test:** `git grep -cE "write_lock" --
  promptpotter/infrastructure/store/user_store.py` 2 → 0.
- **A coupon's face is saved before its book line** (x26-money3, 12-04): `wallet_store.py::ChargeBook.grant` saves
  `grant.json` before it files `Granted`, so a crash between the two leaves the book's face stale. Root: the book line first; `grant.json`
  restates it. **Re-test:** a grant whose `grant.json` write fails still reads its new face off the book.
- **An append into a deleted account re-makes its tree** (s2-notices, 11-28): `store/io.py::_created`
  makes missing parents up to a campaign, cycle or draft anchor, and an account workspace is no anchor,
  so a straggler write after `delete_account` re-opens a tree with no user in it. The self-delete's ack
  steps around it (`dispatcher.py::Applier.erases_filing`). Root: the workspace is an anchor that only
  an account's opening makes, and the flag goes. **Re-test:** an append into a deleted account raises
  `NotFoundError` and leaves no directory.

## R08 · A box fact is a box line: quota mints, the release notice, notices, bulletins

Lane A, after R07, then the box landing · **OPEN** · probe:
`git grep -cE "NOTICES_FILE|bulletin_board" -- promptpotter` 14 / 5 files · keys: L, a fate flip · needs: the
decision first, notices as box lines ([`roadmap.md`](roadmap.md) § Forks left to the operator); if no, R08 is these
two rows.

- **The quota reads one thing off the box log** (x26-limits2, 12-04): `jobs/quota.py::campaigns_today` reads
  `load_campaign` for the mint's date beside the box log's fold. Root: the box log's LAND line says whether it minted
  (`records/box.py`). **Re-test:** `git grep -c "load_campaign" -- promptpotter/application/jobs/quota.py` == 0.
- **The stdio MCP door's `me` never learns its release** (x27-notice, 12-04): `application/account.py::me` serves
  `release_notice.py::held_release`, which only the server's periodic step fills (`jobs/reaper.py::periodic_sweep`);
  `python -m promptpotter mcp` offers the `me` tool and runs no sweep, so its host reads unknown for the process's
  life. Root: the read owns its check where no periodic step runs, never a per-door call. **Re-test:** the stdio
  door's `me`, asked twice, reads PyPI's answer on the second.

## R13 · A fact is filed once, on the run that made it; state is its fold

Lane B, first · **PARTLY** (the walk fold, attempts and the answer→filer record are in) · probe: none yet; 16 rows
stand · keys: L (record kinds); B unv. where a walk's ordinal reaches the trace · files: `domain/records/`,
`domain/cycle_state.py`, `scoring/walk.py`, `scoring/turns.py`, `bench/node_context.py`.

- **An individual's walks are folded twice** (x20-pairrows, 12-03, a symptom; x21-evidence closed the `comparison.py`
  half): `domain/round.py::InRunCells.sheet` in memory and `scoring/closed_rounds.py::walks_sheet` off the archive.
  **Re-test:** `git grep -cE "individual_cells\(" -- promptpotter` 2 → 1.
- **A reference read of a walking arm is no walk of its own** (x13-fold, 12-02):
  `bench/node_context.py::measure_reference` never announces its read, so it inherits its panel walk's ordinal; x13-fold
  stopped it re-filing that walk's cells, not the borrowed ordinal. Root: the reference read is a walk with its own
  ordinal. **Re-test:** a re-proposed parent's reference read files lines under an ordinal no panel walk holds.
- **A pass's standing cell is chosen by line order** (x13-fold, 12-02): `domain/cycle_state.py::StandingRounds.passes`
  keeps `WalkedCell`s with no grade, so the last line wins, not `CellSheet.filled_from`. Root: passes are narrated as
  graded rows like an arm's. **Re-test:** a pass cell refiled with a worse grade later stands on the graded fill.
- **A crashed bench pass reads open forever** (x21-state, 12-03, a symptom): `cycle_state.py::BenchOpenFold` folds
  the bench bracket on the own ledger and never resets, while `dashboard_fold.py::DashboardFold`'s bracket resets at
  a wiring. A pass that dies inside its bracket leaves the cycle's bench open: a state the run can enter but not
  report. Root: one bracket on the cycle fold, closed by the next wiring. **Re-test:** a world leg whose bench pass
  crashes reads the bench closed after the resume's wiring.
- **A crash on a connector that cannot cancel names no cell billed after it** (x19-walkend, 12-03, a symptom):
  `scoring/turns.py::_ScoringPhase.discard` names the cells its decided walks bought, but on a connector without
  `cancel_stops_billing` it waits out no call in flight, so a cell that bills later is never named. Suspected root:
  `run_walks` awaits `land` only on a pause or a budget stop. **Re-test:** a crash mid-walk on a non-cancelling
  connector names every cell its walks were billed for.
- **`Narration.basis` restates `CycleState.filed_basis`** (x18-scorer, 12-03, a symptom): `domain/narration.py`
  carries it, and `forked()` deep-copies it across a fork. Root: one fold clause. **Re-test:**
  `git grep -n "basis" -- promptpotter/domain/narration.py` names no basis of its own.
- **Potter's crown files nothing where its leader's pairing went unread** (x15-decided, 12-03):
  `optimizers/potter/election.py` files `None` for the deciding pair there instead of the `UnreadPair` naming why, so
  `views/render/ansi.py` keeps an "on its own draw" fallback; `domain/arm_reading.py::_count` spells `own < expected`
  beside `ArmSamples.short`. Root: potter's crown files the unread pairing's reason, as `RankingSelector.select`
  does; `_count` reads `short`. **Re-test:** `git grep -c "on its own draw" -- promptpotter/application/views` is 0.
- **A round's health grade is stamped on, not derived** (x23-readings, 12-03, a symptom):
  `results_health.py::compute_round_health` grades onto its one build by `model_copy`, while `DegradationHealth`'s
  grade follows from its counts plus `permanent`. Root: grade and cause are functions of the stamped counts.
  **Re-test:** `git grep -c "model_copy" -- promptpotter/domain/results_health.py` names no grade.
- **An L4 outer cell replayed from the archive reads its arm's spend as unknown, not a measured $0** (S2a review,
  12-05).
  - An outer cell's row carries no `step_tokens` on purpose (`inner/spawn.py` ~:335): its inner sends were already
    billed.
  - So a replay of that row files no `ReplayPart` (`scoring/walk.py` ~:411). The arm then has no billed row, and
    `ArmReading.spend` serves null where the brief's contract is a replayed cell's $0.
  - Root: the outer row records what its inner run billed, without `cell_billing` billing it twice, so a replay
    files its measured $0.
  - **Re-test:** an L4 outer resumed over its archive serves each replayed arm `spend` $0, never null.
- **A re-asked cell's first stop is off the connector's wire** (x17-benchrows, 12-03): `StepUsage.finish_reason`
  is the last attempt's, so a cell re-asked after an `error` or `length` cut reads as a clean one past the client
  (`LLMResponse.schema_repair_errors` holds the cut). Root: the step's usage carries its attempts' stops.
  **Re-test:** a cell whose first attempt stopped on `error` names it in its step's usage.
- **A cell's sent params are derived twice** (replayed-cell, 12-11): `bench/node_context.py::BenchTarget._sent`
  re-derives them from the archive entry per cell, and `_ran_where` derives the content id again through the wire
  adapter. Suspected root: the cell's own address carries the content id.
- **A non-L4 campaign keeps its whole edit menu** (x16-l4menu, 12-03): an L4 outer offers a field only
  where an inner cell's ledger banked a call of its node (`InnerCellFacts.nodes_called` →
  `BenchTarget.nodes_ran`), but no other cell files the fact: core stamps `step_timings` for the terminal
  alone (`scoring/sample_measurement.py`), so `nodes_ran` is `None` (unobserved) and the whole menu stays.
  Root: core stamps each in-process node it ran. **Re-test:** a two-node in-process C0 whose second node
  never fires offers none of its fields.
- **An L4 outer cell cut in flight names nothing it bought, and no L4 leg presses past one** (tw-j link 1;
  7730e2dab): `turns.py::_ScoringPhase.discard` files a returned-fresh cell untaken on every exit
  (`walk.py::file_untaken_bought`), but the inner connector cancels (`cancel_stops_billing`), and a cancelled cell
  reads no row (`walk.py::Walk.untaken_bought`); only `tests/edges/test_closed_rounds.py` presses past a cell, on a patched
  connector. **Rides with:** wave 6 (L4). **Re-test:** an L4 leg pressed past one outer cell discards one, and its
  ledger names it untaken.
- **Evidence pairs carry no bank** (x15-key, 12-02): `evidence/read.py::_member_rows` and
  `comparison.py::pair_subjects` pass `dataset_hash=None` though the subject now holds its bank, so a served pair's
  `CellSet.dataset_hash` reads unknown (the instrument id, which prefixes the bank, already refuses a cross-bank
  pair). And `campaigns_on_dataset` pools on the manifest's spec hash while a row reports its drawn partition's.
  Root: one record of a bank; `_member_rows` takes `_CycleBasis.dataset_hash`. **Re-test:** `git grep -c
  "dataset_hash=None" -- promptpotter/application/evidence` is 0.
- **Head-to-head re-reads every pair's bench per GET** (w10-survey): `evidence/head_to_head.py::_read_apart`
  reads each pair of graded rows once per request (every guard looks its pairs up), still a full
  `bench/line.py::pair_on_bench` per pair per GET, and `_read` re-folds `standing_rounds` for the origin's
  params and the pick's election. Root: "the same bench set read alike" is a banked fact of two passes,
  filed when the later origin bench pass banks (a record kind), and the origin's params a fold clause on the
  index. **Rides with:** the next record-kind step. **Re-test:** the GET calls `pair_on_bench` 0 times.
- **The lineage subtree re-matches every moved locus per read**: `hierarchy_subtree.py::_descent` compares
  each candidate's moved loci with every earlier candidate's by `SequenceMatcher` (~0.7 ms a 2.6k-char
  pair), behind `_text_ratio`'s lru of 4096 that thrashes from ~90 candidates. On the offline L4 home (22
  campaigns, 68 candidates, median text locus 142 chars) `_descents` is 0.8% of a 2.7 s head read; long real
  prompts may rank it higher. Root: a candidate's gene sources are a fact filed once, on the ledger: a record kind.
  **Rides with:** the next record-kind step.
  **Re-test:** `git grep -c "lru_cache" -- promptpotter/application/hierarchy_subtree.py` is 0.

## R14 · A fault is a filed fact some surface reports; no error ends in a log or a note

Lane B, beside R13 where files allow (its `opening.py` rows ride R04, its `read_model.py` row R25) · **OPEN** ·
probe: none yet; 5 rows stand · keys: L unv. · files: `read_model.py`, `campaign_store.py`,
`jobs/launcher/opening.py`, `run_stop.py`.

- **A checkpoint that never lands is reported nowhere** (checkpoint-frames-bounded, 12-11):
  `read_model.py::_Frames.write` turns an `OSError` into a warning. Root: a checkpoint's fault has no record.
- **`list_campaigns` drops an unreadable manifest into a log** (hubs-2, 11-18):
  `promptpotter/infrastructure/store/campaign_store.py::CampaignStore.list_campaigns` —
  `logger.warning` then `continue`: the account holds a campaign no surface reports — the
  survey has a typed unreadable row — **Rides with:** `area 02's chain` — **Re-test:** a
  campaign with a corrupt manifest appears in the listing as unreadable.
- **A withdrawn launch drops its stub delete's refusal** (wr4-hub, 11-29): `jobs/launcher/opening.py::withdraw`
  ignores the `(False, reason)` a refused or OSError stub delete returns, so a kept stub carries no note.
  Only a raise beyond OSError notes it. Root: the delete's answer is a value the withdrawal reports.
  **Re-test:** a refused stub delete under a withdrawal leaves a note naming the kept stub.
- **A failed claim stamp is swallowed into a note** (b5-refusal2, 11-29): `jobs/launcher/opening.py::Opening.__exit__`
  catches a failed stamp and writes it to a note, so the claim's file says nothing about it. This is the pattern
  `refusal-design.md` already names (a fork its withdrawal kept reads untaken, `opening.py::untaken_fork`, x26-fork).
  Root: the stamp rides the release's own write (`jobs/registry.py::JobRegistry.release`, its END line). **Rides with:**
  E1. **Re-test:** a stamp that fails leaves the claim reading its failure.
- **A crashed run's stop names no site** (fx-day-b landing, 12-10): a resume that crashed on an unpickled model's
  serializer served `stop.detail` "'MockValSer' object is not an instance of 'SchemaSerializer'" with `cause: null`,
  so neither the readout nor the webapp said which write raised it. It took a cloud pass to find
  `_stale_generation` → `RoundClosedRecord.model_dump`. Root: a crash's stop carries the raising frame, as a refusal
  carries its code. **Re-test:** a run crashed in a known function serves that function in its stop.

## R15 · A stop is declared at one door and owns its cut

Lane B, after R13 · **OPEN** · probe: none yet; 5 rows stand · keys: L; B unv. (a stop is a traced decision) ·
files: `scoring/turns.py`, `run_stop.py`, `bench/held_out.py`, `phases.py` · needs: R13; the decision whether a
round reads one budget ([`roadmap.md`](roadmap.md) § Forks left to the operator).

- **A pass's kept cut is said in two places and can be dropped** (x19-endings, 12-03, a symptom):
  `turns.py::run_walks`' keep reads `keep_cut` OR'd with the pass kind's `keeps` in `drive_pass`, and
  `bench/node_context.py` and `bench/held_out.py` drop `DrivenPass.end`, leaning on the boundary's `budget_stop` or
  the next send's refusal. Root: the pass kind owns "keeps a cut" whole, and `DrivenPass` makes a dropped stop
  unrepresentable. **Re-test:** one keep input; no caller discards `.end`.
- **A spend halt after a round's arms are measured closes no election** (EP 08, 12-02): a levi run halted on its
  cap after all of round 2's arms were measured; no SELECTED or HELD line was filed, and the stop's hard samples
  named only round 1's cells, so round 2's spend appears nowhere in the stop. x19-endings swept levi over 17 caps
  and gepa over 14 on the offline world: every cut inside a pass left a walk short, and a cut just past the last
  arm's last cell already closes the round at base (`loop.py`'s boundary reads `budget_stop`). So its fix
  (`turns.py::run_walks` keeping a cut once every walk is decided) is held, unproven. Owner [U]. **Re-test:** a
  real capped levi or gepa run's `rounds/round_NNNN.json` against its `round_entered` records.
- **`StopOutcome.SUCCESS` names two facts** (x19-endings, 12-03): "concluded on its own terms", which seven
  readers read (`l4/proxies.py`, `bench/cycle.py`, `command_reading.py`, the teleprompter, `domain/bench.py`,
  `account_trail.py`, `views/readout.py`), and "found something". `NOTHING_KEPT` is the first and not the second,
  so its warn tone is `phases.py::stop_mark`'s one per-reason exception. Root: split the outcome once a second stop
  needs that shape. **Re-test:** `git grep -n "is StopReason.NOTHING_KEPT" -- promptpotter` stays at 1.
- **A ceiling stop cannot name the raise that lets a resume send** (read 12-02, x13-stop 12-02): a share with any
  room admits one send of any bound (`spend_book.py::_admits`), so a cap 1 token past the record's count and the
  set-aside a resume holds again (11,550) sends `l1_critique` (holds 24,691, spends 1,200) and refuses
  `l1_generate` (holds 40,229) before a cell; a dollar cap 1 cent past runs one cell. What a round spends before
  its first cell is bounded by no one hold, and the filed `StopSpend` carries no set-aside (the bench released
  it). Root: the stop files what a resumed round's sends hold before a cell. **Re-test:** a resume raised by the
  amount a stop names runs another cell, on either axis.
- **"Rounds budget reached" beside "2 of 8"** (EP 08): the stop's words and the served round count disagree on one
  card. **Rides with:** K1, the fork's round cap. **Re-test:** the card's count and its stop reason read one cap.

## R16 · One book; a hold is what the node's declared caps can spend; a door reads money once

Lane B, after R15 (`scoring/turns.py` makes the three serial) · **PARTLY** (limits are holds, `2449b2be2`) · probe:
none yet; 4 rows stand · keys: B unv. (a smaller hold moves which cells a capped leg sends) · files: `spend_book.py`,
`scoring/turns.py::affordable`, `backend.py`.

- **A cell is held far above its bill** (v0.9.0 preview, 11-30): all 630 cells were held at 119,112 tokens,
  against bills 57–450× smaller (median 153×). 119,112 = 3 attempts × (31,000 + 512 + 8,192): the
  `spend_bound` the backend serves on the node (read 12-01 off a run's `resolved_run`), which
  `scripts/offline_world.py` copies. Near its cap a walk therefore sends one cell at a time, and a send
  inside an L4 inner run is refused on another inner run's hold with settled room left. At Max speed
  over several arms, `turns.py::affordable` admits cells past the read on the spend settled so far: two
  latencies bill the same number of cells and read different rows (read 12-01, cells billing 93% of their
  hold). A cap lowered while a planned cell has not taken its hold ends the run early through the refused
  hold (`spend_book.py::refuse_unless_room` on a cell `turns.py` planned under the old cap), not the stop
  read: offline, $0.004 short of a $0.200 cap with 3 sends out, dearest bill $0.002 (2 of 2, timing-bound,
  so `potter/capped` lands its cells apart). **Re-test:** a cell's hold is within a small factor of its
  bill, and `potter/capped` stays green with `FakeBackend.lag` 1.
- **An agent episode's hold is about 2,500× its bill** (#100 real run, 12-10): the spend book admits a terminus-2
  cell on `qwen3.7-flash` at up to $1.01, while 40 cells billed $0.0161 in all (about $0.0004 each). So a $0.50 cap
  sends nothing, and the run's own warning asks $121.63 to be "certain to close a round". The hold is a bound,
  rightly, but its multiplier (turns × max_tokens × context growth) is far from any episode measured. Root: bound
  an episode by what its own declared caps can spend, read off the node's config. **Re-test:** the same
  definition at `--max-usd 0.50` sends its origin cells.
- **`BackendClient.cells_paid_by` asks for the bound account on a remote backend** (recovered; w9-payer; x18-dbpay;
  one fact, filed twice until the reshape): `infrastructure/backend.py::BackendClient.cells_paid_by` reads
  `bound_account` for every connector, though only a `holds_own_sends` one reads the keys; a backend that sends on
  its own keys is asked too, harmless while every sending entry binds one. w11-connectors3 cut it there:
  `cells_paid_by` takes `stores` eagerly, where it should read `bound_account` itself, only for a `holds_own_sends`
  connector, as `sending_key` does. Root: the payer rule asks for stores only where the connector keys its own
  sends or is host-paid (`wallet.py::cells_paid_by`), as `sending_key` does. **Rides with:** area 05's chain.
  **Re-test:** `cells_paid_by` on a remote connector with no account bound returns `"host"`, and a remote cell
  scored under no bound account is admitted.
- **A round recounts the spend book per send** (b7-tests-2, 11-30; restated by b8-holds): one send passes
  about six book doors that `scoring/turns.py` calls at different moments, with bills landing between them
  (`fits` from `turns.py::affordable`, `exhausted` from `run_stop.py::budget_stop`, `hold` from `Admission`). Each
  door read the charge book and the ledger's replay meters: 1,855 `money_on` calls over 110 sends in `line`'s
  build. One read shared across doors would be a second fold beside `LedgerIndex`, and it would miss another
  process restating the reserve (set-limits). Its cost is small: 0.18 s on Linux with or without b8-home-3's held
  reads, and outside the desk profile's top 40. What stands is the shape: within a door, `spend_book.py::_spent`
  read the replay meters on each `_count`, twice in one `_room`. Root: a door reads the money once. **Measured by
  b10-book** (stopped, `wip/b10-book` at `f3a3278e6`, unlanded): folding each door to one charge-book read and one
  ledger read takes `money_on` from 17.7 to 12.5 a send, at +62 lines. The doors per send are 6.2:
  `fits` 3.2 (`turns.py::affordable`, from `launch`, each `fill` and each catch-up start), `exhausted` 1.8
  (`budget_stop`) and `hold` 1. So the row's target of 6 needs the step, not the door, to read once, and a cell
  launched in the step holds nothing until the loop yields. **Waits:** its cost does not pay for the growth.
  **Re-test:** cProfile of `line`: `money_on` calls per send at most 6.

## R17 · A served code is a type; a filed code outlives its row

Lane B, after R16 · **PARTLY** (`65836bda5`) · probe: `git grep -cE 'code="[a-z_]+"' -- promptpotter` 145 / 56
files · keys: L · files: `shared/errors.py`, `domain/refusal.py`, `main.py`, `command_events.py`.

- **A served code no literal spells is proven only at runtime** (x14-refuse, 12-02; cut by served-code-rows,
  12-11: a raise naming a code no group of `shared/errors.py::ServedCode` holds now fails `mypy`): what enters by
  `shared/errors.py::served` still fails as a `ValueError` where it is built, namely a filed `Refusal.code` (a
  `str`, so `main.py`'s three `Refusal(code=…)` too) and a `FileKind` row, whose tuple `mypy` checks against no
  signature. Root: the wire's code is the union, with its landing key and step. **Re-test:** a scratch
  `Refusal(code="no_such", …)` fails `mypy`.
- **A 409 is raised bare where a catcher reads `ConflictError`** (served-code-rows, 12-11): `jobs/quota.py`,
  `jobs/launcher/admission.py`, `money_admit.py` and `command_log.py` raise bare `PotterError` with a 409 code, so
  `except ConflictError` (`presentation/cli/commands/launch.py`, `datasets/startability.py`) never sees them.
  Root: the class is picked from the code's group. **Re-test:** no bare `PotterError` raise passes a `Served409`
  literal.
- **A retired code strands every home that filed it** (served-code-rows, 12-11): `domain/refusal.py::Refusal._served`
  validates a filed code against today's table, so dropping a code refuses every box log and command log holding
  it, with no step asked for. Root: a filed code outlives its row (a retired group, or a step at the retirement).
  **Re-test:** a line filed under a since-removed code still reads.
- **The error handler names a code no row holds** (served-code-rows, 12-11; read, not run): `main.py` builds a code
  from `HTTPStatus(...).name`; a status with no row (406, 415) raises inside the handler. Root: the handler maps a
  status to a declared code. **Re-test:** a 415 is served as a `Refusal`, not a 500.
- **A kept refusal stores a status no door re-raises** (x23-land1, 12-03; filed by x23-land3):
  `command_events.py::KeptRefusal` keeps and serves `http_status` beside its `Refusal`, but `KeptRefusal.raised`
  has no caller, so the status is written for a re-raise that never happens. Root: the kept refusal is its
  `Refusal` alone, its status derived from its code (`shared/errors.py::SERVED_STATUS`) where a door serves it.
  **Re-test:** `git grep -n "def raised" -- promptpotter` names no `KeptRefusal` method.
- **An unstartable dataset is a refused input** (x13-author, 12-02): `domain/dataset_start.py::DatasetUnstartableError`
  subclasses the refusal though `BACKEND_UNREACHABLE` / `SOURCE_UNREACHABLE` / `MISSING_EXTRA` name no value anyone
  wrote, so a mid-run `datasets/loaders.py::fetch_bank` outage stops `input_refused`. Root: unstartable is its own
  error, not a refusal. **Re-test:** a source outage at a resume stops on no `*_refused` reason.
- **An inner cell's fault and an operator refusal share one string** (x23-initwords, 12-03, a symptom):
  `inner/spawn.py::_continue_inner_campaign` raises `CellUnscoreableError` with refusal prose that may reach the
  outer optimizer. Root: the fault carries a code its reader words. **Re-test:**
  `git grep -n "CellUnscoreableError(" -- promptpotter/application/inner/spawn.py`: none in it raises prose.

## R18 · Every file is one `KINDS` row with a decided fate; a step is pure and repeatable; a landing and a deploy wait on nothing they do not read

Lane B, last · **PARTLY** · probe: none yet; 4 rows stand · keys: L · files: `data_root.py`, `maintenance/`,
`jobs/interlock.py` (the landing marker; `AdmissionGate` is R03's), `deploy-linux/update.sh` · needs: the decisions
first, the two fates: the charges and an account's definitions ([`roadmap.md`](roadmap.md) § Forks left to the
operator).

- **A landing waits on every live producer on another commit, whether or not the ledger shape moved**,
  and on nothing else (`jobs/registry.py::JobRegistry.close_for_landing` reads the jobs holding spend):
  a server or read verb on other code holds no job, so `jobs/interlock.py` guards nothing against it,
  and a busy box may never land. Beside it (reported), a deploy dying mid-landing wedges every launch:
  `update.sh` dying after close-admission leaves the landing marker (`interlock.py:36-47`), so the old
  code refuses every launch with `landing`. Action: key the wait on a digest of the `CycleRecord`
  schema the code writes, held by every live process, in place of `config/settings.py::CODE_REVISION`
  through `jobs/interlock.py` and `deploy-linux/update.sh`, and back the marker by the deployer's OS
  lock. **Rides with:** rel (the landing stamp now orders by version, `landing.py::LandedStamp`); its Owns gain
  `jobs/interlock.py`, `jobs/registry.py::close_for_landing` and `deploy-linux/update.sh` (a box change:
  that hunk asks). **Re-test:** a landing that moves no record shape refuses while a run is live; a
  deploy killed after close-admission leaves no marker the next launch refuses on.
- **A deploy moves the live tree under the running server** (deploy gap, 11-29): `deploy-linux/update.sh`
  resets the checkout, syncs and builds, and only then stops the server. For 10–47 s the old process reads
  the new tree's assets. On 11-26 an outside user's results view answered 500 for 45 s, because the old
  server read the new `promptpotter/assets/datasets/defaults.yaml` and refused its new keys (`stored_config_invalid`).
  Root: the box installs the wheel CI already builds (plus pins exported from the lock) as a release beside
  the live one, and switches at the stop. **Re-test:** `deploy-linux/update.sh` runs no `git reset` on the live tree.
- **The two workspace forms are spelled in three files** (box-lines, 12-11): `io.py::WORKSPACE_SHAPES`,
  `domain/job.py::HomeWorkspace` with `under_home`, and the literals `projects` / `.inner` each holds
  (`config/paths.py::PROJECTS_DIR`, `io.py::INNER_TREES_DIR`). The domain cannot import either constant. Root: the
  two directory names live in `domain/cycle_paths.py` and `io.py` builds its shapes from them. **Re-test:**
  `HomeWorkspace`'s pattern and `WORKSPACE_SHAPES` are built from the same two names.
- **A torn mint's why names its path twice** (landing-proof-reads-its-root, 12-11): `landing.py::plan_landing`
  builds `why = f"{unit}: a mint torn before its manifest"`, and the `kept` whys in `apply_landing` do the same,
  while `Unloadable.said` prints the path too, so a proof re-rooted by `_on_root` still names the clone in that
  text. Root: a why holds no path. **Re-test:** a dry-run proof over a torn mint says no `.landing-proof` path.

## R23 · One `Resolution` reads a run: its scorer's proof, its route roster, its served graph, its laid leaves

Lane C, first · **OPEN** · probe: none yet; 9 rows stand · keys: B unv. (`_select` picks the optimizer a leg runs) ·
files: `pipeline_resolve.py`, `preflight.py`, `optimizer_manifest.py::_select`, `initialization/wiring.py` · needs:
the decision which scorer a cycleless log serves ([`roadmap.md`](roadmap.md) § Forks left to the operator).

- **A run's routes are assembled twice, and selection caches I/O by hand-kept stamps** (x15-admit, 12-03):
  `preflight.py::unpriced_routes` and `_unlisted_refusal` each gather the task routes plus the optimizer's llm nodes,
  both now inside `route_refusal` (x16-conn), so one gather feeds both;
  `optimizer_manifest.py::_select` is `lru_cache`d on file stamps that now carry the catalogue and the snapshot,
  because the effort floor reads them. Root: `Resolution` holds the run's route roster; the floor reads the
  catalogue the check-in already loaded. **Re-test:** `_stamps` names no catalogue file.
- **A shipped definition whose graph is not its own opens only to its config** (#100 desk proof, 12-09): the
  gate's `definitions-open` opens a definition to its first row read, whole only where its graph is its own (4);
  a serving connector's graph is its backend's (9), and L4's derives from a panel whose resolve cuts each seat's
  bank (12, `inner/tasks.py`). Root: a seat's geometry off its declared `dataset_split`; a serving connector
  ships the schema it serves. **Re-test:** `gate.py --only definitions-open` prints no `short` line.
- **A scorer's proof is a property read's side effect** (x18-scorer, 12-03): `initialization/open_cycle.py::open_launch`
  and `initialization/scoring_scope.py::arm_diagnostic_scoring` read `session.scoring` (`# noqa: B018`) only so
  `Resolution.proven_scorer` and the judge checks refuse before spend. Root: the proof is made where a resolution
  meets its connector, `initialization/wiring.py::bind_resolution`. **Re-test:**
  `git grep -c "noqa: B018" -- promptpotter` is 0.
- **A log's scope is said twice** (x18-scorer, 12-03): `views/measurement_log.py::_leaderboard_page` branches
  on `LogUnder.rows`' type while `CellsScope.hop` says the same (an `assert hop is not None`). Root: `CellsScope`
  carries a typed scope (dataset or cycle) its `LogUnder` is built from. **Re-test:** no `assert hop is not
  None` in `measurement_log.py`.
- **A readout's stop digest reads the pre-lock resolution** (x18-scorer, 12-03, a symptom):
  `views/readout.py::ReadoutProjection._stop_digest` reads the session's resolution held since `open_readout`;
  a dials lock moves only `scoring`, so no shown value moves today. Root: it reads `cycle_config(stores, at)`
  as `_rounds` reads `resolved`. **Re-test:** `_stop_digest` holds no resolution.
- **The origin proof reads no served graph** (L4 pilot, 12-05): the landing reads each workspace origin beside its
  definition and scorer's form as Start does (`landing.py::_start_why` → `datasets/prompts.py::proven_origin`), but
  names the scored node off the definition alone: a served graph's (no walks of its own, a chain's last declaring no
  `prompt_info`) is said `unproven`; a node the served graph alone fires (`PipelineNode.fired_on`) it assumes absent, so
  one would be refused wrongly; and a served node's own fields (a stray, an unplaced variable) are read at Start alone.
  Root: the landing reads the graph the dataset last resolved on (its last `resolved_run`'s `PipelineRead`).
  **Re-test:** an origin setting a field its served scored node does not declare fails `land-data --dry-run`, named; one
  on a node a served node's `fired_on` displaces passes.
- **The free fence asks for every provider, not the ones the run's nodes name** (x18-dbpay, 12-03):
  `free_tier.py::free_fence` reads `cells_paid_by(stores, connector, providers())` before any node is laid,
  so a free-tier account is fenced unless it holds a key for every provider; `anthropic` joined
  `providers()` with dbllmbench's payer. Root: the fence reads the providers the laid nodes name.
  **Re-test:** a free-tier account holding keys for its task's providers, and no `anthropic` key, runs a
  dspy task unfenced.
- **A resume's defaults drift warns by part, not leaf** (EP 08, 12-02): `pipeline_resolve.py::defaults_drift`
  compares `DefaultsPin` whole and refuses no resume now (`mint.py::resolve_resume`; untraced: an L4 seat's
  `treatment.digest` in the outer origin hash), so a leaf the run never laid still warns. Root: it names the laid
  leaves, as `moved_leaves` does. **Re-test:** a pin moving an unlaid leaf resumes with no drift warning.
- **mint pays the decomposition itself, so the host door loads `bench/llm_call`** (w11-web3 census, 11-28;
  x15-kern, 12-02): the framing helpers moved below the bench, but `initialization/mint.py::_framed` still calls
  `bench/task_context.py::commit_task_framing` (mint its only caller), which imports `bench/llm_call.py`; the stdio
  host fact in `tests/edges/test_host_surface.py` runs near its 2 s budget. Root: the decomposition is the check-in's mode,
  priced at mint only because the cycle id hashes the framing; it could move to the check-in stage
  (`datasets/origin_resolve.py`), which moves when the call is paid. **Re-test:**
  `git grep -c "bench.task_context" -- promptpotter/application/initialization/mint.py` is 0.

## R21 · One typed node document, parsed layer by layer; knobs are a view on it

Lane C, after R23 · **PARTLY** (the read half, `10ea7c5f6`) · probe:
`git grep -c "dict\[str, Any\]" -- promptpotter` 522 / 126 files · keys: L + P (a `fold_basis` step;
`potter/dispatch/bundle.py` is read), and T unless config keys are proven byte-equal · files:
`domain/pipeline_schema.py`, `pipeline_parsing.py`, `pipeline_overlay.py`, `layer_fold.py` · needs: the decision
whether the operator seat may write `answer_format` ([`roadmap.md`](roadmap.md) § Forks left to the operator).

- **The node document is typed two ways**: every door now parses a
  patch through `layer_fold.py::fold_layers` (a null clears), and about 58 of
  the engine's `dict[str, Any]` sites are node-config bags (`dict[str, NodeCall]` on `CycleStart`,
  `dict[str, dict[str, Any]]` on `ForkStart`, which carries a null clear and text a `NodeCall` refuses
  before the schema types it), and schema, parsing, overlay and knobs each hold a view of the document
  (6 modules define one: `potter/records.py`, `pipeline_overlay`, `pipeline_params`, `pipeline_parsing`,
  `pipeline_schema`, `search_point`; 22 name `NodeCall`, 31 carry the bag). The untyped edges show it:
  `pipeline_parsing.py::_registered` answers `None` for a family no registry holds,
  `ManifestNode.optimizer` is a `dict[str, Any]`, and `layer_fold.py::_laid` ignores a non-list SUBSET value.
  Action: one typed node document with knobs a view on it.
  **Rides with:** area 07's chain. w11-config2 counts 24 files naming `NodeCall`, and finds an edge
  of it: `datasets/ingest.py::_open_checkin_of` cannot tell an origin-opened draft from a plain pick
  (same `DatasetBasis`), so a plain pick may reopen it; the draft does not record its opener.
  w11-config3 typed the archive carrier (`NodeChain`) and cut the rest; b5-node made an optimizer
  node's call the one `NodeCall` (`pipeline_manifest.py::checked_call`). One edge of it: `ArchiveConfig.config_key` is
  stored beside the `node_configs` it derives from.
- **`PipelineNode`'s per-key fields are the parse-side copy of the knob table** (x23-knobtable link 2, 12-03):
  `param_keys`, `param_keys_held`, `prompt_fields_held`, `param_values_narrowed`, `param_types`,
  `param_descriptions`, `param_allowed_values` compose under `PipelineSchema.narrow` as SUBSET/UNION/REPLACE.
  Read as one table already (`PipelineNode.param_row`, node-document 12-11); open: the STORED half. Root: one
  key→facts map with one attribute→composition table, its readers' set views derived; ONE step translates each
  `fold_basis` line's `basis.chain.declared_nodes` (the landing key moves). Gate: potter's prompt bytes unmoved. **Re-test:** `git grep -cE "param_(keys_held|values_narrowed|types|descriptions|allowed_values): " -- promptpotter/domain/pipeline_schema.py`
  6 → 1 (`NodeSearchNarrowing.param_allowed_values`, the campaign's own declaration).
- **One declaration mixes the backend's layer and the operator's** (x13-author, 12-02):
  `domain/pipeline_parsing.py::_refuse` refuses `served.over(local)` as the operator's. Root: each layer is parsed
  before the fold, so a refusal names the layer's author. **Re-test:** a malformed served declaration stops
  `backend_answer_refused`.
- **An output contract laid in a dataset's overlay is frozen open; an authored one closed** (landing, 12-03):
  `draft_edit.py::NodeOutputEdit` runs `NodeOutputSchema.authored` (every field said, each object closed), but an
  `output_schema` a dataset's `pipeline_overlay` lays reaches `NodeCall` as written, so one contract has two frozen
  shapes by its door. Root: the overlay's `output_schema` takes the same rule where `NodeCall` is validated.
  **Re-test:** `tests/edges/test_checkin_draft.py::test_an_unnamed_answer_slot_is_the_last_field` with the overlay spelling the bare schema.
- **A skill's channel is read off the session, not the child** (x17-small, 12-03):
  `bench/node_context.py::BenchTarget.prompt_delivery` reads the session's params while harbor delivers per the
  child's, so `_r_skill_tiers` tells L1 one channel where a child steering `skill_delivery` ships another, and
  `children.py::SKILL_BODY_MAX_LINES` ties to `harbor.py::_write_skill`'s frontmatter by a test, not a shared
  constant. Root: delivery is an individual's param; harbor exports its frontmatter length. **Re-test:** a child
  steering `skill_delivery` reads its own channel.
- **Potter's failure panel lists keys the wire withholds** (node-document, 12-11):
  `injections/l1_failures.py::_writable` takes `node_param_keys()` by kind, not `param_offers`, so a key with an empty
  menu or a locked lever is named as writable. Root: read `param_offers`. Gate: potter's requests (the operator's
  word). **Re-test:** `git grep -cE "node_param_keys\(\)" -- promptpotter/application/optimizers/potter` 2 → 1.
- **An inner seat's selection refusal is typed the operator's** (x13-author, 12-02): an arm's edits laid at an inner
  seat (`inner/spawn.py::_laid_seat`) are refused by `optimizer_manifest.py::select_optimizer` and
  `initialization/mint.py::runnable_partition` as `OperatorInputError` (`optimizer_overlay`), and
  `spawn.py::_open_seat`'s catch tells them the arm's by `code`, banking a `CellUnscoreableError`. Root: the arm's
  layer carries its author into the selection, so the catch reads the type. **Re-test:**
  `git grep -c 'code != "optimizer_overlay"' -- promptpotter` is 0.
- **A draft patch's versions are checked against every config string** (snipfork, 12-03):
  `draft_edit.py::EditDraftPatch.prompt_texts` walks every string of `config`, not its prompt fields, so a
  version's text passes by matching any config value. Root: the check reads the prompt keys alone.
  **Re-test:** a version whose text matches only a model id is refused.

## R10 · An optimizer is a manifest of library members; a plugin completes every registry

Lane C, after R21 · **PARTLY** (the `rewrite` kind and workspace folders landed) · probe:
`git grep -cE "optimizer_contract\.Proposer\)" -- promptpotter` 7 / 4 files (`Proposer` subclasses) · keys: L + T +
P + B (every shipped manifest is rewritten; potter's own node names move) · files: `optimizer_manifest.py`,
`optimizers/*`, `assets/optimizers/*/pipeline.yaml`, `landing.py::complete_registries`.

- **A member row's `type` restates its member's `kind`** (kind-row, 12-11): the builder refuses a mismatch
  (`optimizer_manifest.py::row_members`), so the yaml states one fact twice. Root: derive `type` from the member,
  keeping it where the bench runs the row. Moves the landing key, one step. **Re-test:**
  `git grep -c "entry.kind is not row.type" -- promptpotter/application/optimizer_manifest.py` 1 → 0.
- **Every member but `rewrite` is one instance under its own name** (kind-row, 12-11): `row_members` refuses a row
  naming it under another name. Root: potter's code names its own nodes (`potter/escalation.py`,
  `potter/validators.py`); once it does not, every member takes its row's name. Moves potter's fingerprint.
  **Re-test:** `git grep -c "one instance under its own name" -- promptpotter/application/optimizer_manifest.py` 1 → 0.
- **A race is an instance by name whose datum is a class** (kind-row, 12-11): `Race("paired_t", …)`,
  `Race("pobb", …)`, `Race("minibatch_gate", …)`. Root: a `race` library entry built of `member_data`. **Re-test:**
  `git grep -cE "Race\(\"" -- promptpotter/*.py` 3 → 0.
- **A plugin node's reply model has no schema registry** (rewrite-kind, 12-10): `build_optimizer_schemas.py` covers
  shipped folders only, so an install folder's node binding its own response model is refused at selection. Root: a
  folder carries its own registry, generated. **Re-test:** a folder node with a plugin model selects.
- **A connector's recipe keys are core's** (definitions-open, 12-10): `dataset_source.py::RECIPES` names
  `harbor_tasks`'s keys, so a plugin connector's `Connector.panel_recipes` entry refuses at parse until core holds
  its row. Root: the parse reaches the recipe roster without a lookup, for example a registry completed at landing
  (`landing.py::complete_registries`). **Re-test:** a plugin connector declaring a new panel recipe parses its
  definition.
- **A banked L1 variant reaches the browser untyped** (x15-nodeui, 12-03): `NodeOutput.response` is `Any`, and the
  audit read (`read_model.py::round_audits`, `round_audit.py::build_node_block`) sits below potter, which
  `_IMPORTS_OPTIMIZER` forbids importing, so `L1Variants.tsx::variantsOf` narrows the banked dict to the generated
  `L1Variant` and a renamed slot reads as absent. Root: an optimizer registers its node's response parser (a
  `Registry` completed in `landing.py::complete_registries`) and the audit read serves the parsed `L1Variant`.
  **Re-test:** `git grep -cE "as L1Variant" -- webapp/components` is 0.

## R19 · An identity names what was measured or decided, never bytes, mtimes, a control or a monitor

Lane C, after R10 · **OPEN** · probe: none yet; 6 rows stand · keys: T (bank cuts, cell addresses, cycle ids: every
seat) · files: `datasets/loaders.py`, `dataset_source.py`, `campaign_config.py`, `wiring.py`, `vite.config.ts` ·
needs: the decision first, strata-seed ([`roadmap.md`](roadmap.md) § Forks left to the operator).

- **A cut's identity reads module bytes and mtimes** (definitions-open, 12-10): `loaders.py::cut_identity` hashes
  whole modules, so any edit to `Source` re-cuts every `columns` bank, and `recipe_code` keys a digest on module
  mtimes. Root: the identity names the recipe's decisions, not its file. **Re-test:** a comment edit in
  `dataset_source.py` moves no cut identity.
- **A materialized panel is never re-laid** (#100 desk proof, 12-09): `wiring.py` calls `build_panel` only when
  `authored.py::_declared_panel` finds no `panel.yaml`, so an edit to the definition's `source:` or its template
  runs the old tasks with no word. A compiler added to `nemo-gym/native/tests/Dockerfile` never reached the run.
  Root: `panel.yaml` stamps the digest of what laid it (the source section and the template bytes), and a panel
  whose stamp differs is unbuilt. **Re-test:** after a template byte edit, the next `new` re-lays the tasks.
- **`origin_panel_cells` sizes a monitor yet keys every measured address** (window-b, 12-10):
  `campaign_config.py:248`. A knob for a monitor moves the address of every measured cell. **Re-test:** changing
  `origin_panel_cells` moves no cell address outside the panel.
- **`arm_gate=author` re-keys the cycle, so the origin's C0 does not replay** (authored trec round 1, 12-10):
  `cycle_856697b458b4` against `cycle_389add…`, and round 0 re-measured the origin (≈ $0.36 on trec). Who proposes is
  a control, not measurement identity. Suspected root: the gate reaches the cycle key or the outer cells' archive key;
  only what is measured should. **Re-test:** an authored `new` on a campaign whose C0 is banked replays round 0 at $0.
- **The gate's e2e home outlives the code that stamped it** (12-11): `%TEMP%/promptpotter-e2e-*` is reused across
  gates, so a landing key rewritten on an unpushed tree leaves a home "which no step leaves" and `playwright` goes
  red. Root: the home is keyed on what the landing key reads. **Re-test:** a gate after a key rewrite is green.
- **A spec edit stales the build stamp** (x14-gate, 12-02): `webapp/vite.config.ts::webappTree` hashes all of
  `webapp/`, `e2e/` included, so `npm run e2e:fast` refuses to serve after a spec edit. Root: the stamp covers the
  bundle's inputs only. **Re-test:** a spec edit leaves the stamp unmoved.

## R22 · A bench read is one type; the origin panel is a monitor that prices and keys nothing

Lane C, after R19 · **PARTLY** (`25082f2ae`, `2c1eebe15`) · probe: none yet; 5 rows stand · keys: L (`bench_scored`);
B unv. (the row: "may move a leg's decisions") · files: `domain/bench.py`, `bench/line.py`, `run_standing.py`;
readers in `webapp/components/compare/` · needs: the crown / `pool_parent` / `stops_on` defaults
([`roadmap.md`](roadmap.md) § Forks left to the operator).

- **A line bench is read under two resolutions** (bench-one-reading, 12-11): `bench/line.py::declare_line_bench`
  reads under the launch's bound resolution (`wiring.py::bind_resolution`), while `commands/measuring.py` and the
  hierarchy listing read `cycle_bench` under `pipeline_resolve.py::resolved`. Root: one resolution reads a line's
  bench; prove both scorers' ids equal on every leg, then `declare_line_bench` takes `at` alone. May move a leg's
  decisions. **Re-test:** `git grep -c "session.bound_resolution, launch=" -- promptpotter/application/bench/line.py`
  1 → 0.
- **A read bench is filed as optionals** (bench-one-reading, 12-11): `BenchScore`'s `origin`/`selected` are
  nullable beside `status`, so `_read_holds_both` and `.graded`'s assert each restate "READ holds both levels", and
  `GradedBench` re-carries them. Root: `BenchScore`'s READ variant holds non-null `origin`, `selected` and its
  `PairedReading`. Landing key: one step translating `bench_scored` lines; every behaviour key via `HELD_OUT`'s
  paths; the webapp's four readers. **Re-test:** `git grep -c "assert self.origin is not None" --
  promptpotter/domain/bench.py` 1 → 0.
- **`RunStanding.climb` prices the panel's lead** (window-b, 12-10): `run_standing.py:328`. Under unseen draws the
  panel mostly reads nothing, so Climb mostly prices nothing. Suspected root: the panel is a monitor that was never
  retired from pricing. **Re-test:** Climb reads only what the round's election read.
- **A bench column's own level is read by name beside its grade map** (x23-readings, 12-03, a symptom):
  `domain/bench.py::BenchReading` reads its headline column by `getattr`, and `COLUMN_GRADE` maps the same columns to
  grades. Root: one column row carries both. **Re-test:** `git grep -n "COLUMN_GRADE\|getattr(own" -- promptpotter`.
- **`RunStanding.vs_origin` still reads the panel** (window-c, 12-10):
  `webapp/lib/derivations/candidate-views.ts:18` holds it (its `rate_b` draws the cycle bars), so the standing serves
  the origin panel's lead. Root: the standing holds the declared pick's level on the line's paired-lift ladder.
  **Re-test:** `git grep -c "origin_panel" -- promptpotter/domain/run_standing.py` is 0.

## R27 · Potter's wire is declared: every list bounded, every dataset- or reply-derived string fenced, one vocabulary in code and prompt

Lane C, after R22 · **PARTLY** (Window B) · probe: none yet; 5 rows stand · keys: P, each with its paid proof ·
files: `potter/dispatch/`, `potter/l1.py`, `potter/validators.py`, `assets/optimizers/potter/pipeline.yaml` · needs:
the decisions first: `l1_critique`'s floor, the list caps, the fencing ([`roadmap.md`](roadmap.md) § Forks left to
the operator). Its lead, L2's route: [`roadmap.md`](roadmap.md) § Optimizer tuning.

- **"slot" survives in the text an LLM reads** (ren's report): prompt prose, `{{slot}}` tokens and the
  `not_a_slot` / `stable_slot` names keep the word ren retired in code (arm position, prompt field,
  region). Root: the optimizer prompts say what the code says; a prompt edit is a measured change,
  so it lands with its paid comparison. **Rides with:** tune 1. **Re-test:**
  `git grep -c "slot" -- 'promptpotter/assets/optimizers/*/pipeline.yaml'` is 0. "panel" likewise
  (small-3): the prompts' "panel" means only a set of cells, never a round's arms (`RoundOutcome.proposed`).
- **`l1_critique` on minimax runs a cluster's id list to `max_tokens`** (three sightings 2026-11-18,
  `finish=length`, healed by `clean_reask` at a full call's price): ANY cluster's `sample_ids`
  repeats ids without end (outer `908474` round 1 cycles 12 ids in cluster 0; inner `1544dc`'s
  cluster 2 re-lists cluster 0's 15). potter-w1 closed both prompt facts feeding it: a cluster now
  names `mechanism` and `claim` before `sample_ids` in the layout and `schemas.py::FailureCluster`'s
  order, and each id appears once in the whole reply. Open: the paid proof. **Re-test:** the banked
  inputs (`.scratch/wave-2/bank/row111/`) re-asked under `l1_critique/1` as it now renders finish `stop`.
  **Also `l2_context`** (authored trec round 1, arm K3's inner cell, 12-10): `l1_layout.problem_description` cycled
  the same seven panels until `max_tokens` (32,172 chars, `finish=length`), then a full `clean_reask`. Suspected root,
  for both nodes: a wire list with no bound lets the decoder loop. The schema caps each list (a region at most the
  placeable panels, each once), so a loop ends at the cap. **A third face** (authored trec round 2, an inner
  `l1_critique`): `finish=length` with 0 content chars, the budget spent before any output, then a full
  `clean_reask`.
- **Dataset-derived text still ships as `TrustedText`** (x17-small, 12-03): `layer_state.py::_r_task_context`,
  `_r_rendered_prompt`, `catalogues.py::_r_pipeline_param_catalogue`, `_r_block_pool` / `_pool_items` and
  `panels.py::_r_answer_distribution` (`top_label`, a reply's answer) render text a dataset or a reply wrote, unfenced.
  Root: each dataset- or reply-derived string is `UntrustedText`. **Re-test:** each site reviewed and typed by source.
- **A critique that echoes a role or fence tag is not refused** (x17-small, 12-03): `l1.py::distil_critique` returns
  a `Critique` with no validation, so the tag refusal covers generate edits only. Root: the critique passes the same
  `validators.py` rule. **Re-test:** a critique reply holding `<system>` is refused `injected_markup`.
- **A refused arm is offered as a crossover donor** (y1-rows, 12-09, a symptom): an arm refused before a cell
  (`citation_not_in_panel`) reaches a crossover panel as `θ unread`. Suspected root: the host lists invalid arms as
  donors. **Re-test:** an offline round with a refused arm offers no crossover panel naming it.

## R28 · A matcher declares its contract and refuses a gold outside it

Lane C, beside R27 · **PARTLY** (`4ee6f5610`) · probe: none yet; 2 rows stand · keys: `MATCHERS` is fenced
byte-equal for P; a matcher's fix re-grades its datasets (T unv.) · files: `scoring/matchers.py`.

- **`em_match` hits on an empty normal form** (l4-seat-datasets recon, 12-09): `matchers.py::_squad_normalize`
  strips the articles, so a gold of `A` (a multiple-choice letter) normalizes to the empty string, and so does any
  bold span holding only an article or punctuation (`**The**`, `**.**`): `_em_match` scores 1.0. A choice dataset
  graded by `em_match` reads false hits. Root: a gold whose normal form is empty is outside the matcher's declared
  contract, refused at check-in and named, never compared. **Re-test:** `em_match("**The**", "A")` is refused or 0.0.
- **`gsm8k_match` reads a fraction gold as its last number** (l4 seat wiring, 12-09; run on the desk): a reply of
  `**3**` scores 1.0 against a gold of `1/3`, and `**0.3333**` scores 0.0. Any dataset with fraction golds is graded
  wrong. Root: the matcher parses gold and reply as the numbers they denote, never the last digit run.
  **Re-test:** `gsm8k_match("**3**", "1/3")` is 0.0 and `("**1/3**", "1/3")` is 1.0.

## R29 · The offline world owns its clock and order and has a door for every fact; no test seats a record by hand

Lane D, first (every other chain pays its price per link) · **PARTLY** (`32ca7e080`, `16fc042db`, `b3dc65bf3`) ·
probe: none yet; 17 rows stand · keys: B (`WORLD` bumps once per landing that needs it) · files:
`scripts/offline_world.py`, `offline_run.py`, `tests/world.py`, `tests/edges/`. Its readings:
[`gate-readings.md`](../operations/gate-readings.md).

- **A fact the world has no door for is hand-seated** (tw-x, tw-j2, w11-tests2, b8-doors-2; merged by critique 6,
  11-30). Root: the world holds a cycle mid-walk, cuts a budget at a cell, and walks an L4
  outer. The doors still missing, each with what it waits on:
  - **A cell's budget:** `World.campaign(cell_usd=, budget=)` cuts a round (the cut lands somewhere in it, never at
    its nth cell), so the stop and the rounds that stood are world facts; the election is `panel_gate_on`'s table.
    Still hand-seated: the parked S3, S6, S13, which need the cut at one named cell. The door does not serve them.
  - **A door per tier:** a dataset whose
    panel moves without its rows (`tests/edges/test_wiring.py`'s moved-panel fact sets the workload, since no world connector
    owns an unpinned panel: the door is a `connector=` on `World.campaign`); a `campaign(knobs=)` layer per tier, so
    a knob fact names dataset and free_tier layers.
  - **A cycle mid-walk:** the authored-arms hold (it reads the live `Cycle`'s `PotterView`, `replay_priors` and
    `L3Memory`); test_spend's mid-run ceiling through `StandingBudgetRecord` and a claim filed by hand (set-limits clamps to the
    account allowance); a pause during a scoring pass's bench pass, and a refusal after it (S8, S14); a Compare leg
    paused mid-walk and resumed (`search_incurred`; mutating `claim_price` leaves every leg green); a pause while a
    prior's catch-up is out past the sure rows (deleted at `af224d3bd`).
  - **An L4 outer:** `tests/edges/test_command_log.py`'s inner leaf; test_spend's `execute_round` patch (potter declines inner
    forks with no θ, so no leg reaches a refused rebase; the inner stop rule becomes a pure function in
    `inner/spawn.py`); an inner run that rebases while its provider refuses credit; an L4 leg mixing potter and
    capo (2); an L4 origin past 16k chars (I6).
  - **The rest of the parked facts:** a dataset with two prompt nodes (I2); a parent on fewer rows than its
    frontier (I3, I4); the `replicated` leg with a row gone and a replicate that stops or raises (S9, S10, S12);
    the `every-adoption` leg with a moved member and its set-aside (S17, S18); an `arm_gate=author` leg (S19); a
    GEPA round proposing two arms (S20); a world LLM naming `stand_on` (S25).

  Each parked fact stays a test until its door exists, then moves to a leg or is deleted by a named mutation.
  x14-world (12-02) built none of these doors: `world.walking()` cannot host an inner leaf (production refuses "An
  inner run is launched by the outer cell that measures it"), so the L4 door is an outer parked inside run init.
  The grep below read 3 before and after it. **Re-test:** `git grep -cE "state=Running\(\)|execute_round\(" --
  tests` is empty.
- **An operator's act is atomic in the offline world** (tw-j link 2): `offline_world.py::_acted` runs
  a press or a pause whole while the run's loop waits, so its legs repeat, and no leg lands a cell
  between a command's own steps, where tw-r2 and tw-r3 found their bugs. Root: the world steps the
  command and picks the cell that lands between two steps, by an event, never the clock. **Rides
  with:** wave 6. **Re-test:** a leg lands a cell between a pause's two steps, on every run.
- **Two unhealed legs move under load** (narr-3's landing): `offline_run.py --against` read
  gepa/unhealed and levi/unhealed MOVED on `decisions.ledger.round_warnings` while `gate.py --changed`
  ran its pytest beside it on 16 cores, and 20/20 UNMOVED alone on the same tree. A round warning in
  a scripted world depends on wall time or scheduling. Root: the offline world's clock and order are
  its own, so no decision or warning reads the desk's load. **Rides with:** tests-w. **Re-test:** the
  proof run beside a busy pytest reads every leg UNMOVED (keep its `eq_*` home to diff the warning).
  - Not reproduced (s0-gate, 12-09): on 4 cores, `offline_run.py --against` the base's home from two fresh homes,
    beside four whole-suite pytest processes (load average 5.8), read every leg UNMOVED, the unhealed ones included;
    the suspect stands unbuilt: `read_model.py::LedgerIndex.shielded` catches `io.py::write_lock`'s `TimeoutError`
    (an `OSError`) as `derived_file_stale`.
  w11-tests5: not reproduced beside 12 CPU spinners or a busy pytest on 4-core Linux; suspect
  `read_model.py::shielded` catching `io.py::write_lock`'s `TimeoutError` (an `OSError`) as
  `derived_file_stale` under lock contention.
- **A child's ran-lines differ between two runs of one tree** (s2-measure, 11-28):
  `offline_run.py::traced` saw 1 to 66 lines differ in 29 of 57 children (`capo/skipped`,
  `gepa/skipped` the most). So a key built from `unrun` can move on noise. bb-fold wrote the dashboard
  on the run's boundaries, not a timer: 3 of 57 now differ (`levi/every-adoption`, `levi/skipped`,
  `capo-pobb/resumed`), in `turns.py` and where a `FlightRecord` lands (`run_phase_control.py`,
  the flight record row above). Root: what a walk runs waits on the wall clock. **Rides with:** N8,
  before any key reads `unrun`. **Re-test:** two offline runs of one tree trace identical ran-lines per child.
- **`tests/edges/test_run_bill.py` holds the walk's tests**: the hand-driven walk went to the `skipped` legs
  (w8-tests3); the inner stop still patches `execute_round`. Root: it becomes an offline leg
  (`run_one`'s knobs) or a rule exposed as a pure function (`tests/CLAUDE.md` § Three tiers).
  **Re-test:** no test in `tests/edges/test_run_bill.py` patches `execute_round`.
- **Six leg asserts still fail inside the builder** (t2-journeys, 12-10): `run_rebasing`, `run_gated`, `run_l4`,
  `hold_up_doors`, `spread_reads_the_selection` and `one_family` assert on live state while the leg builds, so a red
  one kills the leg instead of naming a fact. Root: each files what it reads, and a `tests/journeys/` fact judges
  it. **Re-test:** `scripts/offline_run.py` holds no `assert` over a run's state.
- **`optimizer-plugin` no longer judges the example's straight run** (t2-journeys, 12-10, a cut): the check's holder
  `gatehouse/optimizer_plugin.py` read the deleted `offline_run.py` checks. Root: the example's leg is a journeys
  entry like the five built-ins'. **Re-test:** breaking the example's straight run turns a gate check red.
- **An offline-run invariant may say nothing** (y1-rows, 12-09, symptoms): `offline_run.py::spread_reads_the_selection`
  may be vacuous now that no leg cuts an arm on a C0-only row. Suspected root: no leg cuts early. **Re-test:** the
  invariant, broken by hand on one leg, fails it naming the rule.
- **30 edges files carry `pytestmark = usefixtures("served_home")`** (tests-ask-what-they-read, 12-11): the
  module-mark shape that chain removed for `offline`, owned by no row. Root: the fixture that opens the client
  asks. **Re-test:** `git grep -c 'usefixtures("served_home")' -- tests` is 0.
- **The offline world dispatches a layer's reply on its wire class name** (x20-layer, 12-03; 456d6985c deleted
  `L3TerminatingOutput`, the symptom): `scripts/offline_world.py::ByCallIdentity` keys each layer on
  `node.startswith(…)`, so a reply model a builder renames loses its scripted fields. Root: the world dispatches on
  the layer's node. **Re-test:** `git grep -c "node.startswith(" -- scripts/offline_world.py` is 0.
- **Tests build a box outside any home** (box-lines, 12-11): 18 edge sites construct
  `JobRegistry(tmp_path / "queue" / "jobs", …)` beside stores whose home is elsewhere, so a registry cannot know
  the home its jobs' workspaces are filed under. Root: a fact's registry is its home's (`Root.jobs_dir`).
  **Re-test:** `git grep -c 'JobRegistry(tmp_path' -- tests` is 0.
- **Held re-tests need world legs** (w11-scoring2, 11-28):
  - The origin panel under `vote: overlap` needs a leg asserting training rows ∩ measured rows = ∅.
  - The edited-scorer refit needs a world resume after `world.family()` edits the formula.

  **Rides with:** area 14's chain. **Re-test:** each leg exists and reads its claim.
- **The live round's per-arm spend is proven by no leg** (S2a fix pass, 12-05): `CurrentRound.served` fills the live
  round's arms, but every offline leg ends with no live round. Root: a paused leg reads its dashboard mid-round.
  **Re-test:** the paused leg's served live arms sum, with the remainder, to the live round's bill.
- **The L4 leg's 429 hold is counted, never placed** (wr4-money, 11-29; 2f8af2a40): `scripts/offline_run.py::run_l4`
  counts one `provider_hold` over every ledger, so the rule filing it on its sender's ledger is proven only by
  pytest. **Re-test:** the L4 leg asserts each `ProviderHoldRecord` on its sender's ledger.
- **A host's resumed run has no fact for its program** (carriers-go, 12-10): `embedded_run.py::run_campaign` passes
  `program` to `stages.py::job_cycle` at mint and resume; nothing in the suite reads it on a resume. Root: the hosted
  world (`tests/world.py`) has no program knob. **Re-test:** one `dspy_child` fact reads the program on a resume.
- **Two test sites hand-build an `Opening`** (carriers-go, 12-10) to reach `admit_job` beside the door
  `request_jobs(asks=…)`: `tests/edges/conftest.py::shared_ceiling` (a third sibling past the door's concurrent-cycles
  quota) and `test_admission_races.py::_admit` (a slot admitted apart, a race's two steps).
- **CAPO's settled race path runs in no offline leg** (w9-pass; w11-optim2, 11-28):
  `race.py::PairedTTest.cut`'s `settled` signal is reached by no leg, so a change to it moves no
  key. **Rides with:** area 09's chain, with area 14's offline legs. **Re-test:** `offline_run.py
  --coverage` reaches it.

## R30 · The gate answers from what changed: a check keys on the blobs it reads, engine-free, and the engine's cold import is cheap

Lane D, first, beside R29 · **PARTLY** · probe: none yet; 8 rows stand · keys: none · files: `scripts/gatehouse/`,
`scripts/processes.py`, `complexity_ledger.py`. Its readings (pytest's wall, the children's cold import, vitest's
start): [`gate-readings.md`](../operations/gate-readings.md).

- **Three gate modules are read by 28 of 31 checks** (gate-reads, 12-11): an edit to `scripts/processes.py`,
  `gatehouse/kit.py` or `gatehouse/selection.py` selects nearly the whole gate. Root: each holds several concerns
  every check imports whole. **Re-test:** an edit to one concern selects only the checks that read it.
- **`surface-ledger` is fast only where its facts are kept** (x15-ledger, 12-03): CI's check job restores no
  `.gate_cache/surface-ledger/`, so every run pays a cold count and the merge-base's; kept counts are never evicted;
  `shared/import_walk.py::import_statements` resolves imports during the walk, so adding a file re-reads ~450 files'
  imports; `scripts/gatehouse/layering.py::ladder` reads `__init__.py` and the plugin itself (spelling `examples/optimizer-plugin` beside
  `EXAMPLE_PLUGIN_DIR`), so `_ladder_edges` keeps a second list of its reads; and `check` treats a ceiling left
  above its count as unraised, so a later rise must raise it again, past the count. Root: CI caches the facts by
  blob; a file's import fact is its raw statements; the ladder reads through the kept facts; a ceiling equals its
  count. **Re-test:** CI's `surface-ledger` row under 10 s on a one-file diff.
- **Keying the leg store starts the engine** (g6-loop-cost, 12-10): `reached_keys` needs `unreached`, which imports
  the registries. Root: engine-free store keys. **Re-test:** a warm no-op gate imports no `promptpotter` module.
- **The walk entry reruns potter's L4 leg, which the full entry also runs** (g6-loop-cost, 12-10): the walk nests
  L4 in the straight root, and the full entry in its own. Root: one leg read by both (it touches `tests/journeys`
  facts). **Re-test:** one L4 leg per cold build.
- **A cold gate on 4 cores is CPU-bound behind the leg pool** (g6-loop-cost, 12-10).
  - `offline-run` holds 3.42 slots, leaving one lane, so walk+playwright or pytest wait.
  - The cold gate went 414 → 448 s on the cloud box at G6.
  - Root: the legs share one pool budget with the gate, or the walk rides `offline-run`'s pool.
  - **Re-test:** a cold `gate.py` on 4 cores is under the BASE wall.
- **A second worktree's venv lacks the pinned extras** (s0-gate, 12-09, symptom): the gate built a worktree's `.venv`
  without `cryptography` until `uv sync --all-extras`. Suspected root: the gate re-execs into the owner tree's
  venv, so a worktree's own is never completed. **Re-test:** a fresh worktree's `gate.py --only pytest` imports
  every pinned extra from its own venv.
- **`shared/statistics.py` rebuilds no capo leg** (window-c, 12-10): a gate hole; an edit there moved capo's
  decisions and no leg was rebuilt until a later link. Root: the leg store keys capo's legs on it. **Re-test:** an
  edit to `shared/statistics.py` alone rebuilds capo's legs under `gate.py --changed`.
- **A syntax error in a script a check reads crashes the gate** (gate-reads, 12-11):
  `scripts/gatehouse/kit.py::_imported` runs `ast.parse` on every read script when `graph.py` is imported, so a
  broken `scripts/build_specs.py` prints a traceback instead of a red `pytest`. Root: `code` assumes the files it
  reads parse. **Re-test:** a syntax error in `scripts/build_specs.py` gives a named red under `--changed`.

## R20 · The environment, the home and the install's public host are read once, at the edge

Lane D · **PARTLY** (`e8feb5f63`) · probe: none yet; 3 rows stand · keys: none · files: `health.py`, `cli/main.py`,
`datasets/authored.py`, `mcp/server.py`.

- **The MCP door's host guard reads the CORS origins** (box landing, 11-28):
  `presentation/mcp/server.py::_manager` takes `TransportSecuritySettings.allowed_hosts` from the netlocs
  of `ALLOWED_ORIGINS`, a CORS list. The SDK checks the host by default
  (`enable_dns_rebinding_protection=True`).
  - The box's value reads `https://app.promptpotter.dev` while its public host is
    `app.promptpotter.com`, live since before that day's env merge. So an MCP client at the public host
    is likely refused (unverified).
  - CORS is its only other reader: the webapp is same-origin, and sign-in reads `oidc.json`'s
    `redirect_uri`. So `deploy-linux/README.md` § Tier 2's "sign-in stays broken until both move" is
    stale for it.

  Root: the install's public host is one fact that the guard and the CORS list both derive from, never
  a CORS key standing in for the host. **Rides with:** the next box step, the operator's: `.com`, or why
  `.dev` stays. **Re-test:** an authenticated MCP `initialize` at the public host answers 200.
- **A process's `Root` is built by hand past its door** (x16-envdoor, 12-03): `store/root.py::Root.pacings`
  defaults to an uncapped book, so `health.py::_box` builds `Root(path)` with no install caps and a book of its own (a
  job's process takes the caps through `Root.from_env`, `worker.py::work`). Root: `pacings` has no default; a door's
  `Root` rides down. **Re-test:** `git grep -n "Root(" -- promptpotter | grep -v "Root()"` reads 0 outside `root.py`
  and the doors.
- **A relocated dataset tier still reads the wheel's `defaults.yaml`** (recon 8, 11-30): `Stores.install_datasets_root`
  is relocatable (`world.py:176` asserts it differs), but `datasets/authored.py:97,300` and
  `store/dataset_access.py:190` read `defaults.yaml` at `paths.install_datasets_root()`. Root: the defaults are
  read off the tier the `Stores` names. **Re-test:** `git grep -n "install_datasets_root()" --
  promptpotter/application/datasets/authored.py promptpotter/infrastructure/store/dataset_access.py` reads 0.

## R25 · A served value is its aggregate plus the live round; a checkpoint is written by a writer

Lane D · **PARTLY** (`eb40b1b33`) · probe: none yet; 5 rows stand · keys: none · files: `read_model.py`,
`served_dashboard.py`, `dashboard_fold.py`. Its readings (a re-score that disagrees, a cold dashboard read's race, a
cold read's unpickling): [`gate-readings.md`](../operations/gate-readings.md).

- **The live reads re-serve history per poll** (a hot-path pass, ✓ unless reported): `snapshot_frame`
  re-folds per connect, a ray page re-folds per "older", and `served_dashboard.py::_serve` dumps every
  closed round and arm per poll to hash `series_version` and asks `line_retired`, which re-reads every
  cycle's rounds (the wire half is closed: a held series re-sends no closed round). Root: a value is its
  aggregate plus the live round, never a copy of its history: the series version and the line's
  aggregates are a dashboard fold stamped at each close. **Re-test:** a poll naming the series it holds
  reads no closed round.
- **A read through the shared index writes a snapshot** (x15-kern, 12-02): `read_model.py::_CheckpointedTail._file`
  writes under an opened home on a read path, so any read a landing's plan adds would bring the dry-run write back.
  Root: a snapshot is written by a writer, never a read. **Re-test:** a dry-run that reads through the index leaves
  the data root's file list unchanged.
- **An install or research definition edit ticks no feed** (those tiers sit off every stamp); the cells ETag
  does move (`dataset_access.py::definition_version`). **Re-test:** a definition edit moves the dataset's feed version.
- **A run's last round close may never be filed as a cut** (checkpoint-frames-bounded, 12-11): a close folded by
  `_take` after the last `_file` stays in `_pending` until a refresh. **Re-test:** a finished run's checkpoint
  holds a cut at its last close.
- **A nested address's input stamp walks the whole family** (S1b, 12-04): `read_params.py::HierarchySubtreeParams`'
  `validated` stamps every store of the top campaign's family, which is 53% of an inner run's 0.5 s read. Root: the
  stamp covers the stores the body reads. Needs a proof that an outer-only write never serves a stale 304.
  **Re-test:** an inner read's stamp reads its own campaign's stores, and an outer write still moves the outer's.

## R24 · One wire model per subject; a surface words nothing; a served field has a reader

Lane D, after R25 (its offers after R01, its record-backed rows after R13) · **PARTLY** · probe:
`complexity_ledger.py`'s `p_served` 34 and `p_unread_fields` 1; `git ls-files webapp/lib/derivations` 37 files ·
keys: none · files: `views/`, `read_params.py`, `evidence/subjects.py`, `webapp/components/{candidates,ingest}` ·
needs: the decisions on the served-unread fields, a frame's `sequence` and `RankAgreement`'s two fields
([`roadmap.md`](roadmap.md) § Forks left to the operator).

- **The served contract is generated and the browser derives nothing (root E)**: re-measured at `a1329cc69`
  (recon `.scratch/wave-10/recon-served.md`). `webapp/lib/derivations` has 37 files: 1,576 source lines and 2,111
  of tests. Its 23 sources already read served facts (`facts.stands`, `facts.standing`, `main_line`, `origin`,
  `RUN_PHASE_INFO.walks`) and recompute none. 19 are presentation (1,037 lines) and 4 are mixed (539), and the
  mixed share is a surface's own:
  - `run-phase.ts::withActs` and `refusalText` word served acts "in the browser's words", as the terminal's
    `views/render/*::acts_line` does;
  - `lineage-candidates.ts::withdrawnUnder` previews the operator's unrun scenario edits (`useScenarioEdits`);
  - `node-config.ts::configRows` (`ConfigMode`) and `parseParam` lay and check an editor's rows over the served
    schema and bounds;
  - `wonOnTheta` and the run-phase act copy are gone.
  What the root still owns is the rows that ride with it: the Candidates card and charts below, **Adapters over a
  flat served shape** (with `candidate-search-point.ts::nodeConfigs`, which filters non-dict nodes out of
  `resolved_params`), and **Served fields the browser never reads**. Its Python twin, `tests/factories.py`, was
  measured and its row dropped (`.scratch/wave-10/recon-factories.md`): 5 of its 69 names build a served type, all as
  in-memory engine inputs with hand-bent fields that no served read varies. **Run data:** none. **Rides with:**
  webd. **Re-test:** the rows riding with root E are closed.
  - Riding (EP 08 and x13-doors, 12-02): `lib/hooks/useOriginEvidence.ts` and `useCompareWithOrigin.ts` pass the
    viewed path to the cycle-scoped `lineage-candidates.ts::armAt`, so a candidate inherited from below a fork's
    cut is looked up under the fork. On a fork's leader view "comparing to origin…" never resolves, the Signals
    rows show the origin's numbers under the leader, and "Open in Compare" opens the origin alone.
    `ArmReading.arm` already serves where an arm was walked.
- **The tree's crown sentences are client-worded** (x15-candui, 12-03): `DendrogramStrip.tsx` and `Forest.tsx`
  hand-word a crown ("round winner…", "the round's only arm…", "selected — its round has not closed yet"). Root: a
  crown `Said` served on `CandidateFacts`. **Re-test:** `git grep -c "the round's only arm" -- webapp/components` is 0.
- **The lens movement line and rank marks are client-worded** (x15-candui, 12-03): `FitnessRankSummary.tsx` builds
  "moved up/down/unchanged" and the `MOVE_MARK` Record over served counts, and `SampleSetControl.tsx` writes
  "Measured in n/of rounds" itself. Root: `LensShift` and `SampleRounds` serve their sentences as `Said` parts.
  **Re-test:** `git grep -cE "MOVE_MARK|Measured in" -- webapp/components` is 0.
- **A lane title prints `undefined` on a missing state figure; the mint's glyph is client-side** (x15-candui,
  12-03): `Forest.tsx` reads `figureOf(cycle, "state")?.value` into its title, and `lineage-tree.ts::KIND_GLYPH`
  words the mint. Root: the state figure is a typed field (or its miss is said), and the `mint` tag serves its glyph.
  **Re-test:** `git grep -cE 'figureOf\(cycle, "state"\)\?\.value|KIND_GLYPH' -- webapp/components` is 0.
- **Candidates and node-surface keep words for served sets** (w11-web census, 11-27; x15-candui served the lens
  labels): `SnippetLibrary.tsx`'s `FACET_LABEL` Record and `lineage-tree.ts`'s hand-written link-note words. Action:
  the words are `Worded` rows. **Rides with:** NODEUI (the facets). **Re-test:** `git grep -cE "FACET_LABEL" --
  webapp/components` is 0 and `lineage-tree.ts` holds no link-note sentence.
- **An arm's walking cycle is not served** (x15-pageui, 12-02): `paired_reading.py::ArmName` serves round, key
  and label but not the cycle that walked the arm, so `lineage-candidates.ts::armAt` climbs `CycleSpawn.parent` to
  find an inherited arm (and `useOriginEvidence.ts` calls it twice per pick). Root: `ArmName` serves its walking
  cycle's address and `armAt` reads it; `domain/arms.py::arm_name` does not know its cycle yet. Same root, on
  the steps read: a "Cx · row N waiting" step is served `arm: null` though its words name the arm, so
  `time-ray.ts::placeSteps` files it on its round's band, not under its bar. **Re-test:**
  `git grep -c "spawn.parent" -- webapp/lib/derivations` is 0.
- **A dataset-cells read holds its own address** (x20-flagfield, 12-03, a symptom; x21-payloads closed the draft id
  half into `command_payloads.py::DraftAddressed.draft_id`): `read_params.py::DatasetCellsParams` holds its own
  optional `campaign_id`/`cycle_id`/`descend` beside `CycleAddressed`, where under `descend` the ids name the walk's
  root and `scope` picks the subject. Root: `scope` and the address fuse into one subject (a wire move). **Re-test:**
  `DatasetCellsParams` declares no `campaign_id`.
- **A listed campaign's Delete is typed nullable** (wr3-subtree, 11-29): `CampaignMenu.tsx` guards a null `delete`
  the listing never serves, because the listing and the deep read share `domain/hierarchy.py::HierarchyCampaign`,
  whose `delete` is null under the subtree read. Root: a listed row is typed by what the listing serves.
  **Re-test:** no listing reader guards a null the listing never serves.
- **A leaf's kind is declared but never served** (n100, 12-09): `domain/value_tree.py::ValueLeaf.kind` (`LeafKind`)
  reaches only `optimized.txt`, and `SubjectDiff.tsx` infers the keyspace from the key's spelling. Gym-general already:
  `candidates/`, `compare/`, `dashboard/`, `criterion/`, most of `searchpoint/`. Prompt-bound: `node-surface/`,
  `pipeline/NodeKnobsPanel`, `SubjectDiff`, `SteerForkPanel`, `OpenedCell`'s body. Root: one served `kind` on
  `CampaignPipelineResponse` and one `kind → view` map, so a domain view is one `LeafKind` member and one row.
  **Re-test:** `git grep -c LeafKind -- webapp` > 0, and `SubjectDiff` reads the served kind.
- **EP 08 wording** (12-02), each [U]: a JSON `--set` refusal's wording; the stop box prints the `repr` of
  `pipeline_overlay`; a `\\?\` path prefix in a printed path; "identical origin already run" on head-to-head arms;
  "0 candidates on 40 cells". Root: each is a served row worded once. **Re-test:** none of the five strings prints.
- **A check-in says nothing on the terminal until the readout opens** (x14-term, 12-02):
  `presentation/cli/commands/launch.py::_checkin` lost its progress lines with the stderr summary, so the
  resolver's turn is silent. Root: a check-in has no readout of its own, though its turn bills the draft's cycle
  ledger. **Re-test:** a launch's resolver turn leaves lines in the draft's readout.
- **A subject copies its address** (x21-evidence, 12-03): `SubjectReading.{key,kind,inside,campaign_id,cycle_id}`
  restate its `Subject`. Root: serve the address once and derive `readingPath` from it. **Re-test:**
  `git grep -cE "^\s+(campaign_id|cycle_id|inside): " -- promptpotter/application/evidence/subjects.py` 3 → 0.
- **The readout words a run's blocks beside the fold** (x20-onefold, 12-03; its formula, served rounds, `Said` line
  and look-ahead (x21-printer) closed): `readout.py` keeps the block tally (`_block_racing`, `_block_decided`,
  `_blocks_of`, `_block_size`, `_headed`), `_handle_race_standing`, `on_sample_order`, `_standing_printed_for` and
  `_order_shown`. Root: `Measuring.block` is not folded once an arm concludes; the tally becomes a narration row (a
  served move the chat reads too). **Re-test:** `git grep -cE "def (_handle_\w+|on_\w+)\(" --
  promptpotter/application/views/readout.py` 14 → the handlers that lay out a served row, each named.
- **Money and fitness are still formatted by hand in places** (x20-onetext, 12-03): `maintenance/landing.py`'s
  refund lines print `${usd:.4f}` beside `usd_text` (a `tests/edges/test_landing.py` fact pins `$0.2500`), and
  `shared/composite.py`, `render/ansi.py` and `optimizers/levi/members.py` format a composite fitness at `:.4f`
  beside `level_text(.., "score")`, which `shared/` cannot import. Root: the score unit's format sits below
  `domain/`. **Re-test:** `git grep -nE ':\.4f' -- promptpotter` holds only the head-to-head spend lines.
- **Machine status and install spend word their jobs shapes by hand** (x21-printer, 12-03): the `machine-status`
  and `install-spend` renderers word `application/jobs/` shapes that carry no `Said` row, so no record printer can
  print them. Root: each jobs shape serves its `Said` rows. **Re-test:** both renderers lay out served `Said` only.
- **The draft wire restates the draft** (x21-draft, 12-03): `DraftCampaignWire` repeats ten `DraftFile` fields.
  Root: serve the held part as one nested object; `useIngestFlow` and the `ingest/` readers move with it.
  **Re-test:** `git grep -c "draft\.\(slug\|headers\)" webapp/` 4 → 0.
- **GEPA's minibatch gate is read on a composite no readout explains** (ep08 R20, 12-02): on
  `justlogic-d456-oss20b__7cfb2d` all three children tied their parent on hits over the 3-row minibatch and were cut
  on a sub-point composite gap (`0.699 ≤ parent's 0.717`, both 2/3), so the run kept no offspring. A tie fails
  Alg. 1's strict test as well. The defect: the readout's formula line
  (`fitness * (0.92 + 0.08 * 692.0 / max(692.0, tokens))`, at most `fitness`) cannot yield the 0.699 printed beside
  2/3 hits, so the composite folds more than it shows. Root: the readout prints the composite the gate read, term
  by term. **Re-test:** a GEPA round's printed terms recompute the composite its gate cut on.

## R26 · webapp-v2 steps 2–5: every pane through `Pane` and `ReadState`

**PAUSED** · probe: none yet; 11 rows stand · keys: none · needs: the design decision on the two green tones
([`roadmap.md`](roadmap.md) § Forks left to the operator). Its reading, the hidden running dot:
[`gate-readings.md`](../operations/gate-readings.md).

- **Spend's chart draws no key** (webapp-v2 step 1, 12-05): `dashboard/scoring/SpendPane.tsx` asks for
  `legend: { display: true }`, but `webapp/lib/chart.ts` never registers chart.js's Legend plugin, so the stacked
  kinds wear inks nothing names. Root: the Plot step's one legend from the series registry. **Re-test:** the Spend
  lane names each ink.
- **Four panes draw a stale body with no failure line** (S1c, 12-05): `components/ui/states.tsx::ReadState` says a
  kept body's failure above it (I2), but `pipeline/PipelineFlow.tsx:60`, `node-surface/NodeConfigEditor.tsx:236`,
  `pipeline/NodeKnobsPanel.tsx:86-94` and `chat/HardSamplesPreview.tsx:19-41` read `readGap` / `shownData` by hand
  and draw the kept body alone under a failure. Root: each renders through `ReadState`. **Re-test:**
  `git grep -cE "readGap\(" -- webapp/components/pipeline webapp/components/node-surface webapp/components/chat` is 0.
- **`ReadState` reads a 404's ready-null answer as loading forever** (arc/v2-pane, 12-05): Samples routes around it
  through Pane's own read gap (`MeasurementsPane`). Root: `components/ui/states.tsx::ReadState` maps a ready-null 404
  to its gone or empty state, and the route-around goes (S1c's fix pass owns `states.tsx`). **Re-test:** a Samples
  read that 404s shows a word, never a spinner.
- **With no root cycle the Files pick does nothing** (arc/v2-pane, 12-05): `files/FileTree.tsx`'s `filePick` setter
  is silently inert. Root: the Files pane's subject is the viewed cycle, and with none it says so instead of offering
  picks. **Re-test:** Files with no viewed cycle offers no inert pick.
- **The mask panel's open state is keyed on the root campaign** (land/v2-a, 12-05):
  `candidates/useCandidatesModel.ts::useCandidatesModel` keys `maskOpen` on `viewed.root.campaignId`, so opening the
  mask on one inner run opens it on the outer and on every sibling. Root: key it on the drawn campaign
  (`pathCampaign`), as the lanes are. **Re-test:** the mask opened on inner run A reads closed on inner run B.
- **Compare's map falls back to the top campaign** (land/v2-a, 12-05): `compare/ChannelMap.tsx::ChannelMap` draws the
  subject's whole top campaign under the "cut" caption while a channel has no reading. Root: no reading draws the
  warming state (`LINEAGE_WARMING`), never a second source. **Re-test:** a channel whose reading has not landed draws
  "warming", not a forest.
- **A steer fork's second prompt edit reverts its first** (snipfork, 12-03): `SteerForkPanel.tsx`'s apply handler seeds
  every node's editor from the static `startPrompts`, so committing a second node's prompt drops the first's edit,
  and its snippet versions follow the last patch. Root: the fork host re-seeds `point` from its own edit.
  **Re-test:** two nodes' edits committed in turn both reach `ForkStart.origin_prompts`.
- **A steer fork's config rows start unlocked** (x15-nodeui, 12-03): `node-config.ts::configRows` (values mode) seeds
  every row `locked: false` whatever `movable_by` says, so the fork's lock glyphs and its node lock disagree. Root:
  `configRows` seeds `locked` from the served flags. **Re-test:** a steer fork's held param renders locked.
- **An open menu covers the masthead's glance on a 375px phone** (x21-landbc, 12-03, a symptom): the bench figure's
  served sentence ("BENCH FITNESS 0.50 → 0.50", x21-printer) wraps the glance to a fourth row, so the account view's
  tabs menu, anchored to its trigger (`components/ui/overlay.ts::useAnchored`), opens over "Open Spend", "Open Candidates" and
  "Open Leader". Root: an open menu claims the taps it covers (a scrim) or flips away from controls. **Re-test:**
  `node e2e/start.mjs e2e/walk/responsive.spec.ts:40 --project=touch` green.
- **A lens equal to the viewed cycle's served criterion is still sent** (S1, 12-04, accepted then): a `;lens=`
  surviving a move into a cycle whose criterion it equals re-scores the whole deep tree (4.28 s vs 3.51 s on :8001,
  a `read_under` line on 9 cycles, `lens_value` on 22 candidates). Root: `lib/state/workspace.tsx::navigate` drops a
  lens equal to the viewed cycle's served criterion at the move. **Re-test:** the next read after such a move carries
  no `lens`.
- **A Files spec skips instead of walking under a parallel walk** (g3-schedule, 12-09): `webapp/e2e/walk/
  records.spec.ts:30` counts the tree's buttons without waiting, so under `fullyParallel` it reads 0 and skips.
  Root: wait for the first entry before counting. **Re-test:** two walks skip only `compare.spec.ts`'s world-gated
  test.

## Nits

`file` · grep or symbol, today's count → target. No prose; the chain that owns the file empties its lines.

- `promptpotter/infrastructure/store/io.py` · `move_tree`'s `rmtree_robust(kept)` over `checkpoints_of(src)` →
  `drop_checkpoints(src)`; a moved subject leaves nothing under its old mirror (R25)
- `promptpotter/infrastructure/store/campaign_store.py` · `git grep -n "int | None" --
  promptpotter/infrastructure/store/campaign_store.py` names `CampaignStore.append` → names no append;
  `promptpotter/infrastructure/llm/telemetry.py` · `git grep -c "def billing_ledger" -- promptpotter` 1 → 0, its
  callers (`inner/tasks.py`, `spend_book.py`) call `bound_ledger`
- `promptpotter/infrastructure/store/user_store.py` · `git grep -c "_base_dir / CONSENT_FILE" --
  promptpotter/infrastructure/store/user_store.py` 1 → 0: `consent_trail` reads `self._consent.path` (R07)
- `promptpotter/infrastructure/store/ruler_store.py` · `fold` files its delta outside the lock → the delta is computed
  under the write, `Log.append` taking rows made under its lock; two concurrent folds on one tenant file
  consecutive versions
- `promptpotter/application/optimizer_contract.py` · `git grep -cE "walked\[[0-9]\]" -- promptpotter` 2 → 0:
  `RoundWalk.walked` returns named fields, which `runner/round.py` reads by name
- `promptpotter/application/bench/line.py`, `runner/entry.py`, `inner/spawn.py` · `git grep -c "span.own" --
  promptpotter` 3 → 1: one function of the line's spans (`line_round_budget`)
- `promptpotter/domain/fitness_fold.py`, `promptpotter/application/scoring/paired.py` · `pooled_band` and
  `grade_measurands` each resolve `column.unit` → one def reads `GradeColumn.unit`, resolved under a fitness unit
- `promptpotter/domain/results_health.py` · `origin_said` checks `none_right` before `out_of_form` → ordered by
  cause; an origin whose every reply falls back says the form
- `promptpotter/connectors/dbllmbench.py` · `git grep -c "spent=" -- promptpotter/connectors/dbllmbench.py` 8 → 0:
  `CellUnscoreableError.spent` belongs to connectors whose cell is one send (R16)
- `promptpotter/domain/cycle_index.py` · `git grep -c stood_below -- promptpotter` 8 → 0: `cut_round` is the one
  name; holders `mask/divergence.py`, `mask/load.py`, `mask/record.py`, `campaign_store.py`,
  `tests/edges/test_fork.py`, `test_fork_steer.py` (R05)
- `promptpotter/domain/fork.py` · `git grep -c "per caller" -- promptpotter/domain/fork.py` 1 → 0: `ForkTrigger`'s
  docstring names the act, never the caller (R05)
- `promptpotter/application/commands/cycle_acts.py` · `git grep -c read_payload_file --
  promptpotter/application/commands` 1 → 0: the reader moves into `presentation/cli/commands/writes.py`
- `promptpotter/application` · `git grep -cE "is NodeKind.LLM" -- promptpotter/application` 5 → 1: `PipelineSchema`
  owns an `llm_nodes` read (`inner/tasks.py`, `optimizer_contract.py`, `optimizer_manifest.py`) (R21)
- `promptpotter/domain/pipeline_schema.py` · `git grep -c "def token_bound_of_bytes" --
  promptpotter/domain/pipeline_schema.py` 1 → gone, or it bounds (R21)
- `promptpotter/application/pipeline_resolve.py` · `git grep -c "_folded\[" --
  promptpotter/application/pipeline_resolve.py` 2 → 0: `ParamLayers.fold` returns a named pair (R23)
- `promptpotter/application/optimizer_manifest.py` · `_walk` counts `selected.member_nodes` as reached → the round's
  walk (`_round_plan`); under `arm_gate: author` it holds no escalation layer (a row in
  `tests/rules/test_optimizer_manifest.py`'s author table)
- `promptpotter/infrastructure/dataset_hub.py` · `SourceKind.extra` is per kind → the `benchmarks` extra belongs to
  the split reader (`from_hub`); a hub `path:` definition's `source_extra` is `None`
- `promptpotter/application/optimizers/potter/l1.py`, `optimizer_contract.py` · `git grep -c "check_ids" --
  promptpotter` 2 → 0: `ReviewReading.check_ids` and its writer go
- `promptpotter/application/optimizers/potter/knobs.py` · `EscalationKnobs.couplings` lists its knobs by hand → the
  rung a knob is read under is declared on the field; a new field without a rung fails at import (R09's leftover)
- `promptpotter/shared/errors.py` · `SlugTakenError` and `RateLimitedError` pass `code=` through `super().__init__`
  → a class attribute, as their siblings (R17)
- `promptpotter/domain/head_to_head_plan.py` · `_Key` refuses `-` where `ArmRequest.arm_key` takes it → one key
  grammar; a `capo-b5` arm is priced
- `promptpotter/application/views/render/evidence.py` · `git grep -c "def _model_lines" -- promptpotter` 1, in
  `evidence.py` → 1, in `views/render/primitives.py`, one printer over any served model (R24)
- `promptpotter/presentation/cli/main.py` · `git grep -c "entry_root()" -- promptpotter/presentation/cli/main.py`
  2 → 1: `land_at_entry` takes the `Root` its caller entered (R20)
- `tests/edges/test_reset.py` · `git grep -c "def _pass_started" -- tests` 1 → 0: named for the asked pass it builds
- `tests/edges/test_read_model.py` · `git grep -c 'usefixtures("offline", "optimizing_memory")' -- tests` 1 → 0:
  each fact asks for what it needs (R29)
- `scripts/offline_run.py`, `scripts/gatehouse/offline_legs.py` · `TRACE` / `DERIVED` defined in both → one
  definition each, owned by `last_green.py` (R30)
- `scripts/processes.py`, `scripts/last_green.py`, `scripts/complexity_ledger.py` · `git grep -cE
  '"legs"|"surface-ledger"' -- scripts/processes.py scripts/last_green.py scripts/complexity_ledger.py` 4 → each
  name once, at its def: each writer asks the table for its path (R30)
- `scripts/processes.py` · `run` returns `out + err` → one pipe (`stderr=STDOUT`); a child interleaving both reads
  in order (R30)
- `paper/bbeh-comparison/bbeh_potter_runner.py` · pins `promptpotter==0.8.20`, imported by no gate check → names the
  release it runs against; a fix to it targets that release

## Elsewhere

Not this tree's shape; each belongs to the list named.

Belongs to the TermNorm repo's own list:

- **TermNorm serves no rewrite field**: TermNorm's `GET /pipeline` `llm_only.prompt_info` lacks
  `rewrite_field`. Action (TermNorm repo): serve `rewrite_field: instruction`, then
  `connectors/termnorm.py`'s `prompt_info` template line goes. **Re-test:**
  `git grep -n "rewrite_field" -- promptpotter/connectors/termnorm.py` is empty.
- **PromptPotter does not read TermNorm's served wire contract**: the probe reads `/status` while
  TermNorm's `xconn` branch serves `GET /version` (`{revision, contract}`); `connectors/termnorm.py`
  probes `/status` and `::_EXPECTED_REVISION` is `None`, so a co-owned backend fix replays stale results;
  on the `xconn` branch `/status` loses its version word, so `_termnorm_version_check` reads None there.
  Action: the probe reads `/version` and refuses another contract; the revision folds into TermNorm's
  answer identity. **Rides with:** xconn 3, after TermNorm's `xconn` reaches the box. **Re-test:** a
  launch against a backend one contract behind fails at the probe, naming both numbers;
  `connectors/termnorm.py` probes `/version`. The probe half is built on `hold/w11-termnorm-version`
  (87e964e05, w11-connectors). It lands once TermNorm's master serves `GET /version`: until then it
  refuses every termnorm launch.
- **TermNorm words a warning's step into its message** (`research_pipeline.py`), though `StepWarning`
  carries the step as a field. Fixed only on TermNorm's `xconn` branch (11b1dbe); master (ce4f15b) and
  the box still word it (master `research_pipeline.py:278`). Action: the message is the fault alone.
  **Rides with:** xconn 4. **Re-test:** `git grep -n "failed: {" -- backend-api/api` in the TermNorm
  checkout, on master.
- **`infrastructure/llm/send_pacing.py::SendBudget` stops at the relay's door**: TermNorm's
  `_MAX_ATTEMPTS` retries on its own (terminus-2's `_query_llm` no longer does: `connectors/harbor.py::_AgentModel`
  raises a send the budget closed again, unsent). The remedy is the upstream redesign. **Rides
  with:** xconn 4. **Re-test:** the relay's retries, not one constant: on TermNorm's `xconn` branch
  `_MAX_ATTEMPTS` becomes per-node `max_attempts` (`pipeline.json:156,232,287,325`), so a grep of
  `_MAX_ATTEMPTS` reads closed after that merge while the relay still resends; count the relay's
  resends for one 5xx instead (`grep -n "_MAX_ATTEMPTS = " <termnorm>/backend-api/core/llm_providers.py`
  on master, `max_attempts` in `pipeline.json` on `xconn`).

Belongs to the `/potter-box` checklist:

- **The MCP door's claude.ai connector is unproven on the box**: the door serves Streamable HTTP at
  `/mcp/` on the account's bearer (`promptpotter/presentation/mcp/server.py::HttpDoor`). Action: the
  operator's step after the box update, a connector with the token as its `Authorization` request
  header. **Rides with:** the next box update. **Re-test:** in claude.ai, a custom connector at the
  box's MCP URL answers `tools/list`.

Belongs to micro-services' own list:

- **The live Signup Intake stores `account_count` as text** (box landing, 11-28; a note: micro-services
  owns it). The live n8n workflow `G766da6yCLuQS50T`'s Shape Web Signup and Normalize nodes write
  `$json.body.account_count || ''`. The repo copy (`micro-services/shared/signup-intake.n8n.json`)
  writes `Number(...) || 0`, and `infrastructure/outbound.py::forward_new_account_to_crm` sends an int.
  The fix is a guarded PUT of the repo version, carried in micro-services' own list. **Re-test:** both
  nodes of the live workflow read as the repo copy's.
