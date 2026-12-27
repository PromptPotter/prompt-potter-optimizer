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
   is named); a landing that raises one is not done.
8. Each row: `file::symbol`, the defect, the root, **Re-test:** the command or question that says it still stands; run
   it before acting. A row's own "Rides with: area NN's chain" tag is superseded by the root it sits under.

Keys a root's landing moves: **P** potter's behaviour key · **B** every built-in's key or `WORLD` · **L** the landing
key (a reset only where run data no longer loads) · **T** a treatment digest, cell address or bank cut (voids seats and banked cells) · "unv." = no row
or plan states it. Decisions: [`roadmap.md`](roadmap.md) § Forks left to the operator.

| Lane | Root | Invariant | Status | Probe today | Keys | Needs / operator decision |
|---|---|---|---|---|---|---|
| A 1 | R04 | a launch is its job's lines | DONE | `LaunchRequest`, `Launched` 0 · 0 rows | L (moved once) | — |
| A 2 | R05 | a fork's ask is its start | DONE | `class ForkStart` 0 · 0 rows | L (moved once), P (labels) | — |
| A 3 | R01 | a command is decided by its handler | PARTLY (ag2, cl1, 12-24: the round's own verdict on an authored arm is its door's answer) | `Applier(` 0 · `inner_refusal` 0 · `slot == "spawner"` 0 · `-> str` refusal defs 0 · `def for_hold(` 0 · 4 rows | L (moved by r01c, r01f, cl1) | — |
| A 4 | R06 | `Stores` is the opened account | OPEN | `Stores` 534/78 (st1, 12-24) · `type_cycles` 0 | none | R01; alone, last |
| A | R03 | every holder is a job; one gate per jobs dir | DONE (r03b, 12-21: the kernel tells a waiter; a death files its END) | `hold_cycle`, `hold_pass` 0 · 0 rows | none | — |
| A | R02 | an inner run differs in values | DONE (r02c, 12-17) | five retired names 0 · 0 rows | L (moved by r02b) | — |
| A 5 | R07 | who an account is, is a log | PARTLY (ac1, 12-24) | `_append_audit` 5/1 · 1 row | L | — |
| B 1 | R13 | a fact is filed once; state is its fold | PARTLY (b2 link 1, 12-23; mc1, 12-24) | `not phase.cancels` 0 · 2 rows | L (moved) | - |
| B | R14 | a fault is a filed fact | PARTLY (r14b, r14c, 12-17; hz2, jk1, 12-24) | 4 rows | L (moved) | — |
| B 2 | R15 | a stop is declared at one door | PARTLY (bn1, lg1, 12-24; fx11, 12-25) | none yet · 0 rows | L, B unv. | decided 12-11: a budget raise binds at once |
| B 3 | R16 | a hold is what the caps can spend | PARTLY (α done; β D1-D2 by r16b, r16b2; D3 by r16e link A and r16e2, 12-16; D5-D6 by r16c; r16g, 12-17; r16j, 12-18; r16f, r16m, r16h, r16k, r16n, r16p, sr1, 12-23; mc1, hb1, gt1, ln19, mo1, rm1, pa1, hp1, cl1, jm1, lc1, fx5, 12-24) | none yet · 13 rows | B unv. | R15 |
| B 4 | R17 | a served code is a type | DONE | bare `PotterError(` 0 · 0 rows | L (moved once) | — |
| B 5 | R18 | every file one `KINDS` row; no data is migrated | PARTLY (nm1, ln10, ln11, 12-23; bl1, rl1, ld1, jl1, 12-24) | fates decided 5 · 2 rows | L (moved) | — |
| B 5 | R37 | a scored cell costs the loop its own work | PARTLY (sp2, 12-23; sp3, mo1, rs2, 12-24) | 2 rows | P, T (moved) | what one process a seat needs, under its heading |
| C 1 | R23 | one `Resolution` reads a run | PARTLY | probe's `short` lines 21 → 9 · 2 rows | none (moved none) | one row waits on the backend's repo shipping its schema |
| C 2 | R21 | one typed node document | PARTLY (r21e, 12-21; r21b, 12-17; r21c links 1–3, r21d, 12-18) | `dict[str, Any]` 461/122 · 2 rows | L, P | — |
| C 3 | R10 | an optimizer is a manifest of library members | PARTLY (r10f, 12-17; ld1, 12-24) | `Proposer` subclasses 7/4 · 4 rows | L, T, P, B | — |
| C 4 | R19 | an identity names what was measured | DONE (r19d, l4w1b, r19f, 12-23; wd1, 12-24) | shuffle, mtime, module digest 0 · 0 rows | T (moved by r19, r19b, r19c), L (r19c, r19e, l4w1b), P and B (every built-in re-keyed once by r19d, once by r19f, once by wd1) | — |
| C 4 | R33 | an outer run varies declared levers | PARTLY (lv1, lv1c, lv2, 12-23) | `outer_levers` 0 · 6 rows | L (moved), T, P, B (moved) | next w97c |
| C 4 | R35 | a campaign is one root's tree; the roots filed under one name share a `campaign_name` | PARTLY (cmp2a2, cmp2b, cmp2c, 12-23; cm1, hp1, r35, 12-24) | the set typed as a bare `campaign` 0 · 2 rows | L (moved) | — |
| C 4 | R36 | an outer cell's transcript is its optimizer's run | DONE (op1, 12-23) | `CLAIM_CAP`, `_steer` 0 · 0 rows | none | — |
| C 5 | R22 | a bench read is one type; the panel is a monitor | PARTLY (bn1, 12-24) | `COLUMN_GRADE` and `bound_resolution, launch=` 0 · 1 row | L (moved once) | decided 12-11: the defaults stand |
| C 6 | R27 | potter's wire is declared | PARTLY (pw1, ln17, 12-24) | the import of `dispatch/schemas.py` and `l1_wire_schema.py` (`unbounded_arrays`: 0 unbounded lists), 0 bare dataset texts · 2 rows | P (moved; paid proof the lander's) | `roadmap.md` cites its heading |
| C 6 | R28 | a matcher declares its contract | PARTLY | hostile-gold rule 0 · 3 rows | T (moved once) | `induced-judge.md` cites its heading |
| C 7 | R32 | a campaign's evaluator is one map of named expressions | PARTLY (B1 = b1b2 + b1b3, 12-22; e2b, lb1, 12-23; ev2, ev3, gt2, 12-24) | P-scorer 0 · P-grade 41 (`two_valued`) · P-kinds 3 · P-readers 0 · 8 rows | L, T, P, B | next C2's `two_valued`, and C1's label in potter's prompt |
| C 7 | R38 | a cut compares arms on the same rows, and the prompt they must beat is one of them | DONE (rc1, 12-23) | `PhaseEnd` 0 · 0 rows | P, T (moved) | `rolling` as the default waits on the ablation (`roadmap.md`) |
| B 5 | R39 | what leaves the machine is switched on by name | PARTLY (tv1, 12-24) | `def configured` 0 · 1 row | none | which datasets' rows may be passed on |
| D 1 | R29 | the offline world owns its clock and doors | PARTLY (lg1, 12-24) | hand-seated records 0 · 2 rows | B | — |
| D 1 | R30 | the gate and the suite cost only what they guard | PARTLY (r30j, r30k, 12-17; r29c2, 12-18; gt1, gt2, 12-24) | `test_lines` 16,841 · `test_facts` 230 · 2 rows | none | first: every chain pays it |
| D 1 | R20 | env, home and public host read once | DONE | edge reads 0 · 0 rows | none | gate-readings cites its heading |
| D 1 | R25 | a served value is its aggregate plus the live round | DONE | 8 → 3 · 0 rows | none | R24 cites its heading |
| D 2 | R24 | one wire model per subject | PARTLY (r24d, r24e, r24f, 12-16; r24f-2, r24h, 12-17; r24g, r24k, r24i, r24l, ln10, h1d-2, 12-23; wm1, wr1, wr2, 12-24) | `p_served` 3 · `p_unread_fields` 1 · 25 files | none | R01; decided 12-11: show the acted-on fields, drop the rest |
| D 1 | R40 | a candidate is served as one reading, whole when made, under one address | OPEN | null in one answer, filled in another 5 · 3 rows | none | first of the spine (`backbone-v2.md`) |
| C 2 | R41 | a campaign's configuration is one document, and every change to it is one kind of patch | OPEN | types a change can be sent in 6 · 7 rows | L, T | the operator: a fork files a patch, or its ask as asked |
| C 2 | R42 | a model call is finished once, and one menu says which models may make it | OPEN | menus of models kept by hand 6 · 6 rows | T, L | R21 |

Done, no heading: R08 a box fact is a box line, notices and bulletins files by decision (12-11) · R09 knobs are served from their model (its leftover is in § Nits) · R11 the gate states the piece
order (`piece_edges` 362, a count that only falls) · R12 the browser's command door is generated · R26
every pane through `Pane` and `ReadState` (Compare dissolved into Leader; one searchpoint Document).

## R04 · A launch is its job's lines: the mint runs in the job's process; no carrier

Lane A, first · **DONE** (r04) · probe: `git grep -cE "\b(LaunchRequest|Launched)\b" -- promptpotter` 0; no row
stands · keys: L moved once.

## R01 · A command is decided by its handler; an offer is the same function run dry

Lane A, after R05 · **PARTLY** (cl1, 12-24; 2 rows stand) · probe: `Applier(` 0 · `inner_refusal` 0 · `slot == "spawner"` 0 · `-> str` refusal defs 0 · `def for_hold(` 0 · keys: L (the command log) ·
files: `commands/`, `command_kinds.py`, `command_payloads.py`, `phases.py`.

Ruled (cl1, 12-24): past START a refusal's sentence stands in the cycle's stop and on its job's END line, since a command's read outlives its cycle and one holder would cost every reader a join of two logs.

- **A fork to an optimizer that needs the task is refused late** (jf1, 12-24): one to levi or capo on a campaign that says
  no task is refused as it opens, its cut standing. Root: the fork's handler asks what its opening will. **Re-test:** such a
  fork ends `rejected` at its ask and leaves no cycle.
- **Host's refusal imports Accounts' and Control's words** (r01e lander, 12-13; re-measured by fx11, 12-25):
  `domain/job.py`, `domain/records/box.py` and `infrastructure/holders.py` type a job's refusal by `domain/refusal.py`,
  which imports `account_words.py` (Accounts) and `command_kinds.py` (Control), 2 of `piece_edges`. Root: the refusal
  value takes its sentence and acts from the door that builds it and imports neither. **Re-test:**
  `git grep -nE "domain\.(account_words|command_kinds) import" -- promptpotter/domain/refusal.py` is empty.
- **No place knows everything that can refuse a start**: the campaign's own refusal is asked four times on one resume and the
  money three times, and a daily count, a deploy under way, an unreachable backend and a changed definition still refuse only after
  the press. Root: one list of refusals an act, which the offer, the preview and the handler all run. **Re-test:** a preview during a
  deploy names no refusal, and its Start is refused.
- **Every command that answers has a second function for a retry** (ten in `command_kinds.py`); a retried `compact-archive` says nothing
  was deleted. Root: one answer read off the filed end. **Re-test:** send one twice under one key.

## R06 · `Stores` is the opened account; each part is handed the part it reads

Lane A, after R01, alone and last · **OPEN** · probe: `git grep -cE "\bStores\b" -- promptpotter` 534 / 78 files;
`complexity_ledger.py`'s `type_cycles` 0 · keys: none (the embedding API changes) · files: the 79 · needs: R01.

No row stands beside the rename (nt1, 12-24: a follower's `Account` reaches the exhibit's campaign alone, its descent
included, and no file it reads names who acted).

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

Lane A, after R06 · **PARTLY** (consent is on `Log`, `c36aa08f1`; ac1, 12-24: `user.json` is a `Doc`, the coupon's book
line comes first) · probe: `git grep -c "_append_audit" -- promptpotter` 5 / 1 file; 1 row stands · keys: L · files:
`store/user_store.py`, `identity/`, `wallet_store.py`.

- **`grant.json` is a second holder of the coupon** (ac1, 12-24): `free_tier.py::on_free_tier` asks whether the file
  exists, while admission reads the face off the book, so a first grant cut between the two raises the face and leaves
  the account fenced to the free tier. Root: the tier reads `Money.granted`, and the file goes, once every standing
  `grant.json` is known to have its `Granted` line. **Re-test:** `git grep -c "stores.grant" --
  promptpotter/application/free_tier.py` 1 → 0.

## R13 · A fact is filed once, on the run that made it; state is its fold

Lane B, first · **PARTLY** (read end to end 12-25, the rows below) (mc1, 12-24: a send's bill names the call or the cell it is for; b2 link 1, 12-23; done: the walk fold, attempts, the answer→filer record, the filed pairing, the bank on every
pair and gene sources at proposal; r13c: an arm whose whole walk replayed serves the empty bill, and `run_walks`
has one exit, so no call outlives its phase; r13e: a walk ended ahead of its turn files its launch lines; r13f,
12-16: a launch displaces no round; r13g, 12-17: the live table reads the run's one record of its walk, a seat's
launch line names its asker, the latest launch is the box log's fold (no session pointer), a relaunch files its own
roster, a fork's wiring is checked against its own launch, a round never read serves an unknown bill, a campaign's
name is not a dataset's, a verify files the cells it measured) · probe: `git grep -c "not phase.cancels" --
promptpotter/application/scoring/turns.py` 0; no row stands · keys: L moved by r13g (two steps) and b2 (one) · files:
`domain/records/`, `domain/cycle_state.py`, `scoring/walk.py`, `scoring/turns.py`, `bench/node_context.py`,
`inner/spawn.py`.

- **A cycle's one state is read through 34 named lines and seven scopes**; ten of them only pick a part of `CycleState`
  (`cycle_state.py`, `cycle_line.py`). Root: what a fork inherits is answered twice, by the state it starts from and by reading its
  parent's file again. First the ten, by reading the state itself; time a large ledger before and after. **Re-test:** count the
  `Line(` constants whose `read` is a field of `CycleState`.
- **A round has no object in the state**: 25 collections keyed by round, and "entering a round reopens it" written in six places
  (`StandingRounds.displaced`, `CycleState._enter` twice, `Narration.enter`, `DashboardFold.enter`, `EarnedRounds`). Root: one round with
  an asked and a ran part. Stop if it needs a flag for each field. **Re-test:** the six places.

## R14 · A fault is a filed fact some surface reports; no error ends in a log or a note

Lane B, beside R13 where files allow · **PARTLY** (its rows went with r13 and r04; found by h16d and r19c, 12-16;
r14b, 12-17: a standing roster that no longer resolves is a refusal its launch files and its readout says; r14c,
12-17: a frontier states its absence, `UnreadAbility`, on every surface θ reaches) · probe: `git grep -c
"standing_refusal" -- promptpotter/application/views/readout.py` is 2; `git grep -c "NO_CARRIED_CELL" --
promptpotter/domain/ruler.py` is 4; `git grep -c "def caveat" -- promptpotter/application/bench/difficulty.py` is
nothing; 4 rows stand (hz2, 12-24: only an error its arm answers for breaks an arm) · keys: L · files:
`application/session.py`, `domain/records/run_wiring.py`, `infrastructure/store/campaign_store.py`,
`application/views/readout.py`, `domain/ruler.py`, `application/bench/difficulty.py`, `application/scoring/walk.py`,
`connectors/harbor.py`, `connectors/dspy_module.py`.

- **A move of Harbor's own version is charged to the arm** (jk1, 12-24): a trial whose files are not laid out as
  `connectors/harbor.py` reads them files `PIPELINE`, a miss. Root: what the installed package changed is the install's fault,
  a hole. **Re-test:** a trial missing its result file stops the run and names the version.
- **A Harbor agent that sends its own calls hides a rejected key** (jk1, 12-24): answered 401 it files `UNSCOREABLE`, no key
  named, where every other backend ends the run `key_rejected`. Root: its log is read for the failure its provider said.
  **Re-test:** such an agent's 401 ends the run `key_rejected`.
- **A long terminal output just before Harbor's own summary step can end an episode early** (jk1, 12-24): up to 10,000 bytes
  that no count has read yet. Root: what was added since the last count is measured before the step. **Re-test:** an episode
  one such output short of its limit summarizes and goes on.
- **A DSPy program with an `aforward` that asks through `dspy.Parallel` never returns** (jk1, 12-24): the call waits on the
  event loop it holds. Root: a program's threads never wait on the loop that runs it. **Re-test:** such a program answers.

## R15 · A stop is declared at one door and owns its cut

Lane B, after R13 · **PARTLY** (r15a; bn1, lg1, 12-24; fx11, 12-25) · probe: none yet; 0 rows stand · keys: L; B unv. (a stop is a traced decision) ·
files: `scoring/turns.py`, `run_stop.py`, `bench/held_out.py`, `phases.py` · decided 12-11: a budget raised
mid-round binds at once, read live ([`roadmap.md`](roadmap.md) § Forks left to the operator).

## R16 · One book; a hold is what the node's declared caps can spend; a door reads money once

Lane B, after R15 (`scoring/turns.py` makes the three serial) · **PARTLY** (limits are holds, `2449b2be2`; r16b's D1,
D2 with r16b2, 12-16; D3's key half, r16e link A, 12-16: the landing key hashes the report an L4 outer cell is held
to; the first leg filing a `SendWaiting`, h16e, 12-16; r16e2, 12-16: a stop files what it read, a part at no price
is counted as a part and reads `≥`, an L4 outer row carries its inner run's bill; r16c, 12-17: an unknown price is
never read as a smaller one; r16g, 12-17: an unpriced count is of parts, and an account's `≥` reads it; r16j,
12-18: a hold is its own: a claim's, campaign-name hold's and ceiling's id is minted and found by its subject
(`Money.of_subject`, filed through `Money.refiling`), and a delete releases its campaign's ceiling in the same act, a
second append on the account's book after the tombstone, an inner tree's cycleless campaign's too; open by design and
inert: the step door (history behind `ceb9298d6c14fd05`), a reset (reads no ledger) and every ceiling filed before
r16j, desk 4, box not counted; r16f, 12-23: a figure states what was counted; r16m, 12-23: a seat states no money, and its every send asks each
enclosing book; r16h, 12-23: a cell's parts are read once; r16k, 12-23: a figure beside a cap is the cap's count, and an L4 seat's
step is what its run read and wrote, replays included; r16n, 12-23: a step's cost is read once, or reads unread; r16p, 12-23:
what a bound has left is unknown where its count is; sr1, 12-23: a seat reads its own run, a wait names its hold, and an
unpriced call counts at its hold's bound; ln12, 12-23: a replay keeps its reasoning count; mc1, 12-24: the bench's reserve is what its rows recorded, bought or
replayed; hb1, 12-24: a hold is the
send's own size where we write its text whole, a nested send waits for a sibling run's sends, and an L4 start's preview prices its panel; gt1, 12-24: a wait's close is judged, and a leg ends graded walks with
rows back behind them; ln19, 12-24: an asker's own calls count once at every level; mo1, 12-24: a stated host is
spelled as its list spells it, a start's bound sizes its cells, and a reserve covers the drawn bench; hp1, 12-24: a root is
priced by the passes its config runs, and names what only its run prices; jm1, 12-24: a raise reaches each live cycle by the part its claim states; lc1, 12-24: a laid price cap bounds the hold; fx5, 12-24: a share is a function of the ceiling and the parts, a run's fork standing for its line, and what ran out is read once) · probe: none yet; 11 rows stand · keys: B unv. (a smaller hold moves which cells a capped leg sends) · files: `spend_book.py`,
`scoring/turns.py::affordable`, `backend.py`, `wallet_store.py`.

**R16α · a money sum is never rounded: DONE** (r16, 12-16: one `spend.py::usd_sum`, rounded only where shown; the
payer reads the account only past `holds_own_sends`; an unknown part makes a USD sum unknown).

**R16β · a hold is what the node's declared caps can spend**: D1 and D2 landed by r16b with r16b2 (12-16: a send
held out only by others' holds waits for its book's next write, a node's send and a cell's resend at its door
(`room`), a cell's first send with its scoring phase, which is handed it back unsent and sends its rows again in
its own order as its calls land, one poll `spend_book.py::until_moved`; the planner reads every level the door refuses on; a Harbor node's
`context_limit` holds its episode), judged by h16c's `potter/capped-room` legs; the replayed outer cell (D3)
landed by r16e2 (12-16) on r16e link A's key half, judged by `scn/r16e`; D5 and D6 landed by r16c (12-17: an
unread replay meters at its bound or is refused `no_rate`; a banked reply and a cell row count their sends that
closed unread), judged by h16d's `potter/arms-unread` and `capo/dropped-replayed`. Decisions in [`roadmap.md`](roadmap.md) § Forks
left to the operator. Rule 4 waits at every level, a nested run's spawner's and the coupon's reserve included (hb1,
12-24), on the sends out alone (`SpendBook._closing`), which close by themselves. Standing by design: a send is
refused where only a sibling run's bench set-aside holds its room, since that run may wait on the asker, and where
it asks past its own cell's reservation.

- **An agent episode's hold is about 2,500× its bill** (#100 real run, 12-10; its mechanism landed by r16b link 3,
  12-16): a Harbor node declares `context_limit` and the episode is held at it (offline card, 4 turns of 4096:
  $0.2367 → $0.0526 a cell at 16000). What stands is the paid re-test, which needs #100's definition, not built
  (the operator, 12-16: land without it). Size `context_limit` so `#cells × 16 × (0.0016896 + L×1e-7) ≤ 0.50`.
  The cell's bound names no pinned host where each of its sends is capped at theirs (`connectors/harbor.py`, 12-26).
  **Re-test:** #100's definition at `--max-usd 0.50` sends its origin cells.
- **An ask nobody answered is sent again by three rules** (12-26): `scoring/replies.py::answered`, `inner/spawn.py::inner_end`
  and `infrastructure/backend.py`'s row. In an L4 run they multiply, up to four asks for one row. Root: one allowance on the
  send's budget, which already asks its clock. **Re-test:** the places that count an ask's second try.
- **The catalogue's own default hosts are spelled as names, not listed tags** (ln19, 12-24): `model_catalogue.yaml` ships
  `default_route: [Groq]` and three like it, so where the list says `groq` a call on one is held at every host's
  dearest price. A stated pin spelled so is refused by name (`preflight.py::route_refusal`). Root: a host has one
  spelling, its listed tag's. The respelling moves a shipped default and re-keys its banked calls. **Re-test:** each
  `default_route` serves a row of its model's OpenRouter list.
- **Potter's prompt words the money set aside as spent** (mo1, 12-24): `panels.py::_r_budget_state` prints "spend $X of
  $Y" from `spend_used_usd`, the cap's own count, which holds the final check's reserve: on `potter/crossed` nearly all of
  X is reserve. Root: the line says what is billed apart from what is set aside. It is prompt text, so it moves with a
  paid read (key P). **Re-test:** the `budget_state` block names the reserve, or counts none.
- **A grader's second ask near a cap depends on timing** (rg1, 12-24; by reading): an ask behind a condition enters the
  book as the first reply lands (`scoring/replies.py`), so near a ceiling which one is refused is the replies' order; and
  the mean bill can rise between a grader's hold and its call's admission. Root: an ask is held whole, once, in the
  reads' order. **Re-test:** two graders near a cap, replies landing in either order, refuse the same ask.
- **A relaunch reserves too little on a cycle with earlier spend** (cl1, 12-24): `money_admit.py::_reserve` holds at most
  the coupon's room, while the cycle's book counts its earlier draw against that hold: $1 coupon, $0.30 drawn, relaunched
  at $0.90 can send $0.40 where $0.60 is left. Root: the reserve is laid past what the cycle drew, as
  `admission.py::_reserves` does. **Re-test:** the same relaunch reserves $0.90 or more.
- **A cell sent again after a billed 5xx files its last answer's tokens alone** (jk1, 12-24), where the book has both. Root:
  a row's spend is what its sends booked. **Re-test:** such a row's cost is the book's.
- **A judge a DSPy metric sets by its own `dspy.context` is not metered** (jk1, 12-24). Root: a metric's calls leave through
  the door the program's do. **Re-test:** such a judge's call is a line of the book.
- **After a 422 an LLM node that never ran is filed at an estimate no price bounds** (jk1, 12-24), so its cell's cost reads
  unknown. Root: a node its reply does not name spent nothing. **Re-test:** a two-node 422 at the first files one cost.
- **The closing pass is set aside at zero for a held-out row that never went out** (jm1, 12-24): `bench/line.py::_to_send_again`
  prices a row at what it recorded, so one with no send counts $0 while the end's pass sends it; the campaign's ceiling still
  holds. Root: a row with no send is set aside at what its send would cost. **Re-test:** one held-out seat whose mint failed
  once: `reserve_usd` reads the sent seat's price, not 0.0.
- **A dbllmbench cell sent again after a stall files its last send's bill alone** (fx1, 12-24; by reading), so what the
  stalled send cost is in no row. Root: a bill is the cell's, over every send it took. **Re-test:** a cell that stalls once
  and then answers files the tokens of both sends.
- **An outer cell whose inner run's sends went unread, and that ends on a typed failure, files 0 unread sends** (fx5, 12-24):
  `infrastructure/backend.py` counts the sends it made itself, never a seat's inner ones; the book reads that seat unknown.
  Root: a cell's unread sends are its ledger's. **Re-test:** such a seat's error row states its inner run's count.
- **A lone launch holds its slot before its money is known**, where several roots started together get both in one step, so a call
  just after a start is refused as contended. Root: every launch asks slot and money at once; a fork is asked as
  waiting and takes slot, money, cut and landing in one step. All or none: while one kind keeps today's order the state and its refusal
  stay. **Re-test:** `launch_contended` has a writer.

## R17 · A served code is a type; a filed code outlives its row

Lane B · **DONE** (r17) · probe: bare `PotterError(` 0, a refusal class outside the status classes 0; no row
stands · keys: L moved once (a kept refusal is its refusal alone).

## R18 · Every file is one `KINDS` row with a decided fate; no data is migrated; a deploy waits on nothing it does not read

Lane B, last · **PARTLY** (nm1, 12-23: the steps, their homes and their proof are gone; ln10, 12-23: a landing
reads the files, not the key, and refuses run data that does not load until `land-data --reset`, the one verb that
drops run data; ln11, 12-23: a root on another landing key is refused, by the run's name, while a job holds spend on it;
bl1, 12-24: the box log is run data, so a reset lands a root v0.9.2 wrote, but one whose
bill book holds an old group's hold, which refuses by ruling until its hand edit)
· probe: fates decided, `git grep -cE '^    "(charges|grant|dataset definition|dataset
framing|dataset origin)": \{' -- docs/specs/data-root.generated.json` 5; 2 rows stand · files: `data_root.py`,
`maintenance/`, `deploy-linux/`.

- **A log's saved working copy outlives its log and its code** (dg1, 12-25): a landing keeps every pickle under
  `fold-checkpoints/`, though `read_model.py::_Trailer` states the code that wrote it, and a log removed by hand leaves
  its copy behind. Root: a cache's fate is read from what it says of itself. **Re-test:** after a landing no copy of
  other code stands, nor one whose log is gone.
- **A run in flight can load the next release's modules** (jl1, 12-24): it imports lazily through `current`, which an upgrade
  switches under it. Root: a run's process is started from its release's resolved path (`releases/<name>`), and pruning
  asks which releases run. **Re-test:** a run started before a switch imports a module first after it, from its own release.

## R37 · What a scored cell costs the one event loop is its own work, never a recomputation of what already stood

Lane B, beside R18 · **PARTLY** (mo1, 12-24: the book files an inner run's spend on its spawner's ledger as each bill
lands, so an outer round's close folds no inner ledger; sp3, 12-24: an L4 seat pairs no origin and walks no sibling; sp2, 12-23: a key's lock byte is its own hash, so `keys.lock` is never written; a book
reads its own hold tree with no job's liveness asked, and its room once per line landed; a read's bank files no
checkpoint of its own; one decision fits its field once) · 2 rows stand · keys: P, T (moved once) · files: `store/io.py`,
`store/read_model.py`, `store/wallet_store.py`, `llm/spend_book.py`, `intelligence/rasch.py`.

- **The money book's checkpoint is its whole state** (rs2, 12-24): `money_fold.py::MoneyFold` and `account_spend.py::_Bills`
  grow with the book, so each filing holds the loop about 17 µs a bill (0.68 s at 40,000 bills), once per 1/16 of new
  lines. Root: bills are filed in parts, the head naming them. **Re-test:** a filing at 40,000 bills costs what one at
  4,000 does.
- **A `derived` caller signs by hand what `read_fold` signs by the file** (rs2, 12-24): those that pass their own `sig`.
  Root: one signature, the file's. **Re-test:** no caller of `derived` passes `sig` over a file `read_fold` reads.

One process a seat, not planned, would need:

- the ceiling counted across processes: `infrastructure/backend.py::_SENDING` counts the calls out, and
  `store/root.py::SendPacings` paces the sends, per process, so four seats would send four ceilings' worth;
- a seat's pause, spawner and hold handed over by its job's lines: today its task's copied `RunScope` carries them.

## R39 · What leaves the machine is switched on by name, never by a leftover

Lane B, beside R18 · **PARTLY** (tv1, 12-24: `Settings.TRACE_VIEWERS` alone sends a trace, a key or an address nothing)
· probe: `git grep -c "def configured" -- promptpotter/infrastructure/projections/trace_viewers.py` is nothing; one row
stands · keys: none · files: `infrastructure/projections/trace_sender.py`, `run_trace.py`, `domain/dataset_source.py`.

- **A trace carries the rows of a dataset that may not be passed on** (tv1, 12-24). `run_trace.py::traces_of` puts a
  cell's query, expected answer and reply, and every rendered optimizer prompt, on its spans whatever dataset they are
  of, and no field of a definition states a licence: only prose in some `research/datasets/*/README.md` does, and
  `trec-coarse-8b`'s says none is given. Root: a definition declares whether its rows may be passed on, unstated
  meaning no, and `traces_of` leaves row text out by it. Needs: the operator's word on the field and on each shipped
  dataset; the declaration read per ledger, so an L4 inner run's rows follow the inner dataset's; which prompts embed
  rows (a cell's query, an optimizer call's `messages` and `template_fields`); and the trace saying what was left out.
  **Re-test:** `git grep -niE "licen[cs]e" -- promptpotter/domain/dataset_source.py` names a field.

## R23 · One `Resolution` reads a run: its scorer's proof, its route roster, its served graph, its laid leaves

Lane C, first · **PARTLY** · probe: the check's probe, run directly in an empty home, prints 9 `short` lines (all
`termnorm`); 2 rows stand · next: the backend's repo ships its schema · keys: none (moved none) · files: `connectors/protocol.py::serves_pipeline`,
`pipeline_resolve.py::served_pipeline`, `scripts/gatehouse/definitions_open.py`.

- **A shipped definition whose graph is not its own opens only to its config** (#100 desk proof, 12-09; its L4 half
  closed by r23e): the gate's `definitions-open` opens a `serves_pipeline` connector's definition to its config
  alone (9, all `termnorm`): its graph is its backend's, read live from `GET /pipeline`, unknown offline, never a
  stand-in or a recording kept here. Root: a serving connector ships the schema it serves; the schema lives in the
  backend's repo, so this tree cannot close it alone. **Re-test:** the check's probe
  (`definitions_open.py::_PROBE`, run directly in an empty home: `gate.py --only` answers from the leg store and
  prints nothing) prints no `short` line.
- **A call key the backend never sends is taken in silence**: `route_order` on a node TermNorm runs is in no request it
  makes, yet a definition may lay it and `domain/pipeline_overlay.py::pin_default_routes` lays each model's default host
  as one, so a cell is keyed by a host that did not have to answer it. Root: a connector states the call keys it sends;
  the default pin and a start both read that statement, and a start laying another is refused, naming `max_price`.
  **Re-test:** a `termnorm` start with `route_order` on its node is accepted.

## R21 · One typed node document, parsed layer by layer; knobs are a view on it

Lane C, after R23 · **PARTLY** (read end to end 12-25, the rows below) (r21e, 12-21; the read half, `10ea7c5f6`; the typed node document, r21) · probe:
`git grep -c "dict\[str, Any\]" -- promptpotter` 461 / 122 files; the nested bags (`git grep -hE
"(dict|Mapping)\[str, (dict|Mapping)\[str, (Any|object)\]\]" -- promptpotter`) 93 lines · keys: L + P ·
files: `optimizer_manifest.py`, `llm/model_catalogue.py`, `potter/dispatch/schemas.py` · r21b (12-17): an arm is
its own layer (`outer_arm`), the selection refuses it as the optimizer's, an operator's refusal at a seat stops the
outer and its job's END line files it · r21c (12-18): a measured pass carries its arm's author to the seat, a seat's
door judges and resolves its arm once and its beat reads the line the door laid, `select_optimizer` reads
`OptimizationConfig` whole · r21d (12-18): install files are read by the home their caller's `Root` holds, and a call
key meets its model's stated range at selection, at the arms gate and on a target node · r21e (12-21): a key a
node does not offer and a value off its type are refused once, at the child's door, before either is laid · 0 rows.

- **One tunable is five maps in the file, three row types and six derived maps** (`pipeline_schema.py`: `NodeOptimizerBlock`,
  `ParamFacts`, `NodeParam`, `NodeConfigParam`, `PipelineNode`). The served wire keeps its layout; the parse makes rows. **Re-test:** the
  types that hold one parameter's description.
- **One optimizer node is five parallel maps in `ManifestSelection`**, the campaign's edit going through JSON to be a cache key.
  **Re-test:** the maps keyed by a node's name there.

## R10 · An optimizer is a manifest of library members; a plugin completes every registry

Lane C, after R21 · **PARTLY** (the `rewrite` kind and workspace folders landed; r10, 12-16: every member runs
under its row's name, a race is three entries of one `Race`; r10b, 12-16: a node's reply schema is its member's, a
member row states no `type`, a connector states its recipe's keys; r10d, 12-16: a layout is its member class's
`layout_spec`, so a renamed row renders and is steered by its own layout, judged by h10c's `potter/renamed-rows`;
r10c, 12-16: a reply's kind is filed with its line and its member registers the shape, with what each call was
offered; r10e, 12-17: a lever states its wire schema where its member declares it, the outer is offered it off the
target node, and every proposal is judged by the seat's own selection before a cell, judged by h10d's
`potter/l4-renamed-rows`; r10f, 12-17: a reply is banked once its kind accepts it, a round's audit holds every call
by its id, every arm names the reply items it was built from, and a rename's refusal is worded once per lever) · 3 rows stand · probe:
`git grep -cE "optimizer_contract\.Proposer\)" -- promptpotter` 7 / 4 files (`Proposer` subclasses) · keys: L + T +
P + B (every shipped manifest is rewritten; potter's own node names move) · files: `optimizer_manifest.py`,
`optimizers/*`, `assets/optimizers/*/pipeline.yaml`, `landing.py::complete_registries`.

- **The bundled price list states no model's output ceiling** (ld1, 12-24): it was cut before
  `pricing.py::Rate.max_output_tokens`. A refresh through `pricing.py::_strip_upstream` fills it and moves about 180
  prices with it, so it is a landing of its own. **Re-test:** the bundled list names `max_output_tokens` more than once.
- **A CAPO block under the election's floor elects nothing, unsaid** (lg1, 12-24): a field no larger than its population
  settles after one block, so a block smaller than `elimination_n_min` leaves every arm short of the `coverage_floor` of
  `runner/measure.py::measure_population` and no round can crown. Shipped values (30, floor 6) do not reach it. Root: a race's
  first settling is never below the floor its election reads. **Re-test:** CAPO with a five-cell block and the floor at 6
  is refused at Start or can crown.
- **A CAPO race whose rows are fixed at its start never cuts** (ln25, 12-24): under `arm_gate: author` with `rows=initial`
  the run starts, and no arm is ever stopped early. It is not refused, since the leg `capo/worse-arm` runs that very start.
  Root: a race that can cut nothing says so at Start. **Re-test:** such a start is refused, or its race stops a worse arm.
- **The race that decides on every returned answer stands beside the one that decides in step** (`row_policy.py`, `race_protocol.py`, about
  240 lines); no shipped optimizer uses it. The ablation in `roadmap.md` § The right winner reads it: it goes with that answer.
  **Re-test:** a shipped manifest states `dispatch: rolling`.

## R19 · An identity names what was measured or decided, never bytes, mtimes, a control or a monitor

Lane C · **DONE** (l4w1b, 12-23: an outer row's key holds no label, and a resume refuses a row its panel no longer holds; r19e, 12-23: a paused round is keyed by what was decided, never a digest of a round's record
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

Lane C, after R10 · **PARTLY** (lv1, 12-23: a row's `optimizer.param_keys` lists its levers; lv2, 12-23: its menu is one read, served and enforced; ln12, 12-23: a narrowing names a declared node; a treatment leaves out a knob
at its code default; potter's row levers are
`paired_election.{crown, next_parent}`, `pobb.{epsilon, stops_on}` and
`l1_generate.{transcript_rounds, transcript_chars}`) · next: w97c · probe: `git grep -c "outer_levers" --
promptpotter` 0 · 6 rows · keys: L (moved), T, P, B (moved) · A root of its own: R10 owns which members run and R19 what an
identity hashes; neither says which settings an outer arm may write, nor what an arm that writes one must still prove.

- **No spend knob is a lever** (`adaptive_queue.sp_budget_round`, `l1_generate.{n_variants, recombine}`,
  `mating.offspring`). Not until L4 is read per dollar. **Re-test:** no shipped row's `param_keys` names one.
- **The behaviour key has two halves**: a knob's field, and the branch that reads it at a new value. Root: new
  behaviour ships as a new member, picked by the row, in a file the roster does not reach (R19's successor, its own
  chain). **Re-test:** a new value on a potter knob, with its branch, moves potter's fingerprint in
  `behaviour_keys.json`.
- **Structure with no lever:** NPO's point has no knob. **Re-test:** no row of a shipped manifest states one.
- **L2 cannot steer the window or the fidelity within a run** (w97, 12-23; chain w97c). Root: a layer's steer reaches the
  transcript knobs. Re-keys all five built-ins, owes a clause of `l2_context/1`. **Re-test:** an L2 reply
  laying `transcript_rounds` reaches the next round's L1.
- **No read says how far a candidate overlaps the gold answers** (w97, 12-23; chain ov1): owed for every optimizer
  before the paid comparison of curated and raw transcripts. Root: a served reading. **Re-test:** a round serves it.
- **Two transcript windows no knob reads** (w97, 12-23): an ancestor's run on a row the parent also misses (needs
  `compose.py::select`'s row text keyed by run), and a hit's run at any window. Root: the window names whose runs it
  reads. **Re-test:** a value of the window shows each.

## R35 · A campaign is one root's tree; the roots filed under one name share a `campaign_name`

Lane C · **PARTLY** (cmp2a2, 12-23: membership in a root's id, alike checked by two lists, a replicate numbered by
counting members, two origins on one side and a search fact apart read as `differs` are gone; cmp2b, 12-23: a start
and an edit are a campaign's two writers, so a root started apart joins in place, a copy re-types nothing, one act
starts roots of several origins, a comparison with no held-out rows says so, every door starts a named
campaign, a named start is refused as unrunnable before its job, and joined roots are one sidebar row; cmp2c, 12-23:
the head-to-head command, its payloads, plan, price read and check-in step are a start's roots, at every door; cm1,
12-24: a guard member states what it compares on, and a larger bench keeps the demo pool; hp1, 12-24: a start lays a seed as it lays a split; r35, 12-24: the set is `campaign_name` everywhere and `into` where
an act joins it, `campaign_id` stays a tree's address (`decisions.md` § 0009), and a start that joins names its root) ·
probe: `git grep -nE "\bcampaigns?: (RootName|str|Collection\[str\])" -- promptpotter/application/command_reading.py
promptpotter/application/commands promptpotter/application/evidence promptpotter/application/initialization
promptpotter/domain/command_events.py promptpotter/domain/command_payloads.py
promptpotter/infrastructure/store/campaign_store.py promptpotter/infrastructure/store/command_log.py` prints nothing ·
keys: L. Roots never share a directory, so joining, leaving and copying move no file and no measured row.

- **A lone root copied out of a comparison stands on its source's whole declaration** (fx13, 12-25; by reading):
  `launching.py::_roots_asked` and `mint.py::root_lay` read a single `from_` root as a copy, so what the act types for
  every root is not under it. Root: what a start types lies under each of its roots, one or many. **Re-test:** one root
  started from a comparison's address with a knob typed for the whole start runs that knob.
- **A comparison serves a field no screen reads** (hp1, 12-24): `HeadToHeadRow.purpose`, which `decisions.md` § 0009
  asks of every reading. Root: a served fact has the reader who acts on it. **Re-test:** it is read under `webapp/`, or
  is gone.

## R36 · An outer cell's transcript is its solver's trace, and that solver is an optimizer

Lane C, beside R33 · **DONE** (op1, 12-23) · probe: `git grep -cE "CLAIM_CAP|_steer" --
promptpotter/application/inner/transcript.py` 0; no row stands · keys: none · R33 says which settings an outer arm may
write; this says what the outer reads of the run they made.

## R22 · A bench read is one type; the origin panel is a monitor that keys nothing

Lane C, after R19 · **PARTLY** (read end to end 12-25, the rows below) (bn1, 12-24: the origin's round files the panel) · probe: `git grep -cE "session\.bound_resolution, launch=|COLUMN_GRADE" -- promptpotter` is 0;
1 row stands · keys: L (`bench_scored`), moved once; the standing serves the origin panel's pair,
which prices the climb (`run_standing.py::_climb`). Operator, 12-17: every best-line member is
bought the panel cells it lacks, billed to the run, so winners read 1-to-1 (`runner/measure.py::measure_overlap`).

- **One held-out grade goes through about 14 forms** (`bench/line.py`, `domain/bench.py`): "read or not" and "paired or not" split
  every stage into twin types, and `_Standing` repeats `_BenchScore`'s fields. Root: one reading with an optional pair and an optional
  reason why there is none, one validator keeping a number without its pair impossible. **Re-test:** count the types that hold
  a held-out mean.

## R27 · Potter's wire is declared: every list bounded, every dataset- or reply-derived string fenced, one vocabulary in code and prompt

Lane C, after R22 · **PARTLY** (pw1 and ln17, 12-24) · probes: the import of `dispatch/schemas.py` and `l1_wire_schema.py` (`gate.py --only schema-builds`; 0 unbounded lists sent), `tests/rules/test_fence.py::test_a_row_holding_the_fence_tags_stays_inside_its_one_fence`
(0 bare), `tests/rules/test_potter_schemas.py::test_a_reply_whose_prose_holds_a_role_or_fence_tag_fails_its_parse_as_injected_markup`,
`git grep -c "slot" -- promptpotter/assets/optimizers/potter/pipeline.yaml` is 0 (capo's two `member_data.slots` are R10's); 2 rows stand · keys: P, moved once per
link 1 to 4, each paid proof the lander's (a bound ends a loop only where the host's decoder enforces the schema) ·
files: `potter/dispatch/`, `potter/l1.py`, `potter/validators.py`, `assets/optimizers/potter/pipeline.yaml`,
`bench/cycle.py`. The heading stands while [`roadmap.md`](roadmap.md) cites it. The root holds what the critique and L1 are
shown too: the round as measured, whole enough to act on, one name for each arm (cv1, 12-23), the solver's reply form and
each failing row as the solver met it (cv2, 12-24).

- **Potter's escalation line states a rule that no longer holds** (ln23, 12-24): `panels.py::_r_escalation_panel` says "an
  empty citation is rejected" at a tight budget and "permitted" at the others, where no edit is dropped for its quote.
  Root: the line says what the round does with a quote. It is prompt text, so it moves with a tested prompt (key P).
  **Re-test:** `git grep -n "empty citation" -- promptpotter/application/optimizers/potter` holds no line.
- **Keyed texts say "parent" for the candidate last crowned** (fx1, 12-24): the cut reasons of `optimizers/race.py`, and
  sentences of `optimizers/row_policy.py`, `domain/ruler.py` and `domain/arms.py`, where the page and the terminal say
  "adopted". Root: one name for each arm. Each is stored or keys an optimizer, so they move together (key B). **Re-test:**
  `git grep -n "vs parent\|against the parent" -- promptpotter/application/optimizers/race.py promptpotter/domain/ruler.py` holds no line.

## R28 · A matcher declares its contract and refuses a gold outside it

Lane C, beside R27 · **PARTLY** · probe: `tests/rules/test_matchers.py`,
0 matchers failing; 4 rows stand · keys: a matcher's verdicts move only with its `Function.revision`, which is in the
grader's id and the L4 cell key (T, moved once for `em_match`, `gsm8k_match`, `aime_match`) · files:
`scoring/formula/matchers.py`. The heading stands while `induced-judge.md` cites it.

- **The start check does not see a gold one field of a reply is matched against** (rt1, 12-24): `compiler.py::_target_rows`
  reads a contract off a call on `predicted` or on the gold alone, so `em_match(field(predicted, "label"), ground_truth)`
  states none, and a gold it cannot grade is found cell by cell. Counted as it is, the row would also ask the whole reply
  for its form. Root: the gold a contract grades and the form it asks are read apart. **Re-test:** a bank holding a bare
  article as its gold is refused at Start by row under that text.
- **A part grading one field files the whole reply's span and form** (rt1, 12-24; by reading): `compiler.py` picks the span
  reader by the row's name, not its argument. Root: a reading is of the text its function was handed. **Re-test:**
  `em_match(field(predicted, "label"), field(ground_truth, "label"))` files a span inside that field.
- **A lone model's one answer is graded as a ranking** (dg1, 12-25): `fitness_fold.py::cell_record` binds `node_rankings`
  for every node in the ranker's role, so `node_recall` of a single model is an exact match of its answer under a
  retrieval name, though `matchers.py::backend_rank` refuses that list of one. Root: one rule says what is a ranking.
  **Re-test:** a chain of one model binds no `node_rankings`.

## R32 · A campaign's evaluator is one map of named expressions over the run's record; a reader keeps only its choice; every key reads its parts' closure ids

Lane C, after R21 · **PARTLY** (B1: b1b2 + b1b3, 12-22: the scorer, the grade, the origin's lock, the function
row, a cell's eight name owners and the graded field's channel are gone; a part's id is what it says; the landing
drops nothing; e2b, 12-23: potter's crown, the race's stops and what an election elects on are texts of the map; lb1, 12-23: on a closed label set the answer is
the one label a reply commits, and its form is judged by that; ev3, 12-24: one reader of a graded level, the terminal's
columns named by their part, one ability fit a look; ev2, 12-24: a definition states its fixed answers, a check-in
proposes its `fitness` part; gt2, 12-24: legs read a halted L4 seat and a part over several folds) · probes, in `promptpotter/**/*.py`:
P-scorer `"\bScorer\b|compile_scorer|ScoringSpec|split_scoring_block|parse_dials|origin_anchors|scoring_lock|DraftCriterion|scorer_id"` 0 ·
P-grade `"fitness_unit|two_valued|\bRowGrade\b|\bCellGrade\b|ROW_GRADES\b|cell_formula|is_hit\b"` 41, all `two_valued` (B2, C2) ·
P-kinds `"\bMATCHERS\b|\bMatcher\b|matcher_of|\bJUDGES\b|\bJudge\b|JudgeSpec|judge_instrument|JUDGE_INSTRUMENT_KEY|CELL_TERMS|cell_terms\b"` 3, each the word `Judge` (a grader's line, a usage kind's label) ·
P-readers `"graded_response|class CrowningBar|BENCH_COLUMNS|scoreboard_rank_key"` 0 ·
keys: L, T, P, B · files: `domain/evaluator.py`, `scoring/formula/`, `optimizers/race.py` · next: C1, C2.
The language holds no area under a curve and no spread over a family of lifts (ev4, 12-24): a curve is a fact of a
finished run, read once with its error (`bench/line.py::read_curve`) and handed to a text as the term `held_out_lift`.
The closed-set reading takes 6 of 8,051 hits wrongly (rt1, 12-24: four replies cut at their ceiling, two that list
every option and end on the right one) and stands by design: a rule for either would read prose.

- **A connector's terms have no `on_error` statement of their own** (E1 landing, 12-23): an errored cell's measured
  report is read where the optimizer grades it. Root: it is read where the connector measures it. **Re-test:** a
  connector term on an errored cell states its own error value.
- **A check-in offers `fitness` alone for a gold that is an object** (je1, 12-24): `datasets/draft_build.py::row_proposals`
  leaves out the `fields` part, so potter is not told which field a reply missed. Root: a gold's shape proposes every part
  it can grade. **Re-test:** a check-in over an object gold proposes `fields` beside `fitness`.
- **A formula's proof on a reply is skipped in two cases** (jf1, 12-24): where no bank is held, and for a part that waits on a
  `rows=origin` value, so either can first fail at a paid cell. Root: a text is proven on the shape its rows will have.
  **Re-test:** such a part reading a field no reply holds is refused before a cell is bought.
- **Potter's prompt names a role, not its part** (C1; the terminal's and the export's columns closed by ev3, the
  webapp's labels by ev4, 12-24): `panels.py` (`, composite {…} vs`) prints the role's word. Root: it prints the part
  `graded_parts` gives the role. It is text a model is sent, so it waits for a tested prompt. **Re-test:**
  `git grep -nE ", composite \{" -- promptpotter/application/optimizers/potter` is empty.
- **The terminal's pass lines name a role, not its part** (ev4, 12-24): `ansi.py` prints "composite" and the reading's
  headline. Root: the pass record carries the part it was graded by. **Re-test:** a pass graded by a part named `f1`
  prints `f1`.
- **A pass outside a round is graded on today's replies** (rg1, 12-24): `bench/held_out.py`, `runner/measure.py` and
  `scoring/closed_rounds.py` grade on what the reply store holds now, so a grader's reply landing later moves their
  re-read. Root: every close files the asks it lacked, as a round's does (`RoundClosedRecord.unanswered`). **Re-test:** a
  held-out pass with one failed ask reads the same after that reply lands.
- **A grader's reply landing inside a round can move a live race's decision** (rg1, 12-24; by reading, not reproduced).
  Root: a race reads a reply at its cell's turn, never as it lands. **Re-test:** a lagging grader's leg decides as one
  whose replies come at once.
- **A comparison reads a fork through its root's evaluator** (jp1, 12-24): `evidence/head_to_head.py` and
  `evidence/read.py::_Located.graded` resolve `campaign.root_cycle`, so a campaign whose live line is a fork under another
  evaluator is compared on its root's. Root: it is decided which cycle speaks for a campaign (today the origin is read on
  the root, the bench on the live line), each reading takes that cycle's evaluator, and two lines that differ refuse as
  `log_criteria_differ` does. **Re-test:** such a campaign compares under its fork's evaluator, or is refused.

## R29 · The offline world owns its clock and order and has a door for every fact; no test seats a record by hand

Lane D · **PARTLY** (a cut lands at a named cell, `scripts/offline_run.py::CellAt`; an operator's worse arm and a home the
released engine wrote are legs, by lg1, 12-24) · probe:
`git grep -cE 'append\([^)]*RunPhaseRecord\(state=Running\(\)\)|append\([^)]*StandingBudgetRecord\(|setattr\(loop, "execute_round"' -- tests/edges`
0; 2 rows stand · keys: B (`WORLD` bumps once per landing that needs it) · files: `scripts/offline_world.py`,
`offline_run.py`, `tests/world.py`. Its readings: [`gate-readings.md`](../operations/gate-readings.md). A state no leg
reaches is written only where its break would lose something in silence.

- **No leg runs a grader that lags, fails late or nears a cap** (rg1, 12-24): two graders near a cap; a race whose grader
  lags; a failed ask whose reply lands after the close; a yes/no grader under GEPA and under potter. Root: the world's
  grader answers when a leg says, as its cells do. **Re-test:** each is a leg, or is dropped by name with its reason.
- **No leg lays a `max_price`** (lc1, 12-24), so a hold that stops reading the laid cap stays green. Root: the world has a
  door for every fact a hold reads. **Re-test:** with `Connector.price_capped_on` empty, `offline-run` is red.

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
captured `ByCallIdentity` row, each `run_one` knob lays itself, by r30j links 1-10,
12-17; equals-main reads every campaign a root holds, a derived hash is named by its record, a replay's verdicts, a
manual launch's bench and a live set-aside are rules, by r30k, 12-17; a served stamp ranks by its root, by r29c2,
12-18; a check says what it left, a leg's logs are parsed once and a clamped cap is a leg's, by gt1, 12-24; a leg's process ends with its leg,
three processes judge the roots and a base is any commit, by gt2, 12-24) ·
probe: `complexity_ledger.py` rows `test_lines` and `test_facts`; 2 rows stand · keys: none ·
files: `tests/`,
`webapp/**/__tests__/`, `scripts/gatehouse/`, `complexity_ledger.py`. Its readings (pytest's wall, the children's
cold import, vitest's start, r30f's tier walls): [`gate-readings.md`](../operations/gate-readings.md).

- **A leg's kill at its bound is unread on Windows** (p1 landing, 12-23; every wait bounded by p2, 12-23): a leg is
  one process; `potter/gate-lost` starts another, the launch it means to lose, which ends at its stdin's end
  (`scripts/offline_run.py::lost_launch`), and `potter/upgraded` the released engine's, ended at a bound of its own
  short of the leg's (`scripts/offline_run.py::released_home`); read on Linux alone (12-24). Root: a leg's state dies with its leg.
  **Re-test:** on Windows, a leg hung past its bound fails by name and leaves no process of its own alive.

## R20 · The environment, the home and the install's public host are read once, at the edge

Lane D · **DONE** · probe: `git grep -cE 'install_datasets_root\(\)|research_datasets_root\(\)|[^.A-Za-z_]Root\([a-z]|Root\.from_env\(\)|os\.environ\.get\(|allowed_hosts=\[urlsplit' -- promptpotter ':!promptpotter/config' ':!promptpotter/infrastructure/store/root.py' ':!promptpotter/application/maintenance/landing.py'`
0 lines; 0 rows stand · keys: none · files: `store/root.py`, `store/stores.py`, `store/dataset_access.py`,
`datasets/authored.py`, `application/worker.py`, `cli/main.py`. Each process door opens its `Root` once
(`landing.py::entry_root`), which carries the install's tiers. The heading stands while
[`gate-readings.md`](../operations/gate-readings.md) cites it.

## R25 · A served value is its aggregate plus the live round; a checkpoint is written by a writer

Lane D · **DONE** · probe: `git grep -cE "self\._file\(\)|version = stable_hash\(|line_retired\(|iter_family_cycles\(|rmtree_robust\(kept\)"
-- promptpotter/infrastructure/store/read_model.py promptpotter/application/served_dashboard.py
promptpotter/application/read_params.py promptpotter/infrastructure/store/io.py` 2 lines (`LedgerIndex.land`'s and
`_CheckpointedTail.ready`'s, each an append's); 0 rows stand · keys: none · files: `domain/cycle_state.py`, `family_ray_queries.py`. Its readings (a re-score that
disagrees, a cold dashboard read's race, a cold read's unpickling): [`gate-readings.md`](../operations/gate-readings.md).
The heading stands while R24 cites it.

## R24 · One wire model per subject; a surface words nothing; a served field has a reader

Lane D, after R25 (its offers after R01, its record-backed rows after R13) · **PARTLY** (r24e, 12-16: the event
stream resumes on a cursor, the fork and start previews serve the press, the descent notes are served; r24f,
12-16: every rate, price, token count, duration and fitness a person reads is worded once by the server, and every
served field has a reader; r24f-2, 12-17: a run's spend is one served sentence every surface reads; r24h, 12-17: a
narrowing states only what differs from the layer it is laid over, and the word heading a spend figure or a facet
is served; r24g, 12-23: a cycle is named by its served address on every read and command; r24k, r24i, r24l, 12-23: a
read is a row that names what it folds, asked at its address, and its answer says so; ln10, 12-23: a stream's cursor is
`since` alone; wm1, 12-24: evidence, `verify` and the command log take that address too; wr1, 12-24: a draft is one held object, a
leaf's kind and each heading are served, an untouched menu narrows nothing; wr2, 12-24: the terminal, the machine and
the install print served lines, a check-in's among them) · probe: `complexity_ledger.py`'s `p_served` 3 (survivors
`BenchPass`/`NoiseFloorPass`/`VerifyPass.measured_datasets`: no owner; a decision reads them) and
`p_unread_fields` 1 (`CouponGrant.granted_at`: a survivor keeps its shape); `git ls-files webapp/lib/derivations` 25 files ·
keys: none · files: `views/`, `read_params.py`, `evidence/subjects.py`, `webapp/components/{candidates,ingest}` ·
needs: nothing; both forks are decided ([`roadmap.md`](roadmap.md) § Forks left to the operator).
- **A prompt still formats fitness by hand** (x20-onetext, 12-03; the terminal's half closed by ev4, 12-24):
  `shared/composite.py` (read by potter's `panels.py` alone) and `optimizers/levi/members.py` print it at `:.4f`,
  where every surface prints `level_text(.., "score")`. Root: the score unit's format sits below `domain/`. It is
  text a model is sent, so it waits for a tested prompt. **Re-test:** `git grep -nE ':\.4f' -- promptpotter` names
  neither file.
- **Three visible windows on plain HTTP stall** (wk2, 12-24): each holds two streams, the feed and its cycle's tail, and a
  browser opens six connections a host, so a read in the third waits and the fourth does not load. Root: a page holds one
  stream, the feed carrying the viewed cycle's tail. **Re-test:** four windows side by side each load and move.
- **The check-in's page keeps its own copy of the served draft and lags behind it**: an edit clears the last turn's proposals on the
  server, and the page keeps them with a live Apply until a reload. Root: the page draws the served draft. The operator
  decides whether an edit clears only the proposal it answers. **Re-test:** two proposals, apply one, reload.
- **A press is named twice, and Stop is written in two files** (`webapp`). **Re-test:** the files that send `pause` and then `cancel`.

## R40 · A candidate is served as one reading, whole when made, under one address

Lane D, first · **OPEN** · probe: the five fields of `ArmReading` one served answer leaves null and another fills (5) · keys: none · files: `domain/arm_reading.py`,
`served_dashboard.py`, `views/render/export.py`, `webapp/lib/api/`.

A candidate's reading has one constructor and five later steps that fill it; no two doors run the same ones, so a null
means both "unknown" and "not read here", and the browser keeps nine small records of "which candidate". Two lines why it
is no row of R24: R24 counts fields nobody reads; this is one subject in several half-filled copies, and R24's probe reads
zero while it stands.

- **The export says a candidate's bill was not taken where the dashboard shows it**: `arm_reading.py::ArmReading.of` sets
  `spend`, `launches_unreplayed`, `verify`, `bench` and `on_origin_panel` to null; `views/render/export.py::candidate_records`
  writes the tree's reading, which never fills `spend`. Root: the five fields live on the one served arm, built by one function
  the dashboard, the round pane and the export call. **Re-test:** the export of a run with bills has `spend` null in
  `evidence/candidates.jsonl`.
- **The dashboard's answer carries every closed candidate twice** (`line`, and `rounds[].candidates` it is built from:
  `served_dashboard.py`), and the browser stores and merges both (`webapp/lib/api/reads.ts`), `useVerify.ts` reading half of
  each. **Re-test:** one answer holds one candidate's reading under two keys.
- **The browser names a candidate in nine records** with converters between them, because some answers name it by round, key and
  label alone. Root: every served candidate carries its address. **Re-test:** count the types in `webapp/lib` holding
  `round` and `key` and no address.

## R41 · A campaign's configuration is one document, and every change to it is one kind of patch

Lane C, after R21 · **OPEN** · probe: the types a change of `optimization` can be sent in (6) · keys: L, T · files: `domain/campaign_config.py`,
`domain/launch_ask.py`, `application/initialization/mint.py`.

`CampaignConfig` is one document with one fold, but a mint, a comparison's root, a fork and a check-in edit each state a change in
their own types and words, with translators between them. Two lines why it is no row of R21: R21 is one node's call, which holds;
this is the document around it.

- **Four vocabularies for one change**: `ConfigOverrides`, `OptimizationOverrides`, `ConfigEdit`, `OptimizationLayer`, `SplitLayer`,
  `RootPatch`, and the translators `mint.py::typed_shares`, `root_lay`, `campaign_config.py::LaidSpan`. Root: each files a
  `CampaignLayer`. Reopens f57e41520's decision to file a fork's ask as asked: **the operator decides**. A start's `null` clears only
  what a candidate or an earlier start set, so the starts keep a fold of their own. **Re-test:** count the types a patch of
  `optimization` can be sent in.
- **A dataset's value has two homes**: its `config` is laid into the served pipeline and filed beside it. Seen on a made-up
  pipeline (12-25): an optimizer clears `temperature`, the request sends none, and the app reports the dataset's value; a
  grandchild proposing that value is dropped as no change. Root: the dataset's `config` is the first layer of what is laid and no part of
  the filed declaration. **Re-test:** that pipeline. A person's pick on an upload is filed as the dataset's too, so a free account
  that types a model runs on the tier's first one, and only the row's source says so (12-26).
- **An upload's file states no model** (12-26): its connector's template is laid under it at every read, so a release that moves
  the template's model moves every stored upload, onto one its own stored menu lacks. Root: Start writes the model it
  resolved. **Re-test:** an upload started before such a release answers on the model it was started with.
- **A setting emptied on the page comes back** (12-26): the page sends `null`, which `domain/pipeline_params.py::NodeCall` drops
  before the fold that reads it as "clear", and `--set <node>.<key>=null` lays the word `'null'`. Root: an edit is a patch, never
  a finished call. **Re-test:** set a draft's thinking level, then empty it.
- **A draft cannot name its optimizer's model** (12-26): `call_target` is no field of `OptimizationOverrides`; a named dataset's
  file takes it, and a draft moves it node by node. Same root; the operator decides whether the page offers it.
  **Re-test:** `--set config.optimization.call_target.model=<id>` on an upload.
- **A model named by a dataset keeps the host its family file pinned for another model** (latent: no shipped file states
  `route_order`), where a campaign's change of model drops the host. Same root. **Re-test:** a family file with a model and a host, a
  dataset file with another model.
- **A node setting typed for a whole start is dropped without a word where the start names an optimizer no root runs**
  (`mint.py::typed_shares`). Same root: one patch, one refusal. **Re-test:** such a start.

## R42 · A model call is finished once, and one menu says which models may make it

Lane C, after R21 · **OPEN** (three independent readings, 12-26) · probe: shipped files keeping a menu of models by hand (`git grep
-lE "^(available_models|optimizer_models):" -- promptpotter/assets`) 6 · keys: T, L · files:
`application/optimizer_manifest.py`, `application/bench/llm_call.py`, `application/pipeline_resolve.py`, `application/free_tier.py`,
`domain/evaluator.py`, `infrastructure/llm/model_catalogue.py`.

Four seats call a model: the answering node, the optimizer, a judge and the check-in. The model, its thinking level, its
hosts and its price limit are finished at one place for the answering node alone. Two lines why it is no row of R21 or R23: those hold
one node's document and the reader of one run; this is the call every seat makes, and the list it is picked from.

- **Each optimizer keeps its own menu of models**: `available_models` in four manifests, beside `free_tier.yaml` and L4's
  family file. CAPO, GEPA and LEVI do not list the model they run by default, and a free account's page offers optimizer models
  its Start refuses. Root: one menu of models, each with its levels, read by the page, the search and Start. **Re-test:** the
  files of the probe.
- **An optimizer's call is finished as it is sent**: `bench/llm_call.py` lays the default host and the determinism clamp, so the
  setup page and the checks read a temperature of 0.4 where L4's inner runs send 0, and a default host moved in the catalogue
  leaves the treatment as it was. `Resolution.routes` and `optimizer_manifest.py::_refuse_stated_range_breaches` spell the clamp again, and
  the thinking level costs a second selection (`_chosen`). Root: selection returns the call as sent, and every seat's calls are one
  roster. **Re-test:** `bench/llm_call.py::_merged_config` lays the draw's seed alone.
- **A judge's call is a second type** (`domain/evaluator.py::GraderCall`): it states no level and no host, and no floor is asked of
  it. The four shipped graders ask `gpt-oss-120b` for 1,024 tokens, which the same call on a node is refused at (its floor is 8,000): one of
  the two is wrong, unmeasured. On the box's key a free account can run no judge. Root: a `NodeCall` in that roster. **Re-test:**
  `git grep -c "class GraderCall" -- promptpotter`.
- **A level its model does not offer is taken** (`medium` on `deepseek-v4.1-flash-1214`, or any word): the page marks it inert,
  `preflight.py::refuse_below_reasoning_floor` knows the measured refusals alone, and a draft asks fewer checks than the mint. Root: both
  ask the offered levels. **Re-test:** a draft with thinking `banana` is refused.
- **A host's own catalogue row drops what the shipped row measured**: `model_catalogue.py::_laid` replaces a section whole, so a row
  that only moves MiniMax's host forgets that the model refuses `none`. Root: laid key by key. **Re-test:** that row.
- **A host that answers badly is kept out by its price alone**: DekaLLM and Pareto Inference never close `l1_generate`'s list on
  DeepSeek V4.1 flash, and a lower price there lets them in as a fallback. Root: the row names the hosts never to use, and the send
  carries it. **Re-test:** `model_catalogue.yaml` states one.

## Nits

`file` · grep or symbol, today's count → target. No prose; the chain that owns the file empties its lines.

- `promptpotter/application/commands/cycle_acts.py` · `git grep -c "def read_payload_file" -- promptpotter/application/commands`
  1 → 0: only `presentation/cli/commands/writes.py` calls it, and `layering` keeps the store's YAML reader from there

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
