# rt-feed: an open page asks again only for what moved

Base: `bd643ceee6` on `origin/base/roots50`. Read `briefs/common.md`, `briefs/roots_common.md`, `promptpotter/application/hierarchy_listing.py` (`store_logs`, `store_version`, `list_hierarchy`), `application/read_params.py` (each `ReadParams.logs`), `application/cycle_reads.py` (the feed), `infrastructure/store/read_model.py` (`FoldedLogs`, `derived`, `derived_rows`), `webapp/lib/live-stream.ts`, `webapp/lib/state/dashboard.tsx`, and `briefs/rt-slow-report.md` § R2 and § An open page. Work on `arc/rt-feed`.

**The root.** The feed that tells an open page what moved knows one subject, the whole store. So a line written in one campaign makes every open page ask for every read of every campaign again, and the campaign list builds each of its rows again.

**Measured (Linux, rt-slow; its probes stand in `origin/wip/rt-slow` under `probes/`: `live_page.py`, `sweep.py`, `mkhome.py`, `homes.py`, `same.py`, `table.py`):**
- a page on a live run asks all 8 of its reads every 2 s: 240 requests a minute; 1 page left on a *finished* campaign still sends 106 a minute and takes 12% of a processor;
- 3 pages take 48% of a processor, 10 pages 99%, and then the campaign list takes 4.5 s; on a self-optimization with 200 inner runs one page takes 73% and its slowest read 11.9 s;
- `/auth/me` never changed and `/sessions/active` almost never, asked as often as the rest;
- one new line costs the list 108 ms, all 20 rows built again;
- with the trial, `probes/trials/R2-feed-names-campaigns.patch`: list 0.27 s at 10 pages, one page on a finished campaign 5%, one page on the self-optimization 22%.

**After.**
1. A read stands on exactly the logs it shows: one campaign's reads on that campaign, the account's on the account, the list's row on its campaign. Go through every `ReadParams.logs` and write beside each, in your report, what it shows and what moves it. A page that is open on one campaign asks nothing when another one moves, and a finished campaign's page is silent.
2. Several pages open on one campaign share one built answer: the server builds it once for the version it stands at, whoever asks, also when they ask at the same moment.
3. What a read shows of another place (money of the account, rows of the archive, a release notice) still moves with it. A stale figure is worse than a slow one: for each such read, write into the other place while the page is open and show that the page moves.
4. How often a page may ask while a run writes ten lines a second: say what decides it today and whether it is right. It is no reason for a longer wait: a page stood behind the log by 0.7 s (median), and must not stand further behind.

**The trial is a sketch, not the answer:** it renames the subject and breaks `tests/…/test_exhibit.py` (`store:exhibit`). An account that follows one shown campaign must still hear exactly that campaign and nothing else of its owner.

**Nothing on the page looks different.** No new kind of cache: `derived` and the kept folds are there. A cache is the last answer; a read that need not be asked is the first.

**Size:** the package and the page together no larger than the base; the wrong shape goes, it is not kept beside the new one. No new test unless a loss would be silent and beyond undoing.

**Report** (`out/rt-feed-report`, at most 70 lines): the table of 1; before and after for each figure above, each measured at least three times on the same machine; what is stale now for longer than before, if anything; what went; lines + and −; what stays open.
