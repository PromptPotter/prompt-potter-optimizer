# Spine critique: ten facts followed from the screen back to the disk

Read at `58541eb64`, by reading and grep, plus two offline checks (change 1). Paths are under `promptpotter/`.

**Verdict.** The spine holds: an append-only ledger per cycle, one fold over it, a separate money book, a separate
archive of answers. Most facts have one first write. One defect is worth a spine change now: **a campaign does not
store the settings it ran with. It stores its differences from `defaults.yaml`, and every later read lays them over
the defaults as they are today.** One smaller defect: a target call's model is stored so that "asked for" and
"answered" cannot be told apart. No trace found a large body of code that another spine would delete.

## The ten traces

A **hop** is one write to disk or one move into another type. **Compute** is the number of separate functions or
routes that derive the value. The counts are mine, from the types named: read them as sizes.

| Fact | Hops | Types | Compute | Can two places disagree? |
|---|---|---|---|---|
| 1 score | 5 | 5 | 2 | yes, if the evaluator moved |
| 2 crown | 4 | 4 | 1 write, 2 "current pick" reads | only on a rewound or superseded line (inferred) |
| 3 round cost | 5 | 5 | 1 price, 3 scopes | a filed snapshot misses a late bill (inferred) |
| 4 alive | 2 | 1 | 1 | no served place; one on-disk field is stale |
| 5 why it stopped | 4 | 4 | 2 folds of one record | none found |
| 6 settings | 5 | 5 | 1, but it reads today's defaults | yes, over time (reproduced) |
| 7 model that answered | 4 | 4 | 2 (optimizer calls, target calls) | yes: asked is shown where answered is unknown |
| 8 place in the tree | 4 | 4 | 3 walks | none found |
| 9 held-out result | 6 | 5 | 2 (graded again, or read as filed) | yes, if the evaluator moved |
| 10 inner run in an outer row | 7 | 7 | 1 | none found |

1. **Score.** `SampleScoredRecord.result` → `domain/fitness_fold.py::FoldBasis.fold` → `ArmFold`, filed on
   `RoundClosedRecord.folds` → `ArmReading` → the served arm. Filing the fold has a reason: it is what was decided on.
   The second route grades archive answers again under `resolved(...).evaluator` (`scoring/closed_rounds.py`), then
   `bench/line.py::own_level`: `export.json`, the evidence reads, the measurement log. After a resume the optimizer's
   prompt reads filed folds beside re-graded rows.
2. **Crown.** Filed once, `RoundClosedRecord.election`; everything reads that. `run_standing.py::declared_selection`
   and `hierarchy_subtree.py::_rounds` each find the current pick; the second also knows which rounds were retired.
   The second half of `lineage_queries.py::read_cycle::election_of` adds nothing (one edit).
3. **Round cost.** The bill is on the account's book and the ledger names its part, never a price: a real reason, a
   bill can arrive late. `CampaignStore.spend` folds it; its three scopes (chain, line, cycle) answer three questions.
   `RoundClosedRecord.outlay` and `RunPhaseRecord.spend` are snapshots of what a decision or a stop saw.
4. **Alive.** `infrastructure/run_state.py::derive_run_state`, about 20 callers, no rival. `dashboard.json` also
   holds `declared_phase`, which says "running" after a kill; no served reader found.
5. **Why it stopped.** One door, `CampaignStore.declare_stop`. Read by `cycle_state.py::CycleFacts` and by the small
   `DECLARED` fold, which has a reason: liveness reads two record types and not the whole cycle.
6. **Settings.** `campaign.json` (`domain/campaign.py::RunSpec`, differences only) →
   `datasets/authored.py::effective_config` → `CycleConfig` → `pipeline_resolve.py::Resolution`. See change 1.
7. **Model that answered.** Optimizer calls keep both names apart (`domain/round_audit.py::NodeBlock.model` and
   `.asked_model`). Target calls do not (change 2). `export.json` states the configured model, not the answering one.
8. **Place in the tree.** `CycleMintedRecord.parent` and the cut, `CycleSupersededRecord`, `SpawnedRecord`. Three walks
   (`supersede_walk`, the subtree's placement, `iter_family_cycles`) ask different questions. `campaign-tree-algebra.md` plans the rest.
9. **Held-out.** `PassGradedRecord` files the pass and a reading of it; `BenchScoredRecord` files the line's verdict.
   The listing grades again (`bench/line.py::cycle_bench`); the tree, dashboard and export read what was filed.
10. **Inner run.** Inner closes → `CycleResult` → `l4/proxies.py` facts and proxies → a dict in the archive →
    `InnerCellReport` → the same two models → the outer grade. The archive hop is needed (the answer
    outlives the run); splitting into two models and joining them again only passes the fact on.

Facts 1, 6 and 9 share a cause: their second route grades under an evaluator rebuilt from today's defaults.

## Change 1: a campaign keeps the defaults it was declared over (do this one)

- **Stands.** `RunSpec` keeps the differences and `bench_defaults_pin`, only a *hash* of the defaults.
  `authored.py::_effective_fold` lays the differences over today's `defaults.yaml`, which holds the default
  `evaluator` map. So editing a default formula re-grades every old campaign that did not override it. A value a
  campaign named that equals the default is dropped at mint (`declare_run`), so it moves too. A launch warns (`defaults_drift`).
- **Checked offline.** One `RunSpec` declared on the shipped defaults, read again after I edited the `fitness` line in
  a scratch copy: `effective_config` returned the edited formula. The re-graded score itself was not run.
- **Instead.** `RunSpec` holds the defaults document where the hash is, laid as one more layer: today's defaults, then
  the filed ones, then the campaign's differences. Today's layer then only supplies knobs added since.
- **Goes.** `config_map.py::bench_defaults_pin` (4 lines), `authored.py::default_laid` (16),
  `RunWiringRecord.default_laid`, the bench half of `defaults_drift`, call sites. Estimate +20 / −40.
- **Behaviour.** A new campaign runs the same settings, under the same id if `config_map.py::measured_address` leaves
  the document out as it does the hash. `Treatment` is computed from the same settings, so its digest stands. Behaviour
  keys should stand (same requests, same decisions); only the gate's offline run proves it, and I did not run it.
  The stored shape moves. **A resume after a defaults edit changes**: it runs the declared values, not the new ones.
- **Strongest argument against.** Every knob must be in the defaults, none in code, so a filed document goes stale:
  I removed one knob from a copy and it was refused ("Field required"). The extra layer answers that for added knobs;
  a deleted or renamed one still refuses. And today's move is documented, a choice: a better default reaches a resume.
- **Already held?** Not as such. Its root is R23 ("one `Resolution` reads a run"); the rows "A door's task text
  re-frames the whole dataset" and "A resume binds today's two-valued reading" are the same fault in two other
  inputs. One chain for all three, before the freeze: an evaluator edit after it would re-read paid results.

## Change 2: a target call says which model answered, or says it does not know

- **Stands.** `sample_measurement.py::_reported_usage` writes `usage.model`, else the model we asked for, into
  `StepUsage.model`; `_estimated_usage` writes the asked one; `views/measurement_log.py::_span` falls back again. The
  DSPy and dbllmbench connectors put the configured name there.
- **Instead.** `StepUsage.model` is what the backend said, or nothing, with `asked_model` beside it as in `NodeBlock`.
  Pricing uses the first, else the second. Estimate +15 / −5: a correctness gain, not a cut.
- **Behaviour.** The stored answer's shape moves. No shipped grade or prompt reads the name (grep), so keys should stand;
  a formula may bind `step_tokens` (`domain/cell_bindings.py`), so the offline run must confirm it. I did not run it.
- **Strongest argument against.** Many backends report no name, so the screen will say "unknown" more often. No row found by grep in the ledger, roadmap or backbone plan.

## Change 3: the end-of-cycle record stops repeating the ledger (optional, small)

- **Stands.** `CycleFinalRecord` files `domain/cycle_result.py::CycleFinal`, mostly values `runner/entry.py::close_cycle`
  computes from records already filed. The readout prints it; `bench/export.py` and `inner/transcript.py` test it exists.
- **Instead.** `CycleFinal` stays in memory for the command's reply and the outer row. Estimate +12 / −25; stored shape moves.
- **Strongest argument against.** Its *presence* says the loop closed the cycle itself; a dead or cut cycle is also
  `Ended` (`jobs/reaper.py`, `jobs/launcher/opening.py`) without it. The inner transcript goes into the optimizer's
  prompt, so the test must read the stop's reason or a prompt could change. Its bench curve is filed nowhere else.
- **Already held?** R13 ("a fact is filed once") is marked done with no rows; this is a sighting against it.

## Looked at and left

- **Held-out readings.** Dropping `BenchScoredRecord` saves few lines and loses what was measured at the time; a cut
  fork's own ledger never holds the line's passes, so its dashboard needs the filed verdict.
- **Score, second route.** `own_level` could read the filed fold, but only its fitness part carries a confidence band.
- **Liveness, money book, archive, tree placement, `dashboard.json`, `index.json`, round files.** Each has a reason.
- **Migration code.** `application/maintenance/steps.py` is 7,546 lines. No reader calls it, so it can go without
  touching the spine. Its steps do rewrite the filed copies above (folds, `cycle_final`, `bench_scored`, `default_laid`):
  each filed copy of a derived value is one more thing a reshape must rewrite. The changes above assume a wipe.

## Verified and not

- **Verified:** the defs and routes named, the line counts in brackets, the two checks in change 1.
- **Inferred:** every other disagreement in the table; none was reproduced. All +/− sizes are estimates.
- **One recorded sighting** (`docs/operations/gate-readings.md:164`): the served formula used as a lens flipped a mark;
  cause unmeasured.
- **Not checked:** the webapp beyond grep, which tests would move, a campaign kept after delete, and how the other
  movers (grader code, connector readings) shift a re-grade.
