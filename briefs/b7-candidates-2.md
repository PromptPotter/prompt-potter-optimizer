# b7-candidates-2: the served line knows its retired arms without building the tree (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/arc/b7-candidates` at `dcea7a9` (its base is `17aa10e78`). Continue that chain: its links L0–L8 stand,
and its report is `origin/out/b7-candidates-report:report.md`. Push your arc as `arc/b7-candidates-2`, and keep L0–L8
in its history.

**Why.** L5 serves the line's arms through `application/hierarchy_subtree.py::off_line`, called at
`served_dashboard.py:986` and `:1020`. That call builds the campaign's whole subtree (`_Build.campaign`) on every
dashboard read, only to learn which candidates are tagged `superseded`. The chain introduced this cost, so it is closed
before the chain lands.

**Links.** Each link is one commit.
- **L9, the retired set comes from what decided it.**
  - A line's retirement is decided by its cycles' supersedes: `CycleHolds.superseded_by`, the fork's cut round, and a
    rewind. `domain/cycle_line.py` already folds each ledger of the line (`LastOf`, `EachOf`).
  - Serve the retired addresses from the line's folds, or from `domain/cycle_index.py`, which carries `superseded_by`.
    Never build the tree.
  - `off_line` goes, and the tree's `_candidate` reads the same verdict, so one rule decides it in both places.
  - Done when:
    - `git grep -cE "off_line\(" -- promptpotter` reads 0;
    - a dashboard read calls `_Build.campaign` 0 times, which a pytest counts;
    - the lineage tree's `superseded` tags are unmoved on every leg.
- **L10, the lens lede is a served `Said`.** `LensFork.lede` is a plain `str`, so `ApplyScenarioPanel.tsx:47` lost its
  `<strong>`. Serve it as the `Said` row the other ledes are, and the panel renders it.

**Data.** Wire only, with no SURVIVOR touched. Every leg must read UNMOVED, derived UNMOVED, with the six digests equal.
Regenerate the served values.

**Done when:** both links' greps and counts read their targets, the full gate is green, and the row "The served line
rebuilds its campaign's tree on every read" never needs filing.
