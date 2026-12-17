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
| A 3 | R01 | a command is decided by its handler | PARTLY | `Applier(` 0 · `inner_refusal` 0 · `slot == "spawner"` 0 · `-> str` refusal defs 0 · `def for_hold(` 0 | L (moved once) | r01e: R18's box-line step; r01f: a banked answer's command, after S2; a skip's searchpoint, held on S3 |
| A 4 | R06 | `Stores` is the opened account | OPEN | `Stores` 491/78 · `type_cycles` 6 | none | R01; alone, last |
| A | R03 | every holder is a job; one gate per jobs dir | PARTLY | `hold_cycle`, `hold_pass` 0 · 1 row | none | rides the link moving `ring`'s bells beside their subject |
| A | R02 | an inner run differs in values | PARTLY | four retired names 0 · 6 rows | L | rides the first link opening `inner/` |
| A 5 | R07 | who an account is, is a log | PARTLY | `_append_audit` 5/1 | L | the one confirmed box step |
| A 6 | R08 | a box fact is a box line | OPEN | `NOTICES_FILE`, `bulletin_board` 14/5 | L | decided 12-11: notices stay; its two rows |
| B 1 | R13 | a fact is filed once; state is its fold | DONE | `not phase.cancels` 0 · 0 rows | L, B unv. | — |
| B | R14 | a fault is a filed fact | DONE | 0 rows | L unv. | — |
| B 2 | R15 | a stop is declared at one door | OPEN | none yet · 5 rows | L, B unv. | decision: a run's budget read live |
| B 3 | R16 | a hold is what the caps can spend | PARTLY | none yet · 5 rows | B unv. | R15 |
| B 4 | R17 | a served code is a type | DONE | bare `PotterError(` 0 · 0 rows | L (moved once) | — |
| B 5 | R18 | every file one `KINDS` row; a landing waits on what it reads | PARTLY | fates decided 5 · 2 rows | L (moved once, r18c) | — |
| C 1 | R23 | one `Resolution` reads a run | PARTLY | probe's `short` lines 21 → 9 · 1 row | none (moved none) | its last row waits on the backend's repo shipping its schema |
| C 2 | R21 | one typed node document | PARTLY | `dict[str, Any]` 522/126 | L, P (T unless proven) | decision: `answer_format` |
| C 3 | R10 | an optimizer is a manifest of library members | PARTLY | `Proposer` subclasses 7/4 | L, T, P, B | — |
| C 4 | R19 | an identity names what was measured | OPEN | none yet · 6 rows | T | decided 12-11: each stratum seeded by its key |
| C 5 | R22 | a bench read is one type; the panel is a monitor | PARTLY | none yet · 5 rows | L, B unv. | decided 12-11: the defaults stand |
| C 6 | R27 | potter's wire is declared | DONE | `test_potter_wire.py` 0 unbounded lists, 0 bare dataset texts · 0 rows | P (moved; paid proof the lander's) | `roadmap.md` cites its heading |
| C 6 | R28 | a matcher declares its contract | DONE | hostile-gold rule 0 · 0 rows | T (moved once) | `roadmap.md` and `induced-judge.md` cite its heading |
| D 1 | R29 | the offline world owns its clock and doors | PARTLY | none yet · 4 rows | B | first: every chain pays it |
| D 1 | R30 | the gate and the suite cost only what they guard | PARTLY | `test_lines` 17,742 · `test_facts` 224 · 2 rows | none | first: every chain pays it |
| D 1 | R20 | env, home and public host read once | PARTLY | edge reads 11/6 · 1 row | none | — |
| D 1 | R25 | a served value is its aggregate plus the live round | DONE | 8 → 3 · 0 rows | none | R24 cites its heading |
| D 2 | R24 | one wire model per subject | PARTLY | `p_served` 34 · `p_unread_fields` 1 · 25 files | none | R01; decision: the served-unread fields |
| D 4 | R31 | a read loads only what it shows | PARTLY (r31 1a–3) | `self._screened else`, `.claimers`, `LINE_SPEND).spend,` 1 · 4 rows | `charges` (the claims fold) | — |

Done, no heading: R09 knobs are served from their model (its leftover is in § Nits) · R11 the gate states the piece
order (`piece_edges` 402, a count that only falls) · R12 the browser's command door is generated · R26
every pane through `Pane` and `ReadState` (Compare dissolved into Leader; one searchpoint Document).

## R04 · A launch is its job's lines: the mint runs in the job's process; no carrier

Lane A, first · **DONE** (r04) · probe: `git grep -cE "\b(LaunchRequest|Launched)\b" -- promptpotter` 0; no row
stands · keys: L moved once (an empty step).

## R01 · A command is decided by its handler; an offer is the same function run dry

Lane A, after R05 · **PARTLY** · probe: `Applier(` 0 · `inner_refusal` 0 · `slot == "spawner"` 0 · `-> str` refusal defs 0 · `def for_hold(` 0 · keys: L (the command log) ·
files: `commands/`, `command_kinds.py`, `command_payloads.py`, `phases.py` · needs: `r01e` (a launch's ending on its
box END line; waits on R18's box-line step), `r01f` (a banked answer's command, after S2), a skip's searchpoint (waits
on S3).

- **Every launch's ending files on its box END line** (w10-jobs, r04): every launch, queued or not, is asked with
  its command id and ends on its box log ended line: the refusal no run of it declared (`JobEnded.refusal`) and what
  its exit could not do (`JobEnded.undone`). Both are served by command through `command_reading.py::_on_cycle`
  (`LaunchStanding`), which R01 re-sources; beside it `machine_status.py::machine_status` words them by job,
  `quota.py::campaigns_today` asks only whether one was filed, and `run_state.py::derive_run_state` serves a cycle's
  last claim's (`RunState.refused_with`). Root: a launch's ending is its command's, filed once by kind. **Rides
  with:** area 06's chain, `r01e` (designed after R18's box-line step). **Re-test:** a released launch's ending is read off its command.
- **A banked answer reads `voided`** (r01b, 12-12): an arms answer is banked before its ack
  (`runner/round.py::operator_arms`, `_take`). A producer lost between the two leaves a resume that uses the banked
  answer (`standing.submitted`), while the command reads `voided`, because its hold was released. The banked
  `RoundProposedRecord` names no command. Root: a banked round names the command it answers, so the press reads what
  took it (key L, one step). **Rides with:** `r01f`, after S2. **Re-test:** a producer killed between bank and ack, then
  resumed, leaves the press `applied`.
- **A skip names no searchpoint** (r01b, 12-12): a `skip-searchpoint` asked for candidate A and taken after A's walk
  ended cuts the next candidate's walk. `SkipSearchpointPayload` names no candidate. Root: a skip names what it skips,
  and only that walk takes it (key L, one step). **Rides with:** held on S3. **Re-test:** a skip taken after its
  candidate's walk ended reads `voided`, and the next walk runs whole.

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
  `release_notice.py::held_release`, which only the server's periodic step fills (`jobs/reaper.py::periodic_sweep`);
  `python -m promptpotter mcp` offers the `me` tool and runs no sweep, so its host reads unknown for the process's
  life. Root: the read owns its check where no periodic step runs, never a per-door call. **Re-test:** the stdio
  door's `me`, asked twice, reads PyPI's answer on the second.

## R13 · A fact is filed once, on the run that made it; state is its fold

Lane B, first · **DONE** (the walk fold, attempts, the answer→filer record, the filed pairing, the bank on every
pair and gene sources at proposal; r13c: an arm whose whole walk replayed serves the empty bill, and `run_walks`
has one exit, so no call outlives its phase; r13e: a walk ended ahead of its turn files its launch lines, and an
arm serves the empty bill only where every launch line of it was answered replayed) · probe: `git grep -c "not
phase.cancels" -- promptpotter/application/scoring/turns.py` 0; no row stands (r13c re-homed two halves under R16
and R29) · keys: none moved · files: `domain/records/`, `domain/cycle_state.py`, `scoring/walk.py`,
`scoring/turns.py`, `bench/node_context.py`.

## R14 · A fault is a filed fact some surface reports; no error ends in a log or a note

Lane B, beside R13 where files allow · **DONE** (its rows went with r13 and r04) ·
probe: none yet; no row stands · keys: L unv. · files: `campaign_store.py`,
`jobs/launcher/opening.py`, `run_stop.py`.

## R15 · A stop is declared at one door and owns its cut

Lane B, after R13 · **OPEN** · probe: none yet; 5 rows stand · keys: L; B unv. (a stop is a traced decision) ·
files: `scoring/turns.py`, `run_stop.py`, `bench/held_out.py`, `phases.py` · needs: the decision whether a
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
none yet; 5 rows stand · keys: B unv. (a smaller hold moves which cells a capped leg sends) · files: `spend_book.py`,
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
- **A replayed L4 outer cell files no replay part, so it meters no incurred ceiling** (moved from R13 by r13c, whose
  link 1 closed its served half: an arm whose whole walk replayed serves the empty bill, `arm_reading.py::arm_bill`):
  the outer row carries no `step_tokens` (`inner/spawn.py` ~:366, whose comment says returning it "bills the cell
  twice", though `backend.py` ~:459–464 bills no reply of a connector that holds its own sends, and
  `connectors/harbor.py`, `dspy_module.py` and `dbllmbench.py` rows return it), so its replay files no part
  (`scoring/walk.py` ~:405–408). Root: the outer row records what its inner run billed. **Re-test:** a campaign's
  first read of a banked L4 outer cell files a replay part and its incurred meter counts it.
- **Two derivations of a line's search spend differ in USD on equal tokens** (r31-cold-reads, 12-12): `bench/line.py::line_outlay`
  files the ledger-descended `spend(root_hop, LINE_SPEND)` at each round close (`RoundClosedRecord.outlay`), and the
  book's roll-up (`Money.filings_under(...).metered["search_incurred"]`, which `campaign_store.py::CampaignStore._metered`
  reads for ceilings) is below it on all four desk lines, by +0.000003 to +0.000475 USD. The tokens are equal (6,045,651
  / 26,131,477 / 5,401,762 / 4,804,818), so the gap is pricing or rounding, not a missing send; its cause is unknown.
  Root: one book prices a line's search. **Re-test:** on a home where an L4 line ran,
  `spend(root_hop, LINE_SPEND).spend.search_incurred_usd` equals the book's
  `filings_under(<the line's ledger>).metered["search_incurred"]`.

## R17 · A served code is a type; a filed code outlives its row

Lane B · **DONE** (r17) · probe: bare `PotterError(` 0, a refusal class outside the status classes 0; no row
stands · keys: L moved once (a kept refusal is its refusal alone).

## R18 · Every file is one `KINDS` row with a decided fate; a step is pure and repeatable; a landing and a deploy wait on nothing they do not read

Lane B, last · **PARTLY** · probe: fates decided, `git grep -cE '^    "(charges|grant|dataset definition|dataset
framing|dataset origin)": \{' -- docs/specs/data-root.generated.json` 5; 2 rows stand · keys: L · files:
`data_root.py`, `maintenance/`, `deploy-linux/update.sh`.

- **A deploy moves the live tree under the running server** (deploy gap, 11-29): `deploy-linux/update.sh`
  resets the checkout, syncs and builds, and only then stops the server. For 10–47 s the old process reads
  the new tree's assets. On 11-26 an outside user's results view answered 500 for 45 s, because the old
  server read the new `promptpotter/assets/datasets/defaults.yaml` and refused its new keys (`stored_config_invalid`).
  Root: the box installs the wheel CI already builds (plus pins exported from the lock) as a release beside
  the live one, and switches at the stop. The window `update.sh`'s deploy lock covers shrinks to stop→start when this lands. **Re-test:**
  `deploy-linux/update.sh` runs no `git reset` on the live tree. Unrun until the first deploy carrying the lock:
  `update.sh`'s `flock -w` riding out a probe's shared lock, and `land-data` under the held lock on Linux.
- **A command's kept answer is outside the landing key** (r01b, 12-12): a replayed ask answers from its kept
  `CommandAckRecord.answer: dict[str, Any] | None` (`domain/command_events.py:124`), e.g. `resolve-origin`'s
  `DraftCampaignWire`. `scripts/build_specs.py::landing_key_table` hashes no answer's shape, so a wire field added or
  renamed breaks an old kept answer on replay, with no step. Root: a kept answer is a typed row whose shape the key
  hashes, so its move is one step. **Re-test:** a field added to `DraftCampaignWire` moves `landing_key.json`.

## R23 · One `Resolution` reads a run: its scorer's proof, its route roster, its served graph, its laid leaves

Lane C, first · **PARTLY** · probe: the check's probe, run directly in an empty home, prints 9 `short` lines (all
`termnorm`); 1 row stands · keys: none (moved none) · files: `connectors/protocol.py::serves_pipeline`,
`pipeline_resolve.py::served_pipeline`, `scripts/gatehouse/definitions_open.py`.

- **A shipped definition whose graph is not its own opens only to its config** (#100 desk proof, 12-09; its L4 half
  closed by r23e): the gate's `definitions-open` opens a `serves_pipeline` connector's definition to its config
  alone (9, all `termnorm`): its graph is its backend's, read live from `GET /pipeline`, unknown offline, never a
  stand-in or a recording kept here. Root: a serving connector ships the schema it serves; the schema lives in the
  backend's repo, so this tree cannot close it alone. **Re-test:** the check's probe
  (`definitions_open.py::_PROBE`, run directly in an empty home: `gate.py --only` answers from the leg store and
  prints nothing) prints no `short` line.

## R21 · One typed node document, parsed layer by layer; knobs are a view on it

Lane C, after R23 · **PARTLY** (the read half, `10ea7c5f6`) · probe:
`git grep -c "dict\[str, Any\]" -- promptpotter` 522 / 126 files · keys: L + P (a `fold_basis` step;
`potter/dispatch/bundle.py` is read), and T unless config keys are proven byte-equal · files:
`domain/pipeline_schema.py`, `pipeline_parsing.py`, `pipeline_overlay.py`, `layer_fold.py` · needs: the decision
whether the operator seat may write `answer_format` ([`roadmap.md`](roadmap.md) § Forks left to the operator).

- **The node document is typed two ways**: every door now parses a
  patch through `layer_fold.py::fold_layers` (a null clears), and about 58 of
  the engine's `dict[str, Any]` sites are node-config bags (`dict[str, NodeCall]` on `CycleStart`,
  `dict[str, dict[str, Any]]` on `CycleStart`, which carries a null clear and text a `NodeCall` refuses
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
  **Re-test:** a check-in draft whose overlay spells the bare schema reaches `NodeCall` with every field said.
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
- **A test edit stales the build stamp** (x14-gate, 12-02): `webapp/vite.config.ts::webappTree` hashes all of
  `webapp/`, `__tests__/` included. Root: the stamp covers the bundle's inputs only. **Re-test:** a test edit
  leaves the stamp unmoved.

## R22 · A bench read is one type; the origin panel is a monitor that prices and keys nothing

Lane C, after R19 · **PARTLY** (`25082f2ae`, `2c1eebe15`) · probe: none yet; 5 rows stand · keys: L (`bench_scored`);
B unv. (the row: "may move a leg's decisions") · files: `domain/bench.py`, `bench/line.py`, `run_standing.py`;
readers in `webapp/components/searchpoint/` · needs: the crown / `pool_parent` / `stops_on` defaults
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

Lane C, after R22 · **DONE** · probes: `tests/journeys/test_potter_wire.py::test_every_list_a_potter_reply_may_write_but_edits_is_bounded_on_the_schema_sent`
(0 unbounded lists sent), `tests/rules/test_fence.py::test_a_row_holding_the_fence_tags_stays_inside_its_one_fence`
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
r29, r29b) · probe: none yet; 4 rows stand · keys: B (`WORLD` bumps once per landing that needs it) · files:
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
- **`potter/l4-pin`'s derived digest moves with load** (r30d planner, 12-12): the outer ledger files a `cell_beat`
  per wall-clock interval and the readout prints `row N waiting — since HH:MM:SSZ` (`domain/narration.py:484–485`),
  so three stored homes read 14, 21 and 21 waiting lines and ledgers of 232, 239 and 239 lines. Root: the offline
  world's clock drives the beat. **Re-test:** two `l4-pin` builds of one tree, one beside a loaded pool, file equal
  derived digests. Until it lands, `equals-main --derived` cannot read `l4-pin`, and R30's second row's `--derived`
  item waits on it.
- **An admitted loss no leg reaches yet is held by an edge fact until its knob lands** (the suite cut, 12-12).
  Each knob is a holdout change: briefed apart, landed before code. Each landing deletes the fact it names.
  - **A truncated or errored reply is re-asked, never repaired:** `offline_world.py` Heal kinds
    `finish_reason: length` and `error` on `healed/`. Fact:
    `tests/edges/test_call_cost.py::test_a_reply_cut_at_its_ceiling_is_reasked_though_its_repair_would_validate`.
  - **A steer off an edited origin:** an `origin_forks`-shaped knob. Fact:
    `tests/edges/test_fork.py::test_an_unmodified_fork_origin_inherits_the_branch_points_reading_and_an_edited_one_rescores`.
  - **A resumed steered fork that drifted:** a knob judged by `resolve_resume`'s drift check. Fact:
    `tests/edges/test_fork_steer.py::test_a_steering_seed_is_its_forks_declared_delta_never_a_waiver_of_drift`.
  - **A band that read nothing:** a `replicated/` knob ("an unread band is filed unread, never 0"). Fact:
    `tests/edges/test_held_out.py::test_a_noise_floor_that_scored_cells_and_read_no_band_files_them_unread`.
  - **CAPO under an L4 outer with an edit:** an `l4/` knob. Fact: `tests/edges/test_inner_tasks.py`'s mixed-panel edit fact.
  - **A head-to-head arm refused at its mint:** a `controlled/` knob. Fact: `tests/edges/test_job_worker.py`'s arm
    refused at its mint.
  - **A definition edited between pause and resume:** a `resumed/` knob. Fact:
    `tests/edges/test_mint.py::test_a_campaign_runs_the_config_it_froze_whatever_its_dataset_file_says_later`.
  - **A negative or NaN cell cost:** a `capped/` knob. Fact: `tests/edges/test_send_bound.py`'s non-finite cost fact.
  - **A two-part send billed:** a knob, or a named leg if one bills. Fact:
    `tests/edges/test_spend_outlives.py::test_a_sends_parts_are_each_read_at_the_bill_its_ledger_line_names`.

  **Re-test:** each knob landed and its fact deleted.

## R30 · The gate and the suite cost only what they guard: a check keys on the blobs it reads, and a test exists only where the charter admits one

Lane D, first, beside R29 · **PARTLY** (the gate's half `DONE` at r30c; the suite cut to its charter 12-12,
`test_lines` 53,528 → 17,742 and `test_facts` 1,719 → 224, the browser walk deleted) · probe: `complexity_ledger.py`
rows `test_lines` and `test_facts`; 2 rows stand · keys: none · files: `tests/`, `webapp/**/__tests__/`,
`scripts/gatehouse/`, `complexity_ledger.py`. Its readings (pytest's wall, the children's cold import,
vitest's start): [`gate-readings.md`](../operations/gate-readings.md).

- **The suite's wall is work, not waiting** (operator, 2026-12-12: R30 owns it). Each tier's wall is its facts' work:
  a fact stays within its budget ([`../../tests/CLAUDE.md`](../../tests/CLAUDE.md) § Budget per test), a phase past
  it is a shared read whose own line states its cost, and the gate builds nothing twice and keeps no store entry
  nothing names. **Re-test (the lander's; read on the cloud's 4-core Linux, the desk's reading beside it with its
  `% Processor Performance`; never a rail in the gate or CI):** (1) `python -X utf8 -m pytest --durations=0 -p
  no:cacheprovider` over the two tiers, then over `tests/journeys` on legs read once before: pytest's `passed in`
  seconds are its phases' sum within 5 %, and every phase at 2 s or more is one whose own line states its cost (a
  shared run's fixture, `tests/CLAUDE.md` § The world, `tests/journeys/conftest.py::otherwise_than_filed`,
  `journeys/test_landing.py`'s fact), within 1.25× of it; (2) `CI=1 python scripts/gate.py --only pytest` and
  `--only journeys` each read at least 0.9 cpu/wall; (3) `python scripts/gate.py --py --against <a revision whose
  entries the store lacks>`: `equals-main`'s line stays within its MB cap; (4) `.gate_cache/legs` holds only
  the homes the leg store names, and each owner directory only its `kept.json` homes, `kept.json`, its lock and the
  build lock.
- **The judge misses losses an edge fact holds today** (the suite cut, 12-12). Each fix is a holdout change, landed
  before code, and it deletes the edge fact it names.
  - `served_leg.py::INVARIANTS` lacks "a fork's partition is its parent's" over `diverged/` and `rebased/`. The new
    invariant gives `diverged/` its own judge. Fact: `test_fork.py`'s applied-scenario fork.
  - `INVARIANTS` lacks "a served spend count is its book's stop count" over `potter/capped/`. Fact:
    `tests/edges/test_admission_holds.py::test_the_served_spend_cap_reads_the_count_its_books_stop_reads`.
  - `INVARIANTS` lacks "a dataset scope's cells grade under their buying campaign's criterion". Fact:
    `tests/edges/test_measurement_log.py`'s two-criteria refusal.
  - `dispatch/schemas.py` sends an unbounded array unrefused. Fix: a module check at import, to which R27's probe
    re-points. Fact: `tests/journeys/test_potter_wire.py`'s bounded-list fact.
  - GEPA's per-arm gate bar is reachable only through a walk. Fix: expose it as a pure function and move its fact
    to a rules row. Fact: `tests/edges/test_optimizer_members.py`'s GEPA gate fact.
  - A lint refusing `?? 0` over `webapp/` retires the "unobserved never 0" rows and V1's series fact.
  - `equals-main` leaves derived money out unless `--derived`. Fix: the landing proof always reads derived money.
  - A hand-pinned verdict digest becomes a generated gate key.

  **Re-test:** each fix landed and its fact deleted.

## R20 · The environment, the home and the install's public host are read once, at the edge

Lane D · **PARTLY** (`e8feb5f63`) · probe: `git grep -cE 'install_datasets_root\(\)|research_datasets_root\(\)|[^.A-Za-z_]Root\([a-z]|Root\.from_env\(\)|os\.environ\.get\(|allowed_hosts=\[urlsplit|landing\.entry_root\(\)' -- promptpotter ':!promptpotter/config' ':!promptpotter/infrastructure/store/root.py' ':!promptpotter/application/maintenance/landing.py'`
11 lines / 6 files; 1 row stands · keys: none · files: `datasets/authored.py`, `datasets/startability.py`,
`store/dataset_access.py`, `store/stores.py`, `application/worker.py`, `cli/main.py`. Counted by the probe with
no row of their own, and closed with the row once R18 lands: a `Root` built past its door (`Root.at`, the default
pacing book), the worker's second `Root.from_env()` and § Nits' `cli/main.py` line.

- **A relocated dataset tier still reads the wheel's `defaults.yaml`** (recon 8, 11-30): `Stores.install_datasets_root`
  is relocatable (`world.py:176` asserts it differs), but `datasets/authored.py:97,300` and
  `store/dataset_access.py:190` read `defaults.yaml` at `paths.install_datasets_root()`. Root: the defaults are
  read off the tier the `Stores` names. **Re-test:** `git grep -n "install_datasets_root()" --
  promptpotter/application/datasets/authored.py promptpotter/infrastructure/store/dataset_access.py` reads 0.

## R25 · A served value is its aggregate plus the live round; a checkpoint is written by a writer

Lane D · **DONE** · probe: `git grep -cE "self\._file\(\)|version = stable_hash\(|line_retired\(|iter_family_cycles\(|rmtree_robust\(kept\)"
-- promptpotter/infrastructure/store/read_model.py promptpotter/application/served_dashboard.py
promptpotter/application/read_params.py promptpotter/infrastructure/store/io.py` 3 lines (`LedgerIndex.land`'s, an
append; the one kept read of `line_retired`; a nested address's walk of its own family); 0 rows stand · keys: none · files: `domain/cycle_state.py`, `family_ray_queries.py`. Its readings (a re-score that
disagrees, a cold dashboard read's race, a cold read's unpickling): [`gate-readings.md`](../operations/gate-readings.md).
The heading stands while R24 cites it.

## R24 · One wire model per subject; a surface words nothing; a served field has a reader

Lane D, after R25 (its offers after R01, its record-backed rows after R13) · **PARTLY** · probe:
`complexity_ledger.py`'s `p_served` 34 and `p_unread_fields` 1; `git ls-files webapp/lib/derivations` 25 files ·
keys: none · files: `views/`, `read_params.py`, `evidence/subjects.py`, `webapp/components/{candidates,ingest}` ·
needs: the decisions on the served-unread fields and a frame's `sequence`
([`roadmap.md`](roadmap.md) § Forks left to the operator).

- **A derivation the browser runs holds a fact that serving it would delete** (the suite cut, 12-12).
  - Root: the server serves the number, word or body, and the client reads it through the generated contract
    ([`../../tests/CLAUDE.md`](../../tests/CLAUDE.md) § When a test exists, rung 2). The fact pinning it goes when it
    is served.
  - **Numbers and words:**
    - `shell/remote/RunLimitsControl.tsx::countText` and `capText`: a money line, served as a `Said` on the cap
      reading.
    - `::armAt`: the resolved address.
    - `candidates/series.ts::partialPanel`.
    - `candidates/lineage-tree.ts::pairedRow`: the fate word.
    - `derivations/candidate-views.ts::cycleLevel`.
    - The `lib/ids.ts` parsers.
    - `node-surface/L1Variants.tsx`'s quote join.
  - **Command bodies (R01's served bodies):**
    - `searchpoint/SteerForkPanel.tsx::editOf`, a second diff beside `overlayEdits`.
    - `ingest/HeadToHeadArms.tsx::pricePlan` and `startOptions`: the Start body, whose look-ahead the form keeps
      unsent and unsaid.
  - **Re-test:** each one served, and its webapp fact gone.
- **The served contract is generated and the browser derives nothing (root E)**: re-measured at r24's
  first landing (`rests_on`). `webapp/lib/derivations` has 25 files: 23 sources, 1,794 lines, and 2 test files, 136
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
- **EP 08 wording** (12-02), each [U]: a JSON `--set` refusal's wording; the stop box prints the `repr` of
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

## R31 · A read loads only what it shows; a code move is paid by a writer, never a read

Lane D · **PARTLY** · probe:
`git grep -cE "self\._screened else|money_on\(self\.path\)\.claimers|LINE_SPEND\)\.spend,$" -- promptpotter` 1
(`bench/line.py`); 4 rows stand · keys: `charges` moved once (the claims fold, one empty step) · files:
`store/read_model.py`, `domain/money_fold.py`, `jobs/reaper.py`, `bench/line.py`. The operator: "we only wanna have
data loaded thats actually shown or in vicinity of the user action space". Desk measures (12-12, `38aee02b9`): a cold
`list_hierarchy(depth=1)` 130.7 s, a fresh process on valid checkpoints 34.9 s (32.0 s of 136 whole-roster resumes).
r31-cold-reads closed the first three rows (a fold's checkpoint is its own file; a read joins the fold it asks; a
subject's claimant is `money_fold.py::Claimants`; a fold catches up outside its ledger's lock,
`read_model.py::LedgerIndex._catch_up`).

- **An outline serves every inner round's candidates**: `hierarchy_subtree.py::_outline_cycle` hangs each inner
  cycle's rounds (985,807 bytes on the desk). Root: an outline hangs an inner tree as one row; its rounds come on
  expand. **Re-test:** on the `l4_outer` world, the outer outline holds no node below an inner cycle row but an
  unplaced inner campaign.
- **The first read after a code move or a restart refolds or resumes what it shows**: `reaper.py::periodic_sweep`
  files checkpoints first 900 s after boot, so the first read pays the warm. Root: the server's boot pass files what
  a code move voided and resumes what the listing reads, and `/health` reports it. **Re-test:** on the `l4` leg's
  home with `_CODE` moved, after the first tick the first `list_hierarchy(depth=1)` folds 0 lines.
- **A line's bench descends into every inner ledger for one filed float**: `bench/line.py::bench_line` reads
  `spend(root_hop, LINE_SPEND)` though `RunStanding.search_usd` holds the search the last close filed. Root: the
  bench reads the filed standing. **Re-test:** a cold `list_hierarchy(depth=1)` opens no inner ledger's index.
- **A read door lands and sweeps** (r30d critique, 12-12): `embedded_run.py::answer_read` enters through `enter`
  (`landing.land_at_entry` + `sweep`), so a journeys read of a stored home (`served_leg.py:240,252,265,686`) written
  at another landing key lands it in place, and an older rev's code then refuses it.
  `tests/journeys/conftest.py::otherwise_than_filed` asserts after the write and hides `.cache`. Root: a code move is paid by a
  writer, never a read. **Re-test:** `answer_read` over a home stamped at another landing key leaves its
  `_tree_digest` equal.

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
- `promptpotter/domain/head_to_head_plan.py` · `_Key` refuses `-` where `ArmRequest.arm_key` takes it → one key
  grammar; a `capo-b5` arm is priced
- `promptpotter/application/views/render/evidence.py` · `git grep -c "def _model_lines" -- promptpotter` 1, in
  `evidence.py` → 1, in `views/render/primitives.py`, one printer over any served model (R24)
- `promptpotter/presentation/cli/main.py` · `git grep -c "entry_root()" -- promptpotter/presentation/cli/main.py`
  2 → 1: `land_at_entry` takes the `Root` its caller entered (R20)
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
