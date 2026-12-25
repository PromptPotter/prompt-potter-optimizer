# un3: five roots of the run's page

Base `6aa3c724` (arc/ck18), tip `4a799d74` on `arc/un3`, five commits. `git log -1 --format=%cd origin/main`: Fri Dec 18 12:00:05 2026 +0100.
Net: `webapp/` +270 −600 over 28 files; with `docs/` +271 −601. Nothing under `promptpotter/`, `tests/`, `scripts/`.

## Built
- **S1 + R2, the tree's layout** (`29b60abd`, +113 −270): each host of the lineage tree reads what only it needs; `useCampaignForest()` takes no argument.
- **S8, a press on a candidate** (`ef418986`, +15 −41): `workspace.tsx::pressCandidate` serves the sidebar row and the timeline's Pick; `useSelectNode` goes. Only the half that holds: how each surface lets go is unchanged.
- **F2, a sidebar row's press** (`6cc013f0`, +34 −58): `TreeRow` alone takes it; an archived row is `aria-disabled` and `ownPress` lets its tap through to its card. One thing the finding did not name: the old button's 44px touch floor held an inner run's name open beside its caveat, so the row's text keeps that floor on a touch screen.
- **R3, the sample order** (`8c31be15`, +27 −72): read off `round.selection`; `round-timeline.ts` goes; "planned" is no longer translated to "all".
- **R6 + R5, axis slot and timeline step** (`4a799d74`, +84 −162): `AxisSlot.arm`; `LaneBar`, `CostSlot` and two more layings of the same slots go; a stop is its first and last served step and a count. `series.test.ts` mended in place. No test added or deleted.

## Proof
- `gate.py --web` at the tip: 6 checks green. `gate.py --changed --web`, `doc-claims` and `instruction-files` green on each commit.
- Full `gate.py --changed`, run once at the first commit: 31 checks, 1 red, `surface-ledger` `package_lines` (112724 vs 111021), measured against main. Those are the base's own `promptpotter/` lines. The full gate and `equals-main` were not run at the tip.
- Pictures, base twice, then tip. Light: 41 of 52 equal (base against base 42). Dark: 37 of 48 (base against base 43). Every difference over 150 pixels is `steer-start`, a dialog scrolled by 1px or so, which two takes of the base differ in as well. The rest are at most 150 antialiased pixels.
- Presses (my own script: twist, pin, menu, arrows, Enter, Space, taps, archived rows, past moments, inner runs): 128 of 134 page states equal. The other six are one fact, from F2: on touch the row's text box is shorter than the button was, inside a row of the same place and height. Its larger picture differences are scroll positions; each has an earlier take of the tip equal to one of the base.
- Not photographed: `box` (`box.html` is missing from the kit branch, 500 on the base too), `start` and `ask` (need `--empty`), `live`.

## Changed for a screen reader (F2, named in the finding)
- It hears one selected tree item, no longer a tree item holding a current or pressed button; an archived row is announced as disabled.

## Would need the operator's yes
- One way to let go of a candidate: a second press in the sidebar or on the timeline's Pick returns to now; in the tree and on the bars it keeps the past moment.

## Seen and left
- `.origin-row > .origin-label` in `shell.css` restates `flex`, `min-width` and `color`, which `.sidebar-tree-item` now gives it.

## Kit, in my copy only
- Added `probe.mjs`, `samelog.mjs`, `cmp.sh`, `both.sh`: they press the page on base and tip and compare its text, addresses and row boxes. No kit file needed mending.
- Four cameras at once photograph a page still reading; two at once is the limit on 4 cores.
