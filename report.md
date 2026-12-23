# r16h (early report: links 1 and 2 proven, 3 and 4 in proof)

Base `2a7ecf5d0`. On `wip/r16h` until the tip is proven.

- **Link 1** `ceca081ee`, proof green (proven together with link 2, at link 2's sha).
- **Link 2** `34468c028`, proof green on its second build: 105 of 107 legs unmoved, `potter/arms-unread` and
  `potter/capped-unmeasured` keep every decision and move derived counts alone; journeys green but the one red at base.
- **Ruling for the lead, link 2:** as briefed, both of those legs crashed (`paired.py::_owed`: `composite` misses a cell).
  A zero-token step with an impossible cost read as `reported_no_count`, so `tokens`, which `justlogic`'s `length` reads,
  went absent. The build adds one hunk outside link 2's file list: `spend.py::StepUsage.reported_no_count` and
  `fitness_fold.py::_step_cost`. Its count is read; its cost stays unknown.
- **`r16h-holdout.patch` is ineffective as briefed** and is re-cut in `r16h-holdout-recut.patch`: a served node the
  dataset's definition does not name leaves the chain, so the searching legs declared no search.
