# rt-spots: the app says how many accounts are still open

Base: `origin/base/roots82`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/operations/access-model.md`. Work on `arc/rt-spots`.

**What it is for.** The public website shows a table of instances with "Spots open". The figure there was typed by hand. It must be the app's own.
**End state.** The one read anybody may make without signing in (`promptpotter/main.py`, `/api/v1/health`, `HealthResponse`) also answers how many accounts the instance takes and how many are open: `accounts: {open, of}`, from `Settings.MAX_ACCOUNTS` and `count_accounts`, null where nobody signs in or where only the host may open an account. The count reads the disk at most once a minute, so a stranger's calls cost nothing. A browser on another site may read this one route (`Access-Control-Allow-Origin: *` on it alone; the other routes keep `cors_origins`).
Nothing else is added to what a stranger can read. No setting is added. No new test. No line in `CHANGELOG.md`.
One commit; under 30 package lines, named in its body as the size rule asks. One line in `docs/operations/access-model.md` where the open reads are listed.
**Report** (`out/rt-spots-report`, at most 12 lines): the answer's shape, what a call costs, +/− by file.
