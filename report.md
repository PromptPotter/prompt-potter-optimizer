# r24e — the browser derives nothing (2): report

Base `2c4a9865b` (`scn/r24d-bdn`), REL `598a66a626`; `origin/main` last commit Sat Dec 12 01:54:04 2026 +0100.
Arc: `arc/r24e` tip `ff6393fe3` (five links). **`wip/r24e` (tip `772f0fb92`) is stale**: it holds an early link 2
that was rebuilt; ignore it.

## Census and checklist
- (a) `start-preview|start_preview|donor_note` free. (b) the only non-append ledger rewrites are landing steps
  (`data_root.py::drop_unloadable_rows`, called only from `landing.py::apply_landing`, which stamps) and
  `campaign_store.py::try_delete_stub_cycle` (a fork id is never minted twice); 2 `write_text(landed_stamp`. (c) a
  ledger can hold no line. (d) Chromium present. (e) `NotFoundError` and `RefusalError` print the same `Error: Not
  found` and JSON, exit 1. (f) EP 08 cite: `domain/layer_fold.py::wire_value`. (g) judgment, see Symptoms. (h) the
  terminal cannot start a draft with arms: no terminal change.
- Link 1's three walks: **run** (a) 55 offsets, none twice, no snapshot; (b) 11 foreign-landing tails, one snapshot
  each; (c) a ledger shortened under a kept id with its stamp rewritten: the old cursor got one snapshot (seq 216).
- Link 4's press proof: **run**, 0 wrong over 4+90+22 candidates per ask (served-presses, controlled, crossed).
- Link 5's cases: **run** (leg's four; an uploaded draft answers press + `unpriced`).
- Shots: **run** for links 2 and 5; others owed (Appendix).
- `--against <REL>`: every leg UNMOVED; `potter/served-presses` reads `no base` (the holdout's leg).
- `--digests`: base = tip (estimator e0fa6046…, potter 283d96c5…, all six).
- L `88d7a519e9b05eae` at every link. SERVED_CONTRACT fa211a67 → fca6c22d → 4919cc16 → ff2ce57c → 9f13ef1d → 46668d4c.
- Fact 1 (fork press): red → green at link 4. Fact 2 (start press priced): red → green at link 5.

## Per link (`promptpotter/` +/-; test code; test_lines/test_facts)
1. `d55f86202` events cursor: +84/-45; 0; 17669/233.
2. `bca5110c8` wide cells and inked marks: +11/-10; 0; unchanged.
3. `0090465c4` served descent notes: +38/-13; 0; unchanged.
4. `ecb69721f` fork press: +128/-41; -122 (SteerForkPanel.test.tsx); 17669→17547 / 233→232.
5. `ff6393fe3` start press: +182/-35; -113 (HeadToHeadArms.test.tsx); 17547→17434 / 232→231.

`promptpotter/` net +439/-140: growth is each fix's own substance (cursor, press cut, start preview), named per
commit. The webapp shrank (+166/-458, the two deleted tests included). No fact added. Gate `--changed` and the tip gate: green except
`doc-claims` on the lander's two R24 strikes (below). Wipes: none.

Decided in-run: the cut compares against served rows at the fork's address; an unknown price never withholds a
press; no `READ_VERBS` row for the start preview (no terminal verb reads it, as with `DRAFT`); the default
head-to-head id is cut to the `ArmName` grammar (a slug's `/` made every arm's preview refuse).

## Ledger lines for the lander
- Roadmap § Forks: delete the R24 `StampedEnvelope.sequence` fork (closed by link 1).
- Strike `searchpoint/SteerForkPanel.tsx::editOf` (link 4) and `ingest/HeadToHeadArms.tsx::pricePlan` and
  `startOptions` (link 5); "Command bodies" is empty: delete the sub-list.
- Numbers and words, add: "`lib/format.ts`'s unit formatters: split to r24f (WAITS-ON r24e, r16b)"; keep "The
  `lib/ids.ts` parsers: split to r24g (the route takes the served address)" (link 1 deleted
  `useCycleEvents.ts`'s parse); "`node-surface/L1Variants.tsx`'s quote join: r10c".
- "Candidates and node-surface keep words…": cut to `SnippetLibrary.tsx`'s `FACET_LABEL` (link 3 serves the notes);
  re-test `git grep -cE "FACET_LABEL" -- webapp/components` is 0.
- EP 08: "a JSON `--set` refusal's wording (`domain/layer_fold.py::wire_value`)".
- The two r24d symptoms (viewport breakpoint, `rank-*` without CSS): closed by link 2.

## CHANGELOG lines
- `### Changed` The live event stream resumes: `events:subscribe?since=<sequence>&landing=<landing>` sends only
  what came after, and the app reopens a dropped stream from the last frame it read. A snapshot's `sequence` is now
  the last line it holds (one less than before).
- `### Changed` Steer & fork: Confirm sends exactly what the server says changed; a `--steer` equal to the
  candidate's own value is no longer recorded as an edit.
- `### Fixed` Starting a head-to-head from a draft is priced on the arms it will run, one arm and an uploaded
  dataset included, and the form says when a look-ahead is not sent or a price is unknown.
- `### Fixed` A table's long cells are shown whole in a narrow pane on any screen.

## BASELINE rows moved
package_lines 106990 → 107289; p_served 10 → 9; p_unread_fields 2 → 1; p_command 13 → 14 (link 5: the price
names both heads' payloads beside `cell_unpriced`); test_lines 17669 → 17434; test_facts 233 → 231.

## Holdouts (link 1, for h24e)
"A tail resumed on a cursor of its landing serves exactly the lines past it, none twice, no snapshot; a cursor of
another landing is answered a snapshot." A ledger shortened by a real step under a kept id is held by no leg: walk
(c) above is its only run (h24f).

## Shots
In `shots/`: link 2 `ability-*`, `samples-1280x800`, `leader-roster-390x844`; link 5 `start-*` (0, 1, 2 arms at
1280×800 and 390×844; Start enabled after the preview). **Shots owed:** link 1 (chat hidden/shown, server
restarted); link 2's grid-line and the inked marks; link 3's donor note; link 4's Steer & fork; link 5 with a
look-ahead (the setup form has no look-ahead field; the unsent row is proven on the leg); r24d's owed shots.

## Symptoms
- Link 1: none met.
- Link 2: `domain/arm_reading.py` `ArmReading.end`: an arm whose walk a cap ended has no `end`, so its description
  is false for it (root: the cap's end is not served). `count`'s "— a partial panel, not a verdict." is said of a
  locked-in arm. `LeaderPane`'s fitness column (6.5rem) clips the estimate.
- Link 3: `hierarchy_subtree.py` adds `_Read.held` (shared with r02b; none of its symbols touched).
- Link 4: census (g) judgment: 3 of 10 served rows per arm (`input_bytes`, `max_tokens`, `response_format`) are
  absent from the candidate's laid document; served `unset` with the value the node runs. Judged equal (stop-if 6 not
  met). Confirm waits on the re-asked preview: a blur-then-click lands on a disabled Confirm. The refused-steer
  (press null) path was not exercised.
- Link 5: stop-ifs 4 and 5 judged, not met (`answers.py::head_to_head_command` asserts no terminal line starts a
  draft's arms; `draft_bank` is never None for a draft its Start's read passed). Stop-if 2's authored-origin path was
  not exercised. `offered_dataset` in `head_to_head_price.py` 2 → 0, not 1 (import and call both left). An empty
  budget prices every arm `unmeasured` (its treatment has no round).
- `scripts/build_specs.py:50`: the lander's hunk (r10b's file).
- `doc-claims` red on `code-debt-cleanup.md`'s `editOf` and `pricePlan` cites: the lander's strikes above.
