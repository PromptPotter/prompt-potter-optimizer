# r14b report: a standing roster that no longer resolves is a refusal its launch files and its readout says

[base `cabc247b278fd5c9200dcee4a75526553ea8ca00` TAKEN; origin/main last commit Sat Dec 12 01:54:04 2026 +0100] [census TAKEN: `moved_panel` 7 holders (session.py:191, readout.py:251, run_wiring.py:164, campaign_store.py:680,692, test_wiring.py:99,128) + older steps; `RESOLVED_RUN` readers mint 2, pipeline_resolve 2, pipeline_responses 2, session 2, readout 2, cycle_state 1, campaign_store 3, only readout reads `moved_panel`; `except OperatorInputError:` 1] [RUNS BESIDE TAKEN: r24f-2's readout.py hunks at :75 (import) and :273 (`_handle_run_phase`), disjoint from `_handle_phase`; no `wip/r16c` / `arc/r16c`; r14c none on origin] [Proof TAKEN, below] [probes TAKEN: `was = None` 1 → 0; `standing_refusal` in readout.py 0 → 2] [landing key TAKEN `9943b7c03b521b20` → `fe2f576b680ec132`; rows moved: cycle ledger, draft ledger, workspace ledger, tables.record, nothing else] [`SERVED_CONTRACT` TAKEN unmoved `f9280ca4a8f52199`] [`--against` TAKEN: 97 of 97 legs UNMOVED on the second build; FIRST build red on `potter/l4-forked-in-walk`, see Decided in-run] [`piece_edges` TAKEN 401 → 404]

**Commit** `ca1c1e39c` `fix(l4): r14b link 1: a standing roster that no longer resolves is filed` on `arc/r14b` (`wip/r14b` holds the same tree as one `wip:` commit). Under `promptpotter/`: +38 / −17 (`.py` +33 / −12; landing_key.json ±5). Test code: +0 / −0. `test_lines` 17847 → 17847, `test_facts` 239 → 239. LEAN: no fact added; nothing deleted (no test pinned the swallow).

**Proof** (r19c's `test_zz_r19c_b2.py`, readout via `ReadoutProjection.open_readout` + `_handle_phase(InitClosed record off the ledger)`, never committed). "capo seat's dataset off the tier, panel cut":
- base: `moved_panel set; standing_refusal None`; readout `⚠ a DIFFERENT panel than cycle cycle_e39f3672bddc measured: its roster stands, and this run's rows compare to none before · pin the backend's roster or start anew`
- tip: `moved_panel set; standing_refusal ('pipeline_config_invalid', "seat(s) capo measure 'justlogic-capo/d234', which no tier this account reads holds")`; readout `⚠ the panel cycle cycle_e39f3672bddc measured no longer resolves: seat(s) capo measure 'justlogic-capo/d234', which no tier this account reads holds · whether this run measures what it measured is unknown · restore what it names, or start anew` (no moved-panel line).
- Every other case as at base (`moved_panel` None/set unchanged, `standing_refusal None`, same lines); "standing key renamed" raises `ValidationError` as at base.

**Gate:** `gate.py --changed` 21 checks green. Digests base = tip (estimator e0fa6046…, capo 7ea7909a…, capo-pobb ce74c16b…, gepa 045470ed…, levi b24bd7c8…, potter 914f9529…). Decisions, requests, digests: unmoved per optimizer (second build). Wipes: none.

**Decided in-run:**
1. `package_lines` 109440 → 109461 raised in `BASELINE` beside `piece_edges` (the brief's stop-if says any other row raised stops). The +21 is the fix's own substance (field + comment, the refusal binding, the keyword, the step, the readout branch) after tightening; the file set's defs held no deletion. Lander: accept or refuse.
2. `equals-main` first build: `potter/l4-forked-in-walk` MOVED (tip's inner fork lacked one round-1 `L1Critique`/`L1Generate` pair, 2 of 118 inner requests; derived spend moved). No refusal was filed in that leg. Tip legs rebuilt once: 97/97 UNMOVED. A nondeterministic leg, a gate defect (Symptoms), never a pass.
3. `wip/r14b` could not take the squashed link (no force-push); the clean commit is on `arc/r14b`.

## CHANGELOG line

Relaunching an optimizer-tuning panel whose earlier roster names a dataset you have since removed now says so in the run's readout, naming the dataset, instead of reporting a panel you changed.

## Row closed

**A standing roster that no longer resolves is banked as a moved panel**

## R14's heading

Probe: `git grep -c "standing_refusal" -- promptpotter/application/views/readout.py` nothing → 2; `git grep -c "was = None" -- promptpotter/application/session.py` 1 → nothing. Files: `application/session.py`, `domain/records/run_wiring.py`, `infrastructure/store/campaign_store.py`, `application/views/readout.py` (replacing the stale `campaign_store.py`, `jobs/launcher/opening.py`, `run_stop.py`). R14 reads PARTLY, next r14c.

## Rows to file

- § Nits: **A seat dataset no tier holds is refused in words alone**: `inner/tasks.py::InnerTasks.resolve_cells` raises `OperatorInputError` with the dataset and seats in its sentence and no `details`, so a filed `ResolvedRunRecord.standing_refusal` names them only in words. Root R14.
- (Gate, for the orchestrator) **`potter/l4-forked-in-walk` is not deterministic**: one build of the tip at `ca1c1e39c` filed 2 fewer inner requests (a round-1 `L1CritiqueOutput`/`L1GenerateOutput` pair of the inner fork, `04a2d168`) than base; a rebuild of the same tree matched base. The fork-in-walk's cut races an in-flight inner cell.

## Symptoms

- `scripts/offline_run.py` leg `potter/l4-forked-in-walk`: same code, two builds, different inner requests (above); suspected root: the in-walk fork's cut point read off a live clock or task order, not off a filed record.
- `promptpotter/application/views/readout.py:248-262`: the INIT-exit warning is gated on `STANDING_ROSTER` existing; a refusal with no standing roster cannot occur today (the compare is only asked where one stands), so it holds, but the condition reads as if a refusal could be dropped.

## Unclassified catches (§ Census 4: 40 at base, 39 at tip; `session.py:185` gone)

- `promptpotter/application/account.py:375` return None
- `promptpotter/application/evidence/read.py:473` return None
- `promptpotter/application/jobs/launcher/opening.py:159` continue
- `promptpotter/application/jobs/reaper.py:61` continue
- `promptpotter/application/maintenance/landing.py:582` return None
- `promptpotter/application/optimizers/rewrite.py:62` return None
- `promptpotter/application/scoring/formula/matchers.py:87` pass
- `promptpotter/application/scoring/formula/matchers.py:276` return None
- `promptpotter/application/scoring/paired.py:357` return None
- `promptpotter/application/session.py:185` was = None
- `promptpotter/application/webapp_bundle.py:87` built = None
- `promptpotter/config/paths.py:28` return None
- `promptpotter/connectors/harbor.py:489` return None
- `promptpotter/domain/cycle_paths.py:282` pass
- `promptpotter/domain/pipeline_parsing.py:123` pass
- `promptpotter/domain/scoring_spec.py:107` return None
- `promptpotter/infrastructure/backend.py:87` return None
- `promptpotter/infrastructure/identity/oidc.py:91` said = None
- `promptpotter/infrastructure/identity/oidc.py:461` return None
- `promptpotter/infrastructure/identity/oidc.py:473` data = None
- `promptpotter/infrastructure/landed.py:52` return None
- `promptpotter/infrastructure/llm/capabilities.py:85` return None
- `promptpotter/infrastructure/llm/pricing.py:351` return None
- `promptpotter/infrastructure/llm/send_pacing.py:121` continue
- `promptpotter/infrastructure/llm/send_pacing.py:150` pass
- `promptpotter/infrastructure/llm/send_pacing.py:397` return None
- `promptpotter/infrastructure/store/campaign_store.py:229` continue
- `promptpotter/infrastructure/store/dataset_access.py:300` return None
- `promptpotter/infrastructure/store/dataset_access.py:405` continue
- `promptpotter/infrastructure/store/io.py:372` pass
- `promptpotter/infrastructure/store/io.py:449` continue
- `promptpotter/infrastructure/store/io.py:451` continue
- `promptpotter/infrastructure/store/io.py:485` return None
- `promptpotter/infrastructure/store/io.py:653` return None
- `promptpotter/infrastructure/store/io.py:784` return None
- `promptpotter/infrastructure/store/io.py:970` continue
- `promptpotter/infrastructure/store/read_model.py:160` return None
- `promptpotter/infrastructure/store/read_model.py:597` return None
- `promptpotter/infrastructure/store/read_model.py:1392` return None
- `promptpotter/shared/clock.py:42` return None
