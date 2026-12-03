# x23-book: wave 8 of the remaining roadmap (area budgets: each owned file at its target size)

BASE: `origin/release/next` at its tip when you start (`007ad987090b39f057ff2ff0f357056bc8a3ce2a` or later). Read `git log --oneline -8 origin/release/next`
first: each landing's body names what it changed, and a def this brief names may have moved.
SPEC: § BOOK below and `common.md`; where they differ, this brief wins. The repo was reflowed at 120 columns
(`style: one ruff format at 120 columns`) just before this wave: every target below is a DELTA against your base's
`wc -l`, never an absolute from an older count. A **Decided:** line is already decided: build it, never reopen it.

**Why this wave.** The reshape has two aims: seams, and the same behaviour and features in far fewer lines. v0.9.1
shipped; the package is about 104k lines after the reflow, and the goal is about 90k, planned as a target size per
area. These areas were sized from line counts and a clean-slate sketch, and **nobody has read their files yet**, so
each chain opens with a recon. A chain is done when its owned files reach their target sizes, never when a grep
reaches a number. Earlier chains stopped where the next holder sat outside their files, a served shape moved, or a
test pinned the old shape. **None of those is a stop here.**

## The one stop
A chain stops on a def only where **a rule truly varies**: two holders that differ in a decision, a null rule, or
words that reach an LLM or a bill. Name it in the report with both sides' lines. These are already found, so do not
rediscover them:
- sampler row choice (first-N blocks, CSS proxy, Pareto set plus minibatch, Rasch queue); selector rank rule; parent
  choice and reply parser per proposer;
- `l2_fired` vs `l3_fired`; `L2Memory`/`L3Memory` and the two escalation triggers (separate ledger kinds);
- `_SIDE_VERDICT` vs `LIFT_SIDE_INFO`, `_evolution` vs `overlap_series`, `_tail` vs `answer_text.tail`, `_sum_spend`
  vs `booked_sum`, `_step_tokens` vs `_at_our_rate`;
- `_appended` vs `open_append`; Windows vs POSIX lock branches;
- `Cell` / `CellRow` / `DashboardSample` / `MeasuredCell`;
- renderers that narrate a decision or draw a diff or grid (`round_verdict`, `sp_diff`, `population`, `heatmap`,
  `fmt_query_result`, `completion`, `round_stats`);
- floating-point order where a statistic's value would move by one ulp;
- `spend_book.py::SpendBook.reserve` / `nested_kind` (the JOB's own hold) vs `draws_on` (the hold a NEW send draws
  on); `bench_status` reads `run.pass_open`, `verify_admission` reads `run.passing`;
- the launch verbs' arguments and flags, the stop line's wording, and the head-to-head spend lines' values and
  wording.

**Never a stop:**
- a served shape that moves: edit its webapp readers in the same chain;
- a holder outside your files: widen Owns, unless the file is fenced below or another chain's, in which case report
  the edit with its grep;
- a test that pins the old shape: rewire it (you may edit an existing fact or helper that imports a def you own);
- a `surface-ledger` row that rises for a reason you name;
- a behaviour key or the landing key moving.

## Rules
- **No file is fenced** for another line: v0.9.1 shipped the money and access line, so every file is open to the
  chain whose section names it.
- **The landing owns these files, so do not edit them:** `scripts/complexity_ledger.py` (BASELINE),
  `promptpotter/assets/behaviour_keys.json`, `promptpotter/assets/estimator_corpus.json`,
  `webapp/lib/api/types.generated.ts`, `webapp/lib/served-values.generated.ts`,
  `assets/optimizers/potter/resolved_schemas.json`, `docs/specs/openapi.generated.json`, `docs/specs/roadmap.md`,
  `docs/specs/code-debt-cleanup.md`, `CHANGELOG.md`. Name each debt row you close or file, each citation your commit
  makes stale, and each user-visible change (a CHANGELOG line) in the report instead.
- **Tests and offline legs.** A deletion is proven by the offline run (`scripts/offline_run.py --against` BASE's
  home), never by a new test. Add a fact only where your work makes a rule pure (a table over it, `tests/CLAUDE.md`
  § Three tiers), under a heading of your own numbered after the file's last `# N.` section, with no chain id in it.
  You may edit an existing fact, helper or leg whose subject is a def you own; name each in the report.
- **Text.** A docstring or comment that restates its def goes. A served answer field's `description=` may be cut to
  one line. A request field's description (a read's input, a command payload: the MCP door hands those to a client
  model) and any string that reaches an LLM stay whole.
- **Other chains build beside you** (BOOK, BOX, LAUNCHVERBS, INITWORDS, CONNECT, MERGE, ROWS, READINGS, KNOBTABLE, minus
  you). Their files are disjoint except these, where each edits only what is named:

| File | Who edits what |
|---|---|
| `application/jobs/launcher/admission.py` | BOOK. BOX: only the `Opening.of`, `request_jobs` and `check_launch_quotas` call lines |
| `application/initialization/stages.py` | INITWORDS. BOOK: only the `LaunchAsk` / `admitted_ask` lines. BOX: only the `Opening.of` call lines. KNOBTABLE: only the `draft_config` call lines |
| `application/commands/launching.py` | LAUNCHVERBS. BOOK: only the `launch_money_refusal` call lines |
| `presentation/cli/commands/launch.py` | LAUNCHVERBS. BOX: only the account-bound line |
| `presentation/views/render/answers.py` | LAUNCHVERBS adds the price renderer. BOX: only its machine-status line |
| `application/read_params.py` | BOX: only the machine-status reader |
| `datasets/draft_build.py`, `application/bench/fork.py` | BOOK: only the launch money preflight's call lines |
| `infrastructure/store/campaign_store.py` | INITWORDS `declare_group`; BOX `mark_superseded`; READINGS `write_export` |
| `domain/command_kinds.py` | MERGE (the `module:handler` strings); everyone else reads it |
| `application/commands/dispatcher.py`, `shared/errors.py` | ROWS. INITWORDS raises with existing bases and codes only |
| `tests/test_spend.py` | BOOK only |
| `application/maintenance/landing_key.json` | any chain whose shape moves it regenerates it; the landing keeps one |
| `scripts/complexity_ledger.py` | the landing owns `BASELINE`; KNOBTABLE adds only `member_knob_count` |
| `tests/test_*.py`, `tests/factories.py`, `scripts/offline_*.py` | each chain edits only what names its own defs; where two chains edit one fact, the later landing rebases |

  Landing groups: (BOOK, BOX, LAUNCHVERBS), rebased in that order · (INITWORDS, ROWS, READINGS, CONNECT) ·
  KNOBTABLE · MERGE alone, last.

- **Your section's list came from a read-only recon of this area at the release** (before the reflow). Verify each
  item by grep before you cut it, and hunt past the list: the targets are sizes, and the list is evidence, not a
  ceiling.
- **No backward compatibility**, no migration, no reader of two shapes. A run-data reshape wipes; name the wipe and
  the landing key's move.
- **Honest traces:** an unobserved value is unknown (`None`), never 0, a default or a bound.
- **Names:** a merged concept keeps the better of its names; grep the new name for collisions first.
- **Public repo:** no box or desk campaign, cycle or job ids.

## Done when
- **Every owned file is at its target size (±3%) by `wc -l` at your tip**, or the gap is named def by def with the
  rule that varies there (both sides' lines).
- `package_lines` against BASE (+/-) per link, beside the section's target. Justify every added line.
- Equals-main against BASE: decisions and requests per leg UNMOVED, or each move named with its cause; digests and
  behaviour keys old -> new; derived `dashboard.json` / `export.json` moves named where a served shape moved.
- Where a link moves behaviour on purpose (a fix the work exposes), its fact is red at BASE (show it) and green at
  your tip.
- `scripts/gate.py --changed` and your test files are green, or each red is named with its cause. Do not run the full
  gate: `surface-ledger`, `doc-claims`, `ts-types`, `optimizer-schemas` and `offline-run`'s keys are the landing's.
  Known flakes: `test_security`'s parallel one and `webapp/e2e/cold/launch.spec.ts:34`; name them if they show.

"All checks green" alone is not done.

Push `arc/x23-book` and the report as `out/x23-book-report`. Code you add is formatted by `ruff format` (the repo's
settings: 120 columns, no magic trailing comma) before each commit. The report gives:
- each owned file's lines, BASE -> tip, against its target;
- each link's sha and +/- (package, tests, scripts, webapp separately);
- each stop, with both sides' lines;
- the rows closed and the rows to file, each with its section number, root and re-test; CHANGELOG lines;
- symptoms (`file::def`), each with its suspected root, and any further unification you saw, with its grep.

## § BOOK: one ask, one account read, one rate shape; the money line's restated prose goes

**Owns → target (delta on your base's `wc -l`; before-the-reflow numbers from the recon):**
| file | recon net |
|---|---|
| `application/jobs/launcher/admission.py` | −78 of 823 |
| `infrastructure/llm/spend_book.py` | −37 of 842 |
| `infrastructure/llm/pricing.py` | −37 of 652 |
| `domain/spend_rollup.py` | −30 of 422 |
| `domain/money_admit.py` | −27 of 665 |
| `domain/money_fold.py` | −17 of 489 |
| `domain/money_text.py` | −12 of 142 |
| `domain/spend.py` | −9 of 614 |
| `infrastructure/llm/wallet.py` | −5 of 104 |
| `application/jobs/install_spend.py` | read only |
The area is −5% of today's lines (−252) at least. Hunt past the list.

**Deletes (the recon at `6b976daaf`; verify each by grep):**
- **One ask, three field lists.** `LaunchAsk` → `admit_money`'s nine keyword params → `money_admit.py::MoneyAsk`.
  `admit_money` takes the `LaunchAsk`. `LaunchAsk.admit` (one caller, `admitted_ask`) goes. The arms door and the
  pass door each build a `LaunchAsk` (the pass door carries `campaign` and `hop` on a cycle). Holders to edit:
  `initialization/stages.py` (`LaunchAsk`, `admitted_ask`) and `commands/launching.py` (their call lines only).
- **One account read.** Five sites in `admission.py` read money, running jobs and wallet, spelling the user id four
  ways (`account_of(stores).user_id`, `str(stores.identity.user_id)`, `job.user_id`, `account_or_opening`). Make it
  one reader. **Decided:** only the launch door opens an account (`account_or_opening`). Every other door reads. If a
  test or leg shows a pass or arm reaching an unopened account, that is a stop: report it, don't guess.
- `launch_money_refusal` forwards to `money_admit.launch_refusal` and adds only `tier_ceiling`. Its two callers
  (`commands/launching.py`, `datasets/draft_build.py`) call the pure def with the ceiling.
- `paid_pass` → `partial(...)` → `_open_pass`: the same six names three times.
- `spend_book.py`: `count`/`coupon_left`/`money_left` forward to `_count`/`_left` with fixed flags. `_times` has one
  caller. `_room`'s two axis loops are one. `_spent` re-spells `Money._spent`. `Admission.settle` has no package
  caller: tests use `close`.
- `pricing.py`: `Rate` and `RateBody` list the same five fields, and `_models_to_rates` copies one into the other
  (holder `capabilities.py:109`). `_openrouter_ceiling` has one caller. `_fetch_listing` raises one sentence twice.
- `spend_rollup.py`: `SpendRollup.incurred_unpriced_tokens` is dead. `Part` copies seven `TokenUsageRecord`
  attributes under the same names: `bank` reads the record (holder `money_fold.py`). Name what `Money.sent` then
  keeps alive.
- `money_admit.py::_within` is `_lowest` per axis. `money_fold.py::job_holds` has one caller.
  `money_text.py::count_text` re-spells `budget_text`'s axis join. `wallet.py::sending_key` rebuilds
  `provider_send`'s `ProviderSend`: one build. That closes the "Two ProviderSend builders" row; re-test
  `git grep -c "ProviderSend(" -- promptpotter/infrastructure/llm/wallet.py` == 1.
- The money preflight before a launch is spelled three times: `bench/fork.py::fork_preview`,
  `admission.py::admitted` and `datasets/draft_build.py` (its Start). Make it one door, and have the other two call
  it (in `fork.py` and `draft_build.py`, edit only those call lines).
- **Fix (honest traces):** `admission.py::_machine_busy` fills an unknown with `"unregistered"` or `""`. Make it
  `None`, with its readers. The fact must be red at base.
- Restating docstrings and comments across the area (~80 lines at the recon). `LifetimeSpend`'s served descriptions
  go to one line.

**Stops found by the recon (do not merge):** `Money.kept` vs `Money.left`; `_unenforceable` vs
`SpendBook.refuse_unpriced`; `route_priced` vs `remembered_priced`; `_admit_call`'s `SpendBook(...)` vs
`opening.py::open_spend_book` (a paid call has no share); `Money` / `MoneyFold.__init__` / `value()` (mutable hot
path vs frozen view); `cycle_axes_only` vs `money_axes_only`; `_ranked`'s `admitting_before`.

**Shared:** `tests/test_spend.py` (6,400+ lines) is edited by this chain only this wave. `opening.py` is BOX's: read
`open_spend_book`, edit nothing there. `commands/launching.py` is LAUNCHVERBS': edit only the call lines named above.

**Shapes:** no on-disk shape, no wipe. Served: `LifetimeSpend` descriptions only. If the one account reader changes
what account-opening does, name the behaviour move.
