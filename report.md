# bn1 report (R22, R15)

Base `afd737e9d` (`origin/arc/op3`), as the stub names it. It is 3 commits ahead of `origin/release/next`
(`a5aabaf4b`), so op3 lands first. `origin/main` is of 2026-12-18. Tip `arc/bn1` = `6cd96182a`; `wip/bn1` holds the same tree.

| link | commit | promptpotter/ + webapp | tests | `test_lines` / `test_facts` | `package_lines` |
|---|---|---|---|---|---|
| 1 the panel is filed once | `764802d3e` | +20 / -41 | 0 | 16911 / 231, unmoved | 110965 -> 110944 |
| 2 a ceiling stop names the cap | `6cd96182a` | +90 / -26 | 0 | 16911 / 231, unmoved | 110944 -> 111008 (BASELINE raised, reason in the body) |
| 3 `StopOutcome.SUCCESS` | none | - | - | - | - |

**Link 3:** not split. Neither link 2 nor op3's words needed it; the row stands.

**LEAN:** the chain adds 43 lines net under `promptpotter/`. No test, fact, scenario or gate file was added or edited, but for the baseline number.

## Re-tests
- **Link 1.** An offline two-benchmark L4 run (`smoke`), C0 sitting one cell, `crown` set to accept ties so rounds elect.
  Filed positions by round, before: `[2]`, `[0,1,2]`, `[0,1,2]`, `[0,1,2]`. After: `[2]` in all four.
  No stored leg shows it: every L4 leg's C0 sits both benchmarks, and the probe's two settings are its own.
  Consequence: that pick reads `under_two_cells` after, where before it was read against cells bought late.
- **Link 2.** Potter, capo, capo-pobb, levi and gepa, each stopped on dollars and on tokens, then resumed at the named cap.
  Before: no cap named. After: every resume ran a cell. On tokens, one below the named cap ran none.
  All ten pairs ran on the wip build; potter's two were repeated on the final code (since then: a float power and a null default).
  "Not known" is said where a send may come first or a cell is not one send: a stop with no banked walk, a graded
  evaluator, a connector holding its own sends (L4, dspy, harbor, dbllmbench), another live cycle of the campaign, or no cap used up.

## Gate, `--py --web --against afd737e9d`
31 of 32 checks green; **`equals-main` is red**, on 9 legs, by link 2 alone. In each, the traces are UNMOVED and only the stop's sentence
in `readout.log` and `served.json` moved: `gepa/capped`, `levi/capped`, `potter/capped`, `potter/capped-graded` (says "not known"),
`potter/capped-room`, `potter/capped-room-apart`, `potter/capped-unmeasured`, `potter/arms-unread/arm-capo`, `potter/arms-unread/arm-gepa`.
- Digests: `--digests` is identical at base and tip, every optimizer. No behaviour key moved.
- Landing key: `dbe84a80359351a4` -> `f06ce94400a37bcd` (`StopSpend.resume_holds`).
- Wipes: none expected. The field defaults to null ("not known"), so a stop filed before it loads. Not tried on a real data root.

## Decided in-run
- The field has a null default, not required: a required one would have refused every root holding a capped stop.
- `run_stop.py`'s claim that no hold bounds a round's sends before a cell went: it is false where the round's walk is banked.
- CHANGELOG has a line for each link; `persistence-and-state.md` has a clause on the named cap.

## Rows closed
- **The origin panel is recomputed after C0** (R22, now DONE)
- **A ceiling stop cannot name the raise that lets a resume send** (R15, 2 rows stand)

## Rows to file
None.

## Symptoms
- `spend_rollup.py::StopSpend.raise_words`: the named cap is worked out on the campaign's share. With a very small cap, or a
  comparison's `search_incurred` meter, the host reserve could still refuse the cell. Read from the code, not seen in a run. Suspected root: R16.
- `scripts/gate.py --changed` measures against `origin/release/next`, so on this base it charges op3's lines to the chain. Use `--against`.
