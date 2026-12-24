# jf1: the evaluator a start takes is the one its run can grade and pay by

Base `76013c8b8`; `origin/main` tip dated Fri Dec 18 12:00:05 2026 +0100. Tip `arc/jf1` = `e2e5835`.

## Findings, each red on the base's real functions and green at the tip
1. **Old bound value under a replaced part** (`edfc7b7`). Red: value 2.0 kept under the new part, nothing pending. Green: pending, re-read as 4.0 over the origin's rows. A bound value is named by what it reads, its parts written out; an evaluator that replaces nothing keeps its ids.
2. **Closed list priced as sent** (`e951fac`). Red: 300 labels priced at 5,874 input tokens, held at 67,287; a longer list planned (5,874 against 94,536). Green: priced 67,287, held 67,287; the longer list refused at Start (93,370 bytes a row, the backend takes 31,000). One function, `point_bound`. The check-in proposes a fixed set for at most 40 answers.
3. **Typed task is the framing** (`b783ef9`, `e3779ba`, `e244274`). Red: levi and capo planned with framing `{}` and no reply form. Green: framed on the typed text, origin id unmoved; with `task_framing: off` and no reply form the start is refused, asking what a prompt of the task has to do. Asked at launch, preview, embedded, L4 seat and resume.
4. **Clamp above 2.0** (`ba54670`). Red: 50.0 taken. Green: refused, "less than or equal to 2".
5. **Evaluator that raises on words** (`da04e83`). Red: no door read one on a reply. Green: `float(predicted)` refused, naming `gsm8k_match(predicted, ground_truth)`; every built-in matcher passes.
6. **Landing refund** (`8686aaa`). Premise shown: `_minted` awaits nothing, so nothing is sent before the manifest. `Refunded`, `_refunds`, `_refunded_by_account`, `ChargeBook.refund`, `billed_under` and their tests' halves are gone. **Departure, yours to decide:** the `Refund` record and the fold's reading of it stay. The changelog keeps a v0.9.2 `money_book.jsonl` byte for byte, v0.9.2 had the code that wrote such lines, and without the record a book holding one does not load.
7. **Currency sign first** (`1dec39a`). Red: `#### €12` and `#### $1,200.50` fell back. Green: read in form. No graded row moved, so it stays.
8. **Two sentences without their example** (`e2e5835`), last commit, with its CHANGELOG line. No test, document or webapp file quoted either sentence. **No leg and no behaviour key moves by it, against the brief's expectation:** the legs grade a closed set, whose sentence (`_CLOSED_FORM`) never held the example. It moves a campaign graded by `gsm8k_match`, or by `label_match` with no closed set: such an origin's id went from `78160a20d870` to `f1fcbff2b37e`.

## Proof
- Gate `--changed`: `8686aaa` green; `e3779ba` red on one test (a draft with no task yet) and on the behaviour keys to regenerate, both closed by `e244274`. The commits between were not gated one by one, only as part of those later trees.
- Parity of `e3779ba` (findings 1 to 7) against the base: all 118 legs unmoved, derived values included. So 1, 2, 3 and 8 are shown by their scripts, not by a leg.
- Tip `e2e5835`, `--py --web --against` the base: 32 checks green, equals-main unmoved on every leg: no decision, hold or request moved.
- `package_lines` 112112 -> 112112 (at its ceiling), `test_lines` 16841 -> 16813, `test_facts` 230 -> 229. No test added; one deleted with the refund.
- Digests: estimator and potter unmoved. The capo, capo-pobb, gepa and levi keys moved in `e244274`, since `asks_task` is part of those members' source; their decisions did not. `behaviour_keys.json` is regenerated.

## Defs touched outside the brief's names
`mint.py`: `CyclePlan.origin_point`, `refuse_untasked`, `refuse_unjoinable`, `_planned`, `open_source`, `resolve_resume`. `launching.py`: `_planned`, `_task_text`, `start_preview`, `_together`, `_Acting.minted`. `spawn.py::_keyed_plan`, `embedded_run.py::_filed`, `open_cycle.py::_enter_init`, `sample_measurement.py::point_bound`, `refuse_unsendable`, `optimizer_contract.py::NodeMember.asks_task` (set on `Rewrite`, `GepaReflect`), `pipeline_resolve.py::Resolution.proven_evaluator`.
Behaviour to know: a draft's earlier roots no longer pay a decomposition; the preview already priced none.

## Rows to file
- `#### -$5` is still read as 5 by the fallback: `GSM8K_ANSWER_RE` takes a minus after the currency sign, not before it.
- The reply proof of 5 runs only where a bank is held, and skips a part still waiting for a `rows=origin` value.
- A fork that moves a campaign to levi or capo with nothing saying the task is refused when it opens, after its cut stands, not at the fork's ask.
