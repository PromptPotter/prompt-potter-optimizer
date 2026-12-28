# rt-goal: a person says the goal at the start, or leaves it, and the run serves it

Base: `c66be11e45` on `origin/base/roots40`. Read `briefs/common.md`, `briefs/roots_common.md`, `webapp/CLAUDE.md`, `docs/specs/webapp-v2.md`, `docs/concepts/` on scoring, `application/datasets/origin_resolve.py` (`_grading_block`, `raised_commands`), `application/datasets/draft_build.py` (`row_proposals`), `domain/campaign_config.py` (`halt_at_fitness`), `application/run_stop.py`, the `elects_on` knobs.

**The operator, 28 December:** "show the user directly at start what the goal is, i.e. they should type whether their threshold is 100 % or lower performance (if they don't modify it, it's just like now, 100), but also whether there is a speed target. However I want the UI of the empty chat to stay as uncomplicated as it is now: have these ready so that it is non-eyecatching, but so that recurring users would notice it and directly know how to handle it."

**What exists:** `halt_at_fitness` stops a run once its prompt's own fitness reaches a value at its lower bound. A wish about grading is proposed as a formula in the parts `fitness`, `objective` and so on, and the evaluator's words can weigh length, time and cost. `elects_on` names the part a round's pick is ranked on; it ships as `fitness`, so a wish about speed is measured and shown and moves no pick.

**What to build**
1. **On the empty chat,** one quiet line at the message box, in the small print the page already has: the goal as it stands, for example "Goal: 100 % right, any speed". Pressing a part of it turns that part into a field: a share right, an answer time in seconds. Untouched, everything is as today, and nothing is asked. What is typed is held on the draft with the first message (`edit-draft-campaign`), never a second store in the page. Where a draft stands, the same line shows its goal; the setup below keeps its fields, and both show the same value.
2. **The share right** is `halt_at_fitness`. Say what it means in the hover: when the run stops, and that it is read at the lower bound, so a few more rows are asked near it. At 100 the behaviour is today's, to the byte.
3. **An answer time** becomes part of what the run is judged by. Find the plainest rule that keeps the goal true and refute your own first one: a full score up to the target and less beyond it, in the formula language that exists; no new kind of number, no second mechanism. It lands in the part the pick is ranked on, and where a wish names length, speed or cost in the chat, the check-in proposes the same: the formula AND ranking by it, in one proposal, said in one sentence ("the winner is picked by this score"). The run's report says whether the target is met, on which rows.
4. Terminal, `/potter-run` and a chat host reach the same two values through the settings they already have; check that each says the goal once at the start.

**Look out for:** a backend that reports no answer time (then the field says so and takes nothing); an answer served from the archive carries the time it was measured with; time of an answer depends on the host and the hour, so say how it is read and how much it moves; a formula typed by hand stands over a goal and the line then shows the formula, not a wrong goal; an L4 start.

**Size.** A feature: at most 90 package and 90 page lines, less what it replaces, stated in the commit's body as the check prints it. No optimizer's request, decision or key moves where the goal is untouched: show it with the offline runs. Pictures: the empty chat before, after untouched, with each field open, with both set, a draft, a run; desk and phone, light and dark.

**Rules.** No line in `CHANGELOG.md`. You write no judge. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report:** at most 70 lines, the pictures first.
