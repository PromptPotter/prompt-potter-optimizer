# rv5: what decides, and what is said about it

Read `2f30c5239..2fbe1c606`. **Six findings, one of them serious; the races, the grading and the levels hold.** Nothing in the tree was changed and nothing was paid: every run below is on the offline world (`scripts/offline_run.py`, `offline_world.py`) or is the real CLI inside it. "Base" is `2f30c5239`.

## 1. Start refuses a formula that divides by what the origin leaves open, and blames the reply (serious)

**Who:** anyone whose role reads a normalized gain, an error reduction or a log ratio against the origin. No run starts, and the advice given (grade a number by `gsm8k_match`) has nothing to do with the cause.
**v0.9.2:** no; its formulas had no parts and no `rows=origin`. **Base:** no; all four start and run a round.

Four evaluators over `justlogic/d234`, a campaign started on each:

```
objective: clamp((fitness - average(fitness, rows=origin)) / (1 - average(fitness, rows=origin)))
base  RAN rounds_budget, 1 of 1 rounds
tip   REFUSED OperatorInputError The evaluator part 'objective' raised on its cell: ZeroDivisionError: division by zero.
      That is a reply of words, which a target may give, and it would end the run: grade a number by `gsm8k_match(...)`
```

The same answer for a `gain` part read by `objective`, for `1 - (1 - fitness) / (1 - average(fitness, rows=origin))`, and for `log(tokens) / log(average(tokens, rows=origin))`.
**Refuted?** An origin measured at exactly 1.0 would raise in truth, but here nothing is measured: the 1 is made up. A part no role reads is not refused.
**Root:** `application/pipeline_resolve.py::Resolution._refuse_reply_raises`. An origin value not yet measured is unknown. A proof may refuse a raise the *reply* causes, never one that follows from the `1.0` it hands `_compiled`.

## 2. `null` over a value that has a shipped default refuses the start (minor)

**Who:** anyone who types `null` to go back to the default, as the CHANGELOG invites ("`null` over a dataset's value clears it, in a start's overrides and in one root's").
**v0.9.2:** no for `optimization.arm_gate` (the start runs under the default); it had no `--root`, and refused `config.dataset_split.*` on a dataset name in its own words. **Base:** no; the starts run (a null typed with `--set` was ignored there).

```
$ python -m promptpotter new justlogic/d234 --max-rounds 0 --set config.optimization.arm_gate=null
Error: optimization.arm_gate: Field required
$ python -m promptpotter new justlogic/d234 --max-rounds 0 --root a:config_overrides.arm_gate=null
Error: optimization.arm_gate: Field required
$ python -m promptpotter new justlogic/d234 --max-rounds 0 --set config.dataset_split.demo=null
Error: dataset_split.demo: Field required
```

Right: `arm_gate` and `dataset_split.demo` take the value of `defaults.yaml`. A `--config` file with `dataset_split: {demo: null}` is refused alike, where the base gave the default.
**Refuted?** `optimization.nodes=null` and a node's knob clear as said, since nothing is required there; a fork's `null` over a node's knob clears on both trees.
**Root:** the null is laid over the defaults as well as over the dataset. `domain/layer_fold.py::_laid` says "the layer below shows through"; `application/datasets/authored.py::ConfigLayers.folded` should make that true, so that a null takes off the layers above the defaults and leaves the defaults.

## 3. One fork under another formula takes the whole dataset's comparison away (minor)

**Who:** anyone who reads `evidence` over a dataset, or over two campaigns, when one campaign has a fork graded by another formula: no row of any campaign is answered.
**v0.9.2:** not driven; by reading no, its `comparison_grader` leaves such a campaign out and refuses nothing. **Base:** no; it answers with both campaigns.

Campaign A with a fork under a changed `fitness`, and campaign B under the first formula:

```
$ python -m promptpotter --json evidence justlogic/d234
base  both campaigns' rows
tip   {"code": "log_criteria_differ", "message": "No comparison reads a campaign graded under two evaluators:
       A's origin by evaluator_20f6d4d0, its line by evaluator_3b001e19. Read it alone, or compare ..."}
```

The CHANGELOG does tell the refusal of A beside another campaign. But the `--graded-by` help says of a subject under another evaluator that it "is named in `unread_subjects` and said why, never a refusal of the read". `evidence/CLAUDE.md` promises the same and states the refusal in the same sentence.
**Refuted?** Only naming the campaigns one by one avoids it. **Root:** `application/evidence/head_to_head.py::_compared`. A campaign under two evaluators should be an unread subject with its reason, as one under another evaluator already is, and the rest be compared.

## 4. A misspelled answer field passes Start, and the run halts after it has paid (minor)

**Who:** a dataset with object answers whose formula names a field that all, or some, rows lack.
**v0.9.2:** not driven. **Base:** for a whole reply against one field (`em_match(predicted, field(ground_truth, "lable"))`) no, it refused at Start, if by a wrong reason. For `field(predicted, ..)` against `field(ground_truth, ..)` yes, the same.

```
answers {"label": "TRUE", "w": "1"},  fitness: clamp(em_match(predicted, field(ground_truth, "lable")))
base  REFUSED at Start (`em_match` grades one answer span ...)
tip   started; origin 3 cells bought, 3 ungraded: "a matcher read a gold the row does not carry"; ends panel_hole
```

With `field(predicted, ..)` and the field missing on a third of the rows (both trees), the origin is cut off after 7 of 14 cells and the held-out pass is bought and ends "no reading — past tolerance". `resume` cannot mend it. The CHANGELOG says the formula is proven "on every answer of your bank it compares, one field at a time included".
**Refuted?** The run names the reason and grades nothing falsely; time and money are lost. **Root:** `application/scoring/formula/compiler.py::_gold_graded`, which takes a gold the row does not hold for one that needs no refusal. A role's gold that is absent is a row it cannot grade, and `refuse_gold_outside_contract` should name those rows.

## 5. One `evidence` answer is graded by two formulas (minor)

**Who:** the reader of a campaign whose fork runs under another formula, read alone: `fitness` in the subject table and `fitness` in the bench row are two quantities.
**v0.9.2:** not driven; by reading no, one scorer graded the read. **Base:** no; both under `evaluator_20f6d4d0`.

```
$ python -m promptpotter --json evidence --subject A
evaluator_id evaluator_20f6d4d0     subject A: cells graded 0 or 1
head_to_head row A: evaluator_3b001e19, origin fitness 0.20 [0.05, 0.56], unit "score"
base: the row is evaluator_20f6d4d0 too, origin 0.20, unit "rate"
```

**Refuted?** The row carries its own `evaluator_id`; the answer's top-level one does not hold for it. **Root:** `application/evidence/head_to_head.py::comparison_grader`, the one owner of what grades a read. `head_to_head.py::_read` picks the live line's evaluator beside it; the two should be one choice.

## 6. The `--graded-by` help names the campaign, the code takes the cycle (minor)

**Who:** a reader of `evidence --help` or the API's description. **v0.9.2, base:** no; there the campaign's own evaluator graded, as the text says.

```
help: "The subject, in `subject`'s grammar, whose campaign's evaluator grades the read"
--graded-by A          -> evaluator_20f6d4d0
--graded-by A::<fork>  -> evaluator_3b001e19
```

**Root:** `domain/read_inputs.py`, the description of `graded_by`: it should say "whose cycle's evaluator".

## Claims tested and true

- **CAPO settles no earlier than the floor.** Blocks of 5, race of 10. Three arms: floor 4 settles at 5 cells on both trees; floors 10 and 15 settle at 5 on the base and walk all 10 at the tip. Six arms: the same on both.
- **The other four optimizers do not move.** capo-pobb (3 and 6 arms), potter (2, 3, 6), gepa and levi, each with a floor below, at and above the race: rounds, crowns, cuts and cells are equal on both trees.
- **The full offline run** ends on both trees with the behaviour keys and estimator corpus each one ships.
- **CAPO under `arm_gate: author`** is refused at Start with the shipped `beaten_on`, and named rightly; the base started it.
- **Out of form with its error:** a lone blank, 4 of 4, 5 of 5 and 8 of 10 do not stop an origin; 6 of 6 and 9 of 10 do.
- **A silent reply** scores what the formula gives an empty answer (0 here), blank or empty; `true` and `**True**` match TRUE on both trees.
- **The span** is that of the field the part was handed. `fitness` and `hit` are the same on both trees for the 18 reply shapes tried.
- **A gold field out of contract** is refused and names rows, for `gsm8k_match` on one field, where the base ran it. An object gold scored by one text field now starts; the base refused it for the whole object.
- **A fork under another formula has one number and one name:** 0.55 in round 1 and 0.20 → 0.60 on the bench, in the terminal, `readout.log`, `cycles` and REST (dashboard, round, hierarchy). A rewind of it keeps its formula. The change of formula at round 1 is said in the round's panel.
- **A verify line** names its parts and reads the same when asked again; a second `held-out` is refused as already graded.

## Seen, not proven

- `_compared` also reads roots merely *running* beside those asked for, so another campaign in flight could refuse a read that did not name it.
- `compiler.py::_span_filer`: a field that holds no known label files `no_label`, which counts as out of form, although the comment says one field "departs from none". A strict origin might stop on it.
- The race's floor counts cells walked, the election's cells scored: errored cells may leave a small field short (`fc1` says so).
- `refuse_untasked` on a fork: my CAPO campaign with `task_framing: off` still ran its fork, on both trees. I did not reach the state `pe1` describes, so its claim is neither confirmed nor denied here.

## Not read or not driven

`replies.py` and the rest of `sample_measurement.py` (rv4's), the webapp beyond text searches (no page was opened), the script and test diffs, an in-place `resume --from` on the changed line (refused, since the line had moved to its rewind), a `null` sent by REST or typed on a page, the check-in's offer of `fields`, a gold graded by a model, and most of the CHANGELOG lines outside this area. v0.9.2 was run for finding 2 only.
