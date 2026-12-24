# wk1: walk the release candidate in a browser, as the person who uses it

You are chain **wk1**. Read `common.md` and `wave-9.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus. BASE: `8e6cc094a`** (`origin/arc/ev4`: checkpoint 13 plus four commits on the web app's labels): `git fetch origin arc/ev4`, `git checkout -B arc/wk1 8e6cc094a`.
- **Why you exist.** Since v0.9.2 some 500 commits changed what the server serves and what the web app reads. Every check is green and every part was reviewed by reading. Nobody has opened the
  joined app and used it from the first page to the last. You do, and you say what a person would meet.
- **What counts as a fault:** a page that says something false (a number, a state, a word that does not fit the thing it names); a control that does nothing, or does something else than it says; a dead end (no way on, no way
  back); a request answered 4xx or 5xx that the page swallows, or an error in the browser's console; an endless spinner; at 390 px a page that scrolls sideways, text cut off, controls on top of each other or too small
  to hit; a state after a reload that differs from the state before it. **Not wanted:** taste, wishes, colours, "could be nicer".

## The world you walk in

- No paid call, no key. Use the repo's own offline world: `docs/developer/offline-run.md`, `scripts/offline_run.py`, `tests/world.py`. Two stages:
  1. **A finished world:** run a few offline campaigns into one scratch data root (`PROMPTPOTTER_HOME=<scratch>`, an empty env file by `PROMPTPOTTER_ENV_FILE`), of different shape: potter over some rounds, one other optimizer,
     one stopped by its cap, one paused, one failed at its origin, a comparison of two and of three roots, a fork, an outer run with inner runs, one evaluator with a grader. Build the web app and let the API serve it, as the
     deployed one does.
  2. **A live world:** the same API in a process where your own small launcher (scratch, never committed) puts the offline world's provider double in place before the app starts, so that Start, Pause, Resume and Fork pressed in
     the page run for real. If that cannot be done within reason, say where it stops and drive the live half through the offline world's own commands with the page open beside it.
- A browser: Playwright's library with the environment's Chromium (another chain opened the app in one here). `bypassCSP: true` in the context. Log every console error, page error and answer of 400 and above, by page.
- **Two widths everywhere:** 390 × 844 and 1280 × 800.

## The walk

1. **An empty root, first visit.** With sign-in off, then with sign-in on (the sign-in page, a wrong address, the first page after it as far as the offline world carries it).
2. **A new campaign:** by a shipped dataset's name; by uploading a CSV of 120 rows with four labels; by uploading one with open answers; one broken file. In the check-in: change columns, the evaluator, the budget and rounds, clear
   a field, leave and come back. The price shown before Start, then the same campaign's cap after it.
3. **While it runs:** every tab of the dashboard; the log; a candidate, a sample, an optimizer call opened; pause, resume, change a limit, skip a candidate, cancel. What the page says at each moment against the files
   (`cycles/<id>/readout.log`, `dashboard.json`) and against the CLI's read of the same run.
4. **After it:** Verify opened and priced, held-out, a noise-floor pass, a lens and another evaluator laid over the run, the round file (its measured-cells table was seen reading "0 samples" under a filled scoreboard: find out why),
   fork at a round and steer, compare two and three roots, relabel, export, delete, the way back from deletion.
5. **Sharing:** the exhibit link opened by somebody without an account.
6. **The account page:** limits, usage, the wording around deletion (press it only on a scratch account).
7. **The chat host's page** (`presentation/mcp/`, the app view a chat host draws): opened in a page of its own with a stand-in host, at both widths.
8. **Reload and deep links:** each view's address opened cold; browser back and forward.

## What you do with a fault

- **Fix it when the root is in one or two files of `webapp/` or the served contract behind it:** one fault one commit, seen red before and green after by your script; the web app's rules are in `webapp/CLAUDE.md`. No new
  concept, no new dependency, no test added.
- Anything larger, and anything in a file another chain holds (`wave-9.md`'s owner list; `rs2` and `rg1` land beside you): a row in the report, with the steps that show it and its file and line.
- A weakness somebody could use against a running installation: "one row for the lander, told apart", nothing more.
- **Proof at the tip:** `python scripts/gate.py --py --web --against 8e6cc094a` once.

**Push** `wip/wk1` after every commit, `arc/wk1` (nothing if you fixed nothing), and `out/wk1-report` with `report.md` (under 60 lines: the walk as a table, page by page, "clean" or the fault; the fixes with their commits; the rows)
and at most 16 PNGs under 250 KB each, only of pages that hold a fault or of the pages a release note would show. No pull request. Trailer: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.
