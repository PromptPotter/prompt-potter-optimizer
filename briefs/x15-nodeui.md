# x15-nodeui: wave 2 of the remaining roadmap

BASE: `origin/release/next` at its tip when you start (`0eb93b7e2` or later). It carries wave 1 (READS, RECS, OPT,
REFUSE, TERM, WORLD, GATE), x13-fold, x13-author, KEY, KERN and PAGEUI. Read `git log --oneline -12
origin/release/next` first: each landing's body names what it changed, and a def this brief names may have moved.
SPEC: § NODEUI below and `common.md`; where they differ, this brief wins. § NODEUI was re-read at `0eb93b7e2`: a count or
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

Push `arc/x15-nodeui` and the report as `out/x15-nodeui-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § NODEUI. The node surface renders what `/pipeline?at=` and the audit read serve
- **Owners** (m, `0eb93b7e2`; no landing moved them): `/pipeline?at=` is `pipeline_responses.py::resolve_pipeline_at` →
  `_response` (the draft read shares it) → `node_rows` → `pipeline_schema.py::NodeConfigParam`; no link adds a route param, so
  `read_params.py` needs no edit. The audit read is `cycle_reads.py::round_audit` (no edit) → `read_model.py::round_audits` →
  `domain/round_audit.py::RoundAudit`/`NodeBlock` (folded from the ledger per read: a new field wipes nothing;
  `build_node_block` is the one constructor). `ARM_END_INFO` is `domain/arms.py:49`. Build from link 1; no recon link.
- **Owns** (the grep over `webapp`, unchanged at tip (m)): `NodeConfigEditor.tsx` 8, `SchemaTreeEditor.tsx` 7,
  `PromptFieldsEditor.tsx` 3, `SnippetLibrary.tsx` 3, `prompt-segments.ts` 3, `NodeDetail.tsx` 2, `L1Variants.tsx`,
  `PromptSegments.tsx` 1; `MeasurementRun.tsx` ("rejected" 7). Holders the grep misses (m): `NodeSurface.tsx` (`STARTER` l.240,
  "descriptions tunable" l.260), `lib/derivations/node-config.ts`, `styles/domains/dashboard.css:64` (`.rsv-rejected`). Server:
  `pipeline_schema.py`, `pipeline_responses.py`, `round_audit.py`, `domain/draft_edit.py::NodeOutputEdit`,
  `datasets/draft_patch.py::_authored_contract`, `commands/draft_editing.py`, `command_payloads.py`, `library.py::bank_snippet`,
  `scripts/build_ts_types.py`. **Read-only:** the steer fork also writes prompts (`SteerForkPanel.tsx:146`) through
  `launching.py::fork_cycle`; link 4 builds the draft path and reports the fork edit with its line. **Tests:**
  `test_identity.py` builds `NodeConfigParam(key, kind, pickable)` (l.2538-2569): new fields default. Server facts go in
  `tests/test_world_edges.py`, under your own heading; client facts in `NodeConfigEditor.test.tsx`, `L1Variants.test.tsx`,
  `node-config.test.ts`.
- **Links** (all present at tip (m); none DROPPED): (1) the read serves each value's inert / user-added flag, `nodeLocked` and
  the tunables count; the client diff goes. Today `axisMenu` (l.255), `lockable`/`nodeLocked` (l.106-111) and `NodeSurface:260`
  derive them from `ModelCapability`; `_response` already holds `resolve_schema_menu(res.chain)`: compute there.
  (2) the served param names its editable types and the server closes the schema (`wire_closed`); `objectOf`'s forced `required`
  goes. Today `TYPES` (l.12) is client-side, `NodeOutputEdit.output_schema` is only size-bounded, and `wire_closed` has no caller
  here and raises on an open map (rides the edit's refusal). **Decided:** `NodeOutputSchema` names the editable types once;
  `NodeOutputEdit` validates against it and the served param reads it (one owner, ingress and display alike).
  (3) the audit read serves the asked model, the token total and "not reported". Today `NodeDetail:381,389`; `TokenAccount.total`
  (`spend.py:50`) is never served; null `usage` hides the chip. Serve them as `NodeBlock` fields, a null usage a null total.
  (4) the prompt-edit command banks its superseding snippet versions; the client loop of `bank-snippet` goes. Two commands carry
  prompt edits: `edit-draft-campaign` and `fork-cycle` (read-only: report the fork's edit with its line). **Decided:** the
  edit's payload carries `supersedes` (only the client holds `was`); the server validates it and banks the version.
  (5) `Variant` is a generated type; `MeasurementRun.tsx` prints `ARM_END_INFO.invalid`. `Variant` is local (`L1Variants:16`, cast
  l.62; OPT added `evidence_grounding.row`, matching `VariantEvidenceGrounding`). It cannot generate: `NodeOutput.response` is `Any`
  and `behavior_checks.py:100` is a second untyped holder. **Decided:** `NodeOutput.response` stays `Any` (a node's output
  is per-schema); the served read parses each banked variant into `L1Variant` at the server (renames resolved there, via
  `_renamed_variant`) and `L1Variant` joins `build_ts_types.py::_served_roots`, so `Variant` is generated. The served
  label is "invalid", not "rejected".
- **Red at base** (m): (1) `git grep -cE 'axisMenu|nodeLocked' -- …/NodeConfigEditor.tsx` = 8 → 0, and a served-rows fact, absent
  now. (2) `git grep -cE 'objectOf|additionalProperties: false' -- webapp/components/node-surface` = 7+1+1 → 0 (or `STARTER`
  named), and an open-map edit refused, accepted now. (3) `git grep -cE 'config\["model"\]|usage\.input \+ usage\.output' --
  …/NodeDetail.tsx` = 2 → 0, and `round_audit` serves a total (none for null usage). (4) `git grep -c 'bank-snippet' --
  …/PromptFieldsEditor.tsx` = 4 → 0, and an edit through `edit-draft-campaign` files an `Authored(supersedes=…)` version, none now.
  (5) `git grep -cE 'as Variant|interface Variant' -- …/L1Variants.tsx` = 2 → 0; `git grep -ciE rejected -- …/MeasurementRun.tsx`
  = 7 → 0. The old pair counts 6 hits/5 files and 9/3 (m); drop `segmentPrompt(` from it (it stays render code).
- **[est]** package `+60 / −10`, webapp `+40 / −220`, fork edit excluded. **Wipes**: none.
