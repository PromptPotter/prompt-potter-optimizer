# b1a: the read that closes the origin states its fold, and every name a cell binds is one table

**ROOT: the evaluator root.** "A campaign's evaluator is one map of named expressions over the run's record. Every
number a reader ranks, cuts or reports on is a named part; a reader keeps only its choice among named values. Every
key reads the closure ids of the parts its reader names, and nothing else." The root has five concepts: Record,
Function, Part, Selection and Closure id. b1a builds the first and fixes the one reading that broke the plan's
absence rule:
- **Link 1:** a part over a selection that has not closed is absent, and the read that closes it states its own fold.
- **Link 2:** the Record is one table of cell bindings: every name a graded cell binds, with its source and its
  range.

b1b, briefed apart, lands on yours and builds the map, the grade, the fold and the ids. It drops what this brief says
b1a carries for it (A7, A3).

**Rows:** no ledger row closes. b1a fixes three faults the origin's fold shows at base (§ Symptoms 1-3). R23 is not
yours (A9).

## House rules
**Model: Opus. Two links, in order; each pushes green alone.**

**BASE: `9f0d3df05` or later** = `origin/release/next` at claim. That is evj (`ef9b0bda2`) with r18f and r21d2 landed
on it as one commit. Record its sha after a fresh fetch.

**Line cites:** every `file:line` below was read on `ef9b0bda2`, with `origin/arc/r18f` (`6d813444f`) and
`origin/arc/r21d2-2` (`fa8f40218`) laid over it. **Recount every line and count at your base.** Two facts are the lead's,
never read: the STEPS tail and `BASELINE`'s `test_lines`. Print both at base.

`briefs/common.md` binds you; where this brief differs, this brief wins. **It differs:**
1. **No new test function.** A link proves itself by:
   - its probes;
   - its printed throwaway (never committed);
   - `gate.py --changed`;
   - at the tip, `--against <BASE>` and `--digests`.

   Deletions are named in § Tests.
2. **No designed red.** Every check is green at `<BASE>`; any red at base stops you, named.
3. **No lander file.** `CHANGELOG.md` and `roadmap.md` ride your report, verbatim. In `code-debt-cleanup.md` you only
   re-point a citation your commit makes stale.
4. **The holdout is not yours.** Your one holdout edit is the re-point in `scripts/gatehouse/layering.py` (link 2):
   - `:62` drops `"evaluators.py"`;
   - `:246-249` add `"cell_bindings"` to the Pipelines piece's `domain/` modules;
   - `:269` drops `"cell_terms"`.

   Name it in the commit body. If any other holdout line must move, stop and name it.
5. **Entry-point parity.** The served table of cell bindings reaches every door on the channel `cell_terms` uses today
   (A13).
6. **Data migrates** (operator, 2026-12-17: "its fine if any data is gone. we want a clean beautiful codebase."). Your
   one tail `Step` translates every filed shape b1a moves. It drops only what § The step names.
7. **`--against <BASE>` builds the base's legs itself.** The throwaways' base reads run in
   `git worktree add <scratch> <BASE>`; remove that worktree at the end.
8. The co-author line names the model you run as.

**NOT LANDED** (on `origin/release/next`; otherwise say so and stop):

| Check | Prints at the landed view |
|---|---|
| `git cat-file -e origin/release/next:promptpotter/domain/cell_bindings.py` | fails (no such file) |
| `git grep -c "class JudgeSend" origin/release/next -- promptpotter/application/scoring/judges/registry.py` | nothing |
| `git grep -c "fold: ScoreSummary" origin/release/next -- promptpotter/domain/records/rounds.py` | nothing |

**WAITS-ON** (at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print |
|---|---|---|
| evj landed | `git grep -c 'EVERY_JUDGE = "every-judge"' <BASE> -- scripts/offline_run.py` | 1 |
| r18f landed | `git grep -c "def _authored_fields" <BASE> -- promptpotter/application/datasets/prompts.py` | nothing |
| r18f's step rule | `git grep -cE "^(from\|import) promptpotter\." <BASE> -- promptpotter/application/maintenance/steps.py` | 4 |
| r21d2 landed (its clamp) | `git grep -c "le=2.0" <BASE> -- promptpotter/domain/campaign.py` | nothing |
| r21d2 landed (its home) | `git grep -lE "enter(ed)?_home" <BASE> -- promptpotter \| wc -l` | 0 |
| r21d2 landed (its range) | `git grep -c "stated_range_breaches" <BASE> -- promptpotter/application/pipeline_resolve.py` | 2 |
| the STEPS tail | the last `Step` of `steps.py::STEPS`, and `landing_key.json`'s `key` | `c3c26bea4b8f53e4 → 97b955c4ff64ee9a`; key `97b955c4ff64ee9a` |
| eva, evd | `^class Function` in `scoring/formula/functions.py`; `def _splits_hold_validation` in `steps.py` | 1; 1 |
| the lock you move | `git grep -c "def lock_criterion" <BASE> -- promptpotter/application/origin.py` | 1 |
| the base `Evaluator` you delete | `git grep -c "^class Evaluator:" <BASE> -- promptpotter/domain/fitness_fold.py` | 1 |

In the table, `\|` is markdown escaping: run it as `|`.

**Print, never assume, the keys you leave:**
- `landing_key.json`'s `key`;
- `served_contract.py::SERVED_CONTRACT` (`01185604be05f0fc` on r21d2's arc);
- `behaviour_keys.json`: world `"5"`, capo `c45967e4f77ae838`, capo-pobb `d726f796374ad18a`, gepa `4a9163cd68fbc188`,
  levi `cd71fc889e8461b7`, potter `876ac2af373c5a80`, estimator `5d6ef83953f2391a` (none of the three arcs moved them);
- `python scripts/offline_run.py --digests`;
- `scripts/complexity_ledger.py::BASELINE`.

**BASE green:** `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q`.

**A FRESH BUILD:**
- Run `git fetch origin && git checkout -B arc/b1a <BASE>`. If `origin/wip/b1a` exists, continue from it (read its
  `git log` first).
- Push only `wip/b1a`, `arc/b1a` and `out/b1a-report`. Commit as soon as your first edit compiles. Push `wip/b1a` after
  every commit, and make a `wip:` commit at least every ~20 minutes.
- No xdist, no WSL gate, no paid call.

**Each link ends with:**
- its probes read;
- `python scripts/gate.py --changed` green;
- one commit whose body names `b1a`, the link, the holdout re-point and every `BASELINE` edit with its reason;
- a push to `wip/b1a`.

**Where the landed tree contradicts a decision below, stop the link on the green prefix and name the def and the
contradiction; never redesign it.**

## What b1a decides (final)

### Link 1: the read that closes `origin`
- **A1. The closer, on today's shapes.** `bench/node_context.py::measure_reference` (`:159-202`) locks the criterion
  when three things hold. No caller passes a flag.
  1. Its `role` is the round plan's reference role: `role is round_.plan.reference.role`. `RoundContext.plan`
     (`bench/cycle.py`) is the round's own plan, whose reference is `ORIGIN` in round 0 (`origin.py:111`), as
     `measure.py:194` reads it. Never `cycle.session.optimizer.plan`: that is the optimizer's plan, whose reference
     is `ADOPTED`.
  2. It announces (`announce`, `:173-175`). An unannounced read files no record.
  3. The session's config still declares `dials` (`DIALS_KEY in cycle.config.scoring`). After the lock,
     `pipeline_resolve.py::cycle_config` reads the lock back, so a second read never locks.

  **The four callers, verified at the code:**
  - `runner/measure.py:218` is the seat's read: `ORIGIN` in round 0 (`origin.py:110`), `ADOPTED` after
    (`optimizer_manifest.py:137`).
  - `:226` (the parent) and `node_context.py:364` (`BenchParent.measure`) pass `PROPOSER`.
  - `:156` (`reread_walk`) replays a banked walk's `PROPOSER` reads. `bank_proposals` (`:123-145`) files them only in
    a round with proposals, and round 0 banks none (`round.py::bank_walk`, `:350`).
  - No script or test calls it.

  So on every leg the closer is the origin read at `measure.py:218`. A seat read past round 0 can lock only in a cycle
  whose origin measured no cell (`origin.py:293`). That is a stop-if.
- **A2. The order inside the read.** The order is:
  1. the walk;
  2. the rows;
  3. the lock: re-grade the rows under the locked scorer, then append `ScoringLockedRecord`;
  4. `conclude` (`:199`);
  5. the concluded `ArmRecord` (`:200-201`).

  So the re-grade precedes `conclude` and the lock record precedes the Measured record. `origin.py::lock_criterion`
  (`:162-179`) is deleted: its body becomes the read's own step in `node_context.py`. `measure.py:216-219` calls
  `measure_reference` alone, and its `:12` import goes.
- **A3. The Measured record states its fold.**
  - **The field.** `ArmRecord` (`domain/records/rounds.py:129-137`) gains `fold: ScoreSummary | None`, with no
    default. A validator refuses a fold on a `Proposed` or `Measuring` state (`domain/arms.py:310`).
  - **Who states it.** The closer states the fold of its re-graded rows under the locked basis: the session's
    `scoring.basis` after `cycle.session = session.on(res)`. Every other arm line files `null`: its fold is what its
    filed lines fold to.
  - **Every builder passes it:** `node_context.py:189, :201`, `measure.py:305, :353, :357`, `round.py:313` and
    `tests/rules/test_narration.py:19`.
  - **Narration** (`domain/narration.py`) holds a stated fold as a statement, the way `close` (`:386-395`) holds
    `record.folds` in `_Stated`. It never goes into `_Announced.fold`, which each cell line resets (`:383`), and the
    close's statement replaces it. A `null` one folds the arm's lines as today (`fold`, `:412-420`). `narration.py`
    never regrades.
  - **For b1b:** this is a filed fold dump. Its fold translation covers `arm.fold` beside `round_closed.folds`.
- **A4. A level over a column no scored cell holds is `None`.** Where some scored cells hold it and others do not,
  it raises as today.
  - **One place:** `fitness_fold.py::_graded` (`:274-280`), which `level_of` (`:287-289`) and `pooled_band` (`:263`)
    read.
  - `_stamped` (`scoring.py:730-737`) still raises on a single cell's read.
  - **What follows:**
    - Before the lock no scored cell holds `objective`, a charged errored one included (A5), so
      `narration.py:575` serves "scoring k/n" with no level.
    - `mask/load.py:52-54` serves no reading on an open round 0 (`mask_reading` already returns `None` on a `None`
      composite).
  - On today's shapes no other scored cell lacks a column.
  - **The readers that raise on a null `objective` are not reached before the lock:**
    - `rasch.py::graded_response` (via `difficulty.py:67, :125`) and `row_diagnostics.py::cell_feedback` read rows
      re-graded after it;
    - the dataset scope skips unlocked dials (`measurement_log.py:321`).
- **A5. A pending criterion has no objective, on any cell.**
  - `scoring.py:646`'s fallback stays: it serves every campaign with no `per_cell`.
  - `split_scoring_block` (`compiler.py:464-484`) puts the block's unlocked dials on `ScoringSpec` as a new field,
    `pending_dials: str | None` (`domain/scoring_spec.py:6-11`).
  - `graded_scorer` (`pipeline_resolve.py:451-461`) passes it to `compile_scorer` (`compiler.py:314`) as the
    parameter `pending_dials`, with no default (as `verifier_graded` has none).
  - **Over pending dials, `objective` is absent:**
    - its callable returns `None`;
    - `"objective"` is not in the scorer's `two_valued` (`compiler.py:366` adds it whenever `composite is None`);
    - `cell_formula` (`scoring.py:668-671`) reads `fitness` meanwhile.
  - **An errored cell too.** Today `GradedCell.of` forces `_ERRORED` (`objective` 0.0) on every errored cell, fresh
    (`scoring.py:639`) and read back (`from_wire`, `:456`). An errored line files that grade:
    `GradedCell.wire` is the facts plus `Grade.wire`, `{fitness: 0.0, objective: 0.0}` (`:419-431`). A charged error
    is `scored` (`:467`). One pre-lock sheet would then mix 0.0 and `None`. So:
    - `Scorer.grade` hands a pending scorer's errored cell `_ERRORED._replace(objective=None)`;
    - `GradedCell.of` on an errored cell takes `_ERRORED`, with `objective=None` where the grade it is handed holds
      none;
    - so a pre-lock errored line files `objective: null` and reads back `None`, and a post-lock one files and reads
      back 0.0, as today.
  - So a pre-lock grade files `objective: null` and stays scored: `scored` reads `fitness` (`scoring.py:463`).
  - `auto_scorer_id` does not move: the pre-lock grader grades `fitness` as before, and the sample fold reads `hit`
    (`indexes/sample.py:61`).
- **A6. The sample fold.**
  - `SampleFoldRow.graded` (`store/archive_queries.py:194`) is deleted with its writer (`indexes/sample.py:135-139`).
    Nothing reads it.
  - `SampleIndex.refresh` (`:153`) holds the scorer id its rows were folded under, and refolds under another id.
    Today `_rows` loads once (`:155`), so a re-grade at the lock files rows under two `fk`s. `_persisted`
    (`:146-151`) then rejects the file whole on the next process.

### Link 2: the Record is one table of cell bindings
- **A7. `domain/cell_bindings.py` (new): `CellBinding` and `CELL_BINDINGS: Worded[str, CellBinding]`.**
  - **The name.** "Record field" collides: "record" names a ledger line (`CycleRecord`), "field" an answer's JSON key
    (`field()`, `field_hits`). `CellBinding`, `cell_binding` and `CELL_BINDINGS` grep 0 at the landed view
    (`shared/hashing.py::_import_bindings` is an import's, no collision). The served field, the hook and the TS
    table take the same name (A13).
  - **The row's fields:**

    | Field | Type | What it holds |
    |---|---|---|
    | `name` | `str` | |
    | `source` | a `Literal` | `cell`, `grade`, `channel`, `row health`, `pipeline`, `turn`, `observation`, `connector`, `judge` |
    | `description` | `str` | |
    | `direction` | `Literal["high", "low"] \| None` | `None` for a binding no reader ranks |
    | `value_set` | `frozenset[float] \| None` | the values a binding takes where it takes only those |
    | `dial` | `DialKind \| None` | |
    | `primary` | `bool` | |
    | `suffix` | `bool` | the row names every binding ending in its `name` |

  - **Carried for b1b.** `dial` and `primary` ride `CellBinding` through b1a because their readers stand:
    - the dials (`compiler.py:400-461`);
    - the picker (`webapp/components/criterion/Criterion.tsx:128, :184, :337`, `webapp/lib/state/scoring-mask.ts:15`).

    b1b drops both with the dials and the picker. `direction` is the binding's, for good.
  - **The core rows: one row per name, 36 in all**, each with the source that binds it:
    - **`CELL_TERMS`' ten keep their facets** (`direction`, `description`, `dial`, `primary`) and their order. The
      dialable rows stay in `CELL_TERMS`' order: `spell_dials` and `dialsText` spell a dial set in it. Their
      `value_set`: `{0, 1}` on the three `row health` rows, `None` on the other seven (`fitness`'s range is its
      formula's, which b1b's walk derives).
      - `fitness`: `grade`;
      - `latency`, `unworked`, `cost`, `tokens`: `channel`;
      - `ground_truth_rank`: `cell` (it was in `CELL_BOUND_NAMES` too);
      - `target_prompt_chars`: `pipeline` (it was in `PIPELINE_BOUND_NAMES` too);
      - `errored`, `degraded`, `cached`: `row health` (they were `ROW_HEALTH_TERMS` too, `fitness_fold.py:81`).
    - **26 new rows,** each with `direction=None`, `dial=None`, `primary=False` and `value_set=None`. Its
      `description` is one line naming what binds it.
      - `cell` (6): `error`, `predicted`, `ground_truth`, `n_candidates`, `input_tokens`, `output_tokens`;
      - `pipeline` (16): `PIPELINE_BOUND_NAMES` (`compiler.py:277`) less `target_prompt_chars`;
      - `turn` (3): `n_turns`, `n_tool_calls`, and `_step_turns` with `suffix=True` (`TURN_STEP_SUFFIX`, as
        `NameOwner.suffix` held it);
      - `observation` (1): `retrieval_shortfall` (A11), with its evaluator's description.
  - **The module is literal rows.** It imports only `domain/scoring_spec` (`DialKind`) and `domain/scoring`
    (`TURN_STEP_SUFFIX`). It never imports `compiler.py`: domain → application fails `layering`.
  - **Refusals, naming both:**
    - **a name declared twice:** the table refuses it at import;
    - **a name a function row holds** (`EVAL_BUILTIN_NAMES`, `compiler.py:44`): `compiler.py` refuses a core row at
      import, and the assembly (A8) refuses a campaign row.

    The readers keep their code and assert their names against their source's rows:
    - `compiler.py:284-289`: the `cell` rows, and the `pipeline` rows equal `PIPELINE_KEYS` less the `cell` rows;
    - `fitness_fold.py:76-78`: the `row health` rows.
  - **Gone:** `CellTerm`, `CELL_TERMS`, `CELL_BOUND_NAMES` as a set of its own, and `CELL_TERM_META`. The modules
    `domain/cell_terms.py` and `application/scoring/evaluators.py` are deleted.
  - **Its piece is Pipelines** (`layering.py:247`, beside `scoring`, `scoring_spec`, `judges` and `connector`), never
    Runs. Its importers are mostly Pipelines: `compiler.py`, `connectors/{__init__, protocol}.py`,
    `draft_{campaign, patch}.py`, `pipeline_resolve.py` and `judges/registry.py`.
- **A8. One pure assembler builds a campaign's table.**
  - **`campaign_bindings(connector, observation_keys, judged, two_valued_observations)`** in `compiler.py`, where
    `campaign_terms` (`:249-251`) stood. `campaign_terms` goes. `judged` is the judges' rows, built by
    `judges/registry.py`, so `compiler.py` imports no registry.
  - **Its rows:**
    - `CELL_BINDINGS`;
    - its connector's `cell_bindings` (A8a);
    - its pipeline's observation keys: `value_set` `{0, 1}` where `two_valued_observations` names the key, else
      `None`;
    - its judges' rows: `value_set` is the judge's `to_score` values (`judges/registry.py:56-59`).
  - **A8a. A connector declares one table.** `Connector.cell_terms` (`connectors/protocol.py:279`) and
    `reported_keys` (`:284`) fold into `cell_bindings: tuple[CellBinding, ...]`. A reported key is a row with
    `source="connector"`, `direction=None` and `dial=None`. `cell_report_keys` (`:289-290`) reads its names.
    - `inner/spawn.py:488-489` and `domain/l4/proxies.py:86` declare `INNER_REPORTED_KEYS` as rows.
    - So a criterion naming `held_out_lift_se` is not newly refused. A reported key colliding with an observation
      key is still refused (`test_cell_namespace.py:120`'s fact), as a name declared twice.
    - The webapp reads only rows with a `dial` (`scoring-mask.ts::dialTerms`), so a reported key's row shows nowhere.
  - **Every caller, each a stated way:**
    - **`Resolution`** (`pipeline_resolve.py`): its connector, its chain's observation keys, its judges' rows and its
      `two_valued_observations`. `:661` reads it.
    - **The dial readers with no chain:** `mask/load.py:165`, `draft_patch.py:85` and the moved `lock_criterion` in
      `bench/node_context.py` (link 1). They pass their connector alone: no observation keys and no judges. A dial
      weighs only rows that carry a `dial`, and only the core and a connector declare one.
    - **The registration check** (`maintenance/landing.py:135-138`) passes each connector alone. A connector row a
      core row holds is refused, as `connector_name_refusals` refused it.
    - **`views/measurement_log.py:176`** holds no connector or chain. It calls `graded_scorer` as today and builds no
      table.
  - **What it replaces**, each by asking the table (a name declared twice is refused, naming both):
    - `NameOwner`, `cell_name_owners` and `bound_by`;
    - `connector_report_owner` and `connector_name_refusals`: the registration check at
      `maintenance/landing.py:135-138` (its import `:46`);
    - `campaign_owners` and `refuse_unowned_terms` (`pipeline_resolve.py:500-510`): a criterion name no row holds is
      refused as today;
    - `observation_key_refusals` (`initialization/wiring.py:79-80`);
    - `validate_campaign_evaluator`;
    - `misdeclared_connector_terms` (`connectors/__init__.py:53`): the anchored-dial-direction rule becomes the
      assembler's own check while dials stand;
    - `registry.py::two_valued_terms`.
  - **`compile_scorer` takes the two-valued names, not the table.** Its parameter `two_valued_terms`
    (`compiler.py:320`) is renamed `two_valued_names` (the probe's `two_valued_terms` goes). `graded_scorer` passes
    the judges' rows whose `value_set ⊆ {0, 1}`, with `two_valued_observations`.
  - `graded_scorer` keeps its `two_valued_observations` argument (A9). `views/measurement_log.py:176` keeps passing
    `frozenset()`.
- **A9. R23 is not b1a's.** The draw's reading stands, and the row rides with r23f as filed:
  - `Connector.two_valued_observations`;
  - `PartitionRecord.two_valued_observations`;
  - `Resolution.two_valued_observations`;
  - `wiring.py:269`'s live read.

  The mint lays no panel (`domain/records/run_wiring.py::MintLaid`: `free_tier_overlay` and `stamps` only), so no
  binding's range can be read off it. Name in your report that b1b's grade probe meets `two_valued_observations`.
- **A10. The judge's send.**
  - `SampleEvaluator` becomes `JudgeSend` (`name`, `compute`, `needs_labels` = `judge.needs_gold`) in
    `judges/registry.py`, with `materialize_sample_values`.
  - `build_evaluators` (`registry.py:70`) is renamed `judge_sends`. `tests/edges/dspy_child.py:126-133` holds a local
    list of that name, which is no collision.
  - `session.py::ScorerSetup.judges` (`:58`) becomes `judge_sends`; its one reader is `sample_measurement.py:516`.
  - `ScorerSetup`'s other names are b1b's.
- **A11. `retrieval_shortfall` is a binding the pipeline observes.** It lands where it lands today: on the built cell,
  after the schema's observations and before the judges' values (`sample_measurement.py:516-523`).
  - `compute_retrieval_shortfall_per_sample` reads the built cell's observations, so it never runs in
    `_observations`, which reads the wire dict.
  - It moves into `sample_measurement.py` as a plain function, called there where the schema has a limit node
    (`has_limit_node`, the evaluator's `requires`).
  - `materialize_sample_values` sends the judges alone. No filed byte moves.
- **A12. The base `fitness_fold.py::Evaluator` (`:170-177`) goes.** `RoundEvaluator` (`:180`) declares its own `name`,
  `description`, `direction`, `needs_labels` and `requires` until b1b folds it.
- **A13. Served.**
  - `pipeline_responses.py:163`'s `cell_terms: list[CellTerm]` becomes `cell_bindings: list[CellBinding]`: the
    connector's rows, reported keys included (A8a).
  - The webapp follows on the channel it reads today:
    - `useConnector.ts:95` `useCellTerms` becomes `useCellBindings`, read by `CandidatesPane.tsx:378`,
      `CandidatesToolbar.tsx:67`, `IngestConversation.tsx:253`, `PinMask.tsx:26` and `Criterion.tsx:24`;
    - `scoring-mask.ts:1-15` reads `CELL_BINDINGS` where it read `CELL_TERM_META`. `dialTerms` keeps filtering on
      `dial`, so the 26 new core rows show nowhere.
  - `scripts/build_ts_types.py:360-375` emits every registered `Worded`, so the table reaches `types.generated.ts` by
    regeneration.

## Symptoms at the landed view
Each is fixed in-chain where one edit in a file you own closes it; otherwise it is named with its root.
1. **The origin's Measured line serves the wrong level.** `measure.py:217-219` files the lock after
   `node_context.py:200-201` filed the origin's Measured line. So the ray serves the fitness mean where the close files
   the criterion: an earlier read of `potter/criteria` printed "C0 | 0.71" against 0.7714. Link 1 fixes it (A2, A3).
2. **`scoring.py:646` files a pre-lock `objective` equal to `fitness`, and `:456`/`:639` file 0.0 on an errored
   cell.** Link 1 makes both absent (A5); the step nulls the filed ones.
3. **The sample fold.** `SampleFoldRow.graded` is read by nothing, and the index is not refolded at the lock (A6).
4. **The two-valued reading** (`wiring.py:269`). Not yours: R23, named (A9).

## Census (no commit; it opens the report)
Recount each at `<BASE>`, with `X=(':!promptpotter/application/maintenance/steps.py' ':!tests/**/step_homes/**'
':!webapp/out/**' ':!docs/specs/roadmap.md' ':!docs/research/benchmarks.md')`.
1. **The probes below, at base.**
2. **The filed holders.** Run this on every leg store, every tracked step home and one copy of the desk home. Count:
   - `arm` lines in each of the three ledgers that hash `RECORDS` (`file_kinds.py:92`): `cycle ledger`,
     `draft ledger` and `workspace ledger`. The last two are expected 0;
   - the dials roots (§ The step, item 2): their ledgers, and the `sample_scored` lines the mend calls pre-lock;
   - of those, the roots halted before their lock (no `scoring_locked` line), split into:
     - forks whose cut falls past a lock;
     - the rest;
   - every fork cut while its parent's mend is pre-lock whose `start.config_overrides.scoring` is non-null. Such a
     start re-lays the block per key (a `per_cell`, the `score:F` lens, clears the dials). Expected 0. A fork cut
     past a lock is post-lock whatever it lays: it reads its root's lock (`pipeline_resolve.py`'s `root_lock`);
   - in a locked ledger, the origin's concluded round-0 `arm` lines filed before the lock, and how many of those
     have a round-0 `round_closed` (§ The step, item 3).

   Print the counts; any other holder of a shape you move is a stop, named.

## File set (every def changed and every holder; any other file is a cut)
- **L1:**
  - `application/bench/node_context.py` (`measure_reference`; the lock's body; its `ArmRecord`s `:189`, `:201`);
  - `application/origin.py` (`lock_criterion` deleted);
  - `application/runner/measure.py` (`:12`, `:216-219`; its `ArmRecord`s `:305`, `:353`, `:357`);
  - `application/runner/round.py:313` (its `ArmRecord`);
  - `domain/records/rounds.py` (`ArmRecord`, and its validator);
  - `domain/narration.py` (`_arm`, and the stated fold);
  - `domain/fitness_fold.py::_graded`;
  - `domain/scoring.py` (`Scorer.objective`'s type; `Scorer.grade` and `GradedCell.of` on an errored cell, A5);
  - `tests/rules/test_narration.py:19` (its `ArmRecord`);
  - `tests/rules/test_bench.py:53-57` (its `SampleFoldRow(graded=[])`);
  - `domain/scoring_spec.py::ScoringSpec`;
  - `application/scoring/formula/compiler.py` (`compile_scorer`, `split_scoring_block`, and the `:393` comment);
  - `application/pipeline_resolve.py::graded_scorer`;
  - `infrastructure/store/archive_queries.py::SampleFoldRow`;
  - `application/intelligence/indexes/sample.py` (`_fold_population`, `refresh`);
  - `tests/factories.py:262` (its `compile_scorer` call);
  - `docs/concepts/scoring-and-memory.md:155` (it cites `origin.py::lock_criterion`);
  - `maintenance/steps.py` (the tail `Step`).
- **L2:**
  - **Package:**
    - `domain/cell_bindings.py` (new);
    - `domain/cell_terms.py` (deleted) and `application/scoring/evaluators.py` (deleted);
    - `domain/fitness_fold.py` (`:9`, `:76-81`, `:170-186`);
    - `domain/l4/proxies.py` (`:10`, `:53-58`, `:86`, `:116`);
    - `domain/scoring.py:46` (a comment);
    - `shared/composite.py:20` (a docstring);
    - `application/bench/node_context.py` (the moved `campaign_terms` call, A8);
    - `application/datasets/{draft_campaign (:11, :76-77), draft_patch (:21, :28, :85, :178)}.py`;
    - `application/initialization/wiring.py` (`:28`, `:79-80`);
    - `application/inner/spawn.py` (`:57`, `:488-489`);
    - `application/maintenance/landing.py` (`:46`, `:135-138`);
    - `application/mask/load.py` (`:14`, `:26`, `:40`, `:165`);
    - `application/pipeline_resolve.py` (`:34-36`, `:47`, `:451-461`, `:495`, `:500-510`, `:661`);
    - `application/pipeline_responses.py` (`:37`, `:163`);
    - `application/scoring/formula/compiler.py` (`:21`, `:115`, `:249-251`, `:277-289`, `:314-344`, `:400-461`'s term
      type);
    - `application/scoring/judges/registry.py`;
    - `application/scoring/sample_measurement.py` (`:13`, `:516`, `_observations`);
    - `application/session.py` (`:15-16`, `:50-70`);
    - `connectors/{__init__ (:7, :53), protocol (:11, :279-290)}.py`.
  - **Docs:**
    - `connectors/CLAUDE.md:34` (its probe and owner sentence);
    - `application/CLAUDE.md:9` (`scoring/{…evaluators…}.py`);
    - `application/scoring/judges/CLAUDE.md:7` (one `Evaluator` per term, refused by owner: now one `JudgeSend` per
      binding, refused as a name declared twice) and `:14`;
    - `docs/developer/stable-api.md:37`.
  - **Tests:**
    - `tests/edges/test_cell_namespace.py` (deleted);
    - `tests/factories.py:260-262`;
    - `tests/rules/test_scoring_formula.py` (`:20`, `:23`, `:254`, `:290`).
  - **Webapp:**
    - `components/candidates/{CandidatesPane, CandidatesToolbar}.tsx`;
    - `components/criterion/Criterion.tsx`;
    - `components/ingest/IngestConversation.tsx`;
    - `components/searchpoint/PinMask.tsx`;
    - `lib/hooks/useConnector.ts`;
    - `lib/state/scoring-mask.ts`.
  - **The holdout re-point:** `scripts/gatehouse/layering.py`. At `:62`, `"evaluators.py"` goes; at `:247`,
    `"cell_bindings"` joins Pipelines' `domain/` modules; at `:269`, `"cell_terms"` goes.
- **Generated, by their scripts:**
  - `landing_key.json` and `data-root.generated.json`;
  - `openapi.generated.json` and `types.generated.ts`;
  - `served_contract.py`;
  - `BASELINE`.
- **Read, never edited:** `maintenance/{landing (but `:46`, `:135-138`), migration}.py`,
  `infrastructure/data_root.py` (`:340` hashes `SampleFoldRow`), `views/measurement_log.py` and
  `optimizer_manifest.py`.

## Link 1 [L]. The read that closes `origin` states its fold; a level over a column no row holds is `None`
**Probes** (print before and after):

| Check | Before | After |
|---|---|---|
| `git grep -c "lock_criterion" -- promptpotter/application/runner/measure.py` | 2 | nothing |
| `git grep -c "def lock_criterion" -- promptpotter/application/origin.py` | 1 | nothing |
| `git grep -c "graded: list\[tuple\[str, float, str\]\]" -- promptpotter/infrastructure/store/archive_queries.py` | 1 | nothing |
| `git grep -c "fold: ScoreSummary" -- promptpotter/domain/records/rounds.py` | nothing | 1 |
| `git grep -c "objective = read.fitness if self.objective is None" -- promptpotter/domain/scoring.py` | 1 | 1 |

**The printed throwaway** runs on the `potter/criteria` leg at base and at this commit. The leg runs each campaign's
origin only (`run_criteria`, `scripts/offline_run.py:1854-1855`). Print:
- C0's Measured line's level, **live** (`served.json`'s ray) and **cold**: a fresh process over the leg's ledger with
  the fold cache dropped (`served_reads`, `offline_run.py:3350`). It moves from the fitness mean to the close's level,
  and live equals cold.
- round 0's `sample_scored` lines with and without `objective`: each pre-lock line goes without;
- the record types around the lock: the lock now comes before the Measured record;
- every decision of the leg: unmoved.

**Stop-ifs:**
- `potter/criteria`'s decisions move: stop, naming the decision.
- Any other leg's derived files move by anything but an `arm` line's `"fold": null`.
- Any leg's count of scored cells moves (`walked`, `total`, coverage or `cells` under `--against`).
- A seat read past round 0 locks on any leg (A1), or the closer needs a caller flag: stop, naming the caller.
- `objective` is read before the lock by a reader A4 does not cover: stop, naming it.
- **The proof stops at round 0.** No leg resumes or cold-reads a dials campaign past its origin. Say so in the report;
  it is no stop.

**Keys:**
- **L moves, in four expected parts:**
  - `archive sample_fold`;
  - `cycle ledger`, `draft ledger` and `workspace ledger`: all three hash one `RECORDS` union (`file_kinds.py:92`),
    and the last ten key commits moved them together.

  The step is born here (§ The step).
- **Behaviour keys, the estimator and `--digests`:** unmoved. No member or toolkit file changes, and a move is a stop.
- **SC:** unmoved (`ArmRecord` is no served shape); a move is a stop, named.

## Link 2 [SC]. The Record is one table of cell bindings; a judge declares a row
**Probe:**
```
P='NameOwner|cell_name_owners|\bbound_by\(|connector_report_owner|connector_name_refusals|campaign_owners|refuse_unowned_terms|observation_key_refusals|validate_campaign_evaluator|two_valued_terms|_SAMPLE_EVALUATORS|CELL_TERM_META|CellTerm|CELL_TERMS|cell_terms|cellTerms|CELL_BOUND_NAMES|misdeclared_connector_terms|SampleEvaluator|build_evaluators|scoring\.evaluators|class Evaluator:|campaign_terms|reported_keys'
git grep -hcE "$P" -- promptpotter scripts tests webapp docs "${X[@]}" | awk '{s+=$1} END {print s}'
```

| Check | Before | After |
|---|---|---|
| `$P` above, lines / files | 201 / 37 on the landed view, before link 1 moves `origin.py`'s call into `node_context.py`; recount at your link-1 tip | 0 / 0 |
| `git ls-files promptpotter/application/scoring/evaluators.py promptpotter/domain/cell_terms.py tests/edges/test_cell_namespace.py \| wc -l` | 3 | 0 |
| `git grep -c "class JudgeSend" -- promptpotter/application/scoring/judges/registry.py` | nothing | 1 |
| `git grep -c "retrieval_shortfall" -- promptpotter/application/scoring/sample_measurement.py` | nothing | ≥ 1 |
| `git grep -c "two_valued_observations=session" -- promptpotter/application/initialization/wiring.py` | 1 | 1 (R23 stands) |

- **`Scorer` still compiles.** The dial readers read `campaign_bindings` where they read `campaign_terms`
  (`compiler.py:249-251`). `compile_scorer` takes `two_valued_names`. `cell_namespace` (`:254`) keeps binding
  values.
- **The printed throwaway:**
  - for every leg's `Scorer`, `two_valued` and `fitness_unit` read the same at base and here;
  - every connector's names accepted and refused (criterion names, reported keys, observation-key collisions) read
    the same at base and here.

**Stop-ifs:**
- A name two sources declare at base, beyond the five A7 names: print it. The table must refuse it, never pick.
- A judge-path edit beyond A10.
- A `PipelineData` field must change.
- A leg's decisions, requests or derived files move.
- A webapp reader shows a row with no `dial`: stop, naming it.

**Keys:**
- **L:** expected unmoved (no filed shape moves). If `build_specs.py` moves the key, the one `Step`'s to-key
  regenerates; name each moved part. A part no translator covers is a stop.
- **Behaviour keys, the estimator and `--digests`:** unmoved; a move is a stop.
- **SC moves:** the served `cell_bindings` table and the pipeline answer's `cell_bindings`. Print `SERVED_CONTRACT`
  from → to.

## The step (one `Step` at `STEPS`' tail; b1b appends its own)
- **From:** `97b955c4ff64ee9a`, or the tail to-key at your base.
- **To:** the key your tip regenerates.
- **Its `why`:** "b1a: the read that closes the origin states its fold; a pending criterion files no objective".
- **Pure.** It holds its own literals. It imports nothing beyond r18f's four (`migration`, `store/io`, `shared/clock`,
  `shared/hashing`; `application/CLAUDE.md`'s probes hold it). A second walk counts nothing.
- **What it translates,** with each count in `tree.did`. One mend over every cycle ledger (`_LEDGER`, `steps.py:1920`)
  through `_mend_ledgers` (`:144`). Its `start(ledger)` reads the whole ledger first; a fork's mend is its parent's
  at the cut (`_Mend.forked`).
  1. **Every `arm` line** gains `"fold": null`, except item 3's.
  2. **Pre-lock lines lose their `objective`.** The mend is pre-lock in two cases:
     - from the root's `cycle_minted` line, where its campaign declares `dials`;
     - in a fork whose parent's mend was pre-lock at the cut.

     It stays pre-lock until a `scoring_locked` line. While it is pre-lock, each `sample_scored` line has its
     grade's `objective` set to `null`, an errored cell's 0.0 included.
     - **Where a root declares dials:** its campaign dir's `campaign.json` (`CampaignLayout.manifest`,
       `layout.py:215`) lays a `scoring` mapping holding `dials`. It sits in `declaration.spec.loop` or
       `declaration.spec.environment.target`, the two layers `authored.py::_effective_fold` lays.
       - `defaults.yaml` declares no dials, and no tracked step home declares any.
       - A fork cut while its parent's mend is pre-lock, whose `start.config_overrides.scoring` is non-null, is a
         stop, named (census expects 0): it may clear the dials on its own line.
     - So a dials root halted before its lock (a stop or pause in the walk, `node_context.py:194-195`) is nulled to
       its end.
  3. **An old closer takes its fold.** In a locked ledger, take the origin's concluded round-0 `arm` line filed
     before the `scoring_locked` line (the old order). It takes round 0's last `round_closed.folds[<origin arm>]`
     from the same ledger as its `fold`: the same rows, under the same locked scorer.
     - Where round 0 never closed, it files `null`, counted as a drop.
     - Without this, an old C0 line loses its level.
- **What the landing drops itself:** a sample-fold row that no longer validates (`archive sample_fold`, a cache, at
  `landing.py:436`).
- **The moved parts are its checklist.** At each link, print `landing_key.json`'s moved parts. A moved part the step
  neither translates nor names is a stop, named.
  - `archive sample_fold` is named as a cache.
  - `draft ledger` and `workspace ledger` are named with nothing to translate: census item 2 counts their `arm`
    lines at 0.

## Tests
- **Deleted whole:** `tests/edges/test_cell_namespace.py` (link 2). Its one test (`:138`) holds the owners' refusal at
  every door; the table's import-time refusal holds it now (A7, A8).
- **Re-pointed by name:**
  - `tests/rules/test_scoring_formula.py`: its imports `:20` and `:23`, `:254`'s `CELL_TERMS`, `:255`'s
    `campaign_terms` and `:290`'s `two_valued_terms`. Every test keeps its fact.
  - `tests/factories.py:260-262` (`two_valued_names`).
  - Link 1: `tests/rules/test_narration.py:19` passes `fold=None`; `tests/rules/test_bench.py:53-57` drops
    `graded=[]`.
- No other test moves. `tests/edges/test_landing_steps.py` walks your `Step` from the old homes: leave it unless an
  assertion after the walk names a shape you move.

## Surface ledger
Re-read `BASELINE` at your base: r21d2 moved it.
- **No row rises, at either link.** A rise stops the link, named.
- **Expected to fall at link 2:**
  - `package_lines`: two modules deleted;
  - `test_files`: by one;
  - `test_lines` and `test_facts`;
  - `piece_edges`, by 7: the six Pipelines imports of `domain/cell_terms.py` (`draft_campaign`, `draft_patch`,
    `evaluators`, `compiler`, `connectors/__init__`, `connectors/protocol`) and `evaluators.py → fitness_fold.py`.
    `pieces()` reads 384 on the landed view I read, so 377. Re-read it at base.
- **Expected flat:**
  - `p_record`: `ArmRecord` gains a field, not a kind;
  - `class_names_twice`, `reexport_shims`.

  Edit `BASELINE` down to each fall, with its reason in the commit body.

## Report (`report.md` on `out/b1a-report`)
`common.md`'s report, with this checklist first. Mark each item `TAKEN` with its number, or `STOPPED: <the stop-if>`:
- the base sha, each WAITS-ON, and the census counts;
- each link: its probes before and after, its throwaway's prints, and the landing key's moved parts;
- the tip:
  - `--against <BASE>` per leg (decisions, requests, derived);
  - `--digests` at base and tip;
  - `behaviour_keys.json` unmoved;
  - the landing key and `SERVED_CONTRACT` from → to;
  - the diff by file.

**Appendices:**
- **CHANGELOG lines** (a user's view):
  - "an origin graded under dials shows its locked level from its first line";
  - "a connector declares every key its cells bind in one table".
- **For b1b:**
  - `arm.fold` is a filed fold;
  - `CellBinding.dial` and `primary` wait for b1b's drop;
  - "term" survives your tip in `Scorer.terms`, `FoldBasis.terms`, `ScoreSummary.fitness_terms` and
    `ScoringTermMissingError`;
  - the sample fold reads `hit` but keys on the whole scorer id, so it refolds at every lock for nothing;
  - the grade probe meets `two_valued_observations` (R23's).
- **Symptoms:** `file:line`, symptom, suspected root.

**For the lead, not the runner:** ev1's report gates b1a's landing, never its build.
