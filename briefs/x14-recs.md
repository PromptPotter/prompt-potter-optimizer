# x14-recs: wave 1 of the remaining roadmap

BASE: `origin/release/next` at its tip when you start. It carries x13-fold (the walk rows, the overlap pair, the level unit). It carries x13-author (`fc71d0d18`): a refusal names
its author by type (`OperatorInputError`, `OptimizerOutputError`, `BackendAnswerError`; `shared/errors.py::REFUSED_BY`;
the stops `input_refused`, `optimizer_output_refused`, `backend_answer_refused` in `domain/phases.py::REFUSAL_STOPS`).
Build on those; never re-type a refusal by `code`.
SPEC: § RECS below and `common.md`; where they differ, this brief wins. § RECS is a planner's reading at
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

Push `arc/x14-recs` and the report as `out/x14-recs-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § RECS. A record carries the fact its reader words, filed where it moves
- **Owner**: `domain/records/passes.py` (the cell lines) and `runner/measure.py::_walk_population` (the arm's state).
- **Owns** (`ArmRecord\(`): `runner/measure.py` 4, `bench/node_context.py` 2, `runner/round.py`, `cycle_state.py`,
  `dashboard_fold.py`, `narration.py`, `records/rounds.py` 1 each, `tests/factories.py`, `test_archive.py`, `test_spend.py` 3.
  (`sample_lookahead|sample_abreast|expires when this round`): `views/readout.py` 6, `dashboard_fold.py` 3,
  `run_phase_control.py` 2, `scoring/walk.py` 2, `records/passes.py` 2, `commands/loop_commands.py`, `measure.py`,
  `scoring/turns.py` (not `affordable`), `served_dashboard.py`, `command_kinds.py` 1 each, `scripts/offline_run.py` 2.
  (`still waiting`): `domain/narration.py` l.432. (`WireRecord`): `domain/wire_record.py`, `scripts/build_specs.py`.
- **Links**: (1) an arm's state is filed at the decision that moves it; `on_turn`'s per-cell `ArmRecord` (l.553 (m))
  goes. (2) `SampleStartedRecord` says whether the press expires; the readout's composed "(armed, expires…)" reads it.
  (3) a wait is a state with a start, said once and aged by its reader; the 10-second heartbeat line goes.
  (4) [U] a cell that stops a walk: `walk.py::Walk.take` raises `StopLoop` at l.454 before `ctx.sample_scored` at l.457
  (m); the debt row's re-test decides whether it still stands. (5) the data-root spec is generated from the wire record.
  (6) [U] what of θ still rides the round's statement (`Round.ranked`, `ScoreboardRow`, `ArmFit`): delete or keep, named.
- **Red at base**: a `block_size=1` race files one arm line per decision, not per cell; a 10-minute wait leaves ≤ 2
  readout lines; an every-round press is not narrated as expiring; every spec key appears in the file a leg writes.
- **[est]** `+70 / −110`. **Wipes**: `sample_started` and `arm` lines reshape: every cycle ledger, counted and named;
  one landing-key move for the wave. **Deps**: x13-fold landed (`measure.py`). Shares `views/readout.py` with TERM:
  RECS `_handle_sample_started`, TERM `ReadoutProjection.on_cycle`.

