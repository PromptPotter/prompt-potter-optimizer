# r24d-bdn report: the browser derives nothing (chain r24d)

BASE `838b8db73` (origin/release/next). origin/main last commit: Sat Dec 12 01:54:04 2026 +0100.
`arc/r24d` = `eb462f61a`, a green prefix of links **1, 3, 4, 5, 6**. Links **2, 7 and 8 stopped on the brief's own stop-ifs**, with nothing built, and each needs an operator decision.

## Census
- (a) `partial_panel`, `start-preview` and `start_preview` were free at base.
- (b) A viewed cycle's ledger can hold no line: `campaign_store.py::mint_cycle` makes the cycle dir (:481) before its first append (:484), and `CycleState.at_offset` is −1 on an empty ledger.
- (c) Chromium `chromium-1243` and playwright 1.63.0 are present, so the shots were taken.
- (d) Every `narration.py::Lifetime` member ends on a ledger-line counter (`Narration.lives`), not a clock, so link 2's stop-if 1 is not met.
- (e) **Link 2's stop-if 2 is met.** `maintenance/steps.py::_mend_ledgers` (:105-148, the drop at :127-130) rewrites a ledger at a landing and drops lines under the same cycle id. A ledger can therefore be remade shorter and regrown past a client's `since`, and a resume would need the ledger's identity on the wire.
- (f) EP 08: `presentation/cli/launch.py` holds no JSON `--set` refusal. `git grep JSON` there finds only `to_jsonable_python`, `--json` and `model_dump`. The row's cite is wrong.
- (g) Where `named_candidate` answers `None`, `cut_span` lays the start with candidate None (`LaidSpan.at_cut(start, cut, None, RESOLVED_RUN)`).
- (i) The steer refusal is raised only inside `launching.py::fork_laid` (:130-131, `NotFoundError("Not found", code="not_found")`), which is reached only by dispatching a fork payload.
- (h) Use lines outside `lib/ids.ts`, import lines dropped: `pathOfAddress` 16, `cycleAddressOf` 3, `ownerOfAddress` 4. Total 23, as the brief says.

## Checklist
- Link 2's resume walk: **NOT RUN**, because link 2 stopped (census e).
- Link 7's press proof: **NOT RUN**, because link 7 stopped (stop-if 5). A null press cannot meet `fork_laid`'s steer refusal without dispatching a payload it built.
- Link 8's four cases: **NOT RUN**, because link 8 stopped (stop-if 2). `pricePlan` passes `dataset={draft.slug}` (`IngestConversation.tsx:350`), so the price reads `offered_dataset(stores, slug)`, the stored dataset. Start mints from the draft's own definition and origin (`launching.py:562-611`, `_checkin_served`). Stop-if 1 is not met: `priced_head_to_head` prices one head.
- Shots: **run for link 3 only**, `shots/ability-390x844.png` and `shots/ability-1280x800.png` on leg `potter/capped`. Shots for links 1, 4, 5 and 6 are owed (§ Lander's checks 1).
- `gate.py --against 838b8db73`: **run.** All 84 legs `UNMOVED; derived UNMOVED`. `partial_panel` is a computed field dropped by `filed_dump`, and the lens, sample and mint words are served only on reads.
- `--digests`: **run**, and identical at both ends: estimator e0fa60466fbdbb3b, capo 0a6ea75d84178122, capo-pobb 44d724e3ee2a5d44, gepa d3748ff6df94af4d, levi 17e3ff89e80866a3, potter 10e1bcb7f16170d4.
- L: `88d7a519e9b05eae` at every link. SERVED_CONTRACT: `b979041b414e63df` → db6ca9a811f533ad (link 1) → f1c274181105d385 (link 4) → fe1455f34c9611a1 (link 5). Links 3 and 6 do not move it.

## Per link (`promptpotter/` +/−, webapp +/−; tests 0, `test_lines` 17558 → 17558, `test_facts` 230 → 230)
1. `8800798fa`: py +6/−1, web +30/−19 (mostly generated). `ArmReading.partial_panel` is served and `series.ts::partialPanel` goes. 13 served readings matched the old rule. Re-test `partialPanel` 2 → 0.
3. `15dea867c`: py 0, web +65/−6. `DataTable` `wide` columns fold under the row below 640 px, and ABILITY_COLUMNS marks θ, caveat and ruler as wide.
4. `0f1dcd99f`: py +2/−4, web +11/−27. The tree prints the served `verdict` tag. **Deviation:** `CandidateFacts.fate` lost its one reader, so it was deleted with its build in `_candidate`, which moves SERVED_CONTRACT at link 4. Over 90 leg homes, 1420 candidates: titles move only for 105 origins (from "the round's only arm…" to "origin"). Re-test 2 → 0.
5. `06a21b305`: py +33/−15, web +43/−30. `RANK_MOVE_INFO` and `rank_moves` are added, `LensShift.moves` is a `list[Said]`, `SampleRounds.said` is served, and `measuring_rounds` goes. Re-test 3 → 0.
6. `eb462f61a`: py +13/−3, web +27/−18. `CYCLE_MINT_INFO` (word and glyph) replaces `_MINT_WORDS` and `KIND_GLYPH`, and the lane reads `state.status`. **The link notes were not built:** a gene source's label is not in reach at `hierarchy_subtree.py::_descent` (:277-292). Re-test 4 → 0.

Chain total: `promptpotter/` +52/−21, webapp +174/−98, tests 0. The growth is the served words themselves: two `Worded` tables and one sentence builder.
Gate (full, tip): 31 checks, 30 green. **doc-claims is red**, by design. It flags `candidates/series.ts::partialPanel` and `lineage-tree.ts::KIND_GLYPH` in `code-debt-cleanup.md`, which the lander strikes. LEAN: no fact added, wipes none.

## Appendix: ledger lines for the lander (R24)
- Strike `candidates/series.ts::partialPanel` from "A derivation the browser runs…".
- Delete **A phone cuts a long cell and holds a fold inside a scrolling row** (shot at 390×844).
- Delete **The tree's crown sentences are client-worded**.
- Delete **The lens movement line and rank marks are client-worded**.
- Delete **A lane title prints `undefined` on a missing state figure; the mint's glyph is client-side**.
- "Candidates and node-surface keep words for served sets" stays **whole**, because the link-6 notes were not built.
- Left open by stop-ifs: `SteerForkPanel.tsx::editOf` (link 7), `HeadToHeadArms.tsx::pricePlan`/`startOptions` (link 8), and `StampedEnvelope.sequence` unread (link 2). `p_unread_fields` stays 2, so the roadmap's R24 re-test still reads 2.
- Not moved: the `lib/ids.ts` row (link 8's move; 23 use lines, census h).
- EP 08: the JSON `--set` refusal cite names nothing in `cli/launch.py`.

## Appendix: CHANGELOG lines (only link 3's landed)
- `### Fixed` On a phone, a table's long cells fold under their row instead of being cut.

## Appendix: BASELINE rows moved (`package_lines`, 106849 → 106880)
- Link 1: +5, the served property.
- Link 4: −2, `fate` deleted.
- Link 5: +18, `RANK_MOVE_INFO`, `rank_moves` and `_sample_rounds`, which serve what the browser worded.
- Link 6: +10, `CYCLE_MINT_INFO`, which serves the glyph.
- All other rows are unmoved: p_served 10, p_unread_fields 2, p_reads 272, piece_edges 398.

## Appendix: holdouts (unbuilt, the lander's)
1. A tail resumed after any `sequence` serves exactly the lines past it, none twice (link 2).
2. A fork preview's `press` carries every key the ask moved and no unmoved one (link 7; h24d).
3. A draft's start preview serves the `start-checkin` body its Start posts, priced on its own keys (link 8; h24d).

## Appendix: symptoms
- `maintenance/steps.py:127-130`: a landing drops ledger lines under a kept cycle id, so a ledger offset is not a stable cursor. The suspected root is that a ledger carries no identity (epoch). Blocks link 2.
- `launching.py:130-131`: the steer refusal lives only in the act, so no read can preview it. The suspected root is that the steer verdict belongs in a read-side lay shared with `fork_preview`. Blocks link 7.
- `IngestConversation.tsx:350`: the price is keyed to the stored dataset, not the draft that Start mints. The suspected root is that the draft is not a price input. Blocks link 8.
- `hierarchy_subtree.py:277-292`: `_descent` resolves sources to addresses only, and labels are minted later in `_candidate`. Blocks the link-6 notes.
- `EvidenceDetail.tsx` at 1280×800: in a column-width pane the θ cell is still ellipsized ("θ is plain fitne"), and the full text is on hover only. The wide-fold breakpoint reads the viewport, not the pane.
- `FitnessRankSummary.tsx`: the `rank-*` classes it sets have no CSS anywhere.
- Links 1 and 3: none met.
