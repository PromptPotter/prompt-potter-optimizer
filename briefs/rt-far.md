# rt-far: the page over a long line, on a phone, and after hours

Base: `45362b2d87` on `origin/base/roots55`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/developer/offline-run.md`, `webapp/CLAUDE.md`, `webapp/lib/CLAUDE.md`, `promptpotter/presentation/CLAUDE.md`. Work on `arc/rt-far`.

**Why.** The speed rounds so far measured on one machine, where a request costs its own work alone. The operator opens the page over the internet and on a phone, where each request also costs a trip of 0.2 to 0.3 s and the processor is four times slower. A page that asks one read, waits, and then asks the next pays that trip each time. Nobody has measured it.

**Measure first**, on your base, one machine, five times each, median and spread. Built page, served by the app itself; Chromium with its own network and processor throttling: (a) none, (b) 200 ms a trip and 10 Mbit, (c) the same and a processor 4× slower at phone size. Homes: 20 campaigns with one live run, and one L4 campaign.
1. Opening the page cold and with a warm browser cache, until its first text and until it is still. Draw which request waits for which: the longest chain in trips, and what each link waits for.
2. Changing campaign, pane and candidate; opening the chat, a new campaign, the account.
3. The bytes: what the first view loads and does not use, by module.
4. Five minutes open on a live run: memory, long tasks, requests a minute, how far it lags, at the start and at the end.
5. A campaign of 100 cycles, and the server's first answer with a cold disk cache.

**Then build what is proven**, root by root, largest wait first. The shapes to look for: a read that waits for another whose answer it does not need; a read whose address the page's own address already names; code of one pane loaded by every view; a list drawn whole where a part is seen. Ask first why a wait exists at all; a cache, a preload list kept by hand, a second bundled read beside the single ones and a new library are not answers.

**After.** Each root: the same measurement on base and tip on this machine. A root whose gain you cannot show is taken out again and named in the report.

**Nothing looks or behaves differently** once the page is still: pictures of the dashboard, candidates, chat, account and sign-in, base beside tip, desk and phone, light and dark, compared by pixels. What stands while it loads may come sooner, never in another shape; no new spinner or placeholder.

**Size.** `package_lines` and `browser_lines` no larger than the base together.

**Rules.** No line in `CHANGELOG.md`. No new test, no timing check. Stop building after the third root, or when what is left is under a trip; name the rest. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (`out/rt-far-report`, at most 60 lines): the table of waits before and after for (a), (b), (c); the chain of requests before and after; each root in at most six lines; what is left; lines + and −; the pixel table. Put the measuring scripts beside it (`probes/`).
