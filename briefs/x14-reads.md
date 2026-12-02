# x14-reads: wave 1 of the remaining roadmap

BASE: `origin/release/next` at its tip when you start. It carries x13-fold (the walk rows, the overlap pair, the level unit). It carries x13-author (`fc71d0d18`): a refusal names
its author by type (`OperatorInputError`, `OptimizerOutputError`, `BackendAnswerError`; `shared/errors.py::REFUSED_BY`;
the stops `input_refused`, `optimizer_output_refused`, `backend_answer_refused` in `domain/phases.py::REFUSAL_STOPS`).
Build on those; never re-type a refusal by `code`.
SPEC: § READS below and `common.md`; where they differ, this brief wins. § READS is a planner's reading at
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

Push `arc/x14-reads` and the report as `out/x14-reads-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § READS. A line's standing is folded once and every reader reads that
- **Owner**: `application/hierarchy_subtree.py::_place_lines` (l.441 (m)) for the verdict; the line's ledger for the folds.
- **Owns** (`def (_serve|cycle_entry|_cycle_facts)\b|series_held|pair_on_bench|earlier_measured|superseded_by|_place_lines|line_retired`
  over `promptpotter webapp scripts tests`): `hierarchy_subtree.py` 6, `served_dashboard.py` 8, `domain/cycle_state.py` 4,
  `bench/line.py` 3, `evidence/head_to_head.py` 2, `hierarchy_listing.py` 2, `inner/spawn.py` 1, `read_params.py` 1,
  `domain/cycle_index.py` 1, `store/read_model.py` 1, `tests/test_archive.py` 3, `test_scoring.py` 2, `test_world_edges.py` 2,
  `webapp/lib/api/reads.ts` 2. Plus `line_walks|individual_cells\(`: `bench/held_out.py` 3, `evidence/read.py` 2,
  `views/measurement_log.py` 2, `closed_rounds.py`, `bench/line.py`, `domain/round.py`, `cycle_state.py`, `read_model.py` 1 each;
  `store/campaign_store.py::list_campaigns` (2 `logger.warning`); `views/render/ansi.py::render_population`.
- **Links**: (1) one retirement verdict: `hierarchy_listing.py::cycle_entry` still tags off `index.superseded_by`
  (l.298 (m)) beside `_place_lines`' "one verdict" (l.441-445 (m)); the listing reads the line's verdict and the
  index field goes if nothing else reads it (`inner/spawn.py` l.187, `read_model.py` l.873 do). `450512fe8` already
  made the fold clear it on a resume (`cycle_state.py` l.212 (m)), so this link is probably a **deletion with a grep
  done-when** (`superseded_by` in `hierarchy_listing.py` 1 → 0), not a red fact. (2) `line_walks`
  serves walks keyed by individual; the per-individual re-scan deletes (`walk\.individual_id == individual_id` 1 → 0).
  (3) "closer to" and descent fold once per candidate; `earlier_measured` and `_descent`'s 4096-entry lru delete.
  (4) "the same bench set read alike" is a banked fact of two passes; `pair_on_bench` leaves `head_to_head.py` (1 → 0)
  and `_read` stops re-folding `standing_rounds` per GET; in the same `_read`, a line's head-to-head prints the line's
  round count, not its root cycle's (`rounds=reading.cycle_rounds_scored`, l.645 at `fc71d0d18`). Spend figures in
  `_read` are not this chain's: leave them as they are. (5) a poll naming the series it holds reads no closed round
  (`ServedDashboard.series_held`). (6) an unreadable manifest is a typed listing row; `render_population`'s column is
  `candidate_diff.py::loci_text` (`arm\.overlay` in `ansi.py` 1 → 0).
- **Red at base**: a campaign with a corrupt manifest is listed unreadable; a poll naming its held series reads no
  closed round; a 300-candidate subtree read sorts once [U how to assert without a timer: count the fold's calls];
  the head-to-head GET calls `pair_on_bench` 0 times. (A resumed parent reading live in both is [U], likely green.)
- **[est]** `+140 / −260`. **Wipes**: links 3 and 4 add a record kind or a fold clause; the brief decides fold clause
  first (no wipe). If a record kind is needed, it joins RECS' wipe. **Deps**: none. Shared files: the table above.

