# Input from the stream session (2026-12-27, 21:20): its picker design on c1b3cc6ec1. Evidence and one proposal, not a decision.
Why it fails today: a round draws questions its line never read, so two rounds share none. What the start and every winner share is the
start's 20 (`origin_panel_cells`, on at 20 by The operator's word of today). So a round's chip picks the round's draw plus those 20, and chips add up.
Rule: compared = the start and the winner of every round whose draw the pick touches. The set = the picked questions all of them answered
(`LineCells` over `line_walks`, which exists). An arm that answered the whole set gets its rate on it; the others are blank. Under a pick the
fitness and composite bars are not drawn, so the chart reads on that set alone.
Server's answer, one shape replacing `newest_origin_panel`: compared: { positions: [ids of the set], said: Said }. Each arm's rate stays
`line[].overlap`; with no pick, `positions` is the origin panel. The page marks a picked id outside `positions` as left out.
Deleted (about 165 lines): served_dashboard.py `_subset_readings`, `newest_origin_panel`, subset plumbing in `line_arm`; mask/tree_lens.py
`subset_rate`, `FITNESS`; `MaskReading.n_scored`; dashboard_rows.py `SampleRounds`, `SampleCoverage`, `_sample_rounds`; OverlapTriggers.tsx;
candidate-views.ts `overlapReads`, `overlapRung`; address.ts `overlapHidden`; CandidatesToolbar's three-step press; SampleSetControl's
"overlap" chip; css `.in-every-round`. Added: about 75.
Open: (1) with nothing picked the second bar cannot go: losers and racing arms never answer the 20. (2) Two visible losses need The operator's yes:
hiding the overlap bars, and the "triggered" list with its reason. (3) The lineage tree takes the same `samples` and re-decides elections on
them (`lensed`), which across several rounds says little.
The operator's ruling (12-27, their words): select round 1, 2 and 3 and all of them show; "find the biggest common subset, and show the data for
that"; a visual sign that "this sample 55 is not in the subset, even though it is in the selected larger set".
The operator's wish on a reason: a candidate says why it won or lost. On a check by hand: its price before the press, its result beside the first score.
