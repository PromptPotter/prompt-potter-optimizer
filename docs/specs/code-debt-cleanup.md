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
| A | R03 | every holder is a job; one gate per jobs dir | DONE (r03b, 12-21: the kernel tells a waiter; a death files its END) | `hold_cycle`, `hold_pass` 0 · 0 rows | none | — |
| A | R02 | an inner run differs in values | DONE (r02c, 12-17) | five retired names 0 · 0 rows | L (moved by r02b) | — |
| A 5 | R07 | who an account is, is a log | PARTLY | `_append_audit` 5/1 | L | the one confirmed box step |
| A 6 | R08 | a box fact is a box line | OPEN | `NOTICES_FILE`, `bulletin_board` 14/5 | L | decided 12-11: notices stay; its two rows |
| B 1 | R13 | a fact is filed once; state is its fold | DONE (b2 link 1, 12-23) | `not phase.cancels` 0 · 0 rows | L (moved) | - |
| B | R14 | a fault is a filed fact | DONE (r14b, r14c, 12-17) | 0 rows | L | — |
| B 2 | R15 | a stop is declared at one door | PARTLY | none yet · 3 rows | L, B unv. | decided 12-11: a budget raise binds at once |
| B 3 | R16 | a hold is what the caps can spend | PARTLY (α done; β D1-D2 by r16b, r16b2; D3 by r16e link A and r16e2, 12-16; D5-D6 by r16c; r16g, 12-17; r16j, 12-18; r16f, r16m, r16h, r16k, 12-23) | none yet · 15 rows | B unv. | R15 |
| B 4 | R17 | a served code is a type | DONE | bare `PotterError(` 0 · 0 rows | L (moved once) | — |
| B 5 | R18 | every file one `KINDS` row; a landing waits on what it reads | PARTLY (r16c, r18e, 12-17; r18f, 12-18) | fates decided 5 · 1 row (a step reads the disk past its tree's listing) | L (moved r18c, r18d, r16c, r18e, r18f) | — |
| C 1 | R23 | one `Resolution` reads a run | PARTLY | probe's `short` lines 21 → 9 · 4 rows | none (moved none) | next r23f; its first row waits on the backend's repo shipping its schema |
| C 2 | R21 | one typed node document | DONE (r21e, 12-21; r21b, 12-17; r21c links 1–3, r21d, 12-18) | `dict[str, Any]` 606/125 · 0 rows | L, P | — |
| C 3 | R10 | an optimizer is a manifest of library members | DONE (r10f, 12-17) | `Proposer` subclasses 7/4 · 0 rows (1 nit: `is NodeKind.LLM` 3 → 1) | L, T, P, B | — |
| C 4 | R19 | an identity names what was measured | DONE (r19d, l4w1b, r19f, 12-23) | shuffle, mtime, module digest 0 · 0 rows | T (moved by r19, r19b, r19c), L (r19c, r19e, l4w1b), P and B (every built-in re-keyed once by r19d, once by r19f) | — |
| C 4 | R33 | an outer run varies declared levers | PARTLY (lv1, 12-23) | `outer_levers` 0 · 12 rows | L (moved), T, P, B (moved) | next the menu row |
| C 4 | R34 | a variant is measured whatever it quoted | PARTLY (l1c, 12-23) | `CITATION_NOT_IN_PANEL` 0 in `application/` · 2 rows | P, B unv. | - |
| C 5 | R22 | a bench read is one type; the panel is a monitor | PARTLY (overlap top-up, 12-17) | `COLUMN_GRADE` and `bound_resolution, launch=` 0 · 1 row | L (moved once) | decided 12-11: the defaults stand |
| C 6 | R27 | potter's wire is declared | OPEN | the import of `dispatch/schemas.py` and `l1_wire_schema.py` (`unbounded_arrays`: 0 unbounded lists), 0 bare dataset texts · 1 row | P (moved; paid proof the lander's) | `roadmap.md` cites its heading |
| C 6 | R28 | a matcher declares its contract | DONE | hostile-gold rule 0 · 0 rows | T (moved once) | `roadmap.md` and `induced-judge.md` cite its heading |
| C 7 | R32 | a campaign's evaluator is one map of named expressions | PARTLY (B1 = b1b2 + b1b3, 12-22; e2b, 12-23) | P-scorer 0 · P-grade 36 (`two_valued`) · P-kinds 43 · P-readers 17 · 16 rows | L, T, P, B | next C1 and C2 |
| D 1 | R29 | the offline world owns its clock and doors | PARTLY | none yet · 11 rows | B | first: every chain pays it; next r29c |
| D 1 | R30 | the gate and the suite cost only what they guard | PARTLY (r30j, r30k, 12-17; r29c2, 12-18) | `test_lines` 17,745 · `test_facts` 244 · 5 rows | none | first: every chain pays it; its clamped-cap row rides r29c |
| D 1 | R20 | env, home and public host read once | DONE | edge reads 0 · 0 rows | none | gate-readings cites its heading |
| D 1 | R25 | a served value is its aggregate plus the live round | DONE | 8 → 3 · 0 rows | none | R24 cites its heading |
| D 2 | R24 | one wire model per subject | PARTLY (r24d, r24e, r24f, 12-16; r24f-2, r24h, 12-17; r24g, 12-23) | `p_served` 3 · `p_unread_fields` 1 (R16's `SendWaiting.waits_on`) · 25 files | none | R01; decided 12-11: show the acted-on fields, drop the rest; next r24i |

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
- **`ActiveSessionResponse` carries `address` and `said` together only for an exhibit**: two shapes in one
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

Lane A · **DONE** (r03b, 12-21) · probe:
`git grep -cE "hold_cycle|hold_pass" -- promptpotter` 0; 0 rows stand (ded477040, 12-18: a launch past its
account's limit waits in line, one admission rule, `JobRegistry.starts_now`) · keys: none · files:
`jobs/interlock.py`, `jobs/registry.py`.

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
  an account's opening makes, and the flag goes. **Re-test:** an append into a deleted account, or a wait on its log, raises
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

Lane B, first · **DONE** (b2 link 1, 12-23; done: the walk fold, attempts, the answer→filer record, the filed pairing, the bank on every
pair and gene sources at proposal; r13c: an arm whose whole walk replayed serves the empty bill, and `run_walks`
has one exit, so no call outlives its phase; r13e: a walk ended ahead of its turn files its launch lines; r13f,
12-16: a launch displaces no round; r13g, 12-17: the live table reads the run's one record of its walk, a seat's
launch line names its asker, the latest launch is the box log's fold (no session pointer), a relaunch files its own
roster, a fork's wiring is checked against its own launch, a round never read serves an unknown bill, a campaign's
name is not a dataset's, a verify files the cells it measured) · probe: `git grep -c "not phase.cancels" --
promptpotter/application/scoring/turns.py` 0; 0 rows stand · keys: L moved by r13g (two steps) and b2 (one) · files:
`domain/records/`, `domain/cycle_state.py`, `scoring/walk.py`, `scoring/turns.py`, `bench/node_context.py`,
`inner/spawn.py`.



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
never read as a smaller one; r16g, 12-17: an unpriced count is of parts, and an account's `≥` reads it; r16j,
12-18: a hold is its own: a claim's, group hold's and ceiling's id is minted and found by its subject
(`Money.of_subject`, filed through `Money.refiling`), and a delete releases its campaign's ceiling in the same act, a
second append on the account's book after the tombstone, an inner tree's cycleless campaign's too; open by design and
inert: the step door (history behind `ceb9298d6c14fd05`), a reset (reads no ledger) and every ceiling filed before
r16j, desk 4, box not counted; r16f, 12-23: a figure states what was counted; r16m, 12-23: a seat states no money, and its every send asks each
enclosing book; r16h, 12-23: a cell's parts are read once; r16k, 12-23: a figure beside a cap is the cap's count, and an L4 seat's
step is what its run read and wrote, replays included) · probe: none yet; 15 rows stand · keys: B unv. (a smaller hold moves which cells a capped leg sends) · files: `spend_book.py`,
`scoring/turns.py::affordable`, `backend.py`, `wallet_store.py`.

- **A run passes its ceiling with no overshoot served** (desk test, 12-17): a $0.002 ceiling stopped
  `spend_budget` at $0.002000667 billed, while the dashboard's `overshot` (`domain/money_fold.py`, calls past their
  hold) read 0 and the docs say no ceiling is passed. Root: a hold is what the node's caps can spend; the call
  that passed it was held short. **Re-test:** a capped desk run's billed total ≤ its ceiling, or `overshot` names
  the call that passed it.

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
- **A campaign's share leaves out holds the cap counts** (r16f, 12-23; its prompt half closed by r16k, 12-23; chain
  r16p): `domain/money_admit.py::CampaignShare` leaves out what unpriced bills still hold, so it states a smaller spend
  than the run stops on. Root: a spend read beside a cap is the count that cap stops on. **Re-test:** on
  `potter/capped-unmeasured` the share's figure is its book's count.
- **`None` says both "unbounded" and "never learnt"** (r16f, 12-23): `domain/spend.py::Amount` spells the two alike, so
  a hold out with no USD bound makes `spend_book.py::SpendBook.left` null and `_room` skips the dollar axis. Root: an
  amount names which of the two it is. **Re-test:** `left`, under a dollar cap with an unbounded hold out, does not
  read as no bound.
- **A total does not say what it left out** (r16f, 12-23): `bench/line.py::_bench_counted`'s set-aside leaves out a
  bench part nothing priced. Root: a total carries its unknown part. **Re-test:** a set-aside over an unpriced bench
  part reads unknown.
- **`UserSpend.plus` sums rounded sums pairwise** (r16f, 12-23): `domain/spend.py::UserSpend`'s total can move in its
  last digits with the grouping. Root: a sum is `usd_sum` over its parts. **Re-test:** one set of bills, added in two
  groupings, gives equal digits.
- **One word, `waiting`, names two concepts** (r16f, 12-23): `domain/records/provider.py::FlightRecord` files the
  throttled flight under it, `domain/cycle_state.py::CycleState` the sends held out by others' holds. Root: one name
  each. **Re-test:** `git grep -nE "\bwaiting:" -- promptpotter/domain/records/provider.py
  promptpotter/domain/cycle_state.py` names one of the two.
- **A refused ask's exception is never retrieved** (r16f, 12-23): in `scoring/turns.py` an `asking:<sid>` task ending in
  `SendRefusedError` as the phase stops on another row's refused ask logs "Task exception was never retrieved". Root:
  the phase reads the end of every task it started. **Re-test:** a phase stopping on one of two refused asks logs no
  such line.
- **A search whose cost is not finite leaves its row without its part** (r16h, 12-23):
  `scoring/sample_measurement.py::cell_billing` books it unread as said and files no step, since
  `domain/wire_record.py::real` refuses a NaN on read, so the row's `cost` and its replay leave the search out. Root: a
  step can say its bill was unreadable apart from its count. **Re-test:** a cell whose search states a NaN cost files
  a step for it, and its row's `cost` reads unknown.
- **A cell with no `composite` crashes its run** (r16h, 12-23): `scoring/paired.py::_owed` raises where a cell holds the
  headline and not another measurand, which any cell of unknown tokens does under a formula reading `tokens`. Root: a
  measurand a cell cannot state is absent from its pair, never a fault. **Re-test:** a cell of unknown tokens under
  such a formula ends no run.
- **A said cost below zero is read as the cell's `cost`** (r16h, 12-23): `domain/spend.py::bill_or_rate_usd` returns
  `-0.5` where a step with tokens said it, though `call_price` reads that bill unread. Root: one reading of a cost no
  bill can be. **Re-test:** `bill_or_rate_usd(-0.5, None)` is `None`.

## R17 · A served code is a type; a filed code outlives its row

Lane B · **DONE** (r17) · probe: bare `PotterError(` 0, a refusal class outside the status classes 0; no row
stands · keys: L moved once (a kept refusal is its refusal alone).

## R18 · Every file is one `KINDS` row with a decided fate; a step is pure and repeatable; a landing and a deploy wait on nothing they do not read

Lane B, last · **PARTLY** (r18d; r16c, 12-17: a folded kind hashes the line it stores, `FoldedLines.model`; r18e,
12-17: a step reads only its own files, every hashed default is stated, a home lands by the plan `land-data` runs,
and the cold tier is walked; r18f, 12-18: a definition, an origin and a cold row hash what their reader reads, and a
step holds its key's literals and asks no live process) · probe: fates decided, `git grep -cE '^    "(charges|grant|dataset definition|dataset
framing|dataset origin)": \{' -- docs/specs/data-root.generated.json` 5; 1 row stands · keys: L moved once (r18d's
empty step) · files: `data_root.py`, `maintenance/`, `deploy-linux/`. Run on the preview, 12-17: the release layout
built, `land-data --reset` landed under the held lock (70 steps), and the `current` link's SELinux `bin_t` label
failed once (203/EXEC) and is now made at every switch (`ce4c5d902`, held on the next update). Unobserved:
`update.sh`'s `flock -w` riding out a probe's shared lock.

- **A step reads the disk past its tree's listing** (r18f's report, 12-18): twelve lines in `maintenance/steps.py`
  (`_asked_slot`, `_inner_trees_wiped`, `_campaigns_lie_with_their_asker` among them) call `.is_file(`, `.glob(`,
  `.iterdir(` or `.exists(` on the disk where `StepTree` lists the tree: a second door into one state. Root: a step
  reads only its tree, so `StepTree` answers every existence read. **Re-test:** `git grep -nE
  "\.(is_file|glob|iterdir|exists)\(" -- promptpotter/application/maintenance/steps.py` prints only `StepTree`'s own.


## R23 · One `Resolution` reads a run: its scorer's proof, its route roster, its served graph, its laid leaves

Lane C, first · **PARTLY** · probe: the check's probe, run directly in an empty home, prints 9 `short` lines (all
`termnorm`); 4 rows stand · next: r23f · keys: none (moved none) · files: `connectors/protocol.py::serves_pipeline`,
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
- **A door's task text re-frames the whole dataset** (mint-race lander, 12-17): `launching.py::framing_paid` files
  a launch's own `task_text` decomposition as its dataset's framing, and `origin.py` reads `campaign_framing` live
  from that file, so a later launch with another task text (in turn or racing; the claim only orders them) moves
  every campaign's origin on that dataset and its next resume refuses `config_drift`. Root: a campaign's framing is
  filed at its mint, and its `Resolution` reads it from there. **Re-test:** two launches on one dataset with two
  task texts, then `resume` of the first: no `config_drift`.

## R21 · One typed node document, parsed layer by layer; knobs are a view on it

Lane C, after R23 · **DONE** (r21e, 12-21; the read half, `10ea7c5f6`; the typed node document, r21) · probe:
`git grep -c "dict\[str, Any\]" -- promptpotter` 606 / 125 files; the nested bags (`git grep -hE
"(dict|Mapping)\[str, (dict|Mapping)\[str, (Any|object)\]\]"`, less `maintenance/steps.py`) 85 lines · keys: L + P ·
files: `optimizer_manifest.py`, `llm/model_catalogue.py`, `potter/dispatch/schemas.py` · r21b (12-17): an arm is
its own layer (`outer_arm`), the selection refuses it as the optimizer's, an operator's refusal at a seat stops the
outer and its job's END line files it · r21c (12-18): a measured pass carries its arm's author to the seat, a seat's
door judges and resolves its arm once and its beat reads the line the door laid, `select_optimizer` reads
`OptimizationConfig` whole · r21d (12-18): install files are read by the home their caller's `Root` holds, and a call
key meets its model's stated range at selection, at the arms gate and on a target node · r21e (12-21): a key a
node does not offer and a value off its type are refused once, at the child's door, before either is laid · 0 rows.

## R10 · An optimizer is a manifest of library members; a plugin completes every registry

Lane C, after R21 · **DONE** (the `rewrite` kind and workspace folders landed; r10, 12-16: every member runs
under its row's name, a race is three entries of one `Race`; r10b, 12-16: a node's reply schema is its member's, a
member row states no `type`, a connector states its recipe's keys; r10d, 12-16: a layout is its member class's
`layout_spec`, so a renamed row renders and is steered by its own layout, judged by h10c's `potter/renamed-rows`;
r10c, 12-16: a reply's kind is filed with its line and its member registers the shape, with what each call was
offered; r10e, 12-17: a lever states its wire schema where its member declares it, the outer is offered it off the
target node, and every proposal is judged by the seat's own selection before a cell, judged by h10d's
`potter/l4-renamed-rows`; r10f, 12-17: a reply is banked once its kind accepts it, a round's audit holds every call
by its id, every arm names the reply items it was built from, and a rename's refusal is worded once per lever) · next:
— (0 rows; one nit stands, `is NodeKind.LLM` 3 → 1, § Nits) · probe:
`git grep -cE "optimizer_contract\.Proposer\)" -- promptpotter` 7 / 4 files (`Proposer` subclasses) · keys: L + T +
P + B (every shipped manifest is rewritten; potter's own node names move) · files: `optimizer_manifest.py`,
`optimizers/*`, `assets/optimizers/*/pipeline.yaml`, `landing.py::complete_registries`.

## R19 · An identity names what was measured or decided, never bytes, mtimes, a control or a monitor

Lane C · **DONE** (r19f, 12-23: a behaviour key reads no prose, and of a module only the names read off it; l4w1b,
12-23: an outer row's key holds no label, and a resume refuses a row its panel no longer holds; r19e, 12-23: a paused round is keyed by what was decided, never a digest of a round's record
shape, and an export names the treatment its measured round ran; r19 12-13; a lever and a prompt hash read resolved
values, by r19b, 12-16; r19c, 12-16: a treatment hashes each row's resolved values once, a roster is filed whole and
compared as its seats resolve, and a launch files what it ran, so a drift is said once, where it moved) · probe: `git
grep -cE "random\.Random\(seed\)\.shuffle|st_mtime_ns|module_source_digest" --
promptpotter/domain/dataset_source.py promptpotter/application/datasets/loaders.py promptpotter/shared/hashing.py` 0;
0 rows · keys: T (every stratified bank re-cut; every cut identity moved once; every optimizer's treatment
moved once more by r19c), L (r19c's two steps, r19e's one, l4w1b's one) · each stratum is drawn under the
seed and its key; a cut's identity and a panel's stamp digest the defs the recipe's code reaches, within its own
package. Closed at base: `origin_panel_cells` keys only the panel's addresses (`mint.py:97`). Refuted: the trec
origin's C0 did not replay because each seat's `source_pin.instrument` moved (the two cycles' banks `d5a16f9c…` and
`bddf487e…` differ in that one field on all 13 seats), and the seat pins `arm_gate: off` (`inner/tasks.py:148`).

## R33 · What an outer run varies is a lever its manifest row declares

Lane C, after R10 · **PARTLY** (lv1, 12-23: a row's `optimizer.param_keys` lists its levers; a treatment leaves out a knob
at its code default; potter's row levers are
`paired_election.next_parent` and `pobb.{epsilon, stops_on}`) · next: the menu row · probe: `git grep -c "outer_levers" --
promptpotter` 0 · 12 rows · keys: L (moved), T, P, B (moved) · A root of its own: R10 owns which members run and R19 what an
identity hashes; neither says which settings an outer arm may write, nor what an arm that writes one must still prove.

- **No spend knob is a lever** (`adaptive_queue.sp_budget_round`, `l1_generate.{n_variants, recombine}`,
  `mating.offspring`). Not until L4 is read per dollar; `sp_budget_round` first needs
  `application/inner/tasks.py::overrun_split` asked of the ARMED plan at the arm's door: asked of the unarmed one, an
  arm above the split would crown on rows its line read. **Re-test:** `git grep -n "overrun_split(" -- promptpotter`
  names no call at the arm's door.
- **The behaviour key has two halves**: a knob's field, and the branch that reads it at a new value. Root: new
  behaviour ships as a new member, picked by the row, in a file the roster does not reach (R19's successor, its own
  chain). **Re-test:** a new value on a potter knob, with its branch, moves potter's fingerprint in
  `behaviour_keys.json`.
- **Nothing refuses a shipped manifest that states an `Omittable` knob**
  (`application/optimizer_contract.py::Omittable`). **Re-test:** state `n_variants_steer_cap` in potter's
  `pipeline.yaml`; it loads.
- **A row's menu does not narrow a knob: it is neither served nor enforced**
  (`application/optimizer_manifest.py::ManifestSelection.lever_schemas`): `param_allowed_values` beside a knob in
  `param_keys` loads, its schema is served whole, and any value its model takes is laid. Root: a declared lever's menu
  is one read, served and enforced at the same door. **Re-test:** an off-menu value laid on the row is refused.
- **Structure with no lever:** `crown`, a free text until the menu row above closes; #97's window × fidelity value and NPO's point
  have no knob. **Re-test:** no shipped row's `param_keys` names `crown`.
- **L1's transcript window and fidelity are no declared lever** (w97, 12-23; chain w97b): both are knobs
  (`potter/knobs.py::TranscriptKnobs`), and a knob of a count or a word can be a lever since w97d. Root: `l1_generate`'s
  `optimizer.param_keys` gains `transcript_rounds` and `transcript_chars`, never `l1_critique`'s row, never
  `discretionary_chars`. After the freeze, on the lead's word. **Re-test:** potter's `l1_generate` row lists both.
- **L2 cannot steer the window or the fidelity within a run** (w97, 12-23; chain w97c). Root: a layer's steer reaches the
  transcript knobs. Re-keys all five built-ins, owes a step and a clause of `l2_context/1`. **Re-test:** an L2 reply
  laying `transcript_rounds` reaches the next round's L1.
- **No read says how far a candidate overlaps the gold answers** (w97, 12-23; chain ov1): owed for every optimizer
  before the paid comparison of curated and raw transcripts. Root: a served reading. **Re-test:** a round serves it.
- **Two transcript windows no knob reads** (w97, 12-23): an ancestor's run on a row the parent also misses (needs
  `compose.py::select`'s row text keyed by run), and a hit's run at any window. Root: the window names whose runs it
  reads. **Re-test:** a value of the window shows each.
- **Holdout: no L4 leg's authored arm writes a declared knob** (`potter/l4-authored`, `next_parent`).
  **Re-test:** the leg's arms lay no knob.
- **Holdout: no L4 leg's inner run fires L2**, so an escalation's `layout` lever is on no wire a leg sends.
  **Re-test:** no leg's stored request offers `l2_context.layout`.
- **`research/datasets/promptpotter-self/family.yaml`'s `checkin` narrowing names no node**, so it is inert.
  **Re-test:** `git grep -c "checkin:" -- research/datasets/promptpotter-self/family.yaml` 1 → 0.

## R34 · A variant is measured whatever it quoted; one rule says which arm is eligible

Lane C, after R33 · **PARTLY** (l1c, 12-23: `potter/validators.py::l1_evidence_grounding` files where a quote was found and
refuses nothing; the round's close scores it) · probe: `git grep -cE "CITATION_NOT_IN_PANEL" --
promptpotter/application/*.py` 0 · 2 rows · keys: P (moved by l1c) · A root of its own: no other root says which
failures cost an arm its election.

- **The mask drops an arm carrying any failure, fatal or not** (`application/mask/load.py::_mask_eligible`; l1c, carried
  from its brief, not re-verified), while the live election asks `invalid`. Root: one eligibility rule. **Re-test:** an
  arm with a stripped phantom node reads the same in both.
- **A vocabulary member with no producer** (`ValidationReason.CITATION_NOT_IN_PANEL`; l1c), kept for banked rounds.
  Root: the vocabulary holds what a run can file, and a step carries the banked rounds. **Re-test:** the member has a
  producer, or is gone.

## R22 · A bench read is one type; the origin panel is a monitor that prices and keys nothing

Lane C, after R19 · **PARTLY** (a row by the overlap top-up, 12-17) · probe: `git grep -cE "session\.bound_resolution, launch=|COLUMN_GRADE" -- promptpotter` is 0;
1 row stands · keys: L (`bench_scored`), moved once; the standing holds the pick's ladder level (`RunStanding.lift`)
and serves the origin panel's pair as a monitor that prices nothing. Operator, 12-17: every best-line member is
bought the panel cells it lacks, billed to the run, so winners read 1-to-1 (`runner/measure.py::measure_overlap`).

- **The origin panel is recomputed after C0** (overlap top-up, 12-17): `runner/measure.py::round_origin_panel` says
  it is fixed before the election, but `measure_overlap` calls it after, and `domain/origin_panel.py::origin_panel`
  adds line cells for each benchmark C0's round did not sit, so on a multi-benchmark set the panel grows and a member
  topped up once falls short of it. Root: the panel is a fact filed once, at the origin's round, and every later
  read reads it. **Re-test:** a multi-benchmark run's served panel positions are the same in every round.


## R27 · Potter's wire is declared: every list bounded, every dataset- or reply-derived string fenced, one vocabulary in code and prompt

Lane C, after R22 · **OPEN** · probes: the import of `dispatch/schemas.py` and `l1_wire_schema.py` (`gate.py --only schema-builds`; 0 unbounded lists sent), `tests/rules/test_fence.py::test_a_row_holding_the_fence_tags_stays_inside_its_one_fence`
(0 bare), `tests/rules/test_potter_schemas.py::test_a_reply_whose_prose_holds_a_role_or_fence_tag_fails_its_parse_as_injected_markup`,
`git grep -c "slot" -- promptpotter/assets/optimizers/potter/pipeline.yaml` is 0 (capo's two `member_data.slots` are R10's); 1 row stands · keys: P, moved once per
link 1 to 4, each paid proof the lander's (a bound ends a loop only where the host's decoder enforces the schema) ·
files: `potter/dispatch/`, `potter/l1.py`, `potter/validators.py`, `assets/optimizers/potter/pipeline.yaml`,
`bench/cycle.py`. The heading stands while [`roadmap.md`](roadmap.md) cites it.

- **A fork is not a whole reply on L2's wire.** `dispatch/schemas.py::_controls` sends an offered `fork_proposal` ahead of
  four required steer keys; on Together the model closes the fork and the strict decoder pads whitespace to `max_tokens`
  (10 to 12 of 120 filed sends, three sessions, 2026-12-23). Eight prompt wordings each moved which fires fork; none ended
  the cut without it. Root: a reply a fork completes (fork alone, or steer), probed as a schema-only arm; a whitespace
  stop or a lower cap is a rail. Keys: T, P.

## R28 · A matcher declares its contract and refuses a gold outside it

Lane C, beside R27 · **DONE** · probe: `scripts/function_verdicts.py::function_verdicts`,
0 matchers failing; 0 rows stand · keys: a matcher's verdicts move only with its `Function.revision`, which is in the
grader's id and the L4 cell key (T, moved once for `em_match`, `gsm8k_match`, `aime_match`) · files:
`scoring/formula/matchers.py`. The heading stands while `roadmap.md` and `induced-judge.md` cite it.

## R32 · A campaign's evaluator is one map of named expressions over the run's record; a reader keeps only its choice; every key reads its parts' closure ids

Lane C, after R21 · **PARTLY** (B1: b1b2 + b1b3, 12-22: the scorer, the grade, the origin's lock, the function
row, a cell's eight name owners and the graded field's channel are gone; a part's id is what it says; the landing
drops nothing; e2b, 12-23: potter's crown, the race's stops and what an election elects on are texts of the map) · probes, each with `':!promptpotter/application/maintenance/steps.py'`, in `promptpotter/**/*.py`:
P-scorer `"\bScorer\b|compile_scorer|ScoringSpec|split_scoring_block|parse_dials|origin_anchors|scoring_lock|DraftCriterion|scorer_id"` 0 ·
P-grade `"fitness_unit|two_valued|\bRowGrade\b|\bCellGrade\b|ROW_GRADES\b|cell_formula|is_hit\b"` 36, all `two_valued` (B2, C2) ·
P-kinds `"\bMATCHERS\b|\bMatcher\b|matcher_of|\bJUDGES\b|\bJudge\b|JudgeSpec|judge_instrument|JUDGE_INSTRUMENT_KEY|CELL_TERMS|cell_terms\b"` 3, each the word `Judge` (a grader's line, a usage kind's label) ·
P-readers `"graded_response|class CrowningBar|BENCH_COLUMNS|scoreboard_rank_key"` 17 (C1) ·
keys: L, T, P, B · files: `domain/evaluator.py`, `scoring/formula/`, `optimizers/race.py`
· plan: `.scratch/sequence-2026-12-09/sequence-v5.md` · next: C1, C2.

- **A connector's terms have no `on_error` statement of their own** (E1 landing, 12-23): an errored cell's measured
  report is read where the optimizer grades it. Root: it is read where the connector measures it. **Re-test:** a
  connector term on an errored cell states its own error value.
- **A halted L4 seed cell's `rounds` and `final_lift` are unverified** (E1 landing, 12-23): no leg holds the case.
  **Re-test:** a leg halting an L4 seed cell reads both.
- **`optimizers/descriptors.py` holds no descriptor** (E1 landing, 12-23): rename it for what it holds, with its doc
  and `CLAUDE.md` row. **Re-test:** the file's name describes its contents.
- **A filed cell drops `target_prompt_chars`** (E1 landing, 12-23): `scoring.py::MeasuredCell` on a ledger row holds
  no length, so CAPO's race reads the walked cells. Root: one cell shape, live and filed.
  **Re-test:** a ledger row's cell carries the length its live cell does.

- **One fit per look** (e2b): the race runs `rasch.py::p_best_shares` twice a look, once for `cuts_on` and once for
  the ruler's served standing. Under a custom `cuts_on`, `FieldRead.p_best` sits beside a theta from the other fit, and
  `EliminationCut.p_best` beside `paired_breakdown`. Root: one fit per look serves both, or the record names which fit
  each field read. **Re-test:** one `p_best_shares` call a look.
- **The language cannot state L4 item 5 whole** (e2b): it has no `std` over a family of lifts and no area under a run's
  curve. Root: both are rows of the one function table. **Re-test:** each compiles over `rivals`.
- **A display column is a fixed name** (C1): `BENCH_COLUMNS`, `scoreboard_rank_key`, the word `composite`. Root:
  each names a part. **Re-test:** `BENCH_COLUMNS|scoreboard_rank_key` 0.
- **The check-in proposes no evaluator part** (C2): `origin_readiness.py::CHECKLIST_FIELDS` holds no
  `evaluator.<name>` field; `draft_patch.py::_drafted_evaluator` lays the map from an upload's columns. Root:
  proposable `evaluator.<name>` fields, each compiled before it is offered. **Re-test:** a check-in leg proposes
  and applies a part.
- **A round part over several folds is refused** (b1b3): `1 - average(errored)`, `average(tokens) /
  average(latency)`. Root: `PartFacts.rows_fold` is an expression over folds (moves the landing key).
  **Re-test:** both compile and a leg reads them.
- **One level reader, and every printer reads it** (b1b3's link 3, dropped whole): a level reader with its own n
  where the served n is the fold's; an empty ranking is not a miss where a ranker ran; keyed levels do not print
  under their names; the readout asks `"composite"`; a bool binds as `float`; a stored answer is graded without
  its nodes; an L4 seat keeps `graded_parts`. Root: one level read every printer calls. **Re-test:** the
  readout's `"composite"` literal 0 and one `level` def.
- **The step does not derive the 0.75 form's value set, unit or `hit.reads_right`** (b1b3): it files
  {0,1}/rate/False where the compile reads {0,0.75,1}/score/True; nobody reads them yet. Root: the step's facts
  come from the compile. **Re-test:** P1 equal on every fact.
- **A translated fold has no `hit` level and no keyed `node_recall` level, and its lock files no bound `n`**
  (b1b3 P2). Root: the step refolds what the native run files. **Re-test:** P2 equal on every key.
- **The `b1b:` step home holds no kept campaign's verify or held-out ack and no mint override**
  (`per_cell: "fitness * 0.5"`; b1b3), so no gate walks those translations. Root: the home holds one case per
  shape the step translates. **Re-test:** the home lands with both, counted.
- **`error_rate` and `recall_at` are not refused as part names** (b1b3): `recall_at` is a defaults part. Root:
  a reserved name is refused unless it layers over a default. **Re-test:** a map naming `error_rate` refuses.
- **A non-finite measurand on one cell raises the paired read** (`scoring/paired.py:370`): only
  `BindingAbsentError` reads as no value. Root: `_number`'s non-finite refusal is a binding absence.
  **Re-test:** a NaN cell reads as no value.
- **`gate.py --against <base>` builds the base without the holdout** (`scripts/gatehouse/offline_legs.py:136`), so
  a holdout-dependent base cannot be compared. Root: the holdout is a commit. **Re-test:** `--against` a base
  whose legs need the holdout runs green.

## R29 · The offline world owns its clock and order and has a door for every fact; no test seats a record by hand

Lane D, first (every other chain pays its price per link) · **PARTLY** (`32ca7e080`, `16fc042db`, `b3dc65bf3`,
r29, r29b; an interrupt lands where every scheduling reaches, by r29c2, 12-18) · next: r29c · probe: none yet; 11 rows stand · keys: B (`WORLD` bumps once per landing that needs it) · files:
`scripts/offline_world.py`, `offline_run.py`, `tests/world.py`, `tests/edges/`. Its readings:
[`gate-readings.md`](../operations/gate-readings.md).

- **The world's comment on a retyped citation is stale** (l1c, holdout; `scripts/offline_world.py::_variant_edit`, "so
  its arm is refused"): the citation now scripts the `in_no_panel` score. **Re-test:** the comment names the score.
- **No offline leg walks an L1-refused arm** (l1c, holdout): the world's one scripted refusal of a parsed variant went
  with the citation's. Root: the world scripts one variant whose anchor its field holds twice
  (`edit_anchor_not_one_span`). **Re-test:** a leg files an arm refused before its walk.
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
- **No step home holds a kept `resolve-origin` answer** (b1a landing, 12-18): b1a's step translates a kept
  `resolve-origin` answer's `draft.pipeline.cell_terms` into `cell_bindings`, but none of the 209 command logs in the
  leg stores or step homes holds a `resolve-origin` ack, so that half of the step bites on no home. Root: the step-home
  set holds a check-in draft's command log. **Re-test:** a step home's `commands.jsonl` holds a `resolve-origin` ack,
  and the step's translation of it is read in a step fact.
- **The offline world's reply names its asker** (r16k, 12-23): `scripts/offline_world.py::ByCallIdentity` writes the
  asking seat into a critique's text, so a sibling's replay carries the first asker's tag into an inner `l1_generate`
  request and the outer's prompts. Root: a reply's text follows its request, as `hash_call` does. A holdout change.
  **Re-test:** `l4-authored` with seat `e70b7ffe` replaying, and missing, the banked critique: every inner request
  byte-equal.
- **The scripted backend's answers hash the prompt's wording** (rf1, 12-23):
  `scripts/offline_world.py::FakeBackend.matches` draws `cell`, `wrong` and `out` on the whole prompt, so any reworded
  ask moves every leg's decisions and `equals-main` cannot tell a wording change from a changed choice. Root: an answer
  is drawn by what the prompt decides, never its wording. A holdout change. **Re-test:** a reworded reply form leaves
  every leg's decisions UNMOVED under `--against`.
- **No leg runs sibling seats in two orders** (r16k, 12-23): `l4-authored` walks its seats in sequence, so
  `FakeBackend.lag` cannot change which one asks first. Root: a leg knob that makes one seat ask first. **Re-test:**
  two builds of the leg differ in which seat replays.
- **A crossed leg's decisions move on a treatment move of a knob it never reads** (r30k, 12-17): capo's mating draw
  (`optimizers/capo/members.py::cross_shots`'s `rng`) is seeded through the treatment digest, so a T move of an unread
  knob moves the leg's decisions. Root: a draw is seeded by what it decides over. **Re-test:** a knob the crossed leg
  never reads, moved, leaves its decisions UNMOVED under `--against`.

## R30 · The gate and the suite cost only what they guard: a check keys on the blobs it reads, and a test exists only where the charter admits one

Lane D, first, beside R29 · **PARTLY** (the gate's half `DONE` at r30c; the suite cut to its charter 12-12,
`test_lines` 53,528 → 17,742 and `test_facts` 1,719 → 224, the browser walk deleted; the suite's wall read as work
and the judge given seven edge facts' losses by r30f, 12-13; every leg files its derived values and a moved file
names its first moved entry, `--derived` gone, by r30g, 12-16, its desk check clean twice on one tree, the second
cold; the canon labels a cycle id whole, by r30h and r30i, 12-16; a base build runs its own tree's engine in every
process, the readout prints the whole id, equals-main reads every trace and names a leg one side holds, `--changed`
selects the plugin check, by r30i, 12-16; a leg's bill against its world is a rule, by h02b link 1, 12-16; an L4 leg
pauses on an inner cell's first send, equals-main prints the span that differs, the world's unset switches go with
`capo-pobb/a-a`, the served presses, the resumed tail, the fence and the round files are rules, the grader is a
captured `ByCallIdentity` row, each `run_one` knob lays itself and `step-homes` is its own check, by r30j links 1-10,
12-17; equals-main reads every campaign a root holds, a derived hash is named by its record, a replay's verdicts, a
manual launch's bench and a live set-aside are rules, by r30k, 12-17; a served stamp ranks by its root, by r29c2,
12-18) · next: r29c carries its clamped-cap row ·
probe: `complexity_ledger.py` rows `test_lines` and `test_facts`; 5 rows stand · keys: none ·
files: `tests/`,
`webapp/**/__tests__/`, `scripts/gatehouse/`, `complexity_ledger.py`. Its readings (pytest's wall, the children's
cold import, vitest's start, r30f's tier walls): [`gate-readings.md`](../operations/gate-readings.md).

- **The judge holds no clamped cap** (r30k, 12-17): `tests/edges/test_admission_holds.py::test_a_clamped_cap_reads_the_campaigns_spend_never_one_cycles`
  holds that a cap raised past an account's coupon is clamped to it and read against the campaign's spend, never one
  cycle's. No leg feeds it: every stored leg's account is unbounded and grants no coupon, only `capping` sends
  set-limits, and it lowers; `served_cap_is_its_books_count` judges one-cycle campaigns only. Root: a leg on a granted
  coupon (`wallet_store.py::grant`) whose set-limits raise past it is clamped (`admission.py::change_budget` →
  `clamped`), on a line of two cycles. **Rides with:** R29's next chain. **Re-test:** the fact deleted; a clause red on
  a falsifying edit of the clamp.
- **A leg's kill at its bound is unread on Windows** (p1 landing, 12-23; every wait bounded by p2, 12-23): whether a
  terminal leg's kill takes the detached job worker (`jobs/spawning.py`), and a pool leg's its worker, was read on
  Linux alone. Root: a leg's state dies with its leg. **Re-test:** on Windows, a leg hung past its bound fails by
  name and leaves no process of its own alive.
- **An offline-run worker keeps what its legs held** (evj landing, 12-18): each pool worker grows from about 150 to
  about 420 MB across its legs, so the check's peak tracks leg count and leg order (Windows CI 1,233 MB on 12-05,
  1,819 on 12-18), and the cap's base was re-read at the landing (`scripts/metering.py::_OFFLINE_RUN_BASE_MB`).
  `RamBudget.offline_run_children` sizes the pool as free memory over the slope alone, blind to the base and the
  growth. Unread: whether the retained state is the engine's per-campaign state, which the long-lived API server
  would keep the same way (a `tracemalloc` across two legs in one worker settles it). Root: a leg's state dies with
  its leg. **Re-test:** a worker's commit after its last leg is within its first leg's.
- **A process keeps 4096 derived answers of any size** (r30l, 12-23; in flight by r30m): `infrastructure/store/read_model.py::_DERIVED`
  is bounded by count (`DERIVED_MAX`), and the journeys end at 3359 entries, so nothing ever leaves; most are
  `walked_rows` and `dataset_sheet`. Capped at 512 in a probe, the journeys' peak fell from 816 to 605 MB, wall unmoved
  (152 s, 153 s). A server holds the same. Root: a derived answer leaves with what it was read from, or is bounded by
  weight. **Re-test:** the journeys' peak RSS on Linux is within 150 MB of its first leg's.
- **A journey fixture re-reads its leg's logs per fact** (r18f+r21d2 landing, 12-18): `tests/journeys/served_leg.py`
  (`lines`, `_chain`, `_inner_scored` through `scripts/offline_run.py::_jsonl`) parses a leg's JSONL again for each
  fact that asks, so once evj's legs grew the logs, one fixture ran past pytest's 5-minute timeout on two loaded desk
  gates (green alone, 282 s and 361 s for the whole check). Root: a leg's files are parsed once per check and every
  fact reads the parse. **Re-test:** the check's wall on the desk falls, and no fixture parses a file twice.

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
is served; r24g, 12-23: a cycle is named by its served address on every read and command) · next: r24i · probe: `complexity_ledger.py`'s `p_served` 3 (survivors
`BenchPass`/`NoiseFloorPass`/`VerifyPass.measured_datasets`: no owner; a decision reads them) and
`p_unread_fields` 1 (`SendWaiting.waits_on`, r16f's reader); `git ls-files webapp/lib/derivations` 25 files ·
keys: none · files: `views/`, `read_params.py`, `evidence/subjects.py`, `webapp/components/{candidates,ingest}` ·
needs: nothing; both forks are decided ([`roadmap.md`](roadmap.md) § Forks left to the operator).
- **An inner row names its outer arm by its id** (r02b, 12-16): `domain/narration.py::on_enclosing_ray` words
  `arm {by.individual_id}`, a 16-hex id a reader cannot place. Root: a surface words nothing; the row serves the arm
  and the browser labels it. **Re-test:** `git grep -n "arm {by.individual_id}" -- promptpotter/domain/narration.py`
  prints nothing.
- **A `Validated` hands its body what it located** (x15-feed, 12-03; refiled from R02 by r02, 12-16):
  `evidence/read.py::evidence_version` runs `_at` per subject and `subject_evidence` runs it again (`_Located` is not
  carried from the validator to the body, `read_params.py::EvidenceParams.validated`). Root: the validator hands its
  location to the body. Chain r24k. **Re-test:** a spy on `_at` counts one call per subject per read.
- **A launch's filed `hop` is joined by the browser** (r24g, 12-23): `domain/command_effects.py::LaunchedJob.hop` is
  served as two ids, which `useLaunch.ts` and `useIngestFlow.ts` hand on and `state/ingest-flow.tsx` joins through
  `address.ts::hopAddress`. Root: the launch serves its cycle's address (moves the landing key, one step). Chain r24l.
  **Re-test:** `hopAddress` has no launch caller.
- **The evidence subject is a second served spelling of a cycle** (r24g, 12-23): `Subject.key` beside `Subject.address`,
  asked by `EvidenceParams` and joined with its mask by `reads.ts::pinSubject`. Root: evidence is asked at the address,
  whose grammar lacks a mask. Chain r24l. **Re-test:** `Subject` has one spelling on the wire.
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
  `model_options`. **Decided (the operator, 12-17):** on a node with no model list, a steer may pick nothing until a
  list is stated. Chain r24i. **Re-test:** the row serves exactly what the verdict permits, and on a node with no
  model list it serves nothing.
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
  - The command bodies went with r24e (12-16: the fork and start previews serve the press). Unjudged: the
    terminal door's own wiring (`cmd_resume` dispatching the press it was handed), and the narrowing half of the
    webapp fact r24e deleted.
  - **Re-test:** each one served, and its webapp fact gone.
- **The terminal words a served value by hand** (r24f, 12-16; its spend half closed by r24f-2, 12-17): `ansi.py:67`
  and `views/render/answers.py:281-294` word origin fitness and a price cell, `answers.py::install_spend`
  (`:202,222`) words an account's "billed + priced at our rate", `spend_rollup.py::MeteredSpend.replay_line` words
  "The search incurred nothing…" for `SpendBuckets.tsx` where the served sentence omits the replay share (two rules
  for one fact), and `StopSpend.meter_lines`' `metered_line` repeats "billed + priced at our rate" on the stop line
  (r24i). Root: a surface words nothing; the
  terminal reads the served word. **Re-test:** `git grep -nE "_usd:|:\.[0-9]f" -- promptpotter/application/views/render`
  holds no served figure. `presentation/cli/commands/launch.py` dumps `ended.spend.model_dump()`, the raw rollup,
  with r16e2's counts in it (r24i).
- **A round file's fitness terms carry no served word** (r24f, 12-16): `RoundFileView.tsx:65` prints `criterion_reads`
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
- **A change is found by a stat walk on a clock, never announced** (h1, 12-23): `cycle_reads.py::feed_frames`,
  `cycle_event_frames`. Root: a read row names the logs it folds, and its streams wait on their writes. The streams'
  wait is chain h1d's, after r24k (h1b closed the stamp, the throttle bound and the deploy's take).
  **Re-test:** `infrastructure/CLAUDE.md`'s clock probe prints 0.
- **A wait re-makes a deleted subject's directory** (h1b, 12-23; chain h1e): `store/io.py::rung_until` listens through
  `_created`, which makes every missing parent that is no anchor. `commands/dispatcher.py::_settled` and
  `host_surface.py::_task_result` wait on an account's command log, and `spend_book.py` on its charges book, so an
  account erased while one waits has its directory re-made (the mechanism run on Windows; the callers read). Root: a
  wait makes no directory. **Re-test:** a waiter on a deleted workspace's log leaves no directory.
- **`sweep_deaths` never restarts after a fault** (h1b, 12-23; chain h1d): `reaper.py::sweep_deaths`' `except*` files
  the fault and ends, so no later death is filed. **Re-test:** a fault in one sweep leaves the next death filed.
- **The registry's capacity is a callable of a count nothing varies by** (h1b, 12-23; chain h1c, after b2):
  `jobs/registry.py::JobRegistry.__init__`'s `capacity` and its 16 `capacity=lambda` sites under `tests/edges`.
  **Re-test:** `git grep -c "capacity=lambda" -- tests` prints nothing.
- **A read row names no log it folds** (h1, 12-23; chain r24k): none of the 40 rows in `read_params.py` states what
  it stands on, so each validator is hand-built. **Re-test:** every row declares it.
- **The browser says what each read stands on** (h1, 12-23; r24g): `webapp/lib/api/reads.ts`'s `subject:` lines
  and the `X-Feed-Subject` header. **Re-test:** `git grep -c "subject: " -- webapp/lib/api/reads.ts` prints nothing.
- **Three terminal reads have no row** (h1, 12-23; r24i): `trail`, `ab` and the archive inventory.
  **Re-test:** each is a `ReadKind`.
- **A host's page cannot ask "unchanged"** (h1, 12-23; chain h2): `read_params.py::ReadParams.enveloped` is framed
  on HTTP alone. **Re-test:** the MCP door frames the same envelope.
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
- `promptpotter/domain/fitness_fold.py`, `promptpotter/application/scoring/paired.py` · `pooled_band` and
  `grade_measurands` each resolve `column.unit` → one def reads `GradeColumn.unit`, resolved under a fitness unit
- `promptpotter/domain/results_health.py` · `origin_said` checks `none_right` before `out_of_form` → ordered by
  cause; an origin whose every reply falls back says the form
- `promptpotter/connectors/dbllmbench.py` · `git grep -c "spent=" -- promptpotter/connectors/dbllmbench.py` 8 → 0:
  `CellUnscoreableError.spent` belongs to connectors whose cell is one send (R16)
- `promptpotter/application/commands/cycle_acts.py` · `git grep -c read_payload_file --
  promptpotter/application/commands` 1 → 0: the reader moves into `presentation/cli/commands/writes.py`
- `promptpotter/application` · `git grep -cE "is NodeKind.LLM" -- promptpotter/application` 3 → 1: `PipelineSchema`
  owns an `llm_nodes` read (`optimizer_contract.py` ×2, `optimizer_manifest.py`) (R10; r10f took one)
- `promptpotter/domain/pipeline_schema.py` · `git grep -c "def token_bound_of_bytes" --
  promptpotter/domain/pipeline_schema.py` 1 → gone, or it bounds (R16, chain r16f)
- `promptpotter/application/optimizer_manifest.py` · `_walk` counts `selected.member_nodes` as reached → the round's
  walk (`_round_plan`); under `arm_gate: author` it holds no escalation layer (a row in
  `tests/rules/test_optimizer_manifest.py`'s author table)
- `promptpotter/infrastructure/dataset_hub.py` · `SourceKind.extra` is per kind → the `benchmarks` extra belongs to
  the split reader (`from_hub`); a hub `path:` definition's `source_extra` is `None`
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
