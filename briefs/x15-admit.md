# x15-admit: wave 2 of the remaining roadmap

BASE: `origin/release/next` at its tip when you start (`0eb93b7e2` or later). It carries wave 1 (READS, RECS, OPT,
REFUSE, TERM, WORLD, GATE), x13-fold, x13-author, KEY, KERN and PAGEUI. Read `git log --oneline -12
origin/release/next` first: each landing's body names what it changed, and a def this brief names may have moved.
SPEC: § ADMIT below and `common.md`; where they differ, this brief wins. § ADMIT was re-read at `0eb93b7e2`: a count or
def marked (m) was measured there; anything else is [U] until your first link re-reads it. A **Decided:** line is a
decision already made: build it, never reopen it.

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
- **Four other chains build beside you** (ADMIT, DECIDED, CANDUI, FEED and NODEUI, minus you). They share only
  these files, and each touches only its own defs there:

| File | Who edits what |
|---|---|
| `optimizers/capo/members.py` | ADMIT `BlocksKnobs`, `ShotCrossover` · DECIDED the elected reading (`elects_on`) |
| `application/optimizer_contract.py` | DECIDED `RankingSelector.select`, `Ranking` · ADMIT one check at the `draws` validation |
| capo, gepa and levi manifests | ADMIT the `reasoning_effort: none` pins · DECIDED nothing |
| `webapp/components/node-surface/SnippetLibrary.tsx` | NODEUI alone (CANDUI leaves `FACET_LABEL`) |
| `application/hierarchy_listing.py` | CANDUI `candidate_lines`, the spawn rows · DECIDED `_bench_row` · FEED `store_version`, `entries_version` |
| `domain/cycle_state.py` | FEED `_fact` / `last_at` · DECIDED the `BenchReading` holder (l.~1080) |
| `domain/dashboard_rows.py` | CANDUI `LineArm`, `SampleCoverage`, `SampleRounds` · DECIDED the `BenchReading` join |
| `webapp/components/compare/channel-parts.tsx` | DECIDED the bench reading · CANDUI nothing |
| `webapp/lib/api/types.ts`, `scripts/build_ts_types.py` | NODEUI `Variant` / `L1Variant` · others none |
| `application/cycle_reads.py`, `application/read_params.py` | FEED its stamp rows, `feed_versions`, `_store_stats` · NODEUI none |
| `tests/test_world_edges.py`, `tests/test_scoring.py`, `tests/test_archive.py` | each chain appends facts under a heading of its own |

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

Push `arc/x15-admit` and the report as `out/x15-admit-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § ADMIT. Admission asks every static fact that dooms a launch
- **Fact**: before a cycle is minted, whether its first optimizer call, its round's walk and its members' writes can
  be accepted at all. Each is knowable from the manifest, the catalogue and the split. (Re-read at `0eb93b7e2`, m.)
- **Owner**: `application/initialization/mint.py::refuse_unrunnable` (m, l.131: "every refusal a run owes on its
  connector, before anything is paid or written"). It already calls the right checks (l.148 `refuse_below_reasoning_floor`
  over the pipeline's nodes AND `selected.declared_node_configs()`, l.149 `route_refusal`); three facts never reach it.
- **Holders** (`refuse_unrunnable|refuse_below_reasoning_floor|refuses_efforts|MAX_PASS_ROWS`, 29 hits in 12 files (m),
  unchanged; +1 in `tests/test_spend.py`): `mint.py` 4, `preflight.py` 3, `scoring_scope.py` 3, `held_out.py` 3,
  `turns.py` 3, `campaign_config.py` 3, `potter/knobs.py` 2, `command_payloads.py` 2, `capabilities.py` 2,
  `model_catalogue.yaml` 2, `model_catalogue.py` 1, `domain/scoring.py` 1. (`optimizer_models|free_tier`, over
  `promptpotter/`): `free_tier.py` 19, `pipeline_resolve.py` 9, `head_to_head.py` 7, `pipeline_responses.py` 5,
  `preflight.py` 4 (m, unchanged). (`shots_without_demo_pool|_demo_keys`, -i): `bench/node_context.py` 3,
  `bench/children.py` 1, `config_map.py` 1, `domain/failures.py` 1 (m, unchanged).
- **Link 1, a model's refused rungs are one table** (R13). STILL PRESENT (m). `preflight.py::refuse_below_reasoning_floor`
  (l.245) refuses an effort in `profile.refuses_efforts`, skipping a node whose `cfg.model` is empty. The catalogue files
  `refuses_efforts: [none]` on two rows only (`model_catalogue.yaml` l.17, l.23: gpt-oss-20b/120b); the default call
  target's row (`minimax/minimax-m3.1-flash`, l.10-11) files none, `free_tier.yaml` l.19 separately holds `[low]` for it,
  and `z-ai/glm-5.3-flash` (free_tier l.25, comment "Refuses `none`") has no catalogue row at all (m: 0 hits). Capo, gepa
  and levi pin `none` at 7 manifest sites (m: capo 3, gepa 1, levi 3; `capo-pobb` extends capo, pins none). Change: the
  measured refusal is filed on the catalogue row; `free_tier.yaml::optimizer_models` reads its rungs from the catalogue
  (the second list, 6 rows + 2 "Refuses `none`" comments, deletes); the 7 pins delete. **[U] resolved (m)**: the check DOES
  see the call target's model: `PipelineManifest.calling` (`domain/pipeline_manifest.py` l.83) lays `CallTarget`
  {provider, model} under every llm node's own config, and `_select` (`optimizer_manifest.py` l.896) builds
  `node_configs` from that. The remaining read is the floor: `model_floor` lays only `schema.running` pipeline nodes
  (`pipeline_resolve.py::_floors` l.~181), and `calling` lays no effort, so a deleted pin leaves the field omitted
  (provider's own rung). **Decided:** `_select` lays each optimizer llm node's floor by the same
  `PipelineSchema.effort_floor` rule pipeline nodes get (one rule, no pin); potter's own `low` pins stay (its declared
  setting, `potter/CLAUDE.md` l.9). A model whose catalogue row files no refusal set (the default target included: no
  probe has filed it) has an unknown floor, so the field is omitted and the provider's own rung runs, never a guessed
  `none`; name each request that moves in equals-main. Red at base: (1) `git grep -c
  "reasoning_effort: none" -- promptpotter/assets/optimizers/{capo,gepa,levi}/pipeline.yaml` = 7 (→ 0); (2) a test that
  a call target with a row filing `refuses_efforts` plus a manifest pin of it is refused `reasoning_effort_refused` at
  `refuse_unrunnable` passes today only for gpt-oss: write it on `glm-5.3-flash` (red: no row, so nothing refuses) and on
  `free_tier.yaml` (red: `git grep -c "Refuses" -- free_tier.yaml` = 2 → 0, rungs read off the catalogue).
- **Link 2, a walk's ask is bounded where it is declared** (R14). STILL PRESENT (m). The cap `MAX_PASS_ROWS = 150`
  (`domain/scoring.py` l.725) is a `le=` bound on four knob fields (m: `campaign_config.py` l.280, l.294,
  `potter/knobs.py` l.41, `command_payloads.py` l.466) and a raise in `scoring/turns.py::run_walks` (l.165,
  `pass_too_large`, one caller: `search_point_scorer.py` l.76); `capo/members.py::BlocksKnobs` (l.166, `block_size` ×
  `max_blocks`) carries none. Change: `refuse_unrunnable` asks the selection its largest walk
  (`optimizer_manifest.py::round_cells_asked` l.357, the sampler's ask for the search split; `Blocks.drawn` already takes
  `min(max_blocks, search // block_size)`) against the cap, keeping the code `pass_too_large` (no test, doc or webapp
  file names it: `shared/errors.py` l.150 lists it); the walk's raise becomes an assert, after grepping every
  `Walk.budget` source (`held_out.py` l.82 clamps; origin by the knob; arm diagnostics `scoring_scope.py`). Red at base:
  capo at its preset 30 × 10 on a 300-row search split asks 300 > 150, and `refuse_unrunnable` returns today (test: it
  raises `pass_too_large` after; the walk's raise is the first refusal today, after the origin is paid).
  `turns.py` is in the read-only list only for `_ScoringPhase.affordable`; `run_walks` is Owned.
- **Link 3, a model id is checked where it is laid** (N6). STILL PRESENT, NARROWER (m). `capabilities.py` l.129-138
  answers an id in neither the catalogue nor the snapshot as `source="unknown"`, every rung offered; no nearest-id helper
  exists in the repo (m: 0 hits). But `preflight.py::unpriced_routes`/`unpriced_refusal` (l.301-325, a money check:
  read-only) already refuses a bare id under a dollar ceiling (`model_unpriced`, it asks the optimizer's llm nodes too).
  Change: `refuse_unrunnable` refuses an id with no row and no snapshot record, naming the nearest listed id, through a
  new def beside `route_refusal` (never an edit of `unpriced_*`) the draft edit can call later. With no snapshot on the
  host (`_cached()` None) the id is unobserved, not wrong: refuse nothing. The draft edit's own refusal is NOT this
  chain's. Red at base: a launch on a bare id with `budget: {usd: unbounded, tokens: N}` (the one door `model_unpriced`
  leaves open) is minted today; refused after.
- **Link 4, last and landable alone: a member that writes shots holds a pool it may write from** (R19). Not an
  admission at root but a grant rule, and it moves capo's decisions: build it after links 1-3 are green and
  committed, so they land if it stalls. STILL PRESENT (m). `capo/members.py::ShotCrossover` (l.352-377)
  writes `SHOTS_KEY` by crossing its mates' shots and declares no `draws` (`FewShot` l.139 does); `node_context.py::_demo_keys`
  l.659 answers `None` for a member that draws no `DemoPool`; `children.py::carried_writes` l.90-96 then refuses
  every non-empty shot `SHOTS_WITHOUT_DEMO_POOL`. `config_map.py::_draw_couplings` l.222 words a coupling of that name
  only as an "inert" note for a member that draws. Change: a recombined shot is admitted by what its parents hold (the
  member's `sees`), never by a pool draw; a member that writes a locus kind it can be granted nothing for is refused at
  manifest load, in the `draws` validation at `optimizer_contract.py` l.~1056. Red at base: a capo round keeps a crossed
  child (test: a round of `shot_crossover` on parents holding shots yields `validation_failures` with
  `shots_without_demo_pool` today, none after).
- **Regressions against h2h-1007 and h2h-7** (`docs/research/benchmarks.md` l.91, l.93, filed `beeb7d950` 2026-10-24,
  `ff6c3ff45` 2026-10-30): none is proven. R19: the `demo is None` guard in its present spelling is `626ae1236`
  (2026-10-22, core reshape; `1f7b1b8c7` 2026-11-13 moved it), the failure name `f5f7b5ec2` (10-03), `ShotCrossover`
  `36dc9a7f3` (10-11): all before h2h-7, so the guard plausibly bit it; whether `_demo_keys` already answered `None` for
  it then is open (`git show 626ae1236:` the def decides; no link waits on it). R14: the cap is `3bab2b184` (2026-10-24, filed the same day as
  h2h-1007; `18047b6e7` only moved the raise) and capo's 30 × 10 is `4ba1e9177` (09-28); whether h2h-1007's 1,000 rows
  ran under the cap is open (the run's date is not in the repo; no link waits on it). R13 is **not** `28956e323`: capo
  pinned `none` before it (m, parent's manifest l.59/77/119), so its cause is the provider's or still unknown.
- **Owns** (m): `application/initialization/mint.py` (shared with KERN: ADMIT only `refuse_unrunnable`),
  `application/preflight.py` (only new defs and `refuse_below_reasoning_floor`; `check_cap_funds_round`,
  `refuse_arm_below_round` and `unpriced_*` are money checks, read-only), `assets/model_catalogue.yaml`,
  `infrastructure/llm/{model_catalogue,capabilities}.py`, `assets/free_tier.yaml`, `domain/free_tier_file.py`,
  `application/free_tier.py` (l.181), `assets/optimizers/{capo,gepa,levi}/pipeline.yaml`,
  `application/optimizer_manifest.py` (`_select`), `application/scoring/turns.py::run_walks`,
  `application/optimizers/capo/members.py` (shared with DECIDED), `bench/{node_context,children}.py`,
  `application/config_map.py`, `optimizer_contract.py` (DECIDED owns it, not in the head's table: report or sequence the
  one `draws` check), tests under an own heading in `tests/test_spend.py` (add-only; shared) or `test_scoring.py`
  (DECIDED owns it). `tests/test_spend.py` l.2950-2960 spells a `refuses_efforts` host row and l.4505-4710 reads the
  free tier: if a shipped row or the tier's shape change breaks one, report the line, never edit it.
  `capo|gepa|levi/resolved_schemas.json` hold no `reasoning_effort` (m), so the pin deletes touch none; the gate's
  `optimizer-schemas` regenerates any knob-text change.
- **Deletes** `+45 / -30` [est]: 7 manifest pins, the second rung list, the walk's raise. **Wipes**: none. **Re-key**:
  capo, gepa, levi (their manifests move).

