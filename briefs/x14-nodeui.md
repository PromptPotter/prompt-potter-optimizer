# x14-nodeui: wave 1 of the remaining roadmap

BASE: `origin/release/next` at its tip when you start. x13-fold has NOT landed yet and builds beside you: `runner/measure.py`, `domain/cycle_state.py::_take`, `domain/scoring.py::CellSheet.filled_from` and `domain/fitness_fold.py` are its; read them, never edit them. It carries x13-author (`fc71d0d18`): a refusal names
its author by type (`OperatorInputError`, `OptimizerOutputError`, `BackendAnswerError`; `shared/errors.py::REFUSED_BY`;
the stops `input_refused`, `optimizer_output_refused`, `backend_answer_refused` in `domain/phases.py::REFUSAL_STOPS`).
Build on those; never re-type a refusal by `code`.
SPEC: § NODEUI below and `common.md`; where they differ, this brief wins. § NODEUI is a planner's reading at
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

Push `arc/x14-nodeui` and the report as `out/x14-nodeui-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § NODEUI. The node surface renders what `/pipeline?at=` and the audit read serve
- **Owner** [U], **recon first**: link 0 names the def that serves `/pipeline?at=` and the one behind the audit read
  (by name only: `pipeline_resolve.py::served_pipeline`, `application/pipeline_responses.py`; my grep for the route
  found nothing) and `domain/arms.py::ARM_END_INFO`. If either sits in a file another wave-1 chain owns, NODEUI moves
  to wave 2; it builds nothing before that is answered.
- **Owns** (`axisMenu|as Variant|config\["model"\]|usage\.input \+ usage\.output|segmentPrompt\(|snippetSupersedes|nodeLocked|objectOf`
  over `webapp`): `NodeConfigEditor.tsx` 8, `SchemaTreeEditor.tsx` 7, `PromptFieldsEditor.tsx` 3, `SnippetLibrary.tsx` 3,
  `lib/derivations/prompt-segments.ts` 3, `NodeDetail.tsx` 2, `L1Variants.tsx`, `PromptSegments.tsx` 1; `MeasurementRun.tsx`
  ("rejected"); the server halves named in link order.
- **Links**: (1) the read serves each value's inert / user-added flag, `nodeLocked` and the tunables count; the client
  diff goes. (2) the served param names its editable types and the server closes the schema (`optimizer_template.py::wire_closed`);
  `objectOf`'s forced `required` goes. (3) the audit read serves the asked model, the token total and "not reported".
  (4) the prompt-edit command banks its superseding snippet versions; the client loop of `bank-snippet` goes.
  (5) `Variant` is a generated type; `MeasurementRun.tsx` prints `ARM_END_INFO.invalid`.
- **Red at base**: `git grep -cE 'axisMenu|as Variant|config\["model"\]|segmentPrompt\(' -- webapp/components` is 0;
  `git grep -ciE "rejected|additionalProperties: false" -- webapp/components/node-surface` (7/3 (m)) is 0.
- **[est]** package `+60 / −10`, webapp `+40 / −220` [U]. **Wipes**: none. **Deps**: none. `L1Variants.tsx` is
  shared with OPT link 1 (OPT: the grounding's shape; NODEUI: the cast).

