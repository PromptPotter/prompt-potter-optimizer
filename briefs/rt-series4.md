# rt-series4: the last lay of the series

Base: `origin/base/roots90`. The laid series is `a03ad4f617` (47 commits on `25fa3438bc`, `origin/out/rt-series3-report:report.md` lists them). After it stand the late commits below. Work on `arc/rt-series4`, begun at **25fa3438bc**. A rewrite of history only: `git diff origin/base/roots90 HEAD` prints nothing at the end. Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md`, and `briefs/rt-series.md` § How: its rules for clashes, generated files, green commits and messages hold word for word. Take the earlier reports' "where I left the table" as read: 14 with 32, and 12 with 41, were tried and do not go.

**What it is for.** The operator reads this series before it goes to `main`. His words: "a clean series of commits, no transitionary states, no fixes of fixes"; "my main concern is that there are still open items which would fold into one of these commits, or that one unit change is in more than 2 commits". So: one change stands in ONE commit, whole, and its message is true of the end tree. About 40 commits. Easier to follow beats fewer.

**1. Merges** (positions in the 47). Each a unit told twice; where a merge costs a wrong middle state or bridge code, leave it and say why.

| Goes together | Because |
|---|---|
| 6 + 12 + 42 | what money a run may use: 12 rewrites 31 % of 6, 42 changes the same rule a third time |
| 27 + 30 | prompt blocks: 9 of 30's 10 files are 27's |
| 16 + the budget half of 14 | one limit, and the final test inside it |
| 8 + the bounds half of 14 | one row a setting, and what it takes |
| 23 + 43 | the goal decides, the second formula goes: 32 shared files |
| 44 into 45 | the questions a writer reads, and the writer that reads them |
| 21 + 41 | Duplicate, and the one value a copy, a fork and a rewind begin with |
| 13 + 18 | faster reads off kept logs; 18's lazy loading may stand alone |
| 2, split | its five fixes go to 6, 9 and 16, where they are rewritten |
| 34 | loses the targets pass it rebuilds and 45 deletes, and both sentences of it; the export moves one version, once |

**2. The late commits**, each split by subject into the commit that began the change:

| Late change | Goes to |
|---|---|
| accounts, keys and grants on one shape (71ecacf10e, its account half) | 17; `campaign.hands_on` to 25, whose message then says so |
| one word names each set of questions (71ecacf10e, its words) | where the sentence began, else 34 |
| the leftovers (9504d2f684, 64436c36f3) | each to the commit it finishes: 3, 5, 7, 8, 11, 19, 21, 23, 25, 27, 34, 35, 38, 44, 45 |
| two campaigns compared in one place (dfb6d4780c) | its own commit, after 35; the command's name `final-test` to 16 |
| a member's reads are records, a setting is one row (1cc6af2540) | 8 |
| price always counts (1cc6af2540) | 23, with the judge's rule |
| an outer campaign moves settings its seats can show (1cc6af2540) | 24 |
| an inner run lists its own files (a03bba2969) | 9; its doc pointers to the docs commit, its comments to the commit of their file |
| a new prompt is not charged for uncached answers (a0dd047fe4) | 23, whole |
| the seven ends (184847d8d6) | `origin/arc/nx-fix` holds them one a commit: 58369ea9 to 16, 1faedb2b to 35, 0bf3322e and 0cfeacb9 to 38, 6e7a9827, 0b33dd69 and ff92981a to 45. `START_USD` in `scripts/offline_run.py` goes with the first; `rounds_end`'s one sentence with the last |
| a run's score is one Result (e5bc7dee4e) | its own commit, after 34; its setup mark (`SetupFields`, `Term`) to 32 |
| a fork a layer asks for carries no settings (755b80eeb5) | 11, its two sentences about the Result to the Result's commit |

**3. Messages.** Every message is read against the END of its commit and of the series: no sentence says what a later commit undoes. Known untrue today: 2 (one call past a cap), 6 (takes its whole budget at its start), 25 (`campaign.babysit` stays), 29 (export at version 13), 30 (no model writes … by settings that were there), 34 (the targets pass). Title at most 72 characters, plain words; body at most 8 lines, one line a fact; `BREAKING CHANGE` names what a person edits. Each commit that raises a count of `complexity_ledger.py` has its `Size:` line, measured at that commit. End lines: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>` and `Claude-Session: https://claude.ai/code/session_018y7yTNvArZr61MJJAmJUmr`, on every commit.

**4. Proof.** Each commit at its final sha: `gate.py --only landing-key,ts-types,ruff-check,ruff-format,layering,mypy,tsc` and `pytest tests/rules`; its behaviour keys written by its own offline run; whole `gate.py` at the tip. Afterwards measure, and print in the report, the share of added lines that later commits of the series rewrite (it is 14 % now), and the five largest pairs.

**Report** (`out/rt-series4-report`, at most 90 lines): the final list (number, sha, title, members, lines + and −); where you left the tables and why; the empty end diff; the gate's tail; what still reads as one unit in two commits.
