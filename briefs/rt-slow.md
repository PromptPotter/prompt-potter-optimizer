# rt-slow: every kind of slowness, measured end to end, traced to its root. Build nothing yet.

Base: `f57b181c7a` on `origin/base/roots48`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/developer/offline-run.md`, `promptpotter/infrastructure/store/CLAUDE.md`, `webapp/CLAUDE.md`, and `git show origin/out/rt-lasting-report:report.md` (its `probes/mkhome.py` makes a home of 200 inner runs). The product is a report; the builds follow from it.

**Why.** The operator meets slow loading again and again, although single causes were mended many times. They ask for everything to be judged anew, any kind of slowness. A lot of old code is gone, so roots can be seen now that were hidden before.

**What one page load showed** (an L4 campaign while it runs, code some days older than your base, 30 s in a browser): the page's own work was half a second. It sent 105 requests. `GET /hierarchy/{campaign}` was asked again at each stir, 1.5 to 3.5 s for the same 11 KB, `GET /hierarchy?depth=1` 1.5 to 2 s for 5 KB, the dashboard 1.5 to 2.5 s for 4 KB, all sharing one process. The first text stood after 0.7 s, the full page after 4.9 s. `promptpotter --help` takes 2.1 s; importing the server's module costs several seconds, a good part of it the MCP library's types, the price list and the model catalogue.

**Measure on your base, several times, one machine, from the person's side** (from the press or the command to the moment the answer stands):
1. **The page**, on a small home, on 200 inner runs, and on 20 campaigns with one live run: opening it cold and after a server restart; changing campaign, pane, round and candidate; opening the chat, a new campaign, a file; typing in a setup box; pressing Start, pause, resume, fork, verify until something is seen. For each: requests, their time in the server, their waiting for each other, bytes, long tasks, drawings that change nothing.
2. **An open page over five minutes of a live run**, ordinary and L4, with one, three and ten open pages: requests a minute, the server's share of a processor, how far the page lags behind the log. The feed says what moved: who asks again for what did not, and what is folded again for one new line?
3. **The server:** from its start to its first answer, cold and warm; what each start-up step costs; which reads block others.
4. **The terminal:** each verb's time before it does its own work.
5. **A run:** the wall clock of a round, ordinary and L4, that is neither a model's nor a backend's answer: between two cells, at a round's close, at a mint, at the inner spawn, at a resume, at the end. The offline world answers at once, so what is left is ours; name what the world itself adds.
6. **Long lives:** memory and time after 14 rounds, 100 cycles, 200 inner runs, and what grows faster than its subject.
7. **The developer's own waits**, last and briefly: the gate, CI, the offline run: the three largest pieces of each.

**Then the roots.** Not a list of slow lines: group what is slow by its shared cause, and for each root say:
- what the person waits for, and how long, before;
- the shape that is wrong (a whole answer built again where one entry moved, a question asked by the page that the feed already answered, work at import that few commands need, reads in line behind one another);
- the root fix, its files, what it deletes, and a trial of it in a scratch branch with the measured time after. A cache is the last answer, never the first: first ask why the work is done at all;
- what could go wrong, stale answers first;
- what it costs in lines. A fix that ends larger says so.

Known and being worked on: folds kept on disk after a restart (rt-lasted), the page's own false states (rt-live). Count their gain as given, do not build them again.

**Report** (`out/rt-slow-report`, at most 100 lines): first the table of what a person waits for, longest first, with before, the root's number and the time after the trial; then each root in at most eight lines; then the order you would build them in, and which files two of them share. Put your measuring scripts beside the report (`probes/`), so the same table can be made again after each landing. No new test, no timing check in the gate.
