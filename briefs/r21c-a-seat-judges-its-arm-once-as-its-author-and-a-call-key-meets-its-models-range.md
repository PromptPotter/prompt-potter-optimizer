# r21c: an arm is judged once, at its door, as its author's; a beat reads the line its door laid; every call key meets the range its model states, through the one typed selection, and no cap is guessed

**ROOT:** R21, one typed node document (`docs/specs/code-debt-cleanup.md` § R21). An arm is judged once, at its door, as
the type of its author. Every call key a run sends is judged against the range its model's catalogue row states, by one
def, through the one selection door, typed as what it is handed (`OptimizationConfig`). A model that states no range is
unknown, and no cap is guessed for it.

**FILE SET** (every file this chain edits; § File set names each def and holder):
- `promptpotter/domain/`: `paired_reading.py`, `opt_search_point.py`, `pipeline_manifest.py`, `run_handles.py`,
  `connector.py`, `campaign_config.py`, `campaign.py`, `pipeline_params.py`, `records/passes.py`,
  `records/llm_calls.py`
- `promptpotter/application/`:
  - `scoring/`: `walk.py`, `turns.py`, `sample_measurement.py`
  - `runner/`: `measure.py`, `entry.py`
  - `bench/`: `line.py`, `held_out.py`, `node_context.py`, `children.py`
  - `origin.py`, `commands/measuring.py`, `datasets/authored.py`, `pipeline_resolve.py`, `inner/spawn.py`,
    `inner/tasks.py` (one annotation), `optimizer_manifest.py`, `maintenance/steps.py` (one tail step)
- `promptpotter/infrastructure/`: `heartbeat.py`, `run_scope.py`, `llm/spend_book.py`, `llm/telemetry.py`,
  `llm/model_catalogue.py`, `llm/CLAUDE.md`
- `promptpotter/connectors/protocol.py`, `promptpotter/assets/model_catalogue.yaml` (its header comment),
  `promptpotter/application/CLAUDE.md`
- Test setup rewires: `tests/edges/identity_world.py`, `tests/edges/factories.py`, `tests/rules/test_spawn.py`,
  `tests/edges/test_optimizer_manifest.py`
- Generated, by their scripts: `promptpotter/infrastructure/landing_key.json`, `docs/specs/data-root.generated.json`,
  `docs/specs/openapi.generated.json`, `webapp/lib/api/types.generated.ts`,
  `promptpotter/presentation/api/served_contract.py`, `scripts/complexity_ledger.py::BASELINE`

**ROWS IT DISSOLVES:** all three rows of § R21, and with them R21:
- **An operator's arm is typed the optimizer's at the seat** (link 1)
- **A seat's arm is resolved outside its door** (link 2)
- **L2's `temperature` steer is bounded by nothing its model declares** (links 3–5)

It also empties one § Nits line (`span.own`, link 1). No other row is in, and none is spawned. It files one
pre-existing smell it does not own (Symptom 10, under R13).

## House rules
**Model: Opus.** Five links:
1. an arm's author, carried from the door that measures it;
2. one resolution of a seat's arm, judged in its catch, and a beat that resolves nothing;
3. the selection typed as the whole optimization block it is handed;
4. the range judge at the selection (optimizer nodes, a steer, the run-wide clamp), with the clamp's guessed cap deleted;
5. the same judge at the two target doors.

**BASE: `<BASE>`** = `origin/release/next` at claim; record its sha after a fresh fetch and use it everywhere. Every
`file:line` below was read at `906c28cbb` (v0.9.2 = main = release/next, with r21b, r13g and r10f landed). **Cite defs;
recount every line and count at your base.** `briefs/common.md` binds you; where this brief differs, this brief wins.
**It differs:**
1. **No new test, no judge hunk.** The judge is the legs as they stand. Each link proves itself by:
   - its probes;
   - one printed throwaway (never committed);
   - `gate.py --changed`;
   - at the tip, `--against <BASE>` and `--digests`.

   Expected under `--against`: decisions, requests, digests and raw are UNMOVED on every leg.

   Four test hunks are setup rewires, each named in its commit body:
   - `identity_world.py::inner_seat` and its `Spawner` (links 1, 2);
   - `edges/factories.py:156`'s `Spawner` (link 1);
   - `test_spawn.py` (link 2);
   - `test_optimizer_manifest.py::_Packs.drawing` (link 3).

   No assertion is ported.
2. **No designed red:** every check is green at `<BASE>`. Any red at base stops you, named.
3. **You file no ledger row and edit no lander file.** `CHANGELOG.md`, `docs/specs/roadmap.md` and
   `docs/specs/code-debt-cleanup.md` ride your report, verbatim.
   - **The one red a link may end on:** `doc-claims` on `docs/specs/code-debt-cleanup.md`'s citations of a def link 2
     deletes (`cell_hop`, `_seated`, § R21). Name it in the commit body and the report; the lander's ledger edit clears
     it.
   - Any other red stops the link. No other doc cites a def this chain deletes: `dispatch-hub.md:248` and
     `node-standard.md:47` cite `Connector.overlay_refusals`, `conventions.md:28` cites `WalkOpening` taking `measured`,
     `stable-api.md:86` cites `ConfigLayers.of`, and `persistence-and-state.md:13` cites `inner_campaign_id`. Each name
     and claim survives, so no doc takes a hunk.
7. **Entry-point parity:** every judge and door this chain moves sits in `application/` (or below it), so all five
   entry points (CLI, `/potter-run`, embedded, REST, webapp) meet it on their existing channel. No adapter takes a
   hunk.
4. The co-author line names the model you run as.
5. **`--against <REV>` builds the base's legs itself:** no `/tmp/base` worktree and no `/tmp/hb` run, whatever
   `common.md` § Proof says.
6. **Data (operator, 2026-12-17): "its fine if any data is gone. we want a clean beautiful codebase."** Link 4 ships
   one step that re-files nothing (`translate=None`): every file at the old key reads as written.

**NOT LANDED** (on `origin/release/next`; otherwise say which link is there and build from the first one missing):

| Link | Check | Prints at `906c28cbb` |
|---|---|---|
| 1 | `git grep -c "author=InputAuthor.OPTIMIZER" origin/release/next -- promptpotter/application/pipeline_resolve.py` | 1 |
| 2 | `git grep -c "def cell_hop" origin/release/next -- promptpotter/application/inner/spawn.py` | 1 |
| 3 | `git grep -c "OptimizerChoice" origin/release/next -- promptpotter/domain/campaign_config.py` | a count |
| 4 | `git grep -c "le=2.0" origin/release/next -- promptpotter/domain/campaign.py` | 1 |
| 4 | `git grep -c "ranges" origin/release/next -- promptpotter/infrastructure/llm/model_catalogue.py` | nothing |
| 5 | `git grep -c "stated_range" origin/release/next -- promptpotter/application/bench/children.py` | nothing |

**A FRESH BUILD:**
- Run `git fetch origin && git checkout -B arc/r21c <BASE>`. If `origin/wip/r21c` exists, continue from it (read
  `git log` and `git show` on it first).
- ENV as `common.md`. Push only `wip/r21c`, `arc/r21c` and `out/r21c-report`.
- Commit as soon as your first edit compiles. Push `wip/r21c` after every commit, and make a `wip:` commit at least
  every ~20 minutes.
- No xdist, no WSL gate, no paid call.

**Each link ends** with:
1. its probes read;
2. `python scripts/gate.py --changed` green;
3. one commit whose body names `r21c` and the link;
4. `git push origin HEAD:refs/heads/wip/r21c`.

**WAITS-ON** (content checks at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print | At `906c28cbb` |
|---|---|---|---|
| r13g landed | `git grep -c "def _spawn_provenance" <BASE> -- promptpotter/application/inner/spawn.py` | nothing | nothing |
| r13g landed | `git grep -c "def seated_by" <BASE> -- promptpotter/domain/run_handles.py` | 1 | 1 |
| r10f landed | `git grep -c "def declared_llm_nodes" <BASE> -- promptpotter/domain/pipeline_schema.py` | 1 | 1 |
| r10f landed | `git grep -c "def _llm\b" <BASE> -- promptpotter/application/optimizer_manifest.py` | nothing | nothing |
| r21b's shapes stand | `git grep -c "outer_arm" <BASE> -- promptpotter/application/datasets/authored.py` | a count | 1 |
| r21b's shapes stand | `git grep -c "except OptimizerOutputError" <BASE> -- promptpotter/application/inner/spawn.py` | 2 | 2 |

The two `except OptimizerOutputError` are `_open_seat`'s and `_overlay_refusals`'.

- **Never beside r16f, r16h or r16i.** Each shares a file with this chain:
  - r16h: `sample_measurement.py::_send_cell`, `telemetry.py`, `spend_book.py`;
  - r16i: `turns.py`, `walk.py`, `held_out.py`, `spend_book.py`;
  - r16f: `bench/line.py`, `origin.py`, `spend_book.py`, `telemetry.py`, `node_context.py`.

  `git ls-remote origin refs/heads/wip/r16f refs/heads/wip/r16h refs/heads/wip/r16i` prints nothing, or each chain it
  names has landed:

  | Chain | Its mark (prints nothing once it has landed) | At `906c28cbb` |
  |---|---|---|
  | r16h | `git grep -c "def replay_bound" <BASE> -- promptpotter/infrastructure/llm/telemetry.py` | 1 |
  | r16i | `git grep -c "self.waited" <BASE> -- promptpotter/application/scoring/turns.py` | 2 |
  | r16f | `git grep -c "unpriced_parts or 0" <BASE> -- promptpotter` | 1 |

  Otherwise: stop, NOT RUN.
- **BASE green:** `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q`.
- **Print, never assume, the keys you leave:**
  - `landing_key.json`'s `key` (`906c28cbb`: `32e6e59479390a39`);
  - the to-key of `steps.py::STEPS`' last `Step` (`906c28cbb`: `32e6e59479390a39`; unequal to the key: stop);
  - `served_contract.py::SERVED_CONTRACT` (`906c28cbb`: `8a857057c18b0b79`);
  - `--digests`.
- **Where the landed tree contradicts a decision below, stop that link on the green prefix and name the def and the
  contradiction; never redesign it.**

**RUNS BESIDE: r16j alone.** The one shared file is `application/maintenance/steps.py`, at disjoint defs: r16j edits
`_wipe_campaigns` and moves no key (it appends no step), while r21c appends one tail `Step`. So the tail's from-key is
the same whichever lands first. The generated files are regenerated by the lander and never merged. No other file is
shared: r16j's `admission.py` and `campaign_store.py` take no r21c hunk. Any other chain beside r21c: the lead checks
the file sets first.

## What the root decides (the lead's D1–D4, final)
- **D1:** the beat reads `RunScope.cell_line`, laid by the seat's door. `cell_hop`, `_seated`, `Connector.cell_hop` and
  `CellHop` go. The `application/CLAUDE.md` sentence they cite is rewritten (link 2).
- **D2:** `Accepts.ranges` ships empty: no shipped catalogue row gains a range. **Nothing is refused in practice until
  an operator states a range in a host catalogue.**
- **D3:** a refused steer ends the run with the existing stop `optimizer_output_refused`; there is no second path.
- **D4 (the root, not the cut):**
  - `optimizer_manifest.py::select_optimizer` is the one door every clamp-bearing config reaches. It is typed as what
    every caller already hands it, `OptimizationConfig`.
  - One judge def reads the clamp there, so every clamp door is judged: mint, an opened source, a head-to-head's arms,
    an L4 seat, a draft, the teleprompter, an upload, a resume, a fork, admission and head-to-head evidence.
  - No row is cut to a later chain.

## Census (no commit; its output opens the report; recount each at your base)
A hit outside § File set is a cut: one line under "Rows to file". Three cuts stop the chain.

1. **The measured pass: every builder and every reader.**
   - `git grep -n "MeasuredPass(" -- promptpotter tests scripts`: built in `scoring/walk.py::open_walk` alone (`:588`).
   - Its readers, by `git grep -n "\.individual_id\b" -- promptpotter`:
     - `infrastructure/heartbeat.py:81`
     - `infrastructure/llm/telemetry.py:176`
     - `infrastructure/llm/spend_book.py:641`
     - `scoring/walk.py:149,386` (`WalkState.recorded`)
     - `domain/run_handles.py::Spawner.seated_by` (`:82`)
   - Its carriers: `inner/spawn.py::_InnerCell.host`, `inner/tasks.py::enter_inner_cell`'s `host` (`:326`),
     `Spawner.root_pass` (`run_handles.py:71`), `SpendBook.root_pass` (`spend_book.py:301`),
     `initialization/open_cycle.py:84`.
   - `Spawner(` builders: `inner/tasks.py:331` (production, the one builder, handed `spawn.py`'s `cell.host`),
     `tests/edges/factories.py:156` and `tests/edges/identity_world.py:64` (each passes `root_pass=None`).
   - `store/read_model.py:1516`'s `individual_id` is a tuple field, not a pass: no hunk.
2. **Every opener of a walk.** `git grep -n "WalkOpening(" -- promptpotter scripts tests` finds six at `906c28cbb`:

   | Opener | At `906c28cbb` | What it opens over |
   |---|---|---|
   | `runner/measure.py::measure_overlap` | `:98` | `step.opt_sp` |
   | `runner/measure.py::_arm_opening` | `:389` | `arm.individual` |
   | `bench/line.py::one_pass` | `:127` | `arm.key` |
   | `bench/node_context.py::measure_reference` | `:192` | `individual.id` |
   | `scoring/turns.py::_catch_up` | `:132` | `CatchUps.passes`, `:110`, built in `runner/measure.py::_walk_population`, `:306-310` |
   | `scoring/search_point_scorer.py` | `:93` | `None`: it sends nothing, so no hunk |

   Every caller handing an arm's key alone, and the individual its frame holds (read at `906c28cbb`):
   - `one_pass(` from `bench/held_out.py::verify_candidate` (`:263`): `entry: Concluded` (`:205`), so
     `entry.individual`.
   - `one_pass(` from `bench/held_out.py::measure_noise_floor` (`:337`): `origin = round_file.origin` (`:324`), so
     `origin.individual`.
   - `one_pass(` from `bench/line.py`'s own `_send_on_bench`, whose callers hand it down.
   - `_send_on_bench(` from `bench_selection` (`:625`): `_Adopted.head: Concluded` (`:276-288`, built off
     `head.individual`).
   - `_send_on_bench(` from `bench_origin` (`:707`): its new `origin` argument.
   - `bench_origin(` from `application/origin.py:140` (`cycle.origin`) and `commands/measuring.py:120`
     (`rounds[0].origin.individual`).

   The report prints each one line as found at your base.
3. **Every holder of the seat's defs** (`inner/spawn.py`):
   - `inner_campaign_id` (`:119`), `_resolve_inner_cell` (`:150`), `_seated` (`:165`), `cell_hop` (`:178`),
     `arm_edit` (`:207`), `_laid_seat` (`:219`), `panel_rows` (`:228`, calls `_laid_seat(…, {})`), `_open_seat`
     (`:251`), `run_inner_cycle` (`:319`), `_overlay_refusals` (`:425`), `CONNECTOR` (`:454`).
   - Tests: `tests/edges/identity_world.py::inner_seat` (`:59` `_resolve_inner_cell`, `:61` `_open_seat`) and
     `tests/rules/test_spawn.py` (`:33` `inner_campaign_id`).
   - `scripts/offline_run.py`'s comments citing `spawn.py::inner_campaign_id`: the name is unmoved, so no hunk.
4. **Every holder of the read door.** `git grep -n "cell_hop\|CellHop\|inner_fn" -- promptpotter docs scripts tests`:
   - `domain/connector.py:141` (`CellHop`)
   - `connectors/protocol.py:15,249`
   - `inner/spawn.py:178,470`
   - `scoring/sample_measurement.py:557,563`
   - `infrastructure/heartbeat.py::heartbeat`
   - the comments at `domain/records/passes.py:150` and `domain/records/llm_calls.py:131`
   - `application/CLAUDE.md:54`
   - the ledger's § R21 text (the lander's)
5. **Every holder of the layers' author:** `ConfigLayers(` and `.outer_arm` (`datasets/authored.py`,
   `pipeline_resolve.py::laid_config`, `spawn.py::_laid_seat`); `IndividualLineage.author`
   (`domain/opt_search_point.py:106`; `git grep -n "lineage\.author" -- promptpotter/application` prints nothing at
   `906c28cbb`).
6. **Every judge of a call key, every reader of a catalogue claim, and the judge's reach.**
   - `select_optimizer(` in production, every call handing an `OptimizationConfig` or `bench_choice(…)`:
     - `bench/cycle.py:434` (`steered_selection`)
     - `commands/launching.py:143`
     - `datasets/authored.py:219`
     - `evidence/head_to_head.py:467`
     - `inner/spawn.py:156,437`
     - `inner/tasks.py:131,150,217`
     - `jobs/launcher/admission.py:626`
     - `maintenance/landing.py:163`
     - `pipeline_resolve.py:611`
     - `pipeline_responses.py:348`
   - `select_optimizer(` in scripts: `scripts/offline_run.py` (`bench_choice` at `:652,3469,3572,3743`;
     `config.optimization` at `:663,701,710`), `scripts/offline_world.py:761`, `scripts/smoke_wheel.py:99`,
     `scripts/build_ts_types.py:366` (`check_every_treatment`).
   - `select_optimizer(` in tests: `factories.py:374,383`, `test_host_coupon.py:374`, `test_inner_tasks.py:57,60`,
     `test_election.py:31`, `test_spawn.py:19`, `test_optimizer_manifest.py:59`.
   - Only the last builds an `OptimizerChoice` by hand. Every holder of `OptimizerChoice`:
     `optimizer_manifest.py:38,1079,1083,1089,1104,1117`, `campaign_config.py:121,149`,
     `tests/edges/test_optimizer_manifest.py:11,60`. No doc, script, webapp file or landing-key part names it.
   - **The judge's reach (it runs on every selection):**
     - every process's entry: `maintenance/landing.py::land_at_entry` → `check_every_treatment` → `check_treatment`
       → `select_optimizer(bench_choice(…))`;
     - the optimizer listing, `pipeline_responses.py:348`;
     - every reader of `Resolution.optimizer` (`git grep -nE "(res|bound_resolution)\.optimizer\b" --
       promptpotter`, at `906c28cbb`):
       - `pipeline_responses.py:442,664,685`
       - `head_to_head_price.py:110,320`
       - `preflight.py:73,94,97,108,109,133,195,299`
       - `initialization/mint.py:103,309`
       - `initialization/wiring.py:199`
       - `runner/entry.py:75`
       - `session.py:150`
       - `evidence/ab_replay.py:56`
       - `bench/held_out.py:225`
       - `commands/measuring.py:137`

       The value is cached on the resolution, so the judge runs once per resolution;
     - admission;
     - head-to-head evidence.
   - `model_row(` readers: `optimizer_manifest.py::_effort_floors`, `preflight.py:225`, `capabilities.py:95`.
   - The clamp: `DeterminismClamp` and `run_clamp(` (`bench/llm_call.py::_merged_config`, `:115-117`, "goes LAST";
     `bench/node_context.py:500`; `evidence/head_to_head.py`). The facts naming its bound:
     `git grep -nE "temperature[=:]\s*[2-9]|le=2" -- tests` prints nothing at `906c28cbb`, so none is deleted.

## File set, by link (every def changed and every holder; any other file is a cut)
**Link 1:**
- `domain/paired_reading.py`: `PassArm`, `MeasuredPass`.
- `domain/opt_search_point.py`: `OptSearchPoint.pass_arm`.
- `scoring/walk.py`: `WalkOpening`, `open_walk`, `WalkState`'s two reads.
- `runner/measure.py`: `measure_overlap`, `_arm_opening`, `_walk_population`.
- `scoring/turns.py`: `CatchUps`, `_catch_up`.
- `bench/line.py`: `one_pass`, `_send_on_bench`, `bench_selection`'s call, `bench_origin`, and the span nit's def.
- `bench/held_out.py`: two `one_pass` calls.
- `bench/node_context.py::measure_reference`.
- `application/origin.py` and `commands/measuring.py`: `bench_origin`'s argument.
- `runner/entry.py`: the span nit's one read.
- `datasets/authored.py`: `OuterArm`, `ConfigLayers.outer_arm`.
- `pipeline_resolve.py::laid_config`.
- `inner/spawn.py`: `arm_edit`, `_laid_seat`, `panel_rows`' call, `_InnerCell`, `_resolve_inner_cell`'s measured
  read, `_overlay_refusals`' `arm_edit` call, `_run_inner_campaign`'s nit.
- Census 1's readers, the renamed read alone: `heartbeat.py`, `llm/telemetry.py`, `llm/spend_book.py`.
- `domain/run_handles.py::Spawner`: `root_pass` narrowed, `seated_by`'s read.
- `inner/tasks.py::enter_inner_cell`: `host`'s annotation.
- Setup rewires: `tests/edges/factories.py:156` (`Spawner`'s host).
- `infrastructure/run_scope.py`: `measured`'s comment.
- `domain/pipeline_manifest.py::checked_call` (Symptom 9).
- `tests/edges/identity_world.py::inner_seat`: setup rewire.

**Link 2:**
- `inner/spawn.py`: `_resolve_inner_cell`, a new `_arm_selection`, `inner_campaign_id`, `_seated` and `cell_hop` deleted,
  `_open_seat`'s catch, `run_inner_cycle`'s `scope_context`, `_overlay_refusals`, `CONNECTOR`.
- `optimizer_manifest.py::resolved_overrides`.
- `scoring/sample_measurement.py`: `CellLine`, `_send_cell`.
- `infrastructure/heartbeat.py::heartbeat` (Symptom 5).
- `infrastructure/run_scope.py`: one field.
- `domain/run_handles.py`: one handle protocol.
- `connectors/protocol.py`: `cell_hop` and `CellHop`'s import deleted; `overlay_refusals`' signature.
- `domain/connector.py`: `CellHop` deleted.
- `bench/node_context.py::_refused_overlay` and its two calls.
- The two record comments (census 4).
- `application/CLAUDE.md` § L4's machinery.
- Setup rewires: `tests/edges/identity_world.py::inner_seat` and `tests/rules/test_spawn.py`.

**Link 3:**
- `domain/campaign_config.py`: `OptimizerChoice` folded into `OptimizationConfig`.
- `optimizer_manifest.py`: the import, `bench_choice`, `select_optimizer`, `_chosen`, `steered_selection`.
- `tests/edges/test_optimizer_manifest.py`: the import and `_Packs.drawing`'s literal, a setup rewire.

**Link 4:**
- `infrastructure/llm/model_catalogue.py`: `Accepts`, `StatedRange`, `_rows`, the judge def.
- `assets/model_catalogue.yaml`: the header comment alone.
- `domain/pipeline_params.py`: `_Roster`, `SAMPLING_KEYS`.
- `optimizer_manifest.py`: `_chosen`, `steered_selection`.
- `domain/campaign.py::DeterminismClamp.temperature`.
- `infrastructure/llm/CLAUDE.md`: one clause.
- `maintenance/steps.py::STEPS`: one tail step.

**Link 5:**
- `bench/children.py::overlay_failures`.
- `pipeline_resolve.py::Resolution.refuse_unrunnable`.

**Read, never edited:** `runner/round.py`, `bench/cycle.py`, `bench/llm_call.py`, `shared/errors.py`,
`domain/phases.py`, `run_stop.py`, `infrastructure/llm/capabilities.py`, `preflight.py`,
`maintenance/landing.py`, `jobs/launcher/admission.py`, `evidence/head_to_head.py`, `potter/members.py`,
`potter/dispatch/schemas.py`, `domain/failures.py`, and `domain/records/*` except census 4's two comments.

## Symptoms at `906c28cbb` (each fixed in the link named)
1. `pipeline_resolve.py::laid_config` (`:378`) selects the `outer_arm` layer with `author=InputAuthor.OPTIMIZER`,
   whoever wrote the arm. So an operator's arm that the seat refuses is banked as a candidate's fault, and the outer run
   goes on. Link 1.
2. `infrastructure/run_scope.py::RunScope.measured`'s comment (`:52-54`) says `None` is an origin pass. In fact every
   opener but `search_point_scorer.py`'s (which sends nothing) names an arm. Link 1.
3. `inner/spawn.py::_resolve_inner_cell` (`:156-157`) runs the unarmed selection and `inner_campaign_id` →
   `resolved_overrides` → a member's `resolved_levers` before the arm is judged, outside any catch. The arm's judge
   comes later, in `_open_seat`'s catch (`:266-269`). Link 2.
4. `inner/spawn.py::cell_hop` → `_seated` → `_resolve_inner_cell` re-runs the selection, a catalogue read and the id's
   hash on every beat. Link 2.
5. `infrastructure/heartbeat.py::heartbeat`:
   - Its docstring (`:47-49`) says a beat "never replaces the call's reply or raise".
   - But a beat read raising anything outside `(OSError, FileUnreadableError)` (`:88`) kills the beat task.
   - The `finally`'s `await task` (`:94-97`) then re-raises that fault over the call's own end.

   The file is owned, so the chain fixes it. Link 2.
6. `inner/spawn.py::_overlay_refusals` (`:437`) and `_laid_seat` build one armed selection two ways. Link 2 (one def).
7. `optimizer_manifest.py::steered_selection` (`:1117-1124`) returns `_chosen` untyped, and its docstring says "its
   writer judged the steer". Link 4's judge makes a steer refusable. Link 4.
8. `domain/campaign.py::DeterminismClamp.temperature` `le=2.0` (`:69`) is a guessed cap for every model. Link 4.
9. `domain/pipeline_manifest.py::checked_call` (`:40`) raises `OperatorInputError` for a prompt field that is no
   string, whichever layer laid it. So it escapes `select_optimizer`'s author typing, while its two sibling refusals
   (`:31`, `:36`) raise `ValueError`. One edit in a file link 1 owns fixes it. Link 1.
10. **Not yours, file it:** `domain/records/llm_calls.py::LLMCallProgressRecord.inner` (`:131`) is filed on every call
    beat, but no call beat is handed an `inner_fn` (`bench/llm_call.py`, `runner/round.py`, `scoring/judges/call.py`):
    a field no writer sets.
    - Its readers are `domain/dashboard_fold.py:448` and `domain/narration.py:526`.
    - Deleting it moves L (the ledger kinds) and owes a translating step with its step home.
    - Root R13; owner r13h (that field's delete, its two readers, one step and its home).
    - Link 2 only drops the comment's `Connector.cell_hop` citation and claims no writer.
11. `bench/node_context.py::_refused_overlay` → `spawn.py::_overlay_refusals` judges every arm as the optimizer's
    (`:437`), an operator's edit included. Link 2 (the author is threaded).
12. A target node's call keys (an operator's `pipeline_overlay`, an optimizer's write) meet no stated range either.
    Their doors are `bench/children.py::overlay_failures` and `Resolution.refuse_unrunnable`. Link 5.

## Link 1 [no key]. The measured pass carries its arm's author; the seat selects with it (row 1)

**The decision: the author is carried from the door, never joined back by id.**
- **One carrier for the arm a pass measures:** `domain/paired_reading.py::PassArm(key: ArmKey, author: InputAuthor)`,
  a frozen model beside `MeasuredPass` ("the arm a pass measures: its key, and who wrote it last").
  - `PassArm` names nothing at `906c28cbb`.
  - `MeasuredPass(individual_id, role)` (`:200-204`) becomes `MeasuredPass(arm: PassArm, role)`.
  - Each reader in census 1 reads `.arm.key` where it read `.individual_id`.
  - **No filed shape moves:** `SpawnedBy` keeps its field names and reads them off `root_pass.arm`.
- **The one builder is a property of the individual:** `domain/opt_search_point.py::OptSearchPoint.pass_arm`, which is
  `PassArm(key=ArmKey(self.id), author=self.lineage.author)`.
  - It cannot live in `paired_reading.py`: `pipeline_schema.py:11` imports `paired_reading`, and
    `opt_search_point.py:12` imports `pipeline_schema`. `opt_search_point` → `paired_reading` closes no cycle.
  - `WalkOpening.measured: str | None` (`walk.py:565-575`) becomes `PassArm | None`.
  - `open_walk` builds `MeasuredPass(arm=measured, role=kind)`.
  - The author is never derived from the key, never defaulted, never read back off the ledger.
- **What changes for each def that receives an arm's key alone today:**
  - `measure_overlap`, `_arm_opening` and `measure_reference` hand `<the individual they hold>.pass_arm`.
  - `one_pass(session, kind, arm: ArmName, measured: PassArm, point, rows, …)` and `_send_on_bench(…, arm, measured,
    …)`:
    - The filed `ArmName` stays.
    - The `PassArm` rides beside it, `assert measured.key == arm.key`.
    - Each caller reads it off the individual it holds: `verify_candidate`'s concluded entry, `measure_noise_floor`'s
      origin, and `bench_selection`'s adopted head.
  - `bench_origin(session, origin_sp, *, origin: OptSearchPoint)` takes the origin in place of `origin_id: str`; it
    builds the `ArmName` off `origin.pass_arm.key`. Both callers hold the origin:
    - `origin.py:140` (`cycle.origin`);
    - `measuring.py:120` (`rounds[0].origin.individual`).
  - `CatchUps.passes`' value becomes a named tuple, `PriorPass` (free at `906c28cbb`), holding the prior's point,
    `PassArm`, role and walk. It is built in `_walk_population` off `cycle.adopted.individual` and each proposed arm's
    individual.
- **The seat selects as the arm's author.**
  - `datasets/authored.py::ConfigLayers.outer_arm: Mapping = {}` (`:178`, a mutable default) becomes `outer_arm:
    OuterArm | None = None`, where `OuterArm(edit: Mapping[str, Any], author: InputAuthor)` is one carrier. No name
    collides at `906c28cbb`.
  - `spawn.py::arm_edit(overrides, author) -> OuterArm | None` builds it, returning `None` for no edit (it returns `{}`
    today).
  - `_laid_seat` takes `OuterArm | None`: `panel_rows` passes `None` (no arm, no author invented); a seat's door passes
    the arm with `_InnerCell.host.arm.author`.
  - `laid_config` selects the folded `outer_arm` layer with `layers.outer_arm.author`.
  - **Its third selection**, after the free tier's layer, stays the operator's (`selected_config`'s default). That
    layer is last, and the arm beneath it was already judged as its own author's. Say so in one comment there.
- **A seat with no measured pass refuses, named.** `_resolve_inner_cell` raises `RuntimeError` naming the seat where
  `run_scope().measured` is `None`, and `_InnerCell.host` narrows to `MeasuredPass`.
  - **So no production spawner is host-less.** The one production builder, `inner/tasks.py::enter_inner_cell`
    (`:331`), is handed `cell.host`.
  - Its `host` and `Spawner.root_pass` narrow to `MeasuredPass`: `inner/tasks.py` takes that one annotation.
  - `seated_by`'s `None` branches go (`run_handles.py:82-83`).
  - `SpendBook.root_pass` (`spend_book.py:301`) keeps `| None`: it is unset until `open_cycle.py:84` copies a
    spawner's onto a nested book. `root_filing` (`:632-642`) keeps its branch and takes only the renamed read.
  - `SpawnedBy` and `RootFiling` keep their optional fields: filed shapes, not yours.
  - The two test builders (`factories.py:156`, `identity_world.py:64`) are setup rewires: each builds a
    `MeasuredPass` from `PassArm(key=…, author=InputAuthor.OPTIMIZER)`.
  - **Stop-if:** a fact asserts what a host-less spawner files (its spend line's `arm` is `None`). Then keep `| None`
    on `Spawner.root_pass`, name the fact, and carry on.
- **Symptom 9, one edit:** `checked_call`'s prompt-field branch (`:37-42`) raises `ValueError` naming
  `node_config_path(node)` and pydantic's words, as its unknown-key (`:31`) and route (`:36`) branches do.
  - On an optimizer's overlay, `select_optimizer` then types it as the layer's author's: code `optimizer_overlay`, its
    `details.refused` words in place of the located `details.errors`.
  - On the check-in's `pipeline.yaml` (`CheckinPipelineManifest._one_checkin` → `.config`, `:185-196`, inside a
    pydantic validator), the refusal now joins its siblings in the parse's `ValidationError` (`_checkin_at`), where it
    escaped as an `OperatorInputError` before.
  - Name both in "What moves beside".
- **§ Nits, `span.own` (3 → 1):** one def beside `bench/line.py::line_round_budget` gives the line's own rounds in order
  (`line_rounds(spans)`, free at `906c28cbb`). Three sites read it:
  - `line_round_budget`, which counts it;
  - `runner/entry.py:87`, its `spent`;
  - `spawn.py::_run_inner_campaign` (`:316`), whose docstring's stale `bench.py::LineSpan.own` cite becomes
    `bench/line.py::LineSpan`.
- **What it changes for an operator's arm:**
  - An arm the seat's selection refuses when it is filed is already convicted at the arms gate
    (`node_context.py::_refused_overlay`, a `ValidationFailure`).
  - What moves is an operator's arm that passed the gate and that a seat refuses later, when the seat is set up (the
    seat's manifest moved since). Now `_laid_seat` raises `OperatorInputError`, which `_open_seat`'s catch
    (`OptimizerOutputError`) passes, and the outer stops `input_refused` (r21b's door).
  - The origin reads OPERATOR too: an origin arm a seat refuses now stops the outer as the operator's.
  - Name both in the report.

**Owns:** `PassArm`, `OptSearchPoint.pass_arm`, `MeasuredPass`, `WalkOpening`, `CatchUps`, `OuterArm`,
`ConfigLayers.outer_arm`, `checked_call`'s branch, the span def. Holders: census 1, 2 and 5.

**Probes (before → after):**
- `git grep -c "author=InputAuthor.OPTIMIZER" -- promptpotter/application/pipeline_resolve.py`: 1 → nothing.
- `git grep -c "individual_id=ArmKey(measured)" -- promptpotter/application/scoring/walk.py`: 1 → nothing.
- `git grep -n "class PassArm\|class OuterArm\|def pass_arm" -- promptpotter`: nothing → one hit each.
- `git grep -c "\.individual_id\b" -- promptpotter/infrastructure promptpotter/domain/run_handles.py
  promptpotter/application/scoring/walk.py`: a count → nothing.
- `git grep -c "outer_arm: Mapping" -- promptpotter`: 1 → nothing.
- `git grep -c "OperatorInputError" -- promptpotter/domain/pipeline_manifest.py`: a count → nothing.
- `git grep -c "span.own" -- promptpotter`: 3 → 1.

**Proof.**
1. **The seat, printed once:** a throwaway through `tests/edges/identity_world.py::inner_seat`, never committed. The arm
   is an unknown config key on a node the seat runs.
   - Under a measured pass whose arm is OPERATOR-authored: `OperatorInputError`, code `optimizer_overlay`, its `refused`
     detail.
   - Under an OPTIMIZER-authored one: `CellFaultError` `optimizer_overlay: refused=…`, as at base.
   - A valid arm under either: the same cycle id and inner campaign id as at base.
2. **Each opener, one line:** the def, the frame holding the individual, the author it hands down.
3. `python scripts/gate.py --changed` green.

**Stop-if.**
- An opener of census 2 holds no individual in any frame above it: stop; name the def and the frames read.
- A filed shape moves (`SpawnedBy`, `ArmName`, `PassOpened`, a record's): stop, since L would move.
- A production path measures a seat with `run_scope().measured` set to `None`: stop; name it.
- A `ladder_edges` or `piece_edges` row rises: stop; print `--edges`.
- A leg's decision or request moves: stop; print the leg and the decision.

## Link 2 [no key]. A seat's door judges and resolves its arm once, in its catch; its beat reads the line the door laid (row 2)

**The decision (D1): the door resolves once, and the beat reads what the door laid.**
- **One resolution, at the door.** `_resolve_inner_cell` is called after this link by `run_inner_cycle` alone. It runs
  in the outer cell's scoring task (`_send_cell`'s), before the inner task is created: that inner task binds
  `measured=None`, so a resolution moved there would meet link 1's `RuntimeError`.
  - It keeps what only that task carries (the spawn context, the tree, the runs around, the acting commands, the seat,
    the dataset, the arm, the host).
  - Then, inside one `try`, it does two things:
    1. **It judges the arm as its author's** by one def, `_arm_selection(cells, seat, arm: OuterArm, root) ->
       ManifestSelection` (the name is free; `_armed` is taken in `scoring/turns.py`). It is
       `select_optimizer(cells.held(seat).campaign.overlaid(Layer("outer_arm", arm.edit)).optimization, root,
       author=arm.author)`. `_overlay_refusals` calls the same def.
    2. **It resolves the id** with `inner_campaign_id(dataset, cell, arm: OuterArm | None, inner)`. That def keeps
       composing what the door hashes, so `test_spawn.py` still judges the door's own composition.
       - It hashes `[cell.pin(), resolved_overrides(inner, edits, author=arm.author)]`, where `None` means `{}`
         edits: byte-equal to base's input.
       - `optimizer_manifest.py::resolved_overrides(inner, edits, *, author)` bounds the member's call alone (M6). A
         raise out of a member's `resolved_levers` (`_resolved_levers`, `:648`), whatever its type, is raised as
         `REFUSED_BY[author]` with code `optimizer_overlay` and `details={"refused": "<type>: <words>"}`, chained
         from the original.
  - No member's `lever_refusals` is trusted to have run its `resolved_levers` (`L1Generate`'s calls it;
    `LayoutNode`'s does not).
  - A raise out of `Seat.pin`, `stable_hash` or `dataset_id_prefix` is no `PayloadInvalidError`, so the door's catch
    passes it: a crash, as any code fault.
  - The door's `except OptimizerOutputError` raises `CellFaultError(refused.code, {**refused.details, "seat": <the
    seat's id>})`.
  - `tests/rules/test_spawn.py` is a setup rewire: each row's edits pass through
    `spawn.py::arm_edit(edits, InputAuthor.OPTIMIZER)`. Its assertion is unmoved.
  - An `OperatorInputError` passes, and the outer stops as at base. That covers the operator's arm and the operator's
    own seat campaign; the unarmed selection runs before the `try` and its refusal is the operator's, as at base.
- **`_open_seat`'s `except OptimizerOutputError` around `_laid_seat` is deleted.** `_laid_seat` lays the arm the door
  already judged, as the same author, so the two selections cannot differ (L7):
  - `seat_layer`'s keys are `run_seed`, `optimization.budget`, `lives`, `origin_gate` and `pipeline_overlay`
    (`inner/tasks.py`).
  - The free tier's layer lays target nodes.
  - `select_optimizer` reads `optimizer`, `nodes`, `call_target`, `arm_gate` and, from link 4, `determinism` and the
    optimizer nodes' models. Neither layer moves any of these.
- **The beat reads a line the door laid.** It is a per-cell handle in the cell's own run scope:
  - `infrastructure/run_scope.py::RunScope.cell_line: CellLineHandle | None` ("the inner campaign an in-process cell
    runs, laid by its seat's door once resolved; its beat names that campaign's live cycle").
  - Its protocol sits in `domain/run_handles.py` beside its neighbours (`# sample_measurement.py::CellLine`), typed
    with Host-rank types alone, as `MemoryHandle.walks`.
  - Its class `CellLine` lives beside its one maker, `scoring/sample_measurement.py::_send_cell` (M3). `heartbeat.py`
    takes no `CellLine` hunk and is handed `inner_fn=line.hop`, a callable.
  - **Laid at the resolution, typed:** the door reads `held(run_scope().cell_line, CellLine)` and lays the tree's
    `CampaignStore` and the resolved `campaign_id` the moment the id is resolved. It is handed no callable.
    - If `run_scope().cell_line` is `None`, it raises `RuntimeError` naming the seat: every production seat resolves
      inside `_send_cell`, the one `client.run_query` caller (`:569`).
    - A second lay naming a different campaign raises; one naming the same campaign is a no-op. A throttled resend
      re-runs the door; an `Again` re-ask does not.
  - `CellLine.hop()` is `cell_hop`'s body without the resolution: `None` until laid, then `load_campaign(id)` → `None`,
    or `live_cycle(campaign.root_hop)` (so a rebase moves it).
  - `_send_cell` makes one `CellLine` per cell, hands `inner_fn=line.hop` to the heartbeat, and binds
    `scoped(cell_line=line)` around `client.run_query` (as `:94` binds `send_budget`). Only a seat lays its line, so a
    cell of any other connector beats `inner=None`, as today.
  - The inner task's context is `scope_context(measured=None, cell_line=None)` (`:330`), so nothing inside the inner
    run lays on the outer cell's handle.
  - **Deleted:** `spawn.py::cell_hop`, `spawn.py::_seated`, `CONNECTOR`'s `cell_hop=` line,
    `connectors/protocol.py::Connector.cell_hop` and its `CellHop` import, and `domain/connector.py::CellHop`.
    - `CellBeatRecord.inner`'s comment (`passes.py:150`) re-points to `RunScope.cell_line`.
    - `LLMCallProgressRecord.inner`'s comment (`llm_calls.py:131`) only drops its `Connector.cell_hop` citation
      (Symptom 10).
  - **A layer rule moves, stated in its file:** `application/CLAUDE.md:54` says "the bench and init reach an inner run
    only through the connector (`Connector.cell_hop`, `Connector.cell_transcript`)".
    - Rewrite it: the spawn stays the session's; the bench reaches an inner run's transcript through
      `Connector.cell_transcript`; a cell's beat reads the campaign its seat laid on `RunScope.cell_line`.
    - Name the rule's move in the commit body.
- **Symptom 5:** `heartbeat`'s own end wins.
  - A beat task's fault outside the I/O catch is added to the body's raise (`add_note`) when the body raised.
  - It is raised only after a clean body has returned.
  - The docstring says exactly that.
- **Symptom 11:** the arms gate hands the arm's author to its judge.
  - `_refused_overlay(individual, config, convicted)` reads `individual.lineage.author`, once. Its two callers
    (`:573`, `:621`) hold `individual`.
  - `Connector.overlay_refusals` gains the author: `Callable[[Stores, Any, dict[str, dict[str, Any]], InputAuthor],
    …]`.
  - `_overlay_refusals` judges each seat through `_arm_selection(…, OuterArm(edit, author), …)` and catches
    `REFUSED_BY[author]` into its words, as at base.

**Owns:** `CellLine`, `CellLineHandle`, `RunScope.cell_line`, `_arm_selection`, `inner_campaign_id`'s signature,
`resolved_overrides`' catch,
`heartbeat`'s end, `Connector.overlay_refusals`' signature, and the seat's defs (census 3, 4).

**Probes (before → after):**
- `git grep -c "def cell_hop\|def _seated" -- promptpotter/application/inner/spawn.py`: 2 → nothing.
- `git grep -c "CellHop" -- promptpotter`: `connector.py:1`, `protocol.py:2` → nothing.
- `git grep -c "cell_hop" -- promptpotter`: a count → nothing.
- `git grep -c "except OptimizerOutputError" -- promptpotter/application/inner/spawn.py`: 2 → 1. The door's catch
  remains; `_open_seat`'s is deleted; `_overlay_refusals` catches `REFUSED_BY[author]`.
- `git grep -c "cell_line" -- promptpotter/infrastructure/run_scope.py`: nothing → a count.
- `git grep -c "select_optimizer(" -- promptpotter/application/inner/spawn.py`: 2 → 2 (the unarmed selection's and
  `_arm_selection`'s).
- `git grep -n "lineage\.author" -- promptpotter/application`: nothing → `bench/node_context.py`, one hit.

**Proof.**
1. **The re-test, printed once:** a throwaway through `inner_seat`, never committed.
   - In the throwaway alone, patch a `LayoutNode` member (whose `lever_refusals` does not call `resolved_levers`) so
     its `resolved_levers` raises: once a `ValueError`, once a `TypeError`.
   - Under an OPTIMIZER-authored pass, each is a `CellFaultError` naming the seat, its `refused` naming the type.
   - Under an OPERATOR-authored pass, each is an `OperatorInputError`.
   - At `<BASE>`, each left the door untyped.
   - A valid arm: the same cycle id and inner campaign id as at base.
2. **The beat:** a throwaway through `inner_seat`, never committed (no leg beats: `scripts/offline_world.py` parks
   `sleep_measuring_suspend`). Print `CellLine.hop()` beside base's `cell_hop(workload, sample, params)` for the same
   seat at four points:
   - not yet laid (base names the hop of an existing content-keyed campaign; the line names `None`);
   - laid, before the mint;
   - after the mint (its live cycle);
   - after a rebase (its successor).

   From the lay on, the two are equal.
3. **The heartbeat:** a throwaway beat read raising `RuntimeError` under a body that returns, then under one that
   raises. The first raises the beat's fault after the reply; the second raises the body's error, with the beat's
   fault as a note.
4. `python scripts/gate.py --changed` green.

**Stop-if.**
- The inner campaign id moves for any valid arm (every banked L4 cell would be asked again): stop; print both inputs.
- From the lay on, a beat names a different hop than base: stop; print it.
- Another connector or a plugin reads `cell_hop` or implements `overlay_refusals`: stop; name it.
- The door's catch would need anything past `OptimizerOutputError` to file the re-test's raise: stop; name the type and
  where it rose.
- `piece_edges` or `ladder_edges` rises: stop; print `--edges`.

## Link 3 [no key]. The selection is typed as what it is handed (D4's door)

**The decision.**
- Every clamp-bearing caller already hands `select_optimizer` a `config.optimization`, an `OptimizationConfig`
  (census 6).
- The parameter is typed as that, so the selection receives the clamp it will judge (link 4): `select_optimizer(choice:
  OptimizationConfig, …)`, `_chosen(choice: OptimizationConfig, …)` and `steered_selection(base, choice:
  OptimizationConfig, steer)`.
- **`OptimizerChoice` is folded into `OptimizationConfig`:**
  - Its docstring ("What `select_optimizer` reads") stops describing it the moment the door reads more.
  - Its fields are stated first, in their order (`optimizer`, `nodes`, `call_target`, `arm_gate`, the last keeping
    `OptimizationConfig`'s `Knob` annotation from `:185`).
  - So the field order, the JSON schema and every key are unmoved. The order at `906c28cbb`: `optimizer, nodes,
    call_target, arm_gate, budget, lives, …, determinism`.
- **`bench_choice(root, optimizer) -> OptimizationConfig`** builds one off the whole `defaults.yaml` optimization block:
  `OptimizationConfig.model_validate({**campaign_defaults(root)["optimization"], "optimizer": optimizer, "nodes":
  {}})`, which validated for potter and CAPO at `906c28cbb` (its `determinism` is `None`). `_chosen` reads nothing
  more yet, so no selection moves.
- **The callers that change:** the three signatures, `bench_choice`'s body, the import, and
  `tests/edges/test_optimizer_manifest.py::_Packs.drawing`.
  - That test's literal (`:60-65`) builds from `bench_choice(fact_root(), "potter")` with `arm_gate` and `nodes`
    laid, validated. It never uses `model_copy`, which validates nothing. Its import goes. This is a setup rewire, named.
  - `scripts/offline_run.py` and every other caller pass an `OptimizationConfig` already: no hunk.
- Not taken: an `isinstance` narrowing (two input shapes), a clamp parameter every caller passes (`<root-fix>`), and
  moving `determinism` up to `OptimizerChoice` (it keeps a name that no longer says what the door reads).

**Owns:** `OptimizationConfig`'s declaration, `bench_choice`, the three signatures.

**Probes (before → after):**
- `git grep -c "OptimizerChoice" -- promptpotter tests scripts docs`: a count → nothing.
- `git grep -c "choice: OptimizationConfig" -- promptpotter/application/optimizer_manifest.py`: nothing → 3.

**Proof.**
1. `python scripts/build_specs.py` and `python scripts/build_ts_types.py` rewrite nothing: L and the served contract
   are unmoved.
2. `python scripts/gate.py --changed` green.

**Stop-if.**
- L, the served contract or any `OptimizationConfig` field's position moves: stop; print it.
- A treatment digest moves (`check_every_treatment` at entry): stop.

## Link 4 [L, served contract]. A call key meets the range its model states, at the selection; the clamp guesses no cap (row 3)

**The decision (D2, D3, D4).**
- **The fact is filed in the catalogue.**
  - No range field exists today: not on `model_catalogue.py::Accepts` (`:34-38`), nor on the fetched card
    (`capabilities.py::CatalogueEntry`).
  - `Accepts` gains `ranges: dict[str, StatedRange]` (empty: no claim). `StatedRange(low: float, high: float)` refuses
    `low > high`.
  - **A sampling key** is a `NodeCall` key whose number shapes the draw, never its length. It gets a roster beside
    `NodeCall`'s others (M9): `_Roster.SAMPLING` on `temperature` and `top_p` beside their `_Roster.SCOPE`
    (`pipeline_params.py:107,110`), with `SAMPLING_KEYS = _call_keys_in(_Roster.SAMPLING)` and `assert SAMPLING_KEYS
    <= PARAM_SCOPE_KEYS`.
  - `model_catalogue.py::_rows` refuses a `ranges` key outside `SAMPLING_KEYS` (`max_tokens` among them, whose bounds
    are `Profile.min_max_tokens` and `Accepts.context_length`), naming the file.
  - It is a claim, so it lies under `accepts` and is read through `model_row`, as `_effort_floors` reads `profile`.
- **No row gains a range (D2).** None of the shipped rows has a sourced range, so none is written: every model's bound
  stays unknown until an operator states one in the host's catalogue. The header comment of
  `assets/model_catalogue.yaml` names the field. **Until a range is stated, nothing is refused in practice.**
- **One judge def:** `model_catalogue.py::stated_range_breaches(model: str, call: Mapping[str, Any]) -> dict[str,
  StatedRange]`. The name, `StatedRange`, `SAMPLING_KEYS` and `_Roster.SAMPLING` are free at `906c28cbb`.
  - It returns each sampling key *call* lays outside the range *model*'s row states.
  - A model with no row, or with no range for the key, is not judged.
  - Each door words its breaches itself: link 4's `_chosen`, and link 5's two doors.
- **Judged in the selection, outside its cache.** `optimizer_manifest.py::_chosen` calls the judge after the floors,
  beside `_effort_floors`; both read the catalogue outside `_select`'s cache.
  - It judges each node of the selection's `schema.declared_llm_nodes`.
  - **It reads the value sent (M8):** the node's laid call with the clamp's temperature over it, where
    `choice.determinism` sets one. That is what `bench/llm_call.py::_merged_config` sends, laying the clamp last.
  - A breach of a key the node laid joins one `ValueError` (naming node, key, value, model and range), which
    `select_optimizer` types as its author's. So an operator's overlay is refused at launch (`OperatorInputError`), a
    seat's arm as its author's (link 1), and a steer as the optimizer's.
  - **A breach by the clamp is raised `OperatorInputError` by the judge itself** (code `optimizer_overlay`, naming the
    clamp, the node, the model and the range), whichever selection finds it. It is no `ValueError`, so
    `select_optimizer`'s catch passes it untyped. That holds even under `steered_selection` (when a host row is stated
    mid-run).
  - So every clamp door in D4's list is judged by this def.
- **A steer is selected through the typed door (D3).** `steered_selection` returns `select_optimizer(choice.model_copy(
  update={"nodes": nodes}), base.root, author=InputAuthor.OPTIMIZER)` where it returned `_chosen`, and its docstring
  says so.
  - A refused steer raises from `bench/cycle.py:434` and ends the run `optimizer_output_refused` (`run_stop.py::_reason`,
    `REFUSAL_STOPS`, `domain/phases.py`).
  - A landed steer rides every later fire, so a resume stops again, and a fork before the round passes it. That stop's
    words already say so.
  - Where the loop could have healed a breached steer, a refused steer is now a stop that no resume passes. D3 chose
    this.
- **The clamp guesses no cap:** `domain/campaign.py::DeterminismClamp.temperature` loses `le=2.0` (`:69`). Its `ge=0.0`
  stays: no sampler takes a negative temperature, whatever its model.
  - With no range stated, this is a net loosening: a clamp above 2 is sent as set. Name it.
- **The judge's reach is accepted, named (H3).** It runs on every selection: every process's entry
  (`land_at_entry`), the listing, every `Resolution.optimizer` read, admission, and head-to-head evidence. So:
  - a host row whose range a shipped optimizer's default breaches refuses every process at entry, naming the node, the
    model and the range;
  - a campaign whose config breaches a range stated after its launch refuses its reads until the row or the config
    moves.
- **One step at `STEPS`' tail,** `translate=None`, from the tail's to-key at your base (`906c28cbb`:
  `32e6e59479390a39`). Its text: "r21c link 4: a catalogue row states a sampling key's range, and the run-wide clamp
  guesses no cap; nothing re-filed: every stored catalogue and filed command payload reads as written."
- `infrastructure/llm/CLAUDE.md:12` gets one clause: `accepts` holds a model's stated sampling ranges.

**Owns:** `Accepts.ranges`, `StatedRange`, `_Roster.SAMPLING`, `SAMPLING_KEYS`, `stated_range_breaches`, `_chosen`'s
judge, `steered_selection`, `DeterminismClamp.temperature`'s bound, the step.

**Probes (before → after):**
- `git grep -c "ranges" -- promptpotter/infrastructure/llm/model_catalogue.py`: nothing → a count.
- `git grep -c "ranges:" -- promptpotter/assets/model_catalogue.yaml`: nothing → nothing.
- `git grep -c "SAMPLING" -- promptpotter/domain/pipeline_params.py`: nothing → a count.
- `git grep -c "return _chosen(" -- promptpotter/application/optimizer_manifest.py`: 2 → 1 (`select_optimizer`'s).
- `git grep -c "determinism" -- promptpotter/application/optimizer_manifest.py`: nothing → a count.
- `git grep -c "determinism" -- promptpotter/application/pipeline_resolve.py`: nothing → nothing.
- `git grep -c "le=2.0" -- promptpotter/domain/campaign.py`: 1 → nothing.

**Proof** (one throwaway home whose host catalogue restates the world optimizer model's shipped `accepts` beside
`ranges: {temperature: {low: 0, high: 2}}`, since a host section replaces the shipped one whole: `model_catalogue.py:81-89`).
1. **The steer:** `steered_selection` with `temperature: 1e300` raises `OptimizerOutputError`, code `optimizer_overlay`,
   naming `l1_generate`, `temperature`, the value, the model and the range. `1.5` passes. With no host row, `1e300`
   passes (unknown). The operator's overlay at `5.0` raises `OperatorInputError`. A `max_tokens` range in the host row
   refuses at its parse.
2. **The clamp:**
   - A clamp at `5.0` raises `OperatorInputError`, naming the clamp, `l1_generate`, the model and `high: 2`. It does so
     under `selected_config` at a mint, and again under `steered_selection`.
   - With no host row, it is admitted.
   - Under a clamp of `0.5`, a node laid at `5.0` is admitted: that value is never sent.
3. **The reach:** a host row that a shipped default breaches makes `land_at_entry` refuse, naming the node, the model
   and the range. A campaign launched before the row refuses one `Resolution.optimizer` read.
4. **The stop:** the run a refused steer ends prints its stop reason and words. Laying the world's L2 reply by hand is
   fine in the throwaway, never in a leg.
5. **The keys:**
   - `python scripts/build_specs.py` and `python scripts/build_ts_types.py`.
   - The landing key moves by `kinds/model catalogue` and the three `commands` payloads holding the clamp
     (`mint-campaign`, `head-to-head`, `resolve-origin`), and no other part. `data-root.generated.json` regenerates.
   - The served contract loses `DeterminismClamp.temperature`'s `maximum` (`openapi.generated.json:6195`) and no
     other line. `SERVED_CONTRACT` moves in `served_contract.py` and `types.generated.ts`.
   - `python -m promptpotter land-data --dry-run` on a home at the old key lands, counting nothing.
6. `python scripts/gate.py --changed` green.

**Stop-if.**
- A shipped catalogue row would need a range for any proof: never add one. Stop; name the proof.
- `_select`'s cache key must change for the judge: stop.
- A refused steer ends anything but `optimizer_output_refused` (`crashed`, a banked row, a heal): stop; print it.
- A landing-key part outside those four moves, or the served contract moves past the clamp's `maximum`, or
  `ModelCapability` (served) would need the range: stop; print it.
- A leg's decision, request or behaviour key moves: stop. No leg states a range, and every leg's clamp is `seed`
  alone (`scripts/offline_run.py:648,1963`).

## Link 5 [no key]. A target node's call keys meet the same judge at their two doors (H5)

**The decision: the same def, typed by each door's author.**
- **An optimizer's write, and an operator's arm-gate edit,** are judged in `bench/children.py::overlay_failures`
  (`:90-134`). It is the deterministic twin that every written child passes, at propose (`admission_failures`) and at
  edit (`node_context.py:619`).
  - For each node the overlay writes, it judges the *running* node's sent call (`running.node(name)`) against its
    running model's stated range. A model move is judged too.
  - Each breach is a `ValidationFailure(axis=f"{node}.{key}", value, allowed=[f"{low}..{high}"],
    reason=ValidationReason.NOT_ACCEPTED_BY_MODEL)`. The reason is reused, so no key moves. The layer heals it, or the
    arms gate names it.
- **The operator's target layers** are judged in `pipeline_resolve.py::Resolution.refuse_unrunnable` (`:501-508`):
  what run init refuses before its first row read. It is reached at launch (`unrunnable_refusal`), at the draft, at the
  head-to-head price, and at `wiring.py::bind_resolution` (mint, open, scoring scope).
  - Each llm node of `self.params` is judged.
  - A breach raises `OperatorInputError`, code `pipeline_config_invalid` (as `pipeline_parsing.py::_refuse`), naming
    the node, the key, the value, the model and the range.
  - An evolved value breaches here only against a range stated after its write (its write was judged at the arms
    gate), so it is the operator's: they moved the row.
  - Never raised at the fold (`ParamLayers`): every read of the params would refuse.

**Owns:** the two judge calls.

**Probes (before → after):**
- `git grep -c "stated_range_breaches" -- promptpotter/application/bench/children.py
  promptpotter/application/pipeline_resolve.py`: nothing → 1 each.

**Proof** (link 4's throwaway home, the world's target model given `high: 2`).
1. An L1 child writing `temperature: 5` on a target node yields a `not_accepted_by_model` failure, `allowed ["0..2"]`.
   An arm-gate edit is judged the same.
2. A dataset overlay at `5` makes `unrunnable_refusal` return `OperatorInputError` `pipeline_config_invalid`.
3. With no host row, nothing is refused.
4. `python scripts/gate.py --changed` green.

**Stop-if.**
- A key moves, or a leg's decision or request moves: stop.
- A door the target params reach before a cell is sent bypasses both judges: stop; name it.

## Keys (the ledger's letters; the served contract named apart)
- **L (the landing key): moves at link 4 alone, by one step at `STEPS`' tail** (`translate=None`). The parts that move:
  `kinds/model catalogue` (`Accepts.ranges`), and `commands/mint-campaign`, `commands/head-to-head` and
  `commands/resolve-origin` (`DeterminismClamp`'s bound). Print old → new, and each part that moved.
  - Links 1, 2, 3 and 5 move no key: `PassArm`, `MeasuredPass`, `WalkOpening`, `CatchUps`, `ConfigLayers`,
    `RunScope`, `Connector` and `bench_choice` are never filed, and `OptimizationConfig`'s schema is unmoved by the
    fold.
  - A move at another link is a stop.
- **The served contract (`served_contract.py::SERVED_CONTRACT`, `906c28cbb`: `8a857057c18b0b79`): moves at link 4
  alone.** The clamp's `maximum: 2.0` leaves `openapi.generated.json`. The hash moves in `served_contract.py` and
  `types.generated.ts`, and no other line moves.
- **P (potter's behaviour key) and B (every built-in's): none.** No leg states a range, and no member package's code
  changes. Print `--digests` at base and tip, line-equal.
- **T (treatment digests, cell addresses, bank cuts): none.** Link 2's inner campaign id hashes the same bytes, and
  no selection's inputs move on a leg. `--against <BASE>`: every leg UNMOVED.
- **What moves beside, named for the operator:**
  1. An operator's own arm that passed the arms gate and that a self-optimization seat refuses later, when the seat is
     set up (the seat changed since), stops the run as theirs (`input_refused`). It was filed as a failed candidate.
  2. A candidate whose edit a seat refuses while its levers resolve is filed as that candidate's fault, naming the
     seat. It could surface as an unexplained failed row.
  3. A model whose host catalogue row states a range has every setting outside it refused before any call:
     - the operator's at launch;
     - the optimizer's mid-run, as a stop (a fork before the round goes on);
     - a child's at the arms gate.

     A row that a shipped default breaches refuses every process at entry; a range stated after a campaign launched
     refuses that campaign's reads until the row or the config moves. **With no stated range, nothing changes: no
     shipped row states one.**
  4. The run-wide temperature clamp no longer refuses values above 2 for every model. Until a range is stated, this is
     a loosening.
  5. A self-optimization cell still waiting for its send slot names no inner run in its beat. Base named a previous run
     of the same content.
  6. A prompt field that is no string, in an optimizer node's overlay, is refused `optimizer_overlay` as its author's,
     with `details.refused` words. It was `payload_invalid` as the operator's, whoever wrote it, with located
     `details.errors`. In the check-in's own `pipeline.yaml`, it now refuses at that file's parse, as an unknown key
     there does.
  7. A heartbeat's own read fault no longer replaces a call's reply or error.

## Lander's checks
1. `git diff --stat <BASE> arc/r21c` names only § File set.
   - `git diff --stat <BASE> arc/r21c -- tests scripts` shows only `tests/edges/identity_world.py`,
     `tests/edges/factories.py`, `tests/rules/test_spawn.py`, `tests/edges/test_optimizer_manifest.py` (setup
     rewires, each named in its commit body) and `scripts/complexity_ledger.py` where the report names a raise.
   - Nothing changes under `tests/journeys`, `scripts/offline_run.py`, `scripts/gatehouse` or `scripts/gate.py`.
2. The step sits at the tail of `STEPS`. r16j edits `_wipe_campaigns` alone and moves no key, so the step's from-key
   holds whichever lands first. `land-data --dry-run` on the desk lands, counting nothing.
3. The ledger:
   - § R21's three rows are deleted, and R21 reads DONE.
   - The sequence table's R21 row is recounted. Its `dict[str, Any]` probe printed 607 / 125 files at `906c28cbb`
     against the table's 540/125.
   - § Nits: the `span.own` line is struck (3 → 1). The `_folded[` line already prints 0 at `906c28cbb`: struck as
     stale.
   - Symptom 10 is filed under R13 (which reopens it), owner r13h (an unused id at `906c28cbb`).
   - Owned-file nits this chain leaves, each for its reason:
     - `optimizer_manifest.py` `_walk` `member_nodes`: it moves what a run under `arm_gate: author` reaches, so it is a
       decision change of its own, with a rules row.
     - `is NodeKind.LLM` 3 → 1: its other two sites are `optimizer_contract.py`, and manifest `:200` reads a
       `ManifestNode`, not a `PipelineSchema` (R10).
     - `billing_ledger`: its files (`llm/telemetry.py`, `spend_book.py`, `inner/tasks.py`, `open_cycle.py`) are R16's
       chains' substance. r21c takes a rename and one annotation there.
4. `CHANGELOG.md` takes the report's lines.
5. `application/CLAUDE.md` § L4's machinery reads true at the tip.

## Report (`report.md` on `out/r21c-report`; at most 400 words, then appendices)
**First, a checklist.** Mark each item `TAKEN` with its number, or `STOPPED: <the stop-if>`:
- the base sha; each WAITS-ON; the census (six classes, counts, new hits);
- link 1: its probes; the seat under each author; each opener's frame;
- link 2: its probes; the re-test's faults, each type and author; the four beat points; the heartbeat's two ends;
- link 3: its probes; specs rewrite nothing;
- link 4: its probes; the steer and the overlay, refused and admitted; the clamp, refused, admitted and unsent; the
  entry and read refusals; the stop's reason;
- link 5: its probes; the child failure and the operator refusal;
- the tip: `--against` (legs UNMOVED, count); `--digests` at base and tip; the landing key old → new with its parts;
  the served contract's lines; the tip's diff.

**Then:**
- each commit, with +added / −deleted under `promptpotter/` and in test code;
- `test_lines` and `test_facts` before → after (unchanged but the rewires);
- `package_lines`, and any `BASELINE` raise with its reason;
- what was decided in-run.

**Appendices:**
- **CHANGELOG lines** (a user's view):
  - "In a self-optimization run, a candidate you write yourself at the arms gate, accepted there, that an inner
    optimizer refuses once its run is set up (because that inner optimizer's settings changed since) now stops the run
    and says so, as any problem in your own settings does. It was recorded as a failed candidate before."
  - "In a self-optimization run, a candidate an inner optimizer refuses while reading its settings is recorded as that
    candidate's failure and names the inner task it was set up for."
  - "A model's entry in your model catalogue can now state the range a sampling setting takes (`temperature`,
    `top_p`). Where it does, a value outside it is refused before any call, naming the model and the range: your own
    settings when you launch, an optimizer's mid-run change by stopping the run (fork before that round to go on), a
    candidate's at the arms gate. If a range you state is broken by a shipped optimizer's defaults, the server refuses
    to start and says which; a campaign launched before you stated it refuses its reads until the entry or the
    campaign's settings change. No shipped model states a range, so nothing changes until you add one."
  - "The run-wide temperature setting no longer refuses values above 2 for every model; a range your catalogue
    states bounds it."
  - "A self-optimization cell still waiting for its turn to send no longer names a previous inner run in its progress."
- **Rows closed** (bold titles): **An operator's arm is typed the optimizer's at the seat**; **A seat's arm is resolved
  outside its door**; **L2's `temperature` steer is bounded by nothing its model declares**.
- **Rows to file:** Symptom 10, under R13, owner r13h, verbatim. Also any cut, verbatim.
- **Symptoms demand:** every smell you read in the files you own (def, what is wrong, fixed in which link), and every
  one elsewhere (`file:line`, its root `Rnn`, an owner chain id).
