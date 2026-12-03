# x18-unread: wave 4 of the remaining roadmap (free builds)

BASE: `origin/release/next` at its tip when you start (`00bfbb4f8` or later). It carries waves 1-3 (READS through NODEUI,
LEDGER, SCHEMA, ACCT, L4MENU, ENVDOOR links 1-2, SMALL, CONN, BENCHROWS, SNIPFORK). Read
`git log --oneline -8 origin/release/next` first: each landing's body names what it changed, and a def this brief
names may have moved.
SPEC: § UNREAD below and `common.md`; where they differ, this brief wins. A count or def marked (m) was measured at
the commit its section names; anything else is [U] until your first link re-reads it. A **Decided:** line is a
decision already made: build it, never reopen it.

## Rules
- **Read only, never widened into** (another line rewrites them): `infrastructure/holders.py`,
  `application/jobs/{holds,registry,reaper}.py`, `application/jobs/launcher/{held,opening,admission}.py`,
  `domain/{money_fold,job,command_events,spend_rollup}.py`, `domain/records/money.py`,
  `infrastructure/llm/{spend_book,pricing,reuse_cache,telemetry,wallet}.py`, `infrastructure/store/wallet_store.py`,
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
  - `promptpotter/assets/behaviour_keys.json`, `promptpotter/assets/estimator_corpus.json`
  - `webapp/lib/api/types.generated.ts`
  - `webapp/lib/served-values.generated.ts`
  - `assets/optimizers/potter/resolved_schemas.json`
  - `docs/specs/roadmap.md`
  - `docs/specs/code-debt-cleanup.md`
  - `CHANGELOG.md`

  Name each debt row you close or file, and each citation your commit makes stale, in the report instead. This
  overrides `common.md`'s permission to edit `code-debt-cleanup.md`.
- **Tests and offline legs.** Add your facts to the test file `tests/CLAUDE.md` assigns, under a heading of your
  own, numbered after the file's last `# N.` section and with no chain id in it. A leg change in
  `scripts/offline_run.py` or `scripts/offline_world.py` is yours only where your fact needs it; name it in the report.
- **Two other chains build beside you** (UNREAD, SCORER and DBPAY, minus you). They share only these files, and each
  touches only its own defs there:

| File | Who edits what |
|---|---|
| `application/read_params.py` | UNREAD `CycleEventsParams` · SCORER `DatasetCellsParams.logged` |
| `application/maintenance/landing_key.json` | any chain whose shape moves it regenerates it; the landing keeps one |
| `tests/test_identity.py` | SCORER its four named lines only |
| `tests/test_{world_edges,scoring,connectors}.py` | each chain appends under a heading of its own |

  A "Decided (exception…)" line in § UNREAD outranks the read-only and test rules above for exactly the lines it names.

- **No backward compatibility**, no migration, no reader of two shapes. A run-data reshape wipes; name the wipe
  and the landing key's move.
- **Honest traces:** an unobserved value is unknown (`None`), never 0, a default or a bound.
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

Push `arc/x18-unread` and the report as `out/x18-unread-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § UNREAD. Every served field has a reader, or is deleted at the server
- **Owner**: the gate's `p_served` count, `scripts/complexity_ledger.py::_served_properties` (l.123) and `_read_names` (l.310),
  BASELINE 192 (m). It counts every property of every schema in `docs/specs/openapi.generated.json` (1,876 occurrences, 940
  distinct names (m)) whose NAME no webapp source, CLI file or terminal view reads (`.name`, `["name"]`, a destructured binding).
  Re-measured at `43d935d0b` by the same regexes over a `git archive` of the tip, with no gate run: **191** unread occurrences
  (192 by the gate; the 1 is my text approximation of `_without_types`). CANDUI, NODEUI and PAGEUI have landed and the count is
  still 191-192, so they added readers to names other unread fields do not share.
- **The 191, by what decides each** (m, per schema; a name counts on every schema declaring it):
  - **Request-only schemas, 58**: `descend` on 11 command payloads (one field, `CyclePayload.descend`, `command_payloads.py` l.141, laid
    on 11 schemas), `keep_rounds`, `bulletin_id` x2, `RevokeApiTokenPayload.token_id`, `rerun`, `afresh`, `BankSnippetPayload.experiment`,
    `SubmittedArm.prompt_fields`, `HeadToHeadPlan.budgets`, `HeadToHeadPriceBody.plan`, `EditDraftPatch` x3, `AnswerTermsFile` x2,
    `OptimizationOverrides` x2, and the three `_partial(CampaignConfig)` copies `ConfigEdit`, `CampaignLayer`, `OptimizationLayer`
    (10 each; `draft_edit.py` l.61-70). Every one is a body the browser WRITES (`commands.ts` l.100-111 builds `{ descend }`; a
    write is no read to the gate), referenced only from a `requestBody` (m: 47 request bodies; `ConfigEdit` <- `EditDraftPatch`,
    `CampaignLayer` <- `MintCampaignPayload`).
  - **Knob fields shown by a row, 24**: `CampaignConfig` 10 (`bench_trigger dataset_split exclude_nodes judges optimizer_narrowing
    origin_panel_cells origin_replicates run_seed sp_budget_origin task_framing`) and `OptimizationConfig` 10 (`arm_gate call_target
    degradation_fatal_fastpath degradation_threshold elimination_n_min halt_at_fitness lives not_separated_stall origin_gate
    panel_gate`), each `Knob(..)`-declared (m, `campaign_config.py` l.144-390), plus the nested `tolerance` x2 and `cap` x2. The
    browser shows every one through `config-map`'s `ConfigKnob` row (`pipeline_responses.py` l.820 `path`/`label`/`value`/`source`,
    built over `KNOBS`, l.907) and edits them by path; the draft's `config` is also laid by `setup_schema`'s paths (draft wire l.~118).
    No name is destructured because no surface is keyed by name.
  - **Shown if a person acts on it, 33**: `SpendBucket` 3 (`cache_write_tokens incurred_unpriced_tokens reasoning_tokens`),
    `SpendCount` 3 (`billed set_aside unreported`), `TokenAccount` 2 (`cache_read cache_write`), `ModelCapability` 3
    (`indistinct_efforts reasoning_efforts refused_efforts`), `Coverage` 2 (`excluded_faulted excluded_unscored`), `RunStanding` 4
    (`candidates_tested rounds_without_advance search_usd vs_previous_pick`), `OverlapReading` 3 (`stall triggered vs_previous_pick`),
    `AbilityReading` 8 (`theta se caveat calibration_model pinned_share round_span ruler_span unlinked`), `Estimate.se`,
    `RulerStanding.calibration_model`, `RulerOwn.since`, `RulerScope.scorer`, `RulerStamp.excluded`.
  - **Everything else, 76: deleted at the server** (re-derive the exact list with the gate's own count after step 2a; this one is grouped by file).
    Groups by file: `domain/paired_reading.py` (`CellSet.basis`, `ReadPair`/`UnreadPair` `cell_set instrument_id ranked_by`,
    `MemberAddress`, `PairMember.bought`, `Measurand.binary`, `EstimatorSpec.alpha`), `domain/round_audit.py` (`NodeBlock`,
    `NodeInput.messages`, `RepairAttempt`, `RoundAudit`), `domain/verification.py` (`BenchPass|VerifyPass|NoiseFloorPass`
    `measured_datasets sample_keys`, `NoiseBand.fresh_fitness`), `domain/pipeline_schema.py` (`NodeConfigParam.permitted_stated`,
    `NodeOutputSchema.json_schema`, `NodeSearchNarrowing` x3), `domain/records/passes.py::PassGradedRecord` 4, `domain/treatment.py`
    3, `domain/campaign.py` (`Arm.replicate`, `BenchSet.instrument_id`, `DeterminismClamp` 2, `CampaignRunsWith.budget_rounds`,
    `StoppingRule.lives`), `served_dashboard.py::ServedDashboard` 3 (`at_offset defaults_drift round_cells_ceiling`),
    `dashboard_rows.py` (`DashboardSample.cost_s`, `LiveCandidate.open_cells`), `domain/arm_reading.py` 2, `domain/cell_rows.py`
    (`Cell.prompt_fields_id`, `DatasetItem.delta_se pick_score`), `application/command_reading.py` 4 (read-only, below),
    `domain/job.py::ScoringPass.pass_kind` (read-only, below), `domain/spend_rollup.py` is `SpendBucket`, the show list (read-only),
    and ~10 singles (`ArchiveReport.purged`, `ArmSamples.caught`, `BenchStatus.held_by`, `CellTerm.direction`, `DefaultsPin.treatment`,
    `DraftCampaignWire.field_provenance`, `Election` 2, `JudgeStage.temperature`, `PairGuard.controlled`, `PassStop.warning`,
    `ProducerReading` 2, `Reelection.displaced`, `RoundAudit` 2, `SubjectReading` 2, `VerifySaturated.already_measured`,
    `StampedEnvelope.sequence`).
- **Links** (one decision each):
  1. **A stream frame's body is typed, and no record body rides it.** `ProjectionEnvelope.payload: dict[str, Any]`
     (`domain/projection_envelope.py` l.34, m) is outside the contract's shape, and the one consumer reads `cycle_id` and
     `activity` only (`useCycleEvents.ts` l.37-43, m: no `payload` read; no test, e2e or script reads a frame's body, m: 0 hits
     for `read_new|snapshot_frame|events:subscribe` under `tests/`, `webapp/e2e`). STILL PRESENT (m). **Decided:** the typed form
     is NOT a union over the record family: `StampedEnvelope` is the one frame model of a route (`frame=`), is already an
     openapi schema, and typing its body as every `CycleRecord` arm would put each arm's fields into the count unread. So:
     `domain/projection_envelope.py::ProjectionEnvelope` drops `payload` (`kind`, `cycle_id`, `sequence`, `activity`);
     `application/cycle_reads.py::StampedEnvelope` (l.245) adds `payload: ServedDashboard | None`, set on the leading
     `stream_snapshot` frame only (`cycle_event_frames` l.214 builds it from `served_dashboard(..)`, which it already calls), null
     on a record frame, whose body is the step window's (`GET /hierarchy/{cycle}/@`; `stable-api.md` l.113 already says "a live
     frame's `sequence` IS a step's `facts.offset`"). `infrastructure/projections/event_stream.py::snapshot_frame` takes the offset
     and no dashboard dict (infrastructure may not import `ServedDashboard`); `read_new` stops carrying `rec`. `stable-api.md`
     l.112-113 and §0001's frame line say it. The live-tail density rule (a gap is N to N+2) is untouched.
  2. **Each unread served field is shown or deleted; request fields leave the count first.** Four steps, in order, each landable:
     (a) **the count's two rules** (`_served_properties`, l.123, a def in a landing-owned file: **report the edit**, the chain
     builds the rest): a schema reachable only from `requestBody` refs is no served schema (a schema with no inbound `$ref`, a
     stream frame, stays served); and a property under a `Knob`-declared `CampaignConfig` field counts as read, derived from
     `KNOBS` (`campaign_config.py`), never a hand list. **Decided:** both are the count's own meaning (`p_served` = what the
     server serves and a surface does not read), not an exemption: a body a browser writes is no served field, and a knob shown
     through its `ConfigKnob` row is shown. Measured effect: 191 -> 109 (m, by the same regexes over the 58 + 24 above), i.e.
     **192 -> ~110** by the gate. (b) **show** the 33: each gets one named read in the surface that already holds its parent
     (spend detail beside `SpendBucket`'s reader, the effort picker for `ModelCapability`, the sample-coverage line for `Coverage`,
     the standing card for `RunStanding`/`OverlapReading`, the theta readout for `AbilityReading`), the unobserved
     (`unreported`, `set_aside`, `incurred_unpriced_tokens`) said as unknown, never zero. (c) **delete** the 76 from the served
     model. A field on a **served-only** model (`served_dashboard.py`, `dashboard_rows.py`, `hierarchy.py`, `arm_reading.py`,
     `cell_rows.py`, `pipeline_schema.py` rows, the evidence rows) is deleted with its writer; a field on a **recorded** model
     (`records/passes.py::PassGradedRecord`, `round_audit.py`, `treatment.py`, `verification.py`, `campaign.py`) is a reshape of
     run data: it wipes, counted first (`ls .promptpotter/projects/*/campaigns`) and named in the commit, no reader of two
     shapes; a recorded field the engine reads stays on the record and leaves the served view by a served model of its own
     (never `exclude=True` on the one model). `p_unread_fields` is 0 today, so each of the 76 has a Python reader: the chain
     greps it first (`git grep -n "\.<field>\b" -- promptpotter`), and a field read only to be echoed is deleted with that read.
     (d) the debt row's `w11-web3` leftover: `HardSamplesPreview.tsx` l.27 `walk.ids.length > 0` re-checks a walk that
     `served_dashboard.py::_walk` (l.391) serves as `None` when no arm walks and `ids` is never empty otherwise (m): delete the
     test. **Target**: `p_served` 192 -> ~110 (2a) -> ~77 (2b) -> **0** (2c); the chain reports the gate's measured number after
     each step and the landing sets BASELINE to it. A field the operator wants kept lands in 2b, never as a note.
  3. **DROPPED: the served rows carry what `useCandidatesModel.ts` joins.** The hook moved to `webapp/components/candidates/
     useCandidatesModel.ts` (222 lines; the source's `lib/hooks/` path is gone) and CANDUI landed `2e7c212c8` "the Candidates
     card renders served facts and derives none" (body: lens fork round, standing crown, bench curve, overlap basis, line retired
     all served). What it still joins (m, read whole): seven UI-state stores (selection, compare, mask, candidate view state,
     workspace, plot geometry, metrics) and four served reads (dashboard, lineage index, forest, criterion); its three index
     computations (`divergenceBoundary`, `inFlightIndices`, `rung`) are geometry over served fields (`lensFork.round`, `inFlight`,
     the overlap basis), a presentation of served facts, not a join the server can serve. `.facts.` is `146/45` all files, `81/34`
     in production source (m; the source's `141/46`): reading a served object's key is no adapter. `phaseWalks(` has 3 sites
     (m: its def, `SteerForkPanel.tsx` l.54, `useRunControl.ts` l.44), each a lookup of the served `RUN_PHASE_INFO.walks` row. The
     debt row "Adapters over a flat served shape" closes at the landing; only its `w11-web3` line survives, as 2(d).
  4. **`ReadKind.HEAD_TO_HEAD_PRICE` gets a reader.** STILL PRESENT (m): `git grep -n "head-to-head-price" -- webapp/lib
     webapp/components webapp/app` = 0 outside the generated types (2). The read (`read_params.py` l.803, `POST
     /head-to-head/price`, `HeadToHeadPrice`) has the CLI (`price-head-to-head`, `launch.py::price_said`), the REST route and
     MCP (generic read door), and no webapp surface: a head-to-head launched from a check-in shows no price before Start.
     **Decided:** a reader, not a deletion (five entry points share one capability; the price is the one pre-spend figure a
     head-to-head has). `HeadToHeadSection` (`ingest/HeadToHeadArms.tsx` l.186; draft `{id, arms}`, the launch budget in
     `startOptions` l.23) builds a `HeadToHeadPlan` from the draft (`head_to_head_id`, `dataset_name`, `arms`
     {key: `{optimizer, nodes}`}, `replicates: 1`, `budgets: {point: launch.budget}`) and shows the `HeadToHeadPrice`'s `usd`,
     `wall_clock_s` and each `ArmPrice.refused` before Start. The read goes through `lib/api/reads.ts` on the `forkPreviewRead`
     model (l.479: `jpost`, `client.ts` l.109, the body in the descriptor's id); no feed subject (the price stands on the archive
     and the catalogue, re-asked on a draft edit, not on a store stamp). It is a read, so it mints no `Idempotency-Key`.
     Every `HeadToHeadPrice` field is already read by name (the CLI's `_human`), so this link moves `p_served` by 0; its fact is
     the read's first webapp caller.
- **Red at base**: (1) `git grep -n "dict\[str, Any\]" -- promptpotter/domain/projection_envelope.py` 1 -> 0; `git grep -c
  "payload" -- promptpotter/infrastructure/projections/event_stream.py` > 0 -> the record frame has none; a test in
  `tests/test_world_edges.py` (served shapes, through the production door `cycle_event_frames` on a `world.minted()` cycle):
  the first frame's `payload` is a `ServedDashboard`, a later record frame's is `None` (red now: both are dicts). (2a) the
  gate's own number 192 -> ~110 (red: 192; this is the one count, no pytest of names, `tests/CLAUDE.md` charter 1). (2b) the gate's
  count 33 lower than after 2a; webapp `vitest` fact per surface in its `__tests__`: the unreported spend shows "unknown",
  never 0 (red: the field is unread). (2c) 76 fewer; each deleted field's grep over `promptpotter webapp/lib webapp/components`
  = 0 hits as a declaration. (2d) `git grep -n "walk.ids.length" -- webapp/components` 1 -> 0. (4) `git grep -c
  "head-to-head-price" -- webapp/lib webapp/components` (non-generated) 0 -> >=1; a vitest on the plan built from a
  `HeadToHeadDraft` (`HeadToHeadArms` test file) pins `replicates: 1` and the one budget point.
- **Owns** (re-run at `43d935d0b`, m): link 1: `domain/projection_envelope.py` 4, `infrastructure/projections/event_stream.py` 6,
  `application/cycle_reads.py` 4, `application/read_params.py` 5 (`CycleEventsParams` l.633-650 only), `scripts/build_specs.py` 3
  (l.16, 81; re-point only), `docs/developer/stable-api.md` 3 (l.112-117), `docs/specs/events-asyncapi.generated.json`
  (regenerated by `gate.py --only specs`, not edited), `webapp/lib/hooks/useCycleEvents.ts` 2 (type-only; edit only if
  `StampedEnvelope` moves). Link 2: the served models above (`served_dashboard.py`, `domain/dashboard_rows.py`,
  `domain/hierarchy.py`, `domain/{paired_reading,round_audit,verification,pipeline_schema,arm_reading,cell_rows,ruler,
  run_standing,origin_panel,treatment,campaign,judges,phases}.py`, `domain/records/{passes,run_wiring}.py`, `domain/round.py`,
  `application/{evidence/head_to_head,evidence/subjects,datasets/draft_build,maintenance/archive_maintenance}.py`) and each
  one's writers (the grep in step (c)); the readers: `webapp/components/{shell,candidates,compare,pipeline,chat}/` surfaces
  holding each parent. Link 4: `webapp/components/ingest/HeadToHeadArms.tsx`, `lib/api/reads.ts`, `lib/api/index.ts` (a
  re-export row), a new hook beside `useRead`; `read_params.py` l.803-818 and `head_to_head_price.py` unedited.
  Tests: `tests/test_world_edges.py` (link 1, under a heading of its own), `webapp/**/__tests__` (shows, price).
- **Read-only fields on the head's list**: `domain/spend_rollup.py::SpendBucket`, `application/command_reading.py`
  (`ArmsHold` 2, `CommandReading.holds|token_id`), `domain/job.py::ScoringPass.pass_kind`, `domain/records/money.py`,
  `infrastructure/llm/{spend_book,telemetry}.py`: the chain SHOWS `SpendBucket`'s three fields (a webapp reader, no Python edit)
  and **reports** the deletes there (`CommandReading` 2, `ArmsHold` 2, `ScoringPass.pass_kind`: 5 fields; their grep and line),
  leaving 5 counted until the line that owns those files lands. `scripts/complexity_ledger.py` (`_served_properties` for 2a,
  BASELINE after each step), `webapp/lib/api/types.generated.ts`, `webapp/lib/served-values.generated.ts`,
  `docs/specs/code-debt-cleanup.md`: the landing's; the chain names each. `tests/{test_security,test_spend}.py`: add-only; report
  any line a deleted field breaks (`test_spend.py` reads spend rows).
- **Debt rows** (`code-debt-cleanup.md`, the landing's, by their lead words): "Served fields the browser never reads" (l.821; its
  157-of-926 is now 191 occurrences / 130 names of 940) closes at 2c; "Adapters over a flat served shape" (l.815) closes at link 3
  with 2(d) as its remnant; the root-E row's "Served fields the browser never reads" clause closes with them.
- **Wipes**: none from links 1, 2(a), 2(b), 3, 4 (served shapes only). 2(c) wipes run data only for a recorded field; each such
  field is named with the campaign count and the commit says so. **Deps**: CANDUI, NODEUI, PAGEUI landed (their readers are in
  the 191 already). **[est]** link 1 `+20 / -30`; 2(a) `+25 / -5` (landing's file); 2(b) webapp `+130 / -0`, package `+0 / -0`;
  2(c) package `+0 / -260` (76 fields at ~3 lines, plus their writers), webapp `+0 / -40` (fixtures, types), 2(d) `-1`;
  link 4 webapp `+75 / -0`. Total package ~`-250`, webapp ~`+165`: the source's webapp `-100` does not hold, since showing adds
  readers and only the deletes subtract; justify each shown field's reader line by line.
