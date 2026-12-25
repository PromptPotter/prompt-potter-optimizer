# ln31: the ledger wave on checkpoint 19, as 20 commits

Base `029abe2ac`, series tip **`812d365b1`** (`arc/ln31`), joined tree **`14cc210c2`** (`wip/ln31`). `git diff --stat` between the two is empty.
**`release/next` has since moved to `e6aa9a9dc`: its two commits fix what two of my mends fix, and conflict in `walk.py` and `matchers.py`.** Take its hunk in both, spell `_as_text` there as `as_text` (renamed here), keep `same` at `revision=2`. Tried in a scratch tree: mypy, `tests/rules` and the press at hardness 3 to 6 pass; no full gate.

## Hunks settled by hand
- `heartbeat.py::cancelled_out`: the wave's; fx11's copy in `store/io.py` goes, `dispatcher.py` and `reaper.py` call the one.
- `fitness_fold.py`, `cell_bindings.py`, `compiler.py`, `domain/scoring.py`: fx10's rule for an empty reply; the wave's second one goes.
- `sample_measurement.py`: fx10's price tier, asked through the wave's sent keys.
- `mint.py`, `authored.py`: fx10's `addressed()` with the wave's patch, so a null still clears.
- `head_to_head.py`, `evidence/read.py`, `evidence/CLAUDE.md`: the wave's grader by cycle over fx11's unread walk.
- `measurement_log.py`, changelog, ledger, ceilings: both sides' lines, recounted.

## Findings mended, each reproduced first
| finding | before -> after |
|---|---|
| rv6 1, a grader behind a condition near a cap | no end in 40 s -> halted at $0.012 and $0.014, done at $0.02 and $0.03 |
| rv6 2, a press while a race runs | crashed as stalled at hardness 3 to 6 -> all four end |
| rv6 3, a DSPy model answering in its own `__call__` | 3 sends under `max_calls: 1`, scored -> 1 send, then halted |
| rv7 1, a closed label set | claimed where one field was read -> only where whole reply meets whole label |
| rv7 2, `same` on an absent answer | a miss -> unscored; an unconditional `field` some row lacks is refused at Start, by row |
| rv7 3 and 4, an answer the formula breaks on | one row per shape tried -> each distinct answer; the refusal names the row |
| rv7 6, one campaign under two evaluators, read alone | unsaid -> said |
| rv8 1, an archived row's menu | inside a row marked disabled -> only the row's own press is withheld. By reading and the web gate, not in a browser |
- rv7 3 costs about 1.6 s per 5,000 distinct answers, only for a formula reading the answer past the matchers; by that rate 16 s at a bank of 50,000.
- rv7 5 (a null in a check-in drops the draft's own value) stands by design, since the form's reset uses it; help and changelog say so.

## Commits
`d3fa41cbd` a taken cell keeps what its grade awaited +108 −138 · `467b6cd28` a row costs what its calls were billed +159 −143 · `2a1330eac` a formula proven at Start +375 −181 · `306dafe72` a row's graders held together +394 −247 · `1b284f033` offline legs +256 −79 · `e5059ac8c` small fields and races +28 −25 · `d9daeef5d` a connector states its call keys +130 −69 · `a01cf905f` DSPy's one door +178 −131 · `99c8f40a6` Harbor +65 −67 · `c626573da` allowance off the charge book +39 −80 · `b45367bdc` null +30 −17 · `dc93c9692` Ctrl+C, upgrade, fork +73 −84 · `d02f7c5a3` evidence by cycle +121 −194 · `308823d1d` pass lines +43 −24 · `2f5477b89` small tasks remade +70 −51 · web: `74023616b` +356 −766, `ad57ecf9c` +467 −921, `beb445b0d` +191 −356, `bae65ea4c` +98 −176 · `812d365b1` generated +12 −13

## Checks
- Tip: `--py --web --against 029abe2ac`, 32 checks, one red: `equals-main`.
- Each commit imports and passes the message check. Mypy, ruff and `tests/edges` + `tests/rules` (162 or 163) pass at each of the 15 before the web. `tsc` at 5 of those and all 4 web commits, eslint and vitest at the 4.
- Journeys pass at `d3fa41cbd`, `e5059ac8c` and the tip; `behaviour_keys.json` and the ceilings are right only from the last commit on.

## Moved legs
- Against the base, 122: 107 move, 7 without decisions of their own move in derived files, 4 are new, 4 gone (`capo-pobb` resumed, pressed-resumed, skipped, skipped-resumed). Cause as ln30 names it: the cell keys.
- Against `74877d51f`, decisions move in two: `potter/every-judge` (50 of 970 requests, fx10's asks on an empty trace) and `potter/graders-capped` (`backend_cells`, the ledger's row on a capped leg's count). Else derived files alone, nearly all fx10's `health.lacking`.

## Net lines, generated files apart
`promptpotter/` +1529 −940 · `webapp/` +1100 −2211 · `tests/` +72 −84 · `scripts/` +238 −66 · `docs/` +76 −223 · `research/` +46 −37. Raised: `package_lines` 113164 -> 113753, `p_reads` 280 -> 282.

## Left
The join with `e6aa9a9dc`. The landing key moves, so standing run data needs the operator's reset; no migration is written. Pictures were not taken again.
