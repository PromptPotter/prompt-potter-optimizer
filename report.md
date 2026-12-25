# ln32: the ledger wave and its three late chains on the release's last checkpoint, as 24 commits

Base `77e996455` (`origin/arc/ck19c`, fetched again after the last gate: unmoved), series tip **`c39fef512`** (`arc/ln32`), joined tree **`e02ef7ac6`** (`wip/ln32`). `git diff` between the two is empty.

## Hunks settled by hand
- `head_to_head.py`, `evidence/read.py`, `evidence/CLAUDE.md`: the wave's grader by cycle, compared by the base's `Resolution.grading_id`.
- `walk.py::sendable`: the base's. `matchers.py::_same`: the base's, spelled `as_text`, `revision=2` kept.
- `mint.py::laid_over`: the base's whole-start layers, with the wave's patch, so a null still clears.
- `draft_build.py::drafted_part`: the base's object share, with the wave's None where the text is the running one.
- `ScoringSection.tsx`: the base's scaled weights, sent by the wave's `applyPatch`.
- Ledger table, changelog, ceilings: both sides' lines, recounted. Generated files are built anew at each commit.

## Do both sides hold
- Two roots of different origin length under a metric that weighs prompt length: joined on fitness; under the objective one is left unread and says why, as on the base.
- A fork under another evaluator: left apart with the reason; read alone, it says two evaluators grade it. Without the wave the two were compared.
- `walk.py`, `matchers.py`, `mint.py`, `draft_build.py`, `ScoringSection.tsx`: by `tests/edges`, `tests/rules`, vitest and the full gate; no script of their own was run. Not looked at in a browser.

## Commits
`93dcfb32b` refactor(scoring): a taken cell keeps what its grade awaited +108 −138 · `fb438e347` fix(spend): a row costs what every call it made was billed +159 −143 · `cd22f6c5c` fix(formula): prove a formula at Start on every answer it will read +372 −180 · `df14c5fc6` fix(money): a row's graders are held for together, before any is asked +394 −247 · `f61f378a9` test(offline): legs whose graders lag, fail late or meet a cap +256 −79 · `575ed83a8` fix(race): settle a small field at its floor, and refuse a race that cuts nothing +18 −22 · `715b3d4c7` feat(connectors): a connector states which call keys it sends +130 −69 · `fd436e29a` fix(dspy): book every model call of a cell at one door +178 −131 · `eb69edc07` fix(harbor): a provider's failure keeps its name, a moved layout stops the run +65 −67 · `aa8ade227` refactor(accounts): read an account's allowance off its charge book alone +39 −80 · `4d50e8773` fix(config): a null over a dataset's value takes it off +30 −17 · `1a097827a` fix(jobs): hear Ctrl+C in a closing call, and keep a run on its own release +73 −84 · `b6f0bb1db` fix(evidence): grade a reading by its own cycle's evaluator +130 −195 · `604649b88` fix(views): a pass line names the part its numbers are of +43 −24 · `363d69b86` test(gate): remake the small tasks' files in the check that opens them +70 −51 · `4b1997b6b` refactor(money): count a cell's unanswered sends off the book +193 −209 · `ac026cb53` fix(offline): a write wakes its waits on the loop's next turn +60 −12 · `afe255542` refactor(webapp): one document type, and every act calls its command directly +356 −766 · `8e4a14b87` refactor(webapp): each view reads what it draws, and a press is taken once +467 −921 · `83dc16d26` refactor(webapp): draw trees and icons through one path each +191 −356 · `e31152e61` style(webapp): state a colour, a tone and a label's style once +94 −176 · `9dd97a12c` feat(feed): a page holds one stream, its cycle's lines beside the moves +453 −401 · `9500e331f` fix(steer): the first press on Confirm after typing sends the fork +74 −44 · `c39fef512` chore(generated): behaviour keys and ceilings +17 −14

## Checks
- Tip: `--py --web --against origin/arc/ck19c`, 32 checks, one red: `equals-main`.
- Each of the 24 passes import, message check, ruff and format. Mypy, `tests/edges` and `tests/rules` pass wherever Python moved; tsc, eslint and vitest wherever `webapp/` moved. The three suites ran on the base one commit earlier; that commit renames one local of `offline_run.py`, and the rest was run again on the pushed commits.
- `behaviour_keys.json` and the ceilings are right only from the last commit on.

## Moved legs
- Against the base, 122: 107 move decisions, 7 move derived files alone, 4 are new (`potter/` grade-late, graded-fitness-lagged, graders-capped, graders-capped-reversed), 4 gone (`capo-pobb/` resumed, pressed-resumed, skipped, skipped-resumed). The same counts as ln31, and its cause: the cell keys.
- Against `arc/ln31`, one: `potter/joined-needs-rows`, derived files alone; the base's change to its two stand-ins. The late chains move no leg. Run before the base's last commit.

## Net lines, generated files apart
`promptpotter/` +1791 −1206 · `webapp/` +1271 −2358 · `tests/` +87 −108 · `scripts/` +306 −85 · `docs/` +82 −234 · `research/` +46 −37. Raised: `package_lines` 113328 -> 113913, `p_reads` 280 -> 282. Lowered: `test_lines` 16906, `p_unread_fields` 0.

## Left in the ledger
- R01, 1: the refusal value importing two pieces' words. R06, no row: opens after R01, alone and last.
- R10, 1: a price-list refresh, about 180 prices. R23, 1: the backend's repo shipping its schema.
- R16, 5: an episode's hold (a paid re-test); default hosts' spelling (moves a default); the reserve's wording (a tested prompt); **new** a typed seat row with no step; **new** who takes freed room near a cap.
- R24, 2: fitness formatted by hand in a prompt (a tested prompt); **new** the slider's measured anchor, more than one edit: it needs a served value.
- R27, 3: two wait for a tested prompt, one for a move of the keyed texts. R32, 1: a tested prompt.
- R33, 6: w97c and ov1 next; spend knobs wait for L4 read per dollar. R39, 1: the operator's word on which datasets' rows may be passed on.

## For the operator
- The landing key moves: standing run data needs your reset; no migration is written.
- Conflicts were resolved and the series laid partly by scripts, not by the Edit tool as the rules ask.
