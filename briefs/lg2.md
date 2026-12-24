# lg2: the offline world's grader answers when a leg says, as its cells do

You are chain **lg2**, the owner of the offline legs. Read `common.md` and `wave-9.md` (`git show origin/brief/wave-5:briefs/<file>`), and the last leg chain's report (`git show origin/out/lg1-report:report.md`). This stub wins over all.

- **Model: Opus. BASE: the tip of `origin/wip/ln27` as you start** (a lander joins checkpoint 17 there; no leg file moves in what is still to come): `git fetch -q origin wip/ln27 && git checkout -B arc/lg2 FETCH_HEAD`. Name the sha in your report and use it for every `--against`.
- **The root (R29, whole).** `scripts/offline_world.py` says when a cell answers, fails or is cut; its grader answers at once and always. So no leg runs a grader that lags, fails late or nears a cap, and what the engine does then is read by nobody. Root: the world's grader answers when a leg says, by the same door as its cells.
- **Legs, each kept only if its break would lose something in silence; a leg nobody can turn red goes:**
  1. a failed ask whose reply lands after its pass closed: a held-out pass read again later says what it said (planned chain `gw1` makes this true: at your base this leg may be red. Then write it, prove it red for the stated reason, and hand it in as a separate last commit named so, so that `gw1` starts from it);
  2. a race whose grader lags: the decision is the same as with a grader that answers at once, or the leg shows how it differs;
  3. two graders near a cap: who is refused does not hang on the order in which their replies land (same rule as 1 where it is red today);
  4. a yes/no grader under GEPA and under potter.
- **One leg laid another way (R10):** `capo/worse-arm` starts a CAPO race whose rows are fixed at its start, a race that can cut nothing. Lay the leg so that its race can cut, and still turns red when the fix it was written for is taken back (`96517e1`, see `lg1`'s report). After that a start of the first kind may be refused: add that one line at Start, by the reason the start check already words, and take the row out of the ledger.
- **What stays:** the wall and the number of processes of the offline run do not grow by more than the legs you take out give back; say both numbers. `WORLD` moves once if it must. No clock in a leg: order comes from the world, never from a sleep.
- **Not yours:** everything under `promptpotter/` but the one refusal above. A fault a new leg finds in the engine is a row under its root with the leg's name as its re-test, not a fix.
- **Proof:** every new leg red once on a mutated engine (say the mutation), green at the tip; `python scripts/gate.py --changed` a commit; at the tip the full gate `--py --against <base>` once.
- **Push** `wip/lg2` after every commit, then `arc/lg2`, `out/lg2-report` (under 40 lines). No pull request, no paid call. The repository is public: a weakness somebody could use against a running installation is "one row, told apart", nothing more. Trailer: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.
