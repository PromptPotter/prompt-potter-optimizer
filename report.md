# lb1: over a closed label set, a reply is read against the labels

BASE `470f3ca17` · tip `d9d23c7` (`arc/lb1`). **The root is closed.** The full gate has one red, `equals-main`, moved as below.

| commit | links | promptpotter (py) | tests | test_lines | test_facts |
|---|---|---|---|---|---|
| `e844b3b` | 1 read + 2 form: one reader judges both, so one commit | +216 −82 | +17 −4 | 16641 → 16654 | 225 → 225 |
| `d9d23c7` | 3 told | +9 −6 | 0 | same | same |

**Shape.** `Bank.closed_labels` owns the set (moved from `tabular_ingest`). `answer_text.py::committed_label` reads the span; a row opts in by `AnswerContract.equates` (was `closed_form`), its own equality. A form `no_label` is new. An open bank's grades are unchanged.
**Growth.** `package_lines` +137 is the read's own; both `BASELINE` rows are raised. Six rows in `test_matchers.py`'s table: a wrong label is a silent wrong grade.
**Gate** `--py --web --against 470f3ca17`: 31 of 32 green. `equals-main`: capo, capo-pobb, gepa, levi move no decision or request, only served part ids. Potter's requests move (the "scorer reads" sentence, the out-of-form sentence). Over its 48 legs' traces the decisions differ in part ids alone: no winner, arm or level.
**Re-grade replays.** `ab` at the tip over a base-written potter home re-graded five rounds with 0 LLM and 0 backend sends, but read one crown as `held`: see Rows to file. Same-build `ab` is identical.

**Keys**
- Estimator `00484e8f5b619349` → `1f6c148dd4d06fc9`. Treatment: potter `e6e1fea6b28eb56d` → `2839b38482536624` (panel text); the other four stand.
- Behaviour: potter alone, `b31f54f48d783c70` → `5de7ab358822c4a1`.
- Part and evaluator ids: `label_match` 1→2, `em_match` 2→3, on every bank; the label set too on a closed one.
- L4 cell key: it names the inner matcher's part, so **inner cells on these two matchers are bought again**. Target answers are not. Landing key: unmoved, no reset.

**Replies** (made up; `⏎` is a line break; form, then grade)

| row | reply | set | gold | before | after |
|---|---|---|---|---|---|
| label | `d) Cedar` | a · b · c · d | d | `d) Cedar` fell_back 0 | `d` in_form 1 |
| label | `(d) Cedar` | a · b · c · d | d | `(d) Cedar` fell_back 0 | `d` in_form 1 |
| label | `d. Cedar` | a · b · c · d | d | `d. Cedar` fell_back 0 | `d` in_form 1 |
| label | `Thinking.⏎**d) Cedar**` | a · b · c · d | d | `d) Cedar` in_form 0 | `d` in_form 1 |
| label | `- d) Cedar` | a · b · c · d | d | `- d) Cedar` fell_back 0 | `d` in_form 1 |
| label | `d)` | a · b · c · d | d | `d)` fell_back 0 | `d` in_form 1 |
| label | `(d)` | a · b · c · d | d | `(d)` fell_back 1 | `d` in_form 1 |
| label | `d` | a · b · c · d | d | `d` fell_back 1 | `d` in_form 1 |
| label | `d) Cedar` | (A) · (D) | (D) | `d) Cedar` fell_back 0 | `(D)` in_form 1 |
| label | `a patient walks in` | a · b · c · d | a | `a patient walks in` fell_back 0 | `a patient walks in` no_label 0 |
| label | `The answer is d) Cedar` | a · b · c · d | d | `The answer is d) Cedar` fell_back 0 | `The answer is d) Cedar` no_label 0 |
| label | `d) Cedar⏎Because it is a tree` | a · b · c · d | d | `Because it is a tree` fell_back 0 | `Because it is a tree` no_label 0 |
| label | `e.g. a tree` | a · b · c · d · e | e | `e.g. a tree` fell_back 0 | `e.g. a tree` no_label 0 |
| em_ma | `It joins two.⏎⏎single join` | joins · single join | single join | `single join` fell_back 1 | `single join` in_form 1 |
| em_ma | `single join: one key` | joins · single join | single join | `single join: one key` fell_back 0 | `single join` in_form 1 |
| em_ma | `joins` | joins · single join | single join | `joins` fell_back 0 | `joins` in_form 0 |
| em_ma | `joins: two of them` | joins · single join | joins | `joins: two of them` fell_back 0 | `joins` in_form 1 |
| em_ma | `single join on a key` | joins · single join | single join | `single join on a key` fell_back 0 | `single join on a key` no_label 0 |
| label | `1.5` | 1 · 1.5 · 2 | 1.5 | `1.5` fell_back 1 | `1.5` in_form 1 |
| label | `1.5` | 1 · 2 | 1 | `1.5` fell_back 0 | `1.5` no_label 0 |
| label | `1.5) the oval` | 1 · 1.5 | 1.5 | `1.5) the oval` fell_back 0 | `1.5` in_form 1 |
| label | `1) the big circle` | 1 · 2 | 1 | `1) the big circle` fell_back 0 | `1` in_form 1 |
| label | `1. 2` | 1 · 2 | 1 | `1. 2` fell_back 0 | `1. 2` no_label 0 |
| em_ma | `-5` | -5 · 5 | -5 | `-5` fell_back 1 | `-5` in_form 1 |
| em_ma | `- 5` | -5 · 5 | 5 | `- 5` fell_back 1 | `5` in_form 1 |
| label | `Sports (US): a game` | Sports · Sports (US) | Sports (US) | `Sports (US): a game` fell_back 0 | `Sports (US)` in_form 1 |
| label | `U.S. news: a vote` | U.S. news · World | U.S. news | `U.S. news: a vote` fell_back 0 | `U.S. news` in_form 1 |
| label | `a. b: text` | a · a. b | a. b | `a. b: text` fell_back 0 | `a. b: text` no_label 0 |
| label | `a` | A · a | A | `a` fell_back 1 | `A` in_form 1 |
| label | `a) x` | A · a | a | `a) x` fell_back 0 | `A` in_form 1 |
| label | `What?` | what · what? | what? | `What?` fell_back 1 | `what?` in_form 1 |
| label | `What?` | what · what? | what | `What?` fell_back 1 | `what?` in_form 1 |
| label | `` | a · b · c · d | a | `-` none 0 | `-` none 0 |

**Watch**
- Prefix labels: the whole label wins; `single join on a key` commits none.
- Numeric: `1.5` never reads as `1`; `1. 2` opens on two labels, so none.
- Own punctuation: kept; `a. b: text` over `a`, `a. b` is two labels, so none.
- Case only (`A`, `a`): the matcher cannot tell them apart, so either grades right against either, as before.

**Decided in-run**
- A closer may end the span (`d)`), beyond the brief's "followed by text".
- The label must stand in the span: `d) Cedar⏎Because…` reads its last line and commits none.
- A gold outside the set is read as on an open bank. A slot-asked JSON reply stays in form.
- A knob text or compare metric calling either matcher directly over a closed set is refused: name a part.
- Holdout hunk: `gatehouse/faults.py`, one key re-pointed to `_bbeh_equates`. `e844b3b`'s body says R27 for a row under R32.
- Beside cv1: `panels.py::_answer_read`, `_r_failing_samples`; `catalogues.py::_schema_toggle_block`.

## Rows closed
None stood; lb1 is noted on R32's status line.

## Rows to file
- **A revised matcher reads a filed crown as held** (lb1, 12-23; `bench/resume.py::replay_verdict`): with only `label_match`'s revision bumped on `470f3ca17`, `ab` re-derives round 1 `crowned` as `held`. `resume` asks the same check, so it can halt a live potter campaign. Suspected: `scoring/paired.py:238-242` matches filed pairs by part id. **Re-test:** that bump replays IDENTICALLY.

## Symptoms
- `application/evidence/ab_replay.py`: the row above, first seen through this chain's own revision.
