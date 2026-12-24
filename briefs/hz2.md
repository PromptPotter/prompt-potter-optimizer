# hz2: only an error its arm answers for may break an arm

You are chain **hz2**. Root **R14**, its row "Three holes in a row are blamed on the arm" (`docs/specs/code-debt-cleanup.md`), with hz1's symptom beside it (R32). Read `common.md`, `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`), hz1's
report (`git show origin/out/hz1-report:report.md`) and ln16's. This stub wins over all.

- **Model: Opus. BASE: `3ef17e1c8`** (`origin/arc/ln16`): `git fetch origin arc/ln16 && git checkout -B arc/hz2 3ef17e1c8`.
- **Why it matters:** the provider was slow and dropped connections through the night of 12-24. Three unmeasured cells in a row end an arm as `Broken`, tell L1 that the arm was at fault, and the round goes on without a pause. That is a false finding about
  an arm nobody measured.

## Links, one commit each, `wip/hz2` after each
1. The case first, red on the base: a leg whose arm meets three `SERVER` cells in a row. Wanted: the run stops `panel_hole` (or the category's own stop), no breakage is filed, L1 is told nothing against the arm, and the resume buys those cells alone.
2. **The root:** `walk.py::_abort_reason` counts charged errors only; an uncharged one is a hole whatever its number. One rule read off `ERROR_CATEGORY_INFO`, no second list. Every reader of a breakage then reads a true one. A backend that is really down must
   not be asked for every remaining cell of a panel first: say what ends the walk early and prove it (the calls made before the stop, before and after).
3. **An inner arm's own refused mutation** (`application/inner/spawn.py::_resolve_inner_cell`) is filed UNSCOREABLE, a hole that every resume meets again. Read whether it can still happen behind ag2's door and op2's rule. If yes, it is the arm's own
   fault and is charged under the category that says so; if no, delete the branch. Say which.
4. The ledger row closed, CHANGELOG in the user's words.
- **Keys:** a move is accepted where a decision really changes; name each. No migration code.
- **Proof:** before and after on the leg. Full gate `--py --web --against 3ef17e1c8`, moved legs attributed. Tests only by the repo's own rule. No paid call, no xdist, no WSL gate, never `--no-verify`. Edit with the Edit tool, never by patch scripts.
- **Push:** `wip/hz2`, `arc/hz2`, `out/hz2-report`, under 60 lines.
