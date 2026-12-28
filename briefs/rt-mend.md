# rt-mend: what the last walk found

**READ THIS FIRST, 28 December, 15:45: part 1 is delivered and accepted** (`origin/arc/rt-mend`, `1e81ea5e85`; report on `origin/out/rt-mend-report`). It is being folded into the list. **Only part 2 is left.** A runner before you was cut by the usage limit: three finished commits stand on `origin/wip/rt-mend` (a pause stops a run as a pause; what a cycle runs with is its own; an act and its refusal say what stands). Go on from its tip. Deliver `arc/rt-mend-2` on top of `1e81ea5e85` and add part 2 to the report on `out/rt-mend-report`. If less than half of the findings are left when you have read this, still finish them all; a finding that needs more than it gives is left out and said so.

Base: `0ba4626c41` on `origin/base/roots35`. Read `briefs/common.md`, `briefs/roots_common.md`, `CHANGELOG.md` § Unreleased, `webapp/CLAUDE.md`, `tests/CLAUDE.md`, and the findings with their pictures: `git show origin/out/rt-walk2-report:report.md`. The numbers below are that report's.

The base is a list of 37 commits that waits to go to `main`. **Part 1 repairs what that list itself brought; it lands inside the list, so it comes first and alone. Part 2 is older faults and lands after it.** Find the root of each: several findings that share one cause are one repair. Where a finding turns out not to be a fault, say so and leave it.

## Part 1, on `arc/rt-mend`: one commit per finding, titled `fixup! <subject of the commit of the list it belongs to>`

1. **After `delete-answers`, a campaign that stood on those answers offers steps that all fail** (finding 1). Do not mend the sentences one by one: the state should not exist. The act refuses while a campaign stands on the answers, naming the campaigns to delete first, in its preview and at the press alike. Then what was built for a campaign without its answers (its reads, its special cases, its words) goes too. If you find a use that needs a campaign kept without its answers, stop and report it before building.
2. **"Exception ignored while calling weakref callback" at the end of most verbs** (finding 4, `infrastructure/store/read_model.py:276-280`). No swallowed error: at the end of the process nothing is left to call back.
3. **A cap typed beside Resume is not sent** (finding 3). The press sends what stands in the box beside it, as the Fork panel and `resume --max-usd` do, by the way the page already has for that.
4. **The phrasings picker offers campaigns that Start then refuses, and un-picking leaves another setup than never having picked** (finding 11). It offers what a start takes; nothing picked is one state.
5. **A refused edit names no reason** (finding 12). The server's own reason stands under the box, as the terminal prints it.

Push `arc/rt-mend` and a first report as soon as part 1 is proven: the list waits for it.

## Part 2, on `arc/rt-mend-2`, on top of part 1: ordinary commits, grouped by root

Findings 2 (a pause while the origin is measured ends as an origin gate and blames the prompt), 6 and 7 (a fork's head and its warnings read the campaign's settings, not its own), 8, 9 with 10 (a run that waits in line says so and can be cancelled where one looks at it, with the button and words the account page has), 13, 14 (an act that would do nothing is not offered), 15 (the price line's "at most": the bound that holds, one call included), 16, 17, 18, 20, 21, 22, 23, 24. Findings 19 and 25 are drawing faults: repair them only if a style rule goes or moves; no new look. Leave finding 5 and say what you would need to judge it.

**The app keeps the look it has.** Every visible change comes with a picture before and after, desk and phone.

**It must end no larger than it began** over both parts, in lines and in forms; part 1 smaller. No optimizer's request, decision or key moves. If a key or the landing key has to move, say which and why.

**Not yours:** `rt-made` holds the generated files, `scripts/build_*.py` and `scripts/gatehouse/graph.py`; `rt-keep` holds `pyproject.toml`'s extras, `scripts/gatehouse/doc_claims.py`, `promptpotter/main.py`'s and `presentation/mcp/server.py`'s loading. Rebuild generated files as today's scripts do.

**Rules.** Edit no file with a script to get round a hook that refused you. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report:** at most 90 lines: per finding the root, what went, the proof.
