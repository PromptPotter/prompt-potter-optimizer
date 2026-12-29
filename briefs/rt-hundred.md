# rt-hundred: a campaign of a hundred runs

Base: `a269b767da` on `origin/base/roots58`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/developer/offline-run.md`, `promptpotter/infrastructure/store/CLAUDE.md`, `promptpotter/application/CLAUDE.md`. Work on `arc/rt-hundred`. Beside you: `rt-wish` (owns `campaign_config.py`, `pipeline_resolve.py`, `origin_resolve.py`, `draft_*.py`, `round_ending.py`, `election.py`, `optimizer_contract.py`), `rt-hand` (owns `cycle_state.py`, `launching.py`, `head_to_head.py`, `session.py`, `application/evidence/`), `rt-block` (`earned_blocks.py`, `pool.py`, `mint.py`, `variation/`): edit none of theirs; where the root sits in one, build your side and say in the report what it needs there.

**Why.** An L4 campaign holds a hundred runs and is the page the operator watches. Measured on the last speed pass, one machine: the campaign list 29 s the first time with an empty disk cache and 10 s with a full one, 2.6 s after each write; the campaign's own tree 9.1 s the first time and 4.6 s after each write; the first page opened after a start 35 s. What was read then, not proven: a cycle's config is laid five times a move, about 100 disk reads a cycle; a row stands on its whole campaign, so one line written re-asks all 100.

**Measure first**, on your base, one machine, five times each, median and spread: those six waits, on a campaign of 100 finished runs and one live one, and on an L4 campaign of 24 inner runs. For the write case, count per one line written: files opened, configs laid, folds read, rows made again. Find what each repeated piece asks that the first did not already know.

**Then build what is proven**, largest wait first, at most three roots. The shape to reach: a line written to one run makes that run's row again and what sums over the rows, and nothing else; a config is laid once for a cycle, by the one place that owns it. A longer-lived cache with its own rule for when it is stale, a time limit, a background refresh and a row that may lag behind its log are not answers.

**After.** Each root: the same measurement on base and tip. A root whose gain you cannot show is taken out again and named.

**Nothing served differs**: every list, tree and dashboard answer equal byte for byte before and after each kind of write (a round closes, a fork, a rename, an archive, a limit changed, a run ends, a late bill), which you show by asking both trees the same calls.

**Size.** `package_lines` no larger than the base. **Rules.** One commit a root. No line in `CHANGELOG.md`. No new test, no timing check. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (at most 50 lines): the six waits before and after; the counts per written line before and after; each root in at most six lines; what is left and what it would take; lines + and −. The measuring scripts beside it (`probes/`).
