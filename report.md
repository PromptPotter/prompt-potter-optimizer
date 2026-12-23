# fm1: a miss row says which keyed readings it lost

**Built as decided and proven, but decide one thing before landing.** Every campaign already holds a keyed part: `defaults.yaml`'s
`node_recall`. Decision 2 ("the parts whose value is a map") therefore prints ` | missed: llm_only` on ordinary single-answer
misses, where it says nothing. On a chain with a cache node, `cache_hit_rate` would print a cache miss as a lost key
(read off `defaults.yaml`; no leg has one). Beside `fields`, both forms are named: `fields missed: address | node_recall missed: llm_only`.

**Recommended:** the 3-line narrowing in the appendix: only keyed parts whose bindings the `fitness` part also reads. I did not
put it in the arc because it overrules decision 2.

| | `arc/fm1` (as decided) | narrowed (scratch worktree) |
|---|---|---|
| potter request files moved | 563 of 1875 | 0 |
| controlled / nested | 38 of 104 / 52 of 98 | 0 / 0 |
| estimator digest | moves | unmoved |
| the printed probe | as briefed | same output |

The narrowed form had the offline run, the request comparison and the probe. It did not have the gate.

**Link:** `e7fb463` on `arc/fm1`, base `0ac7a0245` (origin/main: Fri Dec 18 12:00:05 2026 +0100). `promptpotter/` Python +25/-20;
test code 0; `test_lines` 17530 -> 17530, `test_facts` 239 -> 239. No fact added or deleted. LEAN: net +5, the clause's own
substance; `package_lines` raised 114854 -> 114859 after cutting `_query_stem` and folding two shapes in `panels.py`.

**Gate** (`--against 0ac7a0245`): two reds. `journeys`: only the known `test_a_waiting_send_names_holds_that_were_open`.
`equals-main`: 54 legs moved requests, **0 moved a decision**. With the clause stripped, every moved request file equals its base.
Scripted replies did the same on every leg; derived moves are `dashboard.json`, `readout.log` and `served.json`.

**Digests:** treatment potter `0bd1333c2cf7e2d7` -> `dbbf0f5dc9f72dff`; estimator `0eaf045f5b3b9f0f` -> `a4403befe708ffca` (not named
in the brief: the L4 corpus holds potter's requests). Behaviour key potter `8787437d78b4d73b` -> `d17ec41c2e7c4b73`. No other built-in moved.

**Which leg grades by field?** None. One moved request, from `node_recall`:

    - | scored: FALSE | true: Uncertain
    + | scored: FALSE | true: Uncertain | missed: llm_only

**Decided in-run:** at most 5 keys (`ANSWER_TALLY_ROWS`), 40 characters each (`ANSWER_LABEL_STEM`), then `(+N more)`; a part with
no derived top says nothing; an unscored part is left out; a labelless row says it after its score. No prompt describes the row's
format, so no clause of decision 6. Wipes: none.

**Outside the file set:** the BASELINE row and three regenerated files.

## Lander's lines
- Delete roadmap § L4 closure item 10.
- CHANGELOG `### Changed`: "When a dataset is graded field by field, Potter now sees which fields a wrong answer missed."

## Rows closed
None in the ledger (roadmap item 10 only).

## Rows to file
None if the narrowing lands. Otherwise, under R32: **A miss row names keyed parts that grade nothing**: `panels.py::_keys_missed`
reads every map-valued part, so `defaults.yaml`'s `node_recall` and `cache_hit_rate` print as misses. Root: the row reads the
`fitness` role's closure, not the whole map.

## Symptoms
- `application/views/render/candidate.py:92`, `render/phase.py:190,192`: keyed on the names `fields` and `recall_at`, so a keyed part
  of another name is never printed. Suspected root: no reader asks the evaluator which parts are keyed.

## The printed throwaway
Base, every labelled case: ` | true: the gold | reply ends: the reply`; labelless: ` | score 0.0`; errored cell: no row. Tip:

    one lost            | true: the gold | missed: address | reply ends: the reply
      labelless         | score 0.0 | missed: address
    all lost            | true: the gold | missed: name, address | reply ends: the reply
    none lost           | true: the gold | reply ends: the reply
    between             | true: the gold | missed: name 0.25, address | reply ends: the reply
    three past the cap  | true: the gold | missed: k0, k1, k2, k3, k4 (+3 more) | reply ends: the reply
    no keyed part       | true: the gold | reply ends: the reply
    two keyed parts     | true: the gold | fields missed: address | tone missed: warm | reply ends: the reply
    errored cell        no row (an errored cell is no miss)

## Legs that moved requests
controlled/arm-capo, controlled/arm-gepa, controlled/arm-potter, controlled/foreign, controlled-bare/arm-capo, 
controlled-bare/arm-gepa, controlled-bare/arm-potter, nested/potter, nested/potter/l4, potter, potter/arms-unread/arm-capo, 
potter/arms-unread/arm-potter, potter/arrived, potter/authored-arm, potter/banked-arms, potter/bench-paused, 
potter/bench-refused, potter/capped, potter/capped-graded, potter/capped-room, potter/capped-room-apart, 
potter/capped-unmeasured, potter/crossed, potter/crossed-l2, potter/crossed-resumed, potter/every-adoption, 
potter/every-judge, potter/forked-origins, potter/gate-lost, potter/graded-fitness-resumed, potter/healed, 
potter/healed-cut, potter/l4-authored, potter/l4-forked-in-walk, potter/l4-forked-resumed, potter/l4-pin, 
potter/l4-renamed-rows, potter/l4-replayed, potter/l4-seat-refused, potter/pressed, potter/pressed-resumed, potter/rebased, 
potter/renamed-rows, potter/resumed, potter/resumed-edited, potter/resumed-tail, potter/served-presses, potter/skipped, 
potter/skipped-resumed, potter/stepped, potter/unhealed, potter/unpriced, potter/warm, potter/web-priced

## The narrowing, on `arc/fm1`
Regenerate `behaviour_keys.json`, the estimator corpus and the served values after it, and raise `package_lines` by 2 more.

```diff
diff --git a/promptpotter/application/optimizers/potter/dispatch/injections/panels.py b/promptpotter/application/optimizers/potter/dispatch/injections/panels.py
index 3d394ca..e69b886 100644
--- a/promptpotter/application/optimizers/potter/dispatch/injections/panels.py
+++ b/promptpotter/application/optimizers/potter/dispatch/injections/panels.py
@@ -472,7 +472,9 @@ def _keys_missed(b: PotterView, cell: GradedCell) -> list[str]:
     """Each keyed part's keys the cell read below its top, the level said where it is no bottom either; a part
     with no derived top says none."""
     parts = b.parent_rows.evaluator.parts
-    keyed = {name: held for name in parts if isinstance(held := cell.grade.parts.get(name), dict) and held}
+    graded = b.parent_rows.evaluator.role("fitness").reads
+    read = {name: cell.grade.parts.get(name) for name, part in parts.items() if part.reads <= graded}
+    keyed = {name: held for name, held in read.items() if isinstance(held, dict) and held}
     out: list[str] = []
     for name, held in keyed.items():
         lo, top = parts[name].lo, parts[name].hi
```
