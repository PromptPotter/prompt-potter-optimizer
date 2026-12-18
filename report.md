# eva report: STOPPED (behaviour key `potter` moved)

**STOPPED: `--against` rewrote `behaviour_keys.json`'s `potter` (`85f23d7994912851` → `876ac2af373c5a80`).** The only change in its key material (`offline_run.py::unrun`) is `optimizers/potter/dispatch/injections/catalogues.py`'s import line (`MATCHERS` → `FUNCTIONS`). An import-time statement is keyed by its AST, and the brief's § File set requires that rename. So the brief contradicts itself (§ File set vs § Keys "every behaviour key unmoved"). Potter's decisions and requests read UNMOVED. Nothing was redesigned. Both links sit on `wip/eva` (`6a87e7444`, `3f849e72a`). `arc/eva` is **not pushed**: the green prefix is empty, since the key moves at link 1. The lead decides whether to accept the key move.

## Checklist
- Base `7d4e113710c3` (release/next at claim; `git log -1 origin/main`: Fri Dec 18 12:00:05 2026 +0100). TAKEN.
- WAITS-ON: ev0 `f7290df1a`; `CHECK 2: PASS` = 1; the two accepted fail lines = 2; `MATCHERS = Registry` 1; `_CALLABLE_NAMES` 3; holdout pins 3; free names: nothing. NOT LANDED: all three as expected. ev0 grammar nodes: List, Dict, GeneratorExp, comprehension, Store. TAKEN.
- Base green: offline-run ok, journeys pass; landing key `32e6e59479390a39`, served `8a857057c18b0b79`. TAKEN.
- Census: 63 hits / 16 files as briefed; 1b sorted (all row-field hits in § File set); `_FORMULA_BUILTINS` read only in `composite.py`; no cuts. TAKEN.
- Link 1 probes: names 3 (the three named); deleted names 0; `NameOwner(` 10→9; served/webapp/presentation diff empty; `promptpotter.matchers` 0; `promptpotter.functions` 2; faults pins 3, gatehouse diff empty; verdicts byte-equal. Throwaway base vs tip: every line equal but the expected one (a matcher call on a non-`cell_namespace` path now resolves the function). Swapped row reaches the eval; fitting/split/term set equal. TAKEN.
- Link 2 probes: `SimpleNamespace` 0; `ast.GeneratorExp` 4; `Dict|render|score_of` 0. The plan's examples evaluate. `any_gold` binds: `Scorer.terms` has no `k`, and `refuse_unowned_terms` passes. `any_gold == fields_match` on 36/36. Absent: `+1` → `ScoringTermMissingError`, `same(...)` → 0.0. 256 scores, 257 refuses. Every refusal printed. The term set grew by exactly `field keys same average __bounded__`. TAKEN.
- Tip: `--digests` line-equal. Landing key and served contract unmoved. `--against`: 100 of 105 lines read UNMOVED. Two reds: **offline-run** (it wrote the potter key, the stop) and **equals-main** on `capo/interrupted` (derived only). That second one is a flake: the base alone gives `bought` 15/17/17 over three runs.

## Commits
| link | commit | promptpotter + / − | tests + / − | test_lines | test_facts |
|---|---|---|---|---|---|
| 1 | `6a87e7444` | +182 / −184 | +15 / −15 | 18023→18023 | 246→246 |
| 2 | `3f849e72a` | +160 / −37 | +7 / −0 | 18023→18030 | 246→246 |

`package_lines` 111126 → 111247: link 2's BASELINE raise, because the grammar and rows are the fix's own substance. Fact rows added to the AST-refusal table, admitted for arbitrary-code reach on the hosted box. Decided in-run: `ABSENT` refuses every numeric, truth and order reading (so `bool(field(..))` is unscorable, never 1). `_evaluate` re-raises `ScoringTermMissingError`. `Function.call` stays `Callable[..., float]` (two `type: ignore` on `field`/`keys`), so no test hunk is needed.

## Appendices
**CHANGELOG lines:**
1. A plugin that adds scoring matchers now registers under `promptpotter.functions`, and its object is a `Function` with `call` (was `score`). Old registrations stop loading.
2. A scoring formula may hold a list of constants, a string argument to any function, and one generator (at most 256 items) inside `average`, `min` or `max`.
3. `f(**x)` in a scoring formula is now refused.
4. `field`, `keys`, `same` and `average` are function names now. A connector or plugin reporting a key by one of these names is refused until it renames it.

**Rows closed:** none. **Rows to file:** none.

**Symptoms:**
- `evidence/metric_catalogue.py:151`: `CompiledExpression.names` holds the names of called functions, so `compile_metric("max(fitness, 0)")` is refused for "names ['max']" (at base too). Suspected root: `names` mixes callees with terms.
- `capo/interrupted`: `bought` varies run to run at base (15/17), which makes `equals-main` flaky on derived files.

**For link B:**
- `_matcher` askers: `fitting_matchers`, `fitness_scale_of`, `_called` (→ `matcher_of`, `contract_revisions`), `compiler.py::split_scoring_block`. `rr` and `fields_match` state a gold and read no answer, so B rewrites these askers.
- `FUNCTIONS` lives in `matchers.py`. Two things pin it there: `faults.py` keys `_json` by that path, and `bench/node_context.py` imports from it. B re-homes it.
- Still to come: `render`, `score_of` and constant dicts, with a bound on templates (nested `render` doubles its output per level). `any_gold` passed `refuse_unowned_terms`, but `compile_metric` refuses it on function names (Symptom 1).
- `field`, `keys` and `same` have no verdict corpus, and B's ids will hash their revisions.
- Any member file edit moves its behaviour key (`unrun` hashes import-time ASTs). A rename a brief requires in `optimizers/**` is a key move, and a brief should say so.
