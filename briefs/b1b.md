# b1b: a campaign's evaluator is one map of named parts, and every key reads their closure ids

You are chain **b1b**, the evaluator root's second chain. Your brief is
`briefs/b1b-a-campaigns-evaluator-is-one-map-of-named-parts-and-every-key-reads-their-closure-ids.md`. Read it whole
with `git show origin/brief/wave-5:briefs/<that file>`, beside `briefs/common.md`. Where the brief and this stub
differ, the brief wins.

- **Model: Opus. BASE: `cd194af15`** (b1a landed) or a later `origin/release/next`. Record its sha after a fresh
  fetch.
  - **WAITS-ON**, each printed by the brief's table:
    - `cell_bindings.py` and `campaign_bindings` stand, and `cell_terms.py` and `scoring/evaluators.py` are gone;
    - `JudgeSend` and `ArmRecord.fold` stand;
    - `lock_criterion` is gone from `origin.py`;
    - b1a's `Step` is the STEPS tail.
- **ORDER:** four links, numbered 3 to 6 after b1a's two, each pushed green on `wip/b1b` alone.
  3. **[no L] Function rows carry one answer contract.**
     - `Function.contract: AnswerContract` absorbs the ten flat matcher fields. `matcher_of`, `_matcher` and
       `scoring_matcher` go.
     - Names split from callees.
     - `two_valued` becomes `value_set`, with one walk deriving each expression's range (`lo`, `hi`) and scope.
     - The unit rule moves here, one rule for every part: a binding's unit for its mean, else `rate` where the
       value set is within `{0, 1}` or the part averages such a value, else `score`; never "the top call is a gold
       row". `potter/graded-fitness-resumed` reads `rate`; that move is accepted, by rendering alone.
     - The verdict corpus moves to `function_verdicts.py`; `declared_two_valued` becomes `within_value_set`.
     - Potter's key may move by `catalogues.py`'s contract notes alone, with its un-run delta.
  4. **[L, SC] The map, the grade, the bound record and the evaluator id.**
     - `CampaignConfig.evaluator`, folded per name. `graded_parts` is permanent and is role word → part name only:
       `fitness`, `composite` and `hit` (the readers' own words). A charge reads the role part's derived `lo`;
       compile refuses a role part with none. `direction` lands with E1.
     - The rows `clamp`, `keep` and `median`; `rows=origin` over the origin's unerrored rows; the grammar for a
       parenthesized generator part and `rows=`.
     - The lock becomes `EvaluatorBoundRecord`. `origin` is the root's reference read on every fork. Pending is per
       aggregate text: the root's read files every pending one, and one a fork or `--set` adds later is filed at
       the first run resolution that compiles it. Only a lens reads a live value. It refuses, by name, an aggregate
       over no row or a value a part raises on.
     - The grade's end shape is `parts`, `unscored` and `readings`.
     - `scored(part)` is per reader. On an errored cell a binding is present where it was measured (billed
       channels included), and a charged error gives each role part its derived `lo`.
     - The lens is `evaluator:<name>=<expression>`. Only the matcher picker and the weight dials go: the masthead's
       criterion line and the lens's expression editor stay, and the scoring step edits the evaluator text.
     - The closure id (text, called revisions, each binding's source, a reading-bound rank's producing part, each
       judge binding's fingerprint, bound values filed or live, and whether a role names it) and the evaluator id
       replace `scorer_id` everywhere. Compile refuses two parts calling ranking rows.
     - `CellBinding.dial`, `primary` and `direction` go; `ScalarAs` goes with `scoring`.
     - The step translates key by key, stamps as `fold_layers` does, and every filed `scorer_id`. A holder it
       cannot translate drops whole, never relabelled as the defaults' map: a campaign is wiped with every campaign
       a fork joins to it, and a draft drops; each is named and counted. An account `dataset.yaml`/`family.yaml`
       never drops: a key the step cannot translate refuses the landing, named.
     - `config_leaf_fields` rises by 1 (the knob), with its reason.
  5. **[L, SC] The fold is `ArmFold.levels`.**
     - `cell_fold.py` and the round evaluators go.
     - The round's values become the defaults' parts: `mean_latency: average(latency)` and its kin, and `recall_at`.
       Per-node recall and cache hits stay, each one part keyed by node.
     - "Formula terms" stays as `criterion_reads`: the bindings the composite reads, each with its level.
     - The composite's unit is derived, so a composite equal to a 0/1 fitness reads as a rate.
  6. **[L, T, SC] Closure ids.** Each one-number key reads its part's closure id, the sample fold's `hit` included;
     `cell_key` reads the ids, and `build_specs.py` freezes them. The step re-keys no banked L4 cell: it names
     and counts each seat a new outer will buy again, with its billed cost.
- **Holdout:**
  - you write the named re-points in `offline_run.py`, `gatehouse/faults.py` and `gatehouse/layering.py`;
  - the knob hunks are the lead's `briefs/b1b-holdout.patch`, applied at link 4 and never staged.
- **No new test.** No lander file: `CHANGELOG.md` and `roadmap.md` ride the report.
- **Keys:**
  - L moves at links 4, 5 and 6; T at 6 alone; SC at 4, 5 and 6.
  - Behaviour keys move only where the brief names the file, each with its un-run delta.
  - Decisions are UNMOVED on every leg, and so are requests, except link 3's named unit move.
- **Stop-ifs:**
  - a leg's count of scored cells moves;
  - past the bound record, a charged cell's role part is not its derived `lo` (0.0 on every shipped map);
  - a translated or re-graded grade is not bit-equal, or a translated stamp or id differs from a re-fold's;
  - a potter request moves at link 5.
- **Push:** `wip/b1b` after every commit and a `wip:` save every ~20 minutes, then `arc/b1b`. **Report:**
  `out/b1b-report`. Push nothing else. No paid call. No xdist, no WSL gate.
