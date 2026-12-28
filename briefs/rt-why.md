# rt-why: a candidate says why it won or lost, and a check by hand says its price before and its result after (R40)

Base: `a963be2725` on `origin/base/roots6`: a round is one object, a candidate is served once, picks add up (`promptpotter/assets/behaviour_keys.json` is not yet rebuilt there: the desk does it, leave that file). Read `briefs/common.md`, `briefs/roots_common.md`, `briefs/DESIGN-round.md` (its slice W: section 4's row W, section 6 items 3 to 7, section 7 with the notes under it, section 10's rows 1.1, 1.2, 1.5, 1.7, 1.8), `webapp/CLAUDE.md`, and the `CLAUDE.md` of each folder you touch. Symbols moved since it was written: re-read them at your base.

**The operator, after a live show of the app:** a candidate should say why it won or lost; before a check by hand one wants its price, and afterwards its result beside the first score. Two winners stood on the page as winners and nobody saw it.

**The root.** Why an election ended as it did is a fact of the election, yet the page, the terminal and the export each word a part of it, one per round and none per candidate. A check's result stands in a block of its own at the foot, away from the score it checks. So: one served reason per candidate, one served offer of a check, and the blocks that worded them go.

**Links, one commit each**
1. **The election states each candidate's reason, on the server**, as one sentence: "Won round 3", with both readings and on how many questions; or who won instead and by what; or where and why it was cut; or that nothing decided it. Every door shows this one sentence: page, terminal, export, MCP. The words of `decided_text` stay, since a prompt prints them; no model request may move.
2. **The page shows it where the eye is:** at the candidate, beside its score. A picked candidate keeps its winner mark. The "winner" row, the line on rounds without a winner and what else said the same go.
3. **A check by hand:** under Verify, before the press, how many questions at most and what they may cost, or why it is refused; afterwards its result is a row right under the first score, and the block at the foot goes. A fork shows a check its parent paid for with its result; a past moment shows the checks it had then. The price is read off what this candidate's own answers were billed; where none was billed it says that it does not know, never zero.
4. **"Lift vs origin: not measured"** names the switch that is off (the origin's questions), not the held-out grade's.

**Shared files.** Another arc unifies the sums of money: in `served_dashboard.py`, `dashboard_rows.py` and `dashboard_fold.py` every sum of spend and bills is its own. Read a bill through what serves it today; add no sum of your own.

**These are visible changes the operator has to say yes to.** So links 2, 3 and 4 can each be left out alone, and each has pictures on your `out/` branch: before and after, light and dark, phone and desk; a won round, a lost one, a cut candidate, a check offered, refused, running, done. Use the marks, colours and places that exist. No new control, no tooltip that explains at length. Each sentence as short as it can be and true in every case where it shows: list all of them in the report, with the case that shows each.

**Stop** when the browser's side does not end smaller, or when the whole ends more than 10 hand-written lines above the base; then report what stands in the way.
