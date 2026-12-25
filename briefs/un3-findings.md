Findings on the web app at `572ef9c71`, by two readers each: the first found it, the second tried to break it; what stands here is the second one's word. Paths without `webapp/` in front are under `webapp/`.

## S1. One hook, useCampaignForest, carries two hosts' needs in an 18-field object; each host uses its own part and hands some of it on to a button that could read it itself.
- **verdict:** CONFIRMED
- **why:** lib/hooks/useCampaignForest.ts:54-166 has exactly two users (CandidatesPane.tsx:150, FreedForest.tsx:43) and no test. The bars use 6 fields. They still mount the cleanup dialog state, two useCommand slots, useFiles and the value map for nothing (:113-143). treeFreed/setTreeFreed are useKeys().treeFreed and setViewKeys (:68, :92). candidates is tree.facts.deep.candidates (:155). Each mount already holds its own openOn and command state, and FreedForest unmounts when the tree is paired, so moving cleanup and delete there changes nothing. The value map can go too: Forest.tsx:181 looks up n.candKey, which is cand.address (lineage-tree.ts:364), and n.node.facts.reading is already at hand, so metricLevel(metric, n.node.facts.reading) gives the same number. The reader's 205/100 is too high: much of it is a move.
- **root_fix:** useCampaignForest keeps {expanded, onLaneActivate, revealLane} and the opening latch. It stays mounted by both hosts, because the bars' mount opens the viewed lane while the tree is paired. The hook reads useViewed itself. FreedForest owns the cleanup command, delete-cycle, forkParent and viewedHasRounds. CandidatesPane owns forkedFrom and metric = primaryMetric(metrics, elected). TreePairing takes no props: it reads useKeys and useViewedLineage and calls setViewKeys. nodeOverlays, NodeOverlays, CampaignForest, LineageCleanup and Forest's valueByKey prop go. Shares FreedForest with root 8. Re-test: free and pair the tree, collapse the viewed lane and see it stay collapsed, press a fork mark on the paired strip (it frees the tree with that lane open), clean up empty stubs, delete an empty fork, open an L4 inner run.
- **deleted:** 170
- **added:** 80
- **visible:** nothing
- **files:** ["lib/hooks/useCampaignForest.ts", "components/candidates/CandidatesPane.tsx", "components/candidates/FreedForest.tsx", "components/candidates/Forest.tsx", "components/candidates/TreePairing.tsx", "lib/derivations/lineage-candidates.ts"]

## R2. Between the served lineage tree and the drawn forest stand a value map, a dispatcher over two unrelated functions, three arguments the hook can read itself, and layout fields nobody reads.
- **verdict:** CONFIRMED
- **why:** `nodeOverlays` (lineage-candidates.ts:132-142) maps address to `metricLevel(metric, reading)` over `campaignCandidates(tree)`. Those are the same candidates `lanes()` places (lineage-tree.ts:288-290), and each placed node carries its candidate in `n.node`.

I tried to break it on a repeated address, where the map's last write would win. An address repeats only among the bars (comment at lineage-tree.ts:129). A HierarchyCandidate's address is served as 'the key of every row', and Forest.tsx:378 already uses it as the React key. So the drawn number is the same.

`layout` has two callers, each with one fixed arm (DendrogramStrip.tsx:14, Forest.tsx:184). `PairedRow.crown`, `RoundNodePos.crown` and `RoundNodePos.spawn` are written and never read. The `crown` at CandidatesPane.tsx:338 is Plot's own prop, and Forest reads `cycle.facts.spawn`. `spineByKeyRound` is read only inside `freed` (:507).

One more dead field the reader missed: `PairedRow.round` (:62-63, :84) has no reader; `barRound` itself is still used by CandidatesPane.tsx:178.
- **root_fix:** Export `paired` and `freed`. Drop `layout`, `TreePlacement`, `LayoutOf`, `CladogramAnchor`, `PairedRow.crown`, `PairedRow.round`, `RoundNodePos.crown`, `RoundNodePos.spawn`, and `spineByKeyRound` from FreedLayout and the return (it stays a local). `extentKeys(root, address)`. Forest's `valOf` becomes `metricLevel(metric, n.node.facts.reading)`; `nodeOverlays`, `NodeOverlays` and `valueByKey` go.

`useCampaignForest(displayMetric)` reads the viewed address and `electedColumns(useViewedCycle()?.facts)` itself. CandidatesPane keeps its own `elected` memo, which its series context needs.

Three texts name `lineage-tree.ts::layout`, not one: components/CLAUDE.md:7, lib/state/view-state.ts:25 and docs/specs/webapp-v2.md:140.

Re-test: paired and freed tree, collapsed and expanded lanes, a round without a winner, a fork, pins, and a metric switch.
- **deleted:** 88
- **added:** 27
- **visible:** nothing
- **files:** ["webapp/components/candidates/lineage-tree.ts", "webapp/components/candidates/Forest.tsx", "webapp/components/candidates/FreedForest.tsx", "webapp/components/candidates/DendrogramStrip.tsx", "webapp/components/candidates/CandidatesPane.tsx", "webapp/lib/hooks/useCampaignForest.ts", "webapp/lib/derivations/lineage-candidates.ts", "webapp/lib/state/view-state.ts", "webapp/components/CLAUDE.md", "docs/specs/webapp-v2.md"]

## S8. 'Press a candidate: pick it, press it again: let it go' is written twice and lets go in two different ways, one of them steered by a flag that can never act.
- **verdict:** PARTLY
- **why:** The dead flag holds. The pick's address is pickedAddressOf(viewed.address, pick) (workspace.tsx:440-447), so a second press always names the viewed cycle. resumed() returns its argument when the campaign is the viewed one, and also when no listing holds the cycle, as for an inner run (workspace.tsx:296-301). So resume: true at ForestRows.tsx:422 does nothing. The hook itself is only a wrapper: the act can be a module function, and 'is it lit' is usePick()?.address compared at two rows. Merging the two ways of letting go is visible: navigate({cycle}) drops the viewed moment, while pickCandidate(null) keeps it (workspace.tsx:364-369). The reader also missed a third copy of the press, on the bars (CandidatesPane.tsx:156-161, :290).
- **root_fix:** Delete lib/hooks/useSelectNode.ts and its resume option. One module function beside pickCandidate in lib/state/workspace.tsx takes the candidate's pick and its cycle: if that is the held pick, navigate({cycle}) exactly as now, else pickCandidate(pick, cycle). ForestRows' CandidateRow and TimeLane's Pick button call it, and the row lights by usePick()?.address === cand.address. FreedForest and the bars keep pickCandidate(null) unless the operator accepts the merge. Re-test: press a sidebar candidate twice at the head, at a past moment, on an inner run's candidate and on another campaign's; press Pick in the timeline twice.
- **deleted:** 37
- **added:** 16
- **visible:** Nothing for the half counted here. Making every surface let go the same way is a proposal: a second press in the sidebar or on the timeline's Pick would then keep the past moment being viewed; today it jumps back to now.
- **files:** ["lib/hooks/useSelectNode.ts", "lib/state/workspace.tsx", "components/shell/sidebar/ForestRows.tsx", "components/candidates/TimeLane.tsx"]

## F2. Five sidebar rows carry their press twice: once on the tree row and once on a button inside it that exists only to repeat it.
- **verdict:** PARTLY
- **why:** The double press is real. Tree.tsx::TreeRow already acts on click, Enter and Space (:138-146), and ForestRows.tsx:296,320,346,381,431 repeat the same `press` in a tabIndex=-1 button. A press on a span reaches the frame through press.ts::ownPress, since the nearest control is then the [tabindex] row itself. PhaseMark, VendorLogo and CampaignRowLabel hold no control of their own. shell.css:83 is always beaten by :108, and twistClassName has one caller and no CSS. It holds as written for UnstartedRow, InnerCampaignRow, CycleRow and CandidateRow, and for a RunRow that is not archived. Three things in the after-shape are wrong or missing. (1) An ARCHIVED RunRow loses behaviour on a phone. HoverCard.tsx:120 opens the card on a touch release only when ownPress(cardFrame, target) is true, and today that is true because the archived button is :disabled ('a disabled control taps through to the frame'). With a span, the nearest control is the TreeRow div, which is not :disabled, so a tap no longer opens the archived campaign's card. (2) shell.css:82 must stay a one-class rule. Merged into `.sidebar-tree-family > .sidebar-tree-item`, its padding beats .candidate-label (:194, 2px) and the candidate rows grow. (3) user-select:none must not sit on .sidebar-tree-item, because the three header rows are spans whose text is selectable today.
- **root_fix:** ForestRows.tsx: the five rows draw <span className="sidebar-tree-item">, and Family derives `selected` from `current` and adds one class for a row with a press, which carries user-select:none. Tree.tsx::TreeRow drops twistClassName and takes `disabled`, written as aria-disabled on the frame. RunRow passes it when archived, and press.ts::ownPress accepts `:disabled, [aria-disabled=true]`, so an archived row's tap still opens its card. shell.css: the one-class .sidebar-tree-item absorbs :106 (flex:1, min-width:0) and loses background, border, width, text-align and font-family; :83 goes; :108 keeps only its colour. Re-test on a touch emulator: tapping an archived row opens its card, tapping a live row navigates without a card. With the keyboard: arrows, Enter, Space, and arrows after a mouse press. Also the twist, the pin and the campaign menu inside a row.
- **deleted:** 54
- **added:** 25
- **visible:** Nothing on screen once the three corrections are in. A screen reader hears one selected tree item instead of a tree item holding a current or pressed button.
- **files:** ["components/shell/sidebar/ForestRows.tsx", "components/ui/Tree.tsx", "components/ui/press.ts", "app/styles/domains/shell.css"]

## R3. The sample order at one step of a round is taken apart and put back together to get either the round's whole selection or its first p samples.
- **verdict:** CONFIRMED
- **why:** The position is `i + 1` of the sample in the same `r.selection` (sample-trajectory.ts:19), so `selection[p-1]` is always the sample. The `?? sampleId` and `Math.max(0, …)` guards in round-timeline.ts:15-18 never act, even on a duplicated id, because the last index wins and still points at it. `seedFromOrder` therefore returns exactly `selection` or `selection.slice(0, p)`. The only readers are TrajectorySeriesView.tsx:70 and :106-107. `sameSampleSet` compares and `toggleInSet` copies, so passing the served array itself is safe; the round chip already does that with `measured` (SampleSetControl.tsx:95). 'planned' is translated to 'all' at SampleSetControl.tsx:128 and nowhere else.
- **root_fix:** Delete lib/derivations/round-timeline.ts and its index line. In SeriesView, once per tile: `const samples = load === "planned" ? r.selection : r.selection.slice(0, p)`, used by the press and by the card. StepOrderCard takes the round, `p` and `samples`, and draws `selection.slice(0, p - 1)`, `selection[p - 1]` and `selection.slice(p)`.

Define `LoadMode` on the samples side (TrajectorySeriesView.tsx) and let SampleSetControl import it; the other way round makes an import cycle. Carry over the one-line reason 'measured' is the default (planned samples read 0 on a bar).

Re-test: the overlap picker's detail grid in both modes, press and hover card, first and last position, and the Series view in Samples.
- **deleted:** 60
- **added:** 26
- **visible:** nothing
- **files:** ["webapp/lib/derivations/round-timeline.ts", "webapp/lib/derivations/index.ts", "webapp/components/dashboard/samples/TrajectorySeriesView.tsx", "webapp/components/dashboard/samples/SampleTrajectory.tsx", "webapp/components/candidates/SampleSetControl.tsx"]

## R6. The slots of the run's x-axis are laid out up to three times in parallel, once for the axis, once for the timeline and once for the spend lane, because an axis slot does not say its arm.
- **verdict:** CONFIRMED
- **why:** CandidatesPane.tsx:207-224 and :273-276 splice the same `views` and `ahead` three times with the same rounds; `barRound(v)` is `v.reading?.arm.round ?? null`. `plotAxis` returns the slots it was given (plot-axis.ts). SpendPane.tsx:32 returns one array under two names. The one real difference is that an ahead slot names its arm for the timeline (a bench step with no round finds its bar by arm, time-ray.ts:97) but holds `arm: null` for the cost lane. Without a guard, `unknown` at series.ts:229 would turn those places into 'unknown' marks. The lane's own text there is never shown: Plot says 'ahead' first (Plot.tsx:464-466, 553). The non-moment axes need no edit with an optional field.
- **root_fix:** `AxisSlot` gains `arm?: string | null`. `placeSteps(steps, axis, …)`, `useTimeLane(axis)`, `costLane(dash, axis, keys)` and `costSeries(dash, axis, perCandidate)` read `axis.slots`. `LaneBar`, `CostSlot`, the `laneBars` memo and the cost splice go; `costAxis` returns the axis alone.

In costSeries a slot holds a bill only when `!slot.ahead && slot.arm != null`; use that for both `own` and `unknown`. Since the field may be absent, the `=== null` tests in costLane and costSeries become `== null`.

The test does not only lose an argument: series.test.ts:22 must put `arm` on AXIS's slots, or its `unknown: [true, …]` fails.

Re-test: spend docked and split out, per round and per candidate, at a past moment with slots ahead (no unknown marks there), an outer run with inner runs as bars, and a bench step on the timeline.
- **deleted:** 54
- **added:** 30
- **visible:** nothing
- **files:** ["webapp/lib/derivations/plot-axis.ts", "webapp/lib/derivations/time-ray.ts", "webapp/components/candidates/CandidatesPane.tsx", "webapp/components/candidates/TimeLane.tsx", "webapp/components/candidates/CostLane.tsx", "webapp/components/candidates/series.ts", "webapp/components/dashboard/scoring/SpendPane.tsx", "webapp/components/candidates/__tests__/series.test.ts"]

## R5. A served timeline step is copied field by field into a second step type, only to count how many steps were merged.
- **verdict:** CONFIRMED
- **why:** time-ray.ts:3-55: the only thing computed is the merge of neighbouring steps of one inner run. In a merge, `key` and `gapBeforeS` stay the first step's (`...prev`). Offset, ts, activity, round, arm, candidate and host become the last one's. So a pair (first, last) plus the count carries everything drawn today. Steps of the viewed cycle never merge (`cycle !== root`, :33), so the playhead, the 'now' test (TimeLane.tsx:35) and the `at` jump are untouched. Readers are time-ray.ts and TimeLane.tsx only, and no test covers it. The gain is modest: a small type stays, and the readers become a little longer (`….facts.offset`).
- **root_fix:** `raySteps` answers `{ first: HierarchyStep; last: HierarchyStep; cluster: number }[]`; the 19-line type and both field lists go. The stop's key and the 'now' test read `first.address`, the silence reads `first.facts.gap_before_s`, and everything else reads `last.parent` and `last.facts.*`. Keep on the type the two facts the generated docs do not say: the key is never a window index, and below the viewed cycle an offset is no moment to fold to. Do it in one edit with the axis-slot root, which rewrites the same `placeSteps`.

Re-test: a run with inner runs (merged count, 'after … silent', pressing an inner step opens its run), 'Earlier', and the playhead at a past moment.
- **deleted:** 64
- **added:** 40
- **visible:** nothing
- **files:** ["webapp/lib/derivations/time-ray.ts", "webapp/components/candidates/TimeLane.tsx"]
