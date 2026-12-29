# rt-folder: a cycle's files follow its log, whoever writes the line

Base: `009d0d01b1` on `origin/base/roots54`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/specs/code-debt-cleanup.md` § R44, `docs/operations/persistence-and-state.md`, `infrastructure/store/campaign_store.py` (`append` and the projections it picks), `application/session.py` (the registry the run's own come from), `application/bench/export.py`, `application/views/readout.py`, `application/jobs/launcher/opening.py`, `application/jobs/reaper.py`. Work on `arc/rt-folder`.

**The root (R44).** The folder is the page for whoever has no browser: `readout.log`, `optimized.txt`, `export.json`, `dashboard.json`, `index.json` say what the log says. The run writes them through a registry that wants a `Session`; every writer outside a run (a crash found by the sweep, a cancel of a paused run, a skipped final test, a rename) picks two of them by hand. So a folder says `BEST PROMPT SO FAR` on a run that ended, and its `readout.log` has no end.

**After.** One list says which files follow a cycle's log, and one act appends a line and lets each of them follow, whoever writes. A file needs what it needs from the log and the cycle's folder alone; where one takes a `Session` today, find what it reads there and take that. If a file truly cannot be written without a live run, say which and why, and let its text say so rather than claim a run goes on.

**Look out for:** a run and an outside writer appending at the same time (one lock stands: name it); an ended cycle whose files a person edited; a sweep that ends a hundred cycles at once, whose cost must not grow with what they hold; an inner run's files under a self-optimization; a cycle whose log does not read.

**Re-test, walked on the base and on the tip:** cancel a paused run; kill a run and let the next start sweep it; skip a final test; press the held-out test after the end; rename a campaign. For each: the last lines of `readout.log`, the head of `optimized.txt`, the state in `dashboard.json` and `export.json`, side by side.

**What must fall:** the hand-picked projections in `CampaignStore.append` and at every other site; R44's row in the ledger.

**One judge's gap beside it.** Since the last landing a run's shipped default is `bench_trigger: manual`, and no offline leg runs it: `scripts/offline_run.py` pins `at_end` for all. You did not write that change, so you may write its judge: turn ONE existing leg to the default, let it end, send the held-out press, and hold what the ending said (offer and price) against what the press billed. No leg is added; say which leg you turned and what it no longer shows.

**Size.** Package lines, functions and types no larger than the base.
**Rules.** The page looks the same. No optimizer's request, decision or key moves. No line in `CHANGELOG.md`. No migration. Two other chains run: `rt-account` (`application/account.py`, `store/{account,stores,root}.py`, `api/deps.py`, `routers/auth.py`) and `rt-door` (`webapp/`): do not edit those files. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (`out/rt-folder-report`, at most 45 lines): the five walks; what each file needs; what went; lines + and −; what stays open.
