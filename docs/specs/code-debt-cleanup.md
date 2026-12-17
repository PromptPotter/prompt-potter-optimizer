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
| A 1 | R04 | a launch is its job's lines | DONE | `LaunchRequest`, `Launched` 0 · 0 rows | L (moved once) | — |
| A 2 | R05 | a fork's ask is its start | DONE | `class ForkStart` 0 · 0 rows | L (moved once), P (labels) | — |
| A 3 | R01 | a command is decided by its handler | PARTLY | `Applier(` 0 · `inner_refusal` 0 · `slot == "spawner"` 0 · `-> str` refusal defs 0 · `def for_hold(` 0 | L (moved by r01c, r01f) | a skip's searchpoint, held on S3; a job's ending files its code |
| A 4 | R06 | `Stores` is the opened account | OPEN | `Stores` 491/78 · `type_cycles` 6 | none | R01; alone, last |
| A | R03 | every holder is a job; one gate per jobs dir | PARTLY | `hold_cycle`, `hold_pass` 0 · 1 row | none | rides the link moving `ring`'s bells beside their subject |
| A | R02 | an inner run differs in values | DONE (r02c, 12-17) | five retired names 0 · 0 rows | L (moved by r02b) | — |
| A 5 | R07 | who an account is, is a log | PARTLY | `_append_audit` 5/1 | L | the one confirmed box step |
| A 6 | R08 | a box fact is a box line | OPEN | `NOTICES_FILE`, `bulletin_board` 14/5 | L | decided 12-11: notices stay; its two rows |
| B 1 | R13 | a fact is filed once; state is its fold | PARTLY (r13f, 12-16) | `not phase.cancels` 0 · 8 rows | L, B unv. | next r13g |
| B | R14 | a fault is a filed fact | DONE (r14b, r14c, 12-17) | 0 rows | L | — |
| B 2 | R15 | a stop is declared at one door | PARTLY | none yet · 3 rows | L, B unv. | decided 12-11: a budget raise binds at once |
| B 3 | R16 | a hold is what the caps can spend | PARTLY (α done; β D1-D2 by r16b, r16b2; D3 by r16e link A and r16e2, 12-16; D5-D6 by r16c, 12-17) | none yet · 19 rows | B unv. | R15; next r16g, r16f |
| B 4 | R17 | a served code is a type | DONE | bare `PotterError(` 0 · 0 rows | L (moved once) | — |
| B 5 | R18 | every file one `KINDS` row; a landing waits on what it reads | PARTLY (r16c, 12-17: a folded kind hashes the line it stores) | fates decided 5 · 4 rows (cold archive; r19c's two; r10e's home the CLI refuses) | L (moved r18c, r18d, r16c) | next r18e |
| C 1 | R23 | one `Resolution` reads a run | PARTLY | probe's `short` lines 21 → 9 · 3 rows | none (moved none) | next r23f; its first row waits on the backend's repo shipping its schema |
| C 2 | R21 | one typed node document | PARTLY (r21b, 12-17) | `dict[str, Any]` 540/125 | L, P | three rows open, chain r21c: a seat's arm resolved outside its door, an operator's arm typed at the seat (after r16c), a steer's model range |
| C 3 | R10 | an optimizer is a manifest of library members | PARTLY (r10e, 12-17) | `Proposer` subclasses 7/4 · 4 rows | L, T, P, B | next r10f |
| C 4 | R19 | an identity names what was measured | DONE (r19c, 12-16) | shuffle, mtime, module digest 0 · 0 rows | T (moved by r19, r19b, r19c), L (r19c) | — |
| C 5 | R22 | a bench read is one type; the panel is a monitor | DONE | `COLUMN_GRADE` and `bound_resolution, launch=` 0 · 0 rows | L (moved once) | decided 12-11: the defaults stand |
| C 6 | R27 | potter's wire is declared | DONE | the import of `dispatch/schemas.py` and `l1_wire_schema.py` (`unbounded_arrays`: 0 unbounded lists), 0 bare dataset texts · 0 rows | P (moved; paid proof the lander's) | `roadmap.md` cites its heading |
| C 6 | R28 | a matcher declares its contract | DONE | hostile-gold rule 0 · 0 rows | T (moved once) | `roadmap.md` and `induced-judge.md` cite its heading |
| D 1 | R29 | the offline world owns its clock and doors | PARTLY | none yet · 5 rows | B | first: every chain pays it; next r29c |
| D 1 | R30 | the gate and the suite cost only what they guard | PARTLY | `test_lines` 17,743 · `test_facts` 237 · 7 rows | none | first: every chain pays it; next r30j |
| D 1 | R20 | env, home and public host read once | DONE | edge reads 0 · 0 rows | none | gate-readings cites its heading |
| D 1 | R25 | a served value is its aggregate plus the live round | DONE | 8 → 3 · 0 rows | none | R24 cites its heading |
| D 2 | R24 | one wire model per subject | PARTLY (r24d, r24e, r24f, 12-16; r24f-2, r24h, 12-17) | `p_served` 7 · `p_unread_fields` 1 (R16's `SendWaiting.waits_on`) · 25 files | none | R01; decided 12-11: show the acted-on fields, drop the rest; next r24g, r24i |

Done, no heading: R09 knobs are served from their model (its leftover is in § Nits) · R11 the gate states the piece
order (`piece_edges` 402, a count that only falls) · R12 the browser's command door is generated · R26
every pane through `Pane` and `ReadState` (Compare dissolved into Leader; one searchpoint Document).

## R04 · A launch is its job's lines: the mint runs in the job's process; no carrier

Lane A, first · **DONE** (r04) · probe: `git grep -cE "\b(LaunchRequest|Launched)\b" -- promptpotter` 0; no row
stands · keys: L moved once (an empty step).

## R01 · A command is decided by its handler; an offer is the same function run dry

Lane A, after R05 · **PARTLY** · probe: `Applier(` 0 · `inner_refusal` 0 · `slot == "spawner"` 0 · `-> str` refusal defs 0 · `def for_hold(` 0 · keys: L (the command log) ·
files: `commands/`, `command_kinds.py`, `command_payloads.py`, `phases.py` · needs: a skip's searchpoint (waits on S3); a job's ending files its refusal's code.

- **A skip names no searchpoint** (r01b, 12-12): a `skip-searchpoint` asked for candidate A and taken after A's walk
  ended cuts the next candidate's walk. `SkipSearchpointPayload` names no candidate. Root: a skip names what it skips,
  and only that walk takes it (key L, one step). **Rides with:** held on S3. **Re-test:** a skip taken after its
  candidate's walk ended reads `voided`, and the next walk runs whole.
- **Host's refusal imports Accounts' and Control's words** (r01e lander, 12-13; re-measured at r14b's landing):
  `JobEnded.refusal` and `Job.refusal` (Host: `domain/records/box.py`, `domain/job.py`,
  `infrastructure/holders.py::unsaid_ending`) are typed by `domain/refusal.py`, which ten modules of Host, Money,
  Pipelines and Runs filed while it sat in Control (10 of `piece_edges`). r14b's landing placed it in Host; the two
  edges left are its own imports of Accounts' `account_words` and Control's `command_kinds`. Root: the box line
  files the refusal's code (`shared/errors.py::FiledCode`, Host), and its words and next act are read from the
  catalogue where it is served. The stop keeps the words that serve the cycle's readers;
  the refusal's code is the END line's alone (no stop line carries a job or command id, so the stop cannot own the
  code without a time join); this root removes the doubled words. **Rides with:** R01's next chain. **Re-test:**
  `git grep -l "promptpotter.domain.refusal" -- promptpotter/domain/job.py promptpotter/domain/records/box.py
  promptpotter/infrastructure/holders.py` prints nothing.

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

Lane A, its rest rides the link that moves `ring`'s bells beside their subject · **PARTLY** (mostly done) · probe:
`git grep -cE "hold_cycle|hold_pass" -- promptpotter` 0; 1 row stands · keys: none · files: `jobs/interlock.py`,
`jobs/registry.py`, `store/io.py::ring`.

- **A doorbell rings only the tmp namespace it shares** (s0b-wake, 12-09, symptom): `store/io.py::ring` puts its bells
  in the machine tempdir, so under `PrivateTmp=true` (`deploy-linux/hardening.sh`) another unit's waiter is not rung.
  A claimant that dies holding its claim wakes its waiter only at the next release or a pause. Suspected root: the bell
  lives beside the subject it rings for; a waiter also wakes when the holder's lock dies. **Re-test:** two units
  with `PrivateTmp` on one store wake each other; killing a claimant wakes its waiter.

## R02 · An inner run differs from a run in values, never in mechanism

Lane A · **DONE** (r02, 12-16: the storage total, an inner run's steps, the unseen inner tree's feed half; r02b,
12-16: an outer serves its inner calls' overshoot, an L4 fork runs and bills its inner campaigns in its own tree,
one step moving the borrowed ones, and one `_Hang.of` walk places a nested address, its leg
`potter/l4-forked-resumed` landed with it; judge h02b reads that leg's bill and the fork's tree, and, by its link 2
with r13f, 12-16, a rule reads an L4 fork's inner tree on both fork legs, `potter/l4-forked-in-walk` pausing the
outer inside a round; r02c, 12-17: `RunControl.cycle` holds the cycle a control is for, a scoring pass runs under
its holder's control, and `RunBoundary` is the one writer of `cycle` and `hold`) · probe: `git grep -cE
"sandbox_store|descend_store|slotless_opening|InnerRun|retarget_inner_spawn" -- promptpotter` 0; 0 rows stand ·
keys: L (moved by r02b).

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
  steps around it (`dispatcher.py::Handled.erases_filing`). Root: the workspace is an anchor that only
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
  `release_notice.py::held_release`, which only the server's periodic step fills (`maintenance/periodic.py::periodic_sweep`);
  `python -m promptpotter mcp` offers the `me` tool and runs no sweep, so its host reads unknown for the process's
  life. Root: the read owns its check where no periodic step runs, never a per-door call. **Re-test:** the stdio
  door's `me`, asked twice, reads PyPI's answer on the second.

## R13 · A fact is filed once, on the run that made it; state is its fold

Lane B, first · **PARTLY** (done: the walk fold, attempts, the answer→filer record, the filed pairing, the bank on every
pair and gene sources at proposal; r13c: an arm whose whole walk replayed serves the empty bill, and `run_walks`
has one exit, so no call outlives its phase; r13e: a walk ended ahead of its turn files its launch lines, and an
arm serves the empty bill only where every launch line of it was answered replayed; r13f, 12-16: a launch displaces
no round, so a cycle forked at run init from a pause inside a round serves that round's arms, judged by h02b's
`potter/l4-forked-in-walk`) · next: r13g · probe: `git grep -c "not
phase.cancels" -- promptpotter/application/scoring/turns.py` 0; 8 rows stand, sighted by r02b, r16, r13f, r19c and r16e2 (12-16) and r02c (12-17) · keys: none
moved · files: `domain/records/`, `domain/cycle_state.py`, `scoring/walk.py`, `scoring/turns.py`,
`bench/node_context.py`, `inner/spawn.py`.

- **A seat files its spawn line again** (r02b, 12-16): `inner/spawn.py::_open_seat` appends a `SpawnedRecord` on
  every seat, so one inner campaign's ledger holds several spawn lines; `cycle_state.py` keeps the last and r02b's
  step reads them by time. Root: the spawn is filed once, when the inner campaign is minted. **Re-test:** an inner
  campaign seated twice holds one `spawned` line.
- **A round no rollup covers is served as nothing spent** (r16, 12-16): `evidence/read.py::_spend_to_round` serves
  such a round 0.0, and sums `total_used_usd`, leaving out the rate-priced parts the cap counts. Root: a round's
  spend is its rollup or unknown, never a zero. **Re-test:** a round with no rollup serves its spend as unknown.
- **An active session pointer outlives a moved campaign** (r02b, 12-16): a workspace's
  `.workspace/active_session.json` names its campaign by its place in the account's tree, so once r02b's step moves
  a borrowed inner campaign, the tree it left reads no active session (`latest_launch`'s rule). Root: the active
  session is the fold of the workspace's launch lines, never a file naming a place. **Re-test:** `git grep -c
  "active_session.json" -- promptpotter` prints nothing.
- **The dashboard holds a second copy of the walk** (r13f, 12-16): `domain/dashboard_fold.py::DashboardFold` holds
  each live arm's scored cells in `_samples` (`WalkedSample`, one row a scored line, read by `build_candidate_rows`
  through `sample_row`) beside the narration's rows of the same lines (`domain/narration.py::Narration.take`), both
  displaced by `cycle_state.py::CycleState._enter`. Root: the narration holds the one walk and the dashboard reads
  its tape. Open, each decided in r13g's brief, never in-run: kept rows past a round's close (for the run's life, or
  dropped at the next entry); `Narration.outer` then a second holding; a line landing on a closed arm with no entry
  between; the tape's order (walk fill, not line order); a stale answer shown while its cell is measured again; a
  served row's bank slot, which a `GradedCell` does not carry. Chain r13g (`dashboard_fold.py`, `narration.py`,
  `dashboard_rows.py::served_rounds`), which also takes this root's three rows above. **Re-test:** `git grep -c
  "self._samples" -- promptpotter/domain/dashboard_fold.py` prints nothing, every leg unmoved but r13g's named moves.
- **The standing roster is first only because every record re-files it** (r19c, 12-16):
  `cycle_state.py::STANDING_ROSTER` keeps the first `resolved_run` roster, which holds only because
  `campaign_store.py::write_resolved_run` carries the standing roster into every later record. Root: the standing
  roster is the first-of fold over the launch lines, filed once. Chain r13g. **Re-test:** a relaunch's record holds
  its own roster alone, and every L4 relaunch still reads the mint's as standing.
- **A resume's drift reads the root hop's wiring, not its fork's** (r19c, 12-16): `initialization/mint.py::resolve_resume`
  (`:294`) takes the root hop's last `RunWiringRecord` for its drift detail, not the resumed fork's own chain. Root: a
  resume reads the wiring of the run it resumes. Chain r13g. **Re-test:** a fork resumed after its root relaunched
  names the drift against its own last launch.
- **`evidence` refuses a campaign whose every cell replayed** (r16e2, 12-16): `evidence <replaying outer>` answers
  "None of the subjects named has scored rows" (`evidence/read.py:377`), though each replayed cell's score is a row
  the archive filed under the dataset it measured. Root: a replayed cell is a scored row of the run that read it.
  Chain r13g. **Re-test:** `evidence` on `potter/l4-replayed`'s replaying campaign serves its cells.
- **A refused verify names none of the cells it bought** (r02c, 12-17): `held_out.py::verify_on_saturation`
  files a refused `VerifyPass` with `cells=[]` wherever the verify's walk stopped after buying cells
  (`scoring_scope.py::diagnostic_pass`'s `DiagnosticError` on every non-pause stop; since r02c a skip pressed during
  the saturation verify too), and `domain/cycle_state.py::_verify_then` reads it as "A refused pass sent nothing".
  The cells stay banked and billed while the record says the pass measured nothing. Root: the refused-pass record
  names what its pass bought, whatever stopped it; banking the cells on one stop's path alone would be a patch.
  Chain r13g. **Re-test:** `git grep -n "cells=\[\]" -- promptpotter/application/bench/held_out.py` prints nothing,
  and a verify stopped after its first cell files a pass whose `cells` names that cell.

## R14 · A fault is a filed fact some surface reports; no error ends in a log or a note

Lane B, beside R13 where files allow · **DONE** (its rows went with r13 and r04; found by h16d and r19c, 12-16;
r14b, 12-17: a standing roster that no longer resolves is a refusal its launch files and its readout says; r14c,
12-17: a frontier states its absence, `UnreadAbility`, on every surface θ reaches) · probe: `git grep -c
"standing_refusal" -- promptpotter/application/views/readout.py` is 2; `git grep -c "NO_CARRIED_CELL" --
promptpotter/domain/ruler.py` is 4; `git grep -c "def caveat" -- promptpotter/application/bench/difficulty.py` is
nothing; 0 rows stand · keys: L · files: `application/session.py`, `domain/records/run_wiring.py`,
`infrastructure/store/campaign_store.py`, `application/views/readout.py`, `domain/ruler.py`,
`application/bench/difficulty.py`.

## R15 · A stop is declared at one door and owns its cut

Lane B, after R13 · **PARTLY** (r15a) · probe: none yet; 3 rows stand · keys: L; B unv. (a stop is a traced decision) ·
files: `scoring/turns.py`, `run_stop.py`, `bench/held_out.py`, `phases.py` · decided 12-11: a budget raised
mid-round binds at once, read live ([`roadmap.md`](roadmap.md) § Forks left to the operator).

- **A spend halt after a round's arms are measured closes no election** (EP 08, 12-02): a levi run halted on its
  cap after all of round 2's arms were measured; no SELECTED or HELD line was filed, and the stop's hard samples
  named only round 1's cells, so round 2's spend appears nowhere in the stop. x19-endings swept levi over 17 caps
  and gepa over 14 on the offline world: every cut inside a pass left a walk short, and a cut just past the last
  arm's last cell already closes the round at base (`loop.py`'s boundary reads `budget_stop`). So its fix
  (`turns.py::run_walks` keeping a cut once every walk is decided) is held, unproven; since r15b a PANEL pass keeps
  its cut, so a cut with every walk decided closes its round for a strict elector too (the held fix's effect, by the
  pass kind). Owner [U]. h15b (12-13) tried a
  leg landing the cap there and found no moment for it offline: a round's last panel arm files `measured` after its
  final answer, and the next answer is round 3's, so the world's `before_answer` never sees round 2's arms all
  decided before its election. **Re-test:** a real capped levi or gepa run's `rounds/round_NNNN.json` against its
  `round_entered` records.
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

## R16 · One book; a hold is what the node's declared caps can spend; a door reads money once

Lane B, after R15 (`scoring/turns.py` makes the three serial) · **PARTLY** (limits are holds, `2449b2be2`; r16b's D1,
D2 with r16b2, 12-16; D3's key half, r16e link A, 12-16: the landing key hashes the report an L4 outer cell is held
to; the first leg filing a `SendWaiting`, h16e, 12-16; r16e2, 12-16: a stop files what it read, a part at no price
is counted as a part and reads `≥`, an L4 outer row carries its inner run's bill; r16c, 12-17: an unknown price is
never read as a smaller one) · next: r16g, r16f · probe: none yet; 19 rows stand · keys: B unv. (a smaller hold moves which cells a capped leg sends) · files: `spend_book.py`,
`scoring/turns.py::affordable`, `backend.py`, `wallet_store.py`.

- **A failed Harbor episode bills its last attempt alone** (r16b, 12-16): `connectors/harbor.py`'s `failure()` raise
  carries the failing attempt's `spent`, so the spend of `_run_episode`'s earlier attempts never reaches the error.
  Root: an episode's spend is folded over every attempt before any raise. **Re-test:** a Harbor cell failing on its
  second attempt reports both attempts' tokens on its error.
- **A hold's id spells its ledger's place** (r02b, 12-16): a hold's id in the account book embeds the ledger it holds
  on, so moving a campaign rewrites its holds' ids, as r02b's step does (`steps.py::_place_spellings`). Root: a hold's
  id is its own; its ledger is a field of the hold. **Re-test:** a campaign moved by a step leaves every `hold_id` in
  the book as it was.

**R16α · a money sum is never rounded: DONE** (r16, 12-16: one `spend.py::usd_sum`, rounded only where shown; the
payer reads the account only past `holds_own_sends`; an unknown part makes a USD sum unknown). Its one row left:

- **A round recounts the spend book per send**: below, under its **Waits**.

**R16β · a hold is what the node's declared caps can spend**: D1 and D2 landed by r16b with r16b2 (12-16: a send
held out only by others' holds waits for its book's next write, a node's send and a cell's resend at its door
(`room`), a cell's first send with its scoring phase, which is handed it back unsent and sends its rows in its own
order, one poll `spend_book.py::until_moved`; the planner reads every level the door refuses on; a Harbor node's
`context_limit` holds its episode), judged by h16c's `potter/capped-room` legs; the replayed outer cell (D3)
landed by r16e2 (12-16) on r16e link A's key half, judged by `scn/r16e`; D5 and D6 landed by r16c (12-17: an
unread replay meters at its bound or is refused `no_rate`; a banked reply and a cell row count their sends that
closed unread), judged by h16d's `potter/arms-unread` and `capo/dropped-replayed`. Decisions in [`roadmap.md`](roadmap.md) § Forks
left to the operator. Standing by design: rule 4 waits only on the book's own level, so a nested send asking past
its job's hold is refused on sibling runs' holds with settled room left at its spawner's level (a wait there could
wait on a sibling that waits on it), as is a send asking past its own cell's reservation.

- **An agent episode's hold is about 2,500× its bill** (#100 real run, 12-10; its mechanism landed by r16b link 3,
  12-16): a Harbor node declares `context_limit` and the episode is held at it (offline card, 4 turns of 4096:
  $0.2367 → $0.0526 a cell at 16000). What stands is the paid re-test, which needs #100's definition, not built
  (the operator, 12-16: land without it). Size `context_limit` so `#cells × 16 × (0.0016896 + L×1e-7) ≤ 0.50`.
  **Re-test:** #100's definition at `--max-usd 0.50` sends its origin cells.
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
- **A judge's send parks its cell in `running`** (r16b2's report, 12-16): `scoring/sample_measurement.py::measure_sample`
  sends its judges inside the cell's task after the cell's hold closed, so a judge send held out waits at its door
  while `_ScoringPhase.out()` counts its cell and `affordable()` falls for the turn's next row. Root: a judge's send
  is ordered by its phase, as its cell is. **Re-test:** a judged dataset's capped leg (`potter/capped-graded`, h16e)
  scores the cells its uncapped twin scores up to the cap.
- **A wait closes on a sibling's answer, never knowingly its own** (h16e, 12-16; h16e's `potter/capped-graded` is
  the first leg filing a `SendWaiting`, 3 waits of `simpleqa:grade` judges on `backend_cell` holds):
  `domain/cycle_state.py::CycleState.feed` closes the oldest `SendWaiting` of a kind at the next answered part of
  that kind, and `spend_book.py::file_wait` mints a `send_id` no hold carries; on that leg all three close on
  another waiter's answer. Root: the wait names the hold its send then takes and closes on it (`room` → its two
  callers → `admitted` → `SpendBook.hold`), the field renamed for what it holds (L, one step). Chain r16f, which
  owns the `SendWaiting` record whole with its reader (r16f's reader: `p_unread_fields` 1, `waits_on`).
  **Re-test:** `a_waiting_send_names_holds_that_were_open` gains "each wait a hold closes is closed by the hold it
  names", green on `potter/capped-graded`, and a surface reads `waits_on`.
- **`_ScoringPhase.wait`'s stall branch is entered by no leg** (h16e, 12-16; six legs instrumented, L4, forks,
  crossover and resumed not): `application/scoring/turns.py:599-618` needs a hold under the run's job that is no
  call of the phase while the phase has none out, which by reading nothing opens. Root: delete the branch and
  `_ScoringPhase.waited`, unless r16f's first step, counting its entries over the whole offline run, finds one: then
  that sender is the leg to add. Chain r16f. **Re-test:** `git grep -c "self.waited" --
  promptpotter/application/scoring/turns.py` prints nothing, every leg UNMOVED.
- **A served USD sum depends on how its parts were grouped** (r13f, 12-16): a fork's served `spend_metered` sums read
  `0.0035999999999999995` on one home and `0.0036` on a cold copy of the same ledger, as
  `spend_rollup.py::SpendBucket.absorb` and `SpendRollup.absorb` sum sums and `SpendRollup` re-sums its buckets,
  where `domain/spend.py::usd_sum` is exact only over one call's parts. Root: a served sum is `usd_sum` over its
  parts, never a sum of sums. Chain r16f (`spend_rollup.py`, `served_dashboard.py`), after r16e2. **Re-test:** one
  ledger read cold and read over checkpoints another read wrote serves equal `spend_metered` digits.
- **An account's `≥` keys on tokens: a bill at no price that counts no token marks nothing** (r16e2, 12-16):
  `money_fold.py::bill_paid` files a no-price bill as `UserSpend(0.0, tokens, tokens)`, so its mark is its token
  count; its readers are `money_text.py` (the spend line), `money_admit.py:211,277` and `account_activity.py`, which
  folds bills itself (`unpriced[i] += bill.tokens`, a second spelling of `bill_paid`'s test); a `refund` line's
  `records/money.py::BankedSpend` is read back by `money_fold.py::_refund` into `UserSpend.plus` / `less`. The
  question: `money_admit.py:277` lends a coupon at most `grace_usd` wherever the same mark is set, and
  `preflight.py::check_cap_funds_round` refuses a mint on `held.usd`, a floor wherever a round it read is
  one: what does an admission do with a lower bound? Recommended: the wording reads the count (a part, or not
  counted, reads `≥`); the admission keeps reading what bounds money (`Money.unpriced`, `UserSpend.unreported_usd`
  inside `at_most_usd`), so a zero-token bill and a not-counted refund move no lending; measure first on a real book
  how many accounts hold either. Chain r16g, before r16f (which holds `records/money.py`). `capped-unmeasured` reads
  `Spend $0.0947 (up to $0.675 more unreported)` on its tree row against `billed ≥$0.0947` on its run. **Re-test:**
  an account whose only no-price bill counts no token reads `≥` on its spend line and is lent what it was lent before.
- **A cost per lift's absence names tokens where it means parts** (r16e2, 12-16):
  `domain/bench.py::CostAbsence.UNPRICED_TOKENS` is a banked value (`unpriced_tokens`) its words now read as "search
  parts unpriced"; the value stands because a result filed it. Root: the value names parts (L, one step over banked
  results). Chain r16g. **Re-test:** `git grep -c "UNPRICED_TOKENS" -- promptpotter` prints nothing.
- **Four rollup fields are served and read nowhere** (r16e2, 12-16; the fourth from r24f-2, 12-17):
  `SpendRollup.total_tokens_used` (its one reader, `InnerCellFacts.tokens`, went with r16e2 link 3),
  `incurred_unpriced_tokens` (its browser reader, `HeadToHeadVerdict.tsx`, went with link 2),
  `incurred_unpriced_parts` (served with no webapp reader) and `total_incurred_usd` (its readers sit in its own file,
  which the counter ignores). All four ride `HeadToHeadRow.spend`, the raw `SpendRollup` served beside
  `spend_metered`: two wire models for one subject, whose one browser reader is `HeadToHeadVerdict.tsx::Tokens`.
  Root: `HeadToHeadRow.spend` leaves the wire and `Tokens` reads `spend_metered`; a served field has a reader, or it
  leaves the wire (moves `SERVED_CONTRACT` and the export and charges kinds: L, one step). Chain r16f. **Re-test:**
  `p_served` 7 → 3.
- **A bucket's token parts read 0 where none was reported** (r16e2, 12-16): `SpendBucket`'s token parts are `int`,
  default 0, so a fresh L4 row's reasoning and cache 0 cannot be told from unreported. Root: an unreported part is
  `None`, never a 0. Chain r16f (`spend_rollup.py`). **Re-test:** a bucket with no reasoning part reported serves
  `null` there.
- **An unknown amount has no home in `Budget`** (r16c, 12-17): `Budget.plus` raises on `usd=None`; an unpriced bill
  whose hold holds no USD counts none, and the bench reserve folds unknown as `0.0`; a replay's bound is served inside
  `billed`; unread lines with no USD bound meter none while their ledger's count is unknown. Root: a meter amount can
  be unknown. Chain r16f. **Re-test:** a dollar cap armed after such a line reads its ledger's count unknown.
- **A cell row a raise filed carries no count of its unread sends** (r16c, 12-17): a charged error after a dropped
  request files a cell row with no `unread_sends`, so its replay is refused like an older row's. Root: a raised send
  carries what its cell's sends closed. Chain r16f. **Re-test:** a charged error after a dropped request files
  `unread_sends: 1`.
- **An unread reply's replay drops a priced rung's price and bounds an unread rung below its own** (r16c, 12-17): a
  banked reply keeps one unread count for the whole ladder, so a replay prices no rung its sends priced and bounds
  each unread one by the node's figure, not its own request. Root: a banked reply keeps each send's read price beside
  its unread count, and a rung is bounded by its own request. Chain r16f. **Re-test:** a replay of a two-rung reply
  whose first rung closed priced serves that rung's price and the second's own bound.
- **A campaign's delete leaves its hold on the book, at both doors** (r16c, 12-17): `delete_campaign` and
  `steps.py::_wipe_campaigns` remove a campaign and leave its ceiling's `hold` lines standing, restated by every
  `reshare`. Root: a delete releases its hold in the same write. Chain r16f. **Re-test:** after a delete, the book
  holds no hold line naming the campaign.
- **A web search bills and replays no part** (r16c, 12-17): `scoring/sample_measurement.py:236-242` bills a web
  search as `Billed`, but a replay of its cell meters no part for it, so a replay under a dollar cap counts the
  search free. Root: every billed part of a cell is a part its replay meters. Chain r16f. **Re-test:** a replayed
  cell that searched the web meters the search at its price.
- **A send that closed unread has two more spellings** (r16c, 12-17): `infrastructure/llm/telemetry.py:82-94`
  prices a said cost below zero or not finite `unread` with `left_unreported` False and `unread_sends` 0 (the host at
  `scripts/offline_world.py:998`), and `connectors/harbor.py::_step_tokens` rate-prices an agent send that closed
  unread, never counting it in `unreported_attempts`, beside the one reading `PipelineData.step_closed_unread`. Root:
  one reading of an unread close; a cost no provider bills is unreported. Chain r16f. **Re-test:** a host saying a
  negative cost files the step unreported, and a Harbor send that closed unread counts in `unread_sends`.
- **A cell's replay bound is read beside its row def** (r16c, 12-17): `scoring/sample_measurement.py:208` reads
  `pipeline.unread_sends` beside the row def, since a domain def cannot reach `telemetry.py::replay_bound`. Root: the
  bound is a domain reading the row def owns. Chain r16f. **Re-test:** the row def states its replay's bound, and
  `sample_measurement.py` names no `unread_sends`.

## R17 · A served code is a type; a filed code outlives its row

Lane B · **DONE** (r17) · probe: bare `PotterError(` 0, a refusal class outside the status classes 0; no row
stands · keys: L moved once (a kept refusal is its refusal alone).

## R18 · Every file is one `KINDS` row with a decided fate; a step is pure and repeatable; a landing and a deploy wait on nothing they do not read

Lane B, last · **PARTLY** (r18d; r16c, 12-17: a folded kind hashes the line it stores, `FoldedLines.model`) · next:
r18e · probe: fates decided, `git grep -cE '^    "(charges|grant|dataset definition|dataset
framing|dataset origin)": \{' -- docs/specs/data-root.generated.json` 5; 4 rows stand · keys: L moved once (r18d's
empty step) · files: `data_root.py`, `maintenance/`, `deploy-linux/`. Unrun until the operator's first deploy of the
release layout: `update.sh`'s `flock -w` riding out a probe's shared lock, `land-data` under the held lock on Linux,
and the release's SELinux `bin_t` label under `Enforcing`.

- **A step never reads the cold archive** (r16b's report, 12-16): no step translates `ArchiveFile.COLD`, so an
  archive row a step reshapes keeps its old shape in the cold tier until something reads it there. Root: the cold
  tier is a `KINDS` row a step reaches like the warm one. **Re-test:** a step home holding a cold archive file walks
  its rows to the shape the warm ones reach.
- **An old step reads its lines through today's models** (r19c, 12-16): `maintenance/steps.py:1899` (r05's
  `_start_as_asked`) validates `LaidSpan`, and until r19c a whole `ResolvedRunRecord`, through the live models, so a
  later reshape of either record refuses old homes at that step (r19c hit it on home `437e5045`). Root: a step is
  pure, spelling the shape it reads, never a live model's. Chain r18e. **Re-test:** `git grep -c "model_validate" --`
  over each step's body prints nothing for records a later key reshaped, and every step home lands.
- **A factory default moves no landing key** (r19c, 12-16): `scripts/build_specs.py::landing_key_table` hashes
  pydantic's JSON schema, which omits a `default_factory`'s value; r19c fixed the `panels` part alone, so a factory
  default moving in the members, reports or kinds parts moves no key and owes no step. Root: one schema generator for
  every hashed part. Chain r18e. **Re-test:** a factory default moved on a member model moves the landing key.
- **`land-data` refuses a committed step home the test lands** (r10e, 12-17): the CLI refuses home `88d7a519` as "a
  survivor does not load" at r10e's base and tip alike, while `tests/edges/test_step_homes.py` walks it by its own
  route and passes. Root: one route lands a home, the plan `land-data` runs, so a home the CLI refuses is red in the
  test. Chain r18e (`maintenance/landing.py`, the test). **Re-test:** `land-data` on a copy of every committed step
  home lands.

## R23 · One `Resolution` reads a run: its scorer's proof, its route roster, its served graph, its laid leaves

Lane C, first · **PARTLY** · probe: the check's probe, run directly in an empty home, prints 9 `short` lines (all
`termnorm`); 3 rows stand · next: r23f · keys: none (moved none) · files: `connectors/protocol.py::serves_pipeline`,
`pipeline_resolve.py::served_pipeline`, `scripts/gatehouse/definitions_open.py`.

- **A shipped definition whose graph is not its own opens only to its config** (#100 desk proof, 12-09; its L4 half
  closed by r23e): the gate's `definitions-open` opens a `serves_pipeline` connector's definition to its config
  alone (9, all `termnorm`): its graph is its backend's, read live from `GET /pipeline`, unknown offline, never a
  stand-in or a recording kept here. Root: a serving connector ships the schema it serves; the schema lives in the
  backend's repo, so this tree cannot close it alone. **Re-test:** the check's probe
  (`definitions_open.py::_PROBE`, run directly in an empty home: `gate.py --only` answers from the leg store and
  prints nothing) prints no `short` line.
- **A resume binds today's two-valued reading beside the draw's** (r22 lander, 12-13): `wiring.py::bind_resolution`
  reads `two_valued_observations` from the connector live at each launch, while the bench, since r22, reads it under
  the draw's (`partition.py`). After a panel change the run's cells and its bench grade under two readings. Root: a
  resume binds the reading its draw filed, so one `Resolution` holds one. **Rides with:** chain r23f.
  **Re-test:** `git grep -n "two_valued_observations=session" -- promptpotter/application/initialization/wiring.py`
  prints nothing.
- **The loop's saturation verify opens its own cycle a second time** (r02c, 12-17):
  `held_out.py::verify_on_saturation` → `verify_candidate` → `scoring_scope.py::open_diagnostic` →
  `wiring.py::bind_cycle_session` and `bind_resolution` open a second backend session and bind a second `Resolution`
  of the run's own cycle inside the run, where `held_out.py::measure_noise_floor` scores on the run's session. Root:
  one `Resolution` reads a run, and the loop's passes score on it. Chain r23f, with **A resume binds today's
  two-valued reading beside the draw's**. **Re-test:** the controlled entry's `controlled` leg's ran lines
  (`offline_run.py::ran_lines`) count no line inside `scoring_scope.py::open_diagnostic` (9 at `2edb72be8`).

## R21 · One typed node document, parsed layer by layer; knobs are a view on it

Lane C, after R23 · **PARTLY** (the read half, `10ea7c5f6`; the typed node document, r21) · probe:
`git grep -c "dict\[str, Any\]" -- promptpotter` 540 / 125 files, the nested bags at 77 · keys: L + P · files:
`inner/spawn.py`, `optimizer_manifest.py`, `initialization/mint.py` · r21b (12-17): an arm is its own layer
(`outer_arm`), the selection refuses it as the optimizer's, an operator's refusal at a seat stops the outer and
its job's END line files it · next: r21c, 3 rows.

- **A seat's arm is resolved outside its door** (r21b, 12-17): `inner/spawn.py::_resolve_inner_cell` selects the
  unarmed inner and resolves the arm (`inner_campaign_id` → `resolved_overrides`) in the outer task, read by the
  read doors `cell_hop` and `_seated` too, so a raising `resolved_levers` goes unbanked there. Root: the seat's
  door resolves its arm once, and the read doors read what it filed. Chain r21c. **Re-test:** a `resolved_levers`
  that raises on a read door is a filed fault naming the seat.
- **An operator's arm is typed the optimizer's at the seat** (r21b, 12-17): the door marks the author
  (`runner/round.py::author_arm`, `variation_mode = "operator"` on the child's lineage), but the seat holds the measured
  arm by id alone (`run_scope().measured: MeasuredPass(individual_id, role)`, built at `scoring/walk.py::open_walk`
  from `WalkOpening.measured: str` at four openers: `runner/measure.py`, `bench/line.py`, `bench/node_context.py`,
  `scoring/turns.py`), so `arm_edit` selects with the optimizer as author. Root: the measured pass carries its
  arm's author from its door, never a join back off the ledger by id. Chain r21c, WAITS-ON r16c landed (it owns
  `walk.py` and `turns.py`). **Re-test:** an operator-authored arm a seat refuses is typed `OperatorInputError`.
- **L2's `temperature` steer is bounded by nothing its model declares** (h21b's report, 12-17):
  `potter/dispatch/schemas.py::L1Overrides.temperature` checks `ge=0` alone, `bounded_steer` caps `n_variants` alone
  and `NodeCall.temperature` states no range, so `steered_selection` admits `1e300` and a provider's refusal is the
  only check. Root: a steer onto a call key is judged against the range the steered node's model declares (the
  catalogue's fact for that model and key), where the selection already judges it; a model declaring none leaves
  the bound unknown, never a guessed cap. Chain r21c, WAITS-ON r21b landed. **Re-test:** `steered_selection` with
  `temperature: 1e300` on a model whose catalogue row states a range is refused, named.

## R10 · An optimizer is a manifest of library members; a plugin completes every registry

Lane C, after R21 · **PARTLY** (the `rewrite` kind and workspace folders landed; r10, 12-16: every member runs
under its row's name, a race is three entries of one `Race`; r10b, 12-16: a node's reply schema is its member's, a
member row states no `type`, a connector states its recipe's keys; r10d, 12-16: a layout is its member class's
`layout_spec`, so a renamed row renders and is steered by its own layout, judged by h10c's `potter/renamed-rows`;
r10c, 12-16: a reply's kind is filed with its line and its member registers the shape, with what each call was
offered; r10e, 12-17: a lever states its wire schema where its member declares it, the outer is offered it off the
target node, and every proposal is judged by the seat's own selection before a cell, judged by h10d's
`potter/l4-renamed-rows`) · next: r10f · probe:
`git grep -cE "optimizer_contract\.Proposer\)" -- promptpotter` 7 / 4 files (`Proposer` subclasses) · keys: L + T +
P + B (every shipped manifest is rewritten; potter's own node names move) · files: `optimizer_manifest.py`,
`optimizers/*`, `assets/optimizers/*/pipeline.yaml`, `landing.py::complete_registries`.

- **An arm does not file the reply variant it was built from** (r10c, 12-16): an arm's position is `held + idx`
  (`optimizer_contract.py::Proposals.arms`), a proposal held twice is one arm (`runner/round.py::_one_arm_each`), and
  no line joins a proposer's variant to its arm, so "which variant made this arm" is a state the run enters and
  cannot report. Root: a proposal carries, and its arm files, the call and the index of the reply item it was built
  from. Chain r10f (`domain/arms.py::Proposal`, `optimizer_contract.py::Proposals.arms`,
  potter's `l1.py::l1_generate`, `domain/dashboard_rows.py::ServedArm`, `L1Variants.tsx`; L, one step).
  **Re-test:** an `arm` line of a potter round holds its source call and index, and `L1Variants.tsx` shows a
  variant's arm by it.
- **A node calling once per candidate keeps its last call alone in a round's audit** (r10c, 12-16):
  `domain/cycle_state.py:615` keys `_calls[rnd][record.node]`, so the base CAPO leg's 112 `capo_mutate` lines serve
  as one block per round. Root: a round's audit keys a call by its `call_id`, never its row alone. Chain r10f (the
  same join: a call to what it made; adds `domain/cycle_state.py`). **Re-test:** a CAPO round's served `audits`
  hold one block per `llm_call` line.
- **A reply its kind refuses stays banked and replays its refusal** (r10c, 12-16): `reuse_cache.py:110` keeps a
  reply before its reader accepts it, so only deleting `<reuse>/<key>.json` or changing the request clears it.
  Root: the cache banks a reply once its kind has read it. Chain r10f (adds `reuse_cache.py`). **Re-test:** a reply
  its kind refuses leaves no `<reuse>/<key>.json`.
- **A rename naming one wire name for two fields repeats its refusal once per field** (r10e, 12-17):
  `optimizers/potter/members.py::L1Generate.lever_refusals` words a refusal per breach, so one lever naming `why` for two fields files
  two refusals of one fault. Root: a refusal is worded once per lever it convicts. Chain r10f (potter's `members.py`
  is in its set). **Re-test:** an `output_schema_field_names` edit naming one wire name for two fields files one
  refusal.

## R19 · An identity names what was measured or decided, never bytes, mtimes, a control or a monitor

Lane C · **DONE** (r19 12-13; a lever and a prompt hash read resolved values, by r19b, 12-16; r19c, 12-16: a
treatment hashes each row's resolved values once, a roster is filed whole and compared as its seats resolve, and a
launch files what it ran, so a drift is said once, where it moved) · probe: `git grep -cE
"random\.Random\(seed\)\.shuffle|st_mtime_ns|module_source_digest" --
promptpotter/domain/dataset_source.py promptpotter/application/datasets/loaders.py promptpotter/shared/hashing.py` 0;
0 rows stand · keys: T (every stratified bank re-cut; every cut identity moved once; every optimizer's treatment
moved once more by r19c), L (r19c's two steps) · each stratum is drawn under the
seed and its key; a cut's identity and a panel's stamp digest the defs the recipe's code reaches, within its own
package. Closed at base: `origin_panel_cells` keys only the panel's addresses (`mint.py:97`). Refuted: the trec
origin's C0 did not replay because each seat's `source_pin.instrument` moved (the two cycles' banks `d5a16f9c…` and
`bddf487e…` differ in that one field on all 13 seats), and the seat pins `arm_gate: off` (`inner/tasks.py:148`).

## R22 · A bench read is one type; the origin panel is a monitor that prices and keys nothing

Lane C, after R19 · **DONE** · probe: `git grep -cE "session\.bound_resolution, launch=|COLUMN_GRADE" -- promptpotter` is 0;
0 rows stand · keys: L (`bench_scored`), moved once; the standing holds the pick's ladder level (`RunStanding.lift`)
and serves the origin panel's pair as a monitor that prices nothing.


## R27 · Potter's wire is declared: every list bounded, every dataset- or reply-derived string fenced, one vocabulary in code and prompt

Lane C, after R22 · **DONE** · probes: the import of `dispatch/schemas.py` and `l1_wire_schema.py` (`gate.py --only schema-builds`; 0 unbounded lists sent), `tests/rules/test_fence.py::test_a_row_holding_the_fence_tags_stays_inside_its_one_fence`
(0 bare), `tests/rules/test_potter_schemas.py::test_a_reply_whose_prose_holds_a_role_or_fence_tag_fails_its_parse_as_injected_markup`,
`git grep -c "slot" -- promptpotter/assets/optimizers/potter/pipeline.yaml` is 0 (capo's two `member_data.slots` are R10's); 0 rows stand · keys: P, moved once per
link 1 to 4, each paid proof the lander's (a bound ends a loop only where the host's decoder enforces the schema) ·
files: `potter/dispatch/`, `potter/l1.py`, `potter/validators.py`, `assets/optimizers/potter/pipeline.yaml`,
`bench/cycle.py`. The heading stands while [`roadmap.md`](roadmap.md) cites it.

## R28 · A matcher declares its contract and refuses a gold outside it

Lane C, beside R27 · **DONE** · probe: `tests/rules/test_scoring_formula.py::test_every_gold_a_matcher_grades_is_one_it_can_tell_apart`,
0 matchers failing; 0 rows stand · keys: a matcher's verdicts move only with its `Matcher.revision`, which is in the
grader's id and the L4 cell key (T, moved once for `em_match`, `gsm8k_match`, `aime_match`) · files:
`scoring/formula/matchers.py`. The heading stands while `roadmap.md` and `induced-judge.md` cite it.

## R29 · The offline world owns its clock and order and has a door for every fact; no test seats a record by hand

Lane D, first (every other chain pays its price per link) · **PARTLY** (`32ca7e080`, `16fc042db`, `b3dc65bf3`,
r29, r29b) · next: r29c · probe: none yet; 5 rows stand · keys: B (`WORLD` bumps once per landing that needs it) · files:
`scripts/offline_world.py`, `offline_run.py`, `tests/world.py`, `tests/edges/`. Its readings:
[`gate-readings.md`](../operations/gate-readings.md).

- **A fact the world has no door for is hand-seated** (tw-x, tw-j2, w11-tests2, b8-doors-2; merged by critique 6,
  11-30; its closed half went at r29c; six sites went with their facts in the suite cut, 12-12). Root: the world
  cuts and commands at a named cell, parks an L4 outer, and builds the legs an admitted fact needs. The site left,
  with the door it waits on:
  - `tests/edges/test_campaign_ceiling.py::test_a_mid_run_ceiling_reaches_the_running_book_and_the_loop`: a
    `StandingBudgetRecord` by hand (set-limits clamps to the account allowance). Door: a limits command at a named
    cell (`domain/records/` and `application/commands/` are another root's chain).
  - **A cut at one named cell:** `World.campaign(cell_usd=, budget=)` cuts somewhere in a round, never at its nth
    cell; the election is `panel_gate_on`'s table. Door: `FakeBackend.before_answer` run as `World.campaign`'s act.
  - **An L4 outer:** an inner run that rebases while its provider refuses credit; an L4 leg mixing potter and capo;
    an L4 origin past 16k chars. Door: the parked outer above.
  - **The legs nobody wrote**, each a `run_one` knob on a standing leg first: a dataset with two prompt nodes; a
    parent on fewer rows than its frontier; the `replicated` leg with a row gone and a replicate that stops or
    raises; the `every-adoption` leg with a moved member and its set-aside; an `arm_gate=author` leg; a GEPA
    round proposing two arms; a world LLM naming `stand_on`. And, verbatim: the authored-arms hold (it reads the live `Cycle`'s `PotterView`, `replay_priors` and
    `L3Memory`); a Compare leg
    paused mid-walk and resumed (`search_incurred`; mutating `claim_price` leaves every leg green); a pause while a
    prior's catch-up is out past the sure rows (deleted at `af224d3bd`).

  A pause during a scoring pass's bench pass and a refusal after it are legs already (`potter/bench-paused`,
  `potter/bench-refused`). **Re-test:**
  `git grep -cE 'append\([^)]*RunPhaseRecord\(state=Running\(\)\)|append\([^)]*StandingBudgetRecord\(|setattr\(loop, "execute_round"' -- tests/edges`
  is empty (8 lines in 7 files at r29c; 1 in 1 after the suite cut).
- **An L4 outer cell cut in flight names nothing it bought, and no L4 leg presses past one** (tw-j link 1;
  7730e2dab; moved from R13 by r13c, the existing row at its root, not a new defect). A cut cell files no answer, so
  `UntakenBoughtRecord` has none to name; what stands of it is its launch line, a `sample_started` with no
  `sample_scored` (a discard on the ledger and the dashboard; a walk ended before its first seat files the launches it
  held as it ends, `walk.py::Walk.end`, since r13e), and its nested sends, each on its inner ledger with a
  `RootFiling` naming the outer round and arm, so on that arm's bill.
  `run_walks` now awaits the cut cell's inner run before the phase returns (r13c link 2). Open: one `Leg` row in
  `scripts/offline_run.py` (the `l4` family) pressed past one outer cell, and one `tests/journeys/` fact. r13c's
  scratch press of `run_l4` at `PRESS` cut no outer cell (every walk took its four), so the leg also needs a round
  whose race cuts. **Rides with:** wave 6 (L4). **Re-test:** on an L4 leg pressed past one outer cell, discards on
  the ledger and the dashboard are equal and at least 1, each cut cell has its launch line, the cut
  arm's served bill is the sum of its nested sends, and no line is filed after its round's close.
- **An admitted loss no leg reaches yet is held by an edge fact until its knob lands** (the suite cut, 12-12).
  Each knob is a holdout change: briefed apart, landed before code. Each landing deletes the fact it names.
  - **CAPO under an L4 outer with an edit:** an `l4/` knob. Fact: `tests/edges/test_inner_tasks.py`'s mixed-panel edit fact.

  **Re-test:** each knob landed and its fact deleted.
- **Two step facts rebuild older run data from today's run** (h10b, 12-16):
  `tests/edges/test_landing_steps.py::_as_v091_wrote_it` and `_as_window_c_found_it` rework today's ledgers into
  the shape an older key wrote, so the "older" input is fiction and a reshape of today's run moves what the step is
  judged on. Root: an as-written input is a literal or a step home at the key that wrote it (as h10b link 1 did for
  manifests). **Rides with:** R29's next chain. **Re-test:**
  `git grep -cE "_as_v091_wrote_it|_as_window_c_found_it" -- tests/edges` is 0.
- **Where `potter/l4-forked-in-walk` pauses is timing** (r10c, 12-16): `scripts/offline_run.py::pausing_inside_l4_round`
  polls with `asyncio.sleep(0)` while inner runs progress, so two runs of one tree filed 128 and 130 requests and an
  inner run reached a round 2; the leg's trace can move on any landing (seen again by r02c, 12-17: MOVED once and
  UNMOVED twice on one tree, as inner runs write through `asyncio.to_thread` while the watcher polls; and by r14b,
  12-17: one build filed a round-1 critique/generate pair of the inner fork fewer, the rebuild matched; and by r21b,
  12-17: under a loaded pool the paused inner reached 2 rounds against 3, isolated runs stable). Root: the
  pause lands at a point the world orders (an inner run's scored cell as an event the world hands the watcher), never
  at a poll. Chain r29c (judge lane: `offline_run.py::pausing_inside_l4_round`). **Re-test:** five runs of the leg on
  one tree file one request count.

## R30 · The gate and the suite cost only what they guard: a check keys on the blobs it reads, and a test exists only where the charter admits one

Lane D, first, beside R29 · **PARTLY** (the gate's half `DONE` at r30c; the suite cut to its charter 12-12,
`test_lines` 53,528 → 17,742 and `test_facts` 1,719 → 224, the browser walk deleted; the suite's wall read as work
and the judge given seven edge facts' losses by r30f, 12-13; every leg files its derived values and a moved file
names its first moved entry, `--derived` gone, by r30g, 12-16, its desk check clean twice on one tree, the second
cold; the canon labels a cycle id whole, by r30h and r30i, 12-16; a base build runs its own tree's engine in every
process, the readout prints the whole id, equals-main reads every trace and names a leg one side holds, `--changed`
selects the plugin check, by r30i, 12-16; a leg's bill against its world is a rule, by h02b link 1, 12-16) · next:
r30j · probe: `complexity_ledger.py` rows `test_lines` and `test_facts`; 7 rows stand · keys: none · files: `tests/`,
`webapp/**/__tests__/`, `scripts/gatehouse/`, `complexity_ledger.py`. Its readings (pytest's wall, the children's
cold import, vitest's start, r30f's tier walls): [`gate-readings.md`](../operations/gate-readings.md).

- **The judge holds no served cap's unreported or set-aside part** (r30f, 12-13): `served_cap_is_its_books_count`
  holds a served cap's `billed` and `used` over `potter/capped/` and `unpriced/`, but no leg serves an `unreported`
  or `set_aside` part (printed 0), so the edge fact
  `tests/edges/test_admission_holds.py::test_the_served_spend_cap_reads_the_count_its_books_stop_reads` stands.
  Root: a leg whose world reports no usage for a call, so the judge reads that part. **Rides with:** R29's next chain
  (the world's doors). **Re-test:** the fact deleted, the invariant red on a falsifying edit of the unreported part.
- **A judge's cost has no guard: a leg kept for a world switch, two spend clauses no leg feeds, the served presses
  outside `INVARIANTS`** (r30h's links 2 to 4, unbuilt, 12-16): leg `capo-pobb/a-a` exists only for
  `FakeBackend.even`; `row_spend_is_its_own_filed_bill` and `round_bills_as_filed` each spell "a send that sent
  tokens and whose bill reads `unread`" and no leg feeds either clause; `test_served_presses.py` holds two facts
  beside the rule roster. Root: a judge's every part is fed by a leg and listed once. Judge chain r30j, WAITS-ON
  r30i and h16d landed (links 3-4 also h02b, h10b's scenario, r24e/h24e). **Re-test:** r30h's brief § Links 2-4
  probes, as amended in r30j's.
- **`banked` holds three engine verdicts as builder raises** (h02b, 12-16; its fourth, the bill against the world,
  is a rule since h02b link 1): `scripts/offline_run.py::banked` raises where a manual launch sent or serves bench
  cells, where inner campaigns share a cell, and where a bank row left the fence. Each is a verdict on the engine
  that leaves no leg to read when it fires. Root: a builder checks its script, a rule judges the engine. Chain r30j
  (`scripts/offline_run.py`, `tests/journeys/served_leg.py`). **Re-test:** `banked` raises only on its two script
  checks.
- **The grader's call is answered beside `ByCallIdentity`, uncaptured** (h16e, 12-16): `scripts/offline_world.py`'s
  `graded_correct` wrapper is a second "whose call is this" beside `ByCallIdentity._text_node`, and its request lands
  in no `requests/` file. Root: the grader is a `prefixes` row of `ByCallIdentity`, captured as every call is; and
  `scripts/offline_run.py::run_one` sits at its C901 limit because it lays each knob inline, where each knob would
  lay itself onto the harness and config. Chain r30j. **Re-test:** `potter/capped-graded/requests/` holds a
  grader's request and `--against` reads it; `run_one` holds no knob's branch.
- **A canon's hash label is its order of first appearance** (r13f, 12-16): `scripts/offline_run.py::Canon.s`
  numbers hashes `<hash N>` as they first appear, so a value newly present in `dashboard.json` renumbers every later
  label, and `export.json` and `rounds/round_0000.json` read moved with no value moved (r13f's six movers, 28 entries
  on `potter/forked-drifted`). Root: a label is named by its content. Chain r30j. **Re-test:** a value added early in
  a derived file moves only its own entry under `--against`.
- **equals-main prints a moved entry's first 300 characters** (r14c, 12-17): `scripts/gatehouse/offline_legs.py:300`
  cuts a moved entry to a prefix, so a request whose change sits past the shared prompt head reads identical on both
  sides; r14c hand-diffed 174 request files under `.gate_cache/legs/*/requests` to trace its moves. Root: the
  printer shows the span that differs. Chain r30j. **Re-test:** a request moved past its first 300 characters prints
  its differing span.
- **A web file can drift from prettier and no check says so** (r14c, 12-17):
  `webapp/components/searchpoint/EvidenceDetail.tsx` is not prettier-clean at `aa01e6694`, so a chain editing it
  cannot format without reflowing lines it does not own. Root: `--web` checks the format of every file it lints, or
  the repo names that it does not. Chain r30j. **Re-test:** `gate.py --web` reds on a file prettier would rewrite.

## R20 · The environment, the home and the install's public host are read once, at the edge

Lane D · **DONE** · probe: `git grep -cE 'install_datasets_root\(\)|research_datasets_root\(\)|[^.A-Za-z_]Root\([a-z]|Root\.from_env\(\)|os\.environ\.get\(|allowed_hosts=\[urlsplit' -- promptpotter ':!promptpotter/config' ':!promptpotter/infrastructure/store/root.py' ':!promptpotter/application/maintenance/landing.py'`
0 lines; 0 rows stand · keys: none · files: `store/root.py`, `store/stores.py`, `store/dataset_access.py`,
`datasets/authored.py`, `application/worker.py`, `cli/main.py`. Each process door opens its `Root` once
(`landing.py::entry_root`), which carries the install's tiers. The heading stands while
[`gate-readings.md`](../operations/gate-readings.md) cites it.

## R25 · A served value is its aggregate plus the live round; a checkpoint is written by a writer

Lane D · **DONE** · probe: `git grep -cE "self\._file\(\)|version = stable_hash\(|line_retired\(|iter_family_cycles\(|rmtree_robust\(kept\)"
-- promptpotter/infrastructure/store/read_model.py promptpotter/application/served_dashboard.py
promptpotter/application/read_params.py promptpotter/infrastructure/store/io.py` 3 lines (`LedgerIndex.land`'s, an
append; the one kept read of `line_retired`; a nested address's walk of its own family); 0 rows stand · keys: none · files: `domain/cycle_state.py`, `family_ray_queries.py`. Its readings (a re-score that
disagrees, a cold dashboard read's race, a cold read's unpickling): [`gate-readings.md`](../operations/gate-readings.md).
The heading stands while R24 cites it.

## R24 · One wire model per subject; a surface words nothing; a served field has a reader

Lane D, after R25 (its offers after R01, its record-backed rows after R13) · **PARTLY** (r24e, 12-16: the event
stream resumes on a cursor, the fork and start previews serve the press, the descent notes are served; r24f,
12-16: every rate, price, token count, duration and fitness a person reads is worded once by the server, and every
served field has a reader; r24f-2, 12-17: a run's spend is one served sentence every surface reads; r24h, 12-17: a
narrowing states only what differs from the layer it is laid over, and the word heading a spend figure or a facet
is served) · next: r24g, r24i · probe: `complexity_ledger.py`'s `p_served` 7 (survivors R16's four rollup fields
r16f, and `BenchPass`/`NoiseFloorPass`/`VerifyPass.measured_datasets`: no owner; a decision reads them) and
`p_unread_fields` 1 (`SendWaiting.waits_on`, r16f's reader); `git ls-files webapp/lib/derivations` 25 files ·
keys: none · files: `views/`, `read_params.py`, `evidence/subjects.py`, `webapp/components/{candidates,ingest}` ·
needs: nothing; both forks are decided ([`roadmap.md`](roadmap.md) § Forks left to the operator).
- **An inner row names its outer arm by its id** (r02b, 12-16): `domain/narration.py::on_enclosing_ray` words
  `arm {by.individual_id}`, a 16-hex id a reader cannot place. Root: a surface words nothing; the row serves the arm
  and the browser labels it. **Re-test:** `git grep -n "arm {by.individual_id}" -- promptpotter/domain/narration.py`
  prints nothing.
- **A `Validated` hands its body what it located** (x15-feed, 12-03; refiled from R02 by r02, 12-16):
  `evidence/read.py::evidence_version` runs `_at` per subject and `subject_evidence` runs it again (`_Located` is not
  carried from the validator to the body). Root: the validator hands its location to the body. **Re-test:** a spy on
  `_at` counts one call per subject per read.
- **An operator-added enum value is not marked `user_added`** (r24h, 12-17): `pipeline_schema.py::_axis` reads only
  the served row, whose enum `options` folds the laid set into the declaration's menu (`node_config_schema`,
  `options = [*menu, *permitted]`), so `AxisValue.user_added` is false for a value only the operator stated;
  unfolding `options` would drop it from values mode (`webapp/lib/derivations/node-config.ts:94`). Root: the row
  serves the declaration's menu apart from the laid set. Chain r24i. **Re-test:** an operator-added enum value
  serves `user_added: true` and values mode still offers it.
- **The steer fork sends the whole menu as untouched ticks** (r24h, 12-17): values mode ticks the menu
  (`node-config.ts::configRows`), which is a stated difference wherever the menu differs from what the row permits,
  so a fork changing one row narrows the node's model to a price-filtered menu and widens a line-narrowed enum to its
  declared menu; `launching.py::_narrows`' `own` cuts only an all-untouched node. Never edit `_narrows`'
  `own=row.options` until this closes. Root: an editor's untouched axis states nothing; values mode ticks
  `permitted`, and the press's `own` reads `allowed=row.permitted`. Chain r24i. **Re-test:** a fork changing one row
  files no narrowing on the others.
- **The model row serves the catalogue as `permitted` while the verdict permits nothing** (r24h, 12-17): on a node
  with no model list the row's `permitted` is the catalogue (`model_options` fallback), offered as clean picks to a
  steer-bound reader (`NodeConfigEditor.tsx`), while `permitted_models_from_narrowing` permits none there, so the
  preview babysits or refuses the pick; and an account whose tier admits no model is served `options == []` beside
  four `permitted` (the draft-door probe). Root: one served reading of what a steer may pick; the search's draw stays
  `model_options`. **Open, the operator's when r24i is briefed:** on a node with no model list, a steer may pick
  nothing until a list is stated (lead's recommendation), or the whole catalogue. Chain r24i. **Re-test:** the row
  serves exactly what the verdict permits.
- **A draft cannot widen past a narrowing laid below it** (r24h, 12-17): restoring a draft's `reasoning_effort` to the
  declaration clears the draft's block, yet the node stays `[low]` because the upload's defaults narrow it below
  the draft (same at BASE). Root: what a layer's narrowing may widen is the fold's rule per layer author
  (`layer_fold.py::fold_layers`), decided once. Chain r24i. **Re-test:** a draft restoring a declared list resolves
  it, or the editor says which layer holds the narrowing.
- **Hand words with no served table** (r24h, 12-17): `OpenedCell.tsx`'s `Input tokens`, `Output tokens`,
  `Provider cache`; `SpendBuckets.tsx`'s `By bucket`, `Line total`. Root: a surface words nothing; each heading is
  a served word, as `METERED_FIGURE_WORDS` is. Chain r24i. **Re-test:** `git grep -nE "Input tokens|Line total" --
  webapp/components` prints nothing.

- **A derivation the browser runs holds a fact that serving it would delete** (the suite cut, 12-12).
  - Root: the server serves the number, word or body, and the client reads it through the generated contract
    ([`../../tests/CLAUDE.md`](../../tests/CLAUDE.md) § When a test exists, rung 2). The fact pinning it goes when it
    is served.
  - **Numbers and words:**
    - The `lib/ids.ts` parsers: split to r24g (the route takes the served address).
  - The command bodies went with r24e (12-16: the fork and start previews serve the press). Unjudged: the
    terminal door's own wiring (`cmd_resume` dispatching the press it was handed), and the narrowing half of the
    webapp fact r24e deleted.
  - **Re-test:** each one served, and its webapp fact gone.
- **The terminal words a served value by hand** (r24f, 12-16; its spend half closed by r24f-2, 12-17): `ansi.py:67`
  and `views/render/answers.py:281-294` word origin fitness and a price cell, `answers.py::install_spend`
  (`:202,221`) words an account's "billed + priced at our rate", `spend_rollup.py::MeteredSpend.replay_line` words
  "The search incurred nothing…" for `SpendBuckets.tsx` where the served sentence omits the replay share (two rules
  for one fact), and `StopSpend.meter_lines`' `metered_line` repeats "billed + priced at our rate" on the stop line
  (r24i). Root: a surface words nothing; the
  terminal reads the served word. **Re-test:** `git grep -nE "_usd:|:\.[0-9]f" -- promptpotter/application/views/render`
  holds no served figure. `presentation/cli/commands/launch.py` dumps `ended.spend.model_dump()`, the raw rollup,
  with r16e2's counts in it (r24i).
- **A round file's fitness terms carry no served word** (r24f, 12-16): `RoundFileView.tsx:65` prints `fitness_terms`
  by `fmtSigned`. Root: each term is served with its word. **Re-test:** `git grep -n fmtSigned --
  webapp/components` prints nothing.
- **A dashboard's stamp hashes its computed words** (r24f, 12-16): `served_dashboard.py:613-615` stamps from
  `model_dump(mode="json")`, so a reworded figure moves the stamp though no fact moved. Root: the stamp hashes the
  filed dump. **Re-test:** a word's change leaves the stamp unmoved.
- **A cap-ended arm serves no end** (r24e, 12-16): `domain/arm_reading.py::ArmReading.end` is null for an arm whose
  walk a cap ended, so its served description is false for it, and `count`'s "a partial panel, not a verdict" is
  said of a locked-in arm. Root: the cap's end is served on the arm. **Re-test:** an arm a cap ended on
  `potter/capped` serves an `end`.
- **A stream resumed past a shortened ledger is held by no leg** (h24e, 12-16): a ledger a real step shortens
  under a kept id answers an old cursor with one snapshot on r24e's walk (c) alone. Judge chain h24f (WAITS-ON h10b's
  committed step home, landed) reads a cursor of a home's pre-landing stamp against the walked ledger.
  **Re-test:** a leg resumes such a cursor.
- **The served contract is generated and the browser derives nothing (root E)**: re-measured at r24's
  last landing (`fate`). `webapp/lib/derivations` has 25 files: 23 sources, 1,734 lines, and 2 test files, 136
  lines (the suite cut took the rest). Its sources read served facts (`facts.stands`, `facts.standing`, `main_line`,
  `origin`, `rests_on`, `RUN_PHASE_INFO.walks`) and recompute none. 19 are presentation (`compare-items.ts` went,
  `plot-axis.ts` came) and 4 are mixed, and the mixed share is a surface's own:
  - `run-phase.ts::withActs` and `refusalText` word served acts "in the browser's words", as the terminal's
    `views/render/*::acts_line` does;
  - `node-config.ts::configRows` (`ConfigMode`) and `parseParam` lay and check an editor's rows over the served
    schema and bounds;
  - `wonOnTheta` and the run-phase act copy are gone.
  What the root still owns is the rows that ride with it: the Candidates card and charts below, **Adapters over a
  flat served shape** (with `candidate-search-point.ts::nodeConfigs`, which filters non-dict nodes out of
  `resolved_params`), and **Served fields the browser never reads**. Its Python twin, `tests/factories.py`, was
  measured and its row dropped (`.scratch/wave-10/recon-factories.md`): 5 of its 69 names build a served type, all as
  in-memory engine inputs with hand-bent fields that no served read varies. **Run data:** none. **Rides with:**
  webd. **Re-test:** the rows riding with root E are closed.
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
  `candidates/`, `dashboard/`, `criterion/`, most of `searchpoint/`. Prompt-bound: `node-surface/`,
  `pipeline/NodeKnobsPanel`, `SubjectDiff`, `SteerForkPanel`, `OpenedCell`'s body. Root: one served `kind` on
  `CampaignPipelineResponse` and one `kind → view` map, so a domain view is one `LeafKind` member and one row.
  **Re-test:** `git grep -c LeafKind -- webapp` > 0, and `SubjectDiff` reads the served kind.
- **EP 08 wording** (12-02), each [U]: a JSON `--set` refusal's wording (`domain/layer_fold.py::wire_value`); the stop box prints the `repr` of
  `pipeline_overlay`; a `\\?\` path prefix in a printed path; "identical origin already run" on head-to-head arms;
  "0 candidates on 40 cells". Root: each is a served row worded once. **Re-test:** none of the five strings prints.
- **A check-in says nothing on the terminal until the readout opens** (x14-term, 12-02):
  `presentation/cli/commands/launch.py::_checkin` lost its progress lines with the stderr summary, so the
  resolver's turn is silent. Root: a check-in has no readout of its own, though its turn bills the draft's cycle
  ledger. **Re-test:** a launch's resolver turn leaves lines in the draft's readout.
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
- **A pair's config diff rides only pairs whose members read under the metric** (r26d fold, 12-12):
  `evidence/comparison.py::_pairwise` skips a subject with no values under the asked metric, so Leader's origin
  diff reads "not read" under a metric that cannot score a side, though `config_keys` do not depend on the metric.
  Root: a pair is built from every row and reports `member_unscoreable` itself (`paired.py`); the pair counts and
  the `pairs` sentence follow. **Re-test:** under a metric one side cannot read, the origin comparison still serves
  its `config_keys`.

## Nits

`file` · grep or symbol, today's count → target. No prose; the chain that owns the file empties its lines.

- `webapp/lib/hooks/useNestedPipelines.ts` · a throw inside `collect` leaves `reads.ts`'s placeholder layers
  "loading" → the throw reads `failed`, as a per-level failure does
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
- `promptpotter/application/commands/cycle_acts.py` · `git grep -c read_payload_file --
  promptpotter/application/commands` 1 → 0: the reader moves into `presentation/cli/commands/writes.py`
- `promptpotter/application` · `git grep -cE "is NodeKind.LLM" -- promptpotter/application` 5 → 1: `PipelineSchema`
  owns an `llm_nodes` read (`inner/tasks.py`, `optimizer_contract.py`, `optimizer_manifest.py`) (R10, chain r10f)
- `promptpotter/domain/pipeline_schema.py` · `git grep -c "def token_bound_of_bytes" --
  promptpotter/domain/pipeline_schema.py` 1 → gone, or it bounds (R16, chain r16f)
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
- `promptpotter/domain/head_to_head_plan.py` · `_Key` refuses `-` where `ArmRequest.arm_key` takes it → one key
  grammar; a `capo-b5` arm is priced
- `promptpotter/application/views/render/evidence.py` · `git grep -c "def _model_lines" -- promptpotter` 1, in
  `evidence.py` → 1, in `views/render/primitives.py`, one printer over any served model (R24)
- `tests/edges/test_reset.py` · `git grep -c "def _pass_started" -- tests` 1 → 0: named for the asked pass it builds
- `tests/edges/test_read_model.py` · `git grep -c 'usefixtures("offline", "optimizing_memory")' -- tests` 1 → 0:
  each fact asks for what it needs (R29)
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
