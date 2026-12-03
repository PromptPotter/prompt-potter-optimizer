# x16-conn: wave 3 of the remaining roadmap

BASE: `origin/release/next` at its tip when you start (`b2e042f76` or later). It carries waves 1 and 2 (READS, RECS,
OPT, REFUSE, TERM, WORLD, GATE, KEY, KERN, PAGEUI, CANDUI, ADMIT, FEED, DECIDED, NODEUI) and LEDGER. Read
`git log --oneline -8 origin/release/next` first: each landing's body names what it changed, and a def this brief
names may have moved.
SPEC: § CONN below and `common.md`; where they differ, this brief wins. § CONN was re-read at `43d935d0b`: a count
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

  A "Decided (exception…)" line in § CONN outranks the read-only and test rules above for exactly the lines it names.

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

Push `arc/x16-conn` and the report as `out/x16-conn-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § CONN. A connector declares its observation shape, and a draft holds a validated connector
- **Fact**: a connector's declarations reach every reader through the one door that takes them: the shape of its
  observations (0/1 or graded) rides the draw, so every reader of a campaign compiles one `Scorer.two_valued`; a draft
  names its connector once, validated; a dropped origin finding and a model id no list holds are served with their
  reason. (Re-read at `43d935d0b` (m); ADMIT has landed at `f8d0571a2`, its body read.)
- **Owner**: `connectors/protocol.py::Connector` (the declaration), `application/pipeline_resolve.py::graded_scorer`
  (the one compile of a scorer, 3 callers (m)).
- **Premises the tip falsified** (m):
  - The debt row says the scorer "compiles from `CampaignConfig` alone, which names no connector". `Resolution.connector`
    exists (`pipeline_resolve.py` l.507) and `graded_scorer`'s `compile_scorer` already takes `two_valued_terms`
    (`compiler.py` l.330, fed today only by judges, `registry.py::two_valued_terms`). What is missing is the connector's
    word and the readers that hold no `Resolution`.
  - The source records the declaration "on `Bank`". A `Bank` is rows by content: `tenant_dataset_store.py::put_bank` files
    `{"items": rows}` under `dataset_hash` and refuses only other rows, so two connectors over the same rows share one
    bank file and a declaration filed there is the first writer's. **Decided:** it rides `PartitionRecord` (the draw) and
    nothing on `Bank`; the **Wipes** line follows.
  - ADMIT link 3's draft-edit half: `unlisted_refusal` (`preflight.py` l.350) is called only by `mint.py` l.152;
    `draft_build.py::_launch` (l.328) serves `route_refusal` alone, so a draft names an unlisted id only at Start.
- **Holders** (`two_valued_observations|verifier_graded`, over `promptpotter/`, 54 hits in 19 files (m)):
  `pipeline_resolve.py` 7, `domain/scoring.py` 7, `compiler.py` 5, `row_diagnostics.py` 4, `measurement_log.py` 4,
  `partition.py` 4, `bank.py` 3, `panels.py` 3, `fitness_fold.py` 2, `dashboard_fold.py` 2, one each in `startability.py`,
  `mint.py`, `wiring.py`, `preflight.py` (l.112, a money check: read-only), `evaluators.py`, `render/sample.py`,
  `dataset_start.py`, `results_health.py`, `connectors/CLAUDE.md`. `two_valued_observations` itself: 0 hits in code (m),
  2 in the debt row. Other counts (m): `Endpoint("` 2 in `connectors/` (`n8n.py` l.146, `termnorm.py` l.156), 1 more in
  `tests/factories.py` l.432; `connector: str` in `domain/checkin_draft.py` 1 (l.21); `route_refusal` 0 in
  `draft_patch.py`; `raised_commands|_degraded_cause` 4 in `origin_resolve.py`, 2 in `tests/test_identity.py`.
- **Order**: 3, 5, 2, 1, 4 (each lands alone; 4 last, because it turns `tests/factories.py` red until its line moves).

- **Link 1, a connector's observation shape is recorded at the draw** (N2). STILL PRESENT (m). Change:
  `Connector.two_valued_observations: Callable[[BaseModel | None], frozenset[str]]`, default a module-level empty answer,
  asked with the experiment the connector already reads (`wiring.py` l.219 `panel.experiment`; `experiment_outside_run`
  for a draft). `ServedPipeline` (`pipeline_resolve.py` l.266, built in one place, `served_pipeline` l.297) gains
  `two_valued_observations: frozenset[str]` set where the experiment is in hand, so its three outside-run callers
  (`draft_pipeline`, `head_to_head_price.py` l.152, `pipeline_responses.py` l.691) hold it with no new argument.
  `Resolution` gains the field beside `verifier_graded`, set by `bind_resolution` (l.354, from the client's workload
  experiment), `merge_outside_run` (l.732, from `served`) and `resolved` (l.656, from the record). `PartitionRecord` files
  it beside `verifier_graded` (`of(...)` takes it: `mint.py` l.289). `graded_scorer(grading, *, verifier_graded,
  two_valued_observations)`, no default (a default empty set reads as "graded" for what nobody observed), unions it into
  `two_valued_terms(grading.judges)`; its 3 callers pass it: `Resolution.scorer` (l.525) its field;
  `measurement_log.py::_leaderboard_page` with no cycle (l.419) the definition's, live (`read.owner.two_valued_observations(
  experiment_outside_run(stores, read))`: no draw exists there); and `open_cell` (l.197) names `frozenset()` with a
  one-line comment that it reads `Scorer.grade` alone, which reads no scale (m, `domain/scoring.py` `Scorer.grade`).
  The derived sheet at `measurement_log.py` l.519 keys `("graded_population", ..., scorer.id)`: add `scorer.two_valued`
  to that key, so a moved declaration never serves a cached sheet. **Decided:** harbor declares `{REWARD_KEY}` only when
  its panel says its reward is 0/1 (`HarborPanel.binary_reward: bool = False`, an operator's declaration; the reward is
  `float(reward)` of an arbitrary key, so nothing else knows), else the empty set: unobserved is not two-valued. The
  panel field is outside `_identity_config`'s fingerprint (`agent`, `reward_key`, m), so no cell re-keys. No shipped
  dataset names `connector: harbor` (m: 0 hits under `promptpotter/assets`), so no shipped definition changes.
  **Edits reported, not made**: `connectors/harbor.py` (read-only list): the `HarborPanel` field after l.194 and
  `two_valued_observations=` on `CONNECTOR` (l.1600): the chain proves the door on `fake_connector` and reports both lines.
  `tests/test_identity.py` l.2025 and l.4155 (`ServedPipeline(` gains a required field) and l.4844 (`PartitionRecord.of(`
  gains one): report each with the argument it takes. `connectors/CLAUDE.md` gets one line naming the declaration beside
  `measured_unit`. Red at base: (1) `git grep -c two_valued_observations -- promptpotter` = 0 → each holder above;
  (2) a Rules fact in `tests/test_scoring.py` under its own heading: `graded_scorer` over
  `"max(0.0, min(1.0, env_reward))"` with `two_valued_observations={"env_reward"}` has `"fitness"` in `Scorer.two_valued`,
  with `frozenset()` it has not (red: the keyword does not exist); (3) an Edge fact on the `world` fixture
  (`world.opened(connector=fake_connector(two_valued_observations=...))`): the minted draw's
  `drawn_partition(...).two_valued_observations` equals the declaration and `resolved(stores, at).scorer.two_valued`
  equals the opening's, so a campaign sheet and `_leaderboard_page`'s merge refuse nothing.
  `scripts/offline_run.py` legs: no shipped connector in a leg declares one, so every leg's `Scorer.two_valued` is
  UNMOVED; the record's digest moves.
- **Link 2, a draft names its connector once, validated** (w11-config). STILL PRESENT (m). `UploadBasis.connector: str`
  (`checkin_draft.py` l.21) is validated in `draft_patch.py::plan_draft_patch` (l.77-83: registry plus `serves_uploads`)
  and looked up again, unvalidated for uploads, by `pipeline_resolve.py::basis_source` (l.337, `CONNECTORS.get(name)`), so a
  `draft.json` basis naming any registered connector resolves. The ladder keeps `domain/` below `connectors/`, so the model
  cannot hold the `Connector`. **Decided:** `connectors/__init__.py::uploading(name) -> Connector` beside
  `upload_connector()` is the one door: it raises the refusal `plan_draft_patch` words today (the sorted names that serve
  uploads); `plan_draft_patch` calls it in place of its inline check, `basis_source` calls it in place of `CONNECTORS.get`,
  and `ingest.py` l.84 keeps `upload_connector().name`. `UploadBasis.connector` is typed `ConnectorName`
  (`domain/connector.py`, `NewType("ConnectorName", str)`), so a bare string no longer type-checks into a basis; the JSON
  is a string as before. Owner of the type: `domain/connector.py`. Red at base: (1) `git grep -n "connector: str" --
  promptpotter/domain/checkin_draft.py` = 1 → 0; (2) a fact in `tests/test_identity.py` under its own heading:
  `basis_source(stores, UploadBasis(connector="n8n", kept="x"), {})` (n8n serves no uploads, m) raises the refusal;
  today it returns a `DraftSource`.
- **Link 3, a dropped origin finding is served with its reason** (w11-config2). STILL PRESENT (m).
  `origin_resolve.py::raised_commands` (l.~237) `continue`s three ways with no word: an unknown row (`checklist_field`
  None), empty evidence, and a value `_coerce` returns `None` for (blank, or a header the draft lacks); only a patch
  `EditDraftPatch` refuses reaches `refused` (served in `degraded_cause`, l.141). **Decided:** each of those three names
  its reason in the same list (`"{field}: no such field"`, `"{field}: no evidence"`, `"{field} = {value!r}: not one of
  the uploaded headers"` / blank), so the return stays the two-tuple `tests/test_identity.py` l.2383 unpacks. The fourth
  `continue` (a CONFIRMED field a non-high finding would overwrite) is the operator's own act and is not a degradation:
  it stays silent. `_degraded_cause` words the list as it does (`the draft refused ...`). While there: the comment at
  `_apply_findings` (l.~291) says a model edit passes "the patch's pricing and free-tier refusals
  (`draft_patch.py::plan_draft_patch`)", which `plan_draft_patch` does not make (m: `route_refusal` 0 hits in it); it
  names `draft_build.py::draft_wire`'s `launch_refusal` (link 5). Red at base: a Rules fact in `tests/test_identity.py`
  under its own heading over `raised_commands`: a finding at an unknown field, one with blank evidence and one naming a
  header the draft lacks yield `refused` of 3 entries; today 0.
- **Link 5, a draft serves a model id no list holds** (ADMIT link 3's draft-edit half; N6). STILL PRESENT (m).
  **Decided:** `preflight.py::route_refusal` folds `unlisted_refusal` in front of the unpriced check (one door for "what a
  run's routes refuse", which its docstring already says the mint and the draft share), `mint.py` l.152 calls
  `route_refusal` alone, and `unlisted_refusal` becomes private to it. `unpriced_*` and the money checks are not touched.
  The edit still stores and the wire serves the refusal (`launch_refusal`, as `model_unpriced` is served today): no second
  mechanism. With no model list fetched on the host (`capabilities.py::_cached()` None) nothing is refused, as at the
  mint. Red at base: a fact in `tests/test_spend.py` under its own heading beside the mint's (l.6483): a draft whose
  node names `minimax/minimax-m3.1-flsh` with a list fetched serves `launch_refusal.code == "model_unlisted"` (via
  `draft_wire`); today `launch_refusal` is None. `git grep -n "unlisted_refusal" -- promptpotter` 3 → 2 (def, its one
  caller inside `route_refusal`).
- **Link 4, an endpoint's setting is its env block's** (w11-connectors3). STILL PRESENT (m). **Decided:**
  `Endpoint(block: EnvBlock)` holds the block; `read()` is `block.ENDPOINTS` (read through the instance, so the tests and
  `offline_world.py` l.1235-1245 that set `env_block.ENDPOINTS` still land), and `setting` is a property:
  `block.model_config["env_prefix"] + "ENDPOINTS"` (pydantic-settings reads exactly that key, `case_sensitive=True`).
  `termnorm.py` l.156 and `n8n.py` l.146 become `Endpoint(env_block)`; `config/settings.py` is not edited. Edit reported,
  not made: `tests/factories.py` l.432 (`fake_connector`) builds `Endpoint("FAKE_ENDPOINTS", lambda: ...)` and must take a
  stand-in block, a `FakeEnv(EnvBlock, env_prefix="FAKE_")` with `ENDPOINTS` set to the world's URL: until the landing makes
  that edit every fact through `fake_connector` is red, so this link's done-when names that one cause. Red at base:
  `git grep -c 'Endpoint("' -- promptpotter/connectors` = 2 → 0; a fact in `tests/test_connectors.py`: a connector over a
  block with prefix `X_` and no endpoints refuses naming `X_ENDPOINTS` (red: the constructor takes the name as a string).
- **Owns** (m): `connectors/{protocol,termnorm,n8n,__init__}.py`, `connectors/CLAUDE.md`, `domain/connector.py`,
  `domain/checkin_draft.py`, `domain/records/partition.py`, `application/pipeline_resolve.py`,
  `application/initialization/{mint,wiring}.py` (mint: shared, CONN only l.152 and the `PartitionRecord.of` call at
  l.289), `application/views/measurement_log.py`, `application/datasets/{draft_patch,origin_resolve}.py`,
  `application/preflight.py` (`route_refusal`, `unlisted_refusal`; the money checks stay read-only),
  `application/maintenance/landing_key.json` (the record's shape moves it, as `f8d0571a2` moved it), tests under their own
  headings in `tests/test_scoring.py`, `tests/test_identity.py`, `tests/test_spend.py` (add-only; shared) and
  `tests/test_connectors.py`. Not edited though the source lists them: `compiler.py`, `bank.py`, `domain/scoring.py`,
  `datasets/origin_resolve.py`'s `degraded_cause` field (`checkin_draft.py` l.88 is unchanged), `config/settings.py`.
  **Decided (exception to the head's read-only and test rules, these lines only):** `connectors/harbor.py`'s
  `HarborPanel.binary_reward` field and `two_valued_observations=` on its `CONNECTOR` (nothing else in that file),
  `tests/factories.py` l.432 (`fake_connector`'s endpoint block) and `tests/test_identity.py` l.2025, l.4155, l.4844 (the
  new required argument) ARE yours to edit, so every link's tree is green; the "edits reported, not made" lines above
  are superseded by this. `infrastructure/backend.py` l.189 and `application/health.py` read
  `Connector.unconfigured`, whose signature is unchanged.
- **Debt rows**: closes `code-debt-cleanup.md` l.266-277 (a connector's two-valued term; re-test: the clamp under a
  declared connector reads two-valued in `Scorer.two_valued`), l.475-480 (an upload's connector; re-test: `connector: str`
  in `checkin_draft.py` 1 → 0), l.481-486 (a dropped origin finding; re-test: a finding naming an absent header reads in
  `degraded_cause`), l.584-587 (`Endpoint.setting`; re-test: `Endpoint("` in `connectors/` 2 → 0). Files: the harbor
  declaration (the `binary_reward` panel field, the two reported lines) until the landing makes them; the `_apply_findings`
  comment fix rides link 3.
- **Deletes** `+80 / -45` [est]: the inline connector check in `plan_draft_patch`, the two endpoint name strings, the
  `lambda`s, the second `unlisted_refusal` call. Link by link: 1 `+35 / -8`, 2 `+15 / -12`, 3 `+14 / -6`, 5 `+6 / -4`,
  4 `+10 / -8`.
- **Wipes**: `PartitionRecord`'s shape moves (a required field): every campaign ledger holding a draw is unloadable
  (count first: `ls .promptpotter/projects/*/campaigns`), with wave 2's one landing key, named in the commit. `Bank` and
  `draft.json` do not move (the source's wipe of both is dropped: nothing is filed on a bank, and the draft's JSON is the
  same string). **Re-key**: none (`_identity_config` does not read the new panel field). **Deps**: ADMIT (landed
  `f8d0571a2`, link 5 builds on its `unlisted_refusal`).
