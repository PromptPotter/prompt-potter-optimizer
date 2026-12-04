# x26-fork

Base `4ace4210b`, tip `9c8682a71`. promptpotter net: +152/−133.

**Links**
- 1 `dbf505e26` +152/−133: `ForkCut`, the `fork_cut` decision and `parse_cycle_start` are gone.
  - A fork now files its mint, then its supersede at take (`opening.py::supersede_parent`).
  - An untaken superseding fork (`CycleFacts.taken_forks`) is tagged `untaken` and never swept.
- 2 `9c8682a71` (test only): a kept withdrawal reads untaken, so stubs remain. The stop-stamp half is cut: its root is `JobRegistry.release`.

**Facts**
- `class ForkCut` 1→0, and `parse_cycle_start` 6/3→0.
- New tests: `test_a_fork_minted_and_never_taken_is_named_by_its_tree_and_never_swept` and `test_a_rewind_whose_withdraw_fails_stands_untaken_named_by_its_refusal_and_its_tree`.

**Wipe**: ledgers that hold `fork_cut` decisions. There were 0 on this desk.

**Gate**: green, 31/31.

**Equals-main**: 58 of 59 legs UNMOVED. In `capo/diverged`, the decisions lost exactly its `fork_cut` entry (12→11). Digests are identical.

**Rows to file**
- **A failed stop-stamp rides no write.** `Opening.__exit__` stamps the stop after `jobs/registry.py::JobRegistry.release` files END. Root: the stamp rides END. Re-test: a failed stamp leaves the claim reading it.

**Symptoms**
- `opening.py:73`: a failed stop is only a note.
- I touched `cycle_state.py`, `decision.py`, `hierarchy.py` and `hierarchy_listing.py`, all outside Owns.
