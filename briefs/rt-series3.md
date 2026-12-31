# rt-series3: the last seven commits go into the series

Base: `origin/base/roots86`. The laid series is `origin/arc/rt-series-2` (70c571e08, 44 commits on `25fa3438bc`); its end tree is `0420dd9f0a`'s. After `0420dd9f0a` seven commits landed on `origin/base/roots86`. Work on `arc/rt-series3`, begun at **25fa3438bc**. A rewrite of history only: `git diff origin/base/roots86 HEAD` prints nothing at the end. Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md`, and `briefs/rt-series.md` § How: its rules for clashes, generated files, green commits and messages hold here word for word. The report of the first lay is `git show origin/out/rt-series-report:report.md`.

**What it is for.** The operator reads this series before it goes to `main`: "a clean series of commits, no transitionary states, no fixes of fixes", easy to follow, each message true of its diff.

Numbers are positions in `arc/rt-series-2`.

| Late commit | Goes into |
|---|---|
| cc31f9157a, what a run may cost | 32, a setup says its bounds and what a run should cost |
| 5e24739158, the page | split by subject: the goal's line into 23, the setup's fields into 32, the final test's three answers into 16, the author's icon into 29. A part that touches lines none of them holds yet goes to the first commit that does |
| f8988914e9 and 6ddb3370a1, the hosts | with member 47 of the first lay (the default host, now inside 37) as ONE commit right after 37: a model is named, OpenRouter's cheapest host answers it. 37 keeps the calls out alone and loses "CoreWeave by default". No middle state names a default host |
| 74688f7997 and 89441e5f17, docs and roadmap | one docs commit, second from the end. A sentence that belongs to a commit's own change goes there where it applies cleanly |
| fc8f1830c0, the offline checks | the last commit |

So about 47 commits. If a split costs a wrong middle state or bridge code, leave the part whole at the later place and say so.

Two pairs the first lay left apart, 14 with 32 and 12 with 41: try neither again. "23 → 42: the goal's code reads the second formula in a few places": leave it.

Messages: only those of the commits you change, and any whose claim your change makes untrue. `BREAKING CHANGE` of the hosts commit: an own `model_catalogue.yaml` that names `default_route` does not load until that line goes.

**Report** (`out/rt-series3-report`, at most 80 lines): the final list as in the first report (number, sha, title, members, lines + and −); where you left the table and why; the empty end diff, word for word; the last gate's tail; what still reads as a fix of a fix.
