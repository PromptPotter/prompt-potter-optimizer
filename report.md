# x26-fork — a fork is its two records

Base `4ace4210b` (arc/x26-worker tip, on release/next `29905fe3a`; origin/main dated Thu Dec 3 16:18 2026). Tip `9c8682a71` on `arc/x26-fork`. promptpotter net: +152/−133.

**Links**
- 1 `dbf505e26` +152/−133. Removed `ForkCut`, the `fork_cut` decision (`ForkCutFrom`) and `parse_cycle_start`.
  - A fork files `CycleMintedRecord` at its cut, then `CycleSupersededRecord` at its take (`opening.py::supersede_parent`). `forked_at_offset` is the parent's line count at the mint.
  - `launching.py::fork_start` builds the minted start once, so the start no longer goes through two phases.
  - A crash between the two records leaves a superseding fork its parent never named (`CycleFacts.taken_forks`). It reads `untaken_fork`, the tree tags it `untaken`, and `deletable_stubs` never sweeps it.
  - The +19 is that state's fold, its read and its tag. `runner/entry.py` changed for the type only.
- 2 `9c8682a71` +0/−0 promptpotter, and a test.
  - **The failed withdrawal is now a reported state:** the kept rewind reads untaken. Stubs were not removed.
  - **The stop-stamp half is cut.** Its root, the release's END line, lives in `jobs/registry.py`.

**Facts** (test_archive.py)
- `test_a_fork_minted_and_never_taken_is_named_by_its_tree_and_never_swept`
- `test_a_rewind_whose_withdraw_fails_stands_untaken_named_by_its_refusal_and_its_tree`

**Re-tests**
- `class ForkCut` 1→0.
- `parse_cycle_start` 6/3→0.
- `add_note` in opening.py 2→2: the stamp half was cut.

**Wipe**: any ledger holding a `fork_cut` decision now refuses at read (0 campaigns on this desk).

**Gate**: `--changed` green on each link. The full gate is green at the tip (31/31).

**Equals-main**: 58 of 59 legs UNMOVED. `capo/diverged` MOVED `decisions.ledger.decisions`, by exactly the dropped `fork_cut` entry (12→11, the rest identical); its derived files are UNMOVED. All digests are identical.

**Decided in-run**
- Only a superseding fork can be untaken: an offshoot's mint is the whole fork.
- An untaken fork is named, not swept.

## Rows closed
None closed whole. Cut to its open half: **A failed claim stamp is swallowed into a note**.

## Rows to file
- **A failed stop-stamp rides no write** (x26-fork link 2, cut). `opening.py::Opening.__exit__` stamps the cycle's stop after `jobs/registry.py::JobRegistry.release` has filed END with no refusal, so a failed stamp leaves a released job and an unstopped cycle, reported only as a note. Root: the stamp rides the release's END line. **Re-test:** a stamp that fails leaves the claim reading its failure.

## Symptoms
- `opening.py:73`: a failed stop-declare is only a note (filed above).
- `domain/hierarchy.py::TagKind`: adding one kind reflowed the literal to one per line (+9).
- Outside Owns, touched as the fact's substance: `cycle_state.py`, `records/decision.py`, `hierarchy.py`, `hierarchy_listing.py`.
