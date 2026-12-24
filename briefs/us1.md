# us1: the stage for six designers, proven on a cloud machine, and today's app photographed on it

You are chain **us1**. This page wins over `common.md` (`git show origin/brief/wave-5:briefs/common.md`), of which only the environment (the pinned uv, `npm ci`), base first, no paid call, pushing and the foreground rule hold for you. `wave-9.md` does not apply.
**Model: Opus. BASE: `276af8cebe3b9085ba8b02f44db3146748dc2a4d`** (`git fetch -q origin release/next && git checkout -B arc/us1 276af8ceb`; then `git archive origin/brief/wave-5 briefs/stage | tar x`; never commit `briefs/`).

Six designers start as soon as you are done, each on a machine like yours, and each stands on this kit. It was written and tried on Windows only. **You are quick**: this is a short job, and everybody waits for it.

**Known of this machine from earlier runs:** after `npm ci` Playwright 1.63.0 stands in `webapp/node_modules`, and its Chromium at `/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`. A page needs `bypassCSP: true` in its context. Each open page holds two streams on plain HTTP, and the fourth one no longer loads: close pages as you go. The web app is built before
the server starts, which mounts `webapp/out/` only if it stands. `scripts/offline_world.py::served()` is the world a served app runs its jobs in.

1. **Run it as its `README.md` says**, word for word: lay the world, build the web app, serve it, serve it `--live`, take one picture and one film. Whatever does not work on Linux or on this machine (a browser that is not found, a path, a time limit, a page's rule against scripts) you mend in the kit at its root, never by a note. What the README says is what works.
2. **The kit grows while you work.** Today it lays `finished` and `live`; the scenes `fork`, `paused`, `halted`, `compare`, `draft` and `self` are added to `briefs/stage` on `brief/wave-5` one by one. Fetch it again before each step
   and lay your own mends over it (keep them as a patch). A moment is photographed as soon as its scene is there. When all there is has been photographed and nothing new came for ten minutes, hand in, and name what is missing.
3. **Take the baseline**: today's app at every moment that `briefs/ui-shared.md` § The stage names, at 390×844 and 1440×900, light; `live`, `answer` and `nodes` also dark; the two films with their stills. Open each picture yourself: it must show the moment, whole, with no dialog of the kit's own making over it, no banner that only the stage causes, real words and numbers. A moment
   the kit cannot reach is made reachable (a scene missing in `stage.py`, a press missing in `shoot.mjs`).
4. **Is the world believable?** The finished run has a prompt that is really better than the first one, with a change a person can read; rows with real questions and answers; a candidate that lost for a visible reason; a cost that is not zero and not absurd; names a person would give. If a designer would have to invent something to show their idea, the stage is too poor: improve it.
5. **Measure today's frame** on the pictures of `answer` and `live`, both sizes: how many points of the height stand above the first word of the view's own content, and how many are covered from below; with the bars named.

**Hand in**, and say so by pushing: `out/us1-report` with `report.md` (at most 30 lines: what you mended and why, the exact commands that work here with what each takes in seconds and in memory, the frame's measures, what is still poor), `stage/` (the whole mended kit), `shots/` and `films/` under the names that `ui-shared.md` § Hand in gives. Push it as soon as point 1 holds and
one picture stands (the designers start on that push), and again after every few moments. Nothing goes on `arc/us1`: change nothing of the app itself, and if the app shows something false, one line in the report. No pull request. Trailer: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`. The repository is public: show no data but the stage's.
