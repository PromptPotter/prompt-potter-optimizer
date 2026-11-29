# w-select: a cycle's optimizer selection is its config's, so a rebase fork's node overrides reach it (cloud · Opus)

**Binding.** `briefs/common.md`, `briefs/bb-shared.md` and `briefs/w-shared.md` bind you. Your BASE is **`10ff9e607`**
(`arc/w-rounds2`). `common.md`'s ancestor check is against it, not `origin/release/next`; report it. Equals-main
is against `10ff9e607`. `w-passes` runs beside you on the same base, so keep to the files below.

**The bug, diagnosed on `10ff9e607` with the offline run.** The potter `rebased` leg (`scripts/offline_run.py`)
forks twice where it should fork once:
- `runner/entry.py::_cut_rebase_fork` overlays `prep.campaign_config` with the fork's `config_overrides`
  (here `l1_generate.schema_field_rename: True`). It keeps `prep.optimizer`, the launch's `ManifestSelection`,
  which was built on the parent's nodes.
- So in the fork, `cycle.config.optimization.nodes.l1_generate` holds the unlock, but `cycle.optimizer.overlay`
  does not, and `ctx.knobs(L1GenerateKnobs).schema_field_rename` reads False.
- `optimizers/potter/escalation.py::rebase_request` then reads `unlock` True, and
  `select_branch_round(changing=True)` cuts a second fork. With the knob read right, it answers `NOTHING_NEW`.
- The same read means a rebase's unlock never reaches the fork's L1. That is likely true at
  `origin/release/next` as well: check the fork's captured `l1_generate` requests at both commits and report.

**The root.** `PreparedRun` carries a selection beside the config it is selected from, so the two can split.
- A second split shows `select_optimizer`'s input is not the config alone: `inner/tasks.py::_inner_optimization`
  swaps `arm_gate` for `INNER_ARM_GATE`.
- The move: the selection becomes a function of the cycle's config, and `PreparedRun` stops holding it as a
  field (derive it, e.g. a cached property over `campaign_config.optimization`).
- An inner cycle's config carries its gate, laid in `InnerTasks._laid`, so `_inner_optimization` goes.
- Every `optimizer=` that threads a selection beside a config goes with it. These include `open_launch`,
  `run_optimization`, `run_held` and `close_cycle(selected=)`; find the rest by symbol.
- If laying the gate into the inner config moves an inner campaign's id or stored config, report each key move
  with its mechanism; that is re-key 2 continuing.
- If a selection must stay pinned per launch for a reason you find (its `_stamps` file hash read live, say),
  name the reason, keep the pin, and re-select only where the config changes. Report which of the two you built.

**Owns:** `initialization/open_cycle.py`, `runner/entry.py`'s `_cut_rebase_fork` and its `optimizer=`
threading only (rounds, status and money own other regions of `entry.py`; w-shared), `optimizer_manifest.py`'s
`select_optimizer` only, `inner/tasks.py`'s `_inner_optimization` and `_laid` only, and the `selected=`
parameter of `close_cycle`. Add a test only where the offline leg can't hold the fact.

**Done when:**
- the `rebased` leg forks once;
- the fork's `l1_generate` requests carry the unlock, with the requests moved against `10ff9e607` named, attributed to
  this fix and to no other change;
- the other legs are unmoved (decisions and requests);
- `git grep -n "_inner_optimization" -- promptpotter` is empty;
- no `PreparedRun(...)` passes `optimizer=`;
- package lines, `type_cycles` and `ladder_edges` are given against ≈ −10 net;
- the full gate is green.
