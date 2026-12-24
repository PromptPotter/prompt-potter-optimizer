# rt1: finding 1 fixed; finding 2 is half here and stays OPEN until one hunk lands in `compiler.py`

Base `f8de4a29a` (main: Fri Dec 18 12:00:05 2026 +0100). Arc `arc/rt1`, two commits, all in `application/scoring/formula/matchers.py`.

1. **A text matcher over `field(...)` halts the run: fixed**, 38bf0f4d4 (+52/-5). Every row grading a gold text is wrapped once, where the registry admits it
   (`_validate`, so a plugin's too) and in `closed_calls`. A value that is there is read as its text (`1.50` stays `1.50`, a list is its JSON); null, absent, prose, cut and
   blank score 0.0. Probe: 13 replies x 6 matchers. Base: `em_match number -> ScoringFormulaError ... TypeError`. Tip: `em_match number -> 1.0`, `null -> 0.0`. Error lines 87 -> 3.
   - Same shape, also closed: a 400- or 5,000-digit number and a reply looping on `[` raised for `same` too; they grade 0.0.
   - A gold side: a field the gold lacks leaves the cell unscored; a listed gold under a text matcher still raises, its message naming `same` (2 of the 3 left are the first, 1 the second).
2. **A malformed object gold passes Start: OPEN.** b2f471c95 (+15/-5) gives `keys` its contract (`is_object_gold`) and keeps many-valued rows out of a draft's candidates.
   Alone it refuses nothing: `compiler.py::_target_rows` counts only rows called on `predicted`, and that file is `rg1`'s, so I did not edit it. The hunk is below.
   With it, in a scratch worktree: `n/a`, empty, `{}`, all-null, a list, a bare value and `{"a":"x"}` are each refused naming row 2 (base: all accepted), a good bank passes,
   `tests/rules` and `test_launch_refusals.py` pass (52). The full gate and equals-main were NOT run with the hunk.

**Gate** `--py --web --against f8de4a29a`: 29 of 32 green, journeys green, **equals-main UNMOVED on every leg** (decisions, requests, derived). `--digests` equal on both trees. Red, none from this chain:
- `offline-run`: only its `behaviour_keys.json` rewrite (capo, capo-pobb, gepa, potter). The base alone rewrites the same four to the same values.
- `served-values`: stale at the base's own words ("billed + priced at our rate"). `surface-ledger`: package_lines 111,188 at the base, 111,245 here, ceiling 111,166.
- `specs`, `ts-types`: also stale at the base (its `build_specs.py` writes the same three spec files). That gate ran with all of them regenerated in the tree and uncommitted; a first pass without them
  voided itself, since the gate rewrote `landing_key.json` under a running leg. I committed no generated file: they are the lander's.

**Lines**: package +67/-10, growth named: the one read, the number as written, the contract. Tests +0/-0 (`test_lines` 16926, `test_facts` 230, unmoved); no fact added. No CHANGELOG line: v0.9.2 had no `field`. No wipe.
**Scenario I would want**: a leg graded by `em_match(field(predicted, "label"), ground_truth)` whose world answers one cut, one null and one numeric reply.

## Rows to file
- **The start check does not see a gold read by `keys`** (finding 2's other half, `rg1`'s file):
```diff
diff --git a/promptpotter/application/scoring/formula/compiler.py b/promptpotter/application/scoring/formula/compiler.py
index ed2b5a00e..74e622e8a 100644
--- a/promptpotter/application/scoring/formula/compiler.py
+++ b/promptpotter/application/scoring/formula/compiler.py
@@ -890,13 +890,13 @@ def _reads_right(part: str, parts: Mapping[str, CompiledExpression], ranges: Map
 
 
 def _target_rows(tree: ast.AST) -> set[str]:
-    """The contract rows *tree* applies to `predicted`: what a reply must be for it."""
+    """The contract rows *tree* applies to `predicted`, or to the gold alone (`keys`): what a cell must be for it."""
     return {
         node.func.id
         for node in ast.walk(tree)
         if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
         if (row := FUNCTIONS.table.get(node.func.id)) is not None and row.contract is not None
-        if any(_tells(a) == "answer" for a in node.args)
+        if "answer" in (told := [_tells(a) for a in node.args]) or told == ["label"]
     }
 
 
```
- **A matcher over a field states no gold contract at the start**: `em_match(field(predicted, "label"), ground_truth)` is no contract row (`_target_rows`), so a gold `em_match` cannot grade (a bare article) is not refused.
  Counting it as is would also ask the reply for `em_match`'s bold form, so the gold check and the reply's form need telling apart first.
- **`committed_label`**, untouched as ruled: the row on a cut reply and an every-option reply (4 and 2 of 8,051 hits) is the lander's.

## Symptoms
- `compiler.py:1400`: a part grading a field files its `span` and `answer_form` off the whole reply, not the field graded; by reading. Root: the span reader is chosen by row name, not by argument.
