# x20-knobrow: wave 5 of the remaining roadmap (unification: the second holder goes)

BASE: `origin/release/next` at its tip when you start (`710730202` or later). Read `git log --oneline -8 origin/release/next`
first: each landing's body names what it changed, and a def this brief names may have moved.
SPEC: § KNOBROW below and `common.md`; where they differ, this brief wins. A count or def marked (m) was measured at the
commit its section names; anything else is [U] until your first link re-reads it. A **Decided:** line is a decision
already made: build it, never reopen it.

**Why this wave.** The reshape has two aims: (1) separation and seams, (2) less code through the unifications the
seams expose. Waves 1-4 delivered (1) and left every second holder of a moved fact standing: a chain was done when its
red fact went green, so it added a clause, a field and a test, and the older holder stayed because it was "not in
Owns". The package grew while the duplication counts stayed flat. This wave's chains are deletions. **A chain is done
when the old holders its section names are gone, by the grep it names, never when a new fact is green.**

## Rules
- **Read only, never widened into** (another line rewrites them): `infrastructure/holders.py`,
  `application/jobs/{holds,registry,reaper}.py`, `application/jobs/launcher/{held,opening,admission}.py`,
  `domain/{money_fold,job,command_events,spend_rollup}.py`, `domain/records/money.py`,
  `infrastructure/llm/{spend_book,pricing,reuse_cache,telemetry,wallet}.py`, `infrastructure/store/wallet_store.py`,
  `infrastructure/{backend,data_root}.py`, `infrastructure/identity/accounts.py`, `shared/identity.py`,
  `application/{command_reading,queued_launch,browser_sign_in}.py`, `application/commands/{dispatcher,launching}.py`,
  `application/initialization/stages.py`, `application/scoring/sample_measurement.py`, `application/inner/spawn.py`,
  `application/runner/entry.py`, `scoring/turns.py::_ScoringPhase.affordable`, `connectors/harbor.py`,
  `presentation/mcp/server.py`; every money check (`preflight.py::check_cap_funds_round`, `refuse_arm_below_round`);
  the launch verbs (`new`, `resume`, `head-to-head`) and their `embedded_run.py` arguments; the stop line's wording;
  the head-to-head spend lines a renderer rebuilds. If your unification needs an edit there, build the rest, and report
  the edit with its grep and the line it would change. This rule overrides "widen Owns" below.
- **`tests/{test_security,test_spend,test_identity,factories}.py`**: add your facts under a heading of your own;
  never edit an existing test or helper there unless a **Decided (exception)** line in your section names it.
- **Owns is re-run at BASE.** If you must edit outside Owns, report the edit with its grep and widen Owns, unless the
  file is another chain's (table below): then report it, and the landing does it.
- **The landing owns these files, so do not edit them:** `scripts/complexity_ledger.py` (BASELINE),
  `promptpotter/assets/behaviour_keys.json`, `promptpotter/assets/estimator_corpus.json`,
  `webapp/lib/api/types.generated.ts`, `webapp/lib/served-values.generated.ts`,
  `assets/optimizers/potter/resolved_schemas.json`, `docs/specs/openapi.generated.json`, `docs/specs/roadmap.md`,
  `docs/specs/code-debt-cleanup.md`, `CHANGELOG.md`. Name each debt row you close or file, and each citation your
  commit makes stale, in the report instead. This overrides `common.md`'s permission to edit `code-debt-cleanup.md`.
- **Tests and offline legs.** A deletion is proven by the offline run (`scripts/offline_run.py --against` BASE's
  home), never by a new test. Add a fact only where the unification makes a rule pure (a table over it, `tests/CLAUDE.md`
  § Three tiers), under a heading of your own numbered after the file's last `# N.` section, with no chain id in it. A
  leg change in `scripts/offline_run.py` or `scripts/offline_world.py` is ONEWORLD's; any other chain that needs one names
  it in the report instead.
- **Six other chains build beside you** (ONEFOLD, LINEWALK, KNOBROW, ONETEXT, FLAGFIELD, PAIRROWS, ONEWORLD, minus
  you). Their files are disjoint except these, where each touches only its own defs:

| File | Who edits what |
|---|---|
| `application/views/render/ansi.py`, `render/phase.py` | ONETEXT `render_bench_scored`, `_render_verify_graded`, `fmt_elapsed`, `_minutes` · ONEFOLD (link 2) the rest |
| `domain/narration.py` | ONEFOLD · ONETEXT the inline duration only (one line) |
| `domain/run_standing.py` | LINEWALK · ONETEXT `_per_unit_time` only |
| `application/hierarchy_listing.py` | LINEWALK · ONETEXT none (`_bench_row` takes ONETEXT's text at the landing) |
| `application/bench/line.py` | PAIRROWS `_bench_member`, `pair_on_bench`, `bench_line` · ONEWORLD `BenchLine.dataset` (and its one write in `bench_line`), `read_bench`, `bench_selection`, `reserve_selection_pass`, its new defs |
| `application/optimizer_contract.py` | KNOBROW `MemberCoupling` · PAIRROWS `Selector.parent_read`, the `DrawSize.pool` comment |
| `domain/cycle_state.py` | ONEFOLD (LINEWALK reads `CYCLE_FACTS`, edits nothing) |
| `application/preflight.py` | KNOBROW the one `CouplingActive(` site only |
| `application/maintenance/landing_key.json` | any chain whose shape moves it regenerates it; the landing keeps one |
| `tests/test_*.py`, `tests/factories.py` | each chain appends under a heading of its own · ONEWORLD alone edits existing facts and helpers |

- **No backward compatibility**, no migration, no reader of two shapes. A run-data reshape wipes; name the wipe
  and the landing key's move.
- **Honest traces:** an unobserved value is unknown (`None`), never 0, a default or a bound.
- **Names:** a merged concept keeps the better of its names; grep the new name for collisions first.
- **Public repo:** no box or desk campaign, cycle or job ids.

## Done when
- **Each old holder your section names is gone: its grep reaches the number the section states, at your tip.** A
  holder you keep is named with why (it varies, it is a view, it is fenced) and the grep that still finds it.
- **`package_lines` against BASE (+/-) per link, beside the section's estimate.** A chain that lands with a
  non-negative package delta names which holder still stands and why. Justify every added line.
- Equals-main against BASE: decisions and requests per leg UNMOVED, or each move named with its cause; digests and
  behaviour keys old -> new; derived `dashboard.json` / `export.json` moves named where a served shape moved.
- Where a link moves behaviour on purpose (a fix the unification exposes), its fact is red at BASE (show it) and green
  at your tip.
- `scripts/gate.py --changed` and your test files are green, or each red is named with its cause. Do not run the full
  gate: `surface-ledger`, `doc-claims`, `ts-types`, `optimizer-schemas` and `offline-run`'s keys are the landing's,
  and it runs the full gate on the merged group. Known flakes: `test_security`'s parallel one and
  `webapp/e2e/cold/launch.spec.ts:34` (about 1 in 3); name them if they show.

"All checks green" alone is not done.

Push `arc/x20-knobrow` and the report as `out/x20-knobrow-report`. The report gives:
- each link's sha and +/- (package, tests, scripts, webapp separately), against the estimate;
- each named grep, BASE -> tip;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root, and any further unification you saw (two or more holders
  of one fact), with its grep.

## § KNOBROW. One knob row, one layer literal, one graph block, one coupling
- **BASE**: read at the x19 landing's tree (ceiling + walkend), which BASE holds (m); line numbers drift, so
  each holder is re-read by def and its grep re-run at BASE before link 1. Every −/+ below is a ceiling
  estimated from the spans named; such estimates have run additions 1.7x and deletions 0.9x, so report
  yours against it.
- **Owns:** `application/pipeline_responses.py` · `domain/pipeline_schema.py` (`NodeConfigParam`, `ParamLayer`,
  `KnobLayer`, `ParamSource`, `ViewKind`, `PipelineNode.param_kind`, `_knob_kind`; not the file's parse path) ·
  `domain/pipeline_parsing.py` (the type maps) · `application/bench/children.py` · `application/config_map.py` ·
  `application/optimizer_contract.py::MemberCoupling` · `domain/phase_acts.py::CouplingActive` ·
  `application/preflight.py` (the one `CouplingActive(` site) · `webapp/components/pipeline/{KnobClashes,
  NodeKnobsPanel}.tsx` · `webapp/components/shell/sidebar/RowHoverCard.tsx`. Report, never edit:
  `optimizer_manifest.py::_parse` (the manifest node through an untyped dict). Est. package −170 / +55, tests ≤ 0.
- **Greps:** `git grep -cE "class (ConfigKnob|KnobRef|ConfigNodeKnobs)\b" -- promptpotter` → 0 (a campaign knob
  is a `NodeConfigParam` row); `git grep -cE "class (Coupling|MemberCoupling|ConfigCoupling|CouplingActive)\b"
  -- promptpotter` 4 → 1 (one frozen coupling with its predicate, served as itself plus `active`);
  `git grep -cE "\b(ParamLayer|KnobLayer|ParamSource|KnobSource)\b" -- promptpotter` names → one `Layer` literal
  with "unset" a value; `reach=reach_map\(` 3 → 1 (one `PipelineGraph` the three responses embed);
  `_PY_TO_JSON_TYPE|_JSON_TYPE_TO_PY|WELL_KNOWN_PARAM_TYPES` → derived from `NodeCall.model_fields` (state what
  stays). `\bNodeCall\b` is the one typed call: never a target.
- **Served:** `ConfigKnob` rows take `NodeConfigParam`'s shape; the webapp readers in Owns follow (types
  regenerate at the landing: run `scripts/build_ts_types.py` locally to type-check, never commit its output).
  No wipe on disk.

The survey's reading:

#### U4. One knob row, one layer vocabulary, one graph block, one coupling (replaces NODEDOC's dry run)

`\bNodeCall\b` is 105/27 (m), and `NodeCall` is already the one typed call. The restatement sits around it:

- **Two knob rows:** `domain/pipeline_schema.py::NodeConfigParam` l.741–813 and
  `application/pipeline_responses.py::ConfigKnob` l.820–830, each with value, words and a "which layer set it"
  source typed by a different literal; `KnobRef` l.108–112 and `ConfigNodeKnobs` l.863–868 restate node + knob.
- **Four layer literals:** `ParamLayer` l.695 (8 values), `KnobLayer` l.706 (5, four shared), `ParamSource` l.708
  (adds "unset"), `KnobSource` `pipeline_responses.py` l.804 (adds "manifest"); "no layer" is said three ways
  (36/8 (m) for the four names).
- **One graph block in three responses:** `OptimizerSetup` l.197–236, `CampaignPipelineResponse` l.239–283,
  `DatasetPipelineResponse` l.330–345 each declare `view`, `node_config_schema`, `reach`; three builders repeat
  menu → `with_axes` → `reach=reach_map(rows)` (3 (m)). `reach` is derived from `node_config_schema` and served
  beside it.
- **Four couplings:** `application/config_map.py::Coupling` l.136–146, `optimizer_contract.py::MemberCoupling`
  l.96–111, `pipeline_responses.py::ConfigCoupling` l.839–849, `domain/phase_acts.py::CouplingActive` l.86–100
  (name, knobs, relation, consequence, severity in all four).
- **Type maps:** `domain/pipeline_parsing.py::WELL_KNOWN_PARAM_TYPES` l.36–52 restates `NodeCall`'s annotations;
  `_PY_TO_JSON_TYPE` l.270–277 is the inverse of `application/bench/children.py::_JSON_TYPE_TO_PY` l.13–20; JSON
  type → `ParamKind` is mapped at `PipelineNode.param_kind` l.679–691 and `_knob_kind` l.849–860; `ViewKind` l.431
  restates `NodeKind`'s values; the six prompt fields are spelled in 7 files (`"thinking_style"` 7/7).
- **A manifest node goes through an untyped dict:** `optimizer_manifest.py::_parse` l.123–130 turns `ManifestNode`
  into a dict for `pipeline_parsing.py::parse_pipeline_response`.
- **Becomes:** `NodeConfigParam` is the one knob row and a campaign knob is one of its rows; one `Layer` literal
  with "unset" a value; one `PipelineGraph` model the three responses embed; one frozen `Coupling` with its
  predicate, served as itself plus `active`; type maps derived from `NodeCall.model_fields`.
- **Seam:** `43d935d0b` (the node surface reads the server), `00bfbb4f8` (an observation's shape rides the draw),
  `f2eb5d4f7` (unknowns are shown, a frame is typed).
- **Counted:** [est] −170 / +55: the two coupling copies and `ConfigKnob`/`KnobRef`/`ConfigNodeKnobs` (about 70),
  two of three graph builders (about 45), the type maps (about 35), the literals (about 20).
- **Wipes:** none on disk. Served: `ConfigKnob` rows take `NodeConfigParam`'s shape, so the config-map panel's
  readers change with it. **Risk:** `pipeline_schema.py` is 1,521 lines and widely imported; the chain owns the
  five named shapes, not the file's parse path.
