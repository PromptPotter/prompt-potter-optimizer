# gt2: the last cases no scenario reaches, and a gate whose legs die with their process

`arc/gt2` at `fcf830c5d`, base `df632a6bb`. All nine items are done but the Windows reading, which is yours.

| link | commit | tests + scripts |
|---|---|---|
| 1 a limits command at a named cell: `potter/limits-moved` | `98eba88` | +72 −60 |
| 2 a leg's process ends with its leg (item 6) | `f1556ec` | +32 −161 |
| 3 an L4 outer over potter and CAPO, pressed and cut: `potter/l4-mixed` (scenarios 2, 3, 4) | `9e17fa8` | +258 −265 |
| 4 a round part over several folds, on `potter/crossed` (scenario 5) | `15507a4` | +36 −3 |
| 5 three processes judge the stored roots (items 7, 8, 9, the nit) | `fcf830c` | +56 −36 |

**Counts:** `promptpotter/` untouched; `test_lines` 16,935 → 16,834; `test_facts` 230 → 230.

**The gate at the tip** (`--py --web --against df632a6bb`): 32 checks, 2 red, both named and intended.
- `doc-claims`: `docs/specs/roadmap.md:53` cites the fact link 1 replaced. I may not edit that file. Cite instead
  `tests/journeys/test_served_leg.py::test_a_limit_moved_mid_run_binds_the_running_book_and_the_loop`.
- `equals-main`: `potter/crossed` and `crossed-resumed` file the two parts link 4 gives them (new `folds.*.levels`
  entries, and `bench.evaluator_id`). Every decision and request reads UNMOVED; new legs: `limits-moved`, `l4-mixed`.

**Digests:** estimator and all five treatments are the base's.

**Readings, 4-core Linux**
- Offline run, cold: peak 1,813 → 1,101 MB, wall 385.0 → 390.3 s (+1.4%), one run each.
- Full gate `--py --web`, cold, one run each: 588.4 → 530.4 s. In it `journeys` 222.4 s at 0.99 cpu/wall → 117.3 s
  at 2.21, peak 1,598 MB; `offline-run` 358.3 → 407.3 s, with two more legs (alone at the tip's code: 363.9 s).

**A defect found and fixed in the harness, not in `promptpotter/`:** the launch `potter/gate-lost` means to lose
watched its stdin only once parked, so a leg killed before that left it hung for good, on Linux too.
`scripts/offline_run.py::lost_launch` now watches it from its start.

**For you to run on Windows (item 9):** `hung_leg.py` is on this branch. From the repo root, in the repo venv:
`git show origin/out/gt2-report:hung_leg.py > hung_leg.py`, then `python hung_leg.py`. It ends two legs at their
bound, one with a child up, and prints GREEN or each pid still alive. It sends nothing. On Linux it was red before
the fix above and is green after. If it reads green, delete R30's last row.

**Choices to check**
- `l4-mixed` carries scenarios 2, 3 and 4 in one leg, with one test function over three rules.
- Scenario 5's second part is `output_share` (output tokens over all tokens): the world's latency is constant.
- Item 8 needed no code: `--against` takes any commit, so a holdout that is a commit is its own base. Proven with
  `--against a85d491` (the base plus this chain's first four links): every leg UNMOVED.
- Links 1 to 4 were gated in another order before I split item 6 out; only the tip's tree was gated in this one.
- `wip/gt2` holds the earlier order and stops short of the last type fix; take `arc/gt2`.

**Nothing wiped, no `wip/gt2-found`:** no scenario found a defect in `promptpotter/`.

## Rows closed
- R29: the limits door of "A fact the world has no door for is hand-seated" (the row stands for its other doors);
  "An L4 outer cell cut in flight names nothing it bought…"; "An admitted loss no leg reaches yet".
- R30: "An offline-run worker keeps what its legs held"; "The journeys judge every root in one process".
- R32: "A halted L4 seed cell's `rounds` and `final_lift` are unverified"; "No leg reads a round part over several
  folds"; "`gate.py --against <base>` builds the base without the holdout".
- Nit: `tests/edges/test_read_model.py` (the file is gone; the same fixture list in `test_landing.py` is fixed).

## Rows to file
None. R30's "A leg's kill at its bound is unread on Windows" stands, reworded to what a leg starts today.

## Symptoms
- `promptpotter/application/scoring/turns.py::wait` (~664–695): a pressed skip is read only when one of the walk's
  calls lands, so on L4 an operator's skip can wait out a whole inner run. `mo1` owns the file.
- Two Windows CI peaks are owed: `scripts/metering.py::_OFFLINE_RUN_BASE_MB` (kept at 907, now high), and
  `journeys`, whose cap is the Linux reading and may be low for Windows commit charge.
