# x16-l4menu: wave 3 of the remaining roadmap

BASE: `origin/release/next` at its tip when you start (`b2e042f76` or later). It carries waves 1 and 2 (READS, RECS,
OPT, REFUSE, TERM, WORLD, GATE, KEY, KERN, PAGEUI, CANDUI, ADMIT, FEED, DECIDED, NODEUI) and LEDGER. Read
`git log --oneline -8 origin/release/next` first: each landing's body names what it changed, and a def this brief
names may have moved.
SPEC: § L4MENU below and `common.md`; where they differ, this brief wins. § L4MENU was re-read at `43d935d0b`: a count
or def marked (m) was measured there; anything else is [U] until your first link re-reads it. A **Decided:** line is
a decision already made: build it, never reopen it.

## Rules
- **Read only, never widened into** (another line rewrites them): `infrastructure/holders.py`,
  `application/jobs/{holds,registry,reaper}.py`, `application/jobs/launcher/{held,opening,admission}.py`,
  `domain/{money_fold,job,command_events,spend_rollup}.py`, `domain/records/money.py`,
  `infrastructure/llm/{spend_book,pricing,reuse_cache,telemetry}.py`, `infrastructure/store/wallet_store.py`,
  `infrastructure/{backend,data_root}.py`, `infrastructure/identity/accounts.py`, `shared/identity.py`,
  `application/{command_reading,queued_launch,browser_sign_in}.py`, `application/commands/{dispatcher,launching}.py`,
  `application/initialization/stages.py`, `application/scoring/sample_measurement.py`, `application/inner/spawn.py`,
  `application/runner/entry.py`, `scoring/turns.py::_ScoringPhase.affordable`, `connectors/harbor.py`,
  `presentation/mcp/server.py`; and every money check (`preflight.py::check_cap_funds_round`,
  `refuse_arm_below_round`). If your fact needs an edit there, build the rest, and report the edit with its grep
  and the line it would change. This rule overrides "widen Owns" below.
- **`tests/{test_security,test_spend,test_identity,factories}.py`**: add your facts under a heading of your own;
  never edit an existing test or helper there. If one must change, report it with the line instead.
- **Owns is re-run at BASE.** If you must edit outside Owns, report the edit with its grep and widen Owns. Never
  leave a holder as "the open half" of a row; the owner is never fenced out.
- **The landing owns these files, so do not edit them:**
  - `scripts/complexity_ledger.py` (BASELINE)
  - `promptpotter/assets/behaviour_keys.json`
  - `webapp/lib/api/types.generated.ts`
  - `webapp/lib/served-values.generated.ts`
  - `assets/optimizers/potter/resolved_schemas.json`
  - `docs/specs/roadmap.md`
  - `docs/specs/code-debt-cleanup.md`
  - `CHANGELOG.md`

  Name each debt row you close or file, and each citation your commit makes stale, in the report instead. This
  overrides `common.md`'s permission to edit `code-debt-cleanup.md`.
- **Tests and offline legs.** Add your facts to the test file `tests/CLAUDE.md` assigns, under a heading of your
  own. A leg change in `scripts/offline_run.py` or `scripts/offline_world.py` is yours only where your fact needs
  it; name it in the report.
- **Four other chains build beside you** (CONN, L4MENU, ENVDOOR, ACCT and SCHEMA, minus you). They share only these
  files, and each touches only its own defs there:

| File | Who edits what |
|---|---|
| `scripts/offline_run.py` | L4MENU `BehaviourTrace.inner_half`, `behaviour_keys`, `digests` · ENVDOOR the `send_pacing.cache_clear` line and the pacing setup |
| `scripts/offline_world.py` | ENVDOOR the `providers()` row (l.~288) and `RATE_LIMITS` (l.~1272) · CONN reads its endpoint lines, edits none |
| `infrastructure/store/{root,stores}.py` | ENVDOOR `Root` (rate caps, the pacing book) · ACCT `build_stores`, `Stores.stamps`, `sandbox_store` |
| `application/maintenance/landing_key.json` | any chain whose shape moves it regenerates it; the landing keeps one |
| `tests/factories.py` | CONN l.~432 (`fake_connector`'s endpoint) alone; every other chain reports |
| `tests/test_identity.py` | CONN its three named call sites + its heading · L4MENU its heading |
| `tests/test_security.py` | ENVDOOR its named call sites · ACCT its heading |
| `tests/test_{spend,archive,connectors,world_edges,scoring,ruler}.py` | each chain appends under a heading of its own |

  A "Decided (exception…)" line in § L4MENU outranks the read-only and test rules above for exactly the lines it names.

- **No backward compatibility**, no migration, no reader of two shapes. A run-data reshape wipes; name the wipe
  and the landing key's move.
- **Public repo:** no box or desk campaign, cycle or job ids.

## Done when
- Each link's fact is red at BASE (show it) and green at your tip.
- Each named grep reaches its target.
- `scripts/gate.py --changed` and your test file are green, or each red is named with its cause. Do not run the full
  gate: `surface-ledger`, `doc-claims`, `ts-types`, `optimizer-schemas` and `offline-run`'s keys are the landing's,
  and it runs the full gate on the merged group. Known flakes: `test_security`'s parallel one and
  `webapp/e2e/cold/launch.spec.ts:34` (about 1 in 3); name them if they show.
- Equals-main against BASE: decisions per leg, UNMOVED or each move named with its cause; digests and behaviour
  keys old -> new.
- `package_lines` against BASE (+/-) per link. Justify growth line by line.

"All checks green" alone is not done.

Push `arc/x16-l4menu` and the report as `out/x16-l4menu-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § L4MENU. An outer offers a field only where its node ran, and a θ merge names its scale
- **Owner**: `domain/l4/inner_facts.py::InnerCellFacts` (the per-inner-cell facts every link reads or writes), built by
  `domain/l4/proxies.py::inner_cell_facts`.
- **Owns** (at `43d935d0b`, all (m)): `domain/l4/{inner_facts,proxies}.py` (`InnerCellFacts` 16 hits across package and tests;
  `INNER_CELL_TERMS` 5), `application/optimizer_contract.py` (`Target` l.313; `BehaviourKeys` l.645-660),
  `application/bench/node_context.py::BenchTarget` (l.~410-480), `optimizers/potter/dispatch/{bundle,facade}.py` and
  `optimizers/potter/l1.py` (the two `l1_target_schema` call sites, facade l.425 and l1.py l.356; `grep -c l1_target_schema`
  = 5 incl. one `CLAUDE.md`), `evidence/{metric_catalogue,grid,read,subjects}.py` (`cell_channels|merge_cells|_poolable|_pool_note`: `grid.py` 8, `read.py` 8, `metric_catalogue.py` 4;
  `formula/compiler.py` 3 only supplies `.names`),
  `webapp/components/compare/{ChannelCard,ChannelDetail}.tsx` (render a `Said` from a `SubjectReading` note, l.146 / l.137),
  `scripts/offline_run.py` (`BehaviourTrace.inner_half` l.1038, `behaviour_keys` l.~2670-2706, `digests` l.2651),
  `docs/concepts/l4.md` (4 `estimator` hits), `docs/developer/offline-run.md` (1), `application/evidence/CLAUDE.md` (1).
  Generated, landing-owned: `promptpotter/assets/behaviour_keys.json`, `webapp/lib/api/types.generated.ts`; and the new corpus file of
  link 3 (generated beside the keys; the chain writes the writer, the landing writes the file).
  **Not edited, by evidence:** `injections/catalogues.py`, `l1_wire_schema.py` and `injections/layer_state.py` (`critique_axes`) all read
  the schema `l1_target_schema` returns; OPT's `offers_param` (bundle.py l.31) gates a lever on the wire's graft, a different
  question, and a node held at `l1_target_schema` never reaches any of the three. `scoring/sample_measurement.py` (read-only; its 8
  `step_timings` hits stay): no link needs it.
- **Links**:
  (1) **A node ran where its run's ledger holds a call of it; the menu reads that.** `InnerCellFacts` gains
  `nodes_called: list[str]` (sorted), filled in `inner_cell_facts(result)` from `result.spend.by_node` keys (`SpendRollup.by_node`,
  one bucket per node a call was banked on; nested runs' nodes sit in `by_nested_node`, so no prefix leaks in) (m). The fact rides
  the cell's `cell_report["inner"]` with no new plumbing (it is outside `_FACT_OF_KEY`, so `inner_cell_report` already files it).
  `Target` gains `nodes_ran: frozenset[str] | None`; `BenchTarget` unions `inner_facts_of(cell.facts.pipeline).nodes_called` over the
  cycle's graded cells (`self._cycle.rounds[*].results`, as `earned_blocks` already walks `rounds[0].results`), and is `None` where no
  cell carries the fact. `bundle.py::l1_target_schema` becomes `l1_target_schema(target)` and, where `nodes_ran` is not `None`,
  holds every prompt node outside it by the existing `schema.narrow` (`NodeSearchNarrowing(param_keys=[], prompt_fields_held=<all its
  prompt fields>)`, l.1019-1030 / l.1380): one site for the wire, the catalogue and the critique's axes, and `parse_population`'s validator
  (l1.py l.356) refuses what the menu no longer offers. **Decided:** `None` is UNOBSERVED, never "no node ran": a campaign whose rows
  file no node-call fact (an HTTP backend runs its nodes elsewhere; core stamps `step_timings` for the terminal alone, row_diagnostics
  l.113 / backend.py l.95) keeps its whole menu. Today only the L4 outer's inner cells file the fact, so the debt row's "for every
  campaign" lands as "every campaign whose ledger holds the calls"; a core stamp for in-process nodes would be an edit to
  `sample_measurement.py` (read-only): the chain REPORTS it, with `git grep -n step_timings -- promptpotter/application/scoring/sample_measurement.py` (8).
  `PipelineNode.fired_on` and `optimizer_manifest.py::fired_on` stay: they say what a backend is SENT (`running_nodes`, wiring l.94),
  which is not what the menu offers.
  (2) **`InnerCellFacts` carries its series' `calibration_model`; a θ merge over two scales refuses.** The field is
  `CalibrationModel | None` (`ruler.py` l.91; `None` is the cold third state, never "1PL"), read in `inner_cell_facts` off the series' first
  non-null `AbilityReading.calibration_model` (`LevelSeries.stamp` is one scale for every level), `None` where the series is absent.
  `THETA_TERMS = frozenset({"origin", "final_lift", "peak_lift"})` is added beside `INNER_CELL_TERMS` with an import-time assert that it
  equals the keys of `metric_catalogue.py::_ENTRIES` whose `unit == "theta"` (one spelling of "θ-unit", two owners today). The served
  merge takes the scales: `metric_catalogue.py::cell_scales(rows) -> dict[cell_query, CalibrationModel | None]` beside `cell_channels`
  (omits a row carrying no inner facts), `merge_cells(values, metric, scales)` returns `None` where the metric is θ-unit (`metric.unit ==
  "theta"` or the compiled expression's `.names` meets `THETA_TERMS`; a custom `expr:` is typed `score` at l.~255, so the names test is
  the one that catches it) and the cells span more than one scale. The refusal is SERVED: `SubjectReading` gains `scales` (the per-cell
  map) and `pool_refusal: str` (`""` where none); `grid.py::_poolable` extends to "one bank AND one scale" and `_pool_note` says which, so
  the factor pool and the per-subject row refuse by one rule; the two webapp cards render `pool_refusal` as `<Said tone="warn">` beside
  `comparable_note`. **Decided:** the loop's own score is not touched: its scored proxy is the held-out headline (`OuterSampleProxies.held_out_lift`),
  never θ, so only the served evidence reads pool θ (the debt row's "formula read" is the custom expression above).
  (3) **The estimator's corpus is the offline L4 leg's outputs, committed under 1 MB.** Premise half-stale (m): the key already hashes the leg's
  outputs (`BehaviourTrace.inner_half()` = `[decisions["inner"], inner_requests]`, offline_run.py l.1038, hashed at l.2699), from a
  trace that lives only in a run's scratch, so the committed key names no input a reader can open. **Decided:** `inner_half()`'s
  canonical JSON is written to `promptpotter/assets/estimator_corpus.json` by `offline_run.py::behaviour_keys` (compact, sorted keys),
  `BehaviourKeys.estimator` is `stable_hash` of that file's text, and `behaviour_keys.json` names it (`"estimator_corpus":
  "estimator_corpus.json"`) so the entry names its key's inputs. The 1 MB bound and `hash(file) == estimator` are checks in production
  (`BehaviourKeys.held()`, per tests/CLAUDE.md "structural invariants live in production"), and the writer refuses past the bound.
  Measured size (m, a recent local L4 leg's trace, not the tip): inner decisions 420 KB + request hashes 5 KB compact, 21 inner campaigns: under the bound with room; if the tip's leg lands over, the corpus drops the `decisions` keys no number reads
  (the chain names which) rather than the bound moving.
- **Red at base**: (1) `git grep -c nodes_called -- promptpotter` 0 -> >=6; fact in `tests/test_identity.py` under its own heading (shared
  file: add only), on the existing `l4_outer` run's schema: `l1_target_schema` with `nodes_ran={"l1_generate"}` leaves `l3_plan` with no
  open prompt field and no key in `node_param_keys()` (base: both still offered), and with `nodes_ran=None` the menu equals today's
  (unobserved keeps it); a rule table in `tests/test_ruler.py` (own heading): `inner_cell_facts` over a rollup banking one call on one node
  has `nodes_called == [that node]` (base: no attribute). (2) `tests/test_archive.py` rule (own heading): `merge_cells` of two cells
  scaled `1PL`/`2PL` on `final_lift` is `None` with a refusal note, of two `1PL` cells is an estimate, of `1PL` + `None` (cold) is `None`
  (base: pools all); `git grep -c calibration_model -- promptpotter/domain/l4` 0 -> >=3. (3) `git ls-files -- promptpotter/assets | grep -c
  estimator_corpus` 0 -> 1; `git grep -c estimator_corpus -- promptpotter scripts` 0 -> >=3; the corpus byte length < 1,000,000.
- **Report, not edit**: `tests/test_identity.py` / `tests/factories.py` are shared (own heading only): `factories.py::cycle_result`
  (l.1307) builds `spend` empty, so the rule in `test_ruler.py` replaces `spend` the way `test_spend.py` l.3210 does; any change there is
  reported with its line. `scoring/sample_measurement.py` (core's node-call stamp, above). Landing-owned: `behaviour_keys.json`
  (`estimator` old `7aa7bfe402ffdfa0` -> new, plus the new key), the new corpus file, `types.generated.ts` (`SubjectReading`), the
  `scripts/complexity_ledger.py` baseline (+/-). Debt rows closed by the landing: `code-debt-cleanup.md` l.298-304 (θ over cells' own
  rulers), l.674-683 (edit menu offers inner nodes that never fire), l.691-695 (estimator has no golden corpus); citations made stale:
  `docs/concepts/l4.md` l.83 (`cell_estimator` keys), `offline-run.md`'s estimator line. Shares defs with the other chains of this batch:
  `application/optimizer_contract.py` (`Target`, `BehaviourKeys`) and `scripts/offline_run.py` are the likely overlaps (see CONN's `Connector`,
  UNREAD/SCHEMA if they touch the contract or the legs); `evidence/{read,grid,subjects}.py` with any chain re-keying evidence reads.
- **Wipes**: every archived row carrying `cell_report["inner"]` (an L4 outer cell): `InnerCellFacts` gains two required fields and
  `inner_facts_of` validates strictly, so an old row refuses to read; the estimator key moves, which re-keys every L4 outer cell. Count
  before wiping (`ls .promptpotter/projects/*/campaigns`), name the count in the commit; no reader of two shapes, no migration. Rides the
  wave's one landing key.
- **[est]** `+110 / −20` (source said `+60 / −20`: the growth is link 2's served refusal (`scales`, `pool_refusal`, two card renders, +45)
  and link 3's writer plus production check (+40); link 1 is +25). **Deps**: OPT landed (`offers_param`, adcb1fa39); none open. Then a
  paid L4 C0 re-reads the menu (not this chain's spend).
