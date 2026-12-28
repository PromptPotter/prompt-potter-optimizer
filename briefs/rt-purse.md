# rt-purse: a run spends out of one purse, taken whole, and nothing divides a ceiling any more

Base: `c66be11e45` on `origin/base/roots40`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/specs/backbone-v2.md` (the three laws), then the design and its model: `git show origin/out/rt-tree-report:report.md`, and the trials on `origin/wip/rt-tree` (the model runs on the engine's own fold, `money_fold.py::MoneyFold`; reuse it, never land it).

**The operator's yes, 28 December:** "every run that joins a campaign brings its own budget, or waits."

**The rule**
- A purse with an amount took it whole from the purse above. A purse without one draws on the nearest amount above it. A send asks that one amount and must fit whole.
- The account's allowance is the root. A campaign's ceiling is an amount. Its first run has none and draws on the campaign's. A run that joins (a fork, a resume beside a live run, a root) brings an amount, fixed, never divided again; brings none, it waits in line and says so. An L4 seat has none: it draws on the run above.
- The final check's money is a purse taken at the start.
- Closing gives back what is left. Raising takes more. A parent without enough refuses BEFORE anything is paid, in one sentence: what is left, what this run needs, bring a raise or wait.
- Lowering a cap below what a live run holds is refused, naming that run. Nothing is taken from a run that has it.
- Two meters stay: a ceiling counts bills paid by the account's own keys too, the allowance only the box's.
- A continued campaign opens at its ceiling less every bill ever filed under it.

**The final check's share.** Since this week a run grades its held-out rows at its end by default, twice as many cells as there are rows. On a small budget that leaves few search rounds. Model it: shares from none to all, small and default budgets, 20 to 100 held-out rows, and read off (a) how many rounds the search gets, (b) how often the final check is paid whole, (c) with a part of the rows, how wide its error is. The proposal is at most a third of the budget, fewer rows where that does not reach; take the share the numbers name, and say it at Start in the words that already say the rows and the price.

**What goes** (counted in the report, about 200 lines): `_share`, `reshare`, `_divided`, `_earlier`, `forked`, `_claimed`, `CampaignShare`, `_reserve`, `campaign_share`, `_reserves`, `reserve_is_own` with its branches, the claim's `part`, `campaign_ceiling_unshared`; the words share, reshare, part, reserve, unshared. **What comes:** open a purse, move a cap, find the nearest amount. The chain ends at least 100 package lines smaller, no type more. Every surface that prints a share prints the purse instead; the page's look stays.

**One property, over random histories, on the engine itself and not on a copy** (starts, joins, forks, continued runs, caps moved while calls are out, late and unknown bills, deaths at any line, own and box keys): at every line, what is billed and what is held never pass the ceiling nor the allowance; every bill is under one campaign; nothing stays held once nothing runs. Hold it against the base too, and say only the count of histories where the two differ.

**Rules.** The money books of accounts are survivors: their file's shape does not move. No optimizer's request, decision or key moves. No line in `CHANGELOG.md`. You write no judge: a line of `tests/journeys/`, `served_leg.py::INVARIANTS` or a `Leg` row that must change is named in the report with its new words. A size count that rises is stated in the commit's body, as the check prints it. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "findings held back, ask me".
**Report:** at most 90 lines, the decision first; what a person notices in the terminal, on the page and in a refused start, word for word.
