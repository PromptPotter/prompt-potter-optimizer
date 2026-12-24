# rt1: a field of a reply is graded, never a reason to halt, and a gold that cannot be graded is refused at the start

You are chain **rt1**. Read `common.md` and `wave-8.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus.** Your one file: `application/scoring/formula/matchers.py`, and what it needs of `shared/answer_text.py`. Everything else in `scoring/` is `rg1`'s and `rr1`'s.
- **`committed_label` is not to be touched.** Two readers built replies its closed-set reading wrongly takes for a hit: one cut at its output ceiling, one that lists every option and
  ends on the right one. Replayed on 15,521 stored replies over two banks with one-letter labels, they are 4 and 2 of 8,051 hits. It stays as it is; the lander files the row.

## 1. A text matcher over field(...) halts the run on the first cut, prose, null or numeric reply
`promptpotter/application/scoring/formula/matchers.py:303` · important, introduced

**What happens.** State: a formula that grades one field of a JSON reply with a text matcher, e.g. `clamp(em_match(field(predicted, "label"), ground_truth))`. It compiles and passes the start check, because its contract rows are `()`. Path: `field` answers the raw JSON value or an absent marker, and the text matchers pass that to a regex (`_span_match`, line 120). Any reply that is cut, prose or empty, lacks the key, or holds null or a number raises TypeError. The compiler turns that into ScoringFormulaError on a filed part and re-raises it (compiler.py:1387-1389). Outcome: one ordinary bad reply, which should score 0.0, stops a paid run. The answer is filed before it is graded (walk.py:471-473), so every resume replays that cell and halts again. `same(field(...), ground_truth)` grades the same replies 0.0. No doc teaches `field`, so the reach is a user who finds it in the list of functions the refusal prints.

**What the second reader found.** Run. `em_match(field(predicted, "label"), ground_truth)` and the `label_match` form are accepted at Start. A reply whose field is a number or null, a reply missing the key, cut JSON, prose and a blank reply each raise ScoringFormulaError, which halts the run instead of leaving the row unscored. In a whole phase whose third reply was prose or null, the launch bought 3 cells, graded 2 and ended CRASHED. The resume bought nothing and crashed at the same row, because the answer is filed before it is graded (walk.py:470-473). `same(field(...), ...)` never raises. `field`, `keys` and `same` are new in this diff, and the changelog says that a field the reply lacks leaves the sample unscorable, so the behaviour contradicts the release's own text.

**A fix it proposes.** Add one guard where a text row reads a value: an absent or null field is an absent binding, so the row is unscored, and a JSON number or boolean is read as its text. No reply can then raise ScoringFormulaError.

**Ruled:** a value that is there is read as its text, a number as it is written; absent, null, prose and a cut reply hold no answer and score 0.0. One reading for every text matcher.

## 2. A bank of object golds with one malformed gold is no longer refused at Start and halts mid-run
`promptpotter/application/scoring/formula/matchers.py:547` · minor, introduced

**What happens.** State: a dataset graded per field with the shipped text FIELD_SHARE (line 332), where one row's gold is plain text, empty, all null, `{}`, a list, or a bare value. Reach: a hand-written dataset.yaml, or an uploaded dataset whose answer column is re-picked to one that no matcher fits, where `_drafted_evaluator` keeps the running FIELD_SHARE map (datasets/draft_patch.py:122-140, by reading). The draft itself never lays FIELD_SHARE over such a bank. Path: `field`, `keys` and `same` state no contract, so `refuse_gold_outside_contract` (line 582) has nothing to check, both at the listing and at the bind. When the walk reaches that row, `keys` raises and the run halts. Outcome: a configuration that can never finish is accepted, money is spent up to the bad row, and each resume halts there again. The base's `fields_match` declared what it grades and refused at Start with `gold_outside_contract`.

**What the second reader found.** Run on both trees with one plain, empty, nested or all-null gold among object golds. The new tree accepts the bank at Start; the base refused it at Start under `fields_match`. In a whole phase with the third gold set to `n/a`, the run ended CRASHED on a JSONDecodeError, and the resume did the same. The new field rows state no answer contract (the comment above this line says so), so the Start check has nothing to test the golds against. I lowered the severity from important: it needs a malformed gold in a hand-written dataset.yaml or a re-picked gold column, the loader already drops empty golds, and what is lost is the few cells bought before the bad row.

**A fix it proposes.** Give `keys` an answer contract whose gold check is `is_object_gold`, and count it among the map's contract rows. `refuse_gold_outside_contract` then refuses the bank at listing and at Start.

**Ruled:** the function that reads a gold as an object states that contract, so the door that refuses every other gold outside its contract refuses this one, naming the rows.
