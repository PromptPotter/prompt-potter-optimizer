# fx3: comparison answers, starts and the terminal

Base `c3f0ac11` (origin/main at Fri Dec 18 12:00:05 2026 +0100). `arc/fx3` is four commits; `wip/fx3` ends on the same tree.

1. `ddd982fc` A verdict waits only for a root that has none
- 34, 35, 42, 45 fixed: `head_to_head.py::_awaited` alone says what verdict and answer wait for; a graded root stays graded while anything runs on it.
- 50: `_campaign_read` was already gone at base; its near twin is now `roots_read`.

2. `16058093` An answer offers a start as asked, by one speller
- 38: no crash at base; the spellers are now one, `path_patch.py::start_command`, for a start or a resume.
- 39 fixed: the read plans no start and asks no backend; the start's preview does. 40 fixed: the draft stands while a root asked on it was refused.
- 47 fixed: the look-ahead is spelled. 48 fixed: a resume is priced at what the campaign's cap has left.

3. `9d0edb15` What a start is refused for is said at its ask
- 41, 44 fixed: preview and start take one object (`launching.py::_Start`) and one money refusal (`admission.py::ask_refusal`). Six keyless forms: both say `no_api_key`, 0 jobs (base priced five, and left jobs).
- 36 fixed: a host's rows ride its call. 46 fixed: the bank is cut once a preview (3 at base).

4. `b4082c75` The terminal keeps what was typed
- 37 fixed: `--config`, `--set`, `--task-*` are one edit, laid whole or not at all; when refused, the printed line states each again.
- 43 fixed: a start refused in its job names the check-in, its cost and the line.
- 20 fixed: the press says only that it is grading.
- 49 fixed. 33 is untrue at base: `_laid` unquotes a JSON string and takes bare text too. So the line says both forms work, not that quotes are kept.

**Changed by it**: a start naming no root is planned at its ask, so its refusal comes there with no job. A check-in's lone named root may queue, as any lone root does.

**Lines** (+/-): `promptpotter/` 478/487, tests 4/4, webapp 51/17. `package_lines` 112773 → 112766 (commit 2 alone stands at 112805, paid back in 3), `test_lines` 16784 → 16784, `test_facts` 229 → 229. No fact added or deleted.

**Proof**: `gate.py --py --web --against c3f0ac11`: every check green, `equals-main` UNMOVED for all five optimizers, but `surface-ledger` (one test line over). That line is gone; on the final tip pytest, mypy, ruff, doc-claims and surface-ledger ran again, green. The full gate was not repeated for that one test file.
Digests: all six equal the base's. Scratch probes (offline world, no paid call) wrong at base and right at the tip: 34 to 37, 39 to 48. 43's refusal was injected at `run_job`. 20 was checked by types and lint, not drawn.

**Judge**: untouched. `tests/edges/test_draft_campaign.py` is re-pointed to `open_draft`, a renamed call.

**Limits**
- With `--draft` on a check-in running a non-default optimizer, a `--config` stating `nodes` but no `optimizer`, beside `--set` naming that same optimizer, loses the file's nodes (`launch.py::_checkin`).
- 43 is said by the terminal only; other doors read the refusal off the command.
- One wording edit in `launch.py` was made by a script, not the Edit tool.

**Rows to file**: none.
