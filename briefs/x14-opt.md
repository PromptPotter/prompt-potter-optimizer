# x14-opt: wave 1 of the remaining roadmap

BASE: `origin/release/next` at its tip when you start. x13-fold has NOT landed yet and builds beside you: `runner/measure.py`, `domain/cycle_state.py::_take`, `domain/scoring.py::CellSheet.filled_from` and `domain/fitness_fold.py` are its; read them, never edit them. It carries x13-author (`fc71d0d18`): a refusal names
its author by type (`OperatorInputError`, `OptimizerOutputError`, `BackendAnswerError`; `shared/errors.py::REFUSED_BY`;
the stops `input_refused`, `optimizer_output_refused`, `backend_answer_refused` in `domain/phases.py::REFUSAL_STOPS`).
Build on those; never re-type a refusal by `code`.
SPEC: § OPT below and `common.md`; where they differ, this brief wins. § OPT is a planner's reading at
`703ebaedc`: its counts are hits/files there, and every def body in it is [U] until your first link re-reads it.

## Rules
- **Read only, never widened into** (another line rewrites them): `infrastructure/holders.py`,
  `application/jobs/{holds,registry,reaper,quota}.py`, `application/jobs/launcher/{held,opening}.py`,
  `domain/{money_fold,fork,job,command_events,spend_rollup}.py`, `domain/records/money.py`,
  `infrastructure/llm/{spend_book,pricing,reuse_cache,telemetry}.py`, `infrastructure/store/{wallet_store,command_log}.py`,
  `infrastructure/{run_state,backend}.py`, `infrastructure/identity/accounts.py`, `shared/identity.py`,
  `application/{command_reading,queued_launch,browser_sign_in}.py`, `application/commands/{dispatcher,launching}.py`,
  `application/initialization/stages.py`, `application/scoring/sample_measurement.py`, `application/bench/fork.py`,
  `application/runner/entry.py`, `scoring/turns.py::_ScoringPhase.affordable`, `connectors/harbor.py`,
  `presentation/mcp/server.py`. If your fact needs an edit there, build the rest, and report the edit with its grep and
  the line it would change. This rule overrides "widen Owns" below.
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
  own. `scripts/offline_run.py` and `scripts/offline_world.py` belong to the WORLD chain alone. Any other chain
  that needs a leg changed reports it.
- **Seven other chains build beside you** (READS, RECS, OPT, REFUSE, TERM, NODEUI, WORLD and GATE, minus you).
  They share only these files, and each touches only its own defs there:

| File | Who edits what |
|---|---|
| `application/served_dashboard.py` | READS `ServedDashboard.series_held`, `_serve` · RECS the served press field · REFUSE the `filable` / refusal fields |
| `domain/cycle_state.py` | READS the `superseded_by` clauses · RECS the `ArmRecord` fold arm |
| `bench/node_context.py` | RECS its 2 `ArmRecord(` sites · OPT its 2 grounding sites |
| `bench/line.py` | READS `pair_on_bench`, the `line_walks` caller · REFUSE its 4 refusal sites |
| `hierarchy_listing.py`, `hierarchy_subtree.py` | READS everything but the `filable` answers · REFUSE those |
| `read_params.py`, `host_surface.py` | TERM owns both · READS and REFUSE report their lines to TERM |
| `views/readout.py` | RECS `_handle_sample_started` · TERM `ReadoutProjection.on_cycle` |
| `scripts/gate.py` | GATE owns it · REFUSE's `refusal-words` hits are read, not edited |
| `scripts/offline_world.py` | WORLD owns it · OPT reports its grounding fixture |
| `webapp/components/node-surface/L1Variants.tsx` | OPT the grounding's shape · NODEUI the cast |

- **No backward compatibility**, no migration, no reader of two shapes. A run-data reshape wipes; name the wipe
  and the landing key's move.
- **Public repo:** no box or desk campaign, cycle or job ids.

## Done when
- Each link's fact is red at BASE (show it) and green at your tip.
- Each named grep reaches its target.
- The full `scripts/gate.py` (`--web` included) is green, or each red is named with its cause. The HoverCard and
  `test_security` parallel flakes are known (§ 14 rows); name them if they show.
- Equals-main against BASE: decisions per leg, UNMOVED or each move named with its cause; digests and behaviour
  keys old -> new.
- `package_lines` against BASE (+/-) per link. Justify growth line by line.

"All checks green" alone is not done.

Push `arc/x14-opt` and the report as `out/x14-opt-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § OPT. An optimizer declares on its wire what its prompt promises
- **Owner**: `optimizers/potter/dispatch/schemas.py::VariantEvidenceGrounding` (`citation: str`, l.89-91 (m)).
- **Owns** (`VariantEvidenceGrounding|EvidenceGrounding|citation_not_in_panel|_EVIDENCE_RE|citable=`): `injections/panels.py` 12,
  `injections/layer_state.py` 11, `injections/catalogues.py` 6, `validators.py` 3, `domain/opt_search_point.py` 3,
  `optimizer_contract.py` 2, `bench/node_context.py` 2, `behavior_checks.py` 2, `l1_failures.py` 2, `schemas.py` 2,
  `dashboard_rows.py` 2, `l1.py`, `domain/failures.py`, `tests/test_scoring.py` 1 each; `scripts/offline_world.py` (reported
  to WORLD), `webapp/components/node-surface/L1Variants.tsx`. (`offers_param|_nested_param_property|_r_pipeline_param_catalogue`):
  `l1_wire_schema.py` 4, `catalogues.py` 3, `layer_state.py` 2, `bundle.py` 1. (`resolve_node_layout\(|resolve_layout_override\(|def _laid`):
  `dispatch/layout.py` 7, `facade.py`, `layer_state.py`, `registry.py`, `l1.py`, `validators.py` 1 each. (`parse_population\(`):
  `l1.py` 2. (`ParetoSet`): `gepa/members.py` 8.
- **Links**: (1) the grounding is a checked row id plus a quote searched in that row's item; the cut marker is visible;
  `targets_rows` is tied to the quoted row; the refusal names the unmatched words; `_EVIDENCE_RE`'s second rule goes.
  (2) `offers_param` takes the node, so catalogue and wire agree. (3) a layout laid back is the identity on every node;
  one reader of `resolve_node_layout(node, Calls.levers(node))` (3 re-derivations → 1). (4) `parse_population` takes
  the parent once. (5) GEPA's Pareto set is seeded in run init; `Minibatch.draw` (l.156 `ctx.put` (m)) writes nothing.
- **Red at base**: a citation prefixed `#156 |` whose text is in the rendered row passes, and one quoting another
  row's text refuses naming the words; the 9,000-edit round trip is the identity on `l1_critique`, `l2_context`,
  `l3_plan`; `Minibatch.draw` asked twice writes no state; a non-potter fork's L1 catalogue lists no lever its wire lacks.
- **[est]** `+120 / −90` (link 1 adds a typed fact). **Wipes**: none on disk [U: `EvidenceGrounding` is on
  `opt_search_point`; if it is filed, old individuals stop loading and it joins RECS' wipe]. **Re-key**: potter and
  gepa, one landing. **Deps**: none. Then the C0 re-measure (PAID, § 4).

