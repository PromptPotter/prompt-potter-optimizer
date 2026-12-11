# Webapp v2: one view model, four readings

Direction of travel, decided by the operator on 2026-12-04. It came from five read-only critiques of the webapp
(charts, tables, compare, shell, state) on the release/next working tree. Roadmap A4, the arrangeable workspace, is
the first thing this closes. Once it has shipped, this file is deleted.

## The root

The webapp has no model of a view. A view is one of twelve families (`FAMILY_IDS` in `lib/address.ts`), and a family
is a label and a hand-built pane. So each family grew its own frame, state store, renderer, detail and read-state
branches, and showing N subjects at once grew into a second app (Compare). The same root shows up as:
- **The x-axis comes from the canvas.** The bars' x-axis is read back from a chart.js canvas a frame late, so the
  tree and the steps draw nothing until it arrives.
- **Every kind of display has several renderers:**
  - five for marks on a shared axis (chart.js, three SVG coordinate systems, CSS tile grids);
  - four for measured cells;
  - three trees;
  - four legends;
  - five view-level close buttons;
  - at least twelve DETAIL mechanisms.
- **Compare's writers are scattered**: eight call sites over five actions.
- **State is not keyed by its subject.**
  - "The value chosen on this subject" is hand-rolled nine times, as a global slot or a `useState` plus an owner
    tag.
  - Three state writes happen during render.
  - One card's toggles live in at least six mechanisms.

## The end state

A view is **subjects × reading × arrangement**, held whole in the address.
- **Subjects**: the one pick, plus an ordered roster of pins. A pin is an address and the mask it was pinned under.
  N = 1 is today's dashboard; N > 1 is what Compare does today.
- **Reading**: one of four primitives.
- **Arrangement**: which lanes or columns, in what order. Defaults come from the registries.

One `Pane` draws every view: its title, one toolbar row, the ⋯ menu, close, read state (through `ReadState` alone)
and one detail slot. The detail is the same reading of the picked child subject.

A family row is data: its reading, its default arrangement and its glance. No family owns a component, so every view
has a door in the masthead before it is opened.

**Where a field lives:**
- **The address** holds what is shareable: the subjects, `at`, the views with their arrangements, the view keys and
  the lens (`;lens=`).
  - The arrangement includes the paired or freed tree (`;tree=freed`), the shown metrics (`;metrics=`) and a hidden
    overlap reading (`;overlap=off`).
  - The lens survives a move within its campaign.
- **The keyed view store** holds what this device remembers about a subject: expansion (the Forest's expanded lanes
  among it), paging, scroll and whether the mask panel is open.
  - It is keyed by the address of the subject the field is about. A campaign's own fields sit under its campaign
    address.
  - The prune runs on the campaign prefix.
- **The store's device scope** holds the preferences that belong to no subject, under one storage key
  (`storage-keys.ts`'s `device`).
  - The theme stays a plain storage key, because the pre-paint script reads it.

A new field goes to one of these three, by that rule.

### Plot: lanes on one derived axis (SVG)

- **Axis.** A pure derivation of the served rows: a band scale with slots (candidate, cell, sample) grouped by
  round. Centres are (i + ½)/n and the gutters are CSS constants. Nothing is read back from a canvas.
- **Series registry**, grown from `components/candidates/series.ts`. Each series has a key, its served words, an ink,
  a grain (slot or round), a unit, a mark and a value. The marks are bar, stacked bar, line, point with whisker,
  ribbon, tick, cell and tree link.
- **Arrangement.**
  - Lanes, each a list of series keys, with at most two units in a lane; the second unit gets a labelled right axis.
  - "In one graph or spread over two rows" is a series moving between lanes. The dock control, grown from
    `TreePairing`, docks and splits. Hiding stays the metric toggles' job.
  - On a phone, a second unit takes its own row.
- **The axis is the whole run, and `at` is a position on it.**
  - A mark at or before `at` carries its value at `at`.
  - A mark ahead of `at` is drawn as ahead, with no value: it was not measured yet at that moment.
  - So the playhead sweeps across a fixed axis, and the axis does not shrink to the moment.
  - The folded read names the rows ahead of `at`, without values. The axis is never stitched in the client from a
    head read and a folded read.
- **The cursor is the address's own fields**, with no new field:
  - **`at` is the playhead.** Picking a step moves the viewed moment, so every lane reads it, and viewing the past
    is not a separate act. A rewind stays a command (`resume --from`), which the view never issues.
  - **The candidate slot is the one pick.**
  - **An inner run's step is not a stop on the outer view.** Its offset belongs to another ledger, so pressing it
    opens that run, where it is a step of its own.
  - **Measured on 2026-12-04, on L4 runs:**
    - A folded dashboard read takes about 0.3 s (1.3 s at head).
    - An inner run's lineage read takes about 0.5 s, folded or at head, since it builds only its own campaign.
    - An outer run's lineage read hangs each inner campaign as its outline (`InnerCampaignOutline`), never its
      listing entry: under a moment bench and verify were already null, and the cost was each inner campaign's
      launch admission, `runs_with`, `line_config`, run limits and spend. On a fresh offline L4 home (21 inner
      campaigns, measured 2026-12-05), the outer head read went 0.97 → 0.25 s and the folded one 0.58 → 0.26 s,
      each calling `campaign_entry` once.
- **The cursor gives each Plot:**
  - one playhead;
  - one keyboard map, with one focus stop per lane;
  - one reading line under the lanes, holding each lane's served words at the cursor;
  - one legend, drawn from the registry.
- **A series may be served at more than one grain**, and one press switches it. Cost is the first:
  - On arrival at the dashboard, the bars lane reads per candidate and the cost lane per round, as a stacked band
    across its round's candidates.
  - One press switches the cost lane to per candidate: each arm's own billed spend, as served.
  - An arm's spend is only what its own calls were billed.
    - A call several arms share (L1 generate, critique, a panel's bill) is the round's, and is never split across
      arms, in the client or on the server. The per-candidate lane draws that round remainder as its own mark,
      never hidden.
    - An arm with no billed call reads unknown, not $0.
    - A replayed cell bills $0, which is a measured zero.
- **What becomes a lane:**
  - the fitness bars, the paired tree and the steps;
  - spend, at round or candidate grain;
  - the outer-signal intervals and `IntervalRow`, as the Plot rotated, one lane per subject;
  - evidence's per-cell charts, the sample trajectory, and the account activity chart.
- **`RoundAxis` keeps its own layout:** it stays a tablist that reads and writes the round.
- **chart.js and react-chartjs-2 leave.**
  - Its tooltip and legend are already refused, and every annotation is a hand-written plugin.
  - Kept, it costs those plugins, the theme re-ink bridge, the canvas mock in the tests, and a canvas with no
    keyboard, for good.
  - **Before chart.js is deleted,** measure SVG paint on the densest served cycle: one path per series, with label
    thinning.

### Rows: one core for every list of rows

- **The core:**
  - a flat list of `{key, depth, kind}`, its expansion kept in the keyed view store;
  - a virtual window with measured sizes;
  - a roving keyboard index and row-count ARIA;
  - 44px rows on a coarse pointer, and a pinned first column;
  - served order only: a sort re-asks the read's `order`.
- **Three skins:**
  - **Table**: records × a column registry.
  - **Tree**: the served hierarchy recursed, for the sidebar and Files.
  - **Matrix**: row keys × column keys × a cell.
- **Column registry**, typed like the series registry. The lift, fitness, rank, cells and cost cells are declared
  once, never per surface.
- **Heatmap** becomes the Matrix lens of Samples: candidate × sample, already served by `useCells`, which reads a
  cycle's cells in pages of 1000.
- **No TanStack Table.** Its row models sort, filter and aggregate in the browser. `@tanstack/react-virtual` stays.

### Graph and Document

- **Graph**: the pipeline and the Forest. A node's detail is a Document, not a family.
  - The Forest is laid out by `lineage-tree.ts::layout`, as the paired lane is. One tree is paired or freed by one
    button.
  - It shares the tree-link mark and the round ticks with the Plot.
- **Document**: the chat thread, a node's config, a file, and one searchpoint document. That document replaces
  today's three renderings of a searchpoint (SubjectBox, SearchpointDrillIn under ScoringInspector, ChannelDetail).

### Compare dissolves into Leader

- **One evidence read.** Leader reads evidence for [origin, pick, …pins], the call it already makes for two.
- **Where its parts land:**
  - The roster table sits under Leader.
  - The Evidence card is Leader's detail: pairwise, intervals, power, factor grid, ranking, head-to-head.
  - Pins are ink marks in the bars and the Forest.
- **One writer.** The sidebar tick, the Candidates toggle and the map's add all become "pin".
- **What goes:**
  - the channel stack, with its second pick, second mask, second inspector and second Forest host;
  - the config-edit overlay, which only turns numbers into `?`;
  - the `compare` family.

### State: four mechanisms

1. **The read cache**, unchanged. Its feed semantics are what no query library has.
2. **An address store with selectors**: subjects, `at`, views and keys.
   - `navigate` and its siblings become module functions with a stable identity.
   - `viewed` stays a hook, because it joins the address with the listing and the line's reads.
3. **One keyed view store**, `viewState(subjectAddress)`, persisted per field, with a device scope beside the
   per-subject one.
   - Per subject, it absorbs view memory, every owner-tagged slot, paging and the cells view.
   - The prefs go in its device scope.
   - It never holds a measurement, a mask or a lens.
4. **Local state**, for an uncommitted form draft only.

Around these four:
- **The mask is derived**: the address's lens, else the served mask.
  - A read sends the address's lens, or none, which means the server's own criterion.
  - The served criterion never goes out as a lens. Sent as one, it re-scores the whole deep tree and marks it
    "re-scored" (measured on 2026-12-04: 4.3 s instead of 3.5 s).
  - One lens key, with two editors: the Lens menu and the criterion panel. Closing the panel leaves the lens; the
    served `read_under` line reports it.
  - There is no edit store and no seeding, and nothing is written during render.
  - The criterion's edit is a local draft in `Criterion`, committed to the address after its debounce.
  - `lensOf` becomes the one minter of the lens key: the served mask goes through it, and `lens=` is spelled once.
  - A pin's mask is its address's lens.
- **No model hooks.** Each region subscribes to its own slices, and a shared computation is a pure selector in
  `lib/derivations`.
- **Ingest** becomes one phase union with a transition table.

## Sequence

Central pieces come first. Each served field lands in the step whose client-side mint it deletes.
1. **View model**: subjects × reading × arrangement on the address. One Pane and the family rows as data have
   landed (§ Already standing); the reading and the arrangement on the address are owed.
2. **Plot**: the axis, the series registry, the arrangement and the cursor. The cost lane lands here, and chart.js
   leaves.
   - Served here: the trajectory objective's word on the served round.
   - Served here: the folded read's rows ahead of `at`, without values.
   - Drawn here: each arm's billed spend, by kind, as the round bill is (the operator's word, 2026-12-04).
     - It is recorded and served ahead of this step, with the terminal door as its first reader.
     - The arm goes on each call's record, and the host arm on an L4 inner run's filing. That is a landing-key
       move with one migration step, in which an older row's arm reads unknown.
3. **Rows**: the core with Table, Tree and Matrix. Heatmap becomes Matrix; the sidebar and Files become Tree.
   - Served here: a rank on evidence rows (`lift-columns.tsx::withReadRank` mints one from the row's index today).
     A rank is a score, and the column registry must not ship a minted one.
4. **Compare into Leader**: the pins, the roster key, the roster table and the Evidence card, with the pins inked in
   the bars. The channel stack and Compare's store go; Compare is the one family whose row still frames its pane.
   - Served here: the resolved hierarchy address and the unmasked subject on the evidence subject reading, which
     deletes three client-side key rebuilders.
   - Served here: the evidence verdict prose as `Said` rows.
5. **One searchpoint Document.**

Plot and Rows touch disjoint files, so they run together. Compare waits on steps 1, 2 and 3.

## Must not regress

- **Order and unknowns.**
  - Order is served, never re-sorted.
  - A missing value draws blank, never 0.
  - An unread window stays unread, and `?`, `x` and unmeasured stay distinct.
- **Pairs.**
  - A pair is read only on shared cells.
  - `comparable` and its note reach every row.
  - Every Δ names its floor (I8).
  - A pin keeps its own mask; it never silently follows the viewed one.
- **Input and motion.**
  - One focus stop per lane, with arrows inside it.
  - 44px boxes.
  - Pulse and tweens sit under `prefers-reduced-motion`.
  - No CSS anchor positioning.
- **The `?` rule.** No number stays alive under a changed setup (`lineage-candidates.ts::withdrawnUnder`). When
  config-edit goes, the Steer & fork draft becomes what feeds it.
- **Tests.**
  - The Leader + pins walk runs at phone width first.
  - The net test count falls.
- **The rest.**
  - The feed-driven re-ask stays untouched, and I1–I12 hold.
  - An old deep link goes through the `retired` refusal, never a second reader.

## Already standing

As of 2026-12-04:
- `ui/Lanes`, with its playhead;
- the steps placed on the bars by `time-ray.ts::placeSteps`;
- the Timeline family, deleted;
- the state backbone (§ State's mechanisms 2 and 3, and the derived mask):
  - the lens and the arrangement on the address;
  - the keyed view store and its device scope;
  - the address as a module store whose callers read slices;
- a campaign's lineage holds only its own candidates, on the server and in the client. An inner run is its host
  candidate's child subject, read at its own address;
- an outer's lineage read outlines each inner campaign (`domain/hierarchy.py::InnerCampaignOutline`, with its
  status and cycles), and every reader of an inner run, compare's included, reads it at its own address;
- a filed round's rank, served on each arm (`ServedArm.rank`). A place the re-read parent held is a gap;
- `ui/Pane`, the one frame of every view: the column's title, one toolbar row, one close (an open detail's first),
  a read's state through `ReadState`, and one detail slot, beside the body or in its place under `--bp-md`;
- the family rows as data (`shell/families.tsx`): label, reading, glances and body, with a masthead door for every
  family a column draws;
- marks on a shared axis have one renderer, `ui/Plot` (SVG), on the axis `plot-axis.ts::plotAxis` derives from
  served rows; chart.js is gone;
- every list of rows draws on `ui/Rows` through `ui/DataTable`, `ui/Matrix` or `ui/Tree`, but for Compare's tables.
  The Heatmap is the matrix lens of Samples, and the Samples lens is kept in the view store.

`Lanes` becomes the Plot's frame, and `placeSteps` the tick lane's derivation.

What changes from the working tree:
- There, a step pick folds nothing, and "Rewind here" is a separate press that moves `at`. Under this spec, a pick
  moves `at`.
- There, the steps after `at` are cut from the lane. Under this spec, they are drawn as ahead.
