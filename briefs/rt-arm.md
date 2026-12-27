# rt-arm: a standing round is one object, its arms whole in it (R13, R40)

Base: `9cc85cda4b` on `origin/base/roots2` (`promptpotter/assets/behaviour_keys.json` is not yet rebuilt there, so a first `offline-run` writes it: do not commit that file, the lander does). Read `briefs/common.md`, `briefs/roots_common.md`, `briefs/DESIGN-round.md` (the root), then `briefs/CRITIC-round.md`, which corrects it: **where the two differ, the critic holds**, its section 8 for the order and section 9 as your checklist. `briefs/sketch-standing.py` is the design's sketch, to be mended as the critic's section 7 point 11 says. The held-out grade (slice G) and the saved folds on disk are already done at your base.

**Links, one commit each**
1. **S1, the arm.** One `StandingArm` with its three writers replaces `_Announced`, `_Stated` and today's `StandingArm`, inside the map that exists. `Narration` keeps words and holds and is handed the arm. Below zero in hand-written lines, or stop here and report.
2. **S2, the round.** The other maps go into one `StandingRound` with ONE entry rule; the readers change once. Checks, launches and the audit stay where they are.
3. **C, the candidate whole.** Checks and launches beside the rounds, by individual; one served `Candidate` with every type and reader it replaces, in the browser too (`DocumentAt` and `CandidatePick` are at your base). Read the design's section 6 before it: whatever a user would see differently is NOT in this commit but listed in the report, but for one thing the critic names: after a rewind the dashboard keeps a round's held-out reading as the tree does.

**The proof is the legs AND the replay** of the critic's checklist, since the legs hold no rewind that displaced anything: old tree against new, whole ledgers and made-up entries at every close, once plain, once rewound, for each ledger the leg store holds. Equal, or each difference named and explained. Then his timings (section 6): nothing over 5% slower, the pickled size not larger.

S1 and S2 move no wire, no landing key and no behaviour key. If one moves, find out why before you go on.
