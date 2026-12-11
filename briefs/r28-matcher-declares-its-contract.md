# r28-matcher-declares-its-contract: a matcher grades only golds it can tell apart, and a changed contract is a new grader (R28, whole)

**BASE:** `d1526bc71` (= `origin/release/next`; if `git merge-base --is-ancestor d1526bc71 origin/release/next`
fails, stop). Every file:line and count below was read there with `git grep` / `git show`; nothing was run on the
planner's tree. Recount in your census. `common.md` binds you; where it differs, this brief wins. **It differs
three ways:** (1) data: NO wipe; a reshape ships ONE step in `application/maintenance/steps.py::STEPS` (none is
expected here, see Keys); (2) "rows to file" and "three cuts stop the chain" do not apply inside this root: a
holder of the root outside Owns is added to Owns and named; (3) no "Next pass". `gate.py --against` takes a
revision, no `/tmp/hb` home.
**Keys at BASE:** potter `e843554d9d68b483`, capo `a3e741dc8bb01677`, capo-pobb `d1ee8a76e7548dac`, gepa
`7388a61ecd16a781`, levi `9a14d5c1888471d6`, estimator `3f9308d1ccaa0e83`, `WORLD` `5`; landing
`9ab505120376e654`.
**Keys that move, named (expected, fine; never a reason to cut a link):**
- **T, the grader's id of two matchers' datasets:** `scoring/formula/compiler.py::auto_scorer_id` (:355–366)
  hashes the formula TEXT, `MISS_COST_SHARE` and the judge instrument. It does not know a matcher's code changed.
  Link 2 makes a matcher's contract revision part of the id, so every `scorer_id` of a formula calling
  `em_match` or `gsm8k_match` moves, and no other. Shipped holders of those formulas:
  `research/datasets/promptpotter-self/family.yaml:147` (the L4 panel), `trec-coarse-8b/dataset.yaml:50`,
  `hotpotqa-distractor/dataset.yaml:54` (`em_match`); `bbh-multistep-arithmetic-8b/dataset.yaml:46`,
  `bigbench-multistep-arithmetic-two/8b/dataset.yaml:41` (`gsm8k_match`). No `assets/datasets/` definition
  calls either.
- **T, the L4 cell key of the two matchers' panels (settled by the critique of 12-11 from reading
  `d1526bc71`; the census confirms it on a built home before link 2).** No input of
  `domain/l4/cells.py::cell_key` (:65–70; one caller, `inner/spawn.py::panel_rows` :211) names a scorer id:
  the root cycle id (`mint.py::root_cycle_id_of` :100–102) hashes `origin_hash` (:149–154: what the origin
  sends over its search rows) and `config_map.py::measured_address` (:104–109), a dump of
  `domain/campaign.py::RunSpec` (:152–164: dataset hash, seed, loop patch, environment), which holds a
  formula's TEXT at most; `domain/treatment.py` names no scoring. So the key is BYTE-EQUAL across link 2, and
  a banked outer cell on an `em_match` or `gsm8k_match` inner dataset would be replayed as the current
  grader's. Unlike a target answer it is not re-graded at read (read the outer replay and say so): an outer
  cell's answer is its inner run's outcome, scored under the old matcher. That is the root's own defect, one level up, and link
  2 closes it: `cell_key` takes the inner formula's contract revisions by the same canonical rule as
  `auto_scorer_id` (those past the first; none adds nothing). Then every banked cell of an `em_match` or
  `gsm8k_match` panel re-keys (void: last paid, two C0s, $0.83; the L4 panel
  `research/datasets/promptpotter-self/family.yaml:147` is one), and every other panel's key is byte-equal,
  pinned as a literal. Say so in the report's first line.
- **The offline L4 legs grade their inner runs by `em_match` (critique, 12-11; the first draft said no leg
  calls either matcher).** `scripts/offline_run.py:302` runs the `promptpotter-self` family (`pin`, `e2e`), whose
  `inner_campaign.scoring` is `em_match(predicted, ground_truth)` (`family.yaml:147`), over label golds. So:
  (a) `em_match`'s `reads` and `form` stay BYTE-EQUAL (they ride `Matcher.note` into L1's request on those
  legs: a reworded one moves potter's fingerprint); its changed contract is said in `gold` and `ports`, which
  no request carries; (b) link 1 moves no verdict on a label gold, so those legs' decisions stand: prove it
  per leg; (c) link 2 moves those legs' `scorer_id` and their seats' cell keys, so every DERIVED file that
  names one moves (ruler, sample fold, filed passes, the outer bank's sample keys): expected, named per leg
  and field in the report. If a scorer id or a cell key also sits inside a traced REQUEST or DECISION
  (`offline_run.py:1515` already cuts the instrument id out of the estimator's trace: read how), a
  fingerprint moves: then a behaviour key rides this root, `behaviour_keys.json` is regenerated in link 2
  and the report's first line names which of P and B moved and what it voids. Establish which, by
  `gate.py --against d1526bc71 --derived` on a scratch commit of link 2, BEFORE building its facts.
- **Must NOT move otherwise:** every behaviour key and `WORLD` (the straight legs grade by `label_match`,
  `scripts/offline_world.py:799`; `label_match`'s `score`, `answer`, `reads`, `form` and `ports` stay byte-equal,
its `grades` alone narrows; behaviour keys trace the optimizer packages and their toolkit, `offline_run.py::unrun`
:2136–2152, so `matchers.py`'s source is in no key; no file under
  `application/optimizers/` is opened: `potter/dispatch/injections/catalogues.py:50` sends `Matcher.note`
  (`reads` + `form`) to L1, so a reworded `reads` of `em_match` or `gsm8k_match` changes potter's REQUEST on
  those datasets, never its key). The landing key: `Matcher` is no `KINDS` row. If `build_specs.py` moves it,
  name the row and stop the link.
**ROOT (the invariant):** a matcher declares its whole contract: the golds it grades (`Matcher.grades`), how it
reads a gold and a reply, and a revision of that contract. A gold its contract cannot tell from another answer
is refused where a run is bound, named by row, never compared. A reading graded under another revision is
another grader's, and every reader knows it by its id.
**PROBE (none existed; these are it):**
- the rule `tests/rules/test_scoring_formula.py::test_every_gold_a_matcher_grades_is_one_it_can_tell_apart`
  (you add it, link 1): for every registered matcher and a table of hostile golds (`A`, `the`, `An`, `.`,
  `1/3`, `-1/2`, `1,000`, `3`), where `grades(gold)` is true a reply stating the gold in the matcher's `form`
  scores 1.0 and a reply stating another table gold scores 0.0. **Expected at BASE: 3 matchers fail (`em_match`
  and `gsm8k_match`, the two rows, and `label_match`, below) → 0.** The rule does not exist yet: write it FIRST, run it at BASE in the census
  and report the measured count. If `math_match` or `aime_match` also fails it, that is this root's too,
  fixed in link 1 at revision 2.
  **`label_match` FAILS it on the gold `.` (critique, 12-11; read, not run: confirm in the census).**
  `_label_match` (:76–104) strips a reply's trailing full stop (`removesuffix(".")`) and not the gold's, so a
  reply `**.**` reads `""` against `"."`: 0.0, and likewise every gold ending in a full stop (`U.S.`), while
  `grades=_scalar` (:378–380, :400) admits them. This is the same defect as the two rows and it leaves NO
  remainder: the fix is the contract, not the grader. `label_match.grades` narrows to the golds its own
  `score` can hit (a gold `g` grades where `_label_match` of `g` stated in the matcher's form against `g` is
  1.0: say it as that one expression, so it cannot drift from the scorer). `_label_match`, `reads`, `form`,
  `ports` and so `Matcher.note` stay byte-equal: no request, no decision, no key, no id moves, and its
  revision stays at its first (a revision counts verdicts, `score` and `answer`; `grades` is what the bind
  refuses). The proof that nothing moved is `--against`; the census scans every shipped `label_match` bank
  and the offline world's golds for one ending in a full stop (a shipped bank holding one has scored that
  row 0 on every run: name it, and fix the gold in its definition here, with its `dataset_hash` move said).
- the rule `test_a_matchers_verdicts_move_only_with_its_revision` (you add it, link 2): per registered
  matcher, a pinned literal digest of its verdicts over the hostile table crossed with itself, keyed by
  `(name, revision)`. A changed verdict under an unchanged revision is red. Without it the revision is a
  number someone remembers to raise: the defect the root exists to end.
- `git grep -cE "extract_gsm8k_number\((ground_truth|gold)\)" -- promptpotter` **2 lines / 1 file → 0** (a gold
  read by the reply's fallback reader).
- `git grep -cE "\.grades\b" -- promptpotter` **3 lines / 1 file, all in `matchers.py`** (a draft alone asks
  the contract) **→ the bind asks it too:** the def link 3 adds is called once in `pipeline_resolve.py`
  (`git grep -c "<its name>(" -- promptpotter/application/pipeline_resolve.py` 0 → 1).
**ROWS IT CLOSES (2 of 2; ledger titles):** **`em_match` hits on an empty normal form** · **`gsm8k_match` reads
a fraction gold as its last number**.
**WHAT STAYS OPEN OF THIS ROOT:** nothing (`label_match` included: see PROBE). `roadmap.md`'s "Scorer presets"
(#102) cites § R28: report the sentence that line should now carry; never edit `roadmap.md`.
**RUNS NOW**, beside r04, r13, r23, r29, r30 (critique, 12-11: it holds; links 1 and 2 are in files no running
chain opens). Its files are `scoring/formula/{matchers,compiler}.py`, `shared/answer_text.py`,
`domain/l4/cells.py::cell_key` and their rule file: none is theirs. It crosses running chains at THREE single
lines, each named for the lander in the report: (1) r23, `pipeline_resolve.py::Resolution.proven_scorer`
:414–420, a file r23 owns whole and a def its root rewrites ("its scorer's proof"): the check itself is a def
in `matchers.py`, so the lander re-seats one call; if `proven_scorer` is gone at your base, put the call where
the scorer's proof now lives and name it; (2) `inner/spawn.py::panel_rows` :211, one argument to `cell_key`
(r04 works in `_open_seat` :226–242, r13 in :335–344, r23 at :127, r29 adds a def: none holds :199–212);
(3) `shared/errors.py`, one literal (r23's amended brief adds a typed refusal there too).
**FOREGROUND:** never end your turn on a running background sub-agent or command. **PUSH**
`HEAD:refs/heads/wip/r28-matcher-declares-its-contract` after EVERY link and every ~30 minutes inside one (a
model limit killed four chains on 12-11 with nothing pushed). **THE BAR:** readability first. **Model:** Fable
(what "stale" means for each stored reading is the work; the code is small).

## Why
- Architecture §0, honest traces: "every number is what was measured". A choice dataset graded by `em_match`
  reads a hit for any bolded article or full stop, and a fraction dataset graded by `gsm8k_match` reads `**3**`
  as right for `1/3`. Both are numbers nobody measured.
- §0.5: "Fitness is formula- and mode-relative, and the backend serves every score." A score is relative to its
  grader, and today the grader's id is its formula's text: fixing `_em_match` leaves every stored `scorer_id`
  as it was, so `mask/load.py::mask_reading` (:55), `domain/verification.py::VerificationPass.answers` (:42–45)
  and `intelligence/indexes/sample.py:149` read grades of the old matcher as the current one's. That is a state
  the system can enter and not report.
- **How the archive knows.** The archive is filed by the dataset a row measured. An answer
  (`domain/archive_row.py::FiledAnswer`) holds what was MEASURED (`cell`, the reply) and the `grading` it was
  filed under (`Grading` :59–63: the scoring FORMULA's text and its judges), which a read opens it by
  (`views/measurement_log.py:167`). It files no matcher verdict, so the planner reads no archive answer as
  stale: a reader grades the filed reply under the filed formula with ITS matcher (`bench/resume.py::_regraded`
  :62–70). The matcher's revision is therefore NOT filed on the answer (no archive reshape, no step): it is the
  reader's, and it is in the reader's `scorer_id`. What goes stale is every FILED GRADE and every reading keyed
  by the old id; link 2 makes the id say so. **Settled (critique, 12-11; read at `d1526bc71`):** no field of
  `MeasuredCell` banks a matcher's score. Its fields (`domain/scoring.py:204–219`) are the sample, the gold,
  the reply, the error and `pipeline`; `PipelineData` (:133–155) holds timings, tokens, diagnostics, the
  ranking, turns and `judge_readings`, which are a JUDGE's grades, keyed by the judge instrument the id
  already hashes (`stable-api.md:37`'s "evaluator terms" are these). So no archive row is stale, no reshape,
  no step. **The one banked value that IS a matcher's verdict and cannot be re-graded is an L4 outer cell**
  (its answer is an inner run's outcome): it is keyed by `cell_key`, which link 2 moves (see Keys).

## Census first (no commit)
- Both rows' Re-tests at BASE: `em_match("**The**", "A")` and `gsm8k_match("**3**", "1/3")`,
  `("**0.3333**", "1/3")`, `("**1/3**", "1/3")`. The existing fact
  `tests/rules/test_scoring_formula.py::test_the_exact_matcher_normalizes_as_squad_does_but_a_number_keeps_its_point_and_sign`
  (:183–195) PINS the defect: `("**A.**", "a")` and `("**the**", "a")` are asserted 1.0. They flip in link 1.
- **Every on-disk holder of a `scorer_id`, by `KINDS` row** (`infrastructure/data_root.py`): the ruler
  (`domain/ruler.py:28`, row :312), the sample fold (`archive_queries.py::SampleFoldRow`, row :335), a filed
  verification pass (`domain/verification.py:33`), a campaign's `BenchSet` (`domain/campaign.py:30`), a cycle's
  result (`domain/stop.py::CycleResult`), `SampleScoredRecord.result` (a grade with no id beside it: say what
  names its grader). `RoundClosedRecord.sheets` is NOT filed (`records/rounds.py:39`, excluded). For each: who
  reads it, and what that reader does on an id it does not hold (re-grade from the archive answer, re-fit,
  refuse, or re-send). This table is the report's centre.
- **Read first, unverified by the planner:**
  - how an outer run replays a banked cell (the pin's `instrument`, `l4/cells.py:41–52`): confirm the settled
    T answer above on a home you build (one banked `em_match` cell under BASE's key is NOT replayed at the tip);
  - what a `resume` of a campaign graded under the old id does: `bench/resume.py` re-grades each round under the
    current scorer (:93–100) and raises `ResumeDivergenceError` (:177) where a decision re-derives otherwise.
    Name the outcome (resumes, forks, or refuses) on a leg you build with one flipped cell;
  - whether a held-out pass whose id moved is re-sent (`bench/line.py:621–627`) and, if so, that it replays
    from the archive at no model cost (replay is by content);
  - where "`MATCHERS` is fenced byte-equal for P" lives (the ledger's heading says so; `gate.py --against
    d1526bc71` names the fence if you trip it);
  - each shipped bank above, scanned for a gold link 1 would refuse (a choice letter `A`, an article, bare
    punctuation; `trec-coarse-8b/README.md:15` claims none). A shipped definition that would refuse its own
    bank is fixed here by naming the matcher its golds fit, with the id move said.

## Links (one commit each, in this order)
**Doors:** a run is bound at one place, `session.py::scorer_setup` (:61–71) → `Resolution.proven_scorer`, from
all five entry points (CLI `new` / `resume`, `/potter-run`, `embedded_run.py`, REST, the webapp's Start). A
check-in draft offers matchers through `fitting_matchers` (`matchers.py:555–559`; `draft_build.py:167`,
`draft_patch.py:145`). Links 1 and 3 land below those; no adapter gains a rule.

### 1. A matcher grades only a gold it can tell apart [T: none yet; the scores of two matchers move]
- **Wrong:** `matchers.py::_squad_normalize` (:112–115) strips `a|an|the` and punctuation, so a gold of `A`
  normalizes to the empty string and `_em_match` (:118–121) answers 1.0 for any span that also empties
  (`**The**`, `**.**`); `em_match` declares `grades=_scalar` (:428), which admits it. `_gsm8k_match` (:30–33)
  reads the GOLD with `extract_gsm8k_number` (`shared/answer_text.py:80–83`), whose fallback is "the last
  number in the text" (`_last_number` :75–77, `NUMBER_RE` :20): a gold of `1/3` reads as 3, and its `grades`
  (:461) passes it by the same reader.
- **The decision:**
  - A gold is read by a GOLD reader, never the reply's fallback: for `gsm8k_match`, the `#### N` field or a text
    that is one number whole, where a number is an integer, a decimal or a fraction `p/q`, compared as the
    rational it denotes (stdlib `fractions.Fraction`; a float compare of `0.3333` to `1/3` stays a miss: the
    row's re-test says 0.0). The reply reader takes the same number grammar, so `**1/3**` against `1/3` is 1.0
    and `**3**` is 0.0. `aime_match` (:40–53) already reads its gold strictly: leave it, and let the probe rule
    prove it.
  - `em_match.grades` is "one answer span whose normal form is not empty"; `_em_match` no longer needs its
    `span and` guard to hide the empty compare once no graded gold is empty: keep the guard only if the rule
    needs it, and say why.
  - Each matcher's `gold` sentence and `ports` say the new contract (a departure from the ported grader is named
    there: `_validate` :537–549 requires it). Of `label_match` (:397–410) only `grades` and its `gold`
    sentence change (see PROBE); every other field and `_label_match` are byte-equal.
  - **No new swallowed fault.** `scripts/gatehouse/faults.py` (:35–41, r30's file) lists by def every
    `except` in `matchers.py` that turns a fault into a value. Write the gold and reply number readers so a
    text outside the grammar is a non-match by the regex, never a caught `ValueError` or
    `ZeroDivisionError` (`q` of zero is outside the grammar; `grades` refuses it). If one `except` is
    unavoidable, it needs a row in r30's table: name the def and the line for the lander, do not edit it.
- **Holders:** `matchers.py:30–33, :107–121, :378–380 (`_scalar`), :422–438, :457–468`;
  `shared/answer_text.py:19–20, :75–83, :99–100 (`span_number`)`; `_number_answer` (`matchers.py:316–323`);
  `tests/rules/test_scoring_formula.py:112–113, :153–157, :183–195, :297–304`; `docs/developer/stable-api.md:37`;
  `docs/research/benchmarks.md:36`.
- **Probe:** the rule above 2 failing matchers → 0 · the two grep probes · both rows' Re-tests.
- **Named move:** `drafted_matcher` (:562–567) drafts another member for a bank of choice letters (the first
  whose gold fits, in declaration order: `label_match`): the fact at `test_scoring_formula.py:297–304` gains
  that row.

### 2. A matcher's contract revision is in the grader's id [T: the two matchers' `scorer_id`s]
- **Wrong:** `compiler.py::auto_scorer_id` (:355–366) cannot tell link 1's `em_match` from BASE's.
  `Matcher` (:339–376) declares everything a reader asks except which contract it is.
- **The decision:** `Matcher.revision` (an integer the member declares; it rises when `score` or `answer`
  would give another verdict for some gold and reply; a narrowed `grades` refuses a bind and changes no
  verdict, so it raises none). The pinned-verdict rule in PROBE is what holds a member to it. `auto_scorer_id` hashes, beside the formula, the
  revision of each matcher the formula calls that is past its first (`matcher_of` :597–606 already finds the
  call; a formula calling two members names both). A member at its first contract adds nothing, so every id of
  a formula calling neither changed matcher is byte-equal to BASE: this is the id's canonical form, the rule
  `per_cell or None` already follows there, not a compatibility read. `em_match` and `gsm8k_match` declare
  revision 2. A third-party member (`ENTRY_POINT_GROUP`, :391) declares its own; `_validate` refuses a member
  with none.
- **What each holder then does (prove each with a fact on a home you build under BASE's id):**
  - an archive answer: valid, re-graded at read (no fact filed changes);
  - the ruler and the sample fold: a span or row under the old id is not this grader's (`sample.py:149`
    already refolds on a foreign `fk`; say what the ruler does and that δ is re-fit, never carried);
  - a filed verification or bench pass: `answers()` is false, so the pass is re-read from the archive;
  - evidence: two campaigns across the revision do not pair (`BenchSet`: "two compare only where every field
    agrees"), and the read says which grader each was read under;
  - a filed election and a filed grade stay what was decided and graded THEN, under an id the line names or
    the cycle's wiring names: never rewritten, no step.
- **Probe:** a rule: `auto_scorer_id` of `em_match(predicted, ground_truth)` at BASE ≠ at the tip, and of
  `label_match(predicted, ground_truth)` and `aime_match(...)` byte-equal · `git grep -c "revision" --
  promptpotter/application/scoring/formula/matchers.py` 0 → one per member.
- **"A first-revision matcher adds nothing to the id" STANDS (settled, critique 12-11).** It is one hash with
  one canonical form, read by no second reader, so it is not a compatibility shape; and the alternative
  (every called matcher's revision always in the id) re-keys every ruler span, sample fold, filed pass and
  pairing on every dataset to say nothing new about `label_match`, `math_match` or `aime_match`: paid
  measurements thrown away for a spelling. What makes the claim checkable: the rule pins LITERAL ids (the
  five shipped formulas' old and new, and `label_match`'s, `math_match`'s and `aime_match`'s as they read at
  `d1526bc71`), never an id computed on both sides of the assert.
- **L4, the same rule one level up (see Keys):** `domain/l4/cells.py::cell_key` gains the inner formula's
  revisions past the first, passed at `inner/spawn.py::panel_rows` :211 from the plan it already holds
  (`plan.cycle.config.scoring`). One def, one call line. A fact with literal keys: a seat on a `label_match`
  dataset keys as at `d1526bc71`; a seat on an `em_match` one does not. Do not exempt L4, and do not put the
  `scorer_id` itself in the key (it would void every panel for the reason above).

### 3. A gold outside its matcher's contract is refused where the run is bound [no key]
- **Wrong:** `Matcher.grades` is asked by a check-in DRAFT alone (`fitting_matchers`, 3 hits in `matchers.py`).
  A `new` on an install or research definition, a `resume`, an embedded run and an L4 seat bind a scorer to a
  bank no one checked: `Resolution.proven_scorer` (`pipeline_resolve.py:414–420`) proves the formula's terms
  are owned and stops; `Resolution.labels` (:458–464) already reads the bank's truths beside the matcher.
- **The decision:** one def in `matchers.py` answers, for a formula's matcher and a bank's truths, the rows
  whose gold it does not grade; the scorer's proof calls it where it holds a bank (`self.bank`, :400) and raises
  an `OperatorInputError` naming the matcher, its `gold` sentence, the first rows by id and the count. A
  resolution with no bank (a draft before Start, an outside-run read) proves what it holds, as
  `refuse_unrunnable` does. The listing says it before a launch does: `datasets/startability.py`'s reading of a
  definition (`DatasetReading`, :100–112) carries the same refusal where it already reads the bank, so a
  dataset that cannot start reads unstartable with its reason, on every surface that lists it.
- **The code:** one literal, `gold_outside_contract`, in `shared/errors.py`'s `Served422` (:133–143).
- **Parity:** the refusal is raised at the bind, below all five doors. A fact per door family, red first: the
  terminal's `new`, the REST launch and `embedded_run` on a bank holding one `A` under `em_match` each serve
  the same `Refusal`; `/potter-run` rides the terminal's; the webapp reads the listing's.
- **Probe:** the third root probe · the row's "refused at check-in and named, never compared": a spy fact that
  `_em_match` is never called for the refused bank.
- **Generated, same link:** `python scripts/build_specs.py` and `build_ts_types.py` (the code's literal and any
  listing field reach OpenAPI and the webapp's types). The landing key must be a fixpoint.

## Owns
`promptpotter/application/scoring/formula/matchers.py`, `scoring/formula/compiler.py::auto_scorer_id` and its
two callers (:310, :455–458), `domain/l4/cells.py::cell_key`, `shared/answer_text.py` (the number readers),
`tests/rules/test_scoring_formula.py`
(the matcher facts) and your new facts, the research definitions named above if their own bank refuses,
`docs/developer/stable-api.md:37`, `docs/research/benchmarks.md:36`, `docs/operations/datasets.md` where it
says what a matcher grades, § R28's two rows.
**Shared files (edit only the named line or def):**
- `application/pipeline_resolve.py::Resolution.proven_scorer` (r23 owns the file): ONE call.
- `application/inner/spawn.py::panel_rows` :211: ONE argument. `domain/l4/cells.py::cell_key` is yours.
- Facts that hold these names at `d1526bc71` and the first draft did not list (recount; edit only the
  assertion your change moves): `tests/edges/test_bench_line.py`, `test_checkin_draft.py`,
  `test_formula_grading.py`, `test_landing_steps.py`, `tests/rules/test_search_point.py`.
- `shared/errors.py` (R17's file; `served-code-rows` landed its table): ONE literal in `Served422`.
- `application/datasets/startability.py` (R20 edits `_offer`; R17 its `DatasetUnstartableError` raises): the
  reading's one clause.
- `domain/ruler.py`, `intelligence/indexes/sample.py`, `domain/verification.py`: read, and edited only if link
  2's facts show a reader that takes a foreign id as its own. `domain/records/**` is r13's: no edit.
- `tests/**` (r29 owns fixtures, `tests/world.py`, `conftest.py`): add facts in new files or the file named for
  the path they prove.
- `docs/specs/code-debt-cleanup.md`: § R28.
**Never touch:** `application/optimizers/**` (`catalogues.py` among them), the toolkit, `variation/`;
`initialization/stages.py`, `open_cycle.py`, `jobs/launcher/**`, `runner/entry.py`, `command_*`,
`application/commands/`, `jobs/registry.py`, `jobs/interlock.py` (r04); `domain/records/**`,
`domain/cycle_state.py`, `scoring/walk.py`, `scoring/turns.py`, `bench/node_context.py`, `run_stop.py` (r13);
the rest of `pipeline_resolve.py`, `preflight.py`, `session.py`, `initialization/wiring.py` (r23);
`scripts/offline_world.py`, `scripts/offline_run.py`, `tests/world.py` (r29); `scripts/gatehouse/**`,
`complexity_ledger.py` BASELINE (r30); `steps.py::STEPS`, `landing_key.json`; `behaviour_keys.json` (but by
regeneration in the one case Keys names; r13 and r29, abreast, also void banked L4 cells through a
fingerprint: tell the lander, so the panel is re-paid once, after all three);
`scoring/judges/**`; `_label_match` and every field of `label_match`'s declaration but `grades` and `gold`.

## Proof
- Per link: its probes, its facts red before and green after, `gate.py --changed`. The surface ledger: no row
  raised (`Matcher.revision` and the gold reader are the fix's substance: name their lines if the count rises).
- **The gate gets no slower.** No new gate leg. The two rules (hostile golds, pinned verdicts) are table-driven
  calls of pure functions: under 0.2 s together. Link 2's holder facts and link 3's three door facts must not
  each build a run: one home built once (a module fixture, or the shared dead run the edges already hold)
  carries the ruler span, the sample fold row, the filed pass and the banked cell under BASE's id, and the
  door facts stop at the bind's refusal, before any send. Together under 5 s on `gate.py --py`; paste
  `pytest --durations=15` for your files, and a fact over 1 s is rebuilt on a cheaper door.
- **Each proof must be able to fail.** The bind fact uses a bank holding exactly one refused gold among good
  ones and asserts the refusal names THAT row id; the spy asserts `_em_match` ran zero times AND that the same
  bank less that row binds and grades (so the spy is not vacuously true of a bind that never scores).
- At the tip: the full gate; `gate.py --against d1526bc71 --derived`: every behaviour key, `WORLD`, the landing
  key, and every STRAIGHT leg's decisions, requests and derived files UNMOVED (they grade by `label_match`: one
  that moves means a third matcher changed, a failed proof). The L4 legs (`pin`, `e2e`) grade by `em_match`:
  their decisions and requests UNMOVED, their derived files moved exactly where Keys says, each named; a
  fingerprint that moves is the case Keys names, never passed over.
- The T move, shown: `auto_scorer_id` before → after for the five shipped formulas above; the holder table from
  the census with each reader's proven behaviour; the L4 answer (seats void or not, by which def).
- `land-data --dry-run` on a copy of a BASE offline leg's home and on a home you build holding a ruler span, a
  sample fold row and a filed pass under an `em_match` id of BASE: it names nothing to translate and the home
  reads whole. Paste both outputs. This chain ships no step; the run proves none is owed.
- A fact you add holds on Windows (`common.md`).

## Symptoms (a smell one edit closes in an owned file is FIXED and listed; any other names its root)
- `matchers.py::_em_match`'s `span and` guard (:121) hides an empty compare instead of the contract refusing it.
- `Matcher.grades` and `Matcher.answer` can disagree on what a number is (`grades` at :461 calls the reply's
  reader): link 1 gives both one grammar.
- `compiler.py::auto_scorer_id` hashes `MISS_COST_SHARE` by hand (:363): a second constant that changes a grade
  without its id is the same defect; grep for one and say what you found.
- `SampleScoredRecord.result` files a grade with no grader id beside it: if the census confirms it, it is R13's
  (a fact filed once) and goes under that root as one line.
- `tests/rules/test_scoring_formula.py:183–195` asserted the defect as the rule.

## Push / Report
**Push:** `arc/r28-matcher-declares-its-contract`; `wip/r28-matcher-declares-its-contract` after every link.
**Report** (`out/r28-matcher-declares-its-contract-report`, ≤400 words): first line, which banked L4 cells
re-keyed (the `em_match` and `gsm8k_match` panels', by `cell_key`) and that every other key is byte-equal;
second, `label_match`'s verdict on the gold `.` at BASE and what `grades` now refuses; per link the commit and +added/−deleted; each probe before → after; the five `scorer_id`s old
→ new and every other id byte-equal; the holder table (holder, reader, what it does on the old id); every
behaviour key and the landing key UNMOVED; which shipped bank, if any, refused and what you did; the dry-run
outputs; gate and `--against`; the one line you placed in r23's file. Appendices: Rows closed (bold titles),
Symptoms (fixed or rooted), holders added to Owns, the sentence for `roadmap.md`.
