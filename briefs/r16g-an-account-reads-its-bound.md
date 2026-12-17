# r16g: an unpriced count is a count of parts: an account's spend reads `≥` on a bill nothing priced, or on a count not kept, and is lent as before; a lift's absence names search parts

## House rules
**Model: Opus.** **BASE: `<BASE>`** = the sha `git rev-parse origin/release/next` prints after a fresh fetch, with
r16c (all three links) and r24f-2 (`398f4b024`) landed in it. Record it and use it everywhere. **No designed red:**
every check is green at BASE.

Every `file:line` below was read at release/next `655ae9cb9` (r16c, r24h and r14c in). A chain landed after it moves
lines (r18e: `steps.py`, `landing.py`, `migration.py`): recount each at BASE; the def is the cite, the line a hint.

`briefs/common.md` binds you; where it differs, this brief wins. **It differs:**
1. **The judge restates the rule; its hunk is yours only where census 4 shows it proves what no probe does** (lead,
   2026-12-17). `tests/journeys/served_leg.py::row_spend_is_its_own_filed_bill` encodes the token rule the operator
   replaced on 12-17: its floor (`:446`, `floor |= read == "unread" and line["input_tokens"] + line["output_tokens"] >
   0`), its docstring's "(a bill read `unread` on a line that sent tokens)" (`:434`) and its failure message (`:450`,
   `' and tokens no rate prices' * floor`). It judges `(*_BILLED, *_L4, (FULL, REBASED))` (`:1710`). The old rule and
   the new differ only on an unread bill whose line sent no token.
   - **Census 4 names no judged leg filing one** (expected: `capped-unmeasured`, whose row-2 cells file one,
     `offline_world.py:993-998`, is not judged): **no hunk.** Both rules agree on every judged leg, the judge stays
     byte-for-byte and green, and the row's re-test is link 1's probe 5. The report hands the lander the judge's
     re-statement (the three spots above) as a holdout change landed apart (`tests/CLAUDE.md` § The holdout).
   - **Census 4 names one:** the hunk is yours, link 1's, and no other, named in its body. **The rule:** the floor
     reads `floor |= read == "unread"` (a bill is a floor wherever it reads unpriced: `PriceRead` `"unread"` is
     `price.usd is None`, `records/money.py:58`, the reading `bill_paid` owns from link 1), its docstring sentence
     saying the same. **A judge-message hunk, words only:** the message's `' and tokens no rate prices'` reads
     `' and parts at no known price'`; it moves no assertion. No leg added to its `Invariant` row, no other rule
     touched. Under `--against <BASE>` the rule stays green on every leg; red: stop link 1, named.
   - **`<BASE>` already re-states it** (probe 4b's judge grep prints nothing at BASE: the lander landed it apart):
     no hunk either way.
2. You file NO ledger row and edit no line of `CHANGELOG.md`, `docs/specs/code-debt-cleanup.md` or
   `docs/specs/roadmap.md`: each row closed, each line reworded and each CHANGELOG line rides your report, verbatim.
3. `python scripts/gate.py --against <BASE>` takes the revision. No xdist, no WSL gate. The co-author line names the
   model you run as.
4. Save every ~20 minutes: a `wip:` commit pushed to `wip/r16g`; commit as soon as a link's first edit compiles.
5. `scripts/complexity_ledger.py::BASELINE` and every generated file (`landing_key.json`, `served_contract.py`,
   `webapp/lib/api/types.generated.ts`, `webapp/lib/served-values.generated.ts`, `docs/specs/*.generated.json`) you
   regenerate by its script on your branch; the lander regenerates each after the cherry-pick. A BASELINE raise names
   its reason in that link's body and the report.
6. **Your fence is lifted for link 2's step home alone** (`tests/edges/step_homes/<link 1's L>/`), beside
   differs-1's hunk where census 4 calls for it.
7. **`doc-claims` reads red from link 2 on, on one citation alone:** R16's row "A cost per lift's absence…" cites
   `domain/bench.py::CostAbsence.UNPRICED_TOKENS`, which link 2 deletes, in the lander's file. Expected, named in
   link 2's body; `gate.py --changed` is green but for it. Any other `doc-claims` red is yours to fix in your files.

**NOT LANDED (on `origin/release/next`; otherwise stop, saying which link's mark stands):** `git grep -c
"UNPRICED_TOKENS" origin/release/next -- promptpotter` prints `bench.py:3` (link 2), and `git grep -c "unpriced_parts"
origin/release/next -- promptpotter/domain/records/money.py` prints nothing (link 1).

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r16g origin/release/next`. If `origin/wip/r16g` exists,
continue from it (common.md § successor). Push only `wip/r16g`, `arc/r16g`, `out/r16g-report`.

**WAITS-ON (content checks on `<BASE>`; the figure in brackets is what each prints at `655ae9cb9`; a false one stops
you, NOT RUN, named):**
- **r16c landed, all three links** (it holds `money_fold.py::MoneyFold._replayed` / `_cost_of` and
  `records/money.py::ReplayMetered` beside your defs there): link 1, `git grep -c "bound: Budget | None" <BASE> --
  promptpotter/domain/records/money.py` prints a count [1]; link 2, `git grep -c "closed_unread" <BASE> --
  promptpotter/infrastructure/llm/spend_book.py` prints a count [3]; link 3, `git grep -c "unread_sends" <BASE> --
  promptpotter/domain/scoring.py` prints a count [4].
- **r24f-2 is in BASE** (it rewrote `LifetimeSpend.of`'s floor line and `account_activity`'s `rate_priced_text`
  call): `git merge-base --is-ancestor 398f4b024 <BASE>` exits 0 [0].
- **r24h is in BASE** (it rewrote `money_text.py`'s heading words and the lines beside yours in
  `answers.py::install_spend`, and its import): `git grep -c RATE_PRICED_LABEL <BASE> --
  promptpotter/application/views/render/answers.py` prints nothing [nothing].
- **r16f is not running** (it runs after you: it holds `records/money.py` and `spend_rollup.py`'s sums):
  `git ls-remote origin refs/heads/wip/r16f refs/heads/arc/r16f` prints nothing [nothing].
- **r18e, landed or running beside you, is never a stop.** Print whether its link 2 is in `<BASE>`: `git grep -c
  "def pending_steps" <BASE> -- promptpotter/application/maintenance/landing.py` prints 1 where it is [nothing]. It
  decides who stamps link 2's step home (§ Link 2).
- **BASE is green:** `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q`
  passes. Any red stops you, named.
- **Print, never assume, the keys you leave:** `landing_key.json`'s `key`, the to-key of `steps.py::STEPS`' last
  `Step` (unequal to the key: stop, NOT RUN), and `served_contract.py::SERVED_CONTRACT`.

**Every link ends the same way:** its probes printed before → after, `python scripts/gate.py --changed` green
(differs-7's one citation excepted), one commit whose subject names `r16g link N` and whose body keeps common.md's
form (three one-line bullets, under 1000 characters: probes; the lines the report carries for the lander; smells
fixed), then `git push origin HEAD:refs/heads/wip/r16g`. A resume starts at the first link `git log --oneline
origin/wip/r16g` lacks. **No paid call.**

## ROOT, and what is decided
**R16 · One book; a hold is what the node's declared caps can spend; a door reads money once**
(`docs/specs/code-debt-cleanup.md` § R16). This chain's part: **an unpriced count is a count of parts.** A money sum
that leaves out a part nothing priced, or whose count of such parts was not kept, reads `≥`; a token count never
stands for that count.

**Decided by the operator (2026-12-17; build it, never reopen it): split readers.**
- **The account's spend line reads the count.** A bill nothing priced is one part, a token counted or not; a refund
  line whose count was not kept is not counted; either reads `≥`. Its readers: `money_text.py::LifetimeSpend` (the
  account panes through `read_params.py::coupon_status`, a tree row through `hierarchy_listing.py::_spend_figure`),
  the Activity pane (`account_activity.py`) and the admin's `install_spend` (its bills and its flag).
- **Admission and lending keep reading what they read:** what is drawn is `Money.unpriced` (an unpriced bill's bound,
  `still_held`) and `UserSpend.unreported_usd` inside `at_most_usd`; the grace (`money_admit.py:211,277`) keys on the
  tokens no rate prices, as today. So a zero-token bill at no price and a refund whose count was not kept move no
  coupon's lending. `preflight.py::check_cap_funds_round` is read, never edited: it reads the run's cap and a cell's
  billed price (callers `preflight.py:140`, `:181`, `head_to_head_price.py:329`), no `held` and no account floor; the
  row's `held.usd` cite is stale, and the lander corrects it in the struck row (§ Report, ledger lines).
- **`account_activity.py`'s own fold of bills** (`unpriced[i] += bill.tokens`, a second spelling of `bill_paid`'s
  test) is a duplicate: it reads the one fold.
- **Data:** "its fine if any data is gone. we want a clean beautiful codebase." A refund line filed before kept no
  count of the parts it gave back; the step does not re-join the book's bills to derive one: it reads not counted.

**ROWS IT CLOSES (the strike is the lander's, from your report):**
- **"An account's `≥` keys on tokens: a bill at no price that counts no token marks nothing"** (link 1). Re-test: an
  account whose only bill at no price counts no token reads `≥` on its spend line and is lent what it was lent before:
  link 1's probe 5, once census 4 confirms no judged leg files such a bill. `row_spend_is_its_own_filed_bill`
  restates the rule; it proves it on a leg only where census 4 names one (differs-1), and is green on every leg
  either way.
- **"A cost per lift's absence names tokens where it means parts"** (link 2). Re-test: `git grep -c "UNPRICED_TOKENS"
  -- promptpotter` prints nothing.

**MEASURED (the planner, read-only, on the desk's data home, 2026-12-17):** one account book (`projects/default`):
136,331 holds, 135,676 bills, 291 releases, 50,680 replay lines; **0 bills at no price (so 0 counting no token) and 0
refund lines: 0 of 1 accounts hold either.** No file there files a lift's absence `unpriced_tokens` (139 `bench_scored`
lines and 33 `export.json` read `no_lift`; 87 and 88 file no absence). The live box was not read, and the chain never
reads it: how many of its accounts hold a refund line, each of which reads `≥` from link 1 on, is the lander's read
before release (§ Lander's checks).

## File set (every file the chain may edit; any other is a cut)
- **Link 1:**
  - `promptpotter/domain/spend.py`: `UserSpend` (one field, `plus`, `less`, one property), `bill_is_floor` (its
    docstring alone), and `parts_sum` (new: `spend_rollup.py::_counted` moved down beside `usd_sum`, renamed).
  - `promptpotter/domain/spend_rollup.py`: `_counted` deleted, its four calls (`SpendBucket.bank` twice,
    `SpendBucket.absorb`, `SpendRollup._retotal`) reading `parts_sum`, and the `domain.spend` import block. No other
    def.
  - `promptpotter/domain/money_fold.py`: `bill_paid` alone.
  - `promptpotter/domain/records/money.py`: `BankedSpend` alone.
  - `promptpotter/domain/money_text.py`: `LifetimeSpend.of`, one new def `unpriced_parts_text`, the import block.
  - `promptpotter/domain/money_admit.py`: `Coupon` (one property), one condition each in `AccountWallet.refused` and
    `wallet_on`, the import block.
  - `promptpotter/application/account_activity.py`: `account_activity` and its imports.
  - `promptpotter/application/views/render/answers.py`: `install_spend` alone, three lines: its two bills (`:202`,
    `:222`) and its one flag (`:215-216`); and the `money_text` import line (`:38`). Nothing else there.
  - `promptpotter/application/maintenance/steps.py`: one step at the `STEPS` tail, translator `None`.
  - `tests/journeys/served_leg.py`, only where census 4 calls for it: differs-1's hunk in
    `row_spend_is_its_own_filed_bill` (its floor line, its docstring sentence, its judge-message words).
- **Link 2:** `promptpotter/domain/bench.py` (`CostAbsence`, `COST_ABSENCE_WORDS`, `LiftCost.of`);
  `tests/rules/test_run_standing.py:285` (the member's re-point); `steps.py` (one new translator def, one step at the
  tail, `_mend_export_benches` and its two older callers' mends: § Link 2); `tests/edges/step_homes/<link 1's L>/`
  (one home).
- **Read, never edited:** `preflight.py`, `hierarchy_listing.py`, `read_params.py`, `store/account_spend.py`,
  `maintenance/landing.py` (`_refunds`: census 2), `infrastructure/llm/spend_book.py` (`SpendBook._spent` builds a
  `UserSpend` positionally; r16f's), `commands/dispatcher.py`, `commands/measuring.py`, `domain/export.py`.
- **NOT in the set:** the judge past differs-1's hunk (`tests/journeys/`, `scripts/offline_run.py`,
  `scripts/offline_world.py`, `scripts/leg_store.py`, `scripts/gatehouse/`, `scripts/gate.py`); `tests/edges/test_host_coupon.py` (its
  `_UNPRICEABLE` door (`:112`), a bill of 500,000 tokens at no price lent `UNPRICED_GRACE_USD`, is the lending's
  guard: it stays byte-for-byte and green); any hand edit under `webapp/`.
- **RUNS BESIDE: r18e alone** (its brief: `git show origin/brief/wave-5:briefs/r18e-a-step-reads-only-its-own-files.md`).
  r10e, r02c, r21b, r14b, r24h, r14c and r16c have landed. **The one file both edit is `steps.py`:**
  - **r18e's defs there:** the import block (its § Link 4 rules a step imports only the stdlib, `migration.py` and
    listed file primitives: nothing from `promptpotter.domain`, no table of today's); one empty `Step` at the tail
    (its link 1); `_mend_pipelines` (new), `_outer_rows_carry_their_inner_bill` and
    `_cell_rows_count_their_unread_sends` (its link 3, beside `migration.py::StepTree.lines` / `write_lines`, which
    gain gzip for `.gz` and stay callable); every def its § Census names (the steps reading a live model and their
    helpers: `_filed_codes`, `_fork_asks_are_starts`, `_wipe_cycles`, `_campaigns_lie_with_their_asker`,
    `_null_levels_say_why` and `_unread_replays_drop_their_campaigns` among them).
  - **r16g's defs there:** two `Step`s at the tail (link 1's, translator `None`; link 2's), link 2's one new
    translator def, `_mend_export_benches` and the two mends `_readings_name_their_arm` and `_walks_bound_their_pool`
    hand it (§ Link 2). r16g adds no line to the import block and edits no other def. It calls `_mend_lines`,
    `_mend_ledgers`, `_ledgers`, `_raw_rows`, `_LEDGER` and `_WORKSPACES` and never edits them.
  - Each chain appends at the `STEPS` tail; the lander re-chains the from-keys.
  - At claim and before each link, print `git diff --stat <BASE> origin/wip/r18e -- promptpotter/application/maintenance/steps.py`
    and read its hunks. One inside a def r16g edits or calls (above) stops that link on the green prefix, named;
    r18e's hunks in its own defs, the import block and `StepTree.lines` / `write_lines` are expected.
  - r24i (not briefed) will hold `answers.py`'s hand wording (R24's "The terminal words a served value by hand"):
    your lines there are the bill's reading, its flag and their import, never the "billed + priced at our rate"
    words.
  - **Never beside r16f.**

**THE BAR:** readability first; names distinct and self-describing; every decision is made below. Where the tree
contradicts one, stop that link on the green prefix and say which, never redesign.

## Symptoms at BASE (read before link 1; each fixed in the link named)
1. `money_fold.py::bill_paid` files a bill at no price as `UserSpend(0.0, tokens, tokens)`: its only mark is its
   token count, so one counting no token marks nothing (link 1).
2. `money_text.py::LifetimeSpend.of` reads `bill_is_floor(spent.unpriced_tokens)` for `≥`, and its caveat words
   tokens "so the token unit binds" for a floor (link 1).
3. `account_activity.py::account_activity` partitions each bill by hand (`cost_usd` / `rate_priced_usd` / else
   `unpriced[i] += bill.tokens`) and words the window's bill as `sum` over per-bucket sums (link 1).
4. `money_admit.py` spells the grace's mark twice, `bill_is_floor(spent.unpriced_tokens)` in `AccountWallet.refused`
   (`:211`) and `bill_is_floor(coupon.spent.unpriced_tokens)` in `wallet_on` (`:277`): one `Coupon` property (link 1).
5. `views/render/answers.py::install_spend` flags an account `{n} unpriced` on its token mark (`:215-216`), and words
   the install's and each account's bill `usd_text(…used_usd)` with no `≥` where a part went unpriced (`:202`,
   `:222`) (link 1).
5b. `tests/journeys/served_leg.py::row_spend_is_its_own_filed_bill` reads a floor only where an unread bill's line
   sent tokens (`:446`), the token rule the operator replaced on 12-17, and its message words tokens (`:450`)
   (differs-1: link 1's where census 4 calls for it, else the lander's, apart).
6. `records/money.py::BankedSpend`'s docstring says a tombstone banks it; only a refund does (`landing.py::_refunds`,
   `ChargeBook.refund`) (link 1).
7. `spend.py::UserSpend.less` negates every field generically, which a count not kept cannot take; `bill_is_floor`'s
   docstring says "(or tokens)" (link 1).
8. `spend_rollup.py::_counted` is the one sum of counts, private to the rollup, where `UserSpend` needs it (link 1).
9. `bench.py::CostAbsence.UNPRICED_TOKENS` files `unpriced_tokens` for "search parts unpriced" (link 2).
10. `steps.py::_mend_export_benches` (`:270`) writes and counts every export holding a bench, moved or not, where its
    sibling `_mend_drafts` (`:284`) writes and counts only a moved draft: a second walk over a home holding a bench
    export counts (link 2).

## The keys
- **L moves at each link, one step each.** Check at every link with `python scripts/build_specs.py`; name old → new.
  - Link 1: `kinds.charges` alone (`BankedSpend` gains `unpriced_parts`, reached through `ChargeLine`; translator
    `None`).
  - Link 2: `CostAbsence`'s value reaches seven rows (introspected at `655ae9cb9`): kinds `cycle ledger`,
    `draft ledger`, `workspace ledger`, `cycle export`, `draft export`; table `record`; command `held-out`.
    `workspace ledger` and `tables.record` move by schema reach alone (the ledger's `RECORDS` union holds
    `BenchScoredRecord`): census 3 proves no workspace `events.jsonl` files a `bench_scored` line, so the step does
    not walk it.
  - Any other row moving stops that link, named.
- **P:** **unmoved at link 1** (`UserSpend` and `BankedSpend` are served nowhere; `LifetimeSpend` keeps its fields,
  only its words move): run `python scripts/build_ts_types.py` and print that it rewrites nothing. **Moves at link
  2:** the `CostAbsence` literal (`types.generated.ts`) and `COST_ABSENCE_WORDS`'s key; old → new.
  `served-values.generated.ts` is rewritten by the gate's `served-values` check off the leg roots: commit what it
  wrote, name each value that moved.
- **T unmoved:** `--digests` line-equal at BASE and tip. **B unmoved:** no decision reads an account's `≥`, the grace
  or a lift's absence.
- **The legs under `--against <BASE>`:** decisions and requests UNMOVED on every leg.
  - Link 1: raw homes UNMOVED (no leg files a refund; no bill line moves). Derived files move on a leg whose account
    book holds a bill at no price, on its spend words alone: a tree row's or an account's Spend gains `≥` where such a
    bill counted no token (the planner expects `potter/capped-unmeasured`, whose tree row read `Spend $0.0947 (up to
    $0.675 more unreported)` at `50807c6ac`; not re-run since r16c touched that leg's cost path), and the floor caveat
    words parts.
  - Link 2: a leg whose bench filed `unpriced_tokens` at BASE (census 4) moves raw on that one value, in its
    `bench_scored` line and its `export.json`, and derived where it is served.
  - Any other move stops that link, named.
- **`doc-claims`:** red from link 2 on for R16's row citing `CostAbsence.UNPRICED_TOKENS` alone (differs-from-common
  7); the lander's ledger edit turns it.
- **Named for the operator before it runs (the stub repeats it), in plain words:**
  - *After link 1:* an account refunded before this landing reads `≥` on its spend for good: the refund never kept
    how many bills at no price it gave back, and nothing re-derives it. The desk's one account holds no refund; the
    box's count is the lander's read before release. An account whose bills include one at no price that reported no
    tokens reads `≥` where it read an exact figure, and the admin bot's install spend shows `≥` on such a bill.
    Nobody is lent more or less.

## Proof, tests and the holdout
- **No link adds a test function** (`tests/CLAUDE.md`). Lending less refuses visibly and lending more turns the
  `_UNPRICEABLE` door red, so no admitted loss is left.
- **The row's re-test is link 1's probe 5**, a throwaway printed in the report, once census 4 confirms no judged leg
  files an unread bill on a line that sent no token. `row_spend_is_its_own_filed_bill` restates the rule: where no
  judged leg files one, the old rule and the new agree on every leg it judges, so it proves nothing new and stays
  byte-for-byte; where census 4 names one, differs-1's hunk lands and the judge proves the rule on that leg.
  `row_spend_is_its_own_filed_bill`, `round_bills_as_filed`, `a_cost_no_bill_can_be_is_kept_unread` and
  `a_send_never_bills_past_its_hold` stay green on every leg at every link.
- **Link 2 owes a step home** (`tests/CLAUDE.md` § Step homes; `tests/edges/test_step_homes.py` refuses a
  translator no home bites): no committed home (their `unpriced_tokens` are spend buckets' keys) and no file on the
  desk holds the absence `unpriced_tokens`. Its recipe is in § Link 2; bytes untouched after; its file count and
  bytes in the body. Link 1's step has no translator and owes none.
- **The holdout is not yours** past differs-1's hunk. A judge file calling a def whose signature you change is a
  re-point hunk, named in the body, and nothing else there moves; you expect none.
- **At the tip:** common.md § Proof at the tip, with `--against <BASE>` and `--digests` both sides.

## What the planner trialled, and what it did not
- **Read:** the desk's data home (§ MEASURED, a throwaway script, read-only); `money_text.py`, `account_activity.py`,
  `answers.py`, `served_leg.py` and `steps.py` at `655ae9cb9` (the shape you meet); the fold checkpoints'
  code key (`read_model.py::_code_key` hashes the whole package, so no pickled `Money` outlives the field); the
  committed homes (no `refund` line; one bench export, `4bfc9499eab3e86b`'s, absent `no_lift`).
- **NOT trialled:** either link as code, link 2's step home, and which leg files what. Whether
  `potter/capped-unmeasured` (or any leg) files a bench absence `unpriced_tokens` at BASE, which leg reads a priced
  lift, and whether any judged leg files an unread bill on a line that sent no token (or any `_L4` or REBASED leg an
  unread bill at all) is census 4's. A prediction the build contradicts is a stop, never a number to match.

## Order
Census (no commit), link 1 (the account), link 2 (the absence).

## Census (no commit; its output opens the report)
1. **The mark's holders:** `git grep -n "unpriced_tokens\|bill_is_floor(" -- promptpotter`, each placed: a wording
   read (→ `UserSpend.bill_floor` / `unpriced_parts_text`), a lending read (`money_admit.py`'s two →
   `Coupon.drew_unpriced_tokens`), or not `UserSpend`'s (`SpendBucket`'s, `l4/proxies.py`, `steps.py`,
   `campaign_config.py`: untouched).
2. **Constructors and compares:** `git grep -n "UserSpend(\|BankedSpend(\|ZERO_SPEND\|\.less(" -- promptpotter
   tests`, each placed. `landing.py::_refunds`'s `billed != ZERO_SPEND`: from link 1 a torn mint whose one bill at
   no price counted no token files a refund carrying that part, which nets it as a priced refund nets its dollars:
   expected, named, never edited. `SpendBook._spent`'s `UserSpend(…, 0)` takes the count's default: print every
   reader of `SpendBook.spent`. It states 0 for a count it never took (`spend_book.py:343`): a row for r16f whatever
   its readers read (the unobserved is never 0), never an edit; name in that row any reader of `bill_floor`.
3. **Every filed home of a `LiftCost`:** `git grep -n "BenchScore\|LiftCost" -- promptpotter/domain/records
   promptpotter/domain/export.py promptpotter/domain/command_events.py promptpotter/infrastructure/data_root.py`, and
   every kind `commands/dispatcher.py::keeps_answer` (`:291`) keeps whose answer holds a `LiftCost` (`held-out`,
   answering "task" with a `BenchScore`, the only one at `655ae9cb9`). Each placed: translated by link 2's step (a
   `bench_scored` line of a cycle's or a draft's ledger, an `export.json`, a kept answer on a `command_ack` line of an
   account's command log) or a derived checkout nothing reads back (`dashboard.json`, `index.json`, the round files:
   print the reader check that proves it). Print the writers of `BenchScoredRecord` (`git grep -n
   "BenchScoredRecord(" -- promptpotter`: `bench/line.py::declare_line_bench` alone at `655ae9cb9`, onto a cycle's
   ledger) and the count of `bench_scored` lines in every workspace `events.jsonl` census 4's legs and the committed
   homes hold (expected 0): `workspace ledger` and `tables.record` move by schema alone.
4. **Over BASE's offline run** (the WAITS-ON run): per leg, its account book's `refund` lines, its bills at no price
   (by zero and non-zero tokens), its `bench_scored` absences by value, and whether a `bench_scored` reads a priced
   `lift_per_usd`. Per leg `row_spend_is_its_own_filed_bill` judges (`served_leg.py::INVARIANTS`: `_BILLED`, `_L4`,
   `(FULL, REBASED)`), its cycles' unread bills (own and nested lines) by whether the line sent tokens. This names
   link 1's derived movers, link 2's home source, and whether differs-1's hunk lands.
5. **Keys and counts at BASE:** L, the `STEPS` tail, P, `--digests`; `package_lines`, `test_lines`, `test_facts`.

## Link 1: an account's `≥` reads its count of parts; its lending reads what it read
**Wrong (at base):** Symptoms 1-8, and 5b where census 4 calls for differs-1's hunk.
**Owns:** link 1's files above.
**Decisions:**
- **`UserSpend.unpriced_parts: int | None = 0`, its LAST field,** so every positional constructor stands
  (`_unpriced_of`, `SpendBook._spent`, `ZERO_SPEND`): how many bills went at no price, a token counted or not;
  `None`, not counted. It reads as `SpendBucket.unpriced_parts` does (r16e2). `unpriced_tokens` stays: the grace
  and its refusal's sentence read it.
- **`plus`** sums the count through `parts_sum` (one not counted makes the sum not counted); **`less`** negates each
  figure and keeps a count not counted not counted, never negating `None`.
- **`UserSpend.bill_floor`**, a plain property, `bill_is_floor(self.unpriced_parts)`: every wording read of an
  account's floor reads it. `bill_is_floor`'s docstring drops "(or tokens)".
- **`bill_paid`:** a bill at no price files `unpriced_parts=1` beside its tokens as today; a priced one files 0.
- **`BankedSpend`** banks `unpriced_parts: int | None = None`, its last field; `of` copies it; `spend` stands (it
  splats). Absent reads `None`, the one shape's word for "how many parts this refund gave back was not counted": every
  refund line filed before reads it, and no translator rewrites them (§ The step, below). Its docstring says a refund
  banks it, the parts it gives back netted as its dollars and tokens are, and why absent is `None`.
- **`money_text.py::unpriced_parts_text(parts: int | None) -> str`** is THE wording of the count: `1 part at no known
  price`, `3 parts at no known price`; `None`: `parts at no known price, how many not kept`. `LifetimeSpend.of`
  reads `floor = spent.bill_floor`; its floor caveat is `f"{unpriced_parts_text(spent.unpriced_parts)}: the dollar
  figure is a floor."` (the token sentence and "so the token unit binds" go). `bill_is_floor` leaves the imports.
- **One reading of a `UserSpend`'s bill** (lead, 2026-12-17): `LifetimeSpend.of`'s `bill_text(spent.used_usd,
  floor=floor)` is its one spelling. Every other site reads `LifetimeSpend.of(x).bill`, as
  `hierarchy_listing.py::_spend_figure` does (`:110`): each of the three below holds a `UserSpend`. No
  `bill_text(…, floor=….bill_floor)` is spelled anywhere else.
- **`money_admit.py::Coupon.drew_unpriced_tokens`**, a plain property, `self.spent.unpriced_tokens > 0`; its
  docstring states the operator's rule (the grace keys on tokens no rate prices, never on the part count).
  `AccountWallet.refused` and `wallet_on` read it in place of `bill_is_floor(…unpriced_tokens)`; the refusal's
  sentence (`{tokens} tokens no rate prices, so at most … more is lent`) stands. `bill_is_floor` leaves the imports.
- **`account_activity`:** each bill is read once, through `bill_paid(bill).total`: its `used_usd` into its series (an
  unbilled call adds 0, as the field says) and the window's `UserSpend` folded by `plus`. `bill` is
  `LifetimeSpend.of(window).bill`, then `rate_priced_text(window.rate_priced_usd)` as r24f-2 left it. The
  `rate_priced` and `unpriced` lists go; the window's bill is one fold, never a `sum` of per-bucket sums. Series,
  tokens, requests and peaks stand.
- **`install_spend`** (lead, 2026-12-17: the `≥` is one edit in a def this link owns, so it lands here, never filed):
  its two bills read `LifetimeSpend.of(total).bill` (`:202`; `InstallSpend.total` is a `UserSpend` folded by `plus`)
  and `LifetimeSpend.of(spent).bill` (`:222`; `spent` is `PaidSpend.total`, a `UserSpend`) where they read
  `usd_text(…used_usd)`; its flag (`:215-216`) reads `if spent.bill_floor:
  flags.append(unpriced_parts_text(spent.unpriced_parts))`; the `money_text` import line (`:38`) gains both names.
  The "billed + … priced at our rate" words stand: they are R24's row, r24i's.
- **The judge** (differs-1): no hunk unless census 4 names a judged leg filing an unread bill on a line that sent
  no token. Then its floor line (`:446`), docstring sentence (`:434`) and judge-message words (`:450`) ride this
  link's commit, each named in its body.
- **The step** (the `STEPS` tail, from the key BASE holds; why `r16g link 1: a refund banks the parts it gives back;
  one filed before reads not counted`): `translate=None`, as r21b link 1's `fe2f576b → 8538d79c` (a field gained).
  No translator, because none could be proven: no committed home holds a `refund` line (0 in each of the three
  `money_book.jsonl` at `655ae9cb9`) and no offline leg refunds, so a translator writing `null` would bite on no home.
  The `None` default reads pre-landing lines alone, since no new write files `None`. It owes no step home
  (`tests/CLAUDE.md` § Step homes binds translators). No file moves.

**Probes (before → after):**
1. `git grep -c "bill_is_floor(" -- promptpotter`: `account_activity.py` 1, `money_admit.py` 2, `money_text.py` 1
   → nothing; `spend.py` and `spend_rollup.py` alone.
2. `git grep -c "unpriced_tokens" -- promptpotter/domain/money_text.py promptpotter/application/views/render/answers.py`:
   2 / 2 → nothing.
3. `git grep -c "bill_paid" -- promptpotter/application/account_activity.py`: nothing → 2.
4. `git grep -c "def _counted(" -- promptpotter`: `spend_rollup.py` 1 → nothing (the open `"def _counted"` also
   matches `jobs/registry.py::_counted_on`); `git grep -c "def parts_sum" -- promptpotter/domain/spend.py`: nothing → 1.
4b. `git grep -c "usd_text(total.used_usd)\|usd_text(spent.used_usd)" --
   promptpotter/application/views/render/answers.py`: 2 → nothing. `git grep -c "LifetimeSpend.of(" -- promptpotter`:
   `hierarchy_listing.py` 1, `read_params.py` 2 → plus `account_activity.py` 1 and `answers.py` 2. `git grep -c
   "floor=.*bill_floor\|bill_text(" -- promptpotter/application/account_activity.py`: 1 → nothing. `git grep -c
   'unread" and line\["input_tokens"\]' -- tests/journeys/served_leg.py`: 1 → 1 with no hunk, nothing with it.
5. A throwaway (printed, never committed), run at BASE and at link 1 through the production doors: one account book
   holding a host bill at no price that counts no token on a hold bound in dollars, beside a priced one.
   - `LifetimeSpend.of(account_bill(book).host).bill` reads `$X` at BASE and `≥$X` at link 1.
   - `money_admit.py::wallet_on`'s `headroom` prints equal at both.
   - At link 1: a refund of it filed through `ChargeBook.refund(unit, BankedSpend.of(…))` nets the part (`≥` gone,
     headroom as the coupon's refund makes it), and a refund line of BASE's shape (no `unpriced_parts` key), read
     back at link 1, reads `≥` with the same headroom.

**Proof:** probe 5, the row's re-test; `row_spend_is_its_own_filed_bill` green on every leg it judges (byte-for-byte,
or with differs-1's hunk where census 4 called for it); `test_host_coupon.py` green, unedited;
`tests/edges/test_step_homes.py` green (every home walks the new step, moving nothing).
**Stop-if (report, never patch):** a lending read needs the part count (a headroom moves in probe 5); a served
model or a webapp file must change (P moves); a `spend_book.py` def must change; a reader of `UserSpend` outside
census 1-2 needs a hunk; a leg's decision or request moves; a raw home byte moves; the judge reads red on any leg,
or needs a hunk where census 4 named no judged leg, or one past differs-1's.

## Link 2: a lift's absence names search parts
**Wrong (at base):** Symptoms 9 and 10.
**Owns:** link 2's files above.
**Decisions:**
- **`CostAbsence.SEARCH_PARTS_UNPRICED = "search_parts_unpriced"`** replaces `UNPRICED_TOKENS`. The value is distinct
  from the `unpriced_parts` field that counts such parts (grep it). `COST_ABSENCE_WORDS` keeps its words, "search
  parts unpriced", on the new member; `LiftCost.of` reads it. `test_run_standing.py:285` re-points the member.
- **The step** (the `STEPS` tail, from link 1's key; why `r16g link 2: a lift's absence names search parts`) is one
  new translator def. **It reads no live model** (r18e's rule, which binds it whether r18e has landed or not): it adds
  no line to `steps.py`'s import block and spells `"bench_scored"`, `"command"`, `"command_ack"`, `"held-out"`,
  `"unpriced_tokens"` and `"search_parts_unpriced"` as frozen literals, never `CostAbsence`, `keeps_answer` or
  `CommandKind`. It matches by structure, never by string: `unpriced_tokens` is also a spend bucket's key in
  `export.json` and a ledger line and a refund's key, all staying. It rewrites `"unpriced_tokens"` →
  `"search_parts_unpriced"` at:
  - a `bench_scored` line's `bench.cost.absent`, in every cycle's and draft's ledger under `_WORKSPACES`, through
    `_mend_lines(tree, _LEDGER, …)` (which walks `_ledgers`, `:67-72`), as r22's `_bench_read_is_one_sum` does
    (`:2357-2379`);
  - an `export.json`'s `bench.cost.absent` (cycles' and drafts'), through `_mend_export_benches`. `artifact_version`
    stays 10: `EXPORT_ARTIFACT_VERSION` (`export.py:22-23`) bumps only where an old reader would MISREAD, and an old
    reader refuses the new value;
  - a `command_ack` line's kept `answer.cost.absent`, where the `command` line of its id is a kind census 3 names
    (`held-out`), over `tree.files(*(f"{ws}/.workspace/commands.jsonl" for ws in _WORKSPACES))` read by `_raw_rows`,
    as `_listings_are_reads` does (`:2320-2340`); a log is rewritten only where a line moved.
  Each mend says whether it moved, so `did` counts each kind it moved and a second walk counts nothing. A derived
  checkout census 3 proves unread is left.
- **`_mend_export_benches` counts only a moved bench** (Symptom 10). At BASE it writes and counts every export
  holding a bench, so link 2's step would count on a second walk over its own home and over `4bfc9499eab3e86b`'s
  (whose bench reads `no_lift`), and `test_step_homes.py` fails a second walk that counts. Its mend says whether it
  moved (`bool`), and only a moved export is written and counted, as `_mend_drafts` does. r22's `flat` already
  says; `_readings_name_their_arm`'s `named_as_its_ledger_read_last` and `_walks_bound_their_pool`'s mend say `True`,
  so each counts as it did. No other def moves.
- **The step home, at link 1's key:** in a worktree at link 1's commit, run the leg census 4 names as filing
  `"absent": "unpriced_tokens"` at BASE. Where none does, run the potter leg census 4 names as reading a priced
  `lift_per_usd` with `--unmeasured-cost` added (its cells report no cost, so its search incurs a part at no price).
  Keep the one cycle holding the line (its campaign's manifest, the cycle's ledger and `export.json`) and what the
  walk and `land-data`'s plan need; drop every other campaign, cycle and file. Commit it as
  `tests/edges/step_homes/<link 1's L>/`. Neither files one: stop link 2, NOT RUN, named (link 1 lands alone); the
  report carries the run that failed. **Where `<BASE>` holds r18e's link 2** (WAITS-ON), the home carries
  `jobs/.landed-schema` at its own key, written as r18e's link 2 wrote every home's (a throwaway calling its defs,
  never by hand): `test_step_homes.py` then fails an unstamped home by name. Else the lander stamps it.

**Probes (before → after):**
1. `git grep -c "UNPRICED_TOKENS" -- promptpotter`: `bench.py` 3 → nothing.
2. `git grep -c "'unpriced_tokens'\|\"unpriced_tokens\": \"search" -- webapp/lib/api/types.generated.ts`: 3 → nothing
   (the literal twice, the words' table once); `git grep -c search_parts_unpriced --
   webapp/lib/api/types.generated.ts`: nothing → 4 (those three and `WORD_ORDER`'s `COST_ABSENCE_WORDS` row, `:6971`).
3. **r18e's zero probe over your lines:** `git diff <BASE> HEAD -- promptpotter/application/maintenance/steps.py |
   grep -E "^\+(from |import )|^\+.*(model_validate|model_dump|model_construct|validate_python|TypeAdapter|origin_layer|tenant_dataset|inner_tree_dir|inner_tree_owner|FILED_STATUS|is_error_result|offered_paths|read_dataset_definition|held_form|RECORDS|INSTALL_KINDS|ACCOUNT_KINDS|stop_reason_outcome|CostAbsence|keeps_answer|CommandKind)"`
   prints nothing.
**Proof:** the step's `did` on the home printed, a second walk counts nothing; `tests/edges/test_step_homes.py` green
(every home walks the step; `4bfc9499eab3e86b`'s export counts nothing); the step home's `bench_scored` line read
back as `ReadBench` / `UnreadBench` at link 2 (printed).
**Stop-if:** a webapp file must change by hand; a served model other than `CostAbsence`'s literal and its words'
table moves; a filed home of a `LiftCost` outside census 3; a leg's decision moves; the step needs an import or a
def past the ones named; a count of `_readings_name_their_arm` or `_walks_bound_their_pool` would move.

## Lander's checks (on the desk; never the runner's)
- `git diff <BASE> arc/r16g -- tests/journeys scripts/offline_run.py scripts/gatehouse scripts/gate.py` prints
  nothing where census 4 named no judged leg filing an unread bill on a line that sent no token. Where it named one,
  it shows differs-1's hunk in `served_leg.py::row_spend_is_its_own_filed_bill` alone: the floor line and docstring
  sentence, and the judge-message hunk (`:450`), read against "words only" (a message's words, no assertion).
- Where no hunk rode, the report's judge re-statement lands apart, as a holdout change (`tests/CLAUDE.md` § The
  holdout: it holds on the code as it stands).
- **Link 2's step home is re-keyed after re-chaining.** It is filed at link 1's key as computed at `<BASE>`. Once
  link 1's step is re-chained onto release/next (r18e's link 1 re-hashes every key and adds its own tail step),
  rename `tests/edges/step_homes/<link 1's L at BASE>/` to the key link 2's step leaves there, or rebuild it there by
  § Link 2's recipe where a step landed between moves a shape it holds. If r18e has landed by then, stamp it at that
  key (r18e's link 2 fails an unstamped home by name; r18e's own lander checks stamp any home another chain landed
  without one).
- **Before release, a read only, never a change (the chain never reads the box):** on the live box, how many
  accounts' books hold a `refund` line (each reads `≥` from link 1 on) and a bill at no price counting no token. Tell
  the operator both counts.
- Link 2's step home is walked by `tests/edges/test_step_homes.py`, green, and its step counts something there.

## Report (`report.md` on `out/r16g-report`, in common.md's form)
- Open with this brief's checklist, each item `TAKEN` or `NOT RUN: <why>`; then the census output.
- Per link: its commit, +added/−deleted under `promptpotter/` and in test code, `test_lines` / `test_facts` before →
  after; keys old → new; probes before → after; probe 5 printed; link 2's step home's size and its `did`.
- **CHANGELOG** (`### Changed`, plain):
  - "An account's spend, a campaign's spend in the tree, the Activity pane and the admin's install spend read `≥` wherever a bill came back with
    no price, even one that reported no tokens, and the note under it counts those bills. What the host's allowance
    lends is unchanged. A refund made before this release never recorded how many such bills it gave back, so an
    account refunded before reads `≥` from now on."
  - "Exports and the API name a bench lift with no per-dollar figure, because a search part had no price,
    `search_parts_unpriced` (was `unpriced_tokens`)."
- **Ledger lines for the lander, verbatim:**
  - Both rows struck. Before striking, the first row's stale cite is made true: "`preflight.py::check_cap_funds_round`
    refuses a mint on `held.usd`, a floor wherever a round it read is one" → "`preflight.py::check_cap_funds_round`
    (read at `preflight.py:140,181` and `head_to_head_price.py:329`) weighs a run's cap against a cell's billed price
    and reads no account floor".
  - R16's header (`code-debt-cleanup.md:292`) "next: r16g, r16f · probe: none yet; 19 rows stand" → "next: r16f ·
    probe: none yet; 17 rows stand", with "r16g, <date>: an unpriced count is of parts" among its landings; the
    sequence table's R16 row (`:40`) "none yet · 19 rows | B unv. | R15; next r16g, r16f" → "none yet · 17 rows |
    B unv. | R15; next r16f". Recount both with every row your report files under R16.
  - R24's row "The terminal words a served value by hand" (`:784-786`) cites `answers.py::install_spend`
    (`:202,221`): re-point it to the def's two "billed + … priced at our rate" lines at your tip, printed.
  - Where no judge hunk rode: `served_leg.py::row_spend_is_its_own_filed_bill`'s floor line, docstring sentence and
    message, re-stated as differs-1 words them, for the lander to land apart.
- Appendices: "Rows closed", "Rows to file" (full text, root and owner), "Symptoms".

## Symptoms demand
List every smell you read in the files you own (def, what is wrong, fixed in which link) and every one elsewhere
(`file:line`, the root `Rnn` it belongs to, an owner chain id). Two to start, each a row for the lander:
- `spend_book.py::SpendBook._spent` (`:343`) builds `UserSpend(…, 0)`, whose `unpriced_parts` default states 0 for a
  count it never took, and which readers of `SpendBook.spent` read it (census 2; R16, r16f).
- `domain/l4/proxies.py:237` reads `bucket.unpriced_parts or 0`: a count not kept reads 0 (R16, r16f, which holds
  `SpendBucket`'s `None` counts).
