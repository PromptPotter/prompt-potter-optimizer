# nx-seats: L4's panel can tell two optimizers apart

`arc/nx-seats`, two commits on `arc/nx-outer`. Gate: 28 checks green at the tip. No paid call was made. **Not done: the paid price (`--preview`).** This session's network refuses the dataset host and the provider.

**A fault the rehearsal found, fixed.** Every outer arm silently also set the inner writer's thinking to `none`, while the origin ran at `high`. Each paid comparison would have measured two changes as one (`pipeline_resolve.py::_floors`).

1. **What an arm moves.** Built. Levers: `length_budget`, `questions_shown`, the writer's `reasoning_effort` (`none`, `low`, `high`, less what its model does not offer), the round's size (`sp_budget_round`), the critique's `panels`. An arm is one or two settings and no text; three are refused. Words are no lever at all for now.
2. **What the outer's writer is told.** Built, in `dispatch/bundle.py::_RUNS`: its rows are whole optimizer runs. Decided by the connector, so a run that is not L4 never gets it. A dataset graded by checks keeps its old words, except the case in point 8.
3. **Which node.** Built: no prompt is written, and L2's and L3's levers are closed.
4. **A tie's width.** Built: `goal: {more_right: 2.0}` in `family.yaml`. Each doubling of price must buy 2 points. Limit: a crown still needs a lead of 0 or more, so an arm half as dear and 1 point behind is not crowned.
5. **Room.** Built: under 20 points the seat is refused by name at resolve where the archive holds its start. Otherwise the start is run first, the seat becomes a hole, the origin gate halts, and `resume` names every such seat. The share of the gap failed your test: a stuck start at 80 would outweigh a fresh one at 30 by 3.5 times. The plain end level is the score; `gap_share` is a column.
6. **Rows its writers read.** Built: `came_from:` (a campaign id) or `read:` (row ids). A `start:` with neither is refused.
7. **Rows.** Built: 100 + 200 + 3 × 40 = 420; for a stuck start, that many it never read. Refused with the numbers.
8. **Stuck start's words.** Built: "written by an earlier run and is good, but not finished". This also reaches an ordinary campaign that starts from another run's winner. Old: "is a first draft that nobody has improved yet".
9. **One rounding.** The quarters are gone; the width stays.
10. **Price.** No document holds a constant for it; they name `--preview`.

**The pool file** (made-up values):

```yaml
draw: 0
searched: 24        # 12 fresh, 12 stuck
held_out: 8
seats:
  - {id: trec-0, inner_dataset: trec-coarse-8b, run_seed: 0}
  - {id: trec-stuck, inner_dataset: trec-coarse-8b, run_seed: 2, came_from: <campaign id>,
     start: {llm_only: {instruction: "Name the type of answer the question asks for."}}}
  - {id: logic-0, held_out: true, inner_dataset: justlogic/d234, run_seed: 0}
```

**Price, from your measured cents, not a preview.** One inner run: 3 × 0.64 + 0.5 = 2.4 cents. Start on 24 seats: 24 × 2.4 = 58 cents. One arm: 58 cents, less where it is cut early. The 8 held-out seats: 19 cents at the start and again for an adopted prompt. The outer's own calls come on top. At a third of the cost per answer (point 10) all of it falls.

**Commands.** Put `PROMPTPOTTER_SELF_SEATS=<file>` and `OPENROUTER_API_KEY` in `.env`, then:
`python -m promptpotter new promptpotter-self/run --set config.sp_budget_origin=24 --set config.optimization.nodes.adaptive_queue.config.sp_budget_round=24 --set config.optimization.elimination_n_min=8 --set config.optimization.budget.usd=<cap> --preview`
Start it with the same line without `--preview`, plus `--max-rounds 1` for one round.

**Rehearsal** (faked provider, 6,107 cells): 3 fresh and 3 stuck seats, 2 held out, origin and two rounds. `length_budget` 4000 won, 0.885 against 0.733. The planted worse arm (`questions_shown` 20) read 0.364 and was cut after 5 of 6 seats. An effort the model lacks, three settings at once and a critique without evidence were each refused before a cell. Held out: 0.760 to 0.905 on 2 seats. Separate runs showed the refusals of points 5 and 7.

**Offline, tip against `base/roots84`.** capo, capo-pobb, gepa, levi, potter: same requests and decisions. One potter leg (`capped`) differs in where its trace ends; it lowers a cap while calls are out, so its trace changes from run to run. Base, run three times, gave two traces, one of them the tip's. L4 legs move, as meant. Digests: potter's and the estimator's move, the other four do not.
**Size against base:** package lines 104023, equal (`arc/nx-outer`: 104007, so 16 more). Test lines 9771 → 9680, test functions 487 → 485, package functions 6524 → 6521. `ec1a5bea`: package +20 −98, tests +28 −121. `bf9e3301`: package +323 −227, tests +8 −6. No fact was added.
**What a user notices:** an L4 row in the console no longer shows `θ Δ`; a potter campaign that holds one of several prompt nodes closed now runs; point 8's words. At landing, L4 runs of an earlier build are set aside, and potter's banked origins are measured again.

## Rows closed
None in `code-debt-cleanup.md`.

## Rows to file
- The `capped` offline leg does not repeat its own trace, so it cannot prove a change harmless.

## Symptoms
- An L4 seat's missing room is found only after its first start is paid for, unless the archive holds it.

## Functions and types
- Gone: `series_reason_head`, `series_reason`, `_mean_delta`, `_lift`, `_lift_se`, `cell_values`, `SeriesGap`; `overrun_split`, `refuse_full_marks` and `_model_lever` were replaced.
- Come: `without_room`, `short_of_rows`, `panel_refusal`, `_with_rows_read`, `_call_levers`, `_lifts`, `Variation.by_run`. `read_before` and `root_source` moved from `mint.py` to `session.py`.
