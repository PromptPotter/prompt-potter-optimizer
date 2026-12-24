# wk2: the walk's rows, closed at their roots

Base `5b1b624c08`, tip `87d1c783` (`arc/wk2`). `origin/main` stood at Fri Dec 18 12:00:05 2026 +0100. Offline world, no paid call.
**12 of 13 rows closed; row 13 is measured and filed below.** `gate.py --py --web --against 5b1b624c08`: 31 of 32 green, journeys among them; `equals-main` is red on row 7's named move alone: of 119 legs, the 112 that keep a trace have decisions and requests UNMOVED, and in 117 the derived files moved by the climb line (`readout.log`, `served.json`) and the `standing.lift` field it was built from, now gone (`dashboard.json`, `index.json`).

## Rows (red on the base → green at the tip; pictures: base left, tip right)

| Row | Red | Green | Commit |
|---|---|---|---|
| 7 climb line | "+35.0 pts vs origin" where +28.6 was measured, 8 runs | the measured lift, or why none was read | `a7886e19` |
| 3 Start past a red bound | "Halt at fitness" 5 (at most 1): Start open | Start held, the field named (`r3.png`) | `f939b2b7` |
| 6 Start at the round cap | "Starting up…", then nothing | "Rounds budget reached: 4 of 4 rounds…" at the button (`r6.png`) | `cf4af672` |
| 11 chat box | 41 kinds offered, Verify can run | none offered, Verify says read only | `c182086d` |
| 2 sign-in from a link | lands on `/` | lands on the link; another host's address falls back to `/` | `8174f461`, `0d4fbaba` |
| 8 origin graded alone | "90% → 90%, lift —" | "Origin's bench fitness 90%", and in Leader (`r8.png`) | `6f647552` |
| 9 a fork's parent | heatmap drew the fork's C2.7 to C3.6 | its own C2.1 to C2.3 (`r9.png`) | `cc47fa2a` |
| 10 deleted, results kept | dashboard 200, empty page for ever | 404; "no longer exists", its measurements stay (`r10.png`) | `97b231a6` |
| 12 raw words | `cells_unmeasured`; `'^[A-Za-z0-9_-]+$'`; `set-limits budget.usd`; ids in notes | words for each; see limit below | `d15d0e48` |
| 14 at 390 px | dots 16×16, legal links 15 high, placeholder on two lines | 24×24, 44 high, one line (`r14.png`) | `5602eeb2` |
| 15 two pins "C1.1" | the same name twice | "justlogic/d234 ·d892ba · C1.1" (`r15.png`) | `87d1c783` |

Row 12's limits: a root with no name in its comparison is still its id in the notes, and so is a campaign in the guard's sentence ("rows were seen by <id>'s search"); both are `jh1`'s file. The act list was read by script and in types, not photographed. The walk-end words were read by script, not off a stopped pass.

## Row to file: three visible windows on plain HTTP

- Eight tabs load when those behind are hidden (visibility emulated): a hidden tab already drops both its streams. The walk's tabs all counted as visible in the headless browser.
- With every window visible each holds two streams (the feed, the cycle's tail). In the third window a plain read does not answer in 4 s; the fourth does not load. A browser allows six connections a host.
- Not small: a shared feed must catch up a tab that joins late, or it shows a stale page and says nothing. What closes it: one stream a page, the feed carrying the viewed cycle's tail, or HTTP/2 in front.

## For the lander

- Defs touched outside my points: `SteerForkPanel` (holds a refused field), `caller.py::Caller.reading`, `host_surface.py::ReadAddress.answered_by`, `read_params.py::_LeafServed.viewed` and `CycleRoundParams.served` (its message now names the address), `errors.py::_located`, `command_kinds.py::Row.act` and `NextAct` (refuses a kind no page has words for), `head_to_head.py`'s notes (three names, `jh1` rewrites it), `measuring.py::verify_candidate` (one line).
- `cells_scope`'s `campaign` scope now refuses a cycle's address; the page offers cycle and dataset.
- Lines: `promptpotter/` +135/-80, `webapp/` +135/-39 without generated files, tests +4/-4 (`test_run_standing.py`, re-pointed). The `package_lines` ceiling rises 111706 to 111743: the words of walk ends, acts and name rules 31, the pins' names 6. No test added.
- Files of a deleted campaign are still read at their address; only its dashboard and rounds answer 404.
