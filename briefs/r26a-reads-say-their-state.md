# r26a-reads-say-their-state: a read's state has one renderer; a live run and a finished one are two greens

**BASE:** `d1526bc71` (= `origin/release/next`). Every file:line and count below was read there; recount at BASE.
`common.md` binds you; where it differs, this brief wins. **It differs four ways:** (1) this chain edits `webapp/`
and docs only: no data reshape, no step, no wipe, and no key moves (read the six behaviour keys, the landing key and
`SERVED_CONTRACT` `662e617b0d9e1ee4` at BASE; a move of any is a failed proof); (2) the shrink measure is
`git diff --shortstat d1526bc71 HEAD -- webapp ':!*.generated.*'`; the vitest test count rises only by the facts
the links name (list each), and a hand-rolled-branch test a fact replaces is deleted with it; the wall bound is
under Proof; `-- promptpotter` reads 0; (3) "rows to file" and "three cuts stop the chain" do not apply inside this root: a
holder outside Owns in a file no other R26 chain owns is added to Owns and named; a holder in a file r26b, r26c or
r26d owns is LEFT and named (`r26-webapp-v2-plan.md` § The fences); (4) no "Next pass".
**ROOT (R26):** every pane through `Pane` and `ReadState`. Your slice: every read drawn in `pipeline/`,
`node-surface/`, `ingest/` and the sidebar's spend renders its state through `ui/states.tsx::ReadState`; no
component there branches on a read's `status`.
**PROBE (your share, 27 → 0; the root's is 39 → 0 with r26b's 3, r26c's 2 and r26d's 7):**
`git grep -cE 'readGap\(|\.status [!=]== "(idle|loading|ready|failed)"' -- webapp/components/pipeline
webapp/components/node-surface webapp/components/ingest webapp/components/shell/sidebar/AccountSpend.tsx
':!*/__tests__/*'` reads 27 in 11 files (node-surface 11, pipeline 7, ingest 7, `AccountSpend` 2).
**ROWS IT CLOSES (text and Re-test: `git show d1526bc71:docs/specs/code-debt-cleanup.md`, § R26):**
- **Four panes draw a stale body with no failure line**: its three holders here; the fourth, `chat/HardSamplesPreview.tsx`,
  is r26c's. YOU are this row's one editor: cut it to that holder and to the re-test's grep over
  `webapp/components/chat` (r26c never edits the row; the lander deletes what is left when both have landed).
- **The R26 header (`code-debt-cleanup.md:1156`, "PAUSED · probe: none yet; 11 rows stand") and the index row
  (`:55`) are the lander's:** r26b and r26c delete rows under them abreast. Edit neither; report your count.
- **`ReadState` reads a 404's ready-null answer as loading forever**: CLOSED at BASE (`ui/states.tsx:81–83`;
  `MeasurementsPane.tsx:287–303` reads through `Pane`). Prove it with one `dom` fact, then delete the row.
- **A steer fork's config rows start unlocked.**
- **An open menu covers the masthead's glance on a 375px phone.**
- The roadmap fork **`.tone-live` and `.tone-success` are one green** (`docs/specs/roadmap.md` § Forks; never edit
  the roadmap: report the line to drop).
**WHAT STAYS OPEN OF THIS ROOT after you:** steps 2–5 themselves (r26b, r26c, r26d, r26e) and their six rows.
Nothing of your slice.
**RUNS NOW**, abreast of r26b and r26c, before or after r04 and r05 (no shared file).
**FOREGROUND:** never end your turn on a running background sub-agent or command. **PUSH** `wip/r26a-reads-say-their-state`
after every link. **THE BAR:** readability first; mobile first; no CSS anchor positioning; notes quieter than data.

## Why
- `ui/states.tsx:1`: "a surface never hand-rolls a branch on `status`". 27 lines here do. The cost is the row: a
  kept body drawn under a failed re-read with no failure line (invariant I2), and four spellings of "loading".
- Step 1 moved every pane's frame onto `Pane` and left the bodies' read branches (`review-pane.md`, 12-05: "read
  states still hand-rolled"; `NodePane`'s `RunSection`, `CallRun`, `TargetProgram` named).
- `.tone-live` and `.tone-success` both resolve to `--color-success` (`shell.css:95, 98, 199`): a run in flight and
  a run that ended read alike in the sidebar and the masthead. The operator decided two greens on 12-11.

## Links (one commit each)
### 1. The pipeline and a node's panes render their reads through `ReadState` [no key]
- **Wrong:** `readGap` and `shownData` read by hand, the kept body drawn alone under a failure. A parent turns a
  read into a boolean for its child (`NodePane.tsx:169–170`: `loading`, `kindLoading`).
- **The decision:** each branch is one `<ReadState read subject idle? gone? empty?>`. A child that must know a read
  is in flight takes the READ and renders through `ReadState` itself; no boolean of a read crosses a prop. A sentence
  a site words today ("Resolving what this campaign runs…", "unknown — not empty") survives as that call's
  `subject`, `idle` or `gone`, or goes where `ReadState`'s own sentence says the same. `ReadState` gains a prop only
  when two sites need the same new state; say which. `PipelinePlaceholder` (`PipelineFlow.tsx:59–70`) keeps its rule:
  never a fabricated node under a failed read.
- **First, the fact (red at BASE):** a `dom` test per holder: a read that fails after a body landed draws the body
  AND "Could not re-read …; this is its last read." (`states.tsx:93`).
- **Holders:** `pipeline/PipelineFlow.tsx:60–62, 131`; `pipeline/NodeKnobsPanel.tsx:86–95`;
  `pipeline/ConnectorInspector.tsx:14–18`; `pipeline/OptimizerPane.tsx:34, 61`; `pipeline/PipelineStack.tsx:42`;
  `node-surface/NodeConfigEditor.tsx:236–250`; `node-surface/NodePane.tsx:61, 169–170, 293–301, 335–337, 424–426,
  467–477`; `node-surface/MeasurementRun.tsx:50–72`; `node-surface/PromptFieldsEditor.tsx:89`.
- **Probe:** the row's own, `git grep -cE "readGap\(" -- webapp/components/pipeline webapp/components/node-surface
  webapp/components/chat` 4 → 0; your share over `pipeline node-surface` 18 → 0.

### 2. The check-in's pick list and the sidebar's spend render their reads through `ReadState` [no key]
- **Wrong:** `ingest/DatasetPickList.tsx:45–47, 97–103` joins two reads by hand (ready when both are; each failure
  its own line; a wait when neither failed); `ingest/IngestConversation.tsx:75` repeats the join for a count;
  `shell/sidebar/AccountSpend.tsx:10–17` words "…" and "unavailable" itself.
- **The decision:** one read state per read, drawn where its data is drawn. First, the fact: does
  `lib/read-cache.ts` or `lib/hooks/useRead.ts` already join two reads into one `ReadResult`? If it does, the pick
  list reads the join; if not, the two `ReadState`s nest and the count reads `readyData` of each. Never a new join
  helper beside the cache. `AccountSpend`'s idle stays nothing (an anon sees no spend: I4).
- **Holders:** the three files above; `IngestConversation.tsx:222` (`shownData(useConnector())`, a flag read: it
  stays, named).
- **Probe:** your share over `ingest` and `AccountSpend` 9 → 0. `lib/hooks/useIngestFlow.ts` is r04's: never open it.
- **A seam you keep:** `e2e/cold/launch.spec.ts:46` (r04's), `cold/pools-checkin.spec.ts:29, 78` and
  `spend/run.spec.ts:46, 93` press `.ingest-picklist-group` by its text ("Datasets", "Open check-ins"): the class
  and both headings stay. `e2e/harness.ts` and `e2e/world.ts` are read-only for you, r26b and r26c. Your
  `walk/responsive.spec.ts:60, 69` presses the sidebar tree (`.sidebar-tree-twist`, `.sidebar-tree-family`), which
  r26c rewrites and keeps by those names: do not re-spell them. `cold/onboarding-signed-in.spec.ts:49` reads
  `.account-spend.account-spend-exhausted` and `spend/{run,l4}.spec.ts` read the image named "Pipeline graph":
  both stay. **The rule:** before a class or an accessible name in your files changes, `git grep` it over
  `webapp/e2e`; one a spec outside Owns reads is kept as it is.

### 3. A config row's lock is the served flag, in both modes [no key]
- **Wrong:** `lib/derivations/node-config.ts:91–94`: a `values` row is seeded `locked: false` whatever
  `movable_by` says, so a steer fork's lock glyph and its node lock disagree, and `rowIntents` (`:99–101`) would
  send `open: true` for a held param.
- **The decision:** `locked` is `p.movable_by.length === 0` in both modes; `allowed` keeps its two meanings (the
  comment at `:91` stands: a values row offers the whole menu). DECIDED (operator, delegated 12-11): a steer
  fork's held param starts locked and its narrowing is sent closed (`rowIntents` then sends `open: false`). The
  sender, `searchpoint/SteerForkPanel.tsx`, is r26d's: it re-tests the sent ask; you never open it.
  `configRows` keeps its name (`code-debt-cleanup.md:1068`, an R24 row, cites `node-config.ts::configRows`).
- **Holders:** `node-config.ts:78–101`, its test in `lib/derivations/__tests__`; `NodeConfigEditor.tsx` where it
  reads `locked`.
- **Probe:** the row's re-test as a `dom` fact, red at BASE: a values-mode editor over a served param with an empty
  `movable_by` renders it locked.

### 4. An open menu and the controls under it [no key]
- **First, run the row's re-test at BASE:** `cd webapp && node e2e/start.mjs e2e/walk/responsive.spec.ts:40
  --project=touch`. `e2e/harness.ts::everyTapLands` (`:395–409`) already passes a portalled overlay over a button
  outside it. GREEN at BASE: the row is closed; delete it, say so, build nothing. RED: continue. NO CHROMIUM
  (see Proof): the re-test cannot run, so build nothing, leave the row standing and name it "not re-tested" in
  the report; the row is not counted closed.
- **The decision (if red):** an open menu claims the taps it covers: the press outside it closes it and is spent,
  as `ui/Popover.tsx` dismisses today (read its outside-press first; one mechanism for both). No CSS anchor
  positioning; `ui/overlay.ts::useAnchored` keeps placing by the trigger's rect.
- **Holders:** `ui/overlay.ts:11–27`, `ui/Menu.tsx`, `ui/Popover.tsx`; `e2e/walk/responsive.spec.ts:40–54`.

### 5. A live run and a finished run are two greens [no key]
- **Wrong:** `shell.css:95` and `:98` set the same colour on `.sidebar-tree-mark.tone-live` and `.tone-success`;
  `:199` groups both phase dots; `ui.css:70–75` gives them glyphs (`↻`, `✓`) and no ink of their own.
- **DECIDED (operator, delegated 12-11):** a lighter live green, `--color-live`, enters the tokens beside the gain
  green. Not asked again. `tokens.css` mirrors the site repo's `BRAND.md`, which is outside this repo and which
  nothing in this chain edits: the report gives the sentence its "green is gain only" line needs.
- **The decision:** the tone owns its ink, once. `tokens.css` and `themes.css` gain `--color-live` (and its
  `-rgb`) beside `--color-success`; `ui.css` sets `--tone-ink` for `.tone-live` and `.tone-success` as it does for
  `.tone-warn` (`:58–61`); `shell.css:95–99` and `:199` read `var(--tone-ink)`, so no rule names a colour per
  surface. Finished keeps `--color-success` (it also inks every gain mark: `hard-samples.css:14, 23`,
  `chat.css:93`). Live is a lighter green of the same family, and never colour alone: its `↻` and its pulse stay
  (WCAG 1.4.1), the pulse under `prefers-reduced-motion`. First list who reads `var(--tone-ink` (`git grep`): a
  surface whose drawn ink changes because `.tone-success` now sets it is named in the report.
- **Every ink of a run in flight moves, not the two tone lines alone** (else the landing is half a decision). At
  BASE a live run is also inked `--color-success` at: `node-surface.css:18` (`.opt-detail-status.live`,
  `NodePane.tsx:126`); `dashboard-pipeline.css:14` (`.round-tab-live-dot`, `RoundAxis.tsx:58`), `:58` and `:147`
  (the running node) with their pulses `:1, 22`. Each reads `--color-live`. `shell.css:91` `.sidebar-tree-live` has
  no reader in `webapp/components`: delete the rule. `dashboard-pipeline.css:84–92` `.connector.live` is a
  connection's health, not a run: it stays, named. One holder is NOT yours: `candidates/FitnessChart.tsx:306` (the
  in-flight bar's glow) is r26b's, which draws it under `.tone-live` from `var(--tone-ink)` and lands after you.
- **Pick the value by arithmetic over the token values (no browser needed), and report it:** WCAG relative
  luminance, both themes. ≥ 3:1 on every `--color-background-*` (hover included) as a mark, and ≥ 4.5:1 wherever
  it inks words; distinct from `--color-overlap` (`#2dd4bf` dark, `#0F766E` light). A contrast ratio between the
  two greens is NOT a bar: white itself reaches 2.5:1 against `#10b981`, and on the light theme 4.5:1 on white
  caps a text ink at luminance 0.18 beside `#1a8265`'s 0.17. Report the pair's OKLab ΔL and ΔE per theme, the
  widest ΔL the background bars allow; where no lighter value passes 4.5:1 as words (light theme), words take
  the text ink and the mark alone takes `--color-live`. Start from `#6ee7b7` dark; move lightness, not hue.
- **Holders:** `foundation/tokens.css:78–85`, `foundation/themes.css:24–25`; `domains/ui.css:53–75`;
  `domains/shell.css:91, 95–99, 199` (r26c edits other rules of this file and leaves these lines, and the three
  lines around each, byte-identical); `domains/{node-surface,dashboard-pipeline}.css` as above;
  `shell/masthead/RunMasthead.tsx:58`; every `tone-live` holder `git grep -n "tone-live" -- webapp` lists (4
  lines in 3 hand files at BASE). `TONES` is generated from the server: no tone is added, so no generated file moves.
- **Probe:** `git grep -cE "tone-(live|success)[^{]*\{[^}]*--color-success" -- webapp/app/styles/domains/shell.css`
  3 → 0; `git grep -cE "(live|active)[^{]*\{[^}]*color-success" -- webapp/app/styles` → only the `.connector` lines;
  the roadmap row's re-test ("the two tones differ") as the two token values per theme, reported.
- **Seen (webapp/CLAUDE.md: a display field is not done until you have SEEN it):** screenshots at 390 px, both
  themes, of the sidebar holding a finished run's mark and a live one, and of the masthead's back button. The walk
  world's run is finished: for the live mark, a throwaway Playwright script (never committed, never in a `wip/`
  push) sets `tone-live` on one mark. The PNGs go on the report branch. NO CHROMIUM: the arithmetic above and
  the probes are the proof; the report says "not seen" and the desk walk is owed before the landing.

## Owns
`components/{pipeline,node-surface}/**`; `ingest/{DatasetPickList,IngestConversation}.tsx`;
`shell/sidebar/AccountSpend.tsx`; `ui/{overlay.ts,Menu.*,Popover.*,states.tsx}`; `lib/derivations/node-config.ts`;
`foundation/{tokens,themes}.css`, `domains/{ui,node-surface,node-surface-frame,dashboard-pipeline}.css`;
`e2e/walk/{responsive,shell}.spec.ts`; the tests beside each.
**Shared files** (edit only what is named): `domains/shell.css` (`:91, 95–99, 199`; every other rule is r26c's);
`components/ui/index.ts` (no line: you add no primitive; r26b and r26c edit it); `webapp/CLAUDE.md` and
`components/CLAUDE.md` (only a line your commit makes stale: `components/CLAUDE.md:4`; `:6` is r26c's, `:10`
r26b's); `docs/specs/code-debt-cleanup.md` (the rows above, each deleted in the link that closes it; never the
R26 header or the index row). `ui/states.tsx` is yours alone: r26b and r26c call `ReadState` as it stands at
BASE, so a prop you add is optional and no existing prop changes meaning. Kept by name (docs you may not edit
cite them): `states.tsx::ReadState`, `overlay.ts::useAnchored`, `node-config.ts::configRows`.
**Read-only for all three chains:** `lib/test-utils/**`, `vitest.config.ts`, `e2e/{harness,world}.ts`.
**Never touch:** `candidates/**`, `dashboard/**`, `account/**`, `lib/chart.ts`, `lib/theme.ts`, `lib/address.ts`,
`package*.json` (r26b); `measurements/**`, `files/**`, `shell/sidebar/**` but `AccountSpend`, `chat/HardSamplesPreview.tsx`,
`ui/DataTable.*`, `lib/state/view-state.ts`, `shell/families.tsx` (r26c); `compare/**`, `searchpoint/**`,
`lib/state/workspace.tsx`, `lib/hooks/useRunControl.ts` (r26d); `lib/hooks/{useQueuedStart,useIngestFlow}.ts`,
`e2e/cold/launch.spec.ts` (r04); `lib/api/commands.ts` (r05); every `*.generated.*`; `promptpotter/**`,
`scripts/**`; `docs/specs/{roadmap,webapp-v2}.md` (report the sentence for each).

## Proof
- **Per link:** its fact red at BASE and green at the tip; its probe; `python scripts/gate.py --changed`.
- **Generated:** `python scripts/gate.py --only ts-types`, `--only served-values`, `--only specs` green with no
  rewrite. A hunk in a generated file means your base drifted: stop and name it.
- **Web lane at the tip:** `python scripts/gate.py --web` (`lockfile`, `eslint`, `vitest`, `vite-build`, `tsc`,
  `playwright`). `playwright` flaked on the cloud box on 12-11 (`gate-readings.md:108`): a red on
  `cold/launch.spec.ts` or `walk/account.spec.ts` is re-run once and named.
- **Chromium, checked first, before link 1:** after `npm ci`, `cd webapp && node -e
  "import('@playwright/test').then(m=>m.chromium.launch()).then(b=>b.close()).then(()=>console.log('chromium ok'))"`.
  If it throws: never `npx playwright install` (an install is the operator's). Every proof here then rests on
  `tsc`, `eslint`, the `dom` facts and `vite-build`; link 4 builds nothing; link 5 is proven by arithmetic; the
  report says "playwright not run, nothing seen", never green, and lists the walks the desk owes before landing
  (`walk/{responsive,shell}.spec.ts` at `touch`, the two screenshots).
- **The gate gets no slower:** `npx vitest run`'s wall at BASE and at the tip, same box, three runs each, the
  medians reported; the tip's is not above BASE's + 5 s. No new e2e `test(`, no new spec file, no
  `waitForTimeout` added: a fact is a `dom` test beside its component.
- **At the tip, once:** the full gate and `gate.py --against d1526bc71`: every fingerprint, decision, request,
  `WORLD`, the landing key and `SERVED_CONTRACT` UNMOVED. `--only surface-ledger`: no row raised. `--only
  doc-claims` green: a `path::symbol` a doc cites still resolves.
- **Counts:** `npx vitest run`'s test count at BASE and at the tip; +added/−deleted per link over `webapp`.

## Symptoms (a smell one edit closes in an owned file is FIXED and listed; any other names its root)
- `NodePane.tsx` is 507 lines holding five sections (`OptimizerProgram`, `TargetProgram`, `RunSection`, `CallRun`):
  after link 1 say which are one Document reading; the split is r26d's step 5.
- `pipeline/PipelineFlow.tsx:131` and `ingest/OptimizerSetupSection.tsx:14` read a flag off `useConnector()` with
  `shownData`: a survivor of the plan's `shownData` reading. Name every survivor.
- `ui/states.tsx::Loading` and `Empty` are importable by any component: after links 1 and 2, list who still imports
  `Loading` outside `ui/` (`git grep -c "<Loading" -- webapp/components` is 17 in 12 at BASE, `ui/states.tsx` included).
- `MeasurementsPane.tsx:290` marks a stale body by `read.status === "loading"` beside `lib/state/busy.tsx`'s
  `aria-busy`: r26c's file; say whether your `ReadState` work makes it one mechanism.

**Push:** `arc/r26a-reads-say-their-state`; `wip/r26a-reads-say-their-state` after every commit.
**Report** (`out/r26a-reads-say-their-state-report`, ≤400 words): per link the commit and +added/−deleted; each
probe before → after; each fact red → green; link 4's re-test at BASE; link 5's two colours per theme with their
measured contrasts, ΔL and ΔE, and the screenshots or "not seen"; the Chromium check's answer; vitest's wall
before → after; the web lane per check; every fixed point unmoved; the sentences for `roadmap.md`,
`webapp-v2.md` and `BRAND.md` (site repo, never edited here: its "green is gain only" line needs the matching
sentence, that a second, lighter green marks a run in flight). Appendices: Rows closed (titles), Symptoms,
holders added to Owns, `shownData` survivors.
