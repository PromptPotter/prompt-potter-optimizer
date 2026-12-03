# x24-readings2b: finish READINGS2 from where its first run stopped

**RESUME.** The first run (`x24-readings2`) went idle waiting on a sub-agent that never reported. It pushed 4 commits
to `origin/wip/x24-readings2` (`7d854920e`: 16 files, +210/−441) and never pushed an arc or a report.
- **Start** from `origin/wip/x24-readings2`. Keep its commits, and squash them into proper links at the end.
- **Done there:**
  - metric rows and the `classify_result` map moved to docs;
  - mask, intelligence and statistics prose cut to the caps;
  - rasch and chi2 forwarders folded into one;
  - evidence and paired prose cut to the caps;
  - `RankAgreement` now spreads `FriedmanReading` (`mean_rank` → `mean_ranks`).
- **Lost:** the reading-domain-file prose pass, which was uncommitted.
- **Not started:** the builders (`origin_panel.py`, `bench.py`), `_ENTRIES`, and whatever else § READINGS2 lists that
  `git diff 4e10cf744 origin/wip/x24-readings2` shows undone.
- **Do not hand work to background sub-agents and then end your turn.** If you delegate, wait for each sub-agent in the
  foreground. Commit and push to `wip/x24-readings2b` after every step.

**Your branches:** `claim/x24-readings2b`, `wip/x24-readings2b`, `arc/x24-readings2b` and `out/x24-readings2b-report`.
Every `x24-readings2` name in the rest of this brief means `x24-readings2b`.

**The readability bar (operator, 12-03) binds this run.** Readability and navigability outrank lines: never inline a
helper whose name states a step, and never write a line a reader must decode.

**BASE:** `4e10cf744`, which the wip branch was built on. Read `git log --oneline -6
origin/release/next` first: each landing's body names what it changed, and a def this brief names may have moved.
**SPEC:** § READINGS2 below and `common.md`; where they differ, this brief wins. A **Decided:** line is already decided:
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

**Push** `arc/x24-readings2` and the report as `out/x24-readings2-report`. Code you add is formatted by `ruff format` (120
columns, no magic trailing comma) before each commit.

**The report gives:**
- each owned file's lines, BASE → tip, against its target;
- each link's sha and +/− (package, tests, scripts and webapp separately);
- each stop, with both sides' lines;
- the rows closed and the rows to file, each with its section, root and re-test; CHANGELOG lines;
- symptoms (`file::def`), each with its suspected root.

## § READINGS2: the reading files at a two-line prose cap; builders that restate fields

**Owns:**
- `domain/{paired_reading,arm_reading,bench,verification,results_health,origin_panel,run_standing,fitness_fold}.py`;
- `application/evidence/**`, `application/scoring/paired.py`, `application/mask/**` and
  `application/intelligence/**`;
- `shared/statistics.py`.

**Target:** −3% together (estimated). The critique is `crit-90k-readings.md` at `007ad9870`. READINGS (x23) already
took `lift_shown`, `floor_binds`, `UnreadPair.of` and `ClosedBenchFold`.

1. **Prose to a two-line cap** (realistic −120, estimated; ceiling −196).
   - Model docstrings are 104 lines over the cap, descriptions 55, and other docstrings 37.
   - The largest: `classify_result` 22, `FactorReading` 20, `RankedEdit` 15, `FactorGridReading` 12.
   - Answer descriptions go to ONE line, as the head decides. A request model's text stays whole (the evidence read's
     params).
2. **Builders that restate fields** (−25, estimated):
   - `results_health.py::_RoundCounts.health` builds `DegradationHealth` twice with ten shared arguments;
   - `RankAgreement` restates `FriedmanReading`;
   - `LineRate` is built at three sites in `origin_panel.py`;
   - `bench_status`'s `standing` dict feeds twin constructors.
3. **`metric_catalogue.py::_ENTRIES` as positional rows** (−18, estimated; emulated under ruff).
4. **Symptoms READINGS filed** (re-grep):
   - `compute_round_health` grades onto its own build by `model_copy`, though grade and cause are a function of the
     stamped counts;
   - `domain/bench.py::OwnLevel.of` is a `getattr` beside `COLUMN_GRADE`.

   Do each if net-negative after rendering through ruff.
5. **Hunt past the list:** helpers named once, forwarders, and carriers named at most twice, in your files.

**Rejected, with the critique's reasons; do not build:**
- merging the mask election into the run's;
- `UnreadPair` field defaults;
- `verify_admission` onto `bench_status`;
- `ReadPair`/`UnreadPair` merged;
- `ReadingState.kind` into its word table: it re-keys prompts;
- library special functions.

**Module-qualified imports are NOT this chain:** they are a package-wide convention, measured separately.
