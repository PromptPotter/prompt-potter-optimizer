# e1: an optimizer elects on a named part, and its gate and its race read texts of the campaign's evaluator

**ROOT: the evaluator root, its election half.** "A campaign's evaluator is one map of named expressions over the run's
record. Every number a reader ranks, cuts or reports on is **a named part, or the text of the one knob that reads it**;
a text two readers need is a campaign part. Every key reads the closure ids of the parts its reader names, and nothing
else." Chains b1b and b1b2, landed under you ("b1b" below), made the grade, the arm fold and the keys read named parts.
GEPA's gate still holds its own mean difference, CAPO's race a length-charged score and a paired t, LEVI two hard-coded
features, and each elects on one of two fixed words. E1 gives each its text or its part, read through one contract:
- **Link 1 [L, T, B, P, SC]:** the language reads a round, and the gate is a list of stage texts (GEPA).
- **Link 2 [L, T, B, P, SC]:** CAPO's race reads its statistic's text, and its length divisor is read off the line.
- **Link 3 [L, T, B, P, SC]:** the elected number is a named part, LEVI's descriptors are texts, and the second table of
  column words goes.

**Rows it dissolves** (the report carries the ledger hunk; the ledger may not hold the first two yet):
- "An optimizer elects on one of two fixed columns" (link 3).
- "A peer's gate holds its own statistic" (links 1 and 2).
- R29, "a crossed leg's decisions move on a treatment move of a knob it never reads", if Census 1 reads UNMOVED.

**What it leaves** (never yours):
- the crown's knob and statistic, `adopted` and `rivals` as references, the field scope, `PBestTest` and the ruler's
  column (chain e2). No `wins` or `losses` row lands here;
- `OwnLevel`'s two columns, `BENCH_COLUMNS`, `scoreboard_rank_key` and the printers of the word `composite` (C1);
- the `validation` selection (r22g adds one row to E1's table and edits no rule of it); the judge as a part (B2);
- **no `direction` field lands, here or later.** Every reader ranks high, and a lower-is-better value is turned in its
  text. Delete any sentence at your base that promises it.

## House rules
**Model: Opus. Three links, in order. Each pushes green on `wip/e1`.**

**BASE: `<BASE>`** = B1 as committed: `df33c3038` on `origin/land/b1` (b1b2 and b1b3), which becomes
`origin/release/next`'s tip once its gate is green. Take that tip, with r19e above it if r19e has landed, and record its
sha after a fresh fetch. At `df33c3038` the r19e row of WAITS-ON still prints 2. **Defs were read at `8044062e3`**
(b1b2's start); b1b2 renames some after that (`Scorer` → `Evaluator`, `ROW_GRADES` → `graded_parts`, `Session.scoring` →
`Session.evaluator_setup`). E5's reach was read again at `df33c3038` (`e1-reader-design.md`). **Cite defs; recount
every line and count at your base.** A file in an earlier link's set is yours at a later link.

`briefs/common.md` binds you; where this brief differs, this brief wins. **It differs:**
1. **No new test function, no designed red.** A link proves itself by its probes, its printed throwaway (never
   committed), `gate.py --changed`, and `gate.py --only equals-main --against <BASE>` read by rule 3. The last builds
   the base's legs itself. A red at base stops you, named.
2. **E1 needs no knob hunk of the holdout.** `scripts/offline_run.py::SCALED` lays no knob E1 removes, adds or retypes.
   Beside a renamed def, re-point a call whose signature E9 changes.
3. **A moved choice is a stop; a print or a name a decision here commands is not.** This rule reads every stop-if below.
   - **A choice:** which arm is elected, adopted, crowned, cut, kept or locked; an order; a round's ending or a stop
     reason; a score, level, lift, band, p or θ value; a scored, walked or degraded count; which call or cell is sent.
   - **A print or a name:** a key's name, an id, a unit word, a formula's text, a label.
   - `equals-main` is red on both and cuts its lines short, so never judge by its colour. Read both sides' `trace.json`
     and `requests/` out of the leg store, take out the accepted paths whatever their value, and compare the rest:
     equal, or you stop. A move no decision here commands is a stop. Report each accepted path with its E-number. (A
     dropped hash renumbers later `<hash N>` labels: take the paths out first.) What an earlier link accepts stays
     accepted.
   - **E1 moves no closure id, no evaluator id and no measurand.** 47 traces, potter's own and the `controlled` legs
     with a potter arm, file both in a `round_winner`. A move there is a stop.
   - No request moves on any leg, at any link. Every link's derived files may move, and so may a digest or a behaviour
     key its **Keys** name.

**NOT LANDED** (on `origin/release/next`; otherwise say so and stop):
`git grep -c "DisplayMetric = Literal" origin/release/next -- promptpotter/domain/arm_reading.py` prints 1.

**WAITS-ON** (at `<BASE>`; any false: stop, build nothing, say which; run `\|` as `|`):

| Guard | Check | Must print |
|---|---|---|
| b1b2's selections | `git grep -c "ROW_SELECTIONS" <BASE> -- promptpotter/domain/evaluator.py` | ≥ 1 |
| b1b2's part knob | `git grep -l "graded_parts" <BASE> -- promptpotter/domain/campaign_config.py promptpotter/assets \| wc -l` | ≥ 2 |
| the old scorer is gone | `git grep -lE "^class Scorer\b\|ROW_GRADES\|scoring_revisions" <BASE> -- promptpotter ':!promptpotter/application/maintenance/steps.py' \| wc -l` | 0 |
| b1b2's facts per part | `git grep -l "class EvaluatorFacts" <BASE> -- promptpotter/domain \| wc -l` | 1 |
| b1b3's one bind of `rows=origin` | `git grep -c "def over_origin" <BASE> -- promptpotter/application/pipeline_resolve.py` | 1 |
| r19e: a resume compares no digest of the round before it | `git grep -c "round_document_digest" <BASE> -- promptpotter/application/bench/node_context.py` | nothing |
| the tail | `steps.py::STEPS` holds a `Step` whose `why` starts `b1b:`, and its last `Step`'s to-key equals `landing_key.json`'s `key` | true |

- **Print at base:** `landing_key.json`'s `key`, `SERVED_CONTRACT`, `behaviour_keys.json`, `BASELINE`,
  `offline_run.py --digests`.
- **BASE green:** `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q`.
- **A FRESH BUILD:** `git checkout -B arc/e1 <BASE>`; if `origin/wip/e1` exists, continue from it. No xdist, no WSL
  gate.
- **Each link ends with** its probes, its throwaway, `gate.py --changed` green, and one commit whose body names `e1`,
  the link, every holdout re-point and every `BASELINE` edit with its reason; then a push.
- r19e lands before you, in `bench/{resume, node_context, cycle}.py`, `runner/round.py`, `domain/{round, cycle_state}.py` and
  `views/render/export.py`, all in your sets: read its commit first.

**Where the landed tree contradicts a decision below, stop on the green prefix and name the def; never redesign.**

## Settled by the lead
1. **CAPO's length penalty is no number field:** it is the 0.05 inside the text of `paired_t.beaten_on`.
2. **GEPA's gate loses its `bar` switch and its thresholds** for one text per stage, so one cascade holds both kinds.
3. **A cut arm's line shows the difference to its parent, not the two means.** Both stay on the arms' own rows.
4. **The elected number is a visible knob on CAPO, GEPA and LEVI**, out of `main`: changing it departs from the paper.
5. **A campaign that names its own part for a role restates the peer's shipped texts.** The refusal prints the lines.

## Shared with B2
B2 may land before or after you; the second rebases, and re-chains its step. Outside the last column a def of the other
chain is not yours: touch none. If B2 landed an edit in a def of your column, stop and name it.

| File | E1's defs | B2's defs | Both edit |
|---|---|---|---|
| `domain/evaluator.py` | `RowSelection`, `ROW_SELECTIONS`, `PartText`, `PartReading`, `BoundValue` (moved in) | `closure_id`; the sending parts, `asks`, the calls; `class Evaluator`'s members | none: E5's reads are `CompiledExpression`'s, so E1 adds no member to `class Evaluator` |
| `domain/campaign_config.py` | `display_metric`'s type; its `BoundValue` import | `_Formula`'s cap, `CampaignConfig.judges` | none |
| `domain/scoring.py` | `PipelineData.carried_nothing` | the cold keys' rename, `PipelineData.judge_readings` | none |
| `scoring/formula/functions.py`, `matchers.py` | `PAIR_ROWS` | `Function.sends`, J6's block | `matchers.py::FUNCTIONS`, each joining a block |
| `scoring/formula/compiler.py` | the pair scope, `over=` (`_terms`, `_aggregates`, `_rows_scoped`, `_refuse_shape`), a knob text's compile, `CompiledExpression.{cells, read}` (E5) | `_range`, `_cell_reader`, `evaluator_of` | `validate_ast`, `compile_evaluator` |
| `scoring/paired.py` | `_Reader` (goes), `_values` (new), `read_arms` (E5) | every other def | `RoundPairs.read`: B2 its `unscored` count (J14, asking `measurand.parts`), E1 its values maps |
| `evidence/read.py` | `_score_cells` (goes), `_reading_row`, `_winner_chain`, `_winner_chain_point`, `_read_subject` (E5) | every other def | `subject_evidence`: B2 its rows, E1 its `available` and `resolve_metric` lines |
| `scoring/sample_measurement.py` | `_error_result`, `_failed_row`, `_candidate_and_sample_facts` | the judge call at the tail of `measure_sample` | `measure_sample` |
| `application/pipeline_resolve.py` | `Resolution.proven_evaluator`; its `BoundValue` import | `filed_evaluator`, `Resolution.{grading, bindings, routes, evaluator}` | none |
| `application/optimizer_manifest.py` | `treatment`, `elects_on`, the walk over the knobs | the judge import, `ManifestSelection.model_calls` | none |
| `domain/dashboard_fold.py` | `elects_on` | the `LLMCallProgressRecord.inner` read | none |
| `initialization/{wiring, mint}.py`, `maintenance/landing.py` | `declare_run_wiring`; the calls of `treatment` | the judge instrument, `identity_layer`; the judge registry | none |
| `docs/methods/candidate-elimination.md` | the CAPO, GEPA and LEVI sections | its lines on judges | none |
| `maintenance/steps.py` | your `Step` and its helpers | its `Step` | the tail of `STEPS` |
| `scripts/offline_run.py` | `digests` (its `treatment` call, E9) | the judge legs: `SHIPPED_JUDGES`, the `JudgeSpec` and `scoring.judges` imports (its holdout) | none |

- **`BASELINE` and the generated files** (`landing_key.json`, `types.generated.ts`, `openapi.generated.json`,
  `behaviour_keys.json`, `estimator_corpus.json`) are regenerated by each chain from its own tree, never merged: the
  second to land regenerates them after its rebase.
- `row_diagnostics.py::cell_feedback` is B2's. **A text that calls a sending row is refused in one place, the compile:**
  B2's J19 refuses it there by name, as it refuses a lens. A knob's text compiles through it; E1 builds no second
  refusal (E8).

## What E1 decides (final)

### The language reads a round (link 1; `initial` and `rival` at link 2)
- **E1. Three selections join `origin`.** `domain/evaluator.py::RowSelection` gains two columns: `written`, `rows=`
  (whose cells an aggregate reads) or `over=` (the reference a pair is read against); and `closed`, true for `origin`
  alone.

  | Name | Written | Its rows |
  |---|---|---|
  | `parent` | `over=` | the cells this round filed for the arm's one lineage parent |
  | `initial` | `rows=` | the cells of E13 |
  | `rival` | `over=` | the cells one other arm of the race has walked |

  - A campaign part reads closed selections, a knob's text the rest; the other way round is refused, by `closed`, never
    by a selection's name. A knob's text that needs an aggregate over `origin` names the part that holds it.
  - An aggregate reads the rows on which its argument is present. With neither keyword it reads its reader's rows, as at
    base: a gate's are the cells the arm has walked, LEVI's descriptors' the arm's cells on the proxy.
- **E2. An optimizer's number is the text of the knob that reads it,** at `optimization.nodes.<node>.config.<knob>`. The
  campaign's one `Evaluator` compiles it, and it may name the campaign's parts. It is in no grade, level, facts or
  evaluator id. (So two arms of one head-to-head may differ in it: `RunSpec.shared_part` holds the campaign's map
  whole.)
- **E3. `over=` and the pair scope.** `compiler.py::{validate_ast, _terms, _aggregates, _rows_scoped, _refuse_shape}`
  take `over=<reference>` as they take `rows=`: its value names a selection and goes in neither `names` nor `calls`.
  `_aggregates` keys by selection, so `rows=initial` is neither in `Evaluator.pending` nor an `evaluator_bound` value.
  Such a row reads two arms on the cells both hold, in the order of the arm under read, and its text has **pair
  scope**. A name that is no `over=` row, or a missing `over=` on a row that needs one, is refused at compile.
- **E4. Two function rows, in one new block `functions.py::PAIR_ROWS`**, joined to the table in
  `matchers.py::FUNCTIONS`:
  - `lift(x, over=)` (link 1) is the arm's mean of `x` minus the reference's, over the shared cells. In floating point
    `a > b` and `a - b > 0` are one verdict, which a mean of per-cell differences does not promise. This is the one
    definition of `lift`; the crown takes it in chain e2.
  - `outscored_p(x, over=)` (link 2) is `paired_mean_t([reference], [arm], tail="greater")[3]`, the one-sided p that the
    reference scores above the arm.
  - Each states its `answers` (b1b3's bounds): `outscored_p` `unit_interval`; `lift` the difference of its argument's
    hull.
  - `lift` over no shared cell, and `outscored_p` over fewer than two, raise `BindingAbsentError`: absent, never 0.
  - `max(x, rows=initial)` needs no new row: `max` is a series row at base.
- **E5. Reading a knob's text.** A read needs only the sheet; a proof needs the `Evaluator`. Every name a text
  reads is already filed on the sheet the reader holds. A part is in `Grade.parts`, which files every cell-scope part.
  A binding is in the cell's facts, a rows fold is in `PartFacts`, and the closure ids are in `sheet.evaluator`.
  - **The reads belong to the text's one parsed record**, `compiler.py::CompiledExpression`, beside `evaluate`. Each
    takes the reader's rows and, by name as sheets, the rows of every selection the text names; a name not handed is
    absent.
    - `read(rows, …) -> PartReading{value: float | None, terms: {<aggregate's canonical text>: BoundValue}}`.
    - `cells(rows, …) -> {cell key: value}`, over each standing cell, for any cell-scope text. A text that answers a map
      is refused before any cell; a cell on which the text raises reads absent.
  - **A cell's names are `domain/fitness_fold.py::filed_record(cell, nodes)`**:
    `{**cell_record(facts, _rank(grade), nodes), **grade.parts}`. This is `arm_fold`'s inner `bound` lifted out, and
    `arm_fold` calls it with its chain's nodes. A text passes none, so `cache_hit` and `node_rankings` are absent to it,
    and E8 refuses a knob's text naming either ("name a part that reads it"). Live, replay and evidence reads then read
    one namespace, whichever chain a subject ran.
  - **No holder carries an `Evaluator` to a reader**: `CellSheet` (its `EvaluatorFacts` stay what a filed sheet
    holds), `MemberRows`, `RoundPairs` and `ReplayContext` gain none. A text is parsed by `compile_expression` (cached).
    It is proven where it enters: by E8's walk, or by `resolve_metric` against `grader.evaluator`.
  - **A decided print, never a stop:** an errored row binds only `on_error` names (`fitness_fold.py::cell_record`'s
    tail). So a connector's `cell_report` keys (`rounds`, `final_lift`, `peak_lift`, `round_budget`) read absent on it:
    unknown, never a zero. Every core channel except `ground_truth_rank` is `on_error`, and no errored row carries that
    one. The throwaway prints each compare metric that loses a cell this way. Whether a halted L4 seed cell
    (`HALTED`, charged) files `rounds` or `final_lift` is unverified; print it.
  - **A term is `domain/records/run_wiring.py::BoundValue`** (`value`, `n: int | None`), the shape `evaluator_bound`
    files; its docstring widens beyond `rows=origin`. It moves down into `domain/evaluator.py`, and its importers
    (`run_wiring.py`, `campaign_config.py`, `pipeline_resolve.py`) import it there: the other way is a cycle (`run_wiring` → `run_phase` →
    `phase_acts` → `evaluator`). Its `value` is never null, so an absent term is left out.
  - **A name that is a campaign part reads that part's filed value on the cell** and never re-evaluates its text. A
    binding's name reads the cell's filed binding. So on a charged errored cell they read the role part's `lo`, as
    `cell_objectives` and `CapoObjective.of` read 0.0 there today.
  - Over rows scope, `read` folds a rows-scope part as `arm_fold` does, by its `PartFacts.rows_fold`. At
    `df33c3038` that is `fitness_fold.py:288-291`. Lift that branch beside `filed_record`, so `arm_fold` and `read` call
    one def. Never call `arm_fold` or `level_of` themselves.
  - A value is absent where any aggregate it needs is absent. Nothing absent becomes 0.
  - **The channel measurands read through them** (b1b3 hands them here); one reader of a text.
    - `paired.py::_Reader` and `read.py::_score_cells` go.
    - `RoundPairs.read` and `read_arms` read `paired.py::_values(measurand, member.sheet)`. A GRADE measurand stays a
      lookup of its role's filed part, with no parse (`NO_CELLS` names its part `-`). Any other measurand is
      `cells` of its text. `shared` is the held ∩ held.
    - `_reading_row` and `_winner_chain(_point)` read `compiled.cells(<point>.sheet)`; `_read_subject` tests
      `bool(sheet)`, as `_answers` does.
    - `comparison.py::metric_measurand` takes `resolve_metric`'s `CompiledExpression` (no second compile) and pins
      every part its `names` hold.
    - `cell_channels_of` loses `fitness=`. The compare namespace (`subject_evidence`'s `available`, `compile_metric`,
      `catalogue_for`) is the core channels and the grader's parts, and the Fitness row names `graded_parts.fitness`.
      `cell_channels` stays for `_cell_means` and `available`'s channels.
    - **Served values move** (SC's values, no shape). The compare read's cells key by `GradedCell.key`, where today
      they key by each `query` with its rows meaned. `MetricReading.namespace` lists parts, and `fitness` names the part
      of that name. A non-finite cell reads absent, where `_Reader` raised.
  - **Optional prototype, $0:** `briefs/e1-reader-prototype.patch` against `df33c3038`. It holds `filed_record`,
    `CompiledExpression.cells` and `_values` for `_Reader`, and its throwaway reads base and new alike on GRADE,
    `fitness - 0.05*…`, `latency` and `NO_CELLS`. Its design and facts are in
    `briefs/e1-reader-design.md`.

### Where an optimizer's texts live
- **E6. A manifest ships each text as the knob's value** (links 1, 2 and 3 in turn):
  ```yaml
  minibatch_gate: {stages: ["lift(objective, over=parent) > 0"]}        # gepa
  paired_t:                                                             # capo
    beaten_on: "outscored_p(fitness - 0.05 * target_prompt_chars / max(target_prompt_chars, rows=initial), over=rival)"
  map_elites: {descriptors: ["average(target_prompt_chars)", objective]}  # levi
  ```
  - Each sits in its row's `config` and keeps the paper's citation. Keep the operand order of `beaten_on`'s score: it is
    `CapoObjective.of`'s. A list is laid whole, as every list knob is.
  - Every door that carries a node knob carries it: an edit, a mint, a head-to-head arm, a fork's delta, a panel's
    `inner_nodes`, the setup form. `manifest_laid` files it under `knobs.` already.
  - **Two defects of the arm grammar close here**, both in `application/path_patch.py`. `_KNOB_COMMA` splits an arm
    inside a quoted text at `,over=`: a comma inside quotes or brackets splits nothing. `arm_spec` prints a node's
    string knob bare, which its own grammar refuses: a node knob is printed as JSON.
- **E7. A knob that holds a text says what it accepts.** Its annotation carries one marker,
  `domain/evaluator.py::PartText`, beside its `Knob`: the scopes, the references, and whether the value is a flag
  (its `Range` is `binary`, `functions.py::Range.binary`), a number or a probability. `elects_on` alone takes a bare name of a campaign part.
  **One walk over the selected optimizer's knobs reads the marker** for E8 and E9; no member checks its own knob.
- **E8. Refusals, each naming the knob, its text and the line to state.** The walk runs in
  `Resolution.proven_evaluator`, which a launch's bind and a draft's patch ask; the patch asks it for an `optimization`
  edit too. So a filed draft always renders, and a read that only grades never runs it. Refused:
  - a text that does not compile, names what the campaign's table does not hold, or does not fit its marker. The
    defaults' map no longer writes `objective` or `hit`: a part `compiler.py::_with_own_parts` implies where
    `graded_parts` names it counts as held;
  - a text reading `parent` where no proposer's `parent_read` is above 0, `initial` where the manifest has no
    `initial_population`, or `rival` outside the race's own knob. No new class field;
  - a shipped text, or a shipped `elects_on`, that names `fitness` or `objective` where the campaign's `graded_parts`
    gives that role to another part. Else the gate would silently test a part nobody grades on. The refusal prints the
    exact line, `optimization.nodes.minibatch_gate.config.stages: ["lift(quality, over=parent) > 0"]`.

  A text that itself calls a row that sends does not compile: B2's J19 refuses it at compile, by name, as it refuses a
  lens. The walk builds no second refusal. A text may name a campaign part that sends.
- **E9. The treatment hashes what a knob's text reads.** `manifest_values` hashes the text already. Beside it go the
  revisions past 1 of the rows the text itself calls, and the unbound closure id (`compiler.py::_unbound`, as
  `knob_part_ids` reads it) of each campaign part it names that no role names. That id already closes over the parts
  those name: no closure is walked by hand. A text with neither adds nothing, so potter's digest moves with its
  behaviour key alone.
  - `ManifestSelection.treatment` takes the campaign's `Grading` for this, one argument. A read with no campaign
    (`landing.py::check_treatment`, `offline_run.py::digests`) passes the defaults'.
  - **A value read during the run never enters it:** a treatment is filed at the mint.

### The gate is a list of stage texts (link 1)
- **E11. `BeatsBarTest` becomes `StageGate`**, with one knob:
  `stages: Annotated[list[str], Knob(Estimand.STOPPING), PartText(...)]`.
  - After an arm's i-th block the gate reads `stages[i-1]` over the cells the arm has walked. True: it walks on. False
    or absent: it is cut. A walk past the last stage passed. An empty list is refused.
  - A stage is any flag, so a cascade may mix `lift(objective, over=parent) > 0` and `average(objective) >= 0.6`. `bar`,
    `thresholds` and both couplings go. `stages` stays out of `gepa`'s `main`, as `bar` and `thresholds` are.
  - **Live, an arm whose stage reads `parent` and whose parent filed no cell this round raises**, as today, and never
    reads "no gain".
  - `GepaReflect` still buys the parent's block, filed as the parent's own arm. `MinibatchBars` and `MinibatchBar` go.
  - **One decision kind** replaces `minibatch_gate` and `threshold_gate`: `StageRead(Replayed, kind="stage_gate")` files
    `arm, stage, text, over, queries_scored, reading`. Its replay reads the same prefix of the arm's rows and the
    reference's rows off the round, both regraded. (Today a replay compares a regraded child with the parent's *old*
    scores.) Over an arm or a reference the round does not hold, it returns False, as every replayer does.
  - **The cut's filed context** is `gate, queries_scored, total_queries, n_priors, stage, text, over, reading`. `gate`
    is `stage_failed` for both old words `not_improved` and `below_threshold`; `n_priors` is 1 where the stage reads a
    reference, else 0. `parent` becomes `over`; `sigma`, `sigma_prime`, `mean` and `threshold` go into `reading` and the
    text.
  - Its line reads `failed stage 1 q3/30: lift(objective, over=parent) = -0.333 over 3 cells`, or `… : no shared cell`.
  - **The nodes keep their names `minibatch_gate` and `paired_t`:** a name seeds a node's draws and stamps its lineage.
- **E12. A replay holds the line.** `domain/records/decision.py::ReplayContext` gains the line, never an `evaluator`. A
  replay reads the text the decision filed over the round's regraded sheets (`CompiledExpression.cells` / `read`). A
  text that no longer parses, or that names a part the current map no longer files, reads absent. It resolves `initial` (link 2)
  over the same standing rounds as E13, regraded: both askers of `bench/resume.py::replay_verdict` (a resume's
  `line_divergence` and `ab_replay.py`) hold the cycle's whole line and hand it over. "ONE round and no history" and
  "the anchor rides the decision" go from its docstring.

### CAPO's race (link 2)
- **E13. `initial` is read off the line, never closed.** Its rows are the first block of every arm `initial_population`
  made in the **last standing round that began with no population** (`runner/round.py::_proposed`'s own test: the round
  before it closed none, or there is none), each arm to the cells it holds.
  - An arm is made there where its first `lineage.variations[].node` names a node of that pipeline (`capo:capo_init`).
  - The bench supplies the rows, from the live round or from `Cycle.closed_rounds`. Those are the archive's: a ledger
    row states no length (`scoring.py::LEDGER_PIPELINE_KEYS`), so a read off the ledger is absent and CAPO never cuts.
  - A fork, a rewind and a second seeding each read their own. No record, nothing in the treatment, and no part of the
    `rows=origin` bind: never `Evaluator.pending`, `Resolution.over_origin`, `CycleConfig.binding` or
    `Session.file_bound_origin`.
  - An arm cut inside its first block counts with the cells it holds. A length is one constant per arm, so one cell
    states it.
  - `PairedTCut` files the divisor it read, as one term of its `reading`, so each cut states its own.
  - **Where no such round stands, or no cell states a length, the reading is absent and the round says so.** The cases:
    every initial reply was invalid; CAPO took over a population that already stood (today the race raises); an L4
    prompt, whose fields go as a mapping. The race then cuts nothing. Where two or more arms raced, the `cut` line says
    why: `0 of 8 arms · beaten_on unread: target_prompt_chars absent`. It is derived at the close, from
    `ClosingRound.line` under the evaluator the bench hands beside it. **No stand-in divisor:** today's `or [origin]`
    goes.
- **E14. `PairedTTest` becomes `OutscoredRace`.** It keeps its choice: `alpha`, and μ off `survival`. It gains
  `beaten_on: Annotated[str, Knob(Estimand.STOPPING), PartText(...)]`: a pair-scope probability over `rival`. It cuts an
  arm once μ rivals read below `alpha`.
  - `CapoObjective`, `_cell_objectives`, `_readings` and `CapoInitKnobs.length_penalty` go. In `capo`'s `main`,
    `paired_t.beaten_on` takes `capo_init.length_penalty`'s place: the penalty an operator tunes now stands in its text.
    In `capo-pobb`'s, where no member reads it today, `capo_init.length_penalty` goes and nothing takes its place.
  - `PairedTCut` drops `objective` and gains `text` and `reading`. Its `reading` holds `value: null` and the divisor's
    term: one cut against many rivals has no one value, and each rival's p stays in the cut's `paired_breakdown`.
    `RaceSnapshot`, the served breakdown and `CapoInit.refuse_pipeline` stay. The race reads the evaluator at each
    decision, never a copy.
- **E15. The length is measured, on both sides of the ratio.** `length_norm` is a *render* of one node's prompt over
  every valid initial proposal; the cell's charge is a *measured* sum over every prompt node. Both now read
  `target_prompt_chars`, so the divisor is the longest initial prompt **that was sent**; an arm that took no cell no
  longer counts.
  - An errored cell files the length too: it is known when the call is sent, whatever came back. Without it a charged
    miss would lose its value. At b1b3 `domain/cell_bindings.py`'s `target_prompt_chars` row already states
    `on_error=True`: E15 makes that true and adds no flag. `CellSheet.column` holds only scored cells, and the
    all-or-none raise is gone (b1b3's L2.5). `measure_sample` renders the sum once, before its `try`, and hands it to
    `_candidate_and_sample_facts` and to `_error_result`: at its own call, and through `_failed_row`.
  - `scoring.py::PipelineData.carried_nothing` ignores `target_prompt_chars` as it ignores `unread_sends`: both are
    ours, not the answer's. Else a replayed error would state 0 seconds.
  - `_candidate_and_sample_facts` still skips a `field_wise` prompt (L4's own cells, `domain/l4/cells.py`). Leave it.

### The elected number (link 3)
- **E16. `Selector.elects_on(selected) -> str` returns the name of a campaign part.** CAPO's `population`, GEPA's
  `pareto` and LEVI's `map_elites` hold it as a knob, `elects_on: Annotated[str, Knob(Estimand.SELECTION),
  PartText(...)]`: a cell-scope number. `population` ships `fitness`; `pareto` and `map_elites` ship `objective`. Each
  ranks on it at base.
  - Potter's selector and the check-in's seat return `graded_parts.fitness`, the role they pair on (chain e2 owns the
    crown's knob).
  - Wherever these three rank, seat, place, choose the proxy or refuse a candidate, they read
    `cells(<elects_on>, rows)`. `descriptors.py::{cell_objectives, prompt_chars}`, the `.column("fitness")` reads of
    `capo/members.py::{PopulationKept.means, PopulationSelector.rank}` and `optimizer_contract`'s use of a column go.
    `ProxySelected` and `PopulationKept` file the part they read.
  - On a part no role names, a charged errored cell is absent (b1b2's B11), so such an arm is refused or unplaced; the
    refusal names the cell.
  - A round, the wiring and every served row hold the part's **name**.
- **E17. A column is the elected one where the campaign's knob says so:** `graded_parts[<column>] == elects_on`.
  `Forest`, `lineage-tree.ts` and `series.ts` ask it where they compare the two words today; an entry that lacks the
  campaign's `graded_parts` is served it.
  - Where no column holds the elected part, none is marked. The part's name stands as text (`elected on accuracy`), and
    the headline keeps the `display_metric` column under its own label.
  - `head_to_head.py`'s test for "elected off the headline" asks `elects_on != graded_parts.fitness`.
- **E18. `DisplayMetric` goes: it is a second word for `domain/bench.py::BenchColumn`.** Same two values, no other
  member. Every holder takes `BenchColumn`; the filed values of `display_metric` stand. `DISPLAY_METRIC_INFO` and
  `DisplayMetricInfo` become `BENCH_COLUMN_INFO` and `BenchColumnInfo`, beside the column. The webapp's holders,
  `address.ts::metricsOf` with them, follow the generated type; the `;metrics=` address keeps its words. Folding
  `BenchColumnInfo` into `bench.py::BenchColumnRow` is C1's: file the row under C1's root.
- **E19. LEVI's descriptors are texts:** `map_elites.descriptors: Annotated[list[str], …, PartText(...)]`. A rows-scope
  text gives one coordinate, a cell-scope one a coordinate per proxy cell. An arm with any coordinate absent is not
  placed, as at base. `DescriptorFeature` and `behaviour_descriptor`'s `match` go. The average of one constant is the
  length read today.
  - One change: an arm whose every proxy cell is a charged error now states its length and is placed at its measured 0.
    No leg has one; the throwaway prints it.
- **E19a. A miss is told as a wrong answer only where the fitness reads right.** `levi/members.py::_failures` shows
  every cell under `failure_below` as `Expected: <truth>` and `Got: <reply>`. Under `1 - label_match(…)` those two are
  the same word.
  - Where the `fitness` role's facts say `reads_right` (b1b2's fact on the part), the text stands byte for byte.
  - Elsewhere the block is `Input`, `Ground truth` (left out where a verifier graded), `Got` and `Score: <fitness>`.
    Every `levi` leg grades by `label_match`, so no request moves.
  - `row_diagnostics.py::cell_feedback` (GEPA's) says the same; it is B2's def, so name it under Symptoms.
- **E20. Names.** Every new class, def, constant, decision kind and record field greps 0 as a word under
  `promptpotter/` and `webapp/` at base, or you print the hit and choose another. These words are reuse, not
  collisions: the rows `lift` (the repo's word for arm minus reference) and `outscored_p`; the selections `parent`,
  `initial` and `rival`; the columns `written` and `closed`; the knobs `stages`, `beaten_on` and `elects_on`; and each
  field this brief spells on a filed record (`StageRead`'s and the cut's context, `PartReading`'s).
  - Stale text you correct in the file you edit: the comments and the knob text saying CAPO's `population` ranks on the
    length-charged objective (it ranks on raw `fitness`); `display_metric`'s, which names a dead `ability`.

## Census (print each; a surprise is named, never fixed by a workaround)
1. **Before link 1, a gate: does a knob nobody reads move a choice?** The ledger row says a draw is seeded through the
   treatment digest. `bench/cycle.py::rng` says no, and b1b's link 3 moved potter's digest with both `potter/crossed`
   legs UNMOVED; but that was a behaviour-key move, and the row is about a knob.
   - At `<BASE>`, in a tree you never stage, lay `capo_init.length_penalty: 0.06` on the `capo-pobb` legs (its race
     reads another test, so no member reads it) and, on the `potter/crossed` legs, one knob a `Coupling` calls inert
     there; run `--against <BASE>`.
   - **No choice and no request moved:** the row goes, with the print. **Else stop before link 1** and report the first
     draw that differs: E1 changes knobs on every peer.
2. **CAPO's divisor.** On every `capo`, `capo-pobb` and `controlled*` CAPO leg, print, per `paired_t_cut`, its filed
   `length_norm` beside E13's value; and per cycle the maximum over round 1's arms, once with and once without the
   reference read.
   - **Read at the desk** on three builds: the two are equal on every cut. `capo`: **816 = 816** (the initial arms read
     546, 799, 806, 816), 1256 with the reference read, 1087 without. `seed-1` 1114. `unhealed` 1109: its population is
     drawn in round 2, and only round 1's slice, which no cut reads, holds 1256.
   - A cut where the two differ stops link 2.
3. **The initial arms.** Per cycle of each `capo` leg: the round that drew the population E13 reads, and each initial
   arm with the cells of block one it holds. Print each arm cut inside the block; it is no stop (`capo/skipped` holds 2
   of 5 of its longest arm, `capo/skipped-resumed` 4).
4. **What each shipped text reads:** its scope, selections, names and rows, and each row's revision.
5. **The gate's old verdicts:** every banked `minibatch_gate` on the GEPA legs, its outcome and `StageGate`'s, with both
   values. Base sums in the parent's order (`race.py::minibatch_improves`, `shared_cells(bar, child)`), E3 in the arm's:
   print both sums to their last bit.
6. **Every filed holder** of `elects_on`, `minibatch_gate`, `threshold_gate`, `paired_t_cut`, `proxy_selected`,
   `population_kept`, `capo_objective`, `minibatch_bars`, `length_penalty`, `bar` and `thresholds` under
   `minibatch_gate`'s config, and `descriptors`, over the built legs, the step homes and
   `assets/estimator_corpus.json`, by record type and path; § The step covers each.

## Link 1: the language reads a round, and the gate is a list of stage texts
**File set** (under `promptpotter/` unless said):
- `domain/evaluator.py`; `application/scoring/formula/{functions, compiler, matchers}.py`;
  `domain/records/run_wiring.py::BoundValue` (moved, E5) and its imports in `domain/campaign_config.py` and
  `application/pipeline_resolve.py`;
- the channel measurands (E5):
  - `application/scoring/paired.py::{_Reader, _values, read_arms}`, and the values maps of `RoundPairs.read`;
  - `domain/fitness_fold.py::{filed_record, arm_fold, cell_channels_of}`;
  - `application/evidence/metric_catalogue.py::{compile_metric, resolve_metric, catalogue_for}`;
  - `application/evidence/comparison.py::metric_measurand`;
  - `application/evidence/read.py::{_score_cells, _reading_row, _winner_chain, _winner_chain_point, _read_subject}`,
    and the `available` and `resolve_metric` lines of `subject_evidence` (§ Shared with B2);
- `application/optimizer_manifest.py::ManifestSelection.treatment` and its callers `head_to_head_price.py`,
  `initialization/{mint, wiring}.py`, `maintenance/landing.py`, `scripts/offline_run.py::digests` (B2 edits the
  file's judge legs);
  `application/pipeline_resolve.py::Resolution.proven_evaluator`; `application/datasets/draft_patch.py` (its call);
  `application/optimizer_contract.py` (`Parts`); `application/path_patch.py::{_KNOB_COMMA, arm_spec}`;
- `application/bench/{node_context, resume}.py`, `application/evidence/ab_replay.py`, `domain/records/decision.py`;
- `application/optimizers/race.py`, `application/optimizers/gepa/members.py`, `assets/optimizers/gepa/pipeline.yaml`;
- `application/maintenance/steps.py`, `tests/edges/step_homes/`, `infrastructure/landing_key.json`;
- `docs/methods/candidate-elimination.md` § GEPA mapping; generated files; the tests of § Tests.

**The contract the members read through** is one `CycleRead` in `optimizer_contract.py`, `Parts`, implemented once in
`node_context.py` over the text's `cells` and `read`, on the sheets `Target.graded` makes. It resolves `parent` to the round's filed cells of the arm's one
lineage parent. A member never holds an `Evaluator`, a sheet's grade by name, or a statistic.

**Probes** (`git grep -nE … -- promptpotter webapp/app webapp/components webapp/lib tests scripts examples` with the
exclusions `X` of § Probes). Each prints > 0 at base and 0 after:
- `BeatsBar|MinibatchBar|minibatch_improves|clears_threshold|ThresholdTested|MinibatchTested|bar_test|gate_tests`
- `not_improved|below_threshold|parent_scores`
- `\.evaluate\(|\.number\(|_Reader|_score_cells|fitness=fitness`, over `promptpotter/application/scoring/paired.py`,
  `promptpotter/application/evidence/{metric_catalogue, read, comparison}.py` alone (`compile_expression` stays: it
  only parses)

**Throwaway:** Census 1, 4 and 5; every leg's evaluator id at base and tip; and, printed:
- an edited `stages` through each of the five doors, resolved: CLI `--set`, a fork's delta, a REST mint,
  `embedded_run.py`, the setup form's draft patch. Two arms of one head-to-head that differ in it alone, spelled with
  `,over=` unspaced: one `shared_part`, and the command the CLI echoes parses to the same request;
- both texts of E11 over synthetic rows with no shared cell, one shared cell and a charged errored cell;
- `gepa` under a campaign whose `graded_parts.composite` names another part: refused, with the line, then accepted with
  it;
- a banked gate replayed under an edited formula, both sides regraded (no `gepa` leg does this, so no leg shows it).

**Stop-if (a choice moved):**
- any choice on any leg, a GEPA arm's gate outcome first; any request;
- any filed evaluator id, closure id or measurand (rule 3), or potter's treatment digest by more than its behaviour key.

**Expected, never a stop:**

| Legs | Moves |
|---|---|
| `gepa/*`, `straight/gepa` and `controlled*/arm-gepa` | each cut arm's reason line and `context`; the kind and inputs of every gate decision (33 `minibatch_gate` in the `gepa` traces, 4 on each of `controlled/arm-gepa` and `controlled-bare/arm-gepa`, none on `controlled-refused`); the `minibatch_bars` output gone; `manifest_laid`'s lines of the row |

**Keys:** L; SC; T, B and P. **T and B move together** (a treatment hashes its behaviour key). Expected: every built-in
that imports `race.py`, so `capo`, `capo-pobb`, `gepa` and `potter`; potter's T by its B alone. The example plugin's T
moves at every link, since it keys all the code it reaches. Another built-in's key may move under the same rule; name
it. **A behaviour key's move is accepted only if** its un-run delta (`scripts/offline_run.py::unrun`) sits on statements
of this link's files, and that optimizer's decisions and requests are equal once the accepted paths are out. An accepted
path moves its own optimizer's key by itself. The same at links 2 and 3. E5's reach (`filed_record`,
`CompiledExpression.cells`, `_values`) is in no toolkit file (`offline_run.py::_toolkit`) and reads every value as base
does, so on its own it moves no B. SC's values move as E5 states; that is a decided print, never a stop.

## Link 2: CAPO's race reads its statistic's text, and its divisor is read off the line
**File set:**
- link 1's `domain/evaluator.py`, `formula/functions.py`, `bench/{node_context, resume}.py`, `ab_replay.py`,
  `domain/records/decision.py`, `race.py`, `steps.py`, homes and key files;
- `optimizers/capo/members.py`, `assets/optimizers/{capo, capo-pobb}/pipeline.yaml`;
- `optimizer_contract.py::ClosingRound` and `runner/round.py::close_round` (the evaluator at the close);
- `scoring/sample_measurement.py::{measure_sample, _error_result, _failed_row, _candidate_and_sample_facts}`;
  `domain/scoring.py::PipelineData.carried_nothing`;
- `candidate-elimination.md` § CAPO's race and § CAPO's population; the tests of § Tests.

**Probes**, > 0 at base and 0 after:
`CapoObjective|capo_objective|length_norm|_cell_objectives|length_penalty|PairedTTest`, and `def _readings` over
`promptpotter/application/optimizers/race.py`.

**Throwaway:**
- Census 2 and 3, and every banked `paired_t_cut` replayed under the text, with each rival's p at base and tip.
- **A charged errored cell, synthetic, because no peer leg has one** (only potter's `crossed*` legs do). One arm, five
  cells, one charged: the length-charged score reads `0 - 0.05 * chars / norm` on it, as `CapoObjective.of` does. With
  every cell charged it reads five values, where base raises. A replayed errored cell states no seconds, as at base.
- **A fork cut at round 0 whose delta changes `capo_init.size`:** its divisor is its own population's.
- Synthetic: a pipeline with two prompt nodes, where both sides of the ratio read the sum; a round whose initial replies
  are all invalid, and one with no stated length, where nothing is cut and the `cut` line says why.
- An edited `beaten_on` through the five doors, as at link 1.

**Stop-if (a choice moved):**
- any choice on any leg, a CAPO cut, settling, kept set or p first; any request or evaluator id;
- a `paired_t_cut`'s filed divisor differs from the `objective.length_norm` the same cut files at base.

**Expected, never a stop:**

| Legs | Moves |
|---|---|
| `capo/*`, `straight/capo`, `controlled/lone`, `controlled/arm-capo` and `controlled-bare/arm-capo` | the inputs of every `paired_t_cut` (69 in the `capo` traces, 4 on `lone`, 8 on each arm: `objective` gone, `text` and `reading` in); the `capo_objective` slice gone; `manifest_laid`'s lines of `capo_init` and `paired_t` |
| `capo-pobb/*` and `straight/capo-pobb` | the slice and `capo_init.length_penalty` gone |
| every leg with an errored cell (`capo/gated`, `potter/crossed*`, `potter/l4-forked-in-walk` at least) | that cell's archive row files `target_prompt_chars`, and what serves its prompt length shows it; no decision reads it differently |

**Keys:** L; SC; T, B and P: link 1's four, by the same rule.

## Link 3: the elected number is a named part, and one word table names the columns
**File set:**
- `optimizer_contract.py::{Selector, RankingSelector}`; `optimizer_manifest.py::ManifestSelection.elects_on`;
  `optimizers/{capo, gepa, levi, potter}/members.py`; `application/origin.py`; `optimizers/descriptors.py`;
  `assets/optimizers/{capo, gepa, levi}/pipeline.yaml`;
- **`examples/optimizer-plugin/example_optimizer/members.py::Keep`**, an outside author's pattern: it ranks on the
  composite's fold, so `elects_on` returns `selected`'s `graded_parts.composite` and `rank` reads that part's level;
- the filed and served holders: `domain/round.py`, `domain/records/run_wiring.py`, `domain/cycle_index.py`,
  `domain/cycle_state.py`, `domain/dashboard_fold.py`, `domain/hierarchy.py`, `application/hierarchy_listing.py`,
  `application/hierarchy_subtree.py`, `application/initialization/wiring.py`, `bench/cycle.py`, `runner/round.py`,
  `evidence/head_to_head.py`, `mask/tree_lens.py`, `views/render/export.py`; the words:
  `domain/{arm_reading, bench, campaign_config}.py`;
- webapp: every file under `lib/` and `components/` the probe `DisplayMetric|DISPLAY_METRIC|elects_on|elected_on` prints
  at base and the comment in `tokens.css`;
- `steps.py`, homes, key files, generated files; `candidate-elimination.md` § LEVI mapping; the tests of § Tests.

**Probes**, > 0 at base and 0 after (`elects_on: ClassVar` prints 7: five members, the example plugin, a test's stub):
- `DisplayMetric|DISPLAY_METRIC_INFO`, the generated files with it
- `cell_objectives|DescriptorFeature|def prompt_chars`
- **the root's own:**
  `cell_objectives|class (BeatsBarTest|PairedTTest)|CapoObjective|minibatch_improves|clears_threshold|DisplayMetric|elects_on: ClassVar`

**Throwaway:** Census 4 and 6; at base and tip, every LEVI arm's descriptor and elite cell and every selector's ranking
on every peer leg; the all-charged LEVI arm of E19; `_failures` on synthetic misses under `label_match`,
`1 - label_match(…)` and a judge; which columns are marked elected where both roles name the elected part, one does, and
none; edited `descriptors` and `elects_on` through the five doors, as at link 1.

**Stop-if (a choice moved):**
- any choice on any leg, a peer's ranking, population, elite archive, Pareto set, proxy or drawn parent first;
- any request, evaluator id or band, or the column marked elected on any leg.

**Expected, never a stop:**

| Legs | Moves |
|---|---|
| every GEPA and LEVI leg (`controlled*/arm-gepa` with them), and `straight/example` | `elects_on` reads `objective` where it read `composite`, on every round, the wiring and each served row (5 on `example`); the export's "elected on" line |
| `levi/*` and `straight/levi` | `proxy_selected` gains its part (one per leg, 10 in the `levi` traces); `manifest_laid`'s descriptors |
| `capo/*`, `capo-pobb/*`, their `straight` builds, `controlled/lone`, `controlled*/arm-capo` | `population_kept` gains its part (47 in the `capo` traces, 4 on every other leg that files it); `elects_on` still reads `fitness` |
| every potter leg and the check-in | `elects_on` still reads `fitness` |
| every CAPO, GEPA and LEVI leg | `manifest_laid` gains the `elects_on` knob |
| every leg | a served entry that lacked `graded_parts` gains it |

**Keys:** L; SC; T, B and P: all five built-ins (`descriptors.py` is imported by each). Potter's T by its B alone.

## The step (one, at the tail; grown by each link)
One `Step(<key at base>, <key at tip>, "e1: what an optimizer elects on is a named value of the evaluator", fn)`. It is
pure, reads shapes by key, and runs twice without writing twice. Every moved part of `landing_key.json` is translated
below, re-derived, or named in the report as moving by type alone. "The role's part" is the part the campaign's
`graded_parts` names at that cycle, else the defaults'.

1. **`elects_on`** on `round_closed`, the run's wiring and every filed index, dashboard, export and head-to-head that
   holds it: `composite` → that role's part, `fitness` → that role's.
2. **An `optimization.nodes` overlay, wherever filed:** a declaration, a launch's `manifest_laid`, a draft, a fork's
   `cycle_minted.start.config_overrides.nodes`, a filed command or head-to-head arm, a panel's `inner_nodes`, an
   account's `dataset.yaml` or `family.yaml`. A row is found by its `member`. In place:
   - `minibatch_gate`: `bar: parent` → `stages: ["lift(objective, over=parent) > 0"]`; `bar: fixed` with
     `thresholds: [t1, t2]` → `stages: ["average(objective) >= t1", "average(objective) >= t2"]`, each threshold spelled
     as `repr` spells the float. The `composite` role's part stands for `objective`;
   - `capo_init.length_penalty: g` → `paired_t.beaten_on`, the shipped text with `g`. Dropped, counted, where the roster
     has no `paired_t` (`capo-pobb`: no member reads it at base);
   - `map_elites.descriptors`: `target_prompt_chars` → `average(target_prompt_chars)`, `cell_objectives` → the
     `composite` role's part;
   - **where a role is renamed, the shipped text with the role's part laid**, and `elects_on` with it, for the optimizer
     the holder selects: so a filed campaign that E8 would refuse resumes;
   - a filed `manifest_laid` of CAPO, GEPA or LEVI gains its selector's `elects_on`, the role's part. Base held it as a
     class constant, and without the line the next launch reports a drift that never was;
   - a stamp of a moved key follows its value. No filed root cycle id, treatment digest or cell key is recomputed.
3. **An account's manifest** (`optimizers/*/pipeline.yaml`): item 2's moves on its rows through
   `steps.py::_carry_manifests`; `paired_t.beaten_on`, and `elects_on` on `population`, `pareto` and `map_elites`, laid
   as shipped, because no knob has a default in code; `main` as E14 says (in `capo`'s, `paired_t.beaten_on` where
   `capo_init.length_penalty` stood; in `capo-pobb`'s, the penalty out). A switch manifest's `swap.<node>.config` moves
   by the same table.
4. **Decisions.** A filed `reading` is a `PartReading`, each term a `BoundValue`; a term base never filed is left out.
   - `minibatch_gate` → `stage_gate`: `stage: 1`, the parent text, `over: parent_id`, the term `lift(…)` at
     `sigma_prime - sigma` where both are filed, with `n: null`: the shared count was never filed, and a null says so.
     `parent_scores` goes: those cells are filed as the parent's own arm;
   - `threshold_gate` → `stage_gate`: its `stage`, its threshold's text, the term `average(…)` at `mean`, n = the count
     of `cells`;
   - both: `queries_scored` is the arm's walked count through the last cell of its first block (`minibatch_gate`), or
     through the last of `cells` (`threshold_gate`), read off its round's rows. `reading.value` is 1.0 where the filed
     outcome passed, 0.0 where it failed, and null where base filed no `sigma` or no `mean` (no shared cell: absent,
     never 0);
   - `paired_t_cut`: `objective` → `text`, the shipped one with its `length_penalty`, and `reading: {value: null,
     terms: {"max(target_prompt_chars, rows=initial)": {value: length_norm, n: null}}}`. One cut against many rivals
     has no one value; each rival's p stays in the cut's `paired_breakdown`;
   - `proxy_selected` and `population_kept` gain the part (`composite`'s; `fitness`'s).
5. **An elimination's `context`** takes E11's shape: `gate` → `stage_failed`, `parent` → `over`, `text` and `reading` as
   in item 4. The `reason` sentence stands as filed: no reader parses it.
6. **Dropped, counted:** the `capo_objective` slice and the `minibatch_bars` output, at both places that hold a state:
   `round_proposed.walked` and `round_closed.optimizer_state`.
7. **An errored archive line** takes the one length the other lines of its configuration file state, counted. Where none
   states one (`potter/l4-forked-in-walk` has such a file) it stays absent. Unfilled, a charged miss filed before E1
   leaves a pairing where base counted it, and a filed cut could re-derive otherwise.
8. **A holder this table cannot place:** a campaign's own → the campaign goes whole through `_wipe_campaigns`, with its
   tombstone, counted; a draft → dropped, counted; an account's file → `StepRefusedError(path, …)`, naming the line.

**Homes.** `2a9d18bc048cc5b8` holds one CAPO cycle stopped in round 1, with no decision: it proves item 1's `fitness`
path and item 6 at `round_proposed`; the dry run proves `round_closed.optimizer_state` and `composite` → its part.
`88d7a519e9b05eae/optimizers/gepa/pipeline.yaml`, an account's GEPA manifest with `bar: parent`, proves item 3. Item 4's
`paired_t_cut`, `population_kept` and `proxy_selected`, and item 7, are proved by the dry run over the built legs alone.
**Cut one new home at the key you leave** from the built `gepa` leg, for the gate's: one cycle of two rounds, one arm
cut and one passed. Name its bytes. Prove on a printed synthetic config what no filed instance shows: `bar: fixed`, a
`length_penalty` in a fork's delta and in `inner_nodes`, a renamed role. **Dry run:** the step over every built leg of
`<BASE>`, then the tip's reader over the result.

## Probes: the exclusions `X`
`':!promptpotter/application/maintenance/steps.py' ':!tests/**/step_homes/**' ':!tests/edges/test_landing_steps.py' ':!webapp/out/**' ':!docs/specs/roadmap.md' ':!docs/research/benchmarks.md'`.

**Mutation (print the red, then restore):**
- give `initial` every arm of round 1: the straight `capo` leg's divisor reads 1256 (1087 without the reference read);
- make `lift` read an absent reference as 0: the gate's throwaway on no shared cell goes wrong;
- drop the campaign parts from the treatment (E9): two campaigns whose stage names an unroled part of two texts hash
  alike.

## Tests
- **Deleted:**
  `tests/rules/test_row_policy.py::test_a_parent_gate_tests_each_arm_against_the_bar_banked_for_its_own_parent`. No bar
  is banked any more, and every GEPA leg's verdict reads the lineage parent.
- **Re-pointed, their facts standing:** the same file's `test_every_replayer_reads_…` (onto `StageRead` and the new
  `PairedTCut`) and `test_a_gates_thresholds_are_its_stages_…` (two texts), `tests/edges/test_optimizer_members.py` (its
  `MinibatchBars` emit goes), `tests/rules/test_election.py`, `test_run_standing.py`, `tests/factories.py`; and the two
  that call `treatment` (E9), `tests/edges/test_optimizer_manifest.py` and `tests/rules/test_spawn.py`.
  `test_landing_steps.py` files old shapes on purpose.
- **Two of E1's paths have no leg;** the throwaways prove them. The lead may add, after E1 lands, `gepa/staged`
  (`stages: ["lift(objective, over=parent) > 0", "average(objective) >= 0.5"]`) and `capo/charged` (`--charged`, the
  error on an arm's row and not on the origin's).

## Surface ledger
Expected at the tip, against `<BASE>`'s `BASELINE`:
- `config_leaf_fields` **+2**, a raise: `bar`, `thresholds` and `length_penalty` go; `stages`, `beaten_on` and three
  `elects_on` come. The reason for the commit body: a class constant no user could set is now a knob.
- `p_reads` rises by the public members of `Parts`, the one contract that replaces the members' own statistics.
- `package_lines` may rise by the step alone. `test_facts` −1. No other row rises; lower every one that falls.

## At the tip
`gate.py --against <BASE>` read by rule 3, `--only step-homes`, and `offline_run.py --digests`: old → new for every row,
each move traced to a file set above. The estimator's corpus files `elects_on: "fitness"` alone, so its digest moves by
source or not at all.

## Report (`out/e1-report`), beside `briefs/common.md`'s
- Each guard's print; Census 1 to 6, each with its command; probes, base → tip; per leg: choice, request, print.
- The landing parts, old → new, each with its item of § The step or "type alone"; the step's counts over the dry run,
  and every wipe or drop by name.
- The ledger hunk; the CHANGELOG lines, checked against the last tag, one telling an outside optimizer's author that
  `elects_on` returns a part's name; rows to file, each under its root, or "none". **To file, always:** connector terms
  get their own `on_error` statement (as `CellBinding.on_error` does for a core row), under their own root, so an
  errored cell's measured report is read where the connector says it is measured. Today `cell_record` drops every
  `cell_report` key on an errored row (E5's decided print). Beside it, state whether a halted L4 seed cell (`HALTED`,
  charged) files `rounds` or `final_lift`: unverified at `df33c3038`.
- **Symptoms:** every shape that felt wrong in a file you read, one line each, with its def and its root. Two to start
  from: E19a's `cell_feedback`, and `composite` printed for a part named otherwise (C1).

## Lander's checks
- The root's own probe reads 0 on the merged tree, with `X`.
- One `Step` whose `why` starts `e1:`, at the tail, its to-key the landing key's; no choice and no request moved. If B2
  landed between, the two steps chain, and `ROW_SELECTIONS` and `FUNCTIONS` hold both chains' rows.
