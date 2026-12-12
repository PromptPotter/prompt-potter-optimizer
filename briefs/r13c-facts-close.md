# r13c-facts-close: an arm that sent nothing billed $0; no call outlives its phase; a decided walk files every launch

## House rules
**BASE:** `origin/release/next`. Every file:line, count and key below was read at tree `f57e41520` (2026-12-12):
recount every one in your census at your base. `briefs/common.md` binds you; where it differs, this brief wins.
**It differs on data:** no wipe, and here no reshape either (below).
**WAITS-ON (content checks on your base, never a sha: history may be regrouped; each false one stops you):**
- `git grep -q '"spend": None if spent is None else spent.own_bill' -- promptpotter/domain/arm_reading.py`
- `git grep -c "not phase.cancels" -- promptpotter/application/scoring/turns.py` prints 2
- `git grep -q "def file_untaken_bought" -- promptpotter/application/scoring/walk.py`
- `docs/specs/code-debt-cleanup.md` § R13 holds exactly the three rows named below
**LAND ORDER (the lander's, said so you know who is beside you):** r23e first (it appends one fact to
`tests/edges/test_inner_tasks.py`; rebase over it if it is on your base), then this chain, then r29c, which adds
`live_arm_bills_as_filed` to `tests/journeys/served_leg.py` on link 1's exact predicate (a live arm is null). r26d
runs much later and rebases over `BilledSpend`.
**Keys that move: NONE.**
- **Landing key:** unmoved. No record kind, `KINDS` row or member model changes shape (`scripts/build_specs.py::
  landing_key_table` hashes shape, never words), so you append NO step and never open `maintenance/steps.py`,
  `landing.py` or `landing_key.json`: `git diff <base>..HEAD -- promptpotter/application/maintenance` is empty, and
  a key that moved is a bug, never a regeneration. An R18 chain abreast moves that key; it is not yours.
- **The committed home** (`tests/edges/fork_mint_step_home/`, or `tests/edges/step_homes/<key>/` once the R18 chain
  moves it) holds no `untaken_bought` line (`git grep -c untaken_bought` 0 over its 14 files, run 12-12; its 10
  `"replayed"` hits are lines whose shape this chain leaves alone): no record shape moves here, so this chain
  needs none translated.
- **No behaviour key, `WORLD`, estimator key, treatment digest or cell address moves:** no file under
  `optimizers/**`, the toolkit, `variation/`, `inner/` or `domain/l4/` is yours. Three trace moves are named
  (links 2 and 3, § Proof); any other is a bug.
- **Served words move twice** (link 1: `ArmReading.spend`'s description; link 2: `UntakenBoughtRecord`'s
  docstring). Each sits in all three generated files (`docs/specs/openapi.generated.json`,
  `docs/specs/events-asyncapi.generated.json`, `webapp/lib/api/types.generated.ts`). Regenerate in the link that
  moves the words; name the served contract's key old → new if it moves.
**ROOT (R13):** a fact is filed once, on the run that made it; every state, served value and stop reason is a fold
of what was filed. Three corollaries this chain builds: a value the filed lines already determine is served,
never null; a run files every fact of its calls BEFORE it ends (a call that outlives its phase files after the
fold was read); a launch is filed by the walk that made it, whether or not its turn ever came (a kept cut's
aside: its resume files them).
**ROWS (ledger § R13 `:235–261`; three stand; titles verbatim):**
- **An L4 outer cell replayed from the archive reads its arm's spend as unknown, not a measured $0** → its
  served half CLOSES (link 1): what an arm billed in its round is a fold of its scored lines. Its other half is a
  different fact (what the replay stood in for: a replayed L4 cell files no replay part, so it meters no incurred
  ceiling) and is RE-HOMED as one row under R16, the root that owns ceilings (link 1's ledger hunk). That is the
  existing row's unbuilt half moved to its root, not a new defect: say so in the commit body and the report.
- **A crash on a connector that cannot cancel names no cell billed after it** → CLOSES (link 2).
- **An L4 outer cell cut in flight names nothing it bought, and no L4 leg presses past one** → its first clause
  is dissolved by links 2 and 3 plus a finding; its second clause CANNOT close here: it is leg coverage, and the
  row moves under R29 ("a door for every fact"), title and Re-test verbatim (link 4).
**R13 ENDS AT 0 ROWS, DONE,** said in the ledger in your last commit. Said plainly of the row that moves to R29:
its proof is ONE `Leg` row in `scripts/offline_run.py` (the `l4` family, `:309–315`, run at the press) and one
fact under `tests/journeys/`. `tests/CLAUDE.md:24` makes a walk's invariant a leg, "never a pytest stand-in", and
a pressed L4 round is several inner campaigns (the two-cell `l4_outer` run is ~1.8 s once), past an edge's 2 s.
`scripts/offline_*` is R29's and R30's, with a chain abreast: you do not commit there.
**You file NO new defect and no new fork.** The two ledger moves above are halves of existing rows re-homed under
the root that owns them. What you cannot close stops the chain on a pushed green prefix and is said in the report,
under R13.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **No paid call.** **THE BAR:**
readability first. **Model:** Opus. Every design decision is made below; where the tree contradicts one, stop on
the green prefix and say which, never redesign. **A chain that cannot make a link's fact green stops there.**

## Census (no commit). The planner's Re-tests at `f57e41520`, 12-12: repeat each
- **Row "replayed … $0", RUN** (a scratch fact on `l4_outer`, re-opened as `test_inner_tasks.py:263` does, read
  through `served_dashboard`): the replaying cycle's round 0 serves its arm `scored 2, cached 2, spend None`,
  `remainder None`, and its ledger holds 0 `token_usage` lines; the buying cycle serves the same arm
  `cached 0`, `spend` $0.00378 (its two cells' `cell_report.cost`, 0.00072 + 0.00306). Outer rows carry
  `cell_report.cost` and `.tokens` and no `step_tokens` key. Stands.
- **Row "a crash …", read (not run):** `turns.py:163` and `:169` await `land` only where the connector cannot
  cancel AND the stop is a pause or a budget stop; a walk decided earlier left its calls running (`:299`,
  `walk.end(verdict, cancel=self.cancels)` with `cancels` false); on any other stop `discard` (`:674–684`) names
  only what already returned (`walk.py:517–526`), so a call still out lands after the run ended, files its
  answer under its claim (`walk.py:238–240`) and is named by no record. Stands. Its sibling fact
  (`tests/edges/test_closed_rounds.py:81`, a cancelling connector) ran green, 2.8 s.
- **Row "cut in flight …", read (not run: no leg presses an L4 outer, which is the row):** link 4's claims.
- **The door for link 2's fact (read 12-12, not run: prove it before link 2):** a provider-credit refusal on a
  cell. `FakeBackend.faults["/matches"] = [httpx.Response(402, json={"detail": "Insufficient credits"})]`
  (`scripts/offline_world.py:788`, `:841–847`), armed from `before_answer` (`:798`) once a decided walk has a
  call out, with `lag` (`:807`) raised so that call stays out (all read and set from the test, never edited).
  - The path: `spend_book.py:120–121` reads the reply as `PROVIDER_CREDIT`; `backend.py:330–331` raises
    `FailedSendError`; `sample_measurement.py::_failed_row` makes the errored row; `walk.py:414`, `:422` raises
    `StopLoop(StopReason.PROVIDER_CREDIT)` as the row is taken; its category is `EXTERNAL`
    (`phases.py:654–657`), so `run_stop.py::budget_cut` (`:113–117`) returns None.
  - The guard: `len(backend.out) > 0` when the fault is armed.
  - `tests/edges/test_run_stop.py`'s `raised_in_round_two` is NOT a door: it patches `loop.execute_round` and
    never enters `run_walks`.
  - If this door does not reach `run_walks` with a call of a decided walk still out, stop the chain on link 1's
    pushed prefix and say what it reached.

## Link 1 [no key; served words]. An arm whose every cell was replayed billed $0
- **Wrong:** `ArmReading.served` (`domain/arm_reading.py:303–308`) serves `spend` null wherever no call line
  names the arm. The lines already say more: every scored line of the arm carries `cached`
  (`ArmSamples.cached` / `.scored`, `arm_reading.py:113–115`, off `cell_fold.py:28–30`), and a replay sends
  nothing. The run's fold knows the arm billed nothing and serves "unknown".
- **Why the fold, and not a replay line alone (two facts, two roots):**
  - What an arm BILLED in its round is this link's fact. A replay line is filed on a campaign's FIRST read of a
    cell alone (`walk.py:405–408`, `claim_price` `:163–165`), so it never was the mark of "replayed": a re-read
    arm on any connector files none and reads null the same way. The fold covers every connector.
  - What the replay STOOD IN FOR (the incurred and replay meters) is the ledger row's stated root ("the outer
    row records what its inner run billed … so a replay files its measured $0", `code-debt-cleanup.md:253`).
    It is not built here and not contradicted: it is re-homed under R16 (Ledger, below). The outer row carries
    `cell_report.cost` and `.tokens` (`domain/l4/proxies.py:66–75`, `inner/spawn.py:362`), one token total, so
    rows ALREADY BANKED cannot yield a replay part without inventing a split; a new row could carry one
    (`proxies.py:207–208` reads `result.spend`, whose buckets hold input and output,
    `spend_rollup.py:50–51`).
- **Why the fold is sound (no false zero), and where it must stay null:** every admitted send files a call line
  at its close, read or not: a send cut or raised past closes unread and still writes its part
  (`infrastructure/llm/spend_book.py:718–727`, `:738–739`, `:749–752`). The sends that file none: a completed
  one whose reply reported nothing (`spend_book.py:718–722`). Taken, its cell is scored fresh, so
  `cached < scored`; untaken or still out (cut, discarded, in flight), it is in no scored line
  (`scored` is `fold.walked`, taken cells only, `cell_fold.py:28–29`), and its walk is short. So a short or live
  walk stays null.
- **The decision (one pure def in `domain/arm_reading.py`, its only reader `served`; this predicate is the
  contract, word for word, on a closed round and a live one alike):** an arm's `spend` is
  - null where which arm paid a call is unknown (`SpendRollup.arm_unknown`), as today;
  - its bill where its round filed a call on it (`own_bill`, `spend_rollup.py:185–189`), as today, an unread
    part's floor included;
  - **the empty bill** where no call names it, its walk took every cell asked (`not samples.short`,
    `arm_reading.py:120–123`), it holds at least one scored cell, every scored cell is `cached`, and it carries
    no `verify` and no `bench` reading;
  - null otherwise (a fresh cell that filed no call reported nothing; a short or live walk may hold a send out
    or untaken whose reply filed nothing; a verify or bench pass that filed no call may have sent: unknown,
    never 0). `VerifyReading.fresh` means cells no round bought (`verification.py:119`), never "sent": do not
    read it for this.
  - `spent is None` (the round filed no call at all) takes the same rule: a wholly replayed round is the row's
    own case. `RoundRemainder` (`dashboard_rows.py:407–414`) is unchanged: null where the round filed no call.
  - `CurrentRound.served` (`dashboard_fold.py:146–149`) calls the same def: a live arm is short until its walk
    is whole, so it serves null until then.
  - The empty bill is `BilledSpend` over the empty per-kind table through its one builder
    (`spend_rollup.py:357–369`): one constructor or classmethod, no new sentence, no new field. It reads as a
    first-read replay's bill does (a replay line banks `billed=False`, `spend_rollup.py:92–108`, `:365`).
  - Not yours, said in the report: where a call names the arm, `own_bill` is a sum, and a fresh cell whose reply
    reported nothing counts as 0 inside it. Its root is `spend_book.close` (fenced).
- **Dropped (one line):** the outer row gains `step_tokens`, as `connectors/harbor.py:1285`,
  `dspy_module.py:328` and `dbllmbench.py:451` rows do while holding their own sends: it leaves every re-read arm
  null, cannot be filed for rows already banked, and opens `inner/`, which carries R02's rows. It is the R16
  row's build, not this link's.
- **Holders by def:**
  - `arm_reading.py:238–242` (the field's description, rewritten to the four cases), `:303–308`;
    `spend_rollup.py::BilledSpend` (r26d rebases over it later); callers unchanged in signature
    (`dashboard_rows.py:415–417`, `dashboard_fold.py:146–149`).
  - `dashboard_rows.py::ServedRound.spend_lines` (`:421–429`): where `remainder` is null it prints
    `round N · no call filed`, then each arm whose `spend` is served (today it returns before any arm line, so
    the terminal never prints the row's own case).
  - `tests/journeys/served_leg.py::arm_bills_as_filed`: `:387–390` checks its arms before its `continue` on a
    null remainder (an arm there is served the empty bill exactly where the predicate holds, else null), and
    `:404`'s "served null iff it filed no send" gains the replayed case, on the predicate above word for word
    (`c.reading.samples`, `.verify`, `.bench`). r29c lands after you and adds `live_arm_bills_as_filed` on the
    same predicate (a live arm is null): name both hunks for the lander.
  - Webapp readers `components/candidates/series.ts:228` and `components/dashboard/scoring/SpendPane.tsx:36`
    treat null as unknown and a served 0 as a measured zero, and need no edit: prove it by reading.
  - Generated: `docs/specs/openapi.generated.json`, `docs/specs/events-asyncapi.generated.json`,
    `webapp/lib/api/types.generated.ts`, the served contract.
- **Facts:**
  - Rules, a table over the pure def, in the existing `tests/rules/test_arms.py` (no new test file; the
    `test_files` row stays flat): all replayed, whole, no call → zeros; one fresh cell, no call → null; all
    replayed plus its own call → that call's bill; all replayed plus an unread part → that part's floor, never
    zeros; split unknown → null; never measured → null; all replayed but short → null; all replayed with a
    verify reading → null; all replayed with a bench reading → null.
  - Edge, the row's Re-test (`tests/edges/test_inner_tasks.py`, one fact appended after r23e's, on `l4_outer`):
    the re-opened copy's served round 0 serves its replayed arm `spend` with every kind 0.0, never null, and
    the buying cycle's own arm a bill above 0 (the guard; $0.00378 today). `tests/CLAUDE.md:51`'s `l4_outer` row
    counts its facts: "9 (8 re-open" → "10 (9 re-open".
- **Probe:** `git grep -c "Null where none was filed" -- promptpotter/domain/arm_reading.py` 1 → 0 · the edge red
  at base (null), green at the tip · `git grep -c "own_bill(" -- promptpotter` stays 2 (one in each of two
  files).
- **Parity:** one serving seam below all five entry points; the CLI's dashboard lines
  (`dashboard_rows.py::spend_lines`) read the same value: report the lines a wholly replayed round prints, and
  a replayed arm's line in a round that filed calls. The files keep `spend` null off the dashboard, as today.
- **Ledger, this commit:** the R13 row deleted; its unbuilt half added under R16 as ONE row (R16's heading and
  its table row `:40` count 4 → 5 rows): title "**A replayed L4 outer cell files no replay part, so it meters
  no incurred ceiling**"; body: the outer row carries no `step_tokens` (`inner/spawn.py:366`, whose comment
  says returning it "bills the cell twice", though `backend.py:459–464` bills no reply of a connector that
  holds its own sends, and `connectors/harbor.py:1285`, `dspy_module.py:328`, `dbllmbench.py:451` return it),
  so its replay files no part (`scoring/walk.py:405–408`); root: the outer row records what its inner run
  billed; moved from R13 by r13c, whose link 1 closed the served half; **Re-test:** a campaign's first read of
  a banked L4 outer cell files a replay part and its incurred meter counts it. Say in the commit body that
  this is the existing row's half moved to its root, not a new defect.

## Link 2 [no key]. No call outlives its phase: `run_walks` has one exit
- **Wrong (three gaps, one cause: the exit is decided per stop kind):**
  - `turns.py:163` lands a clean end only `if not phase.cancels`; `:169` lands a stop only on a pause or a budget
    stop. A refusal, a raise or a cancel lands nothing.
  - `discard` (`:675–676`) cancels every racing walk's calls whatever the connector declares, though
    `connectors/protocol.py:236–237` says a sent cell on such a connector "is left to land".
  - Calls a decided walk left out (`self.draining`) are neither cancelled nor awaited on those exits: on a
    non-cancelling connector they file an answer and a bill after the run's END; on a cancelling one (the L4
    outer, `inner/spawn.py:448`) a cut cell's inner run is still unwinding (`spawn.py:335–342`) when the phase
    returns, so its last sends can land after the round's close read its bill.
- **The decision: every way out of `run_walks` (a return, a pause, a budget stop, a refusal, a raise, a cancel of
  its own task) takes the same three steps, in this order:**
  1. **Cut what a cancel can stop.** Every call out (racing walks' running cells, `draining`, catch-ups out) is
     cancelled where `phase.cancels`, and also where the stop is `asyncio.CancelledError`: the asker cut this
     run, and an un-cancellable call's hold then closes unread on the book (`spend_book.py:749–752`), which is
     the honest reading. On every other exit of a non-cancelling connector step 1 cancels nothing (`land`'s own
     `drop_claim_waits`, `:595–596`, stays: a wait on another run's claim is no sent call).
     Consequence, said in the report: a cancel now turns a draining call's bill into an unread hold kept at its
     bound (`spend_book.py:718–720`), where today that call lands its real bill, late.
  2. **Land.** `land` (`:594–602`) is awaited unconditionally: a cancelled call ends promptly, an
     un-cancellable one is waited out exactly as a pause waits today (bounded by the cell's envelope,
     `sample_measurement.py::CellEnvelope`, or the backend's outage wait, `backend.py:65`). Both conditions
     (`:163`, `:169`) go.
     **The shape:** `land` is awaited in exactly ONE place, after the loop's `try/except` has captured the stop
     (`stop = None` on a clean end), so a raise inside `land` never re-enters it and nothing lands twice.
  3. **Then as today:** `bank` (`:171`), `keep_cut` where kept (`:174`), and in `finally` `discard`, which on
     every exit whose `land` ended meets no running call: it ends the walks, discards catch-ups, names, closes
     the gauge. It stays un-awaited (its comment `:177` stands).
     **Where `land` is cut by a second cancel** (the usual second Ctrl+C, a job's cancel while landing), that
     cancel travels on, `bank` is skipped (say so in the commit body), and `discard` keeps
     `end(None, cancel=True)` and also cancels `draining` and the catch-ups not done: nothing is left running
     un-cancelled.
  - **Said in the report, not built:** a crash or a refusal on a non-cancelling connector now waits out its
    calls before it raises (harbor: up to five episodes), and no surface says the run is landing after a stop.
    Name what a reader sees during that wait.
  - **The naming rule does NOT move:** `decided − kept` (`:682`), fresh, answered (`walk.py:517–526`). A racing
    walk's landed cells stay filed under their claims for its resume, named by no record, exactly as a pause
    leaves them today; what a stop owns of a walk it did not decide is R15's. So the row closes as it is
    written: every cell a DECIDED walk was billed for is named.
  - A second Ctrl+C raises in the signal handler (`presentation/cli/commands/launch.py:109–114`). Where task
    code is running it arrives as `KeyboardInterrupt`, which already waits today (`:169`): unchanged, say so in
    the commit body, do not special-case it. Otherwise it arrives as a cancel, usually inside `land`: the
    cut-`land` path above.
- **Dropped (one line each):** a "cell sent" record filed at launch and folded at the next open (a new record
  kind and a landing-key move for a fact the run can file itself before it ends); naming racing walks' cells at
  every exit (moves what a paused run remembers: R15's cut, and a `B` move).
- **Holders by def:** `scoring/turns.py::run_walks` (`:158–178`), `_ScoringPhase.land` (`:594–602`),
  `_ScoringPhase.discard` (`:674–684`), one new def for step 1 beside them (name it by what it does; grep the
  name); `domain/records/passes.py:131–133` (the docstring's "arrived before the close or after it": after this
  link nothing arrives after; words only, no shape; the three generated files follow);
  `docs/concepts/scoring-and-memory.md:20`; `tests/edges/test_closed_rounds.py`.
- **Facts (`tests/edges/test_closed_rounds.py`, through a world run, never a hand-driven `run_walks`; each red
  at base, green at the tip, but for the one guard named):**
  - On the world's own connector under the press `:89` uses, a run ended mid-round by the provider-credit
    refusal (§ Census: the 402 door), with a call of a walk decided before that stop still out: every answer a
    walk decided before the stop filed fresh and no walk took is named by an `UntakenBoughtRecord` (read the
    archive and the ledger, no spy), and a call was still out when the fault was armed
    (`len(backend.out) > 0`, the guard against a vacuous pass).
  - After that run's entry returns, the cycle's ledger and the account's charge book do not grow across further
    loop turns (`asyncio.sleep(0)`, never a wall-clock wait). The same assertion on `:81` (the cancelling
    connector) is a guard: it may be green at base, said.
  - If the 402 door does not reach `run_walks` with a call of a decided walk out, stop the chain on link 1's
    pushed prefix and say what it reached: do not patch a walk, and do not hunt another door.
- **Probe:** `git grep -c "not phase.cancels" -- promptpotter/application/scoring/turns.py` 2 → 0 ·
  `git grep -c "isinstance(stop, KeyboardInterrupt)" -- promptpotter/application/scoring/turns.py` 1 → 0.
- **Ledger, this commit:** the row deleted.

## Link 3 [no key]. A decided walk files every launch it made
- **Wrong:** a walk sending ahead of its turn holds its launch lines (`walk.py:351–358`, `Walk.held`) until its
  first seat releases them (`turns.py:381–387`, `walk.py:366–369`). A walk decided before any seat (a race's cut
  in `decide` `:292–300`, `close_unread` `:357–363`) ends with them unfiled: its cut cells were sent and bought,
  and they are a discard on no surface (`domain/dashboard_fold.py:441–447` counts `sample_started` lines).
- **The decision:** `Walk.end` given an outcome files its held launches first (the one `release`), except a kept
  cut (`keep_cut`, `WalkEnd.BUDGET`, `turns.py:669–673`): its cells are banked and its resume launches them, so
  filing them now would count banked cells as discards (`dashboard_fold.py:445–447`). `end(None)` (a walk a stop
  left undecided, `turns.py:675–676`) files none either: its resume launches them again. In `decide`
  (`turns.py:292–300`) the walk is handed (`hand(i)`) before it ends, as `close_unread` does (`:359–360`), so no
  launch line precedes its arm's first measuring `ArmRecord`. No new record, no new field.
- **Holders by def:** `scoring/walk.py::Walk.end` (`:502–515`), `Walk.release` (`:366–369`);
  `turns.py::_ScoringPhase.decide` (the one `hand`); readers unchanged:
  `dashboard_fold.py:441–447`, `tests/journeys/leg_reads.py:256–285` (`PressBill`), read only.
- **Fact (`tests/edges/test_closed_rounds.py`, on the pressed run `:81–93` already makes, or its twin on the
  world's own connector):** every answer an `UntakenBoughtRecord` names has a `sample_started` line for its arm
  and position. Census first: count the named answers with none at base; if 0 on every run you can make, the
  state is unreachable through a world door: build nothing, say so, and leave link 4's claim 1 narrowed to
  seated walks.
- **Probe:** that count, above 0 → 0.
- **Ledger:** no row of its own; it is the first clause of the row link 4 moves under R29.

## Link 4 [no key; ledger and docs]. A cut L4 cell is the fold that stands; its leg is R29's row
- **The decision: no record is added for a cut outer cell.** What it is, in lines already filed:
  1. Its launch: a `sample_started` line (`walk.py:371–388`; link 3 files it for a walk decided before its
     first seat, a kept cut aside) with no
     `sample_scored`, which the dashboard folds as a discard (`dashboard_fold.py:441–447`) and the journeys
     count (`leg_reads.py:256–285`).
  2. What it bought: each inner send, filed once on its inner ledger with a `RootFiling` naming the outer round,
     pass and arm (`domain/records/money.py::RootFiling`), so it is on that arm's own bill; and the inner
     campaign itself, in the buyer's inner tree, its `SpawnedRecord` naming round and query (`spawn.py:279`),
     resumed by content id by the next cell that asks for it (`spawn.py:321`, `:250–253`).
  3. `UntakenBoughtRecord` names ANSWERS, read by one fold, to keep them out of the campaign's own memory
     (`store/archive_queries.py:67–88`). A cancelled cell filed no answer, so there is nothing to keep out.
  4. What was missing is link 2's: the cut cell's inner run is awaited to its end before the phase returns.
- **Dropped (one line):** widening `UntakenBoughtRecord` to an answerless cell (a landing-key move and a step
  for a field no fold reads, restating lines 1 and 2).
- **Verify, scratch and uncommitted (the fence is on commits):** in a throwaway worktree of your tip, give the
  `l4` leg a press by editing `scripts/offline_run.py` there only, run it once, and report: cells discarded on
  the ledger and on the dashboard (equal, at least 1); each cut cell's `sample_started` line present; the cut
  arm's served bill equal to the sum of its nested sends, the cut cell's included; lines filed after a round's
  close, at base and at your tip (link 2: above 0 → 0, or 0 → 0, said). **If claim 1 or 2 is false on that
  run, build nothing more: say which in the report and in the row.** Delete the worktree.
- **Ledger, this commit:** the row MOVES under R29 (`:569`, "a door for every fact": its file, its root), its
  title and its **Re-test** verbatim (`:256–261`: "**An L4 outer cell cut in flight names nothing it bought, and
  no L4 leg presses past one**"; "an L4 leg pressed past one outer cell discards one, and its ledger names it
  untaken"). In its body, strike the clause links 2 and 3 closed and say why in one sentence each: a cut cell
  files no answer, so `UntakenBoughtRecord` has none to name (claim 3 above); its launch line and its nested
  sends are what stand (claims 1 and 2); what is open is one `Leg` row in `scripts/offline_run.py` plus one
  `tests/journeys/` fact asserting the four readings above. It is the existing row moved to its root, not a new
  defect: say so in the commit body.
  - R13's heading (`:235–240`): **DONE**, 0 rows; probe
    `git grep -c "not phase.cancels" -- promptpotter/application/scoring/turns.py` 0; keys: none moved by r13c.
    Its table row (`:37`): DONE, the probe at 0, 0 rows.
  - R15: its table row (`:39`) and its heading (`:271–272`) drop "R13" from what they need; the decision they
    name stays.
  - R29: its heading (`:571–572`) and its table row (`:50`) count 7 → 8 rows. A chain abreast edits § R29:
    recount at your base and name the hunk for the lander.
  - R16's 4 → 5 is link 1's hunk.
- **Docs:** `promptpotter/infrastructure/store/CLAUDE.md:20` and `docs/concepts/scoring-and-memory.md:20` say
  what an untaken buy is; add nothing unless a sentence there is now false.

## Owns
`domain/arm_reading.py::ArmReading.served`, its new def and the `spend` field's description;
`domain/spend_rollup.py::BilledSpend` (one builder); `domain/dashboard_rows.py::ServedRound.spend_lines` (its
null-remainder branch); `application/scoring/turns.py` (the defs links 2 and 3 name);
`scoring/walk.py::Walk.end` and `Walk.release`; `domain/records/passes.py:131–133` (words);
`tests/edges/test_closed_rounds.py`, `tests/edges/test_inner_tasks.py` (one fact appended),
`tests/rules/test_arms.py` (one table), `tests/journeys/served_leg.py::arm_bills_as_filed` (`:387–390`, `:404`),
`tests/CLAUDE.md:51` (the `l4_outer` cell); the docs named; `docs/specs/code-debt-cleanup.md` § R13 whole, the
one row added under R16, the one row moved under R29, R15's "needs", and the table rows `:37`, `:39`, `:40`,
`:50`; the three generated files; `scripts/complexity_ledger.py::BASELINE` (`--rebaseline` in the last commit,
no row raised unsaid; `test_files` stays flat).
**Never touch:** `domain/records/box.py`, `application/jobs/registry.py`, `jobs/interlock.py`, `deploy-linux/`,
`maintenance/` whole (R18, abreast; you append no step); `application/commands/`, `command_kinds.py`,
`command_payloads.py`, `domain/phases.py` (R01, abreast); `scripts/gatehouse/`, `tests/world.py`,
`scripts/offline_*` in any commit (R29, R30); `application/inner/`, `domain/l4/` (R02 rides the first link
that opens them: not this chain); `run_stop.py`, `bench/held_out.py`, `bench/node_context.py`, `keep_cut`'s
rule and `decided − kept` (R15, R16 wait behind you on `turns.py`: leave them the stop's shape);
`infrastructure/backend.py`, `spend_book.py`, `telemetry.py`; every record's shape; `optimizers/**`,
`variation/`, every `pipeline.yaml`; **the live box**. A holder outside Owns is cut, one line; three cuts stop
the chain.

## Proof
- **Each link:** its probes and facts, `gate.py --changed`; each link lands green alone, in order 1, 2, 3, 4.
- **At the tip:** the full gate, then `gate.py --against <your base>`: the landing key, every behaviour key,
  the estimator key, `WORLD`, every treatment digest UNMOVED; every leg's decisions and requests UNMOVED
  (`potter/l4` among the lines).
- **The three trace moves allowed, each named with its leg and field; any other stops the chain:**
  - link 2: a leg stopped mid-walk by a refusal or a raise holds the cells that landed at the stop;
  - link 2: an L4 leg's cut cells' last sends sit before their round's close (a bill's place, never its sum);
  - link 3: on a leg whose pass sends abreast (a press, or a full-speed pass), its `sample_started` lines and
    its `sample_lookahead_discards` (ledger and dashboard together) rise by the launches of walks decided
    before their first seat, a kept cut's aside.
  - Planner's expectation, unmeasured: the first two move no leg. A moved decision or request under any of the
    three is not a named move: stop and say the leg.
- `tests/edges` wall before → after, said (link 2 adds waits: if the suite gets dearer, say by how much and
  where).
- **Windows:** each fact holds there (no symlink, no rename under an open handle, no mtime as version, no
  wall-clock wait).
- **Docs, same commit as the code they describe.** No paid call.

## Symptoms (a smell one edit closes in an owned file is fixed in its link; list every one you meet)
- `inner/spawn.py:366` says returning `step_tokens` "bills the cell twice"; `backend.py:459–464` bills no reply
  of a connector that holds its own sends, and three such connectors return it. Its consequence (a replayed L4
  cell files no replay part, `walk.py:405–408`, so it meters no incurred ceiling) is the row link 1 re-homes
  under R16 with these cites; do not open `inner/`.
- `turns.py:682`: a racing walk's returned, unbanked cells at a pause or a stop are named by no record; a resume
  cut before reaching them leaves them in the campaign's memory. R15's cut: report whether link 2's fact shows
  one, with the count.
- `tests/edges/test_closed_rounds.py:83–87` patches `CONNECTORS._loaded` by hand to get a cancelling connector.
  Left: R29's door (the world has none for a cancelling connector); do not fix it here.
- `tests/journeys/served_leg.py:404` states the served contract as "null iff no send": link 1 edits it.
- `spend_book.py:718–722`: a send whose reply reports nothing closes at no cost and files no line, so an arm's
  bill that sums other lines counts it as 0. Fenced; report it under R16.

**Push:** `arc/r13c-facts-close` (and `wip/r13c-facts-close` after every commit). **Report**
(`out/r13c-facts-close-report`, `report.md`, ≤400 words): per link +added/−deleted; each probe and fact before →
after; what a wholly replayed round and a replayed arm print on the CLI; the served contract's key old → new; the
402 door as link 2's fact used it, or where it fell short; what a reader sees while a stopped run lands; the
unread holds a cancel now leaves; link 3's count at base, or that the state is unreachable; link 4's scratch run
numbers, base and tip; the legs `--against` names under each allowed move, or none; every key UNMOVED, the
landing key by name; gate; rows closed (bold titles), R13 DONE at 0 rows, the two halves re-homed (under R16
and R29) and what each needs; the `served_leg.py` hunks for the lander; Symptoms.
