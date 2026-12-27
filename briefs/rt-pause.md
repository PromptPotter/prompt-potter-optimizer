# rt-pause: a run that is asked to pause says so, and a slow call is not "wedged" (R13, R15)

Base: `09d0d1f9f4` on `origin/base/roots4`. Read `briefs/common.md`, `briefs/roots_common.md`, `briefs/CRITIC-waiting.md` (a design was judged; its slice B is dropped, do not build it), `webapp/CLAUDE.md`, and the `CLAUDE.md` of each folder you touch.

**The operator met both on air:** the header said "Paused" while calls still ran, and a run whose optimizer thought for five minutes read "Run wedged" though it was alive.

**Links, one commit each.** Both exist as patches made at `d2137b2f11`, type-checked and never run. They are drafts: read them as a reviewer first, improve what you would send back.
1. **`briefs/waiting-a-with-musts.patch`**: a cycle asked to pause reads "Pausing" until its last call is in, then "Paused"; one never run reads "Not started"; one whose process died where it stood reads "Went silent". The sentence that promised a pause "after the current sample" goes. Who is offered resume, start and pause must stay what it is today in every state; list each state before and after with its button.
2. **`briefs/waiting-wedge-only.patch`**: the rule that calls a run wedged after 300 seconds without a new record goes. What proves a run alive is its heartbeat. Check the critic's open point: does every call a run can make (the answering backend, a judge, an optimizer, a checker) have a deadline of its own? Name any that has none; if there is one, give THAT call its deadline at the one door calls go through, or stop and report. A run that beats forever over a dead call must not be possible.

**Two others work at the same time** in `served_dashboard.py` and `dashboard_fold.py`: one owns every symbol about spend and bills, one everything about picked questions, subsets and coverage. Touch none of those.

**This chain changes words a user sees**, so: pictures on your `out/` branch of the run's header, the sidebar row and the terminal line in each state (running, pausing, paused, not started, silent, scoring with a pause asked), before and after, light theme, desk width. The words follow `webapp/CLAUDE.md`; nothing is worded in the page that the server serves.

**Checks:** the web checks with the browser run, the full offline comparison (no leg's decision moves; the served values move only in the phase and its words), the landing key's move named. **Stop** when the two together do not end at least 60 hand-written lines below the base.
