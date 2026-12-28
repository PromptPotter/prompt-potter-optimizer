# rt-state: a run's state is one fold, and a written line is folded once (R13)

Base: `bd680183f3` on `origin/base/roots8`. Read `briefs/common.md`, `briefs/roots_common.md`, `briefs/rt-cpu-report.md` (where a run's processor time goes), `docs/specs/backbone-v2.md`, the R13 heading of `docs/specs/code-debt-cleanup.md`, `promptpotter/domain/cycle_line.py`, `domain/cycle_state.py`, `infrastructure/store/{campaign_store,read_model,io}.py` and `store/CLAUDE.md`.

**What is measured.** Folding the log is 21 to 24 % of a run's processor time, the largest share of a flat profile, and `CampaignStore.spend` re-adds a line's whole spend about 7 times an inner run (5 % of a potter run, 8 % of L4).

**What is written down.** R13 has two rows: a cycle's one state is read through 34 named lines and seven scopes, a third of which only pick a field of `CycleState`; and the entry rule stands twice, in `StandingRound.entered` and in `EarnedRounds`, which folds the closes and entries again. What a fork inherits is answered twice: by the state it starts from and by reading its parent's file again.

**First read and measure, no commit.** One table, base only: for each named line, its scope, its readers, how many lines of a ledger it validates and folds in one 5-round potter run and in one L4 outer with 4 inner runs, and how often the same ledger line is folded by a second fold in the same process. Then say in two sentences what the one shape is.

**Then the root, in at most three links, each smaller than it began:**
1. a line that only picks a field of the state goes; its readers read the state;
2. the earned rounds read the standing rounds, `EarnedRounds` and its helpers go (time a campaign's start over a ledger of a few thousand lines before and after: a start may not get slower);
3. a line's spend is what its fold already holds, summed as lines land and never again from the first.
Reorder or merge them where your table says so. If your table shows that one of them saves neither lines nor processor time, say so and leave it out: a named line that composes over a scope is a fine shape, and the count of them is no goal.

**Files another chain owns:** `application/{jobs,commands,initialization}/`, `domain/{job,money_admit}.py`, `store/command_log.py` (the start of a run). Read them; an edit there is a renamed import and nothing else. A second chain works on what an open page asks (`application/evidence/`, `application/{read_params,cycle_reads}.py`).

**Proof.** No decision, request or served value of any leg moves: the offline run's behaviour keys stand. Speed: base and tip in turn on your one machine, five times each, medians and spread, for a potter run and for the L4 outer.
