# rt-serve: a page is told what moved, and nothing whole is built again for it (R24, R40)

Base: `bd680183f3` on `origin/base/roots8`. Read `briefs/common.md`, `briefs/roots_common.md`, `briefs/rt-cpu-report.md` (its server table, "Next three causes", "Rows to file"), `promptpotter/application/CLAUDE.md`, `application/{read_params,cycle_reads}.py`, `application/evidence/read.py`, `application/evidence/head_to_head.py`, and in `webapp/` the hooks that read the feed and `evidence`.

**The operator:** "performance! we need that really better, the problem is the code."

**What is measured.** One open Dashboard beside one live run costs the server 15 s of processor time a minute, the Chat 8 s, no page 0.08 s. A third of the Dashboard's share is the `evidence` answer, built whole every 2 s (119 ms a build: each subject's basis read again, then the comparison's grader resolved again, then every spend log listed). About a tenth is `feed_versions`, counted for every subject by every read though a read folds a few.

**First, no commit:** measure again on this base (the sums of money were rebuilt since). For each answer the open Dashboard and the open Chat ask for during a live run: how often, its cost, what in it moved since the last one, and who draws it.

**Then the root.** The server's work for an open page follows what moved, not how much stands. Decide by your table which shape gives that with the least code, for instance:
- the page asks `evidence` again only when a fact it folds moved (a round closed, a grade landed), because the read names what it folds and the feed tells versions of exactly those;
- a cycle's evidence basis is read off the state the dashboard's answer already holds, so there is one reading of a run and not two;
- a read is stamped with the versions the feed counted last; nothing counts all subjects for one.
Never a cache beside the cause, never a longer interval, and no answer a page shows may arrive later than today. At most three links, each ending smaller in hand-written lines.

**Files another chain owns:** `domain/cycle_state.py`, `domain/cycle_line.py`, `infrastructure/store/` (a run's state, being folded once), and `application/{jobs,commands,initialization}/` (the start). `read_params.py` is touched by the start's chain in a few lines: keep your edits there small and say which.

**Nothing on a page changes:** same values, same moments. Run the browser legs.

**Proof.** Server processor seconds over 25 s with the Dashboard open, then with the Chat, base and tip in turn on your one machine, five times each, medians and spread.

**Report also:** what a page still costs when nothing moved at all, and why.
