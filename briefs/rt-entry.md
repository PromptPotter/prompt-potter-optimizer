# rt-entry: one form of a candidate, one address (the step that decides whether to build it)

Base: `3b26bc6a86` on `origin/base/roots45`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/specs/backbone-v2.md` (law 2: one shape for every subject, whole when made, one address), `webapp/CLAUDE.md`.

**The root.** One candidate is served in five forms: `Candidate`, `ServedArm`, `LiveCandidate` (`domain/dashboard_rows.py`), `HierarchyCandidate` (`domain/hierarchy.py`), `CellCandidate` (`domain/cell_rows.py`). The page therefore finds, joins and falls back between them in some 38 places (`lib/search-point.ts`, `lineage-candidates.ts`, `candidate-views.ts`, `workspace.tsx`), and a count or a name can be right in one pane and stale in the next.

**The operator wants it only if the first step proves it.** That step is this chain:
1. **The table.** Each of the five forms, field by field: who fills it, from which record, who reads it (page, terminal, `--json`, an embedded host), whether two forms can disagree and when. Then each finder and join on the page: which two forms it bridges, and whether it falls when there is one.
2. **The trial.** Build the one form for the two that lie closest, at the server, and move every reader of those two, page and terminal. Not a sixth form: at the end there are four. Measure before and after on the largest offline L4 run and on an ordinary one: bytes of the dashboard answer and of the tree, how often it is sent again while a round runs, time to make it, lines, functions and types by `scripts/complexity_ledger.py`.
3. **The verdict,** by a rule fixed now. Go on if at least half of the finders and joins fall in the whole move, the answer does not grow by more than a tenth, and lines, functions and types all end smaller. Otherwise say no, and which smaller piece of it is worth having alone.
4. **If yes:** the landings in order, each with its files, each ending smaller, each green alone.

Refute your own first form once: a live candidate that has answered three of twenty rows, one skipped, one refused before it was sent, one from another campaign (a copy, a comparison), a selection on other rows than the round's, an L4 candidate whose rows are whole runs.

**The page looks and reads the same,** pixel for pixel outside clocks. **Rules.** The trial stays on `arc/rt-entry` and lands only on the verdict. No line in `CHANGELOG.md`, no judge. No optimizer's request, decision or key moves. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report:** at most 80 lines, the verdict first.
