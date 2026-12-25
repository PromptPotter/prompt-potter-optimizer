# fx13: a retry starts what the first start planned, a lens says why it cannot be applied, the counts after a fork add up

Base `71734a1e`, tip `d67d6e70` on `arc/fx13`. Three commits. Each finding was reproduced offline first: red at the base, green at the tip.

**1. `99cccf12`, a refused root asked again** (corrects `80665d5ba` `roots_lay`, `15ffe9e02` `_asked_again`)
- A knob typed for the whole start stayed out of a refused capo root when it was first asked, then landed on it, or refused it, when asked again.
- Base: act `f41c2f274a []`, again `16f064d45e ['mating']`; asked alone: `optimization.nodes names ['l1_generate'], which no optimizer it is typed for declares`. Tip: again `f41c2f274a []` in all five starts (mint, mint alone, check-in, check-in alone, file).
- One more behaviour moved: knobs that name their optimizer (a check-in's always do) no longer reach a root running another one. Before, potter's draft on capo + gepa gave capo `mating`.

**2. `ec503316`, a lens no fork can apply** (corrects `80665d5ba`)
- Base, for a lens asking another reply form: no button, yet "Applying it keeps those and continues from 1". Tip: "No fork applies it and keeps these rounds: it asks another reply form than they were sent under, so none would replay." A sample mask and a lens laying no evaluator part say their own reason. A lens a fork can apply reads and presses as before.

**3. `d67d6e70`, counts** (first three correct `51fd79f41`, the last `80665d5ba`)
- Spread. Base: `19 measured (8 never hit, 0 partly, 0 always)`. Tip: `19 measured (11 graded by an earlier evaluator, 8 never hit)`.
- Header after a pass-mark fork. Base: 9 of 10 rows. Tip: `9/9 graded`, seen in the browser.
- Ruler. Base: `not_fitted` for both cases. Tip: `no ruler: its runs score different objectives` / `no ruler: its runs set different elimination thresholds`. `scale_thresholds` goes, since its one reader was the sentence this replaces: the pane no longer prints the two numbers.
- Box after `resume --from 2`. Base: nothing. Tip: `Counted      both since the rewind, from round 3 on`; the JSON has `asked_from`.
- **Differs from the brief's words** ("since the rewind at round 2"): the filed cut is the round the line runs from, 3 after `--from 2` and 2 after a fork at 2, so the box says that round for both.

**Net lines** (+/-): package 204/107, webapp 63/56 (types included), docs 53/37 (generated), tests 4/4, scripts 1/1 a commit. `package_lines` 113537 -> 113634 (+97; the brief's "shrink" is not met, reason in each body); `test_lines` 16938 -> 16938; no fact added.
**Outside the listed files:** `intelligence/hard_sample_sorter.py` (carries the reason), `domain/{cycle_state,stop}.py`, `chat.css` (one dot colour), `tests/factories.py` and `tests/edges/test_measurement_log.py` (the dropped field: now compares `ruler`).
**Digests:** none moved, `--digests` is the same on base and tip.
**Gate:** `--changed` green on each commit; mypy as linux clean. Full gate: `--py --web --against 71734a1e`, 32 checks green, exit 0; equals-main UNMOVED on the 111 legs it lists (decisions, requests, derived).
**Own slip:** commit 1's first edits were made by a script, not the Edit tool; I read the diff over afterwards.

## Rows to file
- **A lone root copied out of a comparison stands on its source's whole declaration, not the act's.** `launching.py::_roots_asked`, `mint.py::root_lay`: a single `from_` root reads as a copy, so what the act typed for all is not under it. Read, not reproduced; older than this chain.
