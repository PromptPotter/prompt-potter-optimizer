# x23-knobtable: wave 8 of the remaining roadmap (area budgets: each owned file at its target size)

BASE: `origin/release/next` at its tip when you start (`007ad987090b39f057ff2ff0f357056bc8a3ce2a` or later). Read `git log --oneline -8 origin/release/next`
first: each landing's body names what it changed, and a def this brief names may have moved.
SPEC: § KNOBTABLE below and `common.md`; where they differ, this brief wins. The repo was reflowed at 120 columns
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

Push `arc/x23-knobtable` and the report as `out/x23-knobtable-report`. Code you add is formatted by `ruff format` (the repo's
settings: 120 columns, no magic trailing comma) before each commit. The report gives:
- each owned file's lines, BASE -> tip, against its target;
- each link's sha and +/- (package, tests, scripts, webapp separately);
- each stop, with both sides' lines;
- the rows closed and the rows to file, each with its section number, root and re-test; CHANGELOG lines;
- symptoms (`file::def`), each with its suspected root, and any further unification you saw, with its grep.

## § KNOBTABLE: the knob table is spelled once, parse side included

**Owns → target (delta on your base's `wc -l`; before-the-reflow numbers from the recon):** `domain/`
`pipeline_schema.py` 1,569 → 1,489 · `pipeline_parsing.py` 607 → 581 · `pipeline_params.py` 262 → 259 ·
`pipeline_overlay.py` 146 → 140 · `application/pipeline_resolve.py` 792 → 745 · `application/config_map.py` 242 → 228 ·
`application/pipeline_responses.py`: only `_knob_rows` · in link 2 also `optimizers/potter/{catalogues,l1_wire_schema,
bundle}.py` and the other holders of `PipelineNode`'s per-key fields. Link 1 is at least −176 for the area.

KNOBROW (`a1d745546`) already folded the served map into one `NodeConfigParam` row and one `Coupling`. What is left
is listed below.

**Link 1: the recon's list (at `6b976daaf`; verify each by grep).**
- `node_config_schema` synthesizes a carrier model row that repeats the `kind=="model"` branch. Add `"model"` to the
  carrier's `keys` instead. **Decided:** the row moves to sorted order and takes the branch's description.
  `movable_by` gains `optimizer` wherever `steered_axes` names `model`, which is true: the optimizer does move it.
  Name it as a fix (a fact red at base) and as a CHANGELOG line.
- `ParamLayers`: six named fields and an 8-arm `_layer` match restate the `ParamLayer` roster. Replace them with
  `laid: Mapping[ParamLayer, …]`, keeping the two special arms.
- `knob_kind`'s match is a second table keyed on `JSON_TYPES`: make it a `ParamKind` column of `JSON_TYPES`.
- The never-axis rule is spelled twice: one `never_axis(key)`, and derive `node_param_keys` from it.
- **Decided: one reading of a schema's typed arm.** `_call_type`, `KnobDecl.kind` and `_knob_row` differ only on an
  `Enum | None` or a word-first union, and no live knob has either. Unify on `_knob_row`'s reading.
- **Decided: one knob row builder.** `pipeline_responses.py::_knob_rows` carries no bounds or description, while
  `_knob_row` has both. One `knob_row(prop, defs)` fills both, so the config map's rows gain bounds and descriptions.
  Name the served addition.
- `_resolve_active_schema` → `Resolution.schema` (its `if narrowing:` re-checks `narrow`'s own early return).
  `overlay_sets_model_outside_allowed` → `steers_disallowed_model`. `_parsed` re-spreads `step_kwargs[...]` three
  times. The `refuse_*` raises go through `_refuse`. `_MODEL_ANSWER_FIELDS`' assert guard proves nothing.
  `CouplingSeverityInfo` → `Worded[CouplingSeverity, Tone]` (with `KnobClashes.tsx`). These go too: the single-caller
  helpers (`with_axes`, `schema_toggle_default`, `json_type_of`, `_routed_as_run`, `overlay_dataset_pipeline`); the
  `draft_config` delegator (call lines in `initialization/stages.py` only); `__get_pydantic_json_schema__` written
  twice; the description-key list spelled twice; the duplicated statement at `pipeline_parsing.py` ~316.
- Served answer descriptions go to one line, and restating docstrings go. `member_knob_count` moves to its one
  reader, `scripts/complexity_ledger.py` (edit only that def there; `BASELINE` stays the landing's).

**Link 2: `PipelineNode`'s seven per-key fields** (`param_keys`, `_keys_held`, `prompt_fields_held`,
`param_values_narrowed`, `param_types`, `_descriptions`, `_allowed_values`) are the parse-side copy of the knob table.
Make them one map from key to its facts. The rule that varies is per attribute: under `narrow`, the fields compose as
SUBSET, UNION or REPLACE. Keep that rule as one table of attribute → composition, not a field per key. It touches
about 12 files, including potter's catalogues, `l1_wire_schema` and `bundle`. **Potter's behaviour key may move. Its
decisions, its requests and its prompt bytes may not.** Done when the package is net smaller than link 1's tip. If
the map does not pay for itself, push link 1 alone and report link 2's measured net with the reason.

**Stops found by the recon (do not merge):** the two JSON Schema walkers `_fields_of` and `_resolve` (`$ref`: a
description is never laid into a shared `$defs` target); `_member_predicate`'s reorder (dropping it re-signs every
member coupling).

**Shapes:** served `/campaigns/{id}/pipeline`, `/datasets/{name}/pipeline` and OptimizerSetup: the carrier row's
order, description and `movable_by`, plus the config map's bounds and descriptions. Shorter descriptions and init
refusal texts. No on-disk shape, no wipe, no landing key. Name each served move and regenerate nothing (the landing
does).
