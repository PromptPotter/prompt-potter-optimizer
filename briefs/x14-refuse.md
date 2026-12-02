# x14-refuse: wave 1 of the remaining roadmap

BASE: `origin/release/next` at its tip when you start. x13-fold has NOT landed yet and builds beside you: `runner/measure.py`, `domain/cycle_state.py::_take`, `domain/scoring.py::CellSheet.filled_from` and `domain/fitness_fold.py` are its; read them, never edit them. It carries x13-author (`fc71d0d18`): a refusal names
its author by type (`OperatorInputError`, `OptimizerOutputError`, `BackendAnswerError`; `shared/errors.py::REFUSED_BY`;
the stops `input_refused`, `optimizer_output_refused`, `backend_answer_refused` in `domain/phases.py::REFUSAL_STOPS`).
Build on those; never re-type a refusal by `code`.
SPEC: § REFUSE below and `common.md`; where they differ, this brief wins. § REFUSE is a planner's reading at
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

Push `arc/x14-refuse` and the report as `out/x14-refuse-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § REFUSE. A refusal is a served row, and its acts stay on the kept `Refusal`
- **Owner**: `shared/errors.py` (the row: code, status, words; never acts, per the 11-30 decision C17′).
- **Owns** (`KeptRefusal|resolver_failed|worded_refusal|outside_free_tier_refusal|not yours to set|filable`):
  `domain/hierarchy.py` 11, `domain/phases.py` 7, `host_surface.py` 5, `account.py` 4, `bench/line.py` 4,
  `cycle_reads.py` 3, `hierarchy_listing.py` 3, `hierarchy_subtree.py` 3, `served_dashboard.py` 3, `domain/bench.py` 3,
  `command_reading.py` 2 (read only, report), `commands/dispatcher.py` 2, `jobs/launcher/admission.py` 2,
  `preflight.py` 2, `domain/command_events.py` 2, `commands/origin_resolving.py`, `exhibit.py`, `free_tier.py`,
  `domain/activity.py`, `command_kinds.py` 1 each, `scripts/gate.py` 2, `tests/test_security.py` 3;
  `webapp/components/account/AccountPreferencesTab.tsx`, `shell/remote/RunLimitsControl.tsx`, `lib/hooks/useFiles.ts`, `lib/api/types.ts`.
  The 161/63 `code ?= ?"` sites are **read, not swept** (the sweep stopped twice).
- **Links**: (1) one table lists every served code with its status, declared where its enum lives; a test fails on a
  served code outside it; the three decided statuses (401 `host_bearer_refused`, 503 `data_root_unlanded`, 409
  `campaign_roster_unreadable`). (2) a door serves the kept `Refusal`; `KeptRefusal.raised` (l.146 (m), a lossy
  `PotterError` rebuild) deletes. (3) `resolver_failed` carries a typed cause, never the exception's text; Propose
  reads the draft's served refusal as Start does. (4) a preflight refusal carries its act's sentence (the run dock);
  the free-tier refusal is sentences with its doors as links. (5) `filable` serves its refusal as a `Said`; both
  "not yours to set" literals go.
- **Red at base**: a rejected act read twice serves its `next_acts` both times; no served message holds "Pydantic";
  a served code outside the table fails the test; a keyless upload's Propose is disabled.
- **[est]** `+90 / −80`. **Wipes**: none (a command-log row keeps its shape [U]). **Deps**: x13-author landed.
  Shares `hierarchy_listing.py` and `hierarchy_subtree.py` with READS by def: REFUSE the `filable` answers only.

