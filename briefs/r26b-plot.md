# r26b-plot: marks on a shared axis have one renderer, `Plot` (SVG), on an axis derived from served rows

**BASE:** `d1526bc71` (= `origin/release/next`). Every file:line and count below was read there; recount at BASE.
`common.md` binds you; where it differs, this brief wins. **It differs four ways:** (1) `webapp/` and docs only: no
data reshape, no step, no wipe, no key moves (the six behaviour keys, the landing key and `SERVED_CONTRACT`
`662e617b0d9e1ee4` are read at BASE; a move of any is a failed proof); (2) the shrink measure is `git diff
--shortstat d1526bc71 HEAD -- webapp ':!*.generated.*' ':!webapp/package-lock.json'` and the vitest test count,
which FALLS (`docs/specs/webapp-v2.md` § Must not regress); `-- promptpotter` reads 0; (3) "rows to file" and
"three cuts stop the chain" do not apply inside this root: a holder outside Owns in a file no other R26 chain
owns is added to Owns and named; one in a file r26a, r26c or r26d owns is LEFT and named
(`r26-webapp-v2-plan.md` § The fences); (4) no "Next pass": a link too big is split into more links here.
**SPEC:** `docs/specs/webapp-v2.md` § Plot, § State, § Must not regress, whole. Where it and this brief differ, say so.
**ROOT (R26, step 2):** every pane through `Pane` and `ReadState`; a view is subjects × reading × arrangement. Your
slice: the Plot reading. Its axis is a pure derivation of served rows, its series come from one registry, its
arrangement and cursor are the address's fields, and nothing is read back from a canvas. chart.js leaves.
**PROBE (yours):** `git grep -lE 'chart\.js|react-chartjs-2|lib/chart"|ensureChartRegistered|CHART_DEFAULTS' --
webapp ':!webapp/package-lock.json'` 11 files → 0; `git grep -c PlotGeometry -- webapp` 12 in 4 → 0; your share of the
root's probe, `git grep -cE 'readGap\(|\.status [!=]== "(idle|loading|ready|failed)"' --
webapp/components/candidates/TimeLane.tsx` 3 → 0.
**ROWS IT CLOSES (text and Re-test: `git show d1526bc71:docs/specs/code-debt-cleanup.md`, § R26):** **Spend's
chart draws no key** · **The mask panel's open state is keyed on the root campaign**.
**WHAT STAYS OPEN OF THIS SLICE, with the reason:** the steps AHEAD of `at` drawn as ahead. They need the folded
read to name the rows ahead of `at`, a served move in `domain/dashboard_fold.py`, which r23 holds; it is r26e.
Until then a lane draws what the read serves, as at BASE. Nothing else.
**RUNS NOW**, abreast of r26a and r26c, before or after r04 and r05 (no shared file). **LANDS AFTER r26a:** the
in-flight bar's pulse takes its ink from r26a's `.tone-live` (link 1). **The arc lands whole or not at all:** only
with the chain's probe at 0; a chain that stops early pushes `wip/` and reports, and nothing of it is landed (a
tree with the bars on SVG and Spend on chart.js never reaches `release/next`).
**FOREGROUND:** never end your turn on a running background sub-agent or command. **PUSH** `wip/r26b-plot` after
every link. **THE BAR:** readability first; mobile first (390 px before 1280); no CSS anchor positioning; notes
quieter than data; honest traces: a missing value draws blank, never 0; unknown is not $0.

## Why
- The bars' x-axis is read back from a chart.js canvas a frame late (`FitnessChart.tsx:354–376`, `xBridge`), so the
  tree and the steps draw nothing until it arrives (`DendrogramStrip.tsx:10`, `TimeLane.tsx:13`,
  `useCandidatesModel.ts:3, 64–67`; the guards at `lineage-tree.ts:141` and `time-ray.ts:82`). The centres are
  (i + ½)/n: the only payload is a gutter width.
- Marks on a shared axis have five renderers: chart.js (`FitnessChart`, `SpendPane`, `EvidenceCharts`), SVG in
  percent (`DendrogramStrip`, `TimeLane`, `ui/IntervalRow`), SVG in viewBox pixels (`AccountActivityTab.tsx:121–179`),
  SVG in absolute pixels (`Forest`), CSS tiles (`TrajectorySeriesView`). Legends: four, and Spend's is asked of a
  plugin `lib/chart.ts:20–29` never registers.
- Kept, chart.js costs six hand plugins (`FitnessChart.tsx:57–377`), the theme re-ink bridge (`getCss`, `cssPx`,
  `useThemeVersion`: 37 lines hold them), a canvas mock in the tests (`FitnessChart.test.tsx`, 169 lines) and a
  canvas with no keyboard.

## Where the plan is wrong
- **`.scratch/webapp-v2/A-charts.md` is from 12-04.** Its `CostStrip` is `dashboard/scoring/SpendPane.tsx`, its
  `CandidatesCard` is `CandidatesPane.tsx`, `HardSamplesHeatmap` is gone. Use it as a map of symptoms, never of lines.
- **"Plot and Rows touch disjoint files" holds only with two seams named:** `compare/EvidenceCharts.tsx` is yours
  though `compare/` is r26d's, and its exports (`EvidenceCharts`, `Coverage`, `SeriesLegend`, `CompareView`,
  `ComparePane.tsx:30`) keep their names and props; `Coverage` is a matrix over `DataTable`, r26c's and r26d's,
  which you leave. `dashboard/samples/TrajectorySeriesView.tsx` is yours and its export `SeriesView`
  (`SampleTrajectory.tsx:6`, r26c's file) keeps its name and props.
- **The per-arm spend is served already** (`domain/arm_reading.py:239` `ArmReading.spend`;
  `domain/dashboard_rows.py:398` the round's `remainder`). No server edit is yours. r13 changes what an OUTER row's
  `spend` holds: read the field as served, null as unknown.
- **The crown sentences, the lane title and the mint glyph are hand-worded in your files** (`DendrogramStrip.tsx`,
  `Forest.tsx`, `lineage-tree.ts::KIND_GLYPH`). They are R24's rows, served by R24's chain after you. Move the
  strings as they are; re-point the ledger's citations if a symbol moves; reword nothing.

## Links (one commit each, in this order; the last leaves the probe at 0)
### 1. The axis is derived; `Plot` draws the bars, the tree and the steps [no key]
- **Wrong:** above. Also the series registry is the candidates' alone (`series.ts:36` `valueOf: (v: CandidateBar)`)
  and a series is found by a chart label string (`seriesByKey(String(ds.label))`).
- **The decision:** one derivation in `lib/derivations` returns the axis from the served rows: a band scale whose
  slots (candidate, cell, sample) are grouped by round, centres (i + ½)/n, gutters CSS constants. `ui/Plot` (grown
  from `ui/Lanes`, which it replaces) lays lanes on it; a lane is a list of series keys with at most two units,
  the second on a labelled right axis, its own row on a phone. The registry (grown from `series.ts`) gives each
  series its key, served words, ink (a `var(--…)` token, never a resolved colour), grain, unit, mark and value. The
  marks are a closed set: bar, stacked bar, line, point with whisker, ribbon, tick, cell, tree link. `FitnessChart`'s
  six plugins become marks; the pulse is CSS under `prefers-reduced-motion`.
- **The pulse's ink is the live tone's (DECIDED, operator 12-11: a live run and a finished one are two greens;
  r26a adds `--color-live`):** `FitnessChart.tsx:306` reads `--color-success` for the in-flight bar's glow. The
  SVG pulse wears `tone-live` and strokes `var(--tone-ink)`; it names no colour and no fallback. On your branch
  alone `.tone-live` sets no `--tone-ink` (r26a's `ui.css` does), so the pulse is uninked until the landing
  rebase: say so under its screenshot, and prove the class with a `dom` fact. Never open `ui.css` or `tokens.css`.
- **The mask row rides here:** `useCandidatesModel.ts:31, 45` keys `maskOpen` on `viewed.root.campaignId`; key it on
  the drawn campaign's address (`pathCampaign`), as the lanes are. The fix is the key this hook passes:
  `lib/state/view-state.ts` is r26c's and its `maskOpen`, `expandedLanes` and `expandedForLane` fields stay as
  they are. New arrangement state is an address key (link 3), never a view-store field.
- **Measure SVG paint HERE, before links 2–4 are built** (Candidates is the densest plot; see link 4): if a frame
  costs more than the canvas did, stop at this link, push `wip/`, report; the arc is not landed.
- **First, the facts (red at BASE):** the tree and the steps draw on first paint with no canvas mounted (a `dom`
  test with no canvas mock); the mask opened on inner run A reads closed on inner run B.
- **Holders:** `candidates/FitnessChart.tsx` whole (593); `candidates/{series.ts, DendrogramStrip.tsx, TimeLane.tsx,
  useCandidateBars.ts, useCandidatesModel.ts:3, 31, 45, 64–67, CandidatesPane.tsx:26–45, 162, lineage-tree.ts:141–144,
  TreePairing.tsx}`; `lib/derivations/time-ray.ts:82–113`; `ui/Lanes.*`; `candidates/__tests__/FitnessChart.test.tsx`.
- **Probe:** `git grep -c PlotGeometry -- webapp` 12 in 4 → 0; `git grep -c xBridge -- webapp` 5 in 1 → 0.
- **The walk:** `e2e/walk/dashboard.spec.ts:41–45, 60–62` asserts on `<canvas>` (yours: rewrite them on the SVG
  lanes, and keep "every chart is named for a screen reader" as a fact about the lanes). `e2e/harness.ts` and
  `e2e/world.ts` are read-only for you, r26a and r26c. `walk/responsive.spec.ts:82` (r26a's) reads the image named
  "Session lineage cladogram" (`Forest.tsx:223`): the name stays. **The rule:** before a class or an accessible
  name in your files changes, `git grep` it over `webapp/e2e`; one a spec outside Owns reads is kept as it is.
- **Symbols docs cite, kept by name:** `lineage-tree.ts::layout` (`docs/specs/webapp-v2.md:140`, the lander's
  file: `doc-claims` goes red if it moves); `lineage-tree.ts::KIND_GLYPH` (`code-debt-cleanup.md:1090`, re-pointed
  by you if it moves).

### 2. The cursor is the address: `at` is the playhead, the candidate slot the pick [no key]
- **Wrong:** `TimeLane.tsx:42` keeps the picked step in a `useState` while `at` rides the address; "Rewind here"
  (`:134–137`) is a second press that moves `at`; the fitness canvas has no keyboard and no reading line; `TimeLane`
  has its own key map (`:52`).
- **The decision:** picking a step moves the viewed moment (`navigate({ at })`); viewing the past is not a separate
  act, and the view never issues a rewind. An inner run's step opens that run. Each Plot has one playhead, one key
  map (one focus stop per lane, arrows inside it, 44 px on a coarse pointer), one reading line holding each lane's
  served words at the cursor (`role="status"`), and one legend drawn from the registry. `TimeLane`'s read branches
  (`:61–62, 113`) go through `ReadState`.
- **Holders:** `candidates/TimeLane.tsx:36–66, 113–140`; `ui/ChartReading.*` (its reading line becomes the Plot's);
  `CandidatesPane.tsx` (`FitnessLegend`); `e2e/walk/dashboard.spec.ts`.
- **Probe:** your share of the root's probe 3 → 0; `git grep -c "Rewind here" -- webapp` 1 → 0.

### 3. Spend is a lane: per round by default, per candidate on a press, with its key [no key]
- **Wrong:** `SpendPane.tsx:22–38` builds chart.js datasets ad hoc on its own round axis and asks for a legend no
  plugin draws (the row).
- **The decision:** the cost series are registry rows at two grains. Per round: a stacked band across its round's
  candidates. One press switches to per candidate: each arm's own billed spend, as served. A call several arms
  share is the round's and is never split, in the client or anywhere; the per-candidate lane draws the round's
  remainder as its own mark. An arm with no billed call reads unknown, never $0; a replayed cell's $0 is a
  measured zero and draws as one; a floor draws as a floor, never as a $0 bar. The grain and the lanes'
  arrangement (a series docked into another lane or split out) are address keys, spelled once in
  `lib/address.ts::ViewKeys`, kept by `campaignKeys`, absent from the hash at their default. The `spend` family
  stays a view: the same Plot under the cost lane's arrangement.
- **Holders:** `dashboard/scoring/SpendPane.tsx` whole; `lib/address.ts:87–117, 186–192, 283–290` (the keys, their
  spelling and parse) and its test; `shell/lazy-panes.tsx:5`.
- **Probe:** the row's re-test (the Spend lane names each ink) as a `dom` fact; a null `ArmReading.spend` renders
  the unknown mark, a served 0 the zero mark (two facts).

### 4. The remaining marks are lanes; chart.js leaves [no key]
- **Wrong:** the last three renderers and two dependencies.
- **The decision:** `EvidenceCharts`' grouped, overlaid and line views are marks and an arrangement on a cell
  axis; its merged view, `OuterSignalPanel` and `ui/IntervalRow` are the same Plot rotated, one lane per subject;
  `TrajectorySeriesView` and `AccountActivityTab`'s `ActivityBarChart` are cell and stacked-bar lanes. Then
  `lib/chart.ts`, `ui/ChartReading.*`, `ui/IntervalRow.*`, `ui/Lanes.*`, the theme re-ink bridge and the canvas mock
  are deleted, and `chart.js` and `react-chartjs-2` leave `package.json`. `RoundAxis` keeps its own layout.
- **The paint measure (taken at link 1, reported here):** SVG paint on the densest cycle the walk world serves,
  one path per series with label thinning (`lib/chart.ts::labelStep` and `unclutteredLabels` are pure: keep their
  rule, moved beside the axis derivation with `lib/__tests__/chart-labels.test.ts`), by a throwaway Playwright
  script (never committed). NO CHROMIUM (see Proof): the measure cannot run. Report instead the SVG node count
  a `dom` render of that cycle draws, per lane, and that it grows with series, not with points; the chain goes
  on, and the paint measure is owed at the desk before the landing, named in the report.
- **The lock, on LINUX only** (`uname -s` reads `Linux`; `scripts/gatehouse/lockfile.py:38–39`; never on
  Windows). The repo pins no npm (`package.json` holds no `packageManager`; CI runs Node 22's own): use the npm
  `npm ci` ran with, and let the diff's shape be the proof. `cd webapp && npm uninstall chart.js react-chartjs-2
  --package-lock-only` (it edits `package.json` and the lock, installs nothing). The lock's diff may hold ONLY
  removals: `chart.js`, `react-chartjs-2`, and a package only they required (`@kurkle/color`). Any other hunk (a
  version, a `resolved` URL, a `peer` or `dev` flag, `lockfileVersion` off 3) means a different npm rewrote the
  lock: `git checkout` both files and stop, named. Then `rm -rf node_modules && npm ci` and `python
  scripts/gate.py --only lockfile` green. Report `node --version`, `npm --version` and the lock's +/−.
- **Holders:** `compare/EvidenceCharts.tsx` (314; `Coverage` left); `dashboard/scoring/OuterSignalPanel.tsx`;
  `dashboard/samples/TrajectorySeriesView.tsx`; `account/AccountActivityTab.tsx:63–179`; `lib/chart.ts` (134) and
  `lib/__tests__/chart-labels.test.ts` (it imports `"../chart"`, so the chain's probe does not list it);
  `ui/{ChartReading,IntervalRow,Lanes}.*` and their tests (every importer is a file of yours: checked at BASE);
  `lib/theme.ts::seriesColor` (its two readers are yours); `package.json:19, 22`; `shell/lazy-panes.tsx:4–5`
  (the comment); `components/CLAUDE.md:10` and `lib/CLAUDE.md` where they cite a chart or canvas rule.
- **`lib/theme.ts` is not the bridge:** `cssPx` and `getCss` stay (`pipeline/PipelineFlow.tsx:18, 145`, r26a's
  file, measures text with them), `useThemeVersion` stays (`account/AccountPreferencesTab.tsx:7, 90`), as do
  `applyTheme`, `readStoredTheme` and `seriesVar` (`Sidebar.tsx`, `VendorLogo.tsx`, others). Delete a def only
  when `git grep` reads no reader left.
- **Probe:** the chain's (11 files → 0) and `git ls-files webapp/lib/chart.ts webapp/lib/__tests__/chart-labels.test.ts`
  → empty; `git grep -cE "getCss|cssPx|useThemeVersion" -- webapp` 37 in 7 → the survivors above, each named
  (`PipelineFlow` 2, `AccountPreferencesTab` 2, their defs).

## Owns
`components/candidates/**` but `ApplyScenarioPanel.tsx` (r26d), `FitnessRankSummary.tsx` and `SampleSetControl.tsx`
(R24's rows; untouched); `dashboard/scoring/{SpendPane,OuterSignalPanel}.tsx`;
`dashboard/samples/TrajectorySeriesView.tsx`; `account/AccountActivityTab.tsx`; `compare/EvidenceCharts.tsx`;
`ui/{ChartReading,Lanes,IntervalRow}.*`, the new `ui/Plot.*` (its CSS is `ui/Plot.module.css`: new rules go
there, never into a shared domain file); `lib/chart.ts`, `lib/__tests__/chart-labels.test.ts`;
`lib/theme.ts` (`seriesColor` alone);
`lib/derivations/time-ray.ts` and the new axis derivation; `lib/address.ts`; `shell/lazy-panes.tsx`;
`package.json`, `package-lock.json` (you alone, among every running chain);
`domains/{candidates,candidates-forest,scoring}.css`; `e2e/walk/dashboard.spec.ts`; the tests beside each.
**Shared files** (edit only what is named; a shared CSS file takes deletions only, never a reorder or a reformat):
`components/ui/index.ts` (lines `4`, `14`, `15`: delete them, and put `./Plot` on line 15's place; r26c edits
line 29 and adds under it); `lib/derivations/index.ts` (your own export lines);
`domains/hard-samples.css` (r26c's file: you delete only `:27–28` and `:33–51`, the `st-row-label`,
`st-col-header`, `st-series*`, `st-legend*`, `st-hover*` and `st-chip*` rules, each once its class reads 0;
`.st-sq` and its tones `:21–26` are read by r26c's `SampleTrajectory.tsx` and are not yours: the Plot's cell mark
has its own class); `domains/{account,compare-evidence,dashboard}.css` (only rules whose selectors your
components use; `account.css` also holds r26c's `AccountUsageTab` rules); `webapp/CLAUDE.md`,
`components/CLAUDE.md` (`:10`, the canvas line; `:6` is r26c's), `lib/CLAUDE.md` (a line your commit makes stale);
`docs/specs/code-debt-cleanup.md` (your two rows, each deleted in the link that closes it; re-pointed citations;
never the R26 header `:1156` or the index row `:55`, the lander's).
**One mapping of a measured cell to its tone:** your cell mark and r26c's Matrix cell both draw `?`, `x` and
unmeasured. Read the tone from the derivation the tiles read at BASE; add no second mapping, and name the
function in the report so r26d finds one.
**Read-only for all three chains:** `lib/test-utils/**`, `vitest.config.ts`, `e2e/{harness,world}.ts`,
`ui/states.tsx` (call `ReadState` as it stands at BASE; a state it lacks is named, never added).
**Never touch:** `pipeline/**`, `node-surface/**`, `ingest/**`, `ui/{states.tsx,overlay.ts,Menu.*,Popover.*}`,
`foundation/*.css`, `domains/{ui,shell,node-surface,node-surface-frame,dashboard-pipeline}.css` (r26a);
`measurements/**`, `files/**`,
`dashboard/samples/{HeatmapPane,SampleTrajectory}.tsx`, `shell/sidebar/**`, `ui/DataTable.*`,
`lib/state/view-state.ts`, `shell/families.tsx` (r26c); `compare/**` but `EvidenceCharts.tsx`, `searchpoint/**`,
`dashboard/scoring/ScoringInspector.tsx`, `lib/state/{workspace.tsx,compare-selection.ts}` (r26d);
`lib/hooks/{useQueuedStart,useIngestFlow}.ts`, `lib/api/commands.ts` (r04, r05); every `*.generated.*`;
`promptpotter/**`, `scripts/**`; `docs/specs/{roadmap,webapp-v2}.md` (report the sentence for each).

## Proof
- **Per link:** its facts red at BASE and green at the tip; its probe; `python scripts/gate.py --changed`; the
  walk's slice `cd webapp && node e2e/start.mjs e2e/walk/dashboard.spec.ts --project=touch`.
- **Seen, per link:** screenshots at 390 and 1280 (`page.screenshot({ path: test.info().outputPath(…) })`, as
  `e2e/walk/account.spec.ts:84`) of Candidates paired and freed, Spend at both grains, the Evidence charts, the
  outer signal and Account's activity, in both themes for link 1. PNGs on the report branch, never in the tree.
- **Must not regress, each as a fact that was green at BASE and stays green:** served order, never re-sorted; a
  null blank, never 0; an unread window unread; `?`, `x` and unmeasured distinct; a column is the hit, not its
  mark; every Δ names its floor (I8); pulse and tweens under `prefers-reduced-motion`.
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
  above is then replaced by its `dom` fact (the lanes draw, each is named, the legend names each ink, the
  reading line holds the served words) with `tsc`, `eslint` and `vite-build`; you still rewrite
  `dashboard.spec.ts` and say it never ran. The report says "playwright not run, nothing seen", never green,
  and lists what the desk owes before the landing: the walk, the paint measure, the screenshots.
- **The gate gets no slower:** `npx vitest run`'s wall at BASE and at the tip, same box, three runs each, the
  medians reported; the tip's is below BASE's (the canvas mock leaves). `dashboard.spec.ts` keeps its test count
  and its one 6 s wait (`:46`); no new spec file, no `waitForTimeout` added.
- **Counts:** `npx vitest run`'s test count at BASE and at the tip (it falls); +added/−deleted per link over
  `webapp`; the built bundle's size before and after (`npm run build`'s own lines).

## Symptoms (a smell one edit closes in an owned file is FIXED and listed; any other names its root)
- `useCandidatesModel.ts` (204 lines) is a model hook the spec's § State refuses ("No model hooks"): after link 1
  say what it still holds; its `useCompareSelection` lines are r26d's.
- Round ticks are spelled three times (`FitnessChart.tsx`, `Forest.tsx`, `pipeline/RoundAxis.tsx`): the tick mark
  closes the first two; `RoundAxis` is r26a's file, named.
- `lib/chart.ts:45–54` `lineLook` curves a line between measurements (`tension: 0.3`): a drawn value nobody
  measured. The line mark joins points straight.
- `FitnessChart.tsx:564` fixes y to 0–1: say what the axis derives its domain from.
- `account/AccountActivityTab.tsx:152` hides its chart from a reader (`aria-hidden`) with no reading line: the
  Plot's reading line closes it.

**Push:** `arc/r26b-plot`; `wip/r26b-plot` after every commit.
**Report** (`out/r26b-plot-report`, ≤400 words): per link the commit and +added/−deleted; each probe before →
after; each fact red → green; the Chromium check's answer; the paint measure or its node-count stand-in; the
lock's diff, `node --version` and `npm --version`; the test count, vitest's wall and the bundle size before →
after; the `lib/theme.ts` survivors; the cell-tone function; the web lane per check; every fixed point unmoved; the two seams' exports unchanged; the
sentences for `webapp-v2.md` § Already standing. Appendices: Rows closed (titles), Symptoms, holders added to
Owns, the screenshots' names.
