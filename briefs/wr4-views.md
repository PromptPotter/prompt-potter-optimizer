# wr4-views: every derived view reads its ledger's chain fold (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr4-shared.md`.

**Why.** wr3-chain made `CycleState` the fold of a ledger's chain, but three views still hold their own:
- the readout feeds itself a copy;
- a launch writes its dashboard before its first close;
- a fork's fold snapshot is keyed by its own file, though its state starts from its parent's.

**Old code. Account for every item: deleted, or re-homed (where, and why).**
- `application/views/readout.py::ReadoutProjection`:
  - its own `self._cycle = CycleState()`;
  - the `chain_state(cycle_dir)` that replaces it, a deepcopy (`infrastructure/store/read_model.py::chain_state`);
  - the per-record feed into that copy.
- `application/initialization/open_cycle.py::enter_cycle`: the `DashboardCheckout` built and drained at enter.
  The wiring refusal beside it reads the checkout's state, so it re-homes when the drain goes.
- The other `DashboardCheckout` writers: `application/commands/measuring.py` and
  `infrastructure/store/campaign_store.py`. Account for each as a close, a drain, or a second door.
- `infrastructure/store/read_model.py::_snapshot`. It keys the pickle by its own path, its own file's signature
  and `_fold_code()`. Yet the fold starts from the parent's state at the cut (`_start`, `_parent_state`,
  `domain/cycle_state.py::CycleState.forked`), and `_restored` and `_stash` restore and write under that key.
- `views/readout.py`'s `closed_rounds(…, self._res.scorer …)`: it grades with the bound resolution's scorer, which
  in a launch that locks dials is the unlocked one.

**The collapse.** A derived view reads its ledger's fold and keeps no state of its own. Four links, one commit each:
1. **The readout reads the fold.** It keeps no copy and feeds nothing. Its lines come from the state its ledger's
   index folds.
2. **A launch's first dashboard write is its first close.** The enter drain goes.
3. **A snapshot is keyed by its chain.** The key names every ledger span the fold read: the parent's, up to
   the cut, and its own. The census found no in-tree rewrite of a parent ledger, so the bug is latent. The
   key still names what the fold reads, and a test rewrites a parent by hand.
4. **The readout grades with the session's seated scorer**, the one the run grades with.
5. **A fold's term means keep the formula's order.** `domain/cell_fold.py` builds `term_means` in the order its
   cells arrive. `views/render/phase.py`'s arm line prints it through `domain/arm_reading.py::fitness_terms_text`,
   so `potter/l4`'s outer readout printed `err degr floored tok lat usd held_out_lift` in one home and
   `err degr tok held_out_lift floored usd lat` in another, on trees whose decisions were unmoved. The census's
   `fitness_fold.py` sort covers only the `fitness:` summary line. Key the means in the formula's declared order
   at the fold. Never sort at the print.

Close these rows:
- **The dashboard is written twice a launch beside its closes**;
- **A launch's readout grades under the unlocked criterion**;
- **A readout's fitness terms print in arrival order**.

The two unfiled defects close with links 1 and 3. If either link cannot be built, file its row.

**Data.** No record and no request moves. These derived files move, and you name each move with its leg and
judge rule:
- a leg killed before its first close writes no `dashboard.json`;
- a launch that locks dials prints its readout grades under the locked scorer;
- `potter/l4`'s readout term lines reorder once, into the formula's order.

`potter/l4`'s readout also moves by wall time (its `lat=` and "still waiting" lines). That is the wake chain's
row, not yours.

The fold-snapshot cache drops by its new key.

**Owns:**
- `application/views/readout.py`;
- `infrastructure/projections/live_dashboard.py`;
- `read_model.py`'s fold snapshot and `chain_state`;
- `open_cycle.py::enter_cycle`;
- the dashboard writes in `commands/measuring.py` and `campaign_store.py`;
- `domain/cell_fold.py`'s `term_means`, with `arm_reading.py::fitness_terms_text` read only;
- their tests.

**Done when:**
- every item is accounted for;
- `git grep -nE "CycleState\(\)|chain_state\(|_res\.scorer" -- promptpotter/application/views/readout.py` is empty;
- `dashboard.json` writes per cycle are at most its rounds + 1 on every leg (give the count);
- a test that rewrites a parent ledger in place proves the child's snapshot misses;
- two offline runs of one tree print `potter/l4`'s term lines in one order;
- every leg's decisions and requests are unmoved;
- package lines are measured;
- the full gate is green.
