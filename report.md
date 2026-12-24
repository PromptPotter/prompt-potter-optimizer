# jd1: the terminal's start door says and does what was typed

Base `76013c8b8`, tip `663712b77` (`arc/jd1`), eight commits. Each red and green is a scratch script typing the line at the real `main()`, the model answered in process.

## Findings
1. **Closed `87d507ad2`.** Red: `new --draft d_…  --set raw_task_description=<value>`, the roots, campaign, caps and `--preview` gone. Green: the whole line; four presses parse back to themselves. One speller, `path_patch.py::start_command`, for this door and a campaign's answer.
2. **Closed `b76a8ae11`.** Red: turn not told the task, priced $0.025 where the file said $0.30. Green: told, $0.30; a bad config, an unreadable task file and `--step-rounds` are refused with 0 turns paid.
3. **Closed `f0f043620`.** Red: "Nothing was started." alone. Green: the check-in, its cost ($0.000180), the line that starts it and the one that drops it; on a refused preview and in `--json` too.
4. **Closed `dbe41eaf8`.** Red: levi on 15 rows, capo on 300 one-line labels and a part naming no part were priced. Green: refused with the Start's words.
5. **Closed `5c21b63ec`.** Red: "Paused … resume" with no cycle. Green: "Nothing was started." and the check-in kept; a stop that holds a cycle still reads paused; exit stays 130.
6. **Closed `663712b77`.** Red: 2 of 4 roots named; a bare `evidence` where none stood. Green: all 4; no line where none stands.

## Same shape, closed beside them
- `bf113a550`: `--set config.evaluator.fitness=…` was refused as "no value it takes"; now read as its help spells it.
- `e03f34b2d`: a bare `promptpotter` ended in a traceback once a campaign stood; it resumes.

## Proof
- `gate.py --changed` green at each commit. Tip gate `--py --web --against 76013c8b`: 32 checks green (18 more unchanged since green), exit 0. equals-main: 118 legs, none moved (seven file no trace, so only their derived files are compared).
- Net lines: `promptpotter` +183/-108 (75 up), `tests` 0, `webapp` 0; `test_lines` 16841 and `test_facts` 230 unchanged; `package_lines` 112112 to 112187, reasons in the bodies. It buys the draft's half of flags only the name form read, the bill of a kept check-in, and the stop that held no cycle.
- No test added; no default, prompt text or run data moved.

## Defs touched outside the owned files
`application/path_patch.py` (`start_command`, `_members`, `_laid`); `evidence/head_to_head.py::_typed` and its imports (jh1's file; a budget is now spelled as its `--max-*` flags, values shell-quoted); `commands/dispatcher.py::interrupted_lines` (moved to `launch.py`); `scripts/complexity_ledger.py` BASELINE; `CHANGELOG.md`.

## Rows to file
- **A Ctrl+C can be lost.** `infrastructure/heartbeat.py::_ended` suppresses a cancel aimed at its caller, so a stop landing in that instant is dropped and the start goes on. Same shape by reading, not reproduced: `jobs/reaper.py:197`, `dispatcher.py` (`filer_outlived`), `admission.py:378`. Closes: tell the awaited task's cancel from the caller's own.
- **`new --config missing.yaml` says "it has no `campaign` section"** for a file that does not exist (`datasets/authored.py::campaign_file_block`).
- **A read verb stopped by Ctrl+C says "Paused …"** (`launch.py::interrupted_lines`, the branch for verbs that launch nothing); unchanged here.
- **A root patch whose text holds `,name=` does not parse back** (`path_patch.py::_knob_split`), so a printed line can differ from the press there.
- **`--task-text` beside `--set raw_task_description=…`**: the first wins without a word; two spellings of one field should be refused.
