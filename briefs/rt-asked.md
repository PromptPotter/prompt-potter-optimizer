# rt-asked: a limit covers everything, and the final test waits for a yes

Base: `b4a6341d40` on `origin/base/roots51` (the money rules, the keys, the served presses and one budget a start stand in it). Read `briefs/common.md`, `briefs/roots_common.md`, `domain/campaign_config.py::bench_trigger`, `domain/bench.py`, `application/bench/line.py` (`_read_bench`, `bench_selection`, `selection_set_aside`), `application/origin.py::origin_gate`, `application/runner/entry.py`, `application/initialization/mint.py` (`CyclePlan.budget`, `CyclePlan.under`, which already cuts the held-out rows), `application/head_to_head_price.py` (`StartCost.passes`, which prices the held-out passes apart, `costs_text`), `application/bench/line.py::refuse_verify`, `application/commands/measuring.py`, `webapp/components/searchpoint/BenchGradeAction.tsx`, `docs/concepts/scoring-and-memory.md`.

**The operator's rule (2026-12-28), for a comparison and a single run alike.** A limit covers every call of a campaign, the final test on the held-out rows included. That test's money is set aside from the start and never spent on its own: at the end the user decides, by its price, whether to run the test, to raise the limit, or to skip it. "One behaviour to learn."

**What stands.** The switch is there: `bench_trigger: manual | at_end | every_adoption`. `at_end` is the default, sends the start prompt's pass at launch and the winner's at the end, and sets their price aside. `manual` sends none and sets nothing aside. The press is there too: `held-out`, drawn as "Grade held-out". A comparison's meter leaves the held-out passes out of its cap.

**After.**
1. `manual` is the shipped default (`assets/datasets/defaults.yaml`), and it sets the test's price aside as `at_end` does: rows cut to `HELD_OUT_SHARE` of the budget, both passes counted. Neither pass is sent before the press, so the price comes from what the run itself measured a cell at once its origin closed. `at_end` and `every_adoption` stay for who asks for them; L4's inner runs name theirs and do not move.
2. A comparison's cap counts every kind of call, on whoever's key. What its roots are held equal on stays the search's money: say in the report how the two readings now part, and that no root gets less search than another because a rival's test cost more.
3. **At the end the offer is seen, never searched for:** where the run says it ended, one line in plain words with the price, and three ways on: run the test · raise the limit · skip. Raising is the press that exists, skipping is a choice that is filed, so the offer does not come back at each visit, and the set-aside is let go. For a comparison one press grades every root. The terminal, `/potter-run`, a chat host and `readout.log` say the same line with the command to type.
4. A result without a test says so wherever a figure is read as final: "not tested on unseen rows", never a blank and never the search's figure in its place.
5. The start says before the press what is set aside and that nothing of it is sent unasked.

**A warning is said from a measured price, never from the most a call may cost:** where nothing of a kind was billed yet, the price is unknown and said so once.

**Look out for:** a run stopped by its limit still has the set-aside, so the test can be run without raising anything; a limit lowered below what is set aside; a paused run; a rewind or fork, whose copy brings its own; a run cut at one row by a tiny budget; a free account's allowance; a run whose price nothing knows (say so, offer it all the same); `halt_at_fitness`; a page left open while the terminal answers the offer.

**What must fall:** each sentence that says no cap counts a comparison's final passes; a second reading of the trigger where one of `BenchScore` does; whatever told the two defaults apart for a comparison.

**Visible, so with pictures:** the end of a single run and of a comparison, the offer, the state after each of the three answers, the start's sentence; desk and phone, light and dark. The rest of the page looks the same. It lands on `release/next` only after the operator has seen them.

**Numbers.** `scripts/complexity_ledger.py` at base and tip, package and page together no larger than the base, or the report says what the growth buys. No optimizer's request, decision or key moves: the search with its share set aside must open the same rounds as under `at_end` at the same cap, and the report shows it on the offline legs.

**Rules.** No line in `CHANGELOG.md`. A size count that rises is stated in the commit's body as the check prints it. You write no judge: name what must change as a patch file beside the report. No migration. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report:** at most 60 lines, the decision first.
