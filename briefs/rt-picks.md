# rt-picks: picked rounds add up, and the start's own questions are asked of every winner (R40)

Base: `d2137b2f11` on `origin/base/roots3`: a round is one object there, a candidate is served once. Read `briefs/common.md`, `briefs/roots_common.md`, `briefs/DESIGN-round.md` (its slice P, and section 6 item 2), `briefs/picker-input.md`, `webapp/CLAUDE.md`, and the `CLAUDE.md` of each folder you touch. Symbols moved since both were written: re-read them at your base.

**The operator's words:** "I want to be able to, for example, select round 1, round 2, and round 3. And then it should show all of them … find the common, the biggest common subset, and show the data for that … visual feedback should be shown that, oh, okay, this sample 55 is not in the subset, even though it is in the selected larger set." And on asking the same questions again: "Yes, turn the same questions test back on, of course." This is the one visible change this chain may make.

**The root.** Today a pick of several rounds refuses each candidate that did not answer ALL picked questions, and rounds draw different questions, so two rounds show nothing. Three places hold a piece of the answer: the server's subset readings, the lineage tree's own rate, the page's coverage marks. One served answer replaces them: which candidates are compared, the questions they ALL answered, and each one's rate on exactly those.

**Links, one commit each**
1. **The one answer, on the server.** Compared = the start and the winner of every round the pick touches. Its set = the picked questions all of them answered. Every candidate that answered the whole set gets its rate on it; another has none, and says so. Where nothing is shared, the answer says that, never a zero. With nothing picked, every page, export and terminal line reads as it does today. The ways it replaces go in this commit.
2. **The page shows it.** The chips of rounds add up; a question that is picked but not shared is marked as left out, on the chart and in the list; under a pick no bar stands on another set of questions. Use the marks, colours and controls that exist: no new control, no new colour, no explaining text beyond one short sentence where nothing is shared. Pictures on your `out/` branch, light and dark, phone and desk: nothing picked (equal to the base, to the pixel), one round, three rounds, three rounds that share nothing.
3. **The start's questions are asked of every winner by default:** `origin_panel_cells: 20` in `assets/datasets/defaults.yaml`. Today a start smaller than that is refused; a panel is at most the start's own questions, so the size is the smaller of the two and the refusal goes. Say what the docs say now. Bought answers rise by at most 20 a winner, and no decision reads them (`runner/measure.py::measure_overlap`): show that no election, race, cut or stop moves in any leg. The behaviour keys may move; the operator's desk rebuilds them, leave those files.

**Shared files.** Another arc unifies the sums of money at the same time: in `served_dashboard.py`, `dashboard_rows.py` and `dashboard_fold.py` every symbol about spend, cost and bills is its own. Touch none of them.

**Not yours:** hiding the second bar with nothing picked, the ∩ press, why a candidate won, the check's result, the bills.

**Stop** when links 1 and 2 together do not end smaller in hand-written lines and in ways of answering the same question. **Report** the lines, the ways gone, the pictures, what a user notices.
