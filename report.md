# h24d report: holdout potter/served-presses (judges r24d links 7 and 8)

**Checklist:** (1) done: node `llm_only`; non-prompt keys at crown = root: answer_fields `['answer']`, input_bytes 31000, max_tokens 8192, model `openai/gpt-oss-20b:nitro`, output_schema_descriptions.answer/.reasoning, provider `openrouter`, reasoning_effort `low`, response_format `json`, temperature 0.0; no nulls; every key validates in `ForkCyclePayload` and passes `fork_laid` + `fork_refusal` (None) at base; `fork_unnamed` steers `llm_only.temperature=0.0` (equal at both). (2) done: `turn_owed` False, `assert_origin_ready` passes: START half BUILT (h24e not needed); step 3 steer `clean` (temperature 0.2 and 0.5); step 4 journeys green with the draft kept (no discard); door `host` (ForkPreviewParams.host True; the start row absent); `start_alone` sent no `head_to_head_id` (no row at base: `sent_head_to_head_id: false`). (3) done: seven asks filed, each refused: forks `ValidationError: 9 validation errors for ForkPreviewParams` (pipeline_overlay missing, the payload fields extra); starts `no read answers /drafts/{draft_id}/start-preview`. (4) done (below). (5) done (below). (6) done (below). (7) done: `gate.py --against 838b8db73` every existing leg UNMOVED, derived UNMOVED; `potter/served-presses` `no base` (equals-main's only red); `--digests` unmoved (estimator e0fa60466fbdbb3b, potter 10e1bcb7f16170d4, capo 0a6ea75d84178122, gepa d3748ff6df94af4d, levi 17e3ff89e80866a3, capo-pobb 44d724e3ee2a5d44). (8) done: `git diff --stat 838b8db73 HEAD -- promptpotter webapp examples` empty.

Base `838b8db73`; `origin/main` last commit Sat Dec 12 01:54:04 2026 +0100. Arc `arc/h24d` = `5270631`.

**Fact 1 at base (designed, nothing else):**
```
fork_moved: the fork preview serves no press (ValidationError: 9 validation errors for ForkPreviewParams)
fork_unnamed: the fork preview serves no press (ValidationError: 9 validation errors for ForkPreviewParams)
fork_whole: the fork preview serves no press (ValidationError: 9 validation errors for ForkPreviewParams)
```
**Fact 2 at base:**
```
start_alone: no start preview is served (no read answers /drafts/{draft_id}/start-preview)
start_arms: no start preview is served (no read answers /drafts/{draft_id}/start-preview)
start_arms_ahead: no start preview is served (no read answers /drafts/{draft_id}/start-preview)
start_one_arm: no start preview is served (no read answers /drafts/{draft_id}/start-preview)
```
Full gate at tip: 31 checks, 1 failed = `journeys`, `2 failed, 36 passed`, both in `test_served_presses.py`.

**Echoes** (scratch worktree, `read_params.py` + `pipeline_responses.py` only; nothing committed):
- uncut: (a) green, (d) green; `fork_whole: press.start names ['origin_prompts', 'pipeline_overlay'] the ask left as the candidate's`; `fork_moved: press.start is {…whole…}, the ask moved llm_only.persona and llm_only.temperature`; `fork_unnamed: press.start is {…temperature 0.0…}, the ask named no candidate and moved nothing`.
- empty start: (b) green, (e) green; `fork_moved: press.start is {…empty…}, the ask moved llm_only.persona and llm_only.temperature`.
- uncut, reason "" and keep_rounds False: the uncut three plus `fork_moved: press.reason asked 'held by h24d' -> served ''`, `fork_unnamed: press.keep_rounds asked True -> served False`, `fork_unnamed: press.reason asked 'held by h24d' -> served ''`. Every clause reads red under some echo; none deleted.

**Decided in-run:** `fork_moved` carries `reason` but NOT `keep_rounds=True`: `ForkCyclePayload` refuses `keep_rounds` with a `candidate_id` ("keep_rounds … names no candidate"), so the brief's body cannot be built; `keep_rounds` is judged on `fork_unnamed` (e) instead. A fact line quotes the refusal's first line (pydantic's text is multi-line). `fork_unnamed`'s key prefers the moved key when equal at crown and root.

**Per link:**
- L1 `fcbe2dd` test(offline-run): scripts +148/−2 (`offline_run.py`); tests 0; test_lines 17558, test_facts 230 unchanged. Leg wall 2.6 s (slowest potter leg l4-pin 28.4 s). Probe `git grep -cw SERVED_PRESSES -- scripts/offline_run.py` 0 → 4.
- L2 `5270631` test(journeys): tests +116 (`tests/journeys/test_served_presses.py`), scripts +3/−3 (BASELINE); test_lines 17558 → 17674, test_facts 230 → 232, test_files 90 → 91. Probes: `git ls-files tests/journeys/test_served_presses.py` 0 → 1; `git grep -c "def test_" -- tests/journeys/test_served_presses.py` 2.
- `promptpotter/`: +0/−0. LEAN: n/a (holdout chain). Wipes: none.

## Lander's lines (verbatim)
- `docs/developer/offline-run.md`, after the `potter/gate-lost/` row:
  `| `potter/served-presses/` | potter's one-round campaign, then reads only: the fork preview asked off round 1's crown three times (its own start whole; one prompt field and `temperature` moved, with a reason, a zero-round budget and `PRESS`; no candidate named, `keep_rounds`, one key at its own value) and a draft of its dataset opened at the terminal's door asked its start preview four times (one campaign with `PRESS`; two arms; one arm; two arms with `PRESS`), each body and its answer or refusal filed (`scripts/offline_run.py::run_served_presses`, its `read.json`); nothing forked or started: fails unless each fork press is the ask's moves and nothing else and each start press is priced on the keys it mints (`tests/journeys/test_served_presses.py`) |`
- R24: holdouts 2 and 3 of the command-body clause are frozen on `scn/r24d-bdn`
- R24: the narrowing half of the deleted webapp fact is unheld
- R24: judge chain r30h folds `test_served_presses.py`'s two rules into `served_leg.py::INVARIANTS` and deletes the module
- R24: the terminal door's own wiring (`cmd_resume` dispatching the press it was handed) is the one hop unjudged
- CHANGELOG: none.
- BASELINE raise: test_facts +2, test_lines +116, test_files +1: admitted loss "a wrong payload is sent" (tests/CLAUDE.md § When a test exists); two webapp facts fall for it at r24d's links 7 and 8.

## Not in this chain
What the browser does with a served press; the terminal door's wiring; a press dispatched and read back; the narrowing half; r24d's holdout 1.

## Rows closed
None (holdout chain).

## Rows to file
None.

## Symptoms
- `scripts/offline_run.py::potter_legs` docstring enumerates potter's legs and now omits served-presses (left: outside the brief's anchors, a shared file).
- `scripts/offline_run.py::run_served_presses` builds its `ArmRequest`s beside `asked_arms` (`offline_run.py:1771-1782` at base) rather than through it: `asked_arms` also builds a harness and stores, so the arm-request half is not its own function; suspected root: `asked_arms` couples the request with the world.
- `promptpotter/domain/command_payloads.py:326` `ForkCyclePayload`: `keep_rounds` with a `candidate_id` is refused by the payload, which the brief's `fork_moved` body did not know; the brief, not the code.
- `scripts/offline_run.py::file_read` dumps with `default=str` (brief symptom 5): the builder dumps every model itself.
