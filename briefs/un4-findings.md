Findings on the web app at `572ef9c71`, by two readers each: the first found it, the second tried to break it; what stands here is the second one's word. Paths without `webapp/` in front are under `webapp/`.

## S3. The served tree of nested pipelines is flattened into a page-made list type, copied into a second page-made type, and then rebuilt into a tree.
- **verdict:** CONFIRMED
- **why:** reads.ts:176-263 flattens resp.nests through collect(). useNestedPipelines.ts makes the same placeholder rows again while the read is out. PipelineStack.tsx:79-94 copies each row field by field into Layer, and draw() at :127 finds the children again by parent. NestedLayer.schema has no reader. 'enabled' repeats the roots: nests is NO_NESTS whenever served is null (:43-47). The one user is PipelineStack; no test names the types. PipelineStack already rebuilds its layers on every render, so no memo is lost.
- **root_fix:** nestedPipelinesRead answers one ReadResult<DatasetPipelineResponse> per root, in root order. It keeps its per-root try/catch, reportIncident, the id and stood: {}. PipelineStack holds one recursive walk from (dataset, read, response) to Layer and gathers the served 'unread' reasons there. While the composite read itself is waiting or failed, each root becomes a Layer carrying that read and no view. CAMPAIGN_LAYER moves to the stack. The walk now runs in render, not inside load, so a throw in it would reach the error boundary; nothing in it throws on the served shape. The nit at docs/specs/code-debt-cleanup.md:819, which names this hook and collect, is settled in the same edit. Re-test: an L4 campaign with nested datasets, one dataset whose pipeline read fails, the waiting state, the zoom strip.
- **deleted:** 128
- **added:** 62
- **visible:** nothing
- **files:** ["lib/api/reads.ts", "lib/hooks/useNestedPipelines.ts", "components/pipeline/PipelineStack.tsx"]

## A5. The served file list is turned into two in-between shapes before it becomes the tree on screen.
- **verdict:** CONFIRMED
- **why:** Read FileTree.tsx in full. FileLeaf (18-24) is the served FileEntry (types.generated.ts:2836-2845) plus its last path segment. buildTree (35-51) fills DirNodes, and dirNodes (65-74) walks them once to make the FileNodes the Tree draws. FileScopes (104-118) is the only user, and grep finds these names in no other file and no test. The `scope === "campaign" ? … : "cycle"` fold guards a value the contract already closes to those two. FilesResponse.entries are served in order, so grouping by first-seen segment gives the same order as today.
- **root_fix:** components/files/FileTree.tsx: one recursive function from FileEntry[] at a depth and prefix to FileNode[]. It groups by the next path segment in a Map (not a record, so integer-like names keep the served order), puts directories before files, and a leaf holds the served FileEntry with its last segment as the label. FileScopes filters the entries by scope. DirNode, FileLeaf, ScopedTree, makeNode and buildTree go.

Re-test: node keys must stay byte-identical (`cycle:`, `cycle:dir/`, `cycle:dir/file`), since folder flips are remembered under them. An empty scope still draws nothing, folders still come before files, and the picked file stays lit.
- **deleted:** 57
- **added:** 25
- **visible:** nothing
- **files:** ["components/files/FileTree.tsx"]

## F1. Icons are drawn by hand as raw <svg> in seven files although the kit has one Icon that writes the same attributes, and the paperclip is drawn twice.
- **verdict:** CONFIRMED
- **why:** I opened all 13 sites. components/ui/icons.tsx:18-31 writes the same attributes. CopyButton.tsx:141,160,178 and Thread.tsx:16 match it literally. The filled ones (SKIP_ICON, PAUSE_ICON, PLAY_ICON, ZoomGlyph) carry no stroke, so Icon's stroke=none plus round caps draws nothing new. TOOLS_ICON lacks only strokeLinejoin, and its path has no joins and its other shapes are circles. The two Composer svgs gain aria-hidden, which is harmless because both buttons carry an aria-label. The paperclip path is identical in Thread.tsx and Composer.tsx:67. RunMasthead.tsx already draws an ad-hoc <Icon viewBox=...>, so the pattern exists. ComposerTools THINK_ICON and SEARCH_ICON must stay as they are (butt caps, no round join). Most of the saving is in the four multi-line svgs; the one-line ones net about zero.
- **root_fix:** components/ui/icons.tsx: add IconAttach (size 18, viewBox 0 0 18 18, strokeWidth 1.5). Thread.tsx::FileChip and Composer.tsx draw it. CopyButton.tsx::CopyIcon/FailIcon/CheckIcon, Composer's send, ComposerTools CODE_ICON/TOOLS_ICON, PipelineStack.tsx::ZoomGlyph, RemoteControl.tsx SKIP_ICON and the chevron (keep className="chev"), and RunControlButton.tsx PLAY_ICON/PAUSE_ICON all become <Icon size viewBox strokeWidth>. Re-test: compare pictures of the composer, a copy button in its three faces, and the remote bar with its chevron open.
- **deleted:** 71
- **added:** 36
- **visible:** nothing
- **files:** ["components/ui/icons.tsx", "components/ui/CopyButton.tsx", "components/chat/Thread.tsx", "components/chat/Composer.tsx", "components/ingest/ComposerTools.tsx", "components/pipeline/PipelineStack.tsx", "components/shell/remote/RemoteControl.tsx", "components/shell/remote/RunControlButton.tsx"]

## F7. Each lazily loaded pane is named in three lists that must be kept in step: a loader, a wrapped export and the preload list.
- **verdict:** CONFIRMED
- **why:** lazy-panes.tsx (47 lines) names each of five panes three times: loader, export and preloadLazyPanes. A pane missing from the third list is never preloaded, and nothing reports it. Readers are families.tsx:9 and ViewTabs.tsx:4,33,34, and both keep their imports. I type-checked the after-shape with the app's strict flags for a pane without props, one with props (AccountView's tab) and a memo pane (SpendPane). It is clean only with the lazy result annotated as `const Loaded: ComponentType<P>`, as `suspended` does today through its parameter. Preloading and rendering both reach the same cached import(), so nothing loads twice, and Vite still sees five literal import() calls. It nets about 9 lines and counts because the hand-kept preload list goes.
- **root_fix:** components/shell/lazy-panes.tsx: lazyPane<P>(load: () => Promise<ComponentType<P>>) pushes `load` to a module list, builds `const Loaded: ComponentType<P> = lazy(() => load().then((c) => ({ default: c })))` and returns the Suspense wrapper. There are five one-line exports, and preloadLazyPanes walks the list and still swallows a miss with .catch. Re-test: hovering the view tabs fetches all five chunks, a first open of each view shows Loading and then the pane, and a missing chunk still reaches ErrorBoundary.
- **deleted:** 21
- **added:** 12
- **visible:** nothing
- **files:** ["components/shell/lazy-panes.tsx"]

## F4. CSS rules repeat what already stands: seven reduced-motion blocks under a global one, and six rules that never change a pixel.
- **verdict:** CONFIRMED
- **why:** foundation/reduced-motion.css sets animation-duration, iteration-count, transition-duration and scroll-behavior with !important on *, ::before and ::after. Every page loads it: app/mount.tsx:3 and app/boxes/page.tsx:4 both import styles/index.css. I read the transitions behind the seven blocks (account.css:119,121; dashboard.css:92; onboarding.css:19; remote.css:85; login.css:32; dashboard-pipeline.css:121). None has a delay, and no ts or tsx listens for an animation or transition end, so 0.01ms equals none. candidates-forest.css:82's opacity:1 does matter against .lineage-node.unknown .lineage-stub (:39-40, 0.6, same specificity). Moved into the base rule at :69-75 it wins by order, and with motion on the endless pulse overrides it. No-effect rules checked: dashboard.css:52 repeats the colour of :51; node-surface.css:76 repeats the flex of :70; dashboard-pipeline.css:145-146 repeat the fill and stroke of :141-142; no component draws a class `card` for files.css:8; remote.css:70 has the same body as :68.
- **root_fix:** Delete the seven prefers-reduced-motion blocks and leave foundation/reduced-motion.css as the one answer. Add opacity:1 to the .lineage-node.mask-alt/.mask-divergence .lineage-stub base rule in candidates-forest.css. Delete the five no-effect rules and join .remote-spend-warn to the .remote-babysat selector. Re-test with reduced motion on: the forest with a masked node that is also unknown, the pipeline rail's scroll, and the folds in About and in the mechanism list.
- **deleted:** 25
- **added:** 2
- **visible:** nothing
- **files:** ["app/styles/domains/account.css", "app/styles/domains/candidates-forest.css", "app/styles/domains/dashboard-pipeline.css", "app/styles/domains/dashboard.css", "app/styles/domains/login.css", "app/styles/domains/onboarding.css", "app/styles/domains/remote.css", "app/styles/domains/node-surface.css", "app/styles/domains/files.css"]

## F5. The same label and value list is styled twice in two places, and the hover card writes its own list out by hand twice beside its Facts component.
- **verdict:** CONFIRMED
- **why:** node-surface.css:61-67 equals :39-45 rule for rule except the gap (6 against 8px) and the mono dt; .l1v-title (:53) equals .l1v-block-head (:57). No other rule selects .opt-detail-field. account.css:147,148,150 equals shell.css:146-148 except that .rowhover-facts dd adds overflow-wrap:anywhere, which cannot show on short byte strings such as '12.3 MB'. LeafSplit is drawn at AccountStorageTab.tsx:68 and RowHoverCard.tsx:146, both with short values. RowHoverCard.tsx:99 and :122 write Facts' own dl again. The key `node.key` becomes the label `node · key`, which is just as unique. I type-checked Facts taking [string, ReactNode][], fed both by the existing [string, string][] and by a map that returns a fragment, and it is clean.
- **root_fix:** L1Variants.tsx: the three lists use `opt-detail-fields l1v-fields` with `opt-detail-field` rows, and the title uses l1v-block-head. node-surface.css: drop .l1v-title and the .l1v-field* rules and keep two lines, `.l1v-fields{gap:var(--space-6)}` and `.l1v-fields dt{font-family:inherit}` (inherit, not a named face), both after the opt-detail rules. LeafSplit.tsx: `rowhover-facts leaf-split`; account.css keeps only the data-indent rule. RowHoverCard.tsx::Facts takes [string, ReactNode][] and draws all three lists. Re-test: the l1_generate node with edits, overrides and recombinations; a campaign's hover card with Declared config and On disk open; the account's storage tab.
- **deleted:** 41
- **added:** 21
- **visible:** nothing
- **files:** ["app/styles/domains/node-surface.css", "app/styles/domains/account.css", "components/node-surface/L1Variants.tsx", "components/account/LeafSplit.tsx", "components/shell/sidebar/RowHoverCard.tsx"]

## F6. Which colour a tone has is written once in ui.css and again, tone by tone, for the sidebar mark, the phase dot and the lift figure.
- **verdict:** CONFIRMED
- **why:** All 13 rules (shell.css:90-95 and :187-190, searchpoint.css:70-72) resolve to the ink ui.css:51-69 gives, and candidates.css:38 .rank-mark already uses the target form. Lower specificity is safe. No unlayered descendant rule colours these spans; the only `span` colour rule is .sidebar-tree-active-filter-text (shell.css:62), which holds none of them. .l4-eff is only put on spans and on a Plot row div, never on a td, so ui.css:12 `td:first-child` cannot win, and Plot's own rules sit in @layer ui. Every dot's nearest tone is its own chip or figure (FigureRow.tsx:29, JobsDock.tsx:130,148, RunMasthead.tsx:57). Without `.tone-quiet{--tone-ink:initial}` a quiet mark inside a toned parent would inherit the parent's ink, so that rule is needed. It nets only about 9 lines and counts because the second and third statement of the tone map disappear. The chat, Plot, alert and jobs-dock tone rules really differ and stay.
- **root_fix:** shell.css: .sidebar-tree-mark takes color:var(--tone-ink,var(--color-text-secondary)) and .phase-dot the same as background; the ten tone rules go. searchpoint.css: one new base rule .l4-eff{color:var(--tone-ink,var(--color-text-secondary))} replaces the three. ui.css: .tone-quiet{--tone-ink:initial}. Re-test in both themes: sidebar marks for a live, paused, ended and failed run; the jobs list with a queued run; the masthead's running dot; lifts that gained, lost and span zero.
- **deleted:** 15
- **added:** 6
- **visible:** nothing
- **files:** ["app/styles/domains/ui.css", "app/styles/domains/shell.css", "app/styles/domains/searchpoint.css"]

## F8. Accent, success, live, danger, warn and new are each stated twice, as a hex and again as an rgb triplet that must be kept equal by hand.
- **verdict:** CONFIRMED
- **why:** I compared all eleven pairs (tokens.css:12-13,78,80-83; themes.css:13-15,24-33) and each triplet equals its hex. The readers are exactly those listed. No ts or tsx reads a -rgb name, and lib/theme.ts::getCss is only called for --text-xs (PipelineFlow.tsx:135). Nothing outside foundation/ redeclares a --color-* token, and the box page sets no token of its own, so hex and tint cannot part today and will not after. --status-tint and --status-edge are read only at tokens.css:86-93. The gradients and the pulse-active keyframes mix one colour at two strengths, so a different interpolation space changes nothing. color-mix is inside the build's floor (the installed Vite's default target is chrome111, safari16.4, firefox114, and vite.config.ts sets no other). It nets only about 6 lines and counts because a hand-kept second statement of eleven colours goes; most lines are rewritten in place.
- **root_fix:** tokens.css and themes.css: drop the eleven --color-*-rgb declarations and make --status-tint/--status-edge percentages (12%/35% dark, 18%/45% light). Every rgba(var(--color-x-rgb),a) becomes color-mix(in srgb,var(--color-x) a%,transparent) in tokens.css, themes.css, account.css:68, chat.css:41,42,112, dashboard-pipeline.css:22,43,58,92,140,160,163,186, onboarding.css:35,117, Chip.module.css:39,82 and SegmentedControl.module.css:50,55. Closing check: grep '\-rgb' in the css finds nothing. Re-test by comparing pictures in both themes: an active pipeline node, status chips and tiles, a selected chip and segment, and the candidates plot's series.
- **deleted:** 43
- **added:** 37
- **visible:** nothing
- **files:** ["app/styles/foundation/tokens.css", "app/styles/foundation/themes.css", "app/styles/domains/account.css", "app/styles/domains/chat.css", "app/styles/domains/dashboard-pipeline.css", "app/styles/domains/onboarding.css", "components/ui/Chip.module.css", "components/ui/SegmentedControl.module.css"]
