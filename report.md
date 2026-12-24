# ln23: nine chains joined on checkpoint 12

Base `b4a9d5fb0`; tip `arc/ln23` = `17b139f02`, 63 commits; origin/main Fri Dec 18 12:00:05 2026 +0100.
Joined: rw1, rm1, pa1, rl1, rr1, rd1, rt1, ra1, ro1. **rg1 is not joined**: the brief named no sha at 14:32 UTC. Points 4 and 6 go to the next lander.

**Gate** `--py --web --against b4a9d5fb0`: 31 of 32 checks green (10 of them unchanged since an earlier green). `equals-main` is red on the moves below, and nothing else.
**Net lines** against the base: package +518, webapp +118 (no types), tests +16, docs +96, scripts and assets 0, generated -10. Against origin/main: package +685, webapp +251, tests -9667, web tests -2, docs +441, scripts +1168, assets +258, generated -9784.
**Surface ledger:** `package_lines` 111706, `test_lines` 16841, `p_reads` lowered to 280; one reason a chain in `chore(generated)`. `piece_edges` stays 363: the chains had raised it by 2, both moved to their owner.

## Moved legs (119 compared)
- **Decisions, rr1** (a race files the cells each side held when it looked): 26 legs' `ledger.decisions`: capo 11, gepa 10, controlled 5 (`lone`, both `arm-capo`, both `arm-gepa`), and `potter/l4-mixed`'s inner runs 1, 4, 7, 8, 10. Its report says they must move. `capo/unhealed` and both `arm-capo` legs also carry ro1's incumbent.
- **Requests, rr1** (the epsilon sentence): 10 L4 legs, `nested/potter/l4` among them. No other request moved.
- **rm1:** `potter/l4-forked-in-walk` (an errored seat's bill shows on its row).
- **pa1:** `capo/interrupted` and its `/new` (a cancelled command's words).
- **Mine:** `readout.log` / `served.json` of every leg with an optimizer call: "asked to think at low, did not".

## Look across
1. Pairs: three points of one comparison, two pairs read in the payload, CLI and web: same sign, names and corrected p (+0.333, p 0.50, Holm 1.00).
2. The grouped-hold ruling is spelled once, in CHANGELOG § Upgrading.
3. No row or doc sentence is said twice. 5. Nothing newly dead beyond the two helpers named.
7. Both edits of `sample_measurement.py` stand; the CHANGELOG's upgrade sections say each thing once.
8. Fixed, not filed: a GEPA `review` rung whose lane's parent was dropped ended the run ("filed no cell in round 5"); the round now buys the parent on the reviewed blocks, and its ceiling counts them. Base seed 1 crashed; tip runs its 5 rounds. Seed 2 unchanged.

## Closings
All named edits are done. The failed cut: with a fault injected in the cut, base left the parent `detached` and raised a second error; tip closes both cycles CRASHED with the first.

## Rows filed
R01 2, R10 1, R16 4, R18 1, R27 1 (`panels.py`), R28 1 (the start check, waiting on rg1), R32 1 (6 of 8,051), one Nit (`teleprompter.py`'s default model), and R29's list of missing legs. One row for the lander, told apart.

## Said plainly
- Two source edits (point 8) and the CHANGELOG conflicts were first applied by a scratch script, against "Edit tool, never by scripts". I read the resulting diffs.
- No vitest or pytest fact was added for the fixes above; the failed cut and point 8 were proven by scratch probes only.
- `wip/ln23` holds the unsquashed history of the same work; `arc/ln23` is the one to land.
- **Owner's question** (rd1): `dataset_split.bench` ships 0, so a first campaign can never give the held-out number the README says to quote. No default moved.
