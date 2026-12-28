# rt-step: a step pressed on the timeline says what happened there, and the page stays at now

Base: `1501d17ead` on `origin/base/roots41`. Read `briefs/common.md`, `briefs/roots_common.md`, `webapp/CLAUDE.md`, `webapp/components/candidates/TimeLane.tsx`, `webapp/lib/state/workspace.tsx` (`useAt`, `useMomentAt`), `domain/hierarchy.py::StepFacts`, and every reader of `Moment`.

**The operator, 28 December,** asked whether they ever press a step to see the whole page as it stood then: "the mechanism is broken, but the feature would make sense. I mean not rewind." So the press stays and the rewound page goes.

**What it does today** (a finished run of one round, pressed on three steps in a browser):
- The page shows two times at once. The header keeps "Spend budget reached" and its banner, which are now, beside "0 candidates", "Spend —" and "Lift: pending", which are then.
- The Leader pane reads "Nothing measured yet" at a step where the origin's 40 rows were all in, and its bar stands in the pane beside it.
- The timeline drops every step after the pressed one, the lanes grow hatched slots, and the axes change scale, so the next press lands on another step than the one aimed at.
- Every read of the page carries the moment: `dashboard`, the family tree, a round, the cells. Each is folded a second time for one press.

**What to build**
1. The page always shows now. A press moves the playhead to the step, the step's line under the lane says what happened there and when, and the page goes to what the step is about: its round opens and its candidate is picked, by the same act as a press on a bar. A step that names neither moves the playhead alone.
2. The line says enough to be worth the press. For a scored row: which row, right or wrong, and the way to its cell, by the part that already opens one. For a proposal, a pick, a stop: the record's own words, as `StepFacts.activity` serves them. Take what the record holds; add a field to `StepFacts` only where the record holds it and no read serves it.
3. ← and → step along the lane. "Now ›" goes, since the page never left; the playhead rests at the last step until one is pressed. The address keeps the pressed step, so a link opens on it; decide whether `at` stays its word.
4. What the rewound page needed goes, all of it: `moment` and `at` on every view read and their query parameters, `useMomentAt`, the page's `SubtreeMoment`, `dash.ahead` and the hatched slots, the "rewound" chips, their docs and tests. **`Moment` itself stays where a line is cut for good:** a fork's and a rewind's own cut (`campaign_store.py::cut_span`, `origin.py`, `bench/cycle.py`, `read_model.py`, the subtree's `forked_at_offset`). Name in the report each place that keeps it, and why.

**Look out for:** a live run, where new steps arrive while one is pressed: the playhead stays on its step; an inner run's step, whose press opens that run, as today; steps before the loaded window; a candidate that a later rewind took off the line: say so instead of picking nothing in silence; the terminal's and `/potter-run`'s own `--at`, if they have one.

**Size.** It ends smaller by several hundred lines over package and page together, and in forms; say both counts. It is not built if it does not. No optimizer's request, decision or key moves.

**Overlap.** `rt-purse` is at work in `campaign_store.py`, `read_model.py` and the spend reads: leave `CampaignStore.spend` and its `moment` alone unless nothing asks it any more, and say so.

**Pictures:** the same three presses before and after, on a finished run and on a live one, desk and phone, light and dark. The lanes look as they do today at "now".

**Rules.** No line in `CHANGELOG.md`. You write no judge: name the lines of `tests/journeys/`, `served_leg.py::INVARIANTS` or `scripts/offline_run.py` that must change, as a patch file beside the report. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report:** at most 60 lines, the pictures first.
