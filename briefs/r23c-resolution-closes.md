# r23c-resolution-closes: R23 closes but one row; the decomposition is paid before the mint, the drift names its laid leaves, the log reaches the terminal

**CRITIQUED 2026-12-11 against `origin/release/next` `8bf920ffc` and the merge tree of the two parents; every
name, line and count below was read there. Lines are the merge's unless a ref is named; recount after merging.**

**BASE CHECK (verified, not a stop):** r04 and r13 are on `origin/release/next` (`8bf920ffc`, `d67c6d0f9`).
`git grep -cwE "MintAsk|LaunchRequest" origin/release/next -- promptpotter` prints NOTHING and exits 1 (zero
hits); `git grep -c "_facts_filed_once" origin/release/next -- promptpotter/application/maintenance/steps.py`
prints 2. If yours differ you fetched another ref: `git fetch origin` and read again.

**BASE:** the tip of `origin/arc/r23b-resolution-critique-amendments` (`c825084f5`), then ONE merge commit of
`origin/release/next`. The merge conflicts in exactly 7 files (`git merge-tree --write-tree`); resolve each so:

| File | Resolution |
|---|---|
| `docs/specs/code-debt-cleanup.md` | release/next's WHOLE (the ledger is by root now; the arc's side is the old layout). Then delete under `## R23` the six rows the arc closed that still stand there: **A run's routes are assembled twice…**, **A scorer's proof is a property read's side effect**, **A log's scope is said twice**, **A readout's stop digest reads the pre-lock resolution**, **The origin proof reads no served graph**, **The free fence asks for every provider…**; fix the header's "9 rows stand" |
| `promptpotter/application/pipeline_resolve.py` (`proven_scorer`) | BOTH: the arc's `refuse_unowned_terms(self.scorer.terms, (*self.owners, judges))`, then release/next's `refuse_gold_outside_contract(self.scorer.matcher, self.bank)`. Release/next's bare `owners` is a NameError here |
| `tests/edges/test_open_cycle.py` | release/next's call `run_job(held, launch.stores, held_on(bind_resolution(launch.opened, cycle)))` under the arc's `pytest.raises(_WiringError)` |
| `webapp/components/chat/HardSamplesPreview.tsx` | release/next's WHOLE (rewritten on the Table core), then the arc's two guards re-applied on `roster`: a null `fitness_unit` reads unmeasured, and "… elsewhere" prints only with a unit |
| `promptpotter/presentation/api/served_contract.py`, `webapp/lib/api/types.generated.ts` | neither side: regenerate (`scripts/build_specs.py`); `docs/specs/openapi.generated.json` merges clean but is regenerated with them |
| `scripts/complexity_ledger.py` (`package_lines`, `test_files`) | neither side: recount on the merged tree, both numbers and the reason in the merge commit body. The file is r30b's; these two baseline numbers are the shared lines |

Run the full gate on the merge commit and push it to `wip/` AND `arc/r23c-resolution-closes` before link 1:
that head is the first green prefix. Each later green link fast-forwards `arc/`.

**Read first:** `git show origin/out/r23b-resolution-critique-amendments-report:report.md`,
`git show origin/out/r23-one-resolution-report:report.md`, and from `origin/brief/wave-5:briefs/`:
`r23b-resolution-critique-amendments.md` (its Owns and Never touch bind you where this brief is silent; its
link 5 is REPLACED by link 1 below, its "stop and report the row open" rules are void), `common.md`. Where they
differ, this brief wins. NO wipe; a reshape is ONE step in `application/maintenance/steps.py::STEPS`.

**ROOT (R23, the ledger's heading):** One `Resolution` reads a run: its scorer's proof, its route roster, its
served graph, its laid leaves.
**WHAT STAYS OPEN OF R23 AFTER YOU:** one row, not yours, left exactly as it reads: **A shipped definition
whose graph is not its own opens only to its config** (its half (a) needs a bank row count no definition
declares, half (b) lives in the backends' repos; the parent left it whole). Nothing else,
and nothing new is filed. A fact you cannot make green is reported with its reason on the pushed green prefix;
the links after it still run.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Links (each: probe at the merge commit first; already at target → say so, build nothing)

### 1. The decomposition is paid before the mint, by one def every door reaches
- **As landed (the old brief's "the `task_text` argument is gone" was wrong):** a launch's description rides
  `domain/command_payloads.py:727` (`MintCampaignPayload.task_text`, the wire field: it STAYS) →
  `commands/launching.py::_mint_act` (:498) → `_Acting.minted(task_text=)` (:328, :344) →
  `initialization/mint.py::mint(task_text=)` (:547) → `_description_to_decompose` (:576) → `_framed` (:586) →
  `bench/task_context.py::commit_task_framing`. `_Acting.minted` is the ONE launch site of `mint` (its callers
  :498, :564 arms, :618 a check-in Start adopting); `inner/spawn.py:279` seats on a `campaign_id` and frames nothing.
- **The decision:** ONE paying def, beside the check-in turn in `datasets/origin_resolve.py` (which already
  imports `bench/task_context`), holds what `_description_to_decompose` and `_framed` do: whether a description
  is owed, the paid call (bucket `checkin`, on a draft ledger), the commit. The launch act
  (`_Acting.minted`, its one site) calls it; the draft it paid on rides `mint`'s existing `adopting`. `mint`
  loses `task_text`, `_description_to_decompose`, `_framed` and its `bench.task_context` import, and reads the
  filed framing. The adopt/discard block (`mint` :556–573) moves with it: this is more than one def, and that
  is the link.
- **Three guarantees of today's position, each kept or its replacement named in the report (WHERE in
  `minted` the call sits is yours to choose from them):** (i) it is paid AFTER every refusal the plan owes is
  asked (today: after the plans resolve and `opened.land`), so a refused launch pays nothing; (ii) it is paid
  inside the hold that keeps two launches from both paying (`mint.py::_record_held`); (iii) a refusal after it
  discards the draft it paid on.
- **State, per door, in the report:** WHEN the call is paid for `new --task-text`, REST, the embedded run, a
  head-to-head's arms (each arm's job is its own process: say which one pays and why no two do), a check-in
  Start, a resume, a fork, an L4 seat, `task_framing: off`.
- **Shared lines (other chains' files):** `commands/launching.py` :328, :344, :498 only, no raise and no
  refusal code touched (r17's); `tests/world.py:578–587`, the `task_text` parameter of `minted_plans` and
  `mint_now` only (r29/r30b's). Test holders: `tests/edges/test_search_point.py:219–227`,
  `tests/edges/test_spend_outlives.py:512–517` (it patches `mint.commit_task_framing`).
- **Probe (measured before → target):** `git grep -c "bench.task_context" -- promptpotter/application/initialization/mint.py`
  1 → 0 · `git grep -c "_framed" -- promptpotter/application/initialization/mint.py` 2 → 0 (tree-wide is 13 in 4
  files: `sealing.py`, `read_model.py`, `reads.py` are other defs) · `git grep -c "task_text" --
  promptpotter/application/initialization/mint.py` 5 → 0.
- **Facts (new file, scripted connector, framing ON; no edit to `offline_run.py`):** the request is sent once;
  the cycle id equals the one the same inputs mint at the merge commit; a launch door with a description and a
  draft's check-in turn reach the same filed framing; a refused mint leaves no draft and sends nothing; two
  arms of one head-to-head on a dataset owing its framing send ONE request between them.
- **The row's title, measured:** `python -X importtime -c "import promptpotter.application.host_surface"`,
  whether `bench.llm_call` is loaded, before → after (handlers are named lazily in `domain/command_kinds.py`,
  so `origin_resolve.py` should not load at the door: verify). If it still loads, name the importer in the
  report; the parent measured the host fact at 3.07 s, so "near its 2 s budget" in the row is stale.
- Closes **mint pays the decomposition itself, so the host door loads `bench/llm_call`**.

### 2. A resume's defaults drift names its laid leaves (DECIDED in critique: on-root, run-side, no `RunSpec` move)
- **Why it stays in this chain:** "its laid leaves" is the root's own fourth read, and the row's root is "it
  names the laid leaves, as `moved_leaves` does". **Why not as r23b cut it:** `RunSpec.bench_defaults_pin`
  (`domain/campaign.py:164`) is ONE hash of `defaults.yaml` (`config_map.py:80`), so no translator can turn it
  into leaves; a per-leaf pin inside `Treatment` would move every treatment digest; and
  `evidence/head_to_head.py:174, :205–206, :529` reads the pin to ask whether arms were declared over the same
  defaults, where whole equality is the right question. **`RunSpec`, `Group.shared`, `Treatment` and
  `evidence/head_to_head.py` are NOT touched.**
- **The shape:** the run side already files which layer laid each knob (`ResolvedRunRecord.read.laid.stamps`,
  `default` where none did: `pipeline_resolve.py::laid_config`, `records/run_wiring.py::MintLaid`) and already
  compares a recorded read by leaf (`mint.py::resolve_resume`: `moved_leaves(recorded.model_floors, …)`). The
  bench half of the drift rides that channel: the mint files the VALUE of each leaf the `default` layer laid
  on the resolved-run record; a resume's bench drift is `moved_leaves` of recorded against running;
  `DefaultsDrift` (`run_wiring.py:30`) carries those leaves and `moved()` names them (path, recorded → now)
  where it says `bench` today. **Two things to verify before choosing the field's home and reach:** (a) no id,
  digest or equality reads `PipelineRead` or `MintLaid` whole (if one does, the values sit on
  `ResolvedRunRecord` beside `model_floors`, never inside `read`); (b) `stamps` covers `KNOBS` paths and node
  knobs only, while today's pin hashes every leaf of `defaults.yaml`: if a default leaf the run reads is no
  knob, its move must still be named (a red fact), so the reach is the folded document's default-laid leaves. The treatment half already moves by part of `Treatment`: unchanged. The drift still refuses no
  resume (no new refusal: that is the operator's to decide, name it in the report as a question).
- **Old lines:** a `resolved_run` line filed before this holds no values, and a filed `defaults_drift` holds
  only two hashes: their by-leaf drift is UNKNOWN, said so, counted by the step; never today's values, never
  zero, never the whole pin under another name (r23b link 4's decision stands).
- **Key:** ONE landing-key step leaving `55b5506b7a494050` (name the new key), walked twice equals once,
  `land-data --dry-run` on a copied leg home of the old shape pasted. Other chains abreast may leave the same
  key; the lander re-chains. No new fold in `domain/cycle_state.py` (r25b's): `RESOLVED_RUN` reads the record whole.
- **Holders:** `records/run_wiring.py` (`MintLaid`, `DefaultsPin`, `DefaultsDrift`), `pipeline_resolve.py::
  laid_config`, `::defaults_drift` (:353) and its callers `mint.py:303`, `initialization/wiring.py:207`,
  `views/readout.py:352`, `domain/dashboard_fold.py:181` (the type only), `steps.py`, `landing_key.json`,
  `tests/edges/test_landing_steps.py`.
- **Probe:** the row's re-test, red at the merge commit: a `defaults.yaml` leaf the run never laid moves → the
  resume carries no drift; a knob the `default` layer laid moves → the drift names that knob, old → new. The old
  brief's `by.part` → 0 probe is void (9 lines in 7 files, all the spend book's; `records/lineage.py:48` is a
  fork's search-lock docstring, not yours).
- Closes **A resume's defaults drift warns by part, not leaf**.

### 3. The measurement log at every door
- **Terminal:** `presentation/cli/main.py::READ_VERBS` (:83) holds 8 rows, none for `ReadKind.DATASET_CELLS`.
  The application read exists (`read_params.py::DatasetCellsParams`, :844; REST, the host tool through
  `PARAMS_FOR_READ` and `embedded_run.py::answer_read` already reach it). A verb is three things, not one row:
  the wire fields as a `domain/read_inputs.py` model `DatasetCellsParams` extends, `render=` on the params
  class with its renderer in `views/render/answers.py`, and the `READ_VERBS` row (grep the verb's name for a
  collision). No rule in the adapter. Parity fact: CLI, REST, `answer_read` and the host tool return the same code
  (`log_criteria_differ`) and the same `ungraded_measurements` on the same home.
- **Decided (2026-12-11), build it:** one unreadable campaign ledger does not refuse the whole dataset log
  (`views/measurement_log.py::_dataset_makers`, :295: `resolved` raises there). That campaign's measurements are
  served in `ungraded_measurements`, the campaign named with the existing reason `ledger_unreadable`
  (`shared/errors.py:127`; r17 owns that file: add no code); nothing is graded under a criterion nobody resolved.
- **Decided, build it:** `scale_thresholds` stays as r23b built it (one value fits the ruler, several serve
  `not_fitted`). **Corrected premise:** a fork is a CYCLE of its campaign (`commands/launching.py::fork_cycle`),
  not a campaign, and `_dataset_makers` reads each campaign's `root_cycle` only. Each cycle that bought answers
  contributes ITS resolved `elimination_n_min`, so a fork's start override counts beside its root's. Read only:
  a fork's start is r05's. The field's description (`domain/cell_rows.py:208`) and
  `docs/methods/candidate-elimination.md` (§ at `elimination_n_min`, :151) say it; add the fork fact.
- **`graded_scorer(`** is 3 lines in 2 files (`pipeline_resolve.py` def and `Resolution.scorer`;
  `measurement_log.py::open_cell`) → 2 in 1: `open_cell` grades an answer as filed; route it through the same
  def, or keep 3 and write in the report, with the tree's reason, why a filed answer's grading is a different fact.
- **One bind per launch (the parent's unfiled finding, r23b's override 3, never answered):** the parent
  measured `build_evaluators` per launch 1 → 3 after its link 1 (plan, mint and run binds). MEASURE first:
  `build_evaluators(` has one call (`session.py:68`), `bind_resolution(` four (`mint.py:216`, `:485`,
  `open_cycle.py:175`, `scoring_scope.py:87`); count the calls one launch makes, per process, at the merge
  commit. A repeat inside one process is closed where the bind holds its answer (`initialization/wiring.py::
  bind_resolution`, `session.py`: r23's own); a second bind that is another process's (r04: each job acts in
  its own) is a different fact: write the count per process and build nothing for it.
- **The re-grade cost:** time one dataset log read on the offline home, cold and after one moved read, at
  `origin/release/next` and at the merge commit. If the merge's moved read costs more, key the graded
  population by the campaign set and show the reading back at release/next's; if not, write the four numbers
  and build nothing.

## Owns / Never touch
**Owns:** r23b's Owns (its link 5 holders included: `bench/task_context.py::commit_task_framing`,
`datasets/origin_resolve.py`, `mint.py`'s framing defs, `tests/edges/test_host_surface.py`), plus:
`mint.py::mint`'s signature; `domain/read_inputs.py` (one new model), `read_params.py::DatasetCellsParams`,
`views/render/answers.py` (one renderer), `presentation/cli/main.py::READ_VERBS` (one row);
`records/run_wiring.py::MintLaid`, `DefaultsPin`, `DefaultsDrift`; `steps.py` (one step) and `landing_key.json`;
the new test files; the shared lines named in the merge table and in link 1.
**Never touch:** r23b's Never touch stands, less r04's and r13's fences for the defs named above. Running
abreast: r25b `domain/cycle_state.py`, `family_ray_queries.py`, `event_stream.py`; r27 `potter/dispatch/**`,
`l1.py`, `validators.py`, `knobs.py`, `bench/cycle.py`; r17 every bare raise and refusal code in `jobs/`,
`commands/`, `shared/errors.py`; r30b/r29 `scripts/`, `tests/world.py`, test helpers, `conftest.py`; r05 a
fork's start. `domain/campaign.py::RunSpec`, `domain/treatment.py`, `evidence/head_to_head.py`: not this chain's.
A holder outside Owns is cut with one line in the report; a cut never stops the chain.

## Proof
Per link: its probes and facts red at the merge commit, green at the tip; `gate.py --changed`. At the tip: the
full gate green; `gate.py --against origin/release/next`: decisions and requests UNMOVED or named with the link;
every behaviour key, treatment digest, cycle id and `WORLD` UNMOVED (link 1's cycle-id fact says so for framing
ON); the landing key `55b5506b7a494050` → ONE new key (link 2), its dry run pasted; the served contract old →
new, named; no surface-ledger row raised unsaid (a raise names its reason and both numbers).

## Push / Report
Push `HEAD:refs/heads/wip/r23c-resolution-closes` after the merge and after EVERY link; fast-forward
`HEAD:refs/heads/arc/r23c-resolution-closes` at each GREEN head (the merge first; the only arc you may push).
Report to `out/r23c-resolution-closes-report` (`report.md`, ≤400 words), first line
`ARC: arc/r23c-resolution-closes on <merge commit>`: the merge's seven resolutions in one line each; per link,
probe before → after and +added/−deleted; link 1's per-door WHEN and the importtime reading; link 2's shape,
new key, unknown count, and the refuse-or-warn question; link 3's bind count per process and the four read
timings; keys moved or UNMOVED; the gate; rows closed (bold titles) and the one that stands. **No "Rows to
file" section**: a smell in an owned file is fixed; one outside Owns is one line under "Symptoms" naming its
root and owner chain.
