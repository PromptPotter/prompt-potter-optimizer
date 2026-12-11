# r26c-rows: every list of rows has one core, `Rows`, and three skins: Table, Tree, Matrix

**BASE:** `d1526bc71` (= `origin/release/next`). Every file:line and count below was read there; recount at BASE.
`common.md` binds you; where it differs, this brief wins. **It differs four ways:** (1) `webapp/` and docs only: no
data reshape, no step, no wipe, no key moves (the six behaviour keys, the landing key and `SERVED_CONTRACT`
`662e617b0d9e1ee4` are read at BASE; a move of any is a failed proof); (2) the shrink measure is `git diff
--shortstat d1526bc71 HEAD -- webapp ':!*.generated.*'` and the vitest test count, which FALLS
(`docs/specs/webapp-v2.md` § Must not regress); `-- promptpotter` reads 0; (3) "rows to file" and "three cuts stop
the chain" do not apply inside this root: a holder outside Owns in a file no other R26 chain owns is added to Owns
and named; one in a file r26a, r26b or r26d owns is LEFT and named (`r26-webapp-v2-plan.md` § The fences); (4) no
"Next pass": a link too big is split into more links here.
**SPEC:** `docs/specs/webapp-v2.md` § Rows, § State, § Must not regress, whole. Where it and this brief differ, say so.
**ROOT (R26, step 3):** every pane through `Pane` and `ReadState`; a view is subjects × reading × arrangement. Your
slice: the Rows reading. One core holds a flat list of `{key, depth, kind}`, its expansion in the keyed view store,
a virtual window with measured sizes, a roving keyboard index, row-count ARIA, 44 px rows on a coarse pointer, a
pinned first column and served order only. Three skins draw on it.
**PROBE (yours):** `git grep -c "useVirtualizer" -- webapp ':!*/__tests__/*'` 2 in 1 file (`ui/DataTable.tsx`: the
import and the call) → 2 in 1 file, the core; `git grep -c CardFrame -- webapp/components/files` 3 → 0; `git grep -cE 'role="tree"' -- webapp/components
':!*/__tests__/*'` 0 → 1 (the Tree skin; the sidebar and Files draw through it); `git ls-files
webapp/components/dashboard/samples/HeatmapPane.tsx` → empty; your share of the root's probe, `git grep -cE
'readGap\(|\.status [!=]== "(idle|loading|ready|failed)"' -- webapp/components/measurements
webapp/components/shell/sidebar/RowHoverCard.tsx` 2 → 0.
**ROWS IT CLOSES (text and Re-test: `git show d1526bc71:docs/specs/code-debt-cleanup.md`, § R26):** **With no root
cycle the Files pick does nothing** · **A Files spec skips instead of walking under a parallel walk** · the
`chat/HardSamplesPreview.tsx` half of **Four panes draw a stale body with no failure line** (r26a closes the other
three holders and is that row's one editor: you never edit its text; your report says its last holder is closed,
and the lander deletes what is left when both have landed). The R26 header (`code-debt-cleanup.md:1156`) and the
index row (`:55`) are the lander's: edit neither.
**WHAT STAYS OPEN OF THIS SLICE, with the reason:** Compare's tables (`compare/{ComparePane, FactorGrid,
HeadToHeadVerdict, PairwisePanel, SearchpointPanels}.tsx`, `EvidenceCharts.tsx::Coverage`, `lift-columns.tsx`) keep
calling the Table skin as they do at BASE: r26d dissolves them, and their minted rank (`withReadRank`) needs a
served move in files r13 holds. The trajectory's objective word (`SampleTrajectory.tsx:17`) is r26e's served move.
**RUNS NOW**, abreast of r26a and r26b, before or after r04 and r05 (no shared file).
**FOREGROUND:** never end your turn on a running background sub-agent or command. **PUSH** `wip/r26c-rows` after
every link. **THE BAR:** readability first; mobile first (390 px before 1280); no CSS anchor positioning; notes
quieter than data; served order only, never a client re-sort; a value a person acts on is shown, any other is not
drawn.

## Why
- Measured cells have four renderers: the Samples table (`MeasurementsPane.tsx:291–301`), an `<ol>`
  (`chat/HardSamplesPreview.tsx:88–117`), a `<ul>` (`searchpoint/SubjectFlips.tsx`, r26d's) and CSS tiles
  (`HeatmapPane.tsx:26–37`, `SampleTrajectory.tsx:55–77`). The Heatmap pane is a 57 × 22 px button of tiles; the
  candidate × sample matrix `useCells` serves is never drawn.
- There are three trees: `shell/sidebar/ForestRows.tsx` (389 lines, nine row components, the twist, button and list
  spelled at five sites), `files/FileTree.tsx` (template-string classes, two local sorts at `:115–116`), and
  `DataTable`'s groups. None has `role="tree"`, arrow keys or a roving index.
- `ui/DataTable.tsx` (189) makes every clickable row a tab stop (`:154`), fixes rows at 30 px (`:27`) below the 44 px
  floor, and states "exactly one of `rows` / `groups`" in a comment (`:48`).

## Where the plan is wrong
- **`.scratch/webapp-v2/B-tables.md` is from 12-04.** `HardSamplesHeatmap` is gone, `panes.tsx` is
  `shell/families.tsx`, `CellPanel` is `measurements/OpenedCell.tsx`. A map of symptoms, never of lines.
- **`RoundFileView.tsx:26` no longer mints a rank** (it reads the served `r.rank`). The one minted rank left is
  `compare/lift-columns.tsx:20` (`withReadRank`), r26d's.
- **The Table skin keeps `DataTable`'s name and call shape.** Seven files you may not open call it
  (`compare/` six, with `EvidenceCharts.tsx`). It is the same component grown onto the core, not a second one: no
  alias, no wrapper. The comment at `:48` becomes a discriminated `rows | groups` type only if those seven call
  sites compile unchanged; else it stays a comment and r26d closes it. Say which.
- **`families.tsx` is yours alone** among the three abreast chains: the `heatmap` row's body changes here.
- **A sidebar row reads on expand, never on hover** (decided 12-05): the Tree keeps `ForestRows.tsx:131`'s lazy read.
- **Two seams the plan's "disjoint" misses, kept by you:** (1) `candidates/SampleSetControl.tsx:8` (no chain's file)
  imports `SampleTrajectorySeries` from `SampleTrajectory.tsx`: that export keeps its name and props. (2) Walks you
  may not open press your DOM: `e2e/walk/responsive.spec.ts:60, 69` (r26a's) presses `.sidebar-tree-twist` and
  `.sidebar-tree-family`, and `e2e/harness.ts:363` reads `.mobile-list .sidebar-tree-item[aria-current="true"]`.
  The Tree skin's sidebar rows keep those three class names and `aria-current`. `e2e/harness.ts` and `e2e/world.ts`
  are read-only for r26a, r26b and you: if a link cannot keep a selector they read, stop and name it. (3)
  `responsive.spec.ts:63–70` hovers `.sidebar-tree-family` and expects a `role="note"` card inside the viewport: a
  family row keeps its hover card. The `heatmap` family id stays (`lib/address.ts` is r26b's; `harness.ts:135`
  opens `/spend/heatmap/…`): only its body changes. (4) `spend/run.spec.ts:115`
  reads `main` → `role="table"` over `ingest/DatasetPreview.tsx`: the Table skin keeps `role="table"`. (5)
  `harness.ts:373` waits on `[aria-busy]`: the stale-body mark stays that attribute. **The rule:** before a class,
  a role or an accessible name in your files changes, `git grep` it over `webapp/e2e`; one a spec outside Owns
  reads is kept as it is.
- **`shell.css` has two owners by line.** r26a owns `:91`, `:95–99` (`.sidebar-tree-mark.tone-*`) and `:199`, and
  rewrites them. You leave those lines and the three lines around each byte-identical, and the Tree's mark keeps
  the class `sidebar-tree-mark` beside its tone class. New Tree rules go in the skin's own module CSS.
- **`hard-samples.css` has two owners by line.** Yours: `:1–26` and `:29–32` (`hs-*`, `st-panel`, `st-title`,
  `st-objective`, `st-sq*`, `st-delta*`, `st-nochange`). r26b deletes `:27–28` and `:33–51` (its
  `TrajectorySeriesView` rules). Deletions only; never a reorder or a reformat.
- **One mapping of a measured cell to its tone:** your Matrix cell and r26b's Plot cell mark both draw `?`, `x`
  and unmeasured. Read the tone from the derivation the tiles read at BASE; add no second mapping, and name the
  function in the report.

## Links (one commit each, in this order)
### 1. The core, under the Table skin; the columns are declared once [no key]
- **Wrong:** above. Also columns are spelled per surface: the fitness cell three times (`MeasurementsPane.tsx:136–
  161`, `RoundFileView.tsx:22–45`, `HardSamplesPreview.tsx`), and `MeasurementsPane` hides a column by comparing
  its id to a `GroupBy` literal (`:136`).
- **The decision:** `ui/Rows` is the core named in ROOT, over `@tanstack/react-virtual` with `measureElement` (no
  TanStack Table: its row models sort and filter in the browser). The Table skin is records × a column registry
  typed like `candidates/series.ts`: rank, candidate, sample, fitness, lift, cells and cost are declared once,
  each with its served word; a surface picks ids. A sort re-asks the read's `order` (`useCells`'s `rankedBy`);
  the skin takes no comparator. A group's open state is the keyed view store's, under the subject's address.
- **First, the facts (red at BASE):** arrow keys move one roving index and Tab leaves the table in one stop;
  `aria-rowcount` is the served count; a row is 44 px high under `(pointer: coarse)`; a group opened, the pane
  unmounted and remounted, is still open.
- **Holders:** `ui/DataTable.tsx` whole and its tests; `measurements/MeasurementsPane.tsx:35–46, 111–161, 284–304`;
  `files/RoundFileView.tsx:22–45, 130–137`; `account/AccountUsageTab.tsx`, `shell/SpendBuckets.tsx`,
  `ingest/DatasetPreview.tsx` (their column arrays); `lib/state/view-state.ts:16–36` (the fields).
- **Probe:** `git grep -c "tabIndex={onRowClick" -- webapp/components/ui` 1 → 0; `useVirtualizer` in one file.

### 2. The Matrix: Heatmap is a lens of Samples; the roster preview is a preset [no key]
- **Wrong:** the tiles above. `MeasurementsPane.tsx:111–113` keeps its lens in three `useState`s, lost on unmount.
  `HardSamplesPreview.tsx:19` reads `shownData` by hand and draws the kept body silently under a failure (the row).
  `MeasurementsPane.tsx:290` marks a stale body by `read.status` beside `lib/state/busy.tsx`'s `aria-busy`.
- **The decision:** the Matrix skin is row keys × column keys × a cell, with a pinned row header, intrinsic cell
  size and a scrolling wrapper (never `overflow: hidden`). Samples' lens is none, sample, candidate or matrix, a
  field of the keyed view store beside `cells`. `FAMILIES.heatmap`'s body is Samples under the matrix lens, and
  `HeatmapPane.tsx` is deleted with its mini tiles. `SampleTrajectory`'s tile grid is a Matrix; its `SeriesView`
  call (`:6`, r26b's export) is kept as it is. `HardSamplesPreview` is a `useCells({})` preset drawn through the
  core and `ReadState`. A stale body is `aria-busy`'s alone. `?`, `x` and unmeasured stay three distinct cells.
- **Holders:** `dashboard/samples/{HeatmapPane.tsx, SampleTrajectory.tsx:19–100}`; `shell/families.tsx:33`;
  `measurements/{MeasurementsPane.tsx, Roster.tsx}`; `chat/HardSamplesPreview.tsx` whole;
  `domains/{hard-samples,measurements}.css`; `e2e/walk/cells.spec.ts`.
- **Probe:** `git grep -c "hs-mini" -- webapp` 26 in 4 → 0; your two lines of the root's probe → 0; the row's fact, red at
  BASE: the roster preview under a failed re-read says "Could not re-read …" above its kept rows.

### 3. The Tree: Files and the sidebar [no key]
- **Wrong:** the two hand trees. `files/FileTree.tsx:59–63`: `useFilePick` keys the pick on the ROOT cycle, and with
  none the setter writes under a null key and does nothing (the row). `e2e/walk/records.spec.ts:29–30` counts the
  tree's buttons before the first has drawn, reads 0 under `fullyParallel` and skips (the row).
  `shell/sidebar/RowHoverCard.tsx:66` turns a read into an `error` boolean.
- **The decision:** the Tree skin recurses a served hierarchy on the core: `role="tree"`, one roving index, the
  twist, the row button and the child list spelled once. The sidebar's nine row kinds are row renderers handed to
  it, the origin row a header, expansion in the store's `opened`; `CompareToggle` (r26d's) stays the slot it is.
  Files' subject is the VIEWED cycle: the pick is keyed under it, and with no viewed cycle the pane says so and
  offers no pick. The picked file is the pane's `detail` (`ui/Pane.tsx::PaneDetail`), so a phone shows it in the
  body's place with one close; `RoundFileView`'s Scoreboard is a Table with no `CardFrame`.
- **First, the fact about order:** is `FilesResponse` served sorted as `FileTree.tsx:115–116` sorts it? If it is,
  the two client sorts go. If not, they stay, named in Symptoms with R24 as the root (a served order).
- **Holders:** `shell/sidebar/{ForestRows.tsx, RowHoverCard.tsx:60–70, Sidebar.tsx, SidebarContent.tsx}`;
  `files/{FileTree.tsx, FilesPane.tsx, FileViewer.tsx, RoundFileView.tsx}`; `lib/state/view-state.ts:34–35`
  (`filePick`); `domains/files.css`, the sidebar tree's rules in `domains/shell.css`;
  `e2e/walk/records.spec.ts:24–33`.
- **Probe:** `git grep -c CardFrame -- webapp/components/files` 3 → 0; `role="tree"` 0 → 1; the two rows' re-tests:
  Files with no viewed cycle offers no inert pick (a `dom` fact); two walks in a row skip only
  `compare.spec.ts`'s world-gated test (`python scripts/gate.py --only playwright`, twice).

## Owns
`components/measurements/**`; `components/files/**`; `dashboard/samples/{HeatmapPane,SampleTrajectory}.tsx`;
`shell/sidebar/**` but `AccountSpend.tsx` (r26a) and `CompareToggle.tsx` (r26d); `chat/HardSamplesPreview.tsx`;
`ui/DataTable.*`, the new `ui/Rows.*` and its skins; `account/AccountUsageTab.tsx`, `shell/SpendBuckets.tsx`,
`ingest/DatasetPreview.tsx`; `lib/state/view-state.ts`; `lib/hooks/useCells.ts`; `shell/families.tsx`;
`domains/{measurements,hard-samples,files}.css`; `e2e/walk/{cells,records}.spec.ts`; the tests beside each.
**Shared files** (edit only what is named; a shared CSS file takes deletions and in-place edits, never a reorder
or a reformat): `domains/shell.css` (the sidebar tree's rules but `:91`, `:95–99` and `:199`, r26a's);
`domains/hard-samples.css` (by line, as above); `domains/account.css` (only rules `AccountUsageTab` uses; r26b
edits `AccountActivityTab`'s); `foundation/responsive.css` (its two `hs-mini` lines); `components/ui/index.ts`
(line 29, and new lines directly under it; r26b edits lines 4, 14 and 15); `webapp/CLAUDE.md`,
`components/CLAUDE.md` (`:6` alone: its `<table` probe counts nothing, fix it; `:4` is r26a's, `:10` r26b's),
`lib/CLAUDE.md` (a line your commit makes stale); `docs/specs/code-debt-cleanup.md` (your two rows, each deleted in
the link that closes it; never the "Four panes" row, the R26 header or the index row).
**Read-only for all three chains:** `lib/test-utils/**`, `vitest.config.ts`, `e2e/{harness,world}.ts`,
`ui/states.tsx` (call `ReadState` as it stands at BASE; a state it lacks is named, never added).
**`lib/state/view-state.ts` is yours alone:** r26b reads `maskOpen`, `expandedLanes` and `expandedForLane` through
`useViewState`; those three fields, their names and their stored shape stay as they are.
**The Table skin needs no new package:** `@tanstack/react-virtual` is in `package.json` at BASE; the manifest and
the lock are r26b's.
**Never touch:** `pipeline/**`, `node-surface/**`, `ingest/{DatasetPickList,IngestConversation}.tsx`,
`ui/{states.tsx,overlay.ts,Menu.*,Popover.*}`, `foundation/{tokens,themes}.css`,
`domains/{ui,node-surface,node-surface-frame,dashboard-pipeline}.css` (r26a); `candidates/**`,
`dashboard/scoring/**`, `dashboard/samples/TrajectorySeriesView.tsx`, `account/AccountActivityTab.tsx`,
`compare/EvidenceCharts.tsx`, `ui/{ChartReading,Lanes,IntervalRow}.*`, `lib/chart.ts`, `lib/theme.ts`,
`lib/address.ts`, `shell/lazy-panes.tsx`, `package*.json` (r26b); `compare/**`, `searchpoint/**`, `lib/state/{workspace.tsx,
compare-selection.ts}`, `e2e/walk/{compare,views}.spec.ts` (r26d); `lib/hooks/{useQueuedStart,useIngestFlow}.ts`,
`lib/api/commands.ts` (r04, r05); every `*.generated.*`; `promptpotter/**`, `scripts/**`;
`docs/specs/{roadmap,webapp-v2}.md` (report the sentence for each).

## Proof
- **Per link:** its facts red at BASE and green at the tip; its probe; `python scripts/gate.py --changed`; the
  walk's slice `cd webapp && node e2e/start.mjs e2e/walk/cells.spec.ts e2e/walk/records.spec.ts --project=touch`.
- **Seen, per link:** screenshots at 390 and 1280 (`page.screenshot({ path: test.info().outputPath(…) })`, as
  `e2e/walk/account.spec.ts:84`): the Samples table grouped and flat; the matrix; the roster preview in Chat; Files
  with a file open; the sidebar with an inner run expanded. PNGs on the report branch, never in the tree.
- **Must not regress, each a fact green at BASE and at the tip:** served order with no comparator; a failure is not
  an empty (`useCells.ts:33–35`); `ui/press.ts::ownPress` on a row; the sticky header; the sidebar's
  lazy read; `DataTable.test.tsx` and the cells-states test ported, not dropped.
- **Generated:** `python scripts/gate.py --only ts-types`, `--only served-values`, `--only specs` green with no
  rewrite. A hunk in a generated file means your base drifted: stop and name it.
- **At the tip, once:** `python scripts/gate.py --web` (`lockfile`, `eslint`, `vitest`, `vite-build`, `tsc`,
  `playwright`), the full gate, and `gate.py --against d1526bc71`: every fingerprint, decision, request, `WORLD`,
  the landing key and `SERVED_CONTRACT` UNMOVED; `--only surface-ledger`: no row raised. `playwright` flaked on the
  cloud box on 12-11 (`gate-readings.md:108`): a red on `cold/launch.spec.ts` or `walk/account.spec.ts` is re-run
  once and named.
- **Chromium, checked first, before link 1:** after `npm ci`, `cd webapp && node -e
  "import('@playwright/test').then(m=>m.chromium.launch()).then(b=>b.close()).then(()=>console.log('chromium ok'))"`.
  If it throws: never `npx playwright install` (an install is the operator's). Every "Seen" and every walk slice
  above is then replaced by its `dom` fact with `tsc`, `eslint` and `vite-build`. Two things have no stand-in
  and stay OPEN, named, never counted closed: the row **A Files spec skips…** (its re-test is two walks; you
  still make the edit at `records.spec.ts:29–30` and leave the row standing), and the 44 px row (jsdom lays out
  no box: prove the rule by the class and the `(pointer: coarse)` CSS line, say "not measured"). The report
  says "playwright not run, nothing seen", never green, and lists the walks and screenshots the desk owes.
- **The gate gets no slower:** `npx vitest run`'s wall at BASE and at the tip, same box, three runs each, the
  medians reported; the tip's is not above BASE's + 5 s. `cells.spec.ts` and `records.spec.ts` keep their test
  counts; no new spec file, no `waitForTimeout` added (link 3's fix waits on the first entry, never on a clock).
- **Counts:** `npx vitest run`'s test count at BASE and at the tip (it falls); +added/−deleted per link over `webapp`.

## Symptoms (a smell one edit closes in an owned file is FIXED and listed; any other names its root)
- `MeasurementsPane.tsx:41–45` `GROUPS` and `HardSamplesPreview.tsx`'s `MARKS` / `labelAt` are client words for
  served sets: R24's ("a surface words nothing"). Leave the words; name each.
- `SampleTrajectory.tsx:17` `OBJECTIVE_LABEL` is a constant standing for a served field: r26e's.
- `DataTable.tsx:80` builds a virtualizer for a three-row table: the core decides by measured size; say the rule.
- `MeasurementsPane` walks prev/next over rows a collapsed group hides (its own order derivation beside
  `DataTable`'s): one flat list in the core closes it. Prove it with a fact.
- `ForestRows.tsx` `InnerCampaignRow` lost its hover card on 12-05 (`RESUME.md`): say whether the Tree's row
  renderer gives it back or the loss is the decision (a read on expand, never on hover).

**Push:** `arc/r26c-rows`; `wip/r26c-rows` after every commit.
**Report** (`out/r26c-rows-report`, ≤400 words): per link the commit and +added/−deleted; each probe before →
after; each fact red → green; the Chromium check's answer; the order fact of link 3; whether `rows | groups`
became a type; the cell-tone function; the test count and vitest's wall before → after; the web lane per check; every fixed point unmoved; the seam (`SeriesView`'s call) unchanged; the
sentences for `webapp-v2.md` § Already standing. Appendices: Rows closed (titles), Symptoms, holders added to
Owns, the screenshots' names.
