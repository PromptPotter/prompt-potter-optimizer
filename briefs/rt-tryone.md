# rt-tryone: a trial. A campaign is one run

Base: `0ba4626c41` on `origin/base/roots35`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0, `docs/decisions.md` § 0003, `docs/operations/persistence-and-state.md`, `docs/specs/backbone-v2.md`.

**This is a trial: nothing of it lands.** It answers two questions, and its report is the product. Work on `wip/rt-tryone` as you like.

**The idea, first half: one rewind, not two.** Today `resume --from N` goes on in the same log, while `resume --rewind N`, an optimizer's own rebase and a changed grading make a second cycle that reads its parent's log up to the cut. A second cycle brings its own rules for "which logs do I read", for who holds the line, for whose rounds count. After: a run has one log. What was a rewind goes on in it; the lifted rounds stay in it as a side branch that the tree still draws. "Steer & fork" makes a new campaign that begins with a copy of the log up to the cut and names its parent. A comparison stays one campaign of several roots.

**The idea, second half: money is not divided ahead.** Today a ceiling is divided among the live runs under it, again at every start, stop and change. After: a send is written as "sent, at most X" and goes out if every ceiling above it still has room, checked and written in one locked step. Shares, reserves and nested books go. Unknown bills stay unknown and count at their bound.

**The trial.**
1. In a scratch copy, let an optimizer's rebase go on in its own log. Run the offline legs that rewind, rebase, fork, diverge and are interrupted. Count the readers that then must ask "before or after the cut?", and how the tree draws the side branch.
2. Write the check that does not exist today: a lifted round counted twice, or not at all, in "what did this run cost". Show that it is red when you break it on purpose.
3. For the money: a small model beside the code (not in it) of the new rule, against today's rule, over the random orders of presses, sends, answers and deaths the tests already make. Does any order spend past a ceiling by more than today? Can two runs under one ceiling both stop halfway where today the first is sure of its share? How often? Can the held-out pass at the end find the pot empty?
4. L4: inner runs rebase often; what one log means for them, for their seat's budget and for the outer run's reading.

**The answer wanted,** at most 100 lines: for each half, does it hold, yes or no, and why; what would go and what would come, counted from your trial (functions, types, lines, files); what a user would notice; what gets worse; a plan of landings, each good without the next.

**The first half dies** if more than five readers need the special question, or if any decision of the offline run moves. **The second half dies** if it can spend past a ceiling where today it cannot, or if starving needs a new rule larger than what goes.

**Rules.** The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me", and that holds for money above all. Edit no file with a script to get round a hook that refused you.
