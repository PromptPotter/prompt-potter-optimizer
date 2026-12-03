# x24-sweepapp: wave 9 of the reshape (the measured levers toward ~97k)

**BASE:** `origin/release/next` at its tip when you start (`4e10cf744` or later). Read `git log --oneline -6
origin/release/next` first: each landing's body names what it changed, and a def this brief names may have moved.
**SPEC:** § SWEEPAPP below and `common.md`; where they differ, this brief wins. A **Decided:** line is already decided:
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

**Push** `arc/x24-sweepapp` and the report as `out/x24-sweepapp-report`. Code you add is formatted by `ruff format` (120
columns, no magic trailing comma) before each commit.

**The report gives:**
- each owned file's lines, BASE → tip, against its target;
- each link's sha and +/− (package, tests, scripts and webapp separately);
- each stop, with both sides' lines;
- the rows closed and the rows to file, each with its section, root and re-test; CHANGELOG lines;
- symptoms (`file::def`), each with its suspected root.

## § SWEEPAPP: the application layer outside the optimizers, definition by definition

**Owns:** `promptpotter/application/**`, except:
- `application/optimizers/**`: nobody's this wave; the potter critique decides that tree later;
- `application/views/**`: TERMINAL's;
- the files MONEY, JOURNAL and READINGS2 own: their application files, `maintenance/**`, `evidence/**`,
  `scoring/paired.py`, `mask/**` and `intelligence/**`;
- `Reviewer`/`review` in `optimizer_{contract,manifest}.py`: TERMINAL's link 3.

List your exact files and their sizes first.

**Target:** −3% of those files (estimated; strategy critique levers B, E, F and G, ≈ −2.6k package-wide).

**The work, in your files only:**
1. **Helpers named once.** Inline them where both the def and the caller are yours. Keep a name that documents a rule.
   Render through ruff before you count.
2. **Carriers named at most twice:** fold them into their reader or maker. Served rows and records stay.
3. **Forwarders and pass-through constructors.** `commands/dispatcher.py::Applier.silent`, which is `Applier(run)` at
   4 call sites, is a filed row: close it. Keep a forwarder that is a Protocol face behind the member fence.
4. **Restating docstrings and comments go.** The 252 request docstrings stay: they are MCP tool descriptions.
5. **Served answer descriptions at ONE line;** request models stay whole.
6. **Filed symptoms in your files** (re-grep):
   - `cycle_acts.py::read_payload_file`, a terminal-only YAML reader among the acts: move it to the door-input
     helper;
   - `host_surface.py:448` and `queued_launch.py:43` each call `launched()` after their own open/act. The root is
     folding `launched` into `CommandDispatcher.open` for launch kinds. Build it only if net-negative and every door
     stays one channel.

**Measure per lever** (one link per lever is fine). A toolkit file an optimizer imports sits in its behaviour key, so a
key may move; decisions and requests stay UNMOVED.

**Stops:** the head's list. `drive_pass`, `PASSES`, `one_pass` and `close_cycle` are already one mechanism each: do
not split or re-wrap them.
