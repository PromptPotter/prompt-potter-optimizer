# r16: a money sum is never rounded and an unknown part makes it unknown: each part is kept as billed and summed by one function; the payer rule reads the account only past `holds_own_sends`

## House rules
**Model: Opus.** **BASE: <BASE>** = `scn/r16` = `3071e44e3`: release/next `838b8db73` plus ONE holdout commit (world knob
`FakeBackend.unmeasured_cost`, leg `potter/capped-unmeasured`, rule `a_cost_no_bill_can_be_is_kept_unread`). Every
`path:line` and count below was read at `3071e44e3`.

`briefs/common.md` (`git show origin/brief/wave-5:briefs/common.md`) binds you; where it differs, this brief wins.
**It differs in six ways:**
1. **The base is not an ancestor of release/next** (it is one judge commit on top). Check instead:
   `git rev-parse 3071e44e3^` prints `838b8db73…` and `git merge-base --is-ancestor 838b8db73 origin/release/next` holds.
2. You file NO ledger row. Each link edits only the R16 rows its own commit closes (named below); what you cannot
   close stops that link on a pushed green prefix and is said in the report, under R16.
3. `gate.py --against` takes a REVISION: `python scripts/gate.py --against 3071e44e3`.
4. No xdist, no WSL gate. The co-author line names the model you run as.
5. Save every ~20 minutes (not 30): a `wip:` commit pushed to `wip/r16`.
6. `scripts/complexity_ledger.py`: rebaseline only in the link that raises a row, its reason in that commit body.

**NOT LANDED:** `git log --oneline --grep "r16 link" origin/release/next` prints nothing, and
`git grep -c "def usd_sum" -- promptpotter` prints nothing.

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r16 3071e44e3`. If `origin/wip/r16` exists, continue from it
instead (common.md § successor); a resume brief is `r16b`'s, never this one re-run. Push only `wip/r16`, `arc/r16`,
`out/r16-report`.

**WAITS-ON (content checks on <BASE>; a false one stops you):**
- the holdout is frozen: `git grep -c "def a_cost_no_bill_can_be_is_kept_unread" -- tests/journeys/served_leg.py`
  prints 1 and `git grep -c "^CAPPED_UNMEASURED = " -- scripts/offline_run.py` prints 1.
- the designed red stands: `python scripts/gate.py --only offline-run` builds the store, then
  `python -X utf8 -m pytest tests/journeys/test_served_leg.py -q` fails exactly one fact,
  `test_a_served_spend_cap_is_its_books_count`, on the `potter/capped-unmeasured` leg, reading `serves 0.102816 billed,
  its sends filed 0.1028117` (the campaign id in that line is the leg's own; never check it). Any other red there
  stops you, named.
- the landing key you leave is `88d7a519e9b05eae` (`promptpotter/infrastructure/landing_key.json` `key`);
  `SERVED_CONTRACT` is `b979041b414e63df` (`promptpotter/presentation/api/served_contract.py:4`).

**Every link ends the same way:** `python scripts/gate.py --changed` green (the designed red excepted until link 1
turns it), one commit whose subject names `r16 link N` and whose body keeps common.md's form (three one-line bullets,
under 1000 characters: probes before → after; the named ledger hunks; smells fixed), then
`git push origin arc/r16:refs/heads/wip/r16`. A resume starts at the first link `git log --oneline origin/wip/r16`
lacks. **No paid call.**

**ROOT.** R16 as filed (`docs/specs/code-debt-cleanup.md` § R16, six bullets; its table row says 5) holds three roots,
and this chain closes the first (with its compare rule, links 1-2, and its unknown-part rule, link 4) and row 3
(link 3):
- **R16α, this chain: a stored or filed money sum is never rounded.** A part's price is decided once
  (`telemetry.py::call_price`) and filed on the account's book as billed. Every USD sum of parts (the book's meter, a
  ledger's rollup, a door's room, a bound derived from spend) is `spend.py::usd_sum`, `math.fsum` of the parts, the
  ONLY sum function. A figure rounds only where a person reads it: `domain/money_text.py::usd_text` (→ `level_text`,
  the `usd` measurand's places) and the served-values file `scripts/build_ts_types.py:757` writes. At base,
  `round(…, 6)` is applied to a part alone (`Budget.amount`) and to running totals (`SpendBucket.bank`), so two sums
  of one set of bills differ (row 6), both read LOW (0.016% of the desk's bills, 1.2% of its replays), and a served
  cap's `billed` is not its bills' sum (the holdout). Beside it stand `spend_book.py::booked_sum` (a second sum
  function) and hand-spelled USD adds.
- **The cap compare reads the unrounded figures by ONE stated rule, at the compare.** A float sum of billed parts
  carries a residue (`0.09436000000000007` for 49 bills whose decimals sum to 0.09436), and at a cap's edge that
  residue decides: on `gepa/capped` the room reaches exactly zero in decimals, base reads `+1.39e-17` there and
  admits a 47th cell that ends 0.002 past the cap (§ The trial). So `spend.py` names the rule once: `USD_RESOLUTION = 1e-9` and `usd_room(left)`, the room a compare reads (within `USD_RESOLUTION` of zero
  is zero), and a count of sends that fit is taken at that resolution. Why 1e-9: a residue of summing these parts is
  under 1e-13, and the finest billed part on the desk book is about 5e-7, so it separates float noise from money by
  orders on both sides. It is a compare rule, never a stored figure: every compare of USD room reads it
  (`Amount.run_out`, `spend_book.py::_admits`, `SpendBook.exhausted`), and nothing stores its result.
- **An unknown part makes a USD sum unknown** (link 4, last; architecture §0: the unobserved is unknown, never a
  zero, and never dropped). `usd_sum` returns `None` where any part is `None`, typed, so a call's booked bill
  (`LLMResponse.cost_usd`) is `None` once any of its sends' bill is unknown, and the replay price cache, which banks it,
  never prices a replay as a smaller reported bill. Not an operator decision: the repo's non-negotiable decides it,
  and harbor already holds it by hand (`harbor.py::_sum_spend`, `_AgentModel`).
- **R16β, successor r16b: a hold is what the node's declared caps can spend, and a send held back by others' holds
  waits for them.** Rows 1 and 2. Not here: no leg judges either (§ Successor), and each needs an operator decision.
- **The outer row records what its inner run billed** (row 5): its own design (the outer row's bill shape, what a
  banked outer row with no bill meters on replay) and no leg judges it. Successor r16b, with R16β.

R16's **Needs: R15** (PARTLY, 3 rows) binds R16β only (the doors `turns.py` calls serially); R16α reads no door's
order and waits on nothing. **Not in this chain:** rows 1, 2, 4, 5; § Nits' `connectors/dbllmbench.py` `spent=`
8 → 0 line tagged R16 (a cell's spend shape: r16b's); every R15 row.

**ROWS IT CLOSES** (ledger § R16, each by bold title):
- **Two derivations of a line's search spend differ in USD on equal tokens** (row 6): struck at link 2, the money
  links' tip (link 1 closes it on the measure; link 2 closes Symptoms 2-5, the same rule's other spellings). The
  planner measured it on a landed COPY of the desk home with the four r31 lines, base code against a first trial
  (sums rounded at 12 places instead of 6, in `spend_rollup.py` and `Budget.amount`):

  | line | base: line / book | 12-place trial: line = book |
  |---|---|---|
  | ff31dd | 0.569518 / 0.569515 | 0.56964004 |
  | 783c6e | 2.103203 / 2.102728 | 2.107318815 |
  | 8c37cf | 0.374459 / 0.37444 | 0.37528783 |
  | b4bcf5 | 0.346798 / 0.346734 | 0.347602563 |

  The gap closes on all four, and both base sums were LOW: the search meter under-counted by 0.000125 to 0.004591
  USD (0.02% to 0.25%). Over the whole desk book (planner, by part): bills sum 3.049405 unrounded against 3.048923 at
  6 places (0.016% low; 135,676 parts); replays 0.497642 against 0.491673 (1.2% low; 50,680 parts, 42,966 of them
  between 0.5 and 10 micro-dollars, whose 7th place and below the per-part round drops). No part was under half a
  micro-dollar. That is spend a meter never counted: the silent money loss `tests/CLAUDE.md` names. The unrounded
  rule was not re-run on the desk copy (the copy is deleted); the lander's check 1 reads it at the tip.
- **`BackendClient.cells_paid_by` asks for the bound account on a remote backend** (row 3): link 3, struck whole, by
  the ledger's own root: `wallet.py::cells_paid_by` reads `bound_account` itself, only for a `holds_own_sends`
  connector, as `sending_key` does. Its "Rides with: area 05" tag is superseded by its root (ledger rule 8). Both
  re-test clauses are link 3's proof.

**ROWS THAT STAY, with the reason the ledger keeps:**
- **A cell is held far above its bill** (row 1) and **An agent episode's hold is about 2,500× its bill** (row 2):
  R16β, r16b, after holdout h16b and decisions D1, D2.
- **A replayed L4 outer cell files no replay part** (row 5): r16b, after h16b and decision D3.
- **A round recounts the spend book per send** (row 4): its **Waits** stands as measured (b10-book: −5.2 `money_on`
  per send for +62 lines); no link here changes a door's read count. Re-run its re-test at base and tip (cProfile of
  the `line` world, `money_on` calls per send) and print both; a change is named, not acted on.

**FILE SET (every file the chain may edit; any other is a cut):**
- link 1: `promptpotter/domain/spend.py`, `promptpotter/domain/spend_rollup.py`,
  `promptpotter/infrastructure/llm/spend_book.py` (`_admits`, `SpendBook.exhausted`, the refusal's words at :502-506),
  `promptpotter/application/evidence/read.py` (`_spend_to_round` only), `promptpotter/domain/CLAUDE.md` (a rule line).
- link 2: `promptpotter/domain/spend.py`, `promptpotter/domain/money_fold.py`,
  `promptpotter/infrastructure/llm/spend_book.py`, `promptpotter/infrastructure/llm/openai_compat.py`,
  `promptpotter/application/bench/fork.py` (:194), `promptpotter/application/bench/line.py` (:720),
  `promptpotter/application/jobs/install_spend.py` (:91), `promptpotter/application/account_activity.py` (:97, :99),
  `promptpotter/application/maintenance/landing.py` (:199, :341).
- link 3: `promptpotter/infrastructure/llm/wallet.py`, `promptpotter/infrastructure/backend.py`,
  `promptpotter/application/free_tier.py` (:64), `promptpotter/application/jobs/launcher/admission.py` (:623).
- link 4: `promptpotter/domain/spend.py` (`usd_sum`), `promptpotter/infrastructure/llm/spend_book.py`
  (`Admission.close`, `_settled`, `booked_usd`'s comment), `promptpotter/infrastructure/llm/openai_compat.py`
  (:250-251, :371), `promptpotter/infrastructure/llm/base.py` (`LLMResponse.cost_usd`'s description, :135-144),
  `promptpotter/connectors/harbor.py` (`_sum_spend` :883-896, `_AgentModel.chat` :1086-1099, `cost_usd` :1127-1130),
  `promptpotter/domain/fitness_fold.py` (`_step_cost`), `promptpotter/domain/CLAUDE.md` (the rule line).
- docs, in the commit of the code they describe: `docs/specs/code-debt-cleanup.md` (§ R16 rows 3 and 6 only),
  `CHANGELOG.md` (`[Unreleased]`).
- tests: only facts the census names (§ Proof); none is expected to change.
- **NOT in the set:** the judge (`tests/journeys/`, `scripts/offline_run.py`, `scripts/offline_world.py`,
  `scripts/leg_store.py`, `scripts/gatehouse/`, `scripts/gate.py`), `scripts/build_ts_types.py` (its `:757` rounds
  the served values it writes: a shown figure, it stays), `docs/specs/roadmap.md`.

**THE BAR:** readability first; names distinct and self-describing; every decision is made below. Where the tree
contradicts one, stop that link on the green prefix and say which, never redesign.

## Proof, tests and the holdout
- **No link adds a test function** (`tests/CLAUDE.md`: the default is none). The judge is the holdout: link 1 turns
  `served_cap_is_its_books_count` on `potter/capped-unmeasured` green and leaves every other journeys fact green.
- **The holdout is not yours.** Nothing in it calls a def this chain renames (`usd_sum` is new; `booked_sum` has no
  caller under `tests/` or `scripts/`; no signature the journeys or the world call changes), so no re-point hunk is
  expected; one that is needed stops that link. The lander checks `git diff 3071e44e3 <arc> -- tests/journeys
  scripts/offline_run.py scripts/offline_world.py scripts/leg_store.py scripts/gatehouse scripts/gate.py` is empty.
- **A fact that pins a 6-place sum** (an assertion reading a rounded money value): census it with
  `git grep -nE "0\.[0-9]{6}\b" -- tests/rules tests/edges` against the money files' readers
  (`git grep -l -e SpendBucket -e SpendRollup -e usd_amount -e "Budget.amount" -- tests`: at base
  `test_account_spend.py`, `test_admission_holds.py`, `test_ceiling_admission.py`, `test_host_coupon.py`,
  `test_open_cycle.py`, `test_spend_outlives.py`, `journeys/test_spend.py`, `rules/test_arms.py`,
  `rules/test_l4_proxies.py`, `factories.py`). One whose expected value moves by the rule is rewired to the unrounded
  sum in its setup only if the coupling is in its setup; if it is in the assertion, it is deleted and named.
  `journeys/test_spend.py` is the holdout: a red there stops the link.
- **At the tip:** common.md § Proof at the tip, with `--against 3071e44e3` and `--digests` both sides.

## Symptoms at BASE (read before link 1)
1. `SpendBucket.bank` rounds a running total per add (`spend_rollup.py:94,107,109`) while the book meters each part
   through `Budget.amount` (`spend.py:278`, round 6) and then `Budget.plus` (`:281`, round 6 again): one bill rounds
   alone in one sum and on a total in the other. On `potter/capped-unmeasured` (136 bills: 50 rate-priced, 51
   reported, 35 unread; 38 parts finer than 6 places) the unrounded sum is 0.1028117 and the served `billed`
   0.102816. On the desk's four L4 lines both sums read LOW, by 0.02% to 0.25% (§ ROWS IT CLOSES).
2. `SpendCount.counted` (`spend.py:336-339`) sums its parts by hand, "Unrounded, unlike `Budget.plus`": the type
   carries two arithmetic rules and says so.
3. `Filed.spent` (`UserSpend`, plain `+`, `spend.py:486-490`) and `Filed.metered["bill"]` (`Budget`, round 6) are two
   sums of the same bills on one ledger, each by its own rule (`money_fold.py:477-484`).
4. `spend_book.py::booked_sum` (:649-651) is a second USD sum function (used at `spend_book.py:735` and
   `openai_compat.py:387,415,557`); `UserSpend.sent_usd` is spelled by hand again at `landing.py:199,341`.
5. `evidence/read.py:672` rounds a served cumulative spend per round at 6 places, a third spelling of the rule.
6. `BackendClient.cells_paid_by` (`backend.py:266-272`) reads the bound account (`account_stores(...)`) for every
   connector, though `wallet.py::cells_paid_by` (`:47-55`) needs keys only for one that holds its own sends.
7. `booked_sum` (:649-651) DROPS an unknown part: a call whose send may have billed and reported nothing (a fault
   after the send left, `SendOutcome.may_have_billed`), or whose reply part is rate-priced or unread, books only the
   bills that were reported. `LLMResponse.cost_usd` (`openai_compat.py:300`) carries that partial figure as a
   REPORTED bill into the reuse cache, which banks the reply whole, and every replay prices it reported at the
   partial (`reuse_cache.py:126` → `telemetry.py::call_price`). The accumulator starts at `None`
   (`openai_compat.py:371`), so `None` means both "nothing closed yet" and "a bill unknown". The honest rule is
   already spelled three times by hand: `harbor.py::_sum_spend` (:883-896, "one unpriced attempt makes the sum
   unpriced, never a smaller price"), `harbor.py::_AgentModel.chat`'s `_cost` (:1086-1099, `may_have_billed` read
   at :1088), `fitness_fold.py::_step_cost` (:33-37).
## The keys
- **L (landing key): unmoved** (`88d7a519e9b05eae`). No model's fields or types change; values only. Check at every
  link: `python scripts/build_specs.py` leaves `promptpotter/infrastructure/landing_key.json` byte-identical. A moved
  row stops that link, named.
- **Stored data: no step.** The money book's lines and the archive's rows keep their prices as filed (a price is
  never rewritten); only how a read sums them changes. Every fold checkpoint (`<ledger>.<fold>.pickle`) is voided by
  the package-source hash it is filed under (`read_model.py::_code_key`, :1367-1375), so no checkpoint carries a
  rounded sum past the landing. Filed SUMS written under the old rule keep their 6-place values, each what its read
  said when filed, in the same type (a float): there is no second shape to read, so no step is owed. The census
  below proves no reader compares such a figure with a re-derived one.
- **`SERVED_CONTRACT`: unmoved** (`b979041b414e63df`): no schema changes. `python scripts/build_ts_types.py` leaves
  `webapp/lib/api/types.generated.ts` byte-equal; a moved served VALUE file is regenerated by its builder, named.
- **Decisions, requests, derived, B, under `gate.py --against 3071e44e3`:** § The trial gives link 1's expected moves
  (`potter/capped-unmeasured`'s `reserve_usd`; `gepa/capped` 47 → 46 cells; derived on those two legs). The
  behaviour key of gepa moves with its capped leg if that leg feeds it: name old → new.
  **Link 2** sums the same parts by the same rule in more places, so it may move only a figure's last float place
  (and, through it, a usd cap's very edge; its own stop-if). **Link 3** moves nothing: every leg binds an account, so
  the payer read is the same. **Link 4**: § The trial (link 4). Behaviour keys and other optimizers: expected unmoved;
  name each built-in's old → new, or "unmoved".
- **T (`--digests`): expected unmoved.** At base: `estimator e0fa60466fbdbb3b`, `treatment:capo 0a6ea75d84178122`,
  `capo-pobb 44d724e3ee2a5d44`, `gepa d3748ff6df94af4d`, `levi 17e3ff89e80866a3`, `potter 10e1bcb7f16170d4`. A moved
  treatment digest voids every banked L4 outer cell: name it, old → new, and go on (a key move never defers a root).

## The trial (the planner's, at <BASE>)
Three trials, every default entry built and every journeys fact run, each entry resolved to its tree by
`leg_store.py::where` and compared leg by leg (decisions, requests, derived):
1. **12-place rounding** (`round(…, 12)` in `spend_rollup.py` and `Budget.amount`): journeys ALL GREEN (designed red
   included); against base every leg UNMOVED but `potter/capped-unmeasured`, whose one moved decision is its origin
   bench pass's `reserve_usd` 0.008656 → 0.008655, its derived moving with it.
2. **Never rounded** (every money `round(…, 6)` in `spend.py`, `spend_rollup.py`, `evidence/read.py:672` deleted;
   sums plain): journeys ALL GREEN (designed red included). Against base: `potter/capped-unmeasured` as in 1, and
   **`gepa/capped` MOVES: 47 backend cells → 46** (its round-2 `panel_coverage` hole count 16 → 17), stop reason
   `spend_budget` in both. Every other leg of every optimizer UNMOVED.
3. **Never rounded + the compare rule** (`usd_room` at `run_out`, `_admits`, `exhausted`): identical to 2 against 1,
   so `gepa/capped` still 46, and `potter/capped-unmeasured`'s decisions equal 1's (its derived differs in the last
   float places).
**`gepa/capped`'s 47 → 46, attributed** (the planner instrumented `_admits` in both trees): the leg lowers its cap
to what the book counts plus three cells' bills, and three bills of 0.002 later the room is EXACTLY zero in
decimals. At base the 6-place sums leave `left = +1.3877787807814457e-17` there, which `_admits` ("admits while any
of it is left") reads as room, so it admits a 47th cell that ends `0.002` past the cap; unrounded, the same point
reads `-1.3877787807814457e-17` and the cell is refused. **46 is the cap's honest count; base's 47th cell was
admitted on float noise.** Unrounded alone gets 46 by the residue's sign; `usd_room` makes it so whatever the sign.
(The bench hold filed as `0.020000000000000004` in place of `0.02`, from `bench/line.py:720`'s difference of two
running totals, is not what decides: snapping it changed nothing. Link 2's `usd_sum` keeps that field unrounded; it
is a stored bound, so its residue is accepted, read through `usd_room` wherever it is compared.)
**Expected at link 1:** trial 1's moves, plus `gepa/capped` 47 → 46 backend cells (its round-2 coverage hole count
16 → 17), named in the report as a correction. Anything else moved stops link 1, named.

## The trial (link 4) (the planner's, on <BASE> alone, links 1-3 not under it)
Link 4's decision spelled on <BASE> (`booked_sum` returning `None` on any `None` part, `Admission.close` reading
`may_have_billed` for a close that reported nothing, the accumulator at `0.0`, `_sum_spend` and `_step_cost` by
`math.fsum`), every default entry built and compared leg by leg against a base build:
- **Decisions, requests, inner requests, derived: UNMOVED on all 86 legs** (capo, capo-pobb, gepa, levi, potter, the
  three controlled entries, nested). `--digests` unmoved (the six above). Journeys: the designed red alone (link 1
  turns it), 36 green. The nine test files that read `cost_usd`, `booked_usd`, `_sum_spend` or `_step_cost`
  (`git grep -l` over `tests/`, the step homes aside) all green.
- **One stored figure moves:** `potter/healed`'s banked reply `optimizer_reuse/3e15feae5fd2cc48e96a623b8d6bc91a.json`,
  a call one of whose schema-repair rungs reported no usage: its `cost_usd` `0.00018` (the reported rung's bill alone)
  → `null`. Its reply carries no usage, so no replay meters it; banked replies with a `null` cost: potter 10 → 11, every
  other entry 0 → 0.
- **Replay prices: unmoved.** Every `replay_metered` line on every leg reads `reported`, at the same count per book,
  base and trial (capo/gated 5, gepa/pressed-resumed 1, potter 3/542/1108/4/17 on arrived/l4-authored/l4-pin/
  pressed-resumed/rebased, controlled 74/55/24, nested 192). So link 4's stop-if (an unread replay under a Compare
  campaign's cap) did not fire: no leg reaches D5.
**Expected at link 4:** the same (the one banked `cost_usd` named in the report, old → new); anything else moved stops
link 4, named. No leg judges link 4's rule: its proof is § Link 4's throwaways and this banked file.

## Order
Census (no commit), then link 1 (the measured fix: the designed red, row 6's measure), link 2 (the one sum function:
every other spelling folded), link 3 (the payer rule), link 4 (an unknown part makes the sum unknown). Link 1 alone
is a useful green prefix: it is the planner's trial with `usd_sum` spelled in; links 1-3 are one too, so link 4's
stop leaves them landable.

## Census (no commit; its output opens the report)
- Each row's re-test at base: row 6's (the designed red, above; and link 1's line check, run at base); row 3's two
  clauses (link 3's throwaways, run at base: both raise there); row 4's cProfile count.
- **Every USD sum, by its holder** (`git grep -nE "usd[a-z_]*\s*\+=|\+=.*usd|sum\([^)]*usd|usd[a-z_]* \+ [a-z_.(]*usd|usd[a-z_]* - [a-z_.(]*usd" -- promptpotter`,
  plus `git grep -nE "(^|[^_a-z])round\(" -- promptpotter`): print it; each hit is in a link's list below or in the
  named "not a book sum" list. A hit in neither stops the census, named.
- **Every reader of a filed money sum**, printed: `git grep -nE "outlay|reserve_usd|search_usd" -- promptpotter`. The
  planner read each: `RoundClosedRecord.outlay` is read as history (`records/rounds.py:89` → `RunStanding.after`,
  `run_standing.py:238,364`, `bench/line.py:401,798`); `reserve_usd` is read back as the origin's set-aside on resume
  (`bench/line.py:731` → `origin.py:144`), as filed, and folded (`cycle_state.py:1045`); a served cap's `billed` is
  computed at each read and never filed; the resume divergence check (`bench/resume.py`, `mask/divergence.py`) compares
  verdicts, no money. No reader compares a filed figure with a re-derived one. **Stop-if:** you find one that does:
  name it and stop before link 1 (it would owe a landing step).
- `python scripts/offline_run.py --digests` at base (numbers above) and `python scripts/complexity_ledger.py`'s
  `package_lines` (106849), `test_lines` (17565), `test_facts` (230).

## Link 1: a money sum is never rounded (the designed red; row 6's measure)
**Wrong (at base):** Symptoms 1 and 5.
**The decision:**
- `spend.py` gains, beside `Budget`, `usd_sum`, THE sum of USD parts: `math.fsum` of the parts as given, never
  rounded. Typed by two `@overload`s: floats in, a float out; with a `None` among them, the sum of the known parts,
  `None` where none is known (the rule `spend_book.py::booked_sum` holds today, which link 2 folds in unchanged;
  link 4 turns it: an unknown part makes the sum unknown). Its docstring says it in two lines: a part is filed as
  billed; a figure rounds only where a person reads it (`money_text.py::usd_text`).
- `Budget.amount` stores `usd` as given (no round); `Budget.plus` sums through `usd_sum`. Every `round(…, 6)` in
  `spend_rollup.py` goes, its operands summed through `usd_sum`: `SpendBucket.sent_usd`, `.bank` (a running add is
  `usd_sum(total, part)`), `.absorb`'s float fields, `SpendRollup._retotal`, `.sent_usd`, `BilledSpend.of`; and the
  plain sums beside them, `SpendRollup.metered`'s USD sum, `.search_replay_share`'s two sums, `.search_incurred_usd`.
- `evidence/read.py::_spend_to_round`: `accumulate(spent, usd_sum)`, no `round(total, 6)`; the served per-round
  figure is formatted where it is shown.
- **The compare rule** (§ ROOT, second bullet): `spend.py` gains `USD_RESOLUTION = 1e-9` and
  `usd_room(left: float) -> float` (`0.0` where `abs(left) <= USD_RESOLUTION`, else `left`), each with one comment line
  of why. `Amount.run_out` reads `usd_room(self.usd) <= 0`; `spend_book.py::_admits` reads `left = usd_room(left)` and
  counts the sends that fit as `int((left + USD_RESOLUTION) / each)`; `SpendBook.exhausted` (:366) reads
  `usd_room(left.usd) <= 0`; the refusal's words (`spend_book.py:502-506`) compute `left` by `usd_sum` and read
  `usd_room(left) <= 0`, so they say what the door decided. `_admits`' docstring gains one clause: room is read at
  `USD_RESOLUTION`. No other compare changes; nothing stores a `usd_room`.
- `domain/CLAUDE.md`: one rule line after the `TokenAccount` line (:11): "**A USD sum is `spend.py::usd_sum`, never
  rounded**: a part is filed as billed; a compare reads room through `usd_room`; a figure rounds only where a person
  reads it (`money_text.py`)." with
  `<!-- probe: git grep -cE "(^|[^_a-z])round\(" -- promptpotter/domain/spend.py promptpotter/domain/spend_rollup.py promptpotter/domain/money_fold.py == 0 -->`.
**Probes:** `git grep -cE "(^|[^_a-z])round\(" -- promptpotter/domain/spend.py promptpotter/domain/spend_rollup.py`
**12 → 0**; `git grep -c "round(total, 6)" -- promptpotter/application/evidence/read.py` **1 → 0**;
`git grep -c "def usd_sum" -- promptpotter` **0 → 1**; `git grep -c "usd_room(" -- promptpotter` **0 → 5** (its def,
`run_out`, `_admits`, `exhausted`, the refusal's words).
**Proof:**
- `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q`: all green, the
  designed red included.
- **The line check** (a throwaway script you do not commit; run it at base and at this link, each tree chosen by
  `PYTHONPATH`, over each campaign of every potter full leg and of the nested entry, each leg's `data` root, COPIED,
  as `PROMPTPOTTER_HOME`, after `landing.py::entry_root` and `land_at_entry`):
  `stores.campaigns.spend(campaign.root_hop, LINE_SPEND).spend.search_incurred_usd` against
  `stores.campaigns.metered_spend(campaign.campaign_id, "search_incurred").usd_amount`. Print per campaign both values
  and their difference. The planner read it at base on `potter/capped`, `capped-unmeasured`, `l4-pin`, `l4-authored`
  and the nested entry: equal on every campaign (the legs do not reach the desk gap; the designed red is the cap
  count, not this read). Expected at this link: `abs(diff) <= 1e-9` everywhere (a `None` line read, where a search
  part is unpriced, is printed and is no difference). A difference past it is attributed by part and stops the link.
**Gate:** § The trial's moves; anything else moved stops link 1, named (leg, decision, before → after). The trial summed
plainly, not by `math.fsum`: a derived figure that moves only in its last float place is named in the report, not a
stop; a moved decision or request is. **Parity:**
the five entry points read these sums through the same carriers; no adapter rounds money of its own
(`git grep -nE "round\(.*usd" -- promptpotter/presentation promptpotter/application/views`: name any hit in the
report's Symptoms, never edit it here).
**Ledger (this commit):** none (row 6 is struck at link 2).
**CHANGELOG:** § CHANGELOG, in this commit.

## Link 2: one sum function, no other (Symptoms 2-4; strikes row 6)
**The decision:** every USD add, subtract and sum of filed money left in the package goes through `usd_sum`:
- **Folded:** `spend_book.py::booked_sum` (:649-651) is deleted; its callers (`spend_book.py:735`,
  `openai_compat.py:387,415,557`, its import at `openai_compat.py:49`) call `usd_sum`, same rule. `usd_sum()` of no
  parts is `0.0`, where `booked_sum()` was `None`: so `_settled` keeps `None` for a close with no part, spelled
  (`None if not priced else usd_sum(...)`), and link 4 replaces that with its `may_have_billed` rule. A lone reply
  with no usage must not book `0.0` at links 2-3 (`harbor.py:1099` would add it as a bill).
- **Converted** (each a sum of filed parts, or a bound filed from one): `spend.py`: `Amount.plus` and `.less` (the
  `usd` axis adds through `usd_sum` INSIDE `_axis`'s guard, `.less` adding the negation; an `Amount`'s `None` is an
  axis left unbounded, never an unknown part, so it never reaches `usd_sum`; tokens stay `operator` ints),
  `Budget.bound_over` (:318), `SpendCount.counted` (:336-339 loses its hand
  sum and its "Unrounded" comment: `billed.plus(unreported).plus(set_aside)`), `UserSpend.sent_usd`, `.at_most_usd`,
  `.plus`, `.less` (the three USD fields; token fields stay ints), `Overshoot.past`; `money_fold.py`: `NodeCalls.plus`,
  `MoneyFold._cost_of`'s two differences; `bench/fork.py:194` (a fork's allotment), `bench/line.py:720` (a bench
  pass's reserve), `jobs/install_spend.py:91` (an install's over-face), `account_activity.py:97,99` (activity by
  period), `maintenance/landing.py:199,341` (each spells `UserSpend.sent_usd` by hand: they read `spent.sent_usd`).
- **Not a book sum, stays plain** (name each in the commit body): `spend_book.py::_past` (:167, one send's bound past
  a door's room: a compare), `sample_measurement.py:283,291`
  (a hold bound priced from a node's caps, never a bill), `head_to_head_price.py:121,267,301,311` (a price
  projection the `price-head-to-head` verb shows).
**Probes:** `git grep -c "booked_sum" -- promptpotter` **6 → 0**; `git grep -c "Unrounded" --
promptpotter/domain/spend.py` **1 → 0**; `git grep -cE "used_usd \+ (spent\.)?rate_priced_usd" --
promptpotter/application` **2 → 0**; the census grep re-run: every hit is `usd_sum` or in the named list.
**Gate:** decisions, requests and derived against link 1: unmoved on every leg but where a figure's last float place
moves. **Stop-if:** a leg with no usd cap moves a decision or request, or a capped leg's stop moves by more than one
cell: stop link 2, named, on link 1's green prefix.
**Ledger (this commit):** strike **Two derivations of a line's search spend differ in USD on equal tokens** (its
re-test: link 1's line check here and the lander's check 1 on the desk).

## Link 3: the payer rule reads the bound account only past `holds_own_sends` (row 3)
**Wrong (at base):** Symptom 6.
**Owns:** `wallet.py::cells_paid_by` (:47-55) and every holder: `backend.py::BackendClient.cells_paid_by` (:266-272)
and its five callers, unchanged (`backend.py:327` `run_query`, once per cell send; `bench/line.py:580`,
`initialization/open_cycle.py:63`, `origin.py:143`, `scoring/turns.py:266`); the two command-time holders,
`free_tier.py:64` and `admission.py:623`, which run before any scope binds an account (`launching.py:142,393,478,515`
and `pipeline_resolve.py:376,592` → `sends_on` / `campaign_sends` / `free_fence`; the account is bound later, at `runner/entry.py:151`,
`admission.py:397`, `:451`).
**The decision (the ledger's root):** `wallet.py::cells_paid_by(connector, providers, *, stores: Stores | None)`
returns `"host"` for a connector that does not hold its own sends, reading nothing; for one that does it reads the
keys of *stores* where its caller holds them outside a run (the two command-time holders pass `stores=stores`), else
of the bound account, read there and only there (`account_stores(...)`), as `sending_key` does.
`BackendClient.cells_paid_by` passes `stores=None` and keeps its signature; `account_stores` and its import leave
`backend.py`. Its docstring and `wallet.py`'s say the rule in one sentence; `protocol.py:238`'s citation stays true.
**Probes:** `git grep -c "account_stores" -- promptpotter/infrastructure/backend.py` **2 → 0**; the re-test's two
clauses as throwaways, printed at base and at this link: under a `RunScope` binding a spend book and no account,
(1) `BackendClient.cells_paid_by` on a `holds_own_sends=False` connector (as `run_query` at `backend.py:327` calls it)
returns `"host"`; (2) a remote cell scored there is admitted. If (2) cannot be built without a door outside this set,
it is NOT RUN with the door named.
**Gate:** decisions, requests and derived UNMOVED on every leg. B unmoved.
**Ledger (this commit):** strike **`BackendClient.cells_paid_by` asks for the bound account on a remote backend**,
its commit body naming the root it closed in the ledger's words.

## Link 4: an unknown part makes a USD sum unknown (last; its own stop-if)
**Wrong (at base):** Symptom 7.
**Owns:** `spend.py::usd_sum` (its `None` rule) and every holder that can hand it a `None` part, by grep
(`git grep -n "booked_sum\|booked_usd\|usd_sum(" -- promptpotter` after link 2, plus the hand spellings):
`spend_book.py::Admission` (`booked_usd` :682-683, `close` :717-723, `_settled` :735); `openai_compat.py`
(`_ParsedReply.booked_usd` :250-251, the accumulator :371, its adds :387, :415, :557, `_llm_response` :300);
`base.py::LLMResponse.cost_usd` (:135-144); `harbor.py::_sum_spend` (:883-896), `_AgentModel.chat` (:1086-1099) and
`.cost_usd` (:1127-1130); `fitness_fold.py::_step_cost` (:33-37). Readers of the total, whose code does not change:
`reuse_cache.py::LLMReuseCache` (banks `LLMResponse` whole; a replay prices `cost_usd` at :126 through `call_price`:
`None` → our rate, else unread), `harbor.py:1207,1227` → `_step_tokens` (a cell's `step_tokens`, rate-priced where
`cost_usd` is `None`), `fitness_fold.py`'s cost channel. **No link-2 site flips:** each passes floats, its `None`
guarded first (`Amount`'s `_axis`, `fork.py:194`, `account_activity.py:96-99`); `NodeCalls.plus`, `_cost_of`,
`landing.py:199,341`, `line.py:720`, `install_spend.py:91` sum float fields. Only the booked callers hand `usd_sum` a
`None`.
**The decision:**
- `usd_sum`: a `None` part makes the sum `None` (the float overload unchanged; the `float | None` overload returns
  `None` iff any part is `None`); the empty sum is `0.0`. Its docstring gains: an unknown part makes the sum unknown,
  never a smaller figure. The `domain/CLAUDE.md` rule line (link 1's) gains "an unknown part makes it unknown".
- `Admission.close` books `booked_usd` as `usd_sum` of its parts' reported bills (`CallPrice.cost_usd`), so a
  rate-priced or unread part makes it `None`, and a reply that reported its parts, none, books `0.0`. A close that
  reported NOTHING (`outcome.reported is None`) books `0.0` where the send could not have billed
  (`not outcome.may_have_billed`: never sent, refused before generation, a 4xx or 429 refusal) and `None` where it may
  have: the rule `harbor.py::_AgentModel.chat` holds (:1088). The book's own lines do not change (such a close files a
  `Release`; § Not here).
- `openai_compat.py:371`: the accumulator starts at `0.0` (no send closed yet is the empty sum), so `None` means only
  "a bill unknown". `LLMResponse.cost_usd`'s description: each send at the bill its provider reported, one that could
  not have billed at nothing; `None` where any send's bill is unknown, never a smaller price.
- The three hand spellings call `usd_sum`: `_sum_spend`'s `cost_usd` and its rate-priced sum (`bill_or_rate_usd` per
  entry, `None` where all reported), `_AgentModel.chat`'s running `_cost`, `_step_cost` (`None` for no step, as
  today); each loses the comment restating the rule.
**The cap compare and served figures (census, printed, no code):** every cap compare reads an unknown BILL at its
hold's bound (`money_fold.py::still_held` → `SpendCount.unreported`) and reads no booked total; no served figure reads
`LLMResponse.cost_usd` (it reaches the book only as a replay's price, `ReplayMetered`). Print
`git grep -n "booked_usd\|\.cost_usd\b" -- promptpotter` and place each hit in Owns or this paragraph; a hit in neither
stops link 4, named.
**Not here (named in the report, never edited):** a send that may have billed and reported nothing closes on the book
as a `Release`, at no cost (`Admission.close`'s docstring, `sample_measurement.py::cell_billing`'s `None`): that is
`roadmap.md` § "honest — every bill reconciled with the provider's" ("a backend cell that reports no usage shows its
cost as unknown, not $0"), whose fetch of the real bill is its fix.
**Stop-if (the call link 4 does not make; D5):** a replay whose price is unknown (`CallPrice.read == "unread"`) meters
`0.0` under a replay-pricing ceiling (`spend_rollup.py::metered`'s `0.0 if usd is None`, via
`MoneyFold._replayed`), so a `search_incurred` cap counts it free and no hold keeps it. Link 4 can only turn a replay
priced as a partial reported bill into one priced at our rate, or unread where no rate prices its model. Print, per
leg at link 3 and link 4, the count of `ReplayMetered` lines whose price reads `unread` on a campaign whose ceiling
meter is `search_incurred`. **If link 4 raises any count: stop link 4 on link 3's green prefix, named;** that leg
needs D5 first. Otherwise link 4 lands and D5 stands as a question (§ Questions).
**The second call link 4 does not make (D6; not a stop):** after link 4 a banked reply's `cost_usd` `None` means two
things: "no send reported a bill, our rate prices every token" and "a send may have billed and its bill AND tokens are
unknown". The replay cannot tell them apart, so it prices the second at our rate on the answered sends' tokens, a
smaller figure under the `rate_priced` label. Saying "unread" there needs a banked marker on `LLMResponse`: a shape
change (L moves) whose step cannot tell an old entry's `None` apart, so it would refuse every old reuse-cache entry
(a cache wipe, the operator's word). Link 4 does not add it; the report names it.
**Keys:** L unmoved: `LLMResponse`'s shape is unchanged (a description is not shape, `build_specs.py:110-124`).
Stored data, no step: the reuse cache's banked `cost_usd` keeps its type; an entry banked before link 4 from a call
with an unknown send keeps the partial figure it was banked with, which no step can tell from a whole one (the parts
are not banked): accepted as filed, named in the report. `SERVED_CONTRACT` unmoved. Decisions, requests and derived:
§ The trial (link 4).
**Proof (throwaways, printed at link 3 and link 4, never committed):** one chat call through the offline world's chat
door, built as `offline_world.py::throttled_once` is: (1) a 429, then a reply billing `0.01`: `cost_usd` reads `0.01`
at both links (a refused send books `0.0`); (2) a connection dropped after the send left (`httpx.RemoteProtocolError`),
then a reply billing `0.01`: `0.01` at link 3, `None` at link 4; that reply's replay out of the reuse cache, PRINTED
at both links (read, price read, USD): expected `reported 0.01` at link 3 and, at link 4, `rate_priced` on the
answered send's tokens alone (the lost send's tokens are banked nowhere), which is D6's case, not a stop; (3) no leg or fact reaches harbor, so
`_sum_spend` on four entry lists (all reported; reported beside rate-priced; one entry with neither; one entry) returns
at link 4 what it returned at link 3. A clause that needs a door outside the set is NOT RUN, the door named.
**Probes:** `git grep -c "all_reported" -- promptpotter/connectors/harbor.py` **3 → 0**;
`git grep -c "any(cost is None" -- promptpotter/domain/fitness_fold.py` **1 → 0**;
`git grep -c "booked: float | None = None" -- promptpotter/infrastructure/llm/openai_compat.py` **1 → 0**.
**Gate:** § The trial (link 4); anything else moved stops link 4, named. **Ledger (this commit):** none (Symptom 7
is filed nowhere; the commit body names it). **CHANGELOG:** § CHANGELOG's third bullet, in this commit.

## Successor (r16b): rows 1, 2 and 5, after holdout h16b and decisions D1-D3
Not links of this chain. Written here so the operator decides once and the holdout is briefed apart.
- **D1 (rows 1 and 2's semantics). Recommendation: the cap stays hard.** A hold stays what the node's declared caps can
  spend (an under-hold is the silent money loss, `tests/CLAUDE.md` § When a test exists); a send refused today only
  because OTHER cells' holds are out (settled spend leaves room) waits for a release instead; the planner
  (`SpendBook.fits`, from `turns.py::affordable`) reads every enclosing book the door (`SpendBook.hold` → `_levels`)
  refuses on, so an L4 inner walk never plans a cell its outer book refuses; a hold door's refusal is then the stop
  read's (`SpendBook.exhausted`), never earlier. The alternative, a cell held at its node's measured mean by default
  (the `overshoot` switch, `SpendBook.expected`, today on calls only), lets a cap be overshot by the cells in flight.
- **D2 (row 2). Recommendation: an agent episode is bounded by a context limit its node config declares and its
  adapter enforces** (`harbor.py::_AgentModel.get_model_context_limit` returns it, so terminus-2 summarizes against
  it, and `_sent_spend_bound` sizes each turn on it, default the model's window as today).
- **D3 (row 5). Recommendation: the outer row carries its inner run's bill as `step_tokens`** (one step per inner node
  that sent, read once off the account's book for the inner campaign), so its replay files parts at those prices;
  the reported `cost`/`tokens` keys it duplicates leave the row in a landing step; an outer row banked before it
  replays one UNREAD part (its bill unknown), never nothing.
- **h16b, the holdout to freeze on `scn/r16b` first:** a leg where two L4 inner runs contend near the outer's cap
  (fails unless no inner send is refused while the settled spend leaves room for it); `potter/capped` re-run at
  `FakeBackend.lag` 1 beside its lag-40 leg (fails unless both stop on the same cell); a second campaign on an L4
  outer leg's dataset that replays a banked outer cell (fails unless its first read files a replay part its incurred
  meter counts, or an unread one). Row 2's re-test is a paid run on #100's definition: the lander's.

## Lander's checks (on the desk, before landing; never the runner's)
1. **Row 6 on the desk:** on a COPY of the desk home, `.inner` included (without it the line reads 0.0), landed by
   `python -X utf8 -m promptpotter land-data` with `PROMPTPOTTER_HOME` at the copy, link 1's line check at the arc's
   tip over the four r31 lines: `abs(diff) <= 1e-9` each, each sum within 1e-9 of § ROWS IT CLOSES' trial column,
   printed with the command. Not so: restore the row with the amounts that differ.
2. `git diff 3071e44e3 <arc> -- tests/journeys scripts/offline_run.py scripts/offline_world.py scripts/leg_store.py
   scripts/gatehouse scripts/gate.py` is empty.
3. The § R16 heading line's "5 rows stand" and the table row (`| B 3 | R16 |`) read the rows left (six bullets
   stood at base, not five).
4. Re-shape § R16 with the operator: the heading becomes R16α's ("a money sum is never rounded"), DONE once check 1
   holds, with row 4 under it; rows 1, 2 and 5 move under R16β's heading ("a hold is what the node's declared caps
   can spend") with r16b's decisions in `roadmap.md` § Forks left to the operator.

## Report (`report.md`, pushed to `out/r16-report`, in common.md's form)
**The 400 words:** first line a checklist, each item `run` or `NOT RUN: <why>`: (1) the designed red green at link 1;
(2) the line check at base and link 1; (3) the filed-sum reader census; (4) `build_specs.py` and `build_ts_types.py`
byte-equal at each link; (5) equals-main at the tip; (6) link 3's two re-test clauses; (7) link 4's unread-replay
count per leg at links 3 and 4, and its `booked_usd` census; (8) any stopped link and its green prefix. Then per link its commit, +added / −deleted under `promptpotter/` and in test code
(`git diff --shortstat`), `test_lines` and `test_facts` before → after, and its probes before → after; `--digests`
both sides; per optimizer whether decisions, requests and derived moved.
**Appendices (no limit):** "Rows closed" (bold titles); "Standing under R16" (rows 1, 2, 4, 5 as above, and any
stopped clause) in place of common.md's "Rows to file"; "Symptoms"; the USD-sum census with each hit's fate; the
line check's table at base and tip; the equals-main verdict per leg; each fact deleted or rewired, with why; the base
sha and `git log -1 --format=%cd origin/main`; the lander's checks listed as owed.

## CHANGELOG (`### Fixed`, plain words; `CHANGELOG.md` under `[Unreleased]`; the first two in link 1's commit)
- **Spend adds up every bill.** Each bill and each replayed call was rounded to a millionth of a dollar before it
  was added, so spend read slightly low (about 0.02% of what was billed, up to 1.2% of replayed calls, up to 0.25% of
  a line's search spend), and two pages showing a line's search spend could disagree. Spend is now the sum of the
  bills as billed, rounded only where it is shown.
- **A spend cap stops at zero.** With exactly nothing left, a rounding leftover could let one more call through
  past the cap; it no longer does.
- **A call's cost is unknown when one of its sends' is** (link 4's commit). A call retried after a send that may have
  been billed, or one with an attempt that reported no price, recorded only the bills that were reported, as if they
  were its whole bill, and its cached replays repeated that smaller bill as the provider's. Its cost now reads
  unknown, and its replays are priced at our rate for the tokens they carry, labelled as our estimate.

## Questions for the operator (the runner asks none; the lander carries these)
1. **Split R16 as planned?** Recommendation: yes; R16α (this chain) closes rows 6 and 3, NOT the L4 rows 1 and 5,
   whose decisions come first; rows 1, 2, 5 go to r16b behind holdout h16b; row 4 keeps its Waits.
2. **D1:** keep worst-case holds; a send blocked only by others' holds waits; the planner reads every level.
   Recommendation: yes (the alternative overshoots a cap by the cells in flight).
3. **D2:** an agent episode's context limit is declared in its node config and enforced by its adapter.
   Recommendation: yes.
4. **D3:** an L4 outer row carries its inner bill as `step_tokens`; older banked rows replay as unread.
   Recommendation: yes.
5. **D5 (link 4's stop-if): a replay of unknown price under a COMPARE campaign's cap.** A Compare campaign's ceiling
   meters replays (`campaign.py::ceiling_meter` → `search_incurred`), and a replay whose price is unknown meters 0 there
   (`spend_rollup.py::metered`), with no hold to keep it: the cap counts it free. Recommendation: count it at the bound
   its node's caps declare, as an unread bill's hold is kept (`SpendBook.expected`), and serve it as unpriced; the
   alternatives are stopping the campaign at it, or re-sampling (a paid send) instead of replaying. Not D4: whether an
   unknown part makes a sum unknown is decided by architecture §0 and is link 4.
6. **D6: a replay of a call with a send of unknown bill** (§ Link 4). Recommendation: `LLMResponse` banks how many
   of its call's sends closed unread, and a replay with any reads `unread`; the reuse cache's older entries cannot be
   translated, so the landing refuses them unless the operator says to clear the cache. The alternative keeps
   link 4's reading (our rate on the tokens the answered sends carried).

## Symptoms demand
A smell you saw in a file the link owns is fixed there and named in that link's commit-body bullet "smells fixed"; one
that does not fit, and every smell in a file you do not own, is one line of the report's "Symptoms" appendix
(`file:line`, symptom, suspected root), never a ledger row (§ House rules 2). Already seen while planning, outside this
chain's set (report them, do not fix): `money_fold.py::MoneyFold._replayed` and `spend_rollup.py::metered` meter an
unpriced part at 0 USD (`0.0 if usd is None`) and `Filed.unpriced` names bills alone, so the book's search meter
cannot say a replay's price is unknown (D5, link 4's stop-if; `spend_rollup.py` is link 1's file, and link 1 never
touches that `0.0`); `harbor.py:1113` hands terminus's own tally `reply.cost_usd or 0.0` (no bill reads it; a
third-party type wants a float); `cycle_state.py:1045` folds an unread `reserve_usd` as `0.0`;
`spend_book.py::reserved` holds a cell at its worst case while `Admission` applies `SpendBook.expected` (D1);
`turns.py:589-591` raises the refusal when nothing of this walk is out, whoever holds the room (D1);
`inner/spawn.py:385`'s comment says a returned `step_tokens` bills twice, which `backend.py:465-470` does not (D3);
`money_fold.py::MoneyFold._cost_of` counts an overshooting call on a raw `past > was` (a float residue past a hold
counts one; unchanged by this chain, as `UserSpend` was unrounded at base);
`evidence/read.py::_spend_to_round` serves a round no rollup covers as 0.0 spent and sums `total_used_usd`, which
leaves out the rate-priced parts the cap counts (link 1 owns its sum, not its inputs: report it).
