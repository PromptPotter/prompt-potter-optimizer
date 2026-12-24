# jw1: six findings of the webapp's journeys

Base `8e6cc094a`, tip `arc/jw1`. One finding one commit; each script was red on the base and green after.

1. **The view follows a fork that takes the viewed line** (`workspace.tsx`). Red 3 of 6: the listing 20 ms late, two moves with the listing late, a left run chosen on purpose. Green 6 of 6.
2. **The freed tree draws no refused criterion's marks** (`lineage.tsx`, `CandidatesPane`, `FreedForest`, `Forest`). Red "expected 1 to be +0". Green.
3. **A cleared "Halt at fitness" holds over the dataset's own.** Red: a cleared halt resolved to 0.4, the dataset's. Green: 0.4, then none, then 0.7; 1.5, -1 and "x" stay refused. The blank now states `unbounded`, the word the budget caps already use.
4. **An answer's start says how each root it asked stands** (`HeadToHeadVerdict.tsx`, `useLaunch.ts`). Red 2 of 3: "Started a, b" at the first root's start, and no word while a held-out pass graded. Green 3 of 3. The half that is left is row A.
5. **A pin's sample list is asked as the server keys it** (`address.ts::sampleSet`). Red 3 of 3: `3,3,7` asked for `3,7`. Green 3 of 3.
6. **The comment on a reopened budget is deleted** (`commands.ts`). Nothing to run.

## For the lander
- Finding 3 moves the landing key, `c5ead3cdf817cd84` to `05708bf80ac2a884`, and `SERVED_CONTRACT`. The type only widens (dataset definition, draft, and the commands edit-draft-campaign, mint-campaign, resolve-origin, start-checkin): old files still load. Remake the generated files at the merge.
- Defs touched in Python, all finding 3: `spend.py::LIFTABLE`, `campaign_config.py::_Level` and the halt field, `draft_edit.py::_partial`, the halt's blank in `draft_build.py`. No file of `cl1` or `hp1`, no closed file.
- Package +5 lines net (28 in, 23 out); they buy the stated "none". No default moved, no text sent to a model moved, no test added or changed, no holdout edited.
- `wk1` may meet the same `HeadToHeadVerdict.tsx`.

## Rows to file
- **A.** An answer mounted afresh offers a start already asked until its root mints, and a held-out pass until it is graded. Closes when the evidence read serves what is asked and not yet answered; a start that mints its own campaign is named only by its command id today.
- **B.** The evidence read's version names no job's ending (`hierarchy_listing.py::account_version`, not edited), so a root refused before its mint reaches `refused_roots` on screen only when another log moves. Closes with A.
- **C.** `Forest` takes a `clip`/`keep` that every caller passes as null. Closes by deleting the parameter.

## Proof
`gate.py --changed` green at each commit. At the tip, `gate.py --py --web --against 8e6cc094a`: exit 0, 32 checks green, 22 unchanged since green, 711 s; of the 112 offline legs, 105 read UNMOVED against the base in trace and derived files; the other 7 (5 `capo` gated or interrupted, 2 `potter` joined) hold no trace to compare and their derived files read UNMOVED.
