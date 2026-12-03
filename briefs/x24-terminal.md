# x24-terminal: wave 9 of the reshape (the measured levers toward ~97k)

**BASE:** `origin/release/next` at its tip when you start (`4e10cf744` or later). Read `git log --oneline -6
origin/release/next` first: each landing's body names what it changed, and a def this brief names may have moved.
**SPEC:** § TERMINAL below and `common.md`; where they differ, this brief wins. A **Decided:** line is already decided:
build it, never reopen it.

**Why this wave.** The goal is the same behaviour and features in far fewer lines. Seven blind critiques measured the
package, and their findings set this wave:
- It already has one mechanism per concern. Line-level slack is gone, dead code is about zero, and the lines sit in
  definitions: signatures, field rows, docstrings and helpers.
- Their counted levers reach about 97k. Your section's list is the critique's list, **measured or estimated as
  labelled**, at an older tree: re-grep each item at your base, and hunt past it.
- The base already carries one prose refill to 120 columns (`style: prose refilled at 120 columns`). Every target is a
  DELTA against your base's `wc -l`.

## The one stop
A chain stops on a def only where **a rule truly varies**: two holders that differ in a decision, a null rule, or
words that reach an LLM or a bill. Name it in the report with both sides' lines. These are already found, so do not
rediscover them:
- sampler row choice (first-N blocks, CSS proxy, Pareto set plus minibatch, Rasch queue); selector rank rule; parent
  choice and reply parser per proposer; potter's paired election vs `RankingSelector.select`;
- `l2_fired` vs `l3_fired`; `L2Memory`/`L3Memory` and the two escalation triggers;
- `_SIDE_VERDICT` vs `LIFT_SIDE_INFO`, `_evolution` vs `overlap_series`, `_tail` vs `answer_text.tail`, `_sum_spend`
  vs `booked_sum`, `_step_tokens` vs `_at_our_rate`;
- `_appended` vs `open_append`; Windows vs POSIX lock branches (`store/io.py`); durable vs fast writes;
- `Cell` / `CellRow` / `DashboardSample` / `MeasuredCell`; `ReadPair` / `UnreadPair` (the discriminated union);
- renderers that narrate a decision or draw a diff or grid: `round_verdict`, `sp_diff`, `population`, `round_stats`,
  `heatmap`, `fmt_query_result`, `completion`. **The terminal displays the operator has not ruled on stay**: the
  per-sample line, the completion box, the heatmap at stop and the progress table;
- floating-point order where a statistic would move by one ulp; library special functions (decision 0006);
- `SpendBook.reserve`/`nested_kind` vs `draws_on`; `bench_status` reads `run.pass_open`, `verify_admission`
  `run.passing`; `CycleState._benched`'s `BenchScoredRecord` branch (a fork's declared bench);
- the rate table vs OpenRouter's listing; share vs reserve; launch admission vs a spawned run's room; a paid call's
  unbounded hold;
- the launch verbs' arguments and flags, the stop line's wording, `update.sh`'s first words (`health`,
  `close-admission`);
- `optimizer_manifest` vs `optimizer_contract` (the member fence); `read_params` (it IS the declaration);
- a widened call that ruff explodes past 120 columns: **render every reshape through `ruff format` before you count
  it.** At 120 columns with no magic trailing comma, a call that no longer fits gains a line per argument.

**Never a stop:**
- a served shape that moves: edit its webapp readers in the same chain;
- a test that pins the old shape: rewire it;
- a `surface-ledger` row that rises for a reason you name;
- a behaviour key or the landing key moving;
- a run-data wipe (no backward compatibility until users): name it.

## Rules
- **Owns.** You edit only the files your section owns. Each sweep owns a layer minus the area chains' files. A def
  inlined, merged or deleted must have its def and every use in files you own; otherwise report it with its grep.
- **The landing owns these files, so do not edit them:**
  - `scripts/complexity_ledger.py` (BASELINE);
  - `promptpotter/assets/behaviour_keys.json`, `promptpotter/assets/estimator_corpus.json`;
  - `webapp/lib/api/types.generated.ts`, `webapp/lib/served-values.generated.ts`;
  - `assets/optimizers/potter/resolved_schemas.json`, `docs/specs/openapi.generated.json`;
  - `docs/specs/roadmap.md`, `docs/specs/code-debt-cleanup.md`, `CHANGELOG.md`.

  Name each debt row you close or file, each citation your commit makes stale, and each CHANGELOG line in the report.
- **Text, decided (operator, 12-03):**
  - Every served ANSWER field's `description=` and every answer model's docstring is cut to ONE line, including the
    ones in your files that no list names.
  - A request model's descriptions and docstrings stay whole: a read's params, a command payload, an MCP input
    schema. A client model reads those as tool descriptions.
  - So does every string that reaches an LLM.
  - A docstring or comment that restates its def goes. One that says why stays.
- **Tests and offline legs.**
  - A deletion is proven by the offline run (`scripts/offline_run.py --against` BASE's home), never by a new test.
  - Add a fact only where your work makes a rule pure, or where a link fixes a fault: red at BASE (show it), green at
    your tip.
  - Put it under a heading of your own, numbered after the file's last `# N.` section, with no chain id in it.
  - You may edit an existing fact, helper or leg whose subject is a def you own.
- **No backward compatibility**, no migration, no reader of two shapes. A run-data reshape wipes; name the wipe and the
  landing key's move.
- **Honest traces:** an unobserved value is unknown (`None`), never 0, a default or a bound.
- **Names:** a merged concept keeps the better of its names; grep the new name for collisions first.
- **Public repo:** no box or desk campaign, cycle or job ids.
- **Other chains build beside you:** MONEY, JOURNAL, READINGS2, TERMINAL, SWEEPDOMAIN, SWEEPAPP and SWEEPINFRA, minus
  you. Their files are disjoint except these, where each edits only what is named:

| File | Who edits what |
|---|---|
| `application/optimizer_contract.py`, `application/optimizer_manifest.py` | SWEEPAPP. TERMINAL: only `Reviewer`, `review` and their declarations (link 3) |
| `application/optimizers/**` | nobody but TERMINAL's link 3 (the review code only). The potter critique decides this tree later |
| raise/catch lines of `TaskUncancellableError`, `RejectedError`, `MachineBusyError`, `ServiceUnavailableError`, `QuotaExceededError` | SWEEPINFRA, in any file (`git grep -nw <Class>`); the file's owner keeps the rest |
| `tests/test_*.py`, `tests/factories.py`, `scripts/offline_*.py` | each chain edits only what names its own defs; where two chains edit one fact, the later landing rebases |
| `application/maintenance/landing_key.json` | any chain whose shape moves it regenerates it; the landing keeps one |

  Landing groups: (MONEY, JOURNAL, READINGS2, TERMINAL) · (SWEEPDOMAIN, SWEEPAPP, SWEEPINFRA).

## Done when
- **Every owned file is at its target (±3%) by `wc -l` at your tip**, or the gap is named def by def with the rule
  that varies there (both sides' lines).
- `package_lines` against BASE (+/−) per link, beside the section's target. Justify every added line.
- Equals-main against BASE: decisions and requests per leg UNMOVED, or each move named with its cause. Name digests and
  behaviour keys old → new, and derived `dashboard.json`/`export.json` moves where a served shape moved.
- `scripts/gate.py --changed` and your test files are green, or each red is named with its cause.
  - Do not run the full gate: `surface-ledger`, `doc-claims`, `ts-types`, `optimizer-schemas` and `offline-run`'s
    keys are the landing's.
  - Known flakes: `test_security`'s parallel one and `webapp/e2e/cold/launch.spec.ts:34`; name them if they show.

"All checks green" alone is not done.

**Push** `arc/x24-terminal` and the report as `out/x24-terminal-report`. Code you add is formatted by `ruff format` (120
columns, no magic trailing comma) before each commit.

**The report gives:**
- each owned file's lines, BASE → tip, against its target;
- each link's sha and +/− (package, tests, scripts and webapp separately);
- each stop, with both sides' lines;
- the rows closed and the rows to file, each with its section, root and re-test; CHANGELOG lines;
- symptoms (`file::def`), each with its suspected root.

## § TERMINAL: the parity fault first; help derived from the models; the review rides the round facts

**Owns:**
- `presentation/**`;
- `application/views/**`;
- `domain/{narration,said}.py` and `shared/{worded,answer_text}.py`;
- for link 3 only: `Reviewer`/`review` in `application/optimizer_{contract,manifest}.py`, the review code in
  `application/optimizers/**`, and the round facts it moves onto.

**Target:** −5% of `presentation/` plus `views/` (estimated). The critique is `crit-90k-views.md` at `bcaeb988e`.

**Link 1. Fix first (parity; a state the system enters but does not report).** Bench status on a manual-trigger run,
and an error's kind, print only in the CLI completion box (`render/phase.py`, `_dbox_block`). `embedded_run` never
calls that box, so a server-launched run's `readout.log` lacks both.
- Root: they belong in the readout's stop block, which every door writes.
- The box stays (the operator has not ruled on it), but stops being their only carrier.
- Its fact: a server-launched (embedded) run's `readout.log` names the bench status and the error kind. It is red at
  BASE (show it) and green at your tip.

**Link 2. In place (−60 measured, plus the doors' help):**
- `cli/main.py::BUDGET_AXES` derived from `Budget`'s field descriptions (−20), plus "Omit to leave it as it stands.";
- `LOOKAHEAD_ARGS` from `LookaheadPress` (−14);
- `ReadoutProjection._elected` (−14): its line is said again by the same feed's verdict line;
- dead `fmt_pvalue` (−12, an open debt row);
- **one description per act** (−36 to −57): 63 `help=` lines in `cli/main.py` sit beside 47 docstring lines for the
  same 14 verbs. The terminal reads the act's own description;
- `READ_VERBS` help restating each read's `ReadParams` docstring (≤ −20);
- the hand-spelled `Arg` rows through `_field_args` (up to −40, unverified: read the 13 rows one by one).

Help text changes are CHANGELOG lines.

**Link 3. The review rides `optimizer_facts`** (≈ −120 estimated; keep it ONLY on a measured net of at least −60).
- Today the behaviour checks, the round-1 verdict and the six cycle stats reach only `readout.log`.
  `Reviewer.review` has one caller (`readout.py:350`), and the readout re-folds every closed round to feed it
  (`_rounds`, `_reviewed`, `round_audits`, `campaign_framing`).
- The channel that already exists: `round_facts` → `Round.optimizer_facts` → `ServedRound` → `render_round_block`.
  On it, the webapp, API and MCP see the checks too.
- Deletions measured −165 (`render/review.py`, the readout's re-fold, the contract's `Reviewer`, potter's `l1`
  review, and `manifest.review`/`members.review`), against ≈ +43 added.
- `top_lift_mean`, `stagnation_max` and `l2_fires` become per-round facts or derivations.
- A check reads the round's audit and the audits before it, which is a fold of the ledger.
- `Round.optimizer_facts` grows: the run data is wiped (name it). Potter's behaviour key moves; its decisions and
  requests stay UNMOVED.
- If the net comes in under −60, drop the link and report the measurement.

**Hunt past the list in your files:**
- helpers named once (`_dbox_block` and `render_pipeline_overlay` are candidates only if the box keeps its output);
- forwarders;
- hand-built `data=` dicts in four verbs (≤ −20);
- small word tables (≤ −15).

**Stops (decided):**
- **the four terminal displays not ruled on:** the per-sample line, the completion box, the heatmap at stop and the
  progress table;
- **renderers:** `round_verdict`, `sp_diff`, `population` and `round_stats`;
- **wording and export:** narration's preflight titles, `export.py`'s formats, and `update.sh`'s first words;
- **refuted shapes:** the generic readout printer and the generic CLI answer printer.
