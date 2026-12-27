# rt-suite: every other check costs what it guards (root R30)

Base: `813f927c58` on `origin/land/roots`. Read `briefs/common.md`, `briefs/roots_common.md`, `tests/CLAUDE.md`, `docs/operations/gate-readings.md` § The gate and the suite. `rt-legs` runs beside you and owns `scripts/offline_run.py`, `scripts/offline_world.py`, `scripts/leg_store.py`, `scripts/gatehouse/offline_legs.py`, `tests/journeys/` and the `windows (legs)` job: keep out of them. In `scripts/gatehouse/graph.py` touch only the lines of your own checks.

**Why now.** The operator: "pytest hygiene pass, performance! ... we must harvest what's possible". Several branches are checked at the same time, so each second counts many times. Measured on CI run 52117126941 (4 cores, Linux): pytest 104 s at 0.82 cores, mypy 75, eslint 64, optimizer-plugin 35 (56 on Windows), surface-ledger 16, engine-host 19, everything else under 10 each. On the operator's Windows desk pytest takes 273 s and more.

**The end state.** The same losses guarded for at most half the seconds, with fewer lines in `tests/`. No new tool, no parallel test runner (`xdist` is ruled out by the operator), no test split over jobs to hide the cost.

**Links, one commit each**
1. **The census, as a table in the report, before any edit:** `pytest --durations=0` with processor and waiting time per fact and per fixture; what each of the 40 dearest guards in one clause, and whether a type, a module check, a gate check or a leg holds it already (`tests/CLAUDE.md` § When a test exists).
2. **What the charter does not admit goes**, with its fixtures and worlds. Then what stays is made cheap at its cause: a world built per fact that could be built per file; a child process that pays the engine's whole import to prove one line; a sleep or a poll where an event would do; files opened and flushed to disk where memory proves the same.
3. **eslint and mypy**: read why each takes a minute on CI (cold cache, the type-aware rules, one project loaded several times) and fix that cause. A rule that never fired since `v0.9.0` and guards nothing named goes.
4. **optimizer-plugin, surface-ledger, engine-host**: the same question for each.

If a cause lies in `promptpotter/` itself (a slow import, a write flushed too often), do NOT edit it here: name it in the report as `file:line`, the seconds, and what would mend it. Another chain owns that.

**Proof.** Full gate green at the tip. For every deleted fact: the loss and what holds it now. For three of them, break the product on purpose in a scratch copy and show what turns red. Seconds of each named check before and after on the same box, cold and warm.
